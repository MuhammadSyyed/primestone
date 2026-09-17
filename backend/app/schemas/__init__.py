from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    phone: Optional[str] = None
    title: Optional[str] = None
    role: str = "buyer"


class UserCreate(UserBase):
    password: str = Field(min_length=6)
    role: str = "buyer"


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    title: Optional[str] = None


class UserOut(UserBase):
    id: int
    verified: bool = False
    partner_status: str = "unverified"
    created_at: datetime

    model_config = {"from_attributes": True}


class PropertyImageOut(BaseModel):
    id: int
    url: str
    sort_order: int = 0
    is_primary: bool = False

    model_config = {"from_attributes": True}


class PropertyDocumentOut(BaseModel):
    id: int
    title: str
    url: str
    doc_type: str
    visibility: str
    created_at: datetime

    model_config = {"from_attributes": True}


class PropertyDocumentCreate(BaseModel):
    title: str
    url: str
    doc_type: str = "other"
    visibility: str = "public"


class PropertyBase(BaseModel):
    title: str
    property_type: str
    listing_type: str
    bedrooms: int = 0
    bathrooms: int = 1
    reception_rooms: int = 0
    price: float
    previous_price: Optional[float] = None
    status: str = "available"
    approval_status: str = "approved"
    rejection_reason: Optional[str] = None
    just_available: bool = False
    featured: bool = False
    recently_reduced: bool = False
    under_offer: bool = False
    new_build: bool = False
    chain_free: bool = False
    description: str = ""
    address: str
    postcode: Optional[str] = None
    town: Optional[str] = None
    county: Optional[str] = None
    borough: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    image_url: Optional[str] = None
    floor_area_sqft: Optional[float] = None
    council_tax_band: Optional[str] = None
    epc_rating: Optional[str] = None
    tenure: Optional[str] = None
    lease_years: Optional[int] = None
    ground_rent: Optional[float] = None
    service_charge: Optional[float] = None
    furnishing: Optional[str] = None
    heating: Optional[str] = None
    broadband: Optional[str] = None
    available_from: Optional[date] = None
    min_tenancy_months: Optional[int] = None
    bills_included: bool = False
    pets_allowed: bool = False
    students_ok: bool = False
    uk_nation: str = "england"
    garden: bool = False
    parking: bool = False
    garage: bool = False
    balcony: bool = False
    ensuite: bool = False
    conservatory: bool = False
    utility_room: bool = False
    home_office: bool = False
    fireplace: bool = False
    double_glazing: bool = True
    solar_panels: bool = False
    ev_charging: bool = False


class PropertyCreate(PropertyBase):
    reference: Optional[str] = None
    agent_id: Optional[int] = None
    owner_id: Optional[int] = None
    partner_id: Optional[int] = None
    image_urls: Optional[list[str]] = None


class PropertyUpdate(BaseModel):
    title: Optional[str] = None
    property_type: Optional[str] = None
    listing_type: Optional[str] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[int] = None
    reception_rooms: Optional[int] = None
    price: Optional[float] = None
    previous_price: Optional[float] = None
    status: Optional[str] = None
    approval_status: Optional[str] = None
    rejection_reason: Optional[str] = None
    just_available: Optional[bool] = None
    featured: Optional[bool] = None
    recently_reduced: Optional[bool] = None
    under_offer: Optional[bool] = None
    new_build: Optional[bool] = None
    chain_free: Optional[bool] = None
    description: Optional[str] = None
    address: Optional[str] = None
    postcode: Optional[str] = None
    town: Optional[str] = None
    county: Optional[str] = None
    borough: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    image_url: Optional[str] = None
    floor_area_sqft: Optional[float] = None
    council_tax_band: Optional[str] = None
    epc_rating: Optional[str] = None
    tenure: Optional[str] = None
    lease_years: Optional[int] = None
    ground_rent: Optional[float] = None
    service_charge: Optional[float] = None
    furnishing: Optional[str] = None
    heating: Optional[str] = None
    broadband: Optional[str] = None
    available_from: Optional[date] = None
    min_tenancy_months: Optional[int] = None
    bills_included: Optional[bool] = None
    pets_allowed: Optional[bool] = None
    students_ok: Optional[bool] = None
    uk_nation: Optional[str] = None
    garden: Optional[bool] = None
    parking: Optional[bool] = None
    garage: Optional[bool] = None
    balcony: Optional[bool] = None
    ensuite: Optional[bool] = None
    conservatory: Optional[bool] = None
    utility_room: Optional[bool] = None
    home_office: Optional[bool] = None
    fireplace: Optional[bool] = None
    double_glazing: Optional[bool] = None
    solar_panels: Optional[bool] = None
    ev_charging: Optional[bool] = None
    agent_id: Optional[int] = None
    owner_id: Optional[int] = None
    partner_id: Optional[int] = None


