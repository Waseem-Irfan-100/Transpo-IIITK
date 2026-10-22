from fastapi import FastAPI, Depends, HTTPException, Query, Request, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy import text
from typing import List, Optional, Dict
from pydantic import BaseModel
import os
import re
import smtplib
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
import jwt
from datetime import datetime, timedelta, date
import hashlib
import time
import json
from pywebpush import webpush, WebPushException
from dotenv import load_dotenv

# ── Load .env file (must come before reading env vars) ────────────────────────
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))

# ── Secrets from environment (no hardcoded defaults for sensitive values) ─────
SECRET_KEY = os.environ.get("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY environment variable is not set. Create backend/.env from .env.example.")

VAPID_PUBLIC_KEY = os.environ.get("VAPID_PUBLIC_KEY")
VAPID_PRIVATE_KEY_PATH = os.environ.get("VAPID_PRIVATE_KEY_PATH")
VAPID_CLAIMS_EMAIL = os.environ.get("VAPID_CLAIMS_EMAIL")
if VAPID_PRIVATE_KEY_PATH:
    VAPID_PRIVATE_KEY_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', VAPID_PRIVATE_KEY_PATH)

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440  # 24 hours

# ── In-memory OTP store  { email: (code, expiry_timestamp) } ─────────────────
_otp_store: dict = {}
OTP_TTL_SECONDS = 300  # 5 minutes

# ── Rate limiter ─────────────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address)

# ── HTTP Bearer auth scheme ───────────────────────────────────────────────────
bearer_scheme = HTTPBearer(auto_error=False)

