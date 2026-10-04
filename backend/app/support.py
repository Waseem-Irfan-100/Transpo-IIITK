"""Support contacts shown in the 3D carousel.   GET /support/contacts"""
import json
import os
from typing import List, Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy import Boolean, Column, Integer, String
from sqlalchemy.orm import Session

from .database import Base, SessionLocal, engine, get_db

# source of truth for the team list (repo root)
CONTACTS_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "support_contacts.json")


class SupportContact(Base):
    __tablename__ = "support_contacts"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    role = Column(String, nullable=True)            # e.g. "Transpo lead", "Bus timings"
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    photo_url = Column(String, nullable=True)       # "/support/aman.jpg" (file in web/public/support) or full URL
    has_whatsapp = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)


class SupportContactOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    role: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    photo_url: Optional[str] = None
    has_whatsapp: bool = True


def _sync_contacts():
    """Create the table if missing and mirror support_contacts.json into it."""
    Base.metadata.create_all(bind=engine, tables=[SupportContact.__table__])
    if not os.path.exists(CONTACTS_JSON):
        return
    try:
        with open(CONTACTS_JSON, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        print(f"[support] could not read {CONTACTS_JSON}: {e}")
        return
    db = SessionLocal()
    try:
        db.query(SupportContact).delete()
        for i, c in enumerate(data):
            db.add(SupportContact(
                name=c["name"], role=c.get("role"), phone=c.get("phone"),
                email=(c.get("email") or "").strip().lower() or None,
                photo_url=c.get("photo_url"), has_whatsapp=c.get("has_whatsapp", True), sort_order=i))
        db.commit()
    finally:
        db.close()


_sync_contacts()

router = APIRouter(prefix="/support", tags=["support"])


@router.get("/contacts", response_model=List[SupportContactOut])
def list_contacts(db: Session = Depends(get_db)):
    return (db.query(SupportContact)
              .filter(SupportContact.is_active == True)          # noqa: E712
              .order_by(SupportContact.sort_order, SupportContact.id).all())
