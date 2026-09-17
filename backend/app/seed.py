from datetime import date, datetime, timedelta
import json

from sqlalchemy.orm import Session

from app.auth import hash_password
from app.models import (
    CommissionDeal,
    Enquiry,
    Favourite,
    MaintenanceTicket,
    Notification,
    Property,
    PropertyAlert,
    PropertyDocument,
    PropertyImage,
    RentalApplication,
    SavedSearch,
    Tenancy,
    Testimonial,
    User,
    ValuationRequest,
    ViewingRequest,
)


SAMPLE_USERS = [
    {
        "email": "admin@example.com",
        "password": "Admin123!",
        "role": "admin",
        "full_name": "Alex Admin",
        "phone": "0161 798 8001",
        "title": "Mr",
        "verified": True,
        "partner_status": "unverified",
    },
    {
        "email": "agent@example.com",
        "password": "Agent123!",
        "role": "agent",
        "full_name": "Sam Agent",
        "phone": "0161 798 8002",
        "title": "Ms",
        "verified": True,
        "partner_status": "unverified",
    },
    {
        "email": "buyer@example.com",
        "password": "Buyer123!",
        "role": "buyer",
        "full_name": "Bailey Buyer",
        "phone": "07700 900111",
        "title": "Mx",
        "verified": True,
        "partner_status": "unverified",
    },
    {
        "email": "landlord@example.com",
        "password": "Landlord123!",
        "role": "landlord",
        "full_name": "Lee Landlord",
        "phone": "07700 900222",
        "title": "Mrs",
        "verified": True,
        "partner_status": "unverified",
    },
    {
        "email": "partner@example.com",
        "password": "Partner123!",
        "role": "partner",
        "full_name": "Pat Partner",
        "phone": "07700 900333",
        "title": "Mr",
        "verified": True,
        "partner_status": "verified",
    },
]