# ── Password hashing (PBKDF2-SHA256) ─────────────────────────────────────────
def hash_password(password: str, salt: bytes = None) -> str:
    if salt is None:
        salt = os.urandom(16)
    hashed = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    return salt.hex() + ":" + hashed.hex()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Constant-time PBKDF2 verification. No plaintext fallback."""
    try:
        salt_hex, hash_hex = hashed_password.split(':', 1)
        salt = bytes.fromhex(salt_hex)
        expected = hashlib.pbkdf2_hmac('sha256', plain_password.encode('utf-8'), salt, 100000).hex()
        # Constant-time comparison to prevent timing attacks
        return hmac_compare(expected, hash_hex)
    except Exception:
        return False

def hmac_compare(a: str, b: str) -> bool:
    """Constant-time string comparison."""
    import hmac as _hmac
    return _hmac.compare_digest(a.encode(), b.encode())

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# ── JWT Auth Dependencies ─────────────────────────────────────────────────────
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    """Decode JWT from Authorization header, return user email. Raises 401 on failure."""
    if not credentials or not credentials.credentials:
        raise HTTPException(status_code=401, detail="Authentication required")
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if not email:
            raise HTTPException(status_code=401, detail="Invalid token")
        email = email.strip().lower()
        if "@" not in email:
            email = legacy_roll_to_email(email)
        return email
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Session expired. Please log in again.")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

def legacy_roll_to_email(roll: str) -> str:
    """Tokens issued before the switch to emails carry a roll number; map it via legacy_roll_map
    (filled by scripts/migrate_roll_to_email_2026-10-22.py)."""
    from . import database
    db = database.SessionLocal()
    try:
        row = db.execute(text("SELECT college_mail_id FROM legacy_roll_map WHERE roll_number = :r"), {"r": roll}).first()
    except Exception:
        row = None  # table missing on databases that never had roll numbers
    finally:
        db.close()
    if not row:
        raise HTTPException(status_code=401, detail="Session expired. Please log in again.")
    return row[0]

def require_admin(email: str = Depends(get_current_user)):
    """Allow only users with is_admin=True. Raises 403 for non-admins."""
    from . import models, database
    db = database.SessionLocal()
    try:
        user = db.query(models.User).filter(models.User.college_mail_id == email).first()
        if not user or not user.is_admin:
            raise HTTPException(status_code=403, detail="Admin access required")
        return user
    finally:
        db.close()

# ── SMTP config from environment ──────────────────────────────────────────────
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_SENDER_EMAIL = os.getenv("SMTP_SENDER_EMAIL", "trendles@iiitkottayam.ac.in")
SMTP_SENDER_PASSWORD = os.getenv("SMTP_SENDER_PASSWORD", "")

# Import from our other files
from . import models, schemas, database, rewards
from .database import engine

# This creates the SQLite database tables if they don't exist yet
from .db_migrate import ensure_schema, migrate_remove_roll_number
ensure_schema(engine)              # renames legacy `routes`, creates stops/trips/stop_times/...
migrate_remove_roll_number(engine) # drops roll_number, renames user_roll -> user_email
models.Base.metadata.create_all(bind=engine)

# Automatically migrate schema columns and seed initial Data & Users
def strip_html(text_val: str) -> str:
    """Remove HTML tags to prevent stored XSS."""
    return re.sub(r'<[^>]+>', '', text_val).strip()

def normalize_phone(phone: str) -> str:
    """Strip all non-digit characters for duplicate phone comparison."""
    return re.sub(r'[^0-9]', '', phone)

def seed_initial_data():
    db = database.SessionLocal()
    try:
        # ── Safely add new columns to existing SQLite tables if missing ──
        try:
            db.execute(text("ALTER TABLE feedback ADD COLUMN submitted_by VARCHAR(255) DEFAULT NULL;"))
        except Exception:
            pass
        try:
            db.execute(text("ALTER TABLE feedback ADD COLUMN is_verified BOOLEAN DEFAULT 0;"))
        except Exception:
            pass
        try:
            db.execute(text("ALTER TABLE auto_contacts ADD COLUMN submitted_by VARCHAR(255) DEFAULT NULL;"))
        except Exception:
            pass
        try:
            db.execute(text("ALTER TABLE users ADD COLUMN user_type VARCHAR(20) DEFAULT 'student';"))
        except Exception:
            pass
        try:
            db.execute(text("ALTER TABLE auto_contacts ADD COLUMN has_whatsapp BOOLEAN DEFAULT 1;"))
        except Exception:
            pass
        try:
            db.execute(text("ALTER TABLE cab_drivers ADD COLUMN has_whatsapp BOOLEAN DEFAULT 1;"))
        except Exception:
            pass
        try:
            db.execute(text("ALTER TABLE pool_requests ADD COLUMN driver_phone VARCHAR(20) DEFAULT NULL;"))
        except Exception:
            pass
        # ── Migrate new tables ──
        try:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS bus_stars (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    bus_key VARCHAR(200) NOT NULL,
                    user_email VARCHAR(150) NOT NULL,
                    star_date DATE NOT NULL,
                    starred_at DATETIME DEFAULT CURRENT_TIMESTAMP
                );
            """))
        except Exception:
            pass
        try:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS issue_reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category VARCHAR(50) NOT NULL,
                    message TEXT NOT NULL,
                    submitted_by VARCHAR(150),
                    status VARCHAR(20) DEFAULT 'open',
                    submitted_at DATETIME DEFAULT CURRENT_TIMESTAMP
                );
            """))
        except Exception:
            pass
        db.commit()

        # ── Seed Default Users (Admin & Sample Student) ──
        if db.query(models.User).filter_by(college_mail_id="admin@iiitkottayam.ac.in").first() is None:
            _seed_pass = os.getenv("ADMIN_SEED_PASSWORD", "")
            if not _seed_pass:
                print("[SEED WARNING] ADMIN_SEED_PASSWORD not set. Skipping admin seed. Set it in backend/.env before first deployment.")
            else:
                admin_user = models.User(
                    college_mail_id="admin@iiitkottayam.ac.in",
                    password=hash_password(_seed_pass),
                    full_name="Transpo Campus Admin",
                    score=100,
                    is_admin=True,
                    user_type="staff",
                    phone_number="+91 90000 00000",
                )
                db.add(admin_user)

        if db.query(models.User).filter_by(college_mail_id="rahul23@iiitkottayam.ac.in").first() is None:
            student_user = models.User(
                college_mail_id="rahul23@iiitkottayam.ac.in",
                password=hash_password("password"),
                full_name="Rahul Nair",
                score=20,
                is_admin=False,
                user_type="student",
                phone_number="+91 98765 43210",
            )
            db.add(student_user)

        # ── Seed Autos ──
        if db.query(models.AutoContact).count() == 0:
            initial_autos = [
                # ── IIIT Auto Stand ──
                models.AutoContact(name="Aji P N",     phone="9447130645", stand_location="IIITK Gate", is_verified=True),
                models.AutoContact(name="Binoy KC",    phone="9447140798", stand_location="IIITK Gate", is_verified=True),
                models.AutoContact(name="Binoy KC (Alt)", phone="9495660798", stand_location="IIITK Gate", is_verified=True),
                models.AutoContact(name="Biju VT",     phone="9846173459", stand_location="IIITK Gate", is_verified=True),
                models.AutoContact(name="Saju",        phone="9072818538", stand_location="IIITK Gate", is_verified=True),

                # ── Valavoor Town Auto Stand ──
                models.AutoContact(name="Vinod (Kochay)",   phone="9446822167", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Nixon",             phone="9961396019", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Prakashan",         phone="9400858545", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Rameshan",          phone="9744839854", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Saju George",       phone="9747252606", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Benny",             phone="9446922020", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Bineesh",           phone="9447869598", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Aneesh",            phone="9946324943", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Biju (Chinnu)",     phone="9495381293", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Manoj",             phone="9446604861", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Joymon",            phone="9447516617", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Anto",              phone="6235451311", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Binu",              phone="9447809645", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Sudheer (Vinod)",   phone="8075997181", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Joy",               phone="7560964081", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Rajappan",          phone="6238707314", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Thankachan",        phone="8943480337", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Reji (Keltron)",    phone="8281045331", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Joby",              phone="9747189470", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Sujeev",            phone="9495334208", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Nishanth",          phone="6238995977", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Rajesh",            phone="6282898849", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Rajesh Kollathu",   phone="8086994922", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Raji",              phone="8086941235", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Shaji",             phone="9744840154", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Mohanan",           phone="7902304783", stand_location="Valavoor", is_verified=True),
                models.AutoContact(name="Raji Rajapan",          phone="9746308808", stand_location="Valavoor", is_verified=True),

                # ── Nechiphuzhoor Auto Stand ──
                models.AutoContact(name="Baby",     phone="9605269961", stand_location="Nechiphuzhoor", is_verified=True),
                models.AutoContact(name="Shine",    phone="9747146002", stand_location="Nechiphuzhoor", is_verified=True),
                models.AutoContact(name="Sanu",     phone="9656152403", stand_location="Nechiphuzhoor", is_verified=True),
                models.AutoContact(name="Bibin",    phone="8921660427", stand_location="Nechiphuzhoor", is_verified=True),
                models.AutoContact(name="Biju",     phone="7510672732", stand_location="Nechiphuzhoor", is_verified=True),
                models.AutoContact(name="Ajimon",   phone="9961406071", stand_location="Nechiphuzhoor", is_verified=True),
                models.AutoContact(name="Appachan", phone="9961588158", stand_location="Nechiphuzhoor", is_verified=True),

                # ── Veranal Auto Stand ──
                models.AutoContact(name="Siby",          phone="9961243187", stand_location="Veranal", is_verified=True),
                models.AutoContact(name="Aaliparamban",  phone="9747856658", stand_location="Veranal", is_verified=True),
                models.AutoContact(name="Renjith",       phone="9645034173", stand_location="Veranal", is_verified=True),
                models.AutoContact(name="Ananthan",      phone="9495234721", stand_location="Veranal", is_verified=True),

                # ── Pala Auto Stand ──
                models.AutoContact(name="Shaiju",          phone="9496464729", stand_location="Pala", is_verified=True),
                models.AutoContact(name="Noble Thomas",          phone="9605440213", stand_location="Pala", is_verified=True),

                # ── Kottayam Stand ──
                models.AutoContact(name="Shahul (Kottayam Stand)", phone="7907379578", stand_location="Kottayam", is_verified=True),
            ]
            db.add_all(initial_autos)

        # ── Seed Cabs (Verified Taxi Contacts) ──
        if db.query(models.CabDriver).count() == 0:
            initial_cabs = [
                models.CabDriver(name="Jose Prakash", phone="9447197386", vehicle_type="Taxi / Cab",  base_location="Pala", notes="JP Travels - Airport, Station & outstation trips"),
                models.CabDriver(name="Renjith",      phone="9447612905", vehicle_type="Taxi / Cab",  base_location="Pala", notes="KC Travels - Available for all routes"),
                models.CabDriver(name="Sajeev",       phone="9496161737", vehicle_type="Taxi / Cab",  base_location="Pala", notes="Pala Taxi - Local & outstation"),
                models.CabDriver(name="Prasad",       phone="9645999699", vehicle_type="Taxi / Cab",  base_location="Pala", notes="Panackan Taxi - Group & outstation"),
                models.CabDriver(name="Taxi Eldho",   phone="9744276878", vehicle_type="Taxi / Cab",  base_location="Pala", notes="Available for campus pickups & drops"),
                models.CabDriver(name="Anzar",        phone="9567031801", vehicle_type="Taxi / Cab",  base_location="Pala", notes="Anzar Cab Services - Flexible & reliable"),
                
                # ── Seed Travellers ──
                models.CabDriver(name="Robin", phone="9447374537", vehicle_type="Traveller", base_location="Pala", notes=""),
                models.CabDriver(name="Sharon Jacob", phone="9747647407", vehicle_type="Traveller", base_location="Pala", notes=""),
                models.CabDriver(name="Roshan Ettan", phone="7561831673", vehicle_type="Traveller", base_location="College", notes=""),
                models.CabDriver(name="Renju Balakrishnan", phone="9447024537", vehicle_type="Traveller", base_location="Pala", notes=""),
                models.CabDriver(name="Vishnu", phone="8157884590", vehicle_type="Traveller", base_location="Pala", notes=""),
                models.CabDriver(name="Vijith Kumar", phone="7907068106", vehicle_type="Traveller", base_location="Pala", notes="No WhatsApp", has_whatsapp=False),
                models.CabDriver(name="Renju Balakrishnan (Daffodils)", phone="9446996363", vehicle_type="Traveller", base_location="Pala", notes="Alt: 94472 63075, 86069 01747"),
                models.CabDriver(name="Akhil M M", phone="6238477399", vehicle_type="Traveller", base_location="Pala", notes=""),
                models.CabDriver(name="Daniel Dani", phone="8590727156", vehicle_type="Traveller", base_location="Pala", notes=""),
                models.CabDriver(name="Spicehut Manakulam", phone="9447024537", vehicle_type="Traveller", base_location="Manakulam", notes="Company"),
            ]
            db.add_all(initial_cabs)

        # ── Seed Sample Feedback Correction ──
        if db.query(models.Feedback).count() == 0:
            sample_fb = models.Feedback(
                stop_from="Nechiphuzhoor",
                bus_time="08:35",
                operator="St. Rocky's",
                comment="Bus arrived 5 mins earlier than scheduled today.",
                submitted_by="2023bcs0100",
                is_verified=False
            )
            db.add(sample_fb)

        db.commit()
    except Exception as e:
        print(f"Error seeding initial data: {e}")
    finally:
        db.close()

seed_initial_data()

app = FastAPI(title="Transpo API")

# ── Transpo API Routers ───────────────────────────────────────────────────────
from .api import ALL_ROUTERS
for r in ALL_ROUTERS:
    app.include_router(r)

from . import support
app.include_router(support.router)

# ── Rate limiting setup ───────────────────────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── CORS: lock down to specific frontend origins ──────────────────────────────
_raw_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
ALLOWED_ORIGINS = [o.strip() for o in _raw_origins.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

HTML_TEMPLATE = '<!DOCTYPE html>\n<html lang="en" xmlns="http://www.w3.org/1999/xhtml">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0">\n<meta name="color-scheme" content="light dark">\n<meta name="supported-color-schemes" content="light dark">\n<title>Verify Your IIIT Kottayam Email</title>\n<style>\n  body, table, td, p, h1, h2, h3 {{ margin:0; padding:0; }}\n  img {{ border:0; outline:none; text-decoration:none; display:block; }}\n  table {{ border-collapse:collapse; mso-table-lspace:0pt; mso-table-rspace:0pt; }}\n  @media (prefers-color-scheme: dark) {{\n    .email-body  {{ background-color: #0d0d0d !important; }}\n    .email-card  {{ background-color: #1a1a1a !important; border-color: #2d2d2d !important; }}\n    .card-body   {{ background-color: #1a1a1a !important; }}\n    .card-body p {{ color: #d1d5db !important; }}\n    .card-body li {{ color: #d1d5db !important; }}\n    .card-body h2 {{ color: #f3f4f6 !important; }}\n    .card-body h3 {{ color: #f3f4f6 !important; border-color: #374151 !important; }}\n    .otp-cell    {{ background-color: #111827 !important; border-color: #b0412e !important; }}\n    .otp-digits  {{ color: #f87171 !important; }}\n    .validity    {{ background-color: #1f2937 !important; border-color: #374151 !important; }}\n    .validity td {{ color: #fbbf24 !important; }}\n    .card-footer {{ background-color: #111111 !important; border-color: #2d2d2d !important; }}\n    .card-footer p {{ color: #6b7280 !important; }}\n  }}\n</style>\n</head>\n<body class="email-body" style="margin:0;padding:0;background-color:#f0f2f5;\n     font-family:\'Helvetica Neue\',Helvetica,Arial,sans-serif;">\n\n<table width="100%" cellpadding="0" cellspacing="0"\n       style="background-color:#f0f2f5;padding:32px 16px;">\n  <tr><td align="center">\n\n    <table class="email-card" width="600" cellpadding="0" cellspacing="0"\n           style="background:#ffffff;border-radius:14px;overflow:hidden;\n                  border:1px solid #e5e7eb;max-width:600px;width:100%;">\n\n      <!-- HEADER -->\n      <tr>\n        <td style="background:#891f0e;padding:22px 36px;">\n          <table width="100%" cellpadding="0" cellspacing="0"><tr>\n            <td style="vertical-align:middle;">\n              <img src="cid:iiitk_logo" alt="IIIT Kottayam"\n                   height="52" style="height:52px;width:auto;display:block;" />\n            </td>\n            <td style="text-align:right;vertical-align:middle;">\n              <img src="cid:trendles_logo" alt="Trendles"\n                   height="46" style="height:46px;width:auto;display:block;margin-left:auto;" />\n            </td>\n          </tr></table>\n        </td>\n      </tr>\n\n      <!-- ACCENT LINE -->\n      <tr><td style="background:#b0412e;height:3px;font-size:0;line-height:0;">&nbsp;</td></tr>\n\n      <!-- BODY -->\n      <tr>\n        <td class="card-body" style="background:#ffffff;padding:36px 36px 28px;">\n\n          <h2 style="margin:0 0 4px;font-size:21px;font-weight:700;\n                     color:#111827;letter-spacing:-0.3px;">\n            Email Verification Required\n          </h2>\n          <p style="margin:0 0 24px;font-size:13px;color:#9ca3af;">\n            Indian Institute of Information Technology, Kottayam - TRANSPO Portal\n          </p>\n\n          <p style="margin:0 0 16px;font-size:15px;color:#374151;line-height:1.7;">\n            Dear <strong style="color:#111827;">{full_name}</strong>,\n          </p>\n\n          <p style="margin:0 0 28px;font-size:14.5px;color:#4b5563;line-height:1.75;">\n            Thank you for registering with <strong>TRANSPO</strong> - the official\n            smart campus mobility platform of IIIT Kottayam, developed by\n            <strong>Trendles</strong>.\n            Please use the One-Time Password below to verify your institutional email\n            address and complete your account setup.\n          </p>\n\n          <!-- OTP BOX -->\n          <table width="100%" cellpadding="0" cellspacing="0">\n            <tr><td align="center" style="padding-bottom:28px;">\n              <table cellpadding="0" cellspacing="0"><tr>\n                <td class="otp-cell"\n                    style="background:#fdf4f4;border:2px solid #b0412e;\n                           border-radius:12px;padding:22px 52px;text-align:center;">\n                  <p style="margin:0 0 6px;font-size:10px;font-weight:700;\n                            color:#9ca3af;letter-spacing:2px;text-transform:uppercase;">\n                    Your One-Time Password\n                  </p>\n                  <p class="otp-digits"\n                     style="margin:0;font-size:48px;font-weight:800;color:#b0412e;\n                            letter-spacing:18px;line-height:1.1;\n                            font-family:\'Courier New\',Courier,monospace;">\n                    {code}\n                  </p>\n                </td>\n              </tr></table>\n            </td></tr>\n          </table>\n\n          <!-- VALIDITY -->\n          <table class="validity" width="100%" cellpadding="0" cellspacing="0"\n                 style="background:#fffbeb;border:1px solid #fde68a;\n                        border-radius:8px;margin-bottom:28px;">\n            <tr><td style="padding:13px 18px;font-size:13.5px;\n                           color:#92400e;line-height:1.65;">\n              &#9200;&ensp;This OTP expires in <strong>5 minutes</strong>.\n              Use the <em>Resend</em> option on the portal to generate a new code.\n              Each OTP can only be used once.\n            </td></tr>\n          </table>\n\n          <!-- SECURITY -->\n          <h3 style="margin:0 0 10px;font-size:11.5px;font-weight:700;color:#374151;\n                     text-transform:uppercase;letter-spacing:1px;\n                     padding-bottom:8px;border-bottom:1px solid #e5e7eb;">\n            Security Notice\n          </h3>\n          <ul style="margin:10px 0 26px 18px;padding:0;\n                     font-size:13.5px;color:#4b5563;line-height:1.8;">\n            <li>Never share this OTP with anyone - including IIIT Kottayam\n                staff or Trendles team members.</li>\n            <li>TRANSPO will <strong>never</strong> request your OTP via phone call,\n                WhatsApp, or SMS.</li>\n            <li>If you did not initiate this request, discard this email.\n                No account has been created yet.</li>\n            <li>This code cannot be reused once verified or after it expires.</li>\n          </ul>\n\n          <!-- T&C SUMMARY -->\n          <h3 style="margin:0 0 10px;font-size:11.5px;font-weight:700;color:#374151;\n                     text-transform:uppercase;letter-spacing:1px;\n                     padding-bottom:8px;border-bottom:1px solid #e5e7eb;">\n            Terms &amp; Conditions Summary\n          </h3>\n          <ul style="margin:10px 0 28px 18px;padding:0;\n                     font-size:13.5px;color:#4b5563;line-height:1.8;">\n            <li>TRANSPO is exclusively for enrolled students, faculty, and staff\n                of IIIT Kottayam.</li>\n            <li>Your institutional email and roll number are used solely for identity\n                verification and are not shared with third parties.</li>\n            <li>Submission of false schedule corrections may result in account\n                suspension.</li>\n            <li>Contribution points awarded for verified corrections are\n                non-monetary and non-transferable.</li>\n            <li>TRANSPO is not liable for transport delays or inaccuracies in\n                community-reported data.</li>\n          </ul>\n\n          <p style="margin:0;font-size:13.5px;color:#4b5563;line-height:1.7;">\n            Questions? Contact us at\n            <a href="mailto:trendles@iiitkottayam.ac.in"\n               style="color:#b0412e;text-decoration:none;font-weight:600;">\n              trendles@iiitkottayam.ac.in\n            </a>\n          </p>\n        </td>\n      </tr>\n\n      <!-- FOOTER -->\n      <tr>\n        <td class="card-footer"\n            style="background:#f9fafb;border-top:1px solid #e5e7eb;padding:18px 36px;">\n          <p style="margin:0 0 4px;font-size:11.5px;color:#9ca3af;line-height:1.6;">\n            &copy; 2025 Trendles - IIIT Kottayam. All rights reserved.\n          </p>\n          <p style="margin:0;font-size:10.5px;color:#d1d5db;line-height:1.5;">\n            This is an automated security email. Please do not reply to this message.\n          </p>\n        </td>\n      </tr>\n\n    </table>\n  </td></tr>\n</table>\n</body>\n</html>'

@app.get("/")
def read_root():
    return {"message": "Welcome to the Transpo API!"}

# --- Authentication & User Endpoints ---

# --- Passwordless & Multi-step Onboarding ---

class OTPVerifyRequest(BaseModel):
    college_mail_id: str
    otp_code: str

@app.post("/auth/verify-otp/")
@limiter.limit("10/minute")
def verify_otp_only(request: Request, req: OTPVerifyRequest, db: Session = Depends(database.get_db)):
    email = req.college_mail_id.strip().lower()
    stored = _otp_store.get(email)
    if not stored:
        raise HTTPException(status_code=400, detail="No OTP was sent to this address. Please request a new one.")
    stored_code, expiry = stored
    if time.time() > expiry:
        _otp_store.pop(email, None)
        raise HTTPException(status_code=400, detail="OTP has expired. Please request a new one.")
    if not hmac_compare(req.otp_code.strip(), stored_code):
        raise HTTPException(status_code=400, detail="Invalid OTP code.")
    
    _otp_store.pop(email, None)
    
    user = db.query(models.User).filter(models.User.college_mail_id == email).first()
    if user:
        user.token = create_access_token({"sub": user.college_mail_id})
        return {"is_new": False, "user": user}
    else:
        temp_token = create_access_token({"sub": email, "type": "setup"})
        return {"is_new": True, "temp_token": temp_token, "email": email}

class CompleteProfileRequest(BaseModel):
    temp_token: str
    full_name: str
    phone_number: str
    user_type: str = "Guest"

class UpdatePhoneRequest(BaseModel):
    phone: str

@app.put("/users/{user_identifier}/phone")
def update_user_phone(
    user_identifier: str,
    req: UpdatePhoneRequest,
    current_user_email: str = Depends(get_current_user),
    db: Session = Depends(database.get_db)
):
    clean_id = user_identifier.strip().lower()
    # User can only update their own phone unless admin
    if clean_id != current_user_email:
        req_user = db.query(models.User).filter(models.User.college_mail_id == current_user_email).first()
        if not req_user or not req_user.is_admin:
            raise HTTPException(status_code=403, detail="Access denied")
            
    user = db.query(models.User).filter(models.User.college_mail_id == clean_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.phone_number = req.phone
    db.commit()
    return {"status": "success", "phone": req.phone}

@app.post("/auth/complete-profile/")
def complete_profile(req: CompleteProfileRequest, db: Session = Depends(database.get_db)):
    try:
        payload = jwt.decode(req.temp_token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "setup":
            raise HTTPException(status_code=401, detail="Invalid token type")
        email = payload.get("sub")
        if not email:
            raise HTTPException(status_code=401, detail="Invalid token")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired session. Please verify again.")
        
    existing_user = db.query(models.User).filter(models.User.college_mail_id == email).first()
    if existing_user:
        existing_user.token = create_access_token({"sub": existing_user.college_mail_id})
        return existing_user

    # If the user selects a type, save it, else fallback
    u_type = strip_html(req.user_type.strip())

    new_user = models.User(
        college_mail_id=email,
        password=hash_password("PASSWORDLESS_AUTH"),
        full_name=strip_html(req.full_name.strip()),
        phone_number=req.phone_number.strip(),
        score=0,
        is_admin=False,
        user_type=u_type
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    new_user.token = create_access_token({"sub": new_user.college_mail_id})
    return new_user

@app.post("/auth/signup/", response_model=schemas.UserResponse, status_code=201)
def signup(user_data: schemas.UserCreate, db: Session = Depends(database.get_db)):
    if user_data.password != user_data.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")

    utype = (user_data.user_type or "student").strip().lower()
    if utype not in ["student", "staff", "guest"]:
        raise HTTPException(status_code=400, detail="Invalid user type")

    mail_id = user_data.college_mail_id.strip().lower()
    if utype in ["student", "staff"] and not mail_id.endswith("@iiitkottayam.ac.in"):
        raise HTTPException(status_code=400, detail="Student and Staff must use a @iiitkottayam.ac.in email address")

    # ── Server-side OTP verification before account creation ──────────────────
    stored = _otp_store.get(mail_id)
    if not stored:
        raise HTTPException(status_code=400, detail="Email not verified. Please request an OTP first.")
    stored_code, expiry = stored
    if time.time() > expiry:
        _otp_store.pop(mail_id, None)
        raise HTTPException(status_code=400, detail="OTP has expired. Please request a new one.")
    if not hmac_compare(user_data.otp_code.strip(), stored_code):
        raise HTTPException(status_code=400, detail="Invalid OTP code.")
    # Consume OTP so it cannot be reused
    _otp_store.pop(mail_id, None)

    existing_user = db.query(models.User).filter(models.User.college_mail_id == mail_id).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User is already registered with this email address.")

    db_user = models.User(
        college_mail_id=mail_id,
        password=hash_password(user_data.password),
        full_name=strip_html(user_data.full_name.strip()),  # ← Sanitize against stored XSS
        phone_number=user_data.phone_number.strip(),
        score=0,
        is_admin=False,
        user_type=utype
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    db_user.token = create_access_token({"sub": db_user.college_mail_id})
    return db_user

@app.post("/auth/login/", response_model=schemas.UserResponse)
@limiter.limit("10/minute")
def login(request: Request, creds: schemas.UserLogin, db: Session = Depends(database.get_db)):
    clean_email = creds.college_mail_id.strip().lower()
    user = db.query(models.User).filter(models.User.college_mail_id == clean_email).first()
    if not user or not verify_password(creds.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    user.token = create_access_token({"sub": user.college_mail_id})
    return user

from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")

@app.post("/auth/google/")
@limiter.limit("10/minute")
def google_auth(request: Request, creds: schemas.GoogleLoginRequest, db: Session = Depends(database.get_db)):
    if not GOOGLE_CLIENT_ID:
        raise HTTPException(status_code=500, detail="Google Auth is not configured on the server")
    
    try:
        # Verify the Google ID token
        idinfo = id_token.verify_oauth2_token(creds.credential, google_requests.Request(), GOOGLE_CLIENT_ID)
        
        email = idinfo.get("email")
        name = idinfo.get("name")
        
        if not email:
            raise HTTPException(status_code=400, detail="Google token missing email")
            
        clean_email = email.strip().lower()
        
        # Check if user exists
        user = db.query(models.User).filter(models.User.college_mail_id == clean_email).first()
        
        if not user:
            # Generate a temporary token for profile completion
            temp_token = create_access_token({"sub": clean_email, "type": "setup", "name": name})
            return {"is_new": True, "temp_token": temp_token, "email": clean_email, "name": name}
            
        user.token = create_access_token({"sub": user.college_mail_id})
        return {"is_new": False, "user": user}
        
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid Google token")

def send_push_notification(user_email: str, title: str, body: str, db: Session):
    if not VAPID_PRIVATE_KEY_PATH or not VAPID_CLAIMS_EMAIL:
        return
    subs = db.query(models.PushSubscription).filter(models.PushSubscription.user_email == user_email).all()
    if not subs:
        return
    for sub in subs:
        try:
            sub_info = {
                "endpoint": sub.endpoint,
                "keys": {
                    "p256dh": sub.p256dh,
                    "auth": sub.auth
                }
            }
            webpush(
                subscription_info=sub_info,
                data=json.dumps({"title": title, "body": body}),
                vapid_private_key=VAPID_PRIVATE_KEY_PATH,
                vapid_claims={"sub": VAPID_CLAIMS_EMAIL}
            )
        except WebPushException as ex:
            if ex.response and ex.response.status_code in [404, 410]:
                db.delete(sub)
                db.commit()
            print("WebPush Error:", repr(ex))

def send_push_notification_to_all(title: str, body: str, db: Session, exclude_email: str = None):
    if not VAPID_PRIVATE_KEY_PATH or not VAPID_CLAIMS_EMAIL:
        return
    q = db.query(models.PushSubscription)
    if exclude_email:
        q = q.filter(models.PushSubscription.user_email != exclude_email)
    subs = q.all()
    for sub in subs:
        try:
            sub_info = {
                "endpoint": sub.endpoint,
                "keys": {
                    "p256dh": sub.p256dh,
                    "auth": sub.auth
                }
            }
            webpush(
                subscription_info=sub_info,
                data=json.dumps({"title": title, "body": body}),
                vapid_private_key=VAPID_PRIVATE_KEY_PATH,
                vapid_claims={"sub": VAPID_CLAIMS_EMAIL}
            )
        except WebPushException as ex:
            if ex.response and ex.response.status_code in [404, 410]:
                db.delete(sub)
                db.commit()
            print("WebPush Error:", repr(ex))

@app.post("/notifications/subscribe")
def subscribe_push(
    sub: schemas.PushSubscriptionCreate,
    user_email: str = Depends(get_current_user),
    db: Session = Depends(database.get_db)
):
    existing = db.query(models.PushSubscription).filter(models.PushSubscription.endpoint == sub.endpoint).first()
    if not existing:
        new_sub = models.PushSubscription(
            user_email=user_email,
            endpoint=sub.endpoint,
            p256dh=sub.p256dh,
            auth=sub.auth
        )
        db.add(new_sub)
        db.commit()
    elif existing.user_email != user_email:
        existing.user_email = user_email
        db.commit()
    return {"status": "ok"}

@app.post("/auth/send-otp/")
@limiter.limit("5/minute")
def send_otp_email(request: Request, req: schemas.SendOTPRequest, db: Session = Depends(database.get_db)):
    recipient  = req.college_mail_id.strip().lower()
    
    if req.intent == "reset":
        existing_user = db.query(models.User).filter(models.User.college_mail_id == recipient).first()
        if not existing_user:
            raise HTTPException(status_code=404, detail="No account found with this email address.")
    elif req.intent == "signup":
        existing_user = db.query(models.User).filter(models.User.college_mail_id == recipient).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="User is already registered with this email address.")

    # Generate 6-digit OTP server-side using CSPRNG (secrets module)
    import secrets as _secrets
    code = str(_secrets.randbelow(900000) + 100000)  # 100000-999999
    # Store OTP with expiry
    _otp_store[recipient] = (code, time.time() + OTP_TTL_SECONDS)
    full_name  = (req.name or "").strip() or recipient.split("@")[0].replace(".", " ").replace("_", " ").title()

    subject    = "Action Required: Verify Your IIIT Kottayam Email - TRANSPO"

    # Resolve logo paths (co-located in email_assets/ alongside main.py)
    _here       = os.path.dirname(os.path.abspath(__file__))
    iiitk_path  = os.path.join(_here, "email_assets", "iiitk_logo.png")
    trendles_path = os.path.join(_here, "email_assets", "trendles_header.png")

    html_body = HTML_TEMPLATE.format(full_name=full_name, code=code)

    plain_fallback = (
        f"Dear {full_name},\n\n"
        f"Your TRANSPO email verification OTP is: {code}\n\n"
        f"This OTP is valid for 5 minutes. Do not share it with anyone.\n"
        f"If you did not request this, please ignore this email.\n\n"
        f"-- Trendles Team, IIIT Kottayam"
    )

    try:
        # outer: multipart/related so inline CID images are bundled
        msg_root = MIMEMultipart("related")
        msg_root["From"]    = f'"TRANSPO - IIIT Kottayam" <{SMTP_SENDER_EMAIL}>'
        msg_root["To"]      = recipient
        msg_root["Subject"] = subject

        # inner: multipart/alternative (plain + html)
        msg_alt = MIMEMultipart("alternative")
        msg_alt.attach(MIMEText(plain_fallback, "plain"))
        msg_alt.attach(MIMEText(html_body, "html"))
        msg_root.attach(msg_alt)

        # Attach IIIT Kottayam logo as CID
        if os.path.exists(iiitk_path):
            with open(iiitk_path, "rb") as f:
                img_iiitk = MIMEImage(f.read(), _subtype="png")
            img_iiitk.add_header("Content-ID", "<iiitk_logo>")
            img_iiitk.add_header("Content-Disposition", "inline", filename="iiitk_logo.png")
            msg_root.attach(img_iiitk)

        # Attach Trendles logo as CID
        if os.path.exists(trendles_path):
            with open(trendles_path, "rb") as f:
                img_trendles = MIMEImage(f.read(), _subtype="png")
            img_trendles.add_header("Content-ID", "<trendles_logo>")
            img_trendles.add_header("Content-Disposition", "inline", filename="trendles_logo.png")
            msg_root.attach(img_trendles)

        if not SMTP_SENDER_PASSWORD or SMTP_SENDER_PASSWORD.strip() == "":
            print(f"[SMTP WARNING] SMTP_SENDER_PASSWORD not configured.")
            print(f"*** FALLBACK OTP FOR {recipient}: {code} ***")
            return {
                "status": "unconfigured",
                "message": f"To receive physical emails from {SMTP_SENDER_EMAIL}, open backend/app/main.py and paste your 16-character Google App Password into SMTP_SENDER_PASSWORD."
            }

        # Try STARTTLS (port 587) first, fall back to SSL (port 465) if firewall blocks it
        def _try_send():
            try:
                with smtplib.SMTP(SMTP_SERVER, 587, timeout=10) as server:
                    server.starttls()
                    server.login(SMTP_SENDER_EMAIL, SMTP_SENDER_PASSWORD)
                    server.send_message(msg_root)
                    print(f"[SMTP SUCCESS] OTP sent via STARTTLS to {recipient}.")
                    return True
            except Exception as e587:
                print(f"[SMTP] Port 587 failed: {e587}. Trying SSL port 465...")
            try:
                with smtplib.SMTP_SSL(SMTP_SERVER, 465, timeout=10) as server:
                    server.login(SMTP_SENDER_EMAIL, SMTP_SENDER_PASSWORD)
                    server.send_message(msg_root)
                    print(f"[SMTP SUCCESS] OTP sent via SSL/465 to {recipient}.")
                    return True
            except Exception as e465:
                print(f"[SMTP] Port 465 also failed: {e465}")
                raise e465

        _try_send()
        return {"status": "success", "message": f"OTP successfully sent from {SMTP_SENDER_EMAIL} to {recipient}!"}

    except Exception as e:
        err_str = str(e)
        print(f"[SMTP ERROR] Failed to send email to {recipient}: {err_str}")
        return {"status": "error", "message": f"SMTP Delivery Failed: {err_str}"}


@app.post("/auth/reset-password/")
@limiter.limit("5/minute")
def reset_password(request: Request, req: schemas.PasswordResetRequest, db: Session = Depends(database.get_db)):
    email = req.college_mail_id.strip().lower()
    # ── Server-side OTP verification ──────────────────────────────────────────
    stored = _otp_store.get(email)
    if not stored:
        raise HTTPException(status_code=400, detail="No OTP was sent to this address. Please request a new one.")
    stored_code, expiry = stored
    if time.time() > expiry:
        _otp_store.pop(email, None)
        raise HTTPException(status_code=400, detail="OTP has expired. Please request a new one.")
    if not hmac_compare(req.otp_code.strip(), stored_code):
        raise HTTPException(status_code=400, detail="Invalid OTP. Please try again.")
    # OTP valid - consume it so it can't be reused
    _otp_store.pop(email, None)

    user = db.query(models.User).filter(models.User.college_mail_id == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="No account found with this email address.")
    user.password = hash_password(req.new_password)
    db.commit()
    return {"status": "success", "message": "Password successfully updated."}

@app.get("/users/{user_identifier}", response_model=schemas.UserResponse)
def get_user_profile(
    user_identifier: str,
    db: Session = Depends(database.get_db),
    current_user_email: str = Depends(get_current_user)
):
    clean_id = user_identifier.strip().lower()
    # Only allow a user to view their own profile (or admin)
    requesting_user = db.query(models.User).filter(models.User.college_mail_id == current_user_email).first()
    if clean_id != current_user_email and not (requesting_user and requesting_user.is_admin):
        raise HTTPException(status_code=403, detail="Access denied")
    user = db.query(models.User).filter(models.User.college_mail_id == clean_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# --- Admin Unified Verification Queue ---

@app.get("/admin/pending/", response_model=schemas.AdminRequestList)
def get_admin_pending_requests(
    db: Session = Depends(database.get_db),
    _admin: models.User = Depends(require_admin)
):
    """Fetch all unverified timing corrections and auto contact submissions - admin only."""
    feedbacks = db.query(models.Feedback).filter(models.Feedback.is_verified == False).order_by(models.Feedback.submitted_at.desc()).all()
    autos = db.query(models.AutoContact).filter(models.AutoContact.is_verified == False).order_by(models.AutoContact.submitted_at.desc()).all()
    
    # Enrich with user details if possible
    def serialize_fb(fb):
        return {
            "id": fb.id,
            "stop_from": fb.stop_from,
            "bus_time": fb.bus_time,
            "operator": fb.operator,
            "comment": fb.comment,
            "submitted_by": fb.submitted_by or "Anonymous",
            "is_verified": fb.is_verified,
            "submitted_at": fb.submitted_at
        }
    def serialize_auto(au):
        return {
            "id": au.id,
            "name": au.name,
            "phone": au.phone,
            "stand_location": au.stand_location,
            "submitted_by": au.submitted_by or "Anonymous",
            "is_verified": au.is_verified,
            "submitted_at": au.submitted_at
        }

    # Group feedbacks by bus_key
    from collections import defaultdict
    groups = defaultdict(list)
    for fb in feedbacks:
        key = f"{fb.stop_from}_{fb.bus_time}_{fb.operator or 'unknown'}"
        groups[key].append(serialize_fb(fb))

    feedback_groups = []
    for key, reqs in groups.items():
        first = reqs[0]
        feedback_groups.append({
            "bus_key": key,
            "stop_from": first["stop_from"],
            "bus_time": first["bus_time"],
            "operator": first["operator"],
            "requests": reqs
        })

    return {
        "feedbacks": [serialize_fb(f) for f in feedbacks], # Keep for backward compat
        "feedback_groups": feedback_groups,
        "autos": [serialize_auto(a) for a in autos]
    }

from fastapi.responses import StreamingResponse
import io
import csv

@app.get("/admin/export-feedback")
@limiter.limit("10/minute")
def export_feedback_csv(request: Request, _admin: models.User = Depends(require_admin), db: Session = Depends(database.get_db)):    
    """Export all feedback as CSV."""
    feedbacks = db.query(models.Feedback).order_by(models.Feedback.submitted_at.desc()).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Stop From", "Bus Time", "Operator", "Comment", "Submitted By", "Is Verified", "Submitted At"])
    
    for fb in feedbacks:
        writer.writerow([
            fb.id,
            fb.stop_from,
            fb.bus_time,
            fb.operator or "",
            fb.comment,
            fb.submitted_by or "Anonymous",
            fb.is_verified,
            fb.submitted_at.strftime("%Y-%m-%d %H:%M:%S") if fb.submitted_at else ""
        ])
        
    output.seek(0)
    response = StreamingResponse(output, media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=transpo_feedback.csv"
    return response

# --- Route & Schedule Endpoints ---

from .ksrtc_scraper import fetch_ksrtc_schedule

@app.get("/ksrtc/schedule")
def get_ksrtc_schedule(source: str, destination: str):
    """
    Fetches scheduled KSRTC buses between source and destination.
    Uses the scraper module to mock or intercept the official booking portal.
    """
    data = fetch_ksrtc_schedule(source, destination)
    return {"buses": data}


# --- Feedback & Timing Corrections Endpoints ---

@app.post("/feedback/", response_model=schemas.FeedbackResponse, status_code=201)
@limiter.limit("5/minute")
def submit_feedback(request: Request, feedback: schemas.FeedbackCreate, db: Session = Depends(database.get_db)):
    data = feedback.model_dump()
    data["is_verified"] = False
    db_feedback = models.Feedback(**data)
    db.add(db_feedback)
    db.commit()
    db.refresh(db_feedback)
    return db_feedback

@app.get("/users/{user_identifier}/submissions/", response_model=List[schemas.FeedbackResponse])
def get_user_submissions(
    user_identifier: str,
    db: Session = Depends(database.get_db),
    current_user_email: str = Depends(get_current_user)
):
    """Return all feedback/corrections submitted by a specific user. Users can only see their own."""
    clean_id = user_identifier.strip().lower()
    if clean_id != current_user_email:
        # Allow admins to view others
        req_user = db.query(models.User).filter(models.User.college_mail_id == current_user_email).first()
        if not req_user or not req_user.is_admin:
            raise HTTPException(status_code=403, detail="Access denied")
    items = (
        db.query(models.Feedback)
        .filter(models.Feedback.submitted_by == clean_id)
        .order_by(models.Feedback.submitted_at.desc())
        .limit(50)
        .all()
    )
    return items

@app.get("/feedback/", response_model=List[schemas.FeedbackResponse])
@limiter.limit("120/minute")
def get_feedback(request: Request, skip: int = 0, limit: int = Query(100, le=100), db: Session = Depends(database.get_db)):
    return db.query(models.Feedback).order_by(models.Feedback.submitted_at.desc()).offset(skip).limit(limit).all()

@app.put("/feedback/{feedback_id}/verify")
def verify_feedback(
    feedback_id: int,
    db: Session = Depends(database.get_db),
    _admin: models.User = Depends(require_admin)
):
    """Admin verifies a user's timing correction and awards +10 score points to the contributing student!"""
    db_fb = db.query(models.Feedback).filter(models.Feedback.id == feedback_id).first()
    if not db_fb:
        raise HTTPException(status_code=404, detail="Feedback request not found")
    
    if not db_fb.is_verified:
        db_fb.is_verified = True
        # Award +10 points to submitting student if logged in
        if db_fb.submitted_by:
            user = db.query(models.User).filter(models.User.college_mail_id == db_fb.submitted_by.strip().lower()).first()
            if user:
                user.score = (user.score or 0) + 10
        db.commit()
        db.refresh(db_fb)
    return {"message": "Verified correction and awarded +10 points!", "id": db_fb.id, "is_verified": True}

