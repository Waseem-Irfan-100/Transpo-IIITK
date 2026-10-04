"""Support contacts shown in the 3D carousel.   GET /support/contacts"""
from typing import List, Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy import Boolean, Column, Integer, String
from sqlalchemy.orm import Session

from .database import Base, get_db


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


router = APIRouter(prefix="/support", tags=["support"])


@router.get("/contacts", response_model=List[SupportContactOut])
def list_contacts(db: Session = Depends(get_db)):
    return (db.query(SupportContact)
              .filter(SupportContact.is_active == True)          # noqa: E712
              .order_by(SupportContact.sort_order, SupportContact.id).all())