# Prestwich / North Manchester approximate coords
SAMPLE_PROPERTIES = [
    {
        "reference": "PRIM8204",
        "title": "Victorian Terrace on Bury New Road",
        "property_type": "Terraced",
        "listing_type": "sale",
        "bedrooms": 3,
        "bathrooms": 1,
        "reception_rooms": 2,
        "price": 325000,
        "previous_price": 340000,
        "just_available": True,
        "featured": True,
        "recently_reduced": True,
        "chain_free": True,
        "description": "Charming three-bedroom Victorian terrace in the heart of Prestwich with period features and a private rear garden.",
        "address": "42 Bury New Road, Prestwich, Manchester",
        "postcode": "M25 9JY",
        "town": "Prestwich",
        "county": "Greater Manchester",
        "borough": "Bury",
        "latitude": 53.5305,
        "longitude": -2.2838,
        "image_url": "https://images.unsplash.com/photo-1568605114967-8130f93a99b4?w=800",
        "floor_area_sqft": 980,
        "council_tax_band": "C",
        "epc_rating": "D",
        "tenure": "freehold",
        "heating": "Gas central heating",
        "broadband": "Superfast",
        "garden": True,
        "parking": False,
        "fireplace": True,
        "double_glazing": True,
        "utility_room": True,
        "approval_status": "approved",
    },
    {
        "reference": "PRIM7671",
        "title": "Modern Apartment near Heaton Park",
        "property_type": "Flat/Apartment",
        "listing_type": "sale",
        "bedrooms": 2,
        "bathrooms": 2,
        "reception_rooms": 1,
        "price": 210000,
        "just_available": True,
        "featured": False,
        "new_build": False,
        "description": "Bright two-bedroom apartment with balcony views towards Heaton Park and secure allocated parking.",
        "address": "8 Park View, Prestwich, Manchester",
        "postcode": "M25 2QH",
        "town": "Prestwich",
        "county": "Greater Manchester",
        "borough": "Bury",
        "latitude": 53.5358,
        "longitude": -2.2680,
        "image_url": "https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?w=800",
        "floor_area_sqft": 720,
        "council_tax_band": "B",
        "epc_rating": "B",
        "tenure": "leasehold",
        "lease_years": 125,
        "ground_rent": 250,
        "service_charge": 1200,
        "furnishing": "unfurnished",
        "heating": "Electric",
        "balcony": True,
        "parking": True,
        "ensuite": True,
        "garden": False,
        "approval_status": "approved",
    },
    {
        "reference": "PRIM9012",
        "title": "Family Semi in Sedgley Park",
        "property_type": "Semi-Detached",
        "listing_type": "sale",
        "bedrooms": 4,
        "bathrooms": 2,
        "reception_rooms": 2,
        "price": 425000,
        "just_available": False,
        "featured": True,
        "description": "Spacious four-bedroom semi-detached home with driveway, garage, and south-facing garden.",
        "address": "15 Sedgley Park Road, Prestwich",
        "postcode": "M25 0BJ",
        "town": "Prestwich",
        "county": "Greater Manchester",
        "borough": "Bury",
        "latitude": 53.5240,
        "longitude": -2.2755,
        "image_url": "https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?w=800",
        "floor_area_sqft": 1450,
        "council_tax_band": "E",
        "epc_rating": "C",
        "tenure": "freehold",
        "garden": True,
        "parking": True,
        "garage": True,
        "home_office": True,
        "conservatory": True,
        "approval_status": "approved",
    },
    {
        "reference": "PRIM5540",
        "title": "Detached Bungalow with Gardens",
        "property_type": "Bungalow",
        "listing_type": "sale",
        "bedrooms": 3,
        "bathrooms": 1,
        "reception_rooms": 1,
        "price": 375000,
        "just_available": False,
        "description": "Well-presented bungalow ideal for downsizers, with level access and mature gardens.",
        "address": "3 Willow Close, Prestwich",
        "postcode": "M25 1AB",
        "town": "Prestwich",
        "county": "Greater Manchester",
        "borough": "Bury",
        "latitude": 53.5380,
        "longitude": -2.2900,
        "image_url": "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800",
        "floor_area_sqft": 1100,
        "council_tax_band": "D",
        "epc_rating": "C",
        "tenure": "freehold",
        "garden": True,
        "parking": True,
        "approval_status": "approved",
    },
    {
        "reference": "PRIM3301",
        "title": "City-Fringe Studio Flat",
        "property_type": "Studio",
        "listing_type": "rent",
        "bedrooms": 1,
        "bathrooms": 1,
        "reception_rooms": 0,
        "price": 795,
        "just_available": True,
        "description": "Furnished studio apartment with excellent transport links into Manchester city centre.",
        "address": "21 Cheetham Hill Road, Manchester",
        "postcode": "M8 8LQ",
        "town": "Manchester",
        "county": "Greater Manchester",
        "borough": "Manchester",
        "latitude": 53.5005,
        "longitude": -2.2380,
        "image_url": "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=800",
        "floor_area_sqft": 380,
        "council_tax_band": "A",
        "epc_rating": "C",
        "tenure": "leasehold",
        "furnishing": "furnished",
        "available_from": date.today() + timedelta(days=14),
        "min_tenancy_months": 6,
        "bills_included": False,
        "students_ok": True,
        "pets_allowed": False,
        "garden": False,
        "parking": False,
        "approval_status": "approved",
    },
    {
        "reference": "PRIM4418",
        "title": "Three-Bed Let in Crumpsall",
        "property_type": "House",
        "listing_type": "rent",
        "bedrooms": 3,
        "bathrooms": 1,
        "reception_rooms": 1,
        "price": 1250,
        "just_available": False,
        "description": "Recently refurbished family home available to rent, pets considered with deposit.",
        "address": "67 Crumpsall Lane, Manchester",
        "postcode": "M8 5SG",
        "town": "Crumpsall",
        "county": "Greater Manchester",
        "borough": "Manchester",
        "latitude": 53.5150,
        "longitude": -2.2450,
        "image_url": "https://images.unsplash.com/photo-1570129477492-45c003edd2be?w=800",
        "floor_area_sqft": 1050,
        "council_tax_band": "B",
        "epc_rating": "D",
        "tenure": "freehold",
        "furnishing": "unfurnished",
        "available_from": date.today() + timedelta(days=7),
        "min_tenancy_months": 12,
        "pets_allowed": True,
        "garden": True,
        "parking": True,
        "approval_status": "approved",
    },
    {
        "reference": "PRIM2105",
        "title": "Commercial Unit on High Street",
        "property_type": "Commercial",
        "listing_type": "sale",
        "bedrooms": 0,
        "bathrooms": 1,
        "reception_rooms": 0,
        "price": 450000,
        "just_available": False,
        "description": "Ground-floor retail unit with rear storage and strong Prestwich High Street frontage.",
        "address": "112 Bury New Road, Prestwich",
        "postcode": "M25 3AF",
        "town": "Prestwich",
        "county": "Greater Manchester",
        "borough": "Bury",
        "latitude": 53.5320,
        "longitude": -2.2845,
        "image_url": "https://images.unsplash.com/photo-1497366216548-37526070297c?w=800",
        "floor_area_sqft": 900,
        "epc_rating": "C",
        "tenure": "freehold",
        "garden": False,
        "parking": False,
        "approval_status": "approved",
    },
    {
        "reference": "PRIM1188",
        "title": "Building Plot with Outline Consent",
        "property_type": "Land",
        "listing_type": "sale",
        "bedrooms": 0,
        "bathrooms": 0,
        "reception_rooms": 0,
        "price": 175000,
        "just_available": True,
        "description": "Residential building plot with outline planning for a detached dwelling.",
        "address": "Off Middleton Road, Blackley",
        "postcode": "M9 8QG",
        "town": "Blackley",
        "county": "Greater Manchester",
        "borough": "Manchester",
        "latitude": 53.5230,
        "longitude": -2.2100,
        "image_url": "https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=800",
        "garden": False,
        "parking": False,
        "approval_status": "approved",
    },
    {
        "reference": "PRIM6622",
        "title": "Two-Bed Flat to Let — Prestwich",
        "property_type": "Flat/Apartment",
        "listing_type": "rent",
        "bedrooms": 2,
        "bathrooms": 1,
        "reception_rooms": 1,
        "price": 950,
        "just_available": True,
        "featured": True,
        "description": "Light-filled second-floor flat close to Metrolink and local amenities.",
        "address": "4 Kingswood Road, Prestwich",
        "postcode": "M25 0NS",
        "town": "Prestwich",
        "county": "Greater Manchester",
        "borough": "Bury",
        "latitude": 53.5280,
        "longitude": -2.2780,
        "image_url": "https://images.unsplash.com/photo-1493809842364-78817add7ffb?w=800",
        "floor_area_sqft": 650,
        "council_tax_band": "B",
        "epc_rating": "C",
        "tenure": "leasehold",
        "lease_years": 99,
        "furnishing": "part-furnished",
        "available_from": date.today(),
        "min_tenancy_months": 6,
        "pets_allowed": False,
        "garden": False,
        "parking": True,
        "balcony": True,
        "approval_status": "approved",
    },
    {
        "reference": "PRIM9901",
        "title": "Partner Listing — Manchester House",
        "property_type": "Detached",
        "listing_type": "sale",
        "bedrooms": 4,
        "bathrooms": 3,
        "reception_rooms": 2,
        "price": 485000,
        "just_available": True,
        "description": "Partner-submitted detached family home awaiting admin approval.",
        "address": "12 Oak Avenue, Manchester",
        "postcode": "M25 1ZZ",
        "town": "Prestwich",
        "county": "Greater Manchester",
        "borough": "Bury",
        "latitude": 53.5365,
        "longitude": -2.2810,
        "image_url": "https://images.unsplash.com/photo-1600047509807-ba8f99d2cd00?w=800",
        "floor_area_sqft": 1600,
        "council_tax_band": "E",
        "epc_rating": "B",
        "tenure": "freehold",
        "garden": True,
        "parking": True,
        "garage": True,
        "ev_charging": True,
        "solar_panels": True,
        "approval_status": "pending_review",
        "_partner": True,
    },
]