@app.delete("/feedback/{feedback_id}", status_code=204)
def delete_feedback(
    feedback_id: int,
    db: Session = Depends(database.get_db),
    _admin: models.User = Depends(require_admin)
):
    """Admin rejects or removes invalid feedback."""
    db_fb = db.query(models.Feedback).filter(models.Feedback.id == feedback_id).first()
    if not db_fb:
        raise HTTPException(status_code=404, detail="Feedback not found")
    db.delete(db_fb)
    db.commit()
    return None

# --- Auto Contacts Endpoints ---

@app.post("/autos/request/", response_model=schemas.AutoContactResponse, status_code=201)
@limiter.limit("3/minute")
def request_auto_contact(request: Request, auto: schemas.AutoContactCreate, db: Session = Depends(database.get_db)):
    """Public endpoint - rate-limited. Checks for duplicate phone/name before inserting."""
    phone_norm = normalize_phone(auto.phone)
    # ── Duplicate phone check ──
    existing = db.query(models.AutoContact).all()
    for ex in existing:
        if normalize_phone(ex.phone) == phone_norm:
            raise HTTPException(
                status_code=409,
                detail={
                    "error": "duplicate",
                    "message": f"A contact with this phone number already exists in our directory.",
                    "existing": {"name": ex.name, "stand_location": ex.stand_location, "is_verified": ex.is_verified}
                }
            )
    # ── Fuzzy name duplicate check (case-insensitive) ──
    name_lower = auto.name.strip().lower()
    for ex in existing:
        if ex.name.strip().lower() == name_lower:
            raise HTTPException(
                status_code=409,
                detail={
                    "error": "duplicate",
                    "message": f"A contact with this name already exists in our directory.",
                    "existing": {"name": ex.name, "stand_location": ex.stand_location, "is_verified": ex.is_verified}
                }
            )
    data = auto.model_dump()
    data["is_verified"] = False
    db_auto = models.AutoContact(**data)
    db.add(db_auto)
    db.commit()
    db.refresh(db_auto)
    return db_auto