class PropertyOut(PropertyBase):
    id: int
    reference: str
    agent_id: Optional[int] = None
    owner_id: Optional[int] = None
    partner_id: Optional[int] = None
    view_count: int = 0
    created_at: datetime
    images: list[PropertyImageOut] = []
    documents: list[PropertyDocumentOut] = []
    distance_miles: Optional[float] = None

    model_config = {"from_attributes": True}


class ApprovalUpdate(BaseModel):
    approval_status: str
    rejection_reason: Optional[str] = None


class ValuationCreate(BaseModel):
    valuation_type: str
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    property_address: str
    property_type: Optional[str] = None
    bedrooms: int = 1
    expected_price: Optional[float] = None
    preferred_at: Optional[datetime] = None
    notes: Optional[str] = None


class ValuationOut(ValuationCreate):
    id: int
    user_id: Optional[int] = None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ValuationStatusUpdate(BaseModel):
    status: str


class InstantValuationIn(BaseModel):
    property_type: str
    bedrooms: int = 1
    listing_type: str = "sale"
    postcode_area: Optional[str] = "M25"


class InstantValuationOut(BaseModel):
    estimated_low: float
    estimated_mid: float
    estimated_high: float
    currency: str = "GBP"
    disclaimer: str


class AlertCreate(BaseModel):
    intent: str
    max_price: Optional[float] = None
    min_bedrooms: int = 1
    property_type: Optional[str] = None
    garden: bool = False
    parking: bool = False
    pets: bool = False
    children: bool = False
    active: bool = True


class AlertUpdate(BaseModel):
    intent: Optional[str] = None
    max_price: Optional[float] = None
    min_bedrooms: Optional[int] = None
    property_type: Optional[str] = None
    garden: Optional[bool] = None
    parking: Optional[bool] = None
    pets: Optional[bool] = None
    children: Optional[bool] = None
    active: Optional[bool] = None


class AlertOut(AlertCreate):
    id: int
    user_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class MortgageCalcIn(BaseModel):
    property_price: float
    amount_to_borrow: float
    annual_interest_rate: float
    years: int = 25


class MortgageCalcOut(BaseModel):
    monthly_payments: int
    monthly_repayment: float
    monthly_interest_only: float
    disclaimer: str


class MortgageEnquiryCreate(BaseModel):
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    property_id: Optional[int] = None
    property_price: Optional[float] = None
    bedrooms: Optional[int] = None
    notes: Optional[str] = None


class MortgageEnquiryOut(MortgageEnquiryCreate):
    id: int
    user_id: Optional[int] = None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TestimonialCreate(BaseModel):
    author_name: str
    content: str
    rating: int = Field(default=5, ge=1, le=5)


class TestimonialOut(TestimonialCreate):
    id: int
    user_id: Optional[int] = None
    approved: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class ContactCreate(BaseModel):
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    subject: Optional[str] = None
    message: str


class ContactOut(ContactCreate):
    id: int
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class SiteInfo(BaseModel):
    name: str
    tagline: str
    address: str
    phone: str
    email: str
    established: int
    associate_offices: str
    ombudsman: str
    cmp: str


class StatusUpdate(BaseModel):
    status: str


class FavouriteOut(BaseModel):
    id: int
    property_id: int
    created_at: datetime
    property: Optional[PropertyOut] = None

    model_config = {"from_attributes": True}


class SavedSearchCreate(BaseModel):
    name: str = "Saved search"
    filters: dict = Field(default_factory=dict)
    alert_enabled: bool = True


