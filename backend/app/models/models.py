from datetime import datetime, date

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(50), index=True)
    full_name: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    title: Mapped[str | None] = mapped_column(String(50), nullable=True)
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    partner_status: Mapped[str] = mapped_column(String(50), default="unverified")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    agent_properties = relationship(
        "Property", back_populates="agent", foreign_keys="Property.agent_id"
    )
    owned_properties = relationship(
        "Property", back_populates="owner", foreign_keys="Property.owner_id"
    )
    partner_properties = relationship(
        "Property", back_populates="partner", foreign_keys="Property.partner_id"
    )
    valuations = relationship("ValuationRequest", back_populates="user")
    alerts = relationship("PropertyAlert", back_populates="user")
    mortgage_enquiries = relationship("MortgageEnquiry", back_populates="user")
    testimonials = relationship("Testimonial", back_populates="user")
    contact_messages = relationship("ContactMessage", back_populates="user")
    favourites = relationship("Favourite", back_populates="user")
    saved_searches = relationship("SavedSearch", back_populates="user")
    enquiries = relationship("Enquiry", back_populates="user")
    viewings = relationship("ViewingRequest", back_populates="user")
    applications = relationship("RentalApplication", back_populates="user")
    tenant_tenancies = relationship(
        "Tenancy", back_populates="tenant", foreign_keys="Tenancy.tenant_id"
    )
    landlord_tenancies = relationship(
        "Tenancy", back_populates="landlord", foreign_keys="Tenancy.landlord_id"
    )
    maintenance_tickets = relationship("MaintenanceTicket", back_populates="reporter")
    commission_deals = relationship("CommissionDeal", back_populates="partner")
    notifications = relationship("Notification", back_populates="user")