@app.post("/autos/", response_model=schemas.AutoContactResponse, status_code=201)
def create_auto_contact(
    auto: schemas.AutoContactCreate,
    db: Session = Depends(database.get_db),
    _admin: models.User = Depends(require_admin)   # ← Admin-only direct add
):
    """Admin-only direct add (bypasses pending queue)."""
    db_auto = models.AutoContact(**auto.model_dump())
    db.add(db_auto)
    db.commit()
    db.refresh(db_auto)
    return db_auto

@app.get("/autos/", response_model=List[schemas.AutoContactResponse])
@limiter.limit("120/minute")
def get_auto_contacts(request: Request, verified: Optional[bool] = Query(True), skip: int = 0, limit: int = Query(100, le=100), db: Session = Depends(database.get_db)):
    """Returns verified autos by default. Pass ?verified=false to get unverified (admin use)."""
    query = db.query(models.AutoContact)
    if verified is not None:
        query = query.filter(models.AutoContact.is_verified == verified)
    return query.order_by(models.AutoContact.is_verified.desc(), models.AutoContact.id.asc()).offset(skip).limit(limit).all()

@app.put("/autos/{auto_id}/verify", response_model=schemas.AutoContactResponse)
def verify_auto_contact(
    auto_id: int,
    db: Session = Depends(database.get_db),
    _admin: models.User = Depends(require_admin)
):
    """Admin verifies a suggested auto contact and awards +10 score points to the contributing student!"""
    db_auto = db.query(models.AutoContact).filter(models.AutoContact.id == auto_id).first()
    if not db_auto:
        raise HTTPException(status_code=404, detail="Auto contact not found")
    
    if not db_auto.is_verified:
        db_auto.is_verified = True
        # Award +10 points to contributing user if logged in
        if db_auto.submitted_by:
            user = db.query(models.User).filter(models.User.college_mail_id == db_auto.submitted_by.strip().lower()).first()
            if user:
                user.score = (user.score or 0) + 10
        db.commit()
        db.refresh(db_auto)
    return db_auto