SAMPLE_TESTIMONIALS = [
    {
        "author_name": "Raphael Hasid",
        "content": "Used PrimeStone a few times now to rent out my property. Excellent communication and a prompt welcome in the office.",
        "rating": 5,
    },
    {
        "author_name": "Anna Lane",
        "content": "I recently purchased via PrimeStone Property Solutions. The team were proactive and professional from start to finish — entirely hassle free.",
        "rating": 5,
    },
    {
        "author_name": "Yehuda Halpern",
        "content": "Excellent service as always. Fees are very reasonable compared to other local agents. Would definitely recommend for sales and lettings.",
        "rating": 5,
    },
    {
        "author_name": "Hollie Booth",
        "content": "Used PrimeStone to manage my rental property — really great service, would highly recommend!",
        "rating": 5,
    },
    {
        "author_name": "Lee Shuell",
        "content": "Great service, very pleasant staff. Rented for 5 years via them, never a day's trouble.",
        "rating": 5,
    },
]


def refresh_branding(db: Session) -> None:
    """Update legacy Aubrey Lee brand strings in an existing database."""
    changed = False
    for prop in db.query(Property).filter(Property.reference.like("AUBR%")).all():
        prop.reference = "PRIM" + prop.reference[4:]
        changed = True
    for row in db.query(Testimonial).all():
        original = row.content
        updated = (
            original.replace("Aubrey Lee & Co.", "PrimeStone Property Solutions")
            .replace("Aubrey Lee & Company", "PrimeStone Property Solutions")
            .replace("Aubrey Lee", "PrimeStone")
            .replace("PRIMey Lee & Co.", "PrimeStone Property Solutions")
            .replace("PRIMey Lee", "PrimeStone")
        )
        if updated != original:
            row.content = updated
            changed = True
    if changed:
        db.commit()


