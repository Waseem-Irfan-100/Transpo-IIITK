"""
Load support contacts from a JSON file (replaces the table contents, safe to re-run).
    cd backend
    python -m app.seed_support support_contacts.json
"""
import json, sys
from .database import Base, engine, SessionLocal
from .support import SupportContact

def main(path):
    data = json.load(open(path, encoding="utf-8"))
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        db.query(SupportContact).delete()
        for i, c in enumerate(data):
            db.add(SupportContact(
                name=c["name"], role=c.get("role"), phone=c.get("phone"), email=c.get("email"),
                photo_url=c.get("photo_url"), has_whatsapp=c.get("has_whatsapp", True), sort_order=i))
        db.commit()
        print(f"loaded {len(data)} support contacts")
    finally:
        db.close()

if __name__ == "__main__":
    main(sys.argv[1])