@app.delete("/autos/{auto_id}", status_code=204)
def delete_auto_contact(
    auto_id: int,
    db: Session = Depends(database.get_db),
    _admin: models.User = Depends(require_admin)
):
    db_auto = db.query(models.AutoContact).filter(models.AutoContact.id == auto_id).first()
    if not db_auto:
        raise HTTPException(status_code=404, detail="Auto contact not found")
    db.delete(db_auto)
    db.commit()
    return None

@app.post("/autos/{auto_id}/report-no-wa", response_model=schemas.AutoContactResponse)
@limiter.limit("5/minute")
def report_auto_no_wa(
    request: Request,
    auto_id: int,
    db: Session = Depends(database.get_db)
):
    """User reports that this auto does not have WhatsApp."""
    db_auto = db.query(models.AutoContact).filter(models.AutoContact.id == auto_id).first()
    if not db_auto:
        raise HTTPException(status_code=404, detail="Auto contact not found")
    
    db_auto.has_whatsapp = False
    db.commit()
    db.refresh(db_auto)
    return db_auto

# --- Cab Drivers Endpoints ---

@app.post("/cabs/", response_model=schemas.CabDriverResponse, status_code=201)
@limiter.limit("3/minute")
def create_cab_driver(request: Request, cab: schemas.CabDriverCreate, db: Session = Depends(database.get_db)):
    """Submit a new cab driver. Checks for duplicate phone number before inserting."""
    phone_norm = normalize_phone(cab.phone)
    existing = db.query(models.CabDriver).all()
    for ex in existing:
        if normalize_phone(ex.phone) == phone_norm:
            raise HTTPException(
                status_code=409,
                detail={
                    "error": "duplicate",
                    "message": "A cab driver with this phone number already exists in our directory.",
                    "existing": {"name": ex.name, "base_location": ex.base_location}
                }
            )
    db_cab = models.CabDriver(**cab.model_dump())
    db.add(db_cab)
    db.commit()
    db.refresh(db_cab)
    return db_cab

