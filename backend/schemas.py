from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

DISCOVERY_SOURCES = [
    "API Discovery",
    "Google",
    "LinkedIn",
    "Facebook",
    "ImportYeti",
    "Trade Directory",
    "Company Website",
]

EMAIL_VERIFICATION_STATUSES = [
    "Verified",
    "Unverified",
    "Invalid",
    "Pending",
]

OUTREACH_STATUSES = [
    "Not Contacted",
    "Drafted",
    "Sent",
    "Follow-Up Needed",
    "Replied",
    "Interested",
    "Not Interested",
]

PRODUCT_CATEGORIES = [
    "Textiles & Apparel",
    "Spices & Herbs",
    "Basmati Rice & Grains",
    "Organic Tea & Coffee",
    "Handicrafts & Home Decor",
    "Leather Goods",
    "Engineering & Auto Parts",
    "Pharmaceuticals & Nutraceuticals",
    "Ayurvedic Products",
    "Gems & Jewelry",
]


class BuyerBase(BaseModel):
    company_name: str = Field(..., min_length=1, max_length=200)
    contact_person: str = Field(default="", max_length=150)
    country: str = Field(..., min_length=1, max_length=100)
    city: str = Field(default="", max_length=100)
    product_category: str = Field(..., min_length=1, max_length=150)
    business_website: str = Field(default="", max_length=300)
    email: str = Field(default="", max_length=200)
    phone: str = Field(default="", max_length=60)
    linkedin_url: str = Field(default="", max_length=300)
    discovery_source: str = Field(default="Google", max_length=100)
    email_verification_status: str = Field(default="Unverified", max_length=40)
    verification_note: str = Field(default="", max_length=255)
    outreach_status: str = Field(default="Not Contacted", max_length=50)
    follow_up_date: Optional[str] = Field(default=None, max_length=20)
    notes: str = Field(default="")
    is_demo: bool = Field(default=False)


class BuyerCreate(BuyerBase):
    pass


class BuyerUpdate(BaseModel):
    company_name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    contact_person: Optional[str] = Field(default=None, max_length=150)
    country: Optional[str] = Field(default=None, min_length=1, max_length=100)
    city: Optional[str] = Field(default=None, max_length=100)
    product_category: Optional[str] = Field(default=None, min_length=1, max_length=150)
    business_website: Optional[str] = Field(default=None, max_length=300)
    email: Optional[str] = Field(default=None, max_length=200)
    phone: Optional[str] = Field(default=None, max_length=60)
    linkedin_url: Optional[str] = Field(default=None, max_length=300)
    discovery_source: Optional[str] = Field(default=None, max_length=100)
    email_verification_status: Optional[str] = Field(default=None, max_length=40)
    verification_note: Optional[str] = Field(default=None, max_length=255)
    outreach_status: Optional[str] = Field(default=None, max_length=50)
    follow_up_date: Optional[str] = Field(default=None, max_length=20)
    notes: Optional[str] = None
    is_demo: Optional[bool] = None


class BuyerOut(BuyerBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class BuyerListResponse(BaseModel):
    items: List[BuyerOut]
    total: int
    page: int
    page_size: int
    total_pages: int


class ApiConnectionUpdate(BaseModel):
    base_url: Optional[str] = None
    api_key_input: Optional[str] = None
    is_enabled: Optional[bool] = None
    notes: Optional[str] = None


class ApiConnectionOut(BaseModel):
    id: int
    provider_name: str
    category: str
    base_url: str
    env_key_name: str
    api_key_preview: str
    is_enabled: bool
    status: str
    notes: str
    is_live_connected: bool = False
    last_checked: Optional[datetime] = None
    updated_at: datetime

    class Config:
        from_attributes = True


class ApiSearchRequest(BaseModel):
    provider_name: str = "ImportYeti API"
    product_category: str = "Spices & Herbs"
    country: str = "United States"
    limit: int = Field(default=8, ge=1, le=20)


class ApiImportCandidate(BaseModel):
    company_name: str
    contact_person: str = ""
    country: str
    city: str = ""
    product_category: str
    business_website: str = ""
    email: str = ""
    phone: str = ""
    linkedin_url: str = ""
    discovery_source: str = "API Discovery"
    email_verification_status: str = "Unverified"
    verification_note: str = ""
    notes: str = ""


class ApiImportRequest(BaseModel):
    provider_name: str = "ImportYeti API"
    query_product: str = ""
    query_country: str = ""
    skip_duplicates: bool = True
    skip_invalid: bool = False
    records: List[ApiImportCandidate]


class EmailVerifyRequest(BaseModel):
    buyer_ids: Optional[List[int]] = None
    email: Optional[str] = None


class EmailTemplateCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    category: str = Field(default="Initial Outreach", max_length=80)
    subject: str = Field(..., min_length=1, max_length=255)
    body: str = Field(..., min_length=1)


class EmailTemplateUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=150)
    category: Optional[str] = Field(default=None, max_length=80)
    subject: Optional[str] = Field(default=None, min_length=1, max_length=255)
    body: Optional[str] = Field(default=None, min_length=1)


class EmailTemplateOut(BaseModel):
    id: int
    name: str
    category: str
    subject: str
    body: str
    is_demo: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RenderEmailRequest(BaseModel):
    template_id: int
    buyer_ids: List[int]
    sender_name: str = "Export Sales Team"
    sender_company: str = "ExportPlus India"


class OutreachActionRequest(BaseModel):
    buyer_ids: List[int]
    template_id: Optional[int] = None
    status: str = "Drafted"
    channel: str = "Draft / Export"
    subject: str = ""
    notes: str = ""
    follow_up_date: Optional[str] = None


class OutreachLogOut(BaseModel):
    id: int
    buyer_id: int
    company_name: str = ""
    email: str = ""
    template_id: Optional[int] = None
    channel: str
    subject: str
    status: str
    notes: str
    sent_at: datetime
