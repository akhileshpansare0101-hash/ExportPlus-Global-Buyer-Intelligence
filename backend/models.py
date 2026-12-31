from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from database import Base


def utcnow():
    return datetime.now(timezone.utc)


class Buyer(Base):
    __tablename__ = "buyers"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(200), nullable=False, index=True)
    contact_person = Column(String(150), nullable=False, default="")
    country = Column(String(100), nullable=False, index=True)
    city = Column(String(100), nullable=False, default="")
    product_category = Column(String(150), nullable=False, index=True)
    business_website = Column(String(300), nullable=False, default="")
    email = Column(String(200), nullable=False, default="", index=True)
    phone = Column(String(60), nullable=False, default="")
    linkedin_url = Column(String(300), nullable=False, default="")
    discovery_source = Column(String(100), nullable=False, index=True, default="Google")
    email_verification_status = Column(String(40), nullable=False, index=True, default="Unverified")
    verification_note = Column(String(255), nullable=False, default="")
    outreach_status = Column(String(50), nullable=False, index=True, default="Not Contacted")
    follow_up_date = Column(String(20), nullable=True, index=True)
    notes = Column(Text, nullable=False, default="")
    is_demo = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    outreach_logs = relationship("OutreachLog", back_populates="buyer", cascade="all, delete-orphan")


class ApiConnection(Base):
    __tablename__ = "api_connections"

    id = Column(Integer, primary_key=True, index=True)
    provider_name = Column(String(120), nullable=False, unique=True)
    category = Column(String(80), nullable=False, default="Trade Data")
    base_url = Column(String(300), nullable=False, default="")
    env_key_name = Column(String(100), nullable=False, default="")
    api_key_preview = Column(String(100), nullable=False, default="")
    is_enabled = Column(Boolean, nullable=False, default=True)
    status = Column(String(50), nullable=False, default="Demo Mode")
    notes = Column(Text, nullable=False, default="")
    last_checked = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)


class ApiImportLog(Base):
    __tablename__ = "api_import_logs"

    id = Column(Integer, primary_key=True, index=True)
    provider_name = Column(String(120), nullable=False)
    query_product = Column(String(150), nullable=False, default="")
    query_country = Column(String(100), nullable=False, default="")
    mode = Column(String(30), nullable=False, default="demo")
    fetched_count = Column(Integer, nullable=False, default=0)
    imported_count = Column(Integer, nullable=False, default=0)
    duplicate_count = Column(Integer, nullable=False, default=0)
    invalid_count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=utcnow)


class EmailTemplate(Base):
    __tablename__ = "email_templates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, unique=True)
    category = Column(String(80), nullable=False, default="Initial Outreach")
    subject = Column(String(255), nullable=False)
    body = Column(Text, nullable=False)
    is_demo = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)


class OutreachLog(Base):
    __tablename__ = "outreach_logs"

    id = Column(Integer, primary_key=True, index=True)
    buyer_id = Column(Integer, ForeignKey("buyers.id", ondelete="CASCADE"), nullable=False, index=True)
    template_id = Column(Integer, ForeignKey("email_templates.id", ondelete="SET NULL"), nullable=True)
    channel = Column(String(50), nullable=False, default="Draft / Export")
    subject = Column(String(255), nullable=False, default="")
    status = Column(String(50), nullable=False, default="Drafted")
    notes = Column(Text, nullable=False, default="")
    sent_at = Column(DateTime, nullable=False, default=utcnow)

    buyer = relationship("Buyer", back_populates="outreach_logs")