@app.get("/cabs/", response_model=List[schemas.CabDriverResponse])
@limiter.limit("120/minute")
def get_cab_drivers(request: Request, skip: int = 0, limit: int = Query(100, le=100), db: Session = Depends(database.get_db)):
    return db.query(models.CabDriver).offset(skip).limit(limit).all()

@app.delete("/cabs/{cab_id}", status_code=204)
def delete_cab_driver(
    cab_id: int,
    db: Session = Depends(database.get_db),
    _admin: models.User = Depends(require_admin)
):
    db_cab = db.query(models.CabDriver).filter(models.CabDriver.id == cab_id).first()
    if not db_cab:
        raise HTTPException(status_code=404, detail="Cab driver not found")
    db.delete(db_cab)
    db.commit()
    return None

@app.post("/cabs/{cab_id}/report-no-wa", response_model=schemas.CabDriverResponse)
@limiter.limit("5/minute")
def report_cab_no_wa(
    request: Request,
    cab_id: int,
    db: Session = Depends(database.get_db)
):
    """User reports that this cab does not have WhatsApp."""
    db_cab = db.query(models.CabDriver).filter(models.CabDriver.id == cab_id).first()
    if not db_cab:
        raise HTTPException(status_code=404, detail="Cab driver not found")
    
    db_cab.has_whatsapp = False
    db.commit()
    db.refresh(db_cab)
    return db_cab


# =============================================================================
# BUS STARS - Community Reliability Voting
# =============================================================================

@app.post("/bus-stars/", response_model=schemas.BusStarResponse)
@limiter.limit("20/minute")
def toggle_bus_star(
    request: Request,
    payload: schemas.BusStarToggle,
    db: Session = Depends(database.get_db)
):
    """
    Toggle a reliability star for a bus trip.
    If user already voted today → remove the vote (un-star).
    If user hasn't voted today → add the vote (star).
    Stars are scoped to today's date (daily reset).
    """
    today = date.today()
    bus_key = payload.bus_key.strip().lower()
    email = payload.user_email.strip().lower()

    # Check if user already voted today
    existing_vote = (
        db.query(models.BusStar)
        .filter(
            models.BusStar.bus_key == bus_key,
            models.BusStar.user_email == email,
            models.BusStar.star_date == today
        )
        .first()
    )

    user = db.query(models.User).filter(models.User.college_mail_id == email).first()
    points = int((payload.distance_km or 0.0) * 192)

    if existing_vote:
        # Toggle off - remove the vote and points
        db.delete(existing_vote)
        if user:
            user.score = max(0, (user.score or 0) - points)
        db.commit()
        user_voted = False
    else:
        # Toggle on - add the vote and points
        new_star = models.BusStar(bus_key=bus_key, user_email=email, star_date=today)
        db.add(new_star)
        if user:
            user.score = (user.score or 0) + points
        db.commit()
        user_voted = True

    # Count total stars for this bus today
    count = (
        db.query(models.BusStar)
        .filter(models.BusStar.bus_key == bus_key, models.BusStar.star_date == today)
        .count()
    )
    return {"bus_key": bus_key, "count": count, "user_voted": user_voted}


@app.get("/bus-stars/today/", response_model=schemas.BusStarCountMap)
@limiter.limit("120/minute")
def get_todays_star_counts(request: Request, db: Session = Depends(database.get_db)):
    """
    Returns a map of bus_key → total star count for today.
    Used by the frontend to show community reliability counts on bus cards.
    """
    today = date.today()
    rows = db.query(models.BusStar).filter(models.BusStar.star_date == today).all()
    stars: Dict[str, int] = {}
    for row in rows:
        stars[row.bus_key] = stars.get(row.bus_key, 0) + 1
    return {"date": str(today), "stars": stars}


@app.get("/bus-stars/{bus_key}/", response_model=schemas.BusStarResponse)
@limiter.limit("120/minute")
def get_star_for_key(
    request: Request,
    bus_key: str,
    user_email: Optional[str] = Query(None),
    roll_number: Optional[str] = Query(None),
    db: Session = Depends(database.get_db)
):
    """Get star count for a single bus key and whether the given user voted."""
    today = date.today()
    key = bus_key.strip().lower()
    count = (
        db.query(models.BusStar)
        .filter(models.BusStar.bus_key == key, models.BusStar.star_date == today)
        .count()
    )
    user_voted = False
    target_email = (user_email or roll_number or "").strip().lower()
    if target_email:
        user_voted = (
            db.query(models.BusStar)
            .filter(
                models.BusStar.bus_key == key,
                models.BusStar.user_email == target_email,
                models.BusStar.star_date == today
            )
            .first()
        ) is not None
    return {"bus_key": key, "count": count, "user_voted": user_voted}