class SavedSearchUpdate(BaseModel):
    name: Optional[str] = None
    filters: Optional[dict] = None
    alert_enabled: Optional[bool] = None


class SavedSearchOut(BaseModel):
    id: int
    user_id: int
    name: str
    filters: dict
    alert_enabled: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class EnquiryCreate(BaseModel):
    property_id: int
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    message: str = ""


class EnquiryOut(BaseModel):
    id: int
    property_id: int
    user_id: Optional[int] = None
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    message: str
    status: str
    created_at: datetime
    property: Optional[PropertyOut] = None

    model_config = {"from_attributes": True}


class ViewingCreate(BaseModel):
    property_id: int
    preferred_at: datetime
    notes: Optional[str] = None


class ViewingUpdate(BaseModel):
    status: Optional[str] = None
    proposed_at: Optional[datetime] = None
    notes: Optional[str] = None


class ViewingOut(BaseModel):
    id: int
    property_id: int
    user_id: int
    preferred_at: datetime
    proposed_at: Optional[datetime] = None
    status: str
    notes: Optional[str] = None
    created_at: datetime
    property: Optional[PropertyOut] = None

    model_config = {"from_attributes": True}


class ApplicationCreate(BaseModel):
    property_id: int
    notes: Optional[str] = None
    household_size: int = 1
    employment_status: Optional[str] = None


class ApplicationOut(BaseModel):
    id: int
    property_id: int
    user_id: int
    status: str
    notes: Optional[str] = None
    household_size: int
    employment_status: Optional[str] = None
    created_at: datetime
    property: Optional[PropertyOut] = None

    model_config = {"from_attributes": True}


class TenancyCreate(BaseModel):
    property_id: int
    tenant_id: int
    landlord_id: Optional[int] = None
    rent: float
    deposit: Optional[float] = None
    start_date: date
    end_date: Optional[date] = None
    status: str = "active"
    notes: Optional[str] = None


class TenancyOut(BaseModel):
    id: int
    property_id: int
    tenant_id: int
    landlord_id: int
    rent: float
    deposit: Optional[float] = None
    start_date: date
    end_date: Optional[date] = None
    status: str
    notes: Optional[str] = None
    created_at: datetime
    property: Optional[PropertyOut] = None

    model_config = {"from_attributes": True}


class MaintenanceCreate(BaseModel):
    property_id: int
    category: str = "general"
    description: str
    photos: list[str] = Field(default_factory=list)


class MaintenanceUpdate(BaseModel):
    status: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None


class MaintenanceOut(BaseModel):
    id: int
    property_id: int
    reporter_id: int
    category: str
    description: str
    photos: list[str] = []
    status: str
    created_at: datetime
    updated_at: datetime
    property: Optional[PropertyOut] = None

    model_config = {"from_attributes": True}


class CommissionDealCreate(BaseModel):
    property_id: int
    partner_id: int
    model: str = "percentage"
    rate: Optional[float] = None
    fixed_fee: Optional[float] = None
    expected_profit: Optional[float] = None
    partner_share: Optional[float] = None
    status: str = "active"
    agreement_notes: Optional[str] = None
    statement_text: Optional[str] = None


class CommissionDealOut(BaseModel):
    id: int
    property_id: int
    partner_id: int
    model: str
    rate: Optional[float] = None
    fixed_fee: Optional[float] = None
    expected_profit: Optional[float] = None
    partner_share: Optional[float] = None
    status: str
    agreement_notes: Optional[str] = None
    statement_text: Optional[str] = None
    created_at: datetime
    property: Optional[PropertyOut] = None

    model_config = {"from_attributes": True}


class NotificationOut(BaseModel):
    id: int
    user_id: int
    type: str
    title: str
    body: str
    link: Optional[str] = None
    read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class PartnerVerifyUpdate(BaseModel):
    partner_status: str
    verified: Optional[bool] = None


class AnalyticsOverview(BaseModel):
    active_properties: int
    sale_count: int
    rent_count: int
    pending_approvals: int
    users: int
    partners: int
    enquiries: int
    viewings: int
    applications: int
    favourites: int
    maintenance_open: int