def seed_database(db: Session) -> None:
    if db.query(User).count() > 0:
        refresh_branding(db)
        return

    users = {}
    for item in SAMPLE_USERS:
        user = User(
            email=item["email"],
            hashed_password=hash_password(item["password"]),
            role=item["role"],
            full_name=item["full_name"],
            phone=item["phone"],
            title=item["title"],
            verified=item.get("verified", False),
            partner_status=item.get("partner_status", "unverified"),
        )
        db.add(user)
        db.flush()
        users[item["role"]] = user

    agent = users["agent"]
    landlord = users["landlord"]
    partner = users["partner"]
    buyer = users["buyer"]
    props_by_ref = {}

    for item in SAMPLE_PROPERTIES:
        data = {k: v for k, v in item.items() if not k.startswith("_")}
        is_partner = item.get("_partner")
        prop = Property(
            **data,
            agent_id=None if is_partner else agent.id,
            owner_id=landlord.id if data["listing_type"] == "rent" else None,
            partner_id=partner.id if is_partner else None,
            status="available",
            uk_nation="england",
        )
        db.add(prop)
        db.flush()
        props_by_ref[prop.reference] = prop
        if prop.image_url:
            db.add(
                PropertyImage(
                    property_id=prop.id,
                    url=prop.image_url,
                    sort_order=0,
                    is_primary=True,
                )
            )
            db.add(
                PropertyImage(
                    property_id=prop.id,
                    url="https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=800",
                    sort_order=1,
                    is_primary=False,
                )
            )
        if prop.epc_rating:
            db.add(
                PropertyDocument(
                    property_id=prop.id,
                    title=f"EPC Certificate ({prop.epc_rating})",
                    url="https://example.com/epc-sample.pdf",
                    doc_type="epc",
                    visibility="public",
                )
            )
        if prop.floor_area_sqft:
            db.add(
                PropertyDocument(
                    property_id=prop.id,
                    title="Floorplan",
                    url="https://example.com/floorplan-sample.pdf",
                    doc_type="floorplan",
                    visibility="public",
                )
            )

    for item in SAMPLE_TESTIMONIALS:
        db.add(Testimonial(**item, approved=True, user_id=buyer.id))

    db.add(
        PropertyAlert(
            user_id=buyer.id,
            intent="buy",
            max_price=350000,
            min_bedrooms=2,
            property_type="House",
            garden=True,
            parking=False,
            pets=False,
            children=True,
            active=True,
        )
    )
    db.add(
        SavedSearch(
            user_id=buyer.id,
            name="Prestwich houses under £350k",
            filters_json=json.dumps(
                {
                    "listing_type": "sale",
                    "max_price": 350000,
                    "min_beds": 2,
                    "postcode": "M25",
                    "garden": True,
                }
            ),
            alert_enabled=True,
        )
    )

    sale_prop = props_by_ref["PRIM8204"]
    rent_prop = props_by_ref["PRIM4418"]
    flat_rent = props_by_ref["PRIM6622"]

    db.add(Favourite(user_id=buyer.id, property_id=sale_prop.id))
    db.add(Favourite(user_id=buyer.id, property_id=flat_rent.id))

    db.add(
        Enquiry(
            property_id=sale_prop.id,
            user_id=buyer.id,
            full_name=buyer.full_name,
            email=buyer.email,
            phone=buyer.phone,
            message="I'd like more information about this property.",
            status="new",
        )
    )
    db.add(
        ViewingRequest(
            property_id=sale_prop.id,
            user_id=buyer.id,
            preferred_at=datetime.utcnow() + timedelta(days=2),
            status="requested",
            notes="Prefer late afternoon",
        )
    )
    db.add(
        RentalApplication(
            property_id=rent_prop.id,
            user_id=buyer.id,
            status="submitted",
            notes="Looking for a 12-month tenancy",
            household_size=2,
            employment_status="employed",
        )
    )

    tenancy = Tenancy(
        property_id=flat_rent.id,
        tenant_id=buyer.id,
        landlord_id=landlord.id,
        rent=950,
        deposit=950,
        start_date=date.today() - timedelta(days=60),
        end_date=date.today() + timedelta(days=305),
        status="active",
        notes="Assured shorthold tenancy",
    )
    db.add(tenancy)
    db.flush()

    db.add(
        MaintenanceTicket(
            property_id=flat_rent.id,
            reporter_id=buyer.id,
            category="plumbing",
            description="Dripping kitchen tap",
            photos_json="[]",
            status="reported",
        )
    )

    partner_prop = props_by_ref["PRIM9901"]
    db.add(
        CommissionDeal(
            property_id=partner_prop.id,
            partner_id=partner.id,
            model="profit_share",
            rate=40,
            expected_profit=25000,
            partner_share=10000,
            status="pending",
            agreement_notes="40% profit share on completion",
            statement_text="Awaiting listing approval",
        )
    )
    # Also seed an active approved partner-style deal on an agent listing for demo table
    db.add(
        CommissionDeal(
            property_id=sale_prop.id,
            partner_id=partner.id,
            model="percentage",
            rate=40,
            expected_profit=18000,
            partner_share=7200,
            status="active",
            agreement_notes="Lead referral percentage",
            statement_text="Q1 statement pending",
        )
    )

    db.add(
        ValuationRequest(
            user_id=landlord.id,
            valuation_type="lettings",
            status="pending",
            full_name=landlord.full_name,
            email=landlord.email,
            phone=landlord.phone,
            property_address="19 Oak Street, Prestwich, M25",
            property_type="House",
            bedrooms=3,
            expected_price=1200,
            preferred_at=datetime.utcnow() + timedelta(days=3),
            notes="Prefer morning appointment",
        )
    )

    db.add(
        Notification(
            user_id=buyer.id,
            type="info",
            title="Welcome",
            body="Your customer dashboard is ready — save searches and request viewings.",
            link="/dashboard/buyer",
            read=False,
        )
    )
    db.add(
        Notification(
            user_id=partner.id,
            type="info",
            title="Partner account verified",
            body="You can submit listings for admin approval.",
            link="/dashboard/partner",
            read=False,
        )
    )

    db.commit()