# =============================================================================
# ISSUE REPORTS - General User Feedback & Bug Reports
# =============================================================================

def send_issue_notification_email(db_issue, db: Session):
    try:
        from .support import SupportContact
        contacts = db.query(SupportContact).filter(SupportContact.is_active == True).all()
        recipients = [c.email for c in contacts if c.email]
        if not recipients:
            return
            
        subject = f"[Transpo Alert] New Issue Reported: {db_issue.category}"
        body = f"Hello Support Team,\n\nA new issue has been reported on the Transpo platform.\n\nCategory: {db_issue.category}\nSubmitted By: {db_issue.submitted_by or 'Anonymous'}\n\nMessage:\n{db_issue.message}\n\n--\nTrendles Automated System"
        
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = f'"TRANSPO Alerts" <{SMTP_SENDER_EMAIL}>'
        msg['To'] = ", ".join(recipients)
        
        if not SMTP_SENDER_PASSWORD:
            return
            
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=15) as server:
            server.starttls()
            server.login(SMTP_SENDER_EMAIL, SMTP_SENDER_PASSWORD)
            server.send_message(msg)
    except Exception as e:
        print(f"Failed to send issue notification email: {e}")

@app.post("/issues/", response_model=schemas.IssueResponse, status_code=201)
@limiter.limit("3/minute")
def submit_issue(request: Request, issue: schemas.IssueCreate, db: Session = Depends(database.get_db)):
    """Submit a general issue or feedback report. Available to all users (no auth required)."""
    valid_categories = {"Bug", "Wrong Schedule", "UI", "Missing Route", "Other"}
    if issue.category not in valid_categories:
        raise HTTPException(status_code=400, detail=f"Category must be one of: {', '.join(sorted(valid_categories))}")
    db_issue = models.IssueReport(
        category=issue.category,
        message=strip_html(issue.message.strip()),
        submitted_by=issue.submitted_by,
        status="open"
    )
    db.add(db_issue)
    db.commit()
    db.refresh(db_issue)
    
    # Send email notification in the background (or synchronously here)
    send_issue_notification_email(db_issue, db)
    
    return db_issue


@app.get("/issues/", response_model=List[schemas.IssueResponse])
@limiter.limit("30/minute")
def get_issues(
    request: Request,
    skip: int = 0,
    limit: int = Query(50, le=50),
    db: Session = Depends(database.get_db),
    _admin: models.User = Depends(require_admin)
):
    return db.query(models.IssueReport).order_by(models.IssueReport.submitted_at.desc()).offset(skip).limit(limit).all()

@app.get("/stats/community-score")
@limiter.limit("60/minute")
def get_community_score(request: Request, db: Session = Depends(database.get_db)):
    """Returns the total CO2 saved (sum of all user scores)."""
    total = db.query(func.sum(models.User.score)).scalar() or 0
    return {"total_score": int(total)}

# =============================================================================
# POOLING / COMMUNITY SECTION
# =============================================================================

@app.post("/pools/", response_model=schemas.PoolRequestResponse, status_code=201)
@limiter.limit("5/minute")
def create_pool(
    request: Request,
    pool: schemas.PoolRequestCreate,
    email: Optional[str] = Query(None),
    roll_number: Optional[str] = Query(None),
    db: Session = Depends(database.get_db)
):
    """Create a new pool request."""
    creator_email = (email or roll_number or "").strip().lower()
    if not creator_email:
        raise HTTPException(status_code=400, detail="User email is required")

    # Check if user already has an active pool
    existing_pool = db.query(models.PoolRequest).filter(
        models.PoolRequest.creator == creator_email,
        models.PoolRequest.is_active == True
    ).first()
    if existing_pool:
        raise HTTPException(status_code=400, detail="You already have an active pool. Please avoid creating colliding trip plans that create confusion.")

    db_pool = models.PoolRequest(
        creator=creator_email,
        origin=pool.origin.strip(),
        destination=pool.destination.strip(),
        vehicle_type=pool.vehicle_type.strip(),
        people_required=pool.people_required,
        departure_date=pool.departure_date.strip(),
        departure_time=pool.departure_time.strip(),
        distance_km=pool.distance_km,
        total_price=pool.total_price,
        driver_phone=pool.driver_phone.strip() if pool.driver_phone else None,
    )
    db.add(db_pool)
    db.commit()
    db.refresh(db_pool)

    # Notify everyone else
    send_push_notification_to_all(
        title="New Community Pool",
        body=f"Someone is traveling from {db_pool.origin} to {db_pool.destination}. Join them to save CO₂!",
        db=db,
        exclude_email=creator_email
    )

    return db_pool

@app.get("/pools/", response_model=List[schemas.PoolRequestResponse])
@limiter.limit("30/minute")
def get_pools(request: Request, db: Session = Depends(database.get_db)):
    """Get all active pool requests with their interests and chats."""
    # We only show pools created in the last 24 hours to keep it clean
    yesterday = datetime.utcnow() - timedelta(days=1)
    pools = db.query(models.PoolRequest).filter(
        models.PoolRequest.is_active == True,
        models.PoolRequest.created_at >= yesterday
    ).order_by(models.PoolRequest.created_at.desc()).all()

    active_pools = []
    now = datetime.now()
    
    for pool in list(pools):
        # Auto-delete expired pools (60 mins grace period)
        try:
            pool_dt = datetime.strptime(f"{pool.departure_date} {pool.departure_time}", "%Y-%m-%d %H:%M")
            if now > pool_dt + timedelta(minutes=60):
                pool.is_active = False
                db.commit()
                continue
        except Exception:
            pass

        creator_user = db.query(models.User).filter(models.User.college_mail_id == pool.creator).first()
        pool_dict = {
            "id": pool.id,
            "origin": pool.origin,
            "destination": pool.destination,
            "vehicle_type": pool.vehicle_type,
            "people_required": pool.people_required,
            "departure_date": pool.departure_date,
            "departure_time": pool.departure_time,
            "distance_km": pool.distance_km,
            "total_price": pool.total_price,
            "driver_phone": pool.driver_phone,
            "created_at": pool.created_at,
            "is_active": pool.is_active,
            "creator": pool.creator,
            "creator_name": creator_user.full_name if creator_user else None,
            "creator_phone": creator_user.phone_number if creator_user else None,
            "chats": pool.chats,
            "interests": []
        }
        
        for interest in pool.interests:
            user = db.query(models.User).filter(models.User.college_mail_id == interest.user_email).first()
            pool_dict["interests"].append({
                "id": interest.id,
                "user_email": interest.user_email,
                "status": interest.status,
                "joined_at": interest.joined_at,
                "user_name": user.full_name if user else None,
                "user_phone": user.phone_number if user else None
            })
            
        active_pools.append(pool_dict)

    return active_pools

@app.post("/pools/{pool_id}/interest", response_model=schemas.PoolInterestResponse)
@limiter.limit("20/minute")
def toggle_pool_interest(
    request: Request,
    pool_id: int,
    email: Optional[str] = Query(None),
    roll_number: Optional[str] = Query(None),
    db: Session = Depends(database.get_db)
):
    """Toggle interest for a user in a specific pool."""
    pool = db.query(models.PoolRequest).filter(models.PoolRequest.id == pool_id).first()
    if not pool:
        raise HTTPException(status_code=404, detail="Pool not found")
        
    user_email = (email or roll_number or "").strip().lower()
    if not user_email:
        raise HTTPException(status_code=400, detail="User email is required")

    existing = db.query(models.PoolInterest).filter(
        models.PoolInterest.pool_id == pool_id,
        models.PoolInterest.user_email == user_email
    ).first()
    
    if existing:
        db.delete(existing)
        db.commit()
        return schemas.PoolInterestResponse(id=existing.id, user_email=user_email, joined_at=existing.joined_at)
        
    interest = models.PoolInterest(pool_id=pool_id, user_email=user_email)
    db.add(interest)
    db.commit()
    db.refresh(interest)
    
    # Send targeted push notification to pool creator
    if pool.creator and pool.creator != user_email:
        requester_user = db.query(models.User).filter(models.User.college_mail_id == user_email).first()
        req_name = requester_user.full_name if requester_user else user_email.split("@")[0].upper()
        send_push_notification(
            pool.creator,
            "New Pool Request",
            f"{req_name} wants to join your trip to {pool.destination}!",
            db
        )
        
    return interest

class PoolInterestUpdate(BaseModel):
    status: str

@app.put("/pools/{pool_id}/interest/{target_email}", response_model=schemas.PoolInterestResponse)
@limiter.limit("20/minute")
def update_pool_interest_status(
    request: Request,
    pool_id: int,
    target_email: str,
    update_data: PoolInterestUpdate,
    email: Optional[str] = Query(None),
    roll_number: Optional[str] = Query(None),
    db: Session = Depends(database.get_db)
):
    """Creator accepts or rejects a user."""
    pool = db.query(models.PoolRequest).filter(models.PoolRequest.id == pool_id).first()
    if not pool:
        raise HTTPException(status_code=404, detail="Pool not found")
        
    caller_email = (email or roll_number or "").strip().lower()
    if pool.creator.lower() != caller_email:
        raise HTTPException(status_code=403, detail="Only the creator can manage interests")
        
    interest = db.query(models.PoolInterest).filter(
        models.PoolInterest.pool_id == pool_id,
        models.PoolInterest.user_email == target_email.strip().lower()
    ).first()
    
    if not interest:
        raise HTTPException(status_code=404, detail="Interest not found")
        
    if update_data.status not in ["accepted", "rejected", "pending"]:
        raise HTTPException(status_code=400, detail="Invalid status")
        
    interest.status = update_data.status
    db.commit()
    db.refresh(interest)
    
    if update_data.status == "accepted":
        # Send targeted push notification to accepted user
        creator_user = db.query(models.User).filter(models.User.college_mail_id == pool.creator).first()
        creator_name = creator_user.full_name if creator_user else pool.creator.split("@")[0].upper()
        send_push_notification(
            interest.user_email,
            "Pool Request Accepted",
            f"{creator_name} accepted your request to join the trip to {pool.destination}!",
            db
        )
        
    return interest