class Property(Base):
    __tablename__ = "properties"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    reference: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(255))
    property_type: Mapped[str] = mapped_column(String(50), index=True)
    listing_type: Mapped[str] = mapped_column(String(20), index=True)
    bedrooms: Mapped[int] = mapped_column(Integer, default=0)
    bathrooms: Mapped[int] = mapped_column(Integer, default=1)
    reception_rooms: Mapped[int] = mapped_column(Integer, default=0)
    price: Mapped[float] = mapped_column(Float)
    previous_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="available")
    approval_status: Mapped[str] = mapped_column(String(50), default="approved", index=True)
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    just_available: Mapped[bool] = mapped_column(Boolean, default=False)
    featured: Mapped[bool] = mapped_column(Boolean, default=False)
    recently_reduced: Mapped[bool] = mapped_column(Boolean, default=False)
    under_offer: Mapped[bool] = mapped_column(Boolean, default=False)
    new_build: Mapped[bool] = mapped_column(Boolean, default=False)
    chain_free: Mapped[bool] = mapped_column(Boolean, default=False)
    description: Mapped[str] = mapped_column(Text, default="")
    address: Mapped[str] = mapped_column(String(500))
    postcode: Mapped[str | None] = mapped_column(String(20), nullable=True, index=True)
    town: Mapped[str | None] = mapped_column(String(100), nullable=True)
    county: Mapped[str | None] = mapped_column(String(100), nullable=True)
    borough: Mapped[str | None] = mapped_column(String(100), nullable=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    floor_area_sqft: Mapped[float | None] = mapped_column(Float, nullable=True)
    council_tax_band: Mapped[str | None] = mapped_column(String(5), nullable=True)
    epc_rating: Mapped[str | None] = mapped_column(String(5), nullable=True)
    tenure: Mapped[str | None] = mapped_column(String(50), nullable=True)
    lease_years: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ground_rent: Mapped[float | None] = mapped_column(Float, nullable=True)
    service_charge: Mapped[float | None] = mapped_column(Float, nullable=True)
    furnishing: Mapped[str | None] = mapped_column(String(50), nullable=True)
    heating: Mapped[str | None] = mapped_column(String(100), nullable=True)
    broadband: Mapped[str | None] = mapped_column(String(100), nullable=True)
    available_from: Mapped[date | None] = mapped_column(Date, nullable=True)
    min_tenancy_months: Mapped[int | None] = mapped_column(Integer, nullable=True)
    bills_included: Mapped[bool] = mapped_column(Boolean, default=False)
    pets_allowed: Mapped[bool] = mapped_column(Boolean, default=False)
    students_ok: Mapped[bool] = mapped_column(Boolean, default=False)
    uk_nation: Mapped[str] = mapped_column(String(20), default="england")
    garden: Mapped[bool] = mapped_column(Boolean, default=False)
    parking: Mapped[bool] = mapped_column(Boolean, default=False)
    garage: Mapped[bool] = mapped_column(Boolean, default=False)
    balcony: Mapped[bool] = mapped_column(Boolean, default=False)
    ensuite: Mapped[bool] = mapped_column(Boolean, default=False)
    conservatory: Mapped[bool] = mapped_column(Boolean, default=False)
    utility_room: Mapped[bool] = mapped_column(Boolean, default=False)
    home_office: Mapped[bool] = mapped_column(Boolean, default=False)
    fireplace: Mapped[bool] = mapped_column(Boolean, default=False)
    double_glazing: Mapped[bool] = mapped_column(Boolean, default=True)
    solar_panels: Mapped[bool] = mapped_column(Boolean, default=False)
    ev_charging: Mapped[bool] = mapped_column(Boolean, default=False)
    view_count: Mapped[int] = mapped_column(Integer, default=0)
    agent_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    partner_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    agent = relationship("User", back_populates="agent_properties", foreign_keys=[agent_id])
    owner = relationship("User", back_populates="owned_properties", foreign_keys=[owner_id])
    partner = relationship("User", back_populates="partner_properties", foreign_keys=[partner_id])
    mortgage_enquiries = relationship("MortgageEnquiry", back_populates="property")
    images = relationship("PropertyImage", back_populates="property", cascade="all, delete-orphan")
    documents = relationship(
        "PropertyDocument", back_populates="property", cascade="all, delete-orphan"
    )
    favourites = relationship("Favourite", back_populates="property", cascade="all, delete-orphan")
    enquiries = relationship("Enquiry", back_populates="property", cascade="all, delete-orphan")
    viewings = relationship("ViewingRequest", back_populates="property", cascade="all, delete-orphan")
    applications = relationship(
        "RentalApplication", back_populates="property", cascade="all, delete-orphan"
    )
    tenancies = relationship("Tenancy", back_populates="property", cascade="all, delete-orphan")
    maintenance_tickets = relationship(
        "MaintenanceTicket", back_populates="property", cascade="all, delete-orphan"
    )
    commission_deals = relationship(
        "CommissionDeal", back_populates="property", cascade="all, delete-orphan"
    )


class PropertyImage(Base):
    __tablename__ = "property_images"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    property_id: Mapped[int] = mapped_column(ForeignKey("properties.id"), index=True)
    url: Mapped[str] = mapped_column(String(500))
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)

    property = relationship("Property", back_populates="images")


class PropertyDocument(Base):
    __tablename__ = "property_documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    property_id: Mapped[int] = mapped_column(ForeignKey("properties.id"), index=True)
    title: Mapped[str] = mapped_column(String(255))
    url: Mapped[str] = mapped_column(String(500))
    doc_type: Mapped[str] = mapped_column(String(50), default="other")
    visibility: Mapped[str] = mapped_column(String(50), default="public")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    property = relationship("Property", back_populates="documents")