@app.post("/pools/{pool_id}/chat", response_model=schemas.PoolChatResponse)
@limiter.limit("30/minute")
def add_pool_chat(
    request: Request,
    pool_id: int,
    chat: schemas.PoolChatCreate,
    email: Optional[str] = Query(None),
    roll_number: Optional[str] = Query(None),
    db: Session = Depends(database.get_db)
):
    """Add a chat message to a pool."""
    pool = db.query(models.PoolRequest).filter(models.PoolRequest.id == pool_id).first()
    if not pool:
        raise HTTPException(status_code=404, detail="Pool not found")
        
    user_email = (email or roll_number or "").strip().lower()
    if not user_email:
        raise HTTPException(status_code=400, detail="User email is required")

    db_chat = models.PoolChat(
        pool_id=pool_id,
        user_email=user_email,
        message=chat.message.strip()
    )
    db.add(db_chat)
    db.commit()
    db.refresh(db_chat)
    return db_chat

@app.delete("/pools/{pool_id}", status_code=204)
@limiter.limit("5/minute")
def close_pool(
    request: Request,
    pool_id: int,
    email: Optional[str] = Query(None),
    roll_number: Optional[str] = Query(None),
    db: Session = Depends(database.get_db)
):
    """Close or delete a pool. Only the creator can do this."""
    pool = db.query(models.PoolRequest).filter(models.PoolRequest.id == pool_id).first()
    if not pool:
        raise HTTPException(status_code=404, detail="Pool not found")
        
    caller_email = (email or roll_number or "").strip().lower()
    if pool.creator.lower() != caller_email:
        raise HTTPException(status_code=403, detail="Only the creator can close this pool")
        
    pool.is_active = False
    db.commit()
    return None

@app.post("/pools/{pool_id}/start")
@limiter.limit("5/minute")
def start_pool_journey(
    request: Request,
    pool_id: int,
    email: Optional[str] = Query(None),
    roll_number: Optional[str] = Query(None),
    db: Session = Depends(database.get_db)
):
    """Creator clicks Start Journey: awards CO2 points and archives pool."""
    pool = db.query(models.PoolRequest).filter(models.PoolRequest.id == pool_id).first()
    if not pool:
        raise HTTPException(status_code=404, detail="Pool not found")
        
    caller_email = (email or roll_number or "").strip().lower()
    if pool.creator.lower() != caller_email:
        raise HTTPException(status_code=403, detail="Only the creator can start this pool")
        
    if not pool.is_active:
        raise HTTPException(status_code=400, detail="Pool is already inactive")
        
    pool.is_active = False
    
    # Dynamic CO2 Logic based on accepted passengers
    accepted_interests = [i for i in pool.interests if i.status == "accepted"]
    total_passengers = 1 + len(accepted_interests) # creator + accepted
    
    distance = pool.distance_km or 0.0
    baseline_per_person = 0
    actual_per_person = 0
    
    vehicle_type = (pool.vehicle_type or "").lower()
    if vehicle_type == "cab":
        baseline_per_person = 151
        actual_per_person = 151 / total_passengers
    else: # Default to Auto
        baseline_per_person = 60
        actual_per_person = 60 / total_passengers
        
    co2_saved_per_person = max(0, baseline_per_person - actual_per_person)
    points = int(distance * co2_saved_per_person)

    if points > 0:
        creator_user = db.query(models.User).filter(models.User.college_mail_id == pool.creator).first()
        if creator_user:
            creator_user.score = (creator_user.score or 0) + points
            
        for interest in accepted_interests:
            participant = db.query(models.User).filter(models.User.college_mail_id == interest.user_email).first()
            if participant:
                participant.score = (participant.score or 0) + points
                
    db.commit()
    return {"message": "Journey started and CO2 points awarded", "points": points}

@app.get("/users/{user_identifier}/pools/history", response_model=List[schemas.PoolRequestResponse])
@limiter.limit("20/minute")
def get_user_pool_history(
    request: Request,
    user_identifier: str,
    db: Session = Depends(database.get_db)
):
    """Get inactive (archived) pools where the user was the creator or a participant."""
    user_email = user_identifier.strip().lower()
    
    # Pools created by user
    created_pools = db.query(models.PoolRequest).filter(
        models.PoolRequest.creator == user_email,
        models.PoolRequest.is_active == False
    ).all()
    
    # Pools where user participated
    participated_interests = db.query(models.PoolInterest).filter(
        models.PoolInterest.user_email == user_email,
        models.PoolInterest.status == "accepted"
    ).all()
    
    participated_pool_ids = [i.pool_id for i in participated_interests]
    
    participated_pools = db.query(models.PoolRequest).filter(
        models.PoolRequest.id.in_(participated_pool_ids),
        models.PoolRequest.is_active == False,
        models.PoolRequest.creator != user_email
    ).all()
    
    all_history = created_pools + participated_pools
    all_history.sort(key=lambda x: x.created_at, reverse=True)
    
    # Construct identical dict response as get_pools
    history_pools = []
    for pool in all_history:
        creator_user = db.query(models.User).filter(models.User.college_mail_id == pool.creator).first()
        pool_dict = {
            "id": pool.id,
            "origin": pool.origin,
            "destination": pool.destination,
            "vehicle_type": pool.vehicle_type,
            "people_required": pool.people_required,
            "departure_date": pool.departure_date,
            "departure_time": pool.departure_time,
            "distance_km": pool.distance_km,
            "total_price": pool.total_price,
            "driver_phone": pool.driver_phone,
            "created_at": pool.created_at,
            "is_active": pool.is_active,
            "creator": pool.creator,
            "creator_name": creator_user.full_name if creator_user else None,
            "creator_phone": creator_user.phone_number if creator_user else None,
            "chats": pool.chats,
            "interests": []
        }
        for interest in pool.interests:
            user = db.query(models.User).filter(models.User.college_mail_id == interest.user_email).first()
            pool_dict["interests"].append({
                "id": interest.id,
                "user_email": interest.user_email,
                "status": interest.status,
                "joined_at": interest.joined_at,
                "user_name": user.full_name if user else None,
                "user_phone": user.phone_number if user else None
            })
        history_pools.append(pool_dict)

    return history_pools

# --- Rewards ---
@app.post("/rewards/calculate", response_model=schemas.TripRewardResponse)
def calculate_trip_reward(
    req: schemas.RewardCalculationRequest,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(database.get_db)
):
    """Calculate and award points for a completed trip"""
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    # Get config for actual vehicle
    vehicle_cfg = rewards.VEHICLE_CONFIG.get(req.vehicle_type)
    if not vehicle_cfg:
        raise HTTPException(status_code=400, detail=f"Unknown vehicle type: {req.vehicle_type}")
        
    # Get config for baseline
    baseline_cfg = rewards.VEHICLE_CONFIG.get(req.baseline_mode)
    if not baseline_cfg:
        raise HTTPException(status_code=400, detail=f"Unknown baseline mode: {req.baseline_mode}")
        
    if req.mode == "bus":
        res = rewards.calculate_bus_saving(
            distance_km=req.actual_route_distance,
            solo_mileage_kmpl=baseline_cfg["mileage_kmpl"],
            solo_fuel_type=baseline_cfg["fuel"],
            bus_mileage_kmpl=vehicle_cfg["mileage_kmpl"],
            bus_occupancy=req.occupancy
        )
        fuel_l = 0.0 # calculate_bus_saving doesn't return fuel atm but we can store 0
    else:
        res = rewards.calculate_shared_saving(
            baseline_distance_km=req.baseline_distance,
            baseline_mileage_kmpl=baseline_cfg["mileage_kmpl"],
            baseline_fuel_type=baseline_cfg["fuel"],
            route_distance_km=req.actual_route_distance,
            vehicle_mileage_kmpl=vehicle_cfg["mileage_kmpl"],
            vehicle_fuel_type=vehicle_cfg["fuel"],
            occupancy=req.occupancy
        )
        
    # Award points to user
    current_user.score = (current_user.score or 0) + res["points"]
    
    # Create audit record
    reward_record = models.TripReward(
        pool_id=req.pool_id,
        user_email=current_user.college_mail_id,
        mode=req.mode,
        baseline_mode=req.baseline_mode,
        baseline_distance=req.baseline_distance,
        actual_route_distance=req.actual_route_distance,
        vehicle_type=req.vehicle_type,
        fuel_type=vehicle_cfg["fuel"],
        mileage=vehicle_cfg["mileage_kmpl"],
        occupancy=req.occupancy,
        baseline_co2_g=res["baseline_co2_g"],
        actual_co2_g=res["actual_co2_g"],
        co2_saved_g=res["co2_saved_g"],
        points_awarded=res["points"]
    )
    
    db.add(reward_record)
    db.commit()
    db.refresh(reward_record)
    
    return reward_record