class Favourite(Base):
    __tablename__ = "favourites"
    __table_args__ = (UniqueConstraint("user_id", "property_id", name="uq_favourite"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    property_id: Mapped[int] = mapped_column(ForeignKey("properties.id"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="favourites")
    property = relationship("Property", back_populates="favourites")


class SavedSearch(Base):
    __tablename__ = "saved_searches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str] = mapped_column(String(255), default="Saved search")
    filters_json: Mapped[str] = mapped_column(Text, default="{}")
    alert_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="saved_searches")


class Enquiry(Base):
    __tablename__ = "enquiries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    property_id: Mapped[int] = mapped_column(ForeignKey("properties.id"), index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    full_name: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    message: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(50), default="new", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    property = relationship("Property", back_populates="enquiries")
    user = relationship("User", back_populates="enquiries")


class ViewingRequest(Base):
    __tablename__ = "viewing_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    property_id: Mapped[int] = mapped_column(ForeignKey("properties.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    preferred_at: Mapped[datetime] = mapped_column(DateTime)
    proposed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="requested", index=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    property = relationship("Property", back_populates="viewings")
    user = relationship("User", back_populates="viewings")


class RentalApplication(Base):
    __tablename__ = "rental_applications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    property_id: Mapped[int] = mapped_column(ForeignKey("properties.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[str] = mapped_column(String(50), default="submitted", index=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    household_size: Mapped[int] = mapped_column(Integer, default=1)
    employment_status: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    property = relationship("Property", back_populates="applications")
    user = relationship("User", back_populates="applications")


class Tenancy(Base):
    __tablename__ = "tenancies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    property_id: Mapped[int] = mapped_column(ForeignKey("properties.id"), index=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    landlord_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    rent: Mapped[float] = mapped_column(Float)
    deposit: Mapped[float | None] = mapped_column(Float, nullable=True)
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="active", index=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    property = relationship("Property", back_populates="tenancies")
    tenant = relationship("User", back_populates="tenant_tenancies", foreign_keys=[tenant_id])
    landlord = relationship(
        "User", back_populates="landlord_tenancies", foreign_keys=[landlord_id]
    )


class MaintenanceTicket(Base):
    __tablename__ = "maintenance_tickets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    property_id: Mapped[int] = mapped_column(ForeignKey("properties.id"), index=True)
    reporter_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    category: Mapped[str] = mapped_column(String(100), default="general")
    description: Mapped[str] = mapped_column(Text)
    photos_json: Mapped[str] = mapped_column(Text, default="[]")
    status: Mapped[str] = mapped_column(String(50), default="reported", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    property = relationship("Property", back_populates="maintenance_tickets")
    reporter = relationship("User", back_populates="maintenance_tickets")


class CommissionDeal(Base):
    __tablename__ = "commission_deals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    property_id: Mapped[int] = mapped_column(ForeignKey("properties.id"), index=True)
    partner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    model: Mapped[str] = mapped_column(String(50), default="percentage")
    rate: Mapped[float | None] = mapped_column(Float, nullable=True)
    fixed_fee: Mapped[float | None] = mapped_column(Float, nullable=True)
    expected_profit: Mapped[float | None] = mapped_column(Float, nullable=True)
    partner_share: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="active", index=True)
    agreement_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    statement_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    property = relationship("Property", back_populates="commission_deals")
    partner = relationship("User", back_populates="commission_deals")


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    type: Mapped[str] = mapped_column(String(50), default="info")
    title: Mapped[str] = mapped_column(String(255))
    body: Mapped[str] = mapped_column(Text, default="")
    link: Mapped[str | None] = mapped_column(String(500), nullable=True)
    read: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="notifications")


class ValuationRequest(Base):
    __tablename__ = "valuation_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    valuation_type: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(50), default="pending")
    full_name: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    property_address: Mapped[str] = mapped_column(String(500))
    property_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    bedrooms: Mapped[int] = mapped_column(Integer, default=1)
    expected_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    preferred_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="valuations")


class PropertyAlert(Base):
    __tablename__ = "property_alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    intent: Mapped[str] = mapped_column(String(20))
    max_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    min_bedrooms: Mapped[int] = mapped_column(Integer, default=1)
    property_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    garden: Mapped[bool] = mapped_column(Boolean, default=False)
    parking: Mapped[bool] = mapped_column(Boolean, default=False)
    pets: Mapped[bool] = mapped_column(Boolean, default=False)
    children: Mapped[bool] = mapped_column(Boolean, default=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="alerts")


class MortgageEnquiry(Base):
    __tablename__ = "mortgage_enquiries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    property_id: Mapped[int | None] = mapped_column(ForeignKey("properties.id"), nullable=True)
    full_name: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    property_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    bedrooms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="pending")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="mortgage_enquiries")
    property = relationship("Property", back_populates="mortgage_enquiries")


class Testimonial(Base):
    __tablename__ = "testimonials"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    author_name: Mapped[str] = mapped_column(String(255))
    content: Mapped[str] = mapped_column(Text)
    rating: Mapped[int] = mapped_column(Integer, default=5)
    approved: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="testimonials")


class ContactMessage(Base):
    __tablename__ = "contact_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    full_name: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    subject: Mapped[str | None] = mapped_column(String(255), nullable=True)
    message: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(50), default="new")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="contact_messages")
