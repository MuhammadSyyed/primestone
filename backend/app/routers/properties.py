import math
from datetime import datetime
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user, get_optional_user, require_roles
from app.database import get_db
from app.models import Property, PropertyDocument, PropertyImage, User
from app.schemas import (
    ApprovalUpdate,
    PropertyCreate,
    PropertyDocumentCreate,
    PropertyDocumentOut,
    PropertyOut,
    PropertyUpdate,
)
from app.services.notifications import notify

router = APIRouter(prefix="/api/properties", tags=["properties"])

FEATURE_FLAGS = (
    "garden",
    "parking",
    "garage",
    "balcony",
    "ensuite",
    "conservatory",
    "utility_room",
    "home_office",
    "fireplace",
    "double_glazing",
    "solar_panels",
    "ev_charging",
)


def _next_reference(db: Session) -> str:
    count = db.query(Property).count() + 1
    return f"PRIM{1000 + count}"


def _haversine_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 3958.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _attach_images(prop: Property, urls: list[str] | None) -> None:
    if not urls:
        return
    for i, url in enumerate(urls):
        prop.images.append(
            PropertyImage(url=url, sort_order=i, is_primary=(i == 0))
        )
    if urls and not prop.image_url:
        prop.image_url = urls[0]


def _to_out(prop: Property, distance: float | None = None) -> PropertyOut:
    data = PropertyOut.model_validate(prop)
    if distance is not None:
        data.distance_miles = round(distance, 2)
    return data


def _can_manage(user: User, prop: Property) -> bool:
    if user.role == "admin":
        return True
    if user.role == "agent" and prop.agent_id in (None, user.id):
        return True
    if user.role == "partner" and prop.partner_id == user.id:
        return True
    if user.role == "landlord" and prop.owner_id == user.id:
        return True
    return False


@router.get("", response_model=list[PropertyOut])
def list_properties(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User | None, Depends(get_optional_user)] = None,
    property_type: Optional[str] = None,
    listing_type: Optional[str] = None,
    min_beds: Optional[int] = Query(None, ge=0),
    max_beds: Optional[int] = Query(None, ge=0),
    min_baths: Optional[int] = Query(None, ge=0),
    min_receptions: Optional[int] = Query(None, ge=0),
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_floor_area: Optional[float] = None,
    just_available: Optional[bool] = None,
    featured: Optional[bool] = None,
    recently_reduced: Optional[bool] = None,
    new_build: Optional[bool] = None,
    chain_free: Optional[bool] = None,
    under_offer: Optional[bool] = None,
    furnished: Optional[str] = None,
    tenure: Optional[str] = None,
    epc_rating: Optional[str] = None,
    council_tax_band: Optional[str] = None,
    pets_allowed: Optional[bool] = None,
    students_ok: Optional[bool] = None,
    bills_included: Optional[bool] = None,
    postcode: Optional[str] = None,
    town: Optional[str] = None,
    radius_miles: Optional[float] = Query(None, ge=0),
    lat: Optional[float] = None,
    lng: Optional[float] = None,
    status: Optional[str] = Query("available"),
    approval_status: Optional[str] = None,
    partner_id: Optional[int] = None,
    owner_id: Optional[int] = None,
    q: Optional[str] = None,
    garden: Optional[bool] = None,
    parking: Optional[bool] = None,
    garage: Optional[bool] = None,
    balcony: Optional[bool] = None,
    ensuite: Optional[bool] = None,
    conservatory: Optional[bool] = None,
    utility_room: Optional[bool] = None,
    home_office: Optional[bool] = None,
    fireplace: Optional[bool] = None,
    double_glazing: Optional[bool] = None,
    solar_panels: Optional[bool] = None,
    ev_charging: Optional[bool] = None,
):
    query = db.query(Property).options(
        joinedload(Property.images), joinedload(Property.documents)
    )

    staff = user and user.role in ("admin", "agent")
    partner = user and user.role == "partner"
    if not staff:
        if partner and approval_status:
            query = query.filter(
                Property.partner_id == user.id,
                Property.approval_status == approval_status,
            )
        elif partner and partner_id == user.id:
            query = query.filter(Property.partner_id == user.id)
        elif owner_id and user and user.role == "landlord" and owner_id == user.id:
            query = query.filter(Property.owner_id == user.id)
        else:
            query = query.filter(Property.approval_status == "approved")
    elif approval_status:
        query = query.filter(Property.approval_status == approval_status)

    if status and status.lower() != "all":
        query = query.filter(Property.status == status)
    if property_type and property_type.lower() not in ("all", "residential"):
        query = query.filter(Property.property_type == property_type)
    if property_type and property_type.lower() == "residential":
        query = query.filter(
            Property.property_type.in_(
                [
                    "House",
                    "Flat/Apartment",
                    "Bungalow",
                    "Detached",
                    "Semi-Detached",
                    "Terraced",
                    "Maisonette",
                    "Studio",
                ]
            )
        )
    if listing_type:
        query = query.filter(Property.listing_type == listing_type)
    if min_beds is not None:
        query = query.filter(Property.bedrooms >= min_beds)
    if max_beds is not None:
        query = query.filter(Property.bedrooms <= max_beds)
    if min_baths is not None:
        query = query.filter(Property.bathrooms >= min_baths)
    if min_receptions is not None:
        query = query.filter(Property.reception_rooms >= min_receptions)
    if min_price is not None:
        query = query.filter(Property.price >= min_price)
    if max_price is not None:
        query = query.filter(Property.price <= max_price)
    if min_floor_area is not None:
        query = query.filter(Property.floor_area_sqft >= min_floor_area)
    if just_available is True:
        query = query.filter(Property.just_available.is_(True))
    if featured is True:
        query = query.filter(Property.featured.is_(True))
    if recently_reduced is True:
        query = query.filter(Property.recently_reduced.is_(True))
    if new_build is True:
        query = query.filter(Property.new_build.is_(True))
    if chain_free is True:
        query = query.filter(Property.chain_free.is_(True))
    if under_offer is True:
        query = query.filter(Property.under_offer.is_(True))
    if furnished:
        query = query.filter(Property.furnishing == furnished)
    if tenure:
        query = query.filter(Property.tenure == tenure)
    if epc_rating:
        query = query.filter(Property.epc_rating == epc_rating.upper())
    if council_tax_band:
        query = query.filter(Property.council_tax_band == council_tax_band.upper())
    if pets_allowed is True:
        query = query.filter(Property.pets_allowed.is_(True))
    if students_ok is True:
        query = query.filter(Property.students_ok.is_(True))
    if bills_included is True:
        query = query.filter(Property.bills_included.is_(True))
    if partner_id is not None and staff:
        query = query.filter(Property.partner_id == partner_id)
    if owner_id is not None and staff:
        query = query.filter(Property.owner_id == owner_id)

    for flag in FEATURE_FLAGS:
        val = locals().get(flag)
        if val is True:
            query = query.filter(getattr(Property, flag).is_(True))

    if postcode:
        like = f"%{postcode.strip()}%"
        query = query.filter(Property.postcode.ilike(like))
    if town:
        like = f"%{town.strip()}%"
        query = query.filter(
            (Property.town.ilike(like))
            | (Property.address.ilike(like))
            | (Property.borough.ilike(like))
        )
    if q:
        like = f"%{q}%"
        query = query.filter(
            (Property.title.ilike(like))
            | (Property.address.ilike(like))
            | (Property.reference.ilike(like))
            | (Property.postcode.ilike(like))
            | (Property.town.ilike(like))
        )

    props = query.order_by(Property.created_at.desc()).all()

    origin_lat, origin_lng = lat, lng
    if radius_miles and postcode and (origin_lat is None or origin_lng is None):
        # Approximate: use first matching property with coords as origin if client didn't send lat/lng
        for p in props:
            if p.latitude is not None and p.longitude is not None and p.postcode and postcode.upper() in (p.postcode or "").upper():
                origin_lat, origin_lng = p.latitude, p.longitude
                break
        if origin_lat is None:
            # fallback Prestwich centre
            origin_lat, origin_lng = 53.5333, -2.2833

    results: list[PropertyOut] = []
    for p in props:
        dist = None
        if radius_miles is not None and origin_lat is not None and origin_lng is not None:
            if p.latitude is None or p.longitude is None:
                continue
            dist = _haversine_miles(origin_lat, origin_lng, p.latitude, p.longitude)
            if dist > radius_miles:
                continue
        results.append(_to_out(p, dist))

    if radius_miles is not None:
        results.sort(key=lambda x: x.distance_miles if x.distance_miles is not None else 9999)
    return results


@router.get("/{reference}", response_model=PropertyOut)
def get_property(
    reference: str,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User | None, Depends(get_optional_user)] = None,
):
    prop = (
        db.query(Property)
        .options(joinedload(Property.images), joinedload(Property.documents))
        .filter(Property.reference == reference.upper())
        .first()
    )
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    staff = user and user.role in ("admin", "agent")
    ownerish = user and (
        (user.role == "partner" and prop.partner_id == user.id)
        or (user.role == "landlord" and prop.owner_id == user.id)
    )
    if prop.approval_status != "approved" and not staff and not ownerish:
        raise HTTPException(status_code=404, detail="Property not found")
    prop.view_count = (prop.view_count or 0) + 1
    db.commit()
    prop = (
        db.query(Property)
        .options(joinedload(Property.images), joinedload(Property.documents))
        .filter(Property.id == prop.id)
        .first()
    )
    return _to_out(prop)


@router.post("", response_model=PropertyOut, status_code=status.HTTP_201_CREATED)
def create_property(
    payload: PropertyCreate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("admin", "agent", "partner", "landlord"))],
):
    ref = (payload.reference or _next_reference(db)).upper()
    if db.query(Property).filter(Property.reference == ref).first():
        raise HTTPException(status_code=400, detail="Reference already exists")

    data = payload.model_dump(exclude={"reference", "agent_id", "owner_id", "partner_id", "image_urls"})
    if user.role == "partner":
        if user.partner_status != "verified":
            raise HTTPException(status_code=403, detail="Partner not verified")
        data["approval_status"] = "pending_review"
        data["partner_id"] = user.id
        data["agent_id"] = None
    elif user.role == "landlord":
        data["owner_id"] = user.id
        data["approval_status"] = data.get("approval_status") or "pending_review"
        data["agent_id"] = payload.agent_id
    else:
        data["agent_id"] = payload.agent_id or user.id
        data["owner_id"] = payload.owner_id
        data["partner_id"] = payload.partner_id
        data["approval_status"] = data.get("approval_status") or "approved"

    prop = Property(**data, reference=ref)
    _attach_images(prop, payload.image_urls)
    db.add(prop)
    db.commit()
    db.refresh(prop)

    if prop.approval_status == "pending_review":
        for admin in db.query(User).filter(User.role == "admin").all():
            notify(
                db,
                admin.id,
                title="Property submitted for review",
                body=f"{prop.reference} — {prop.title}",
                type="property_submitted",
                link=f"/properties/{prop.reference}",
            )
        db.commit()

    prop = (
        db.query(Property)
        .options(joinedload(Property.images), joinedload(Property.documents))
        .filter(Property.id == prop.id)
        .first()
    )
    return _to_out(prop)


@router.put("/{property_id}", response_model=PropertyOut)
def update_property(
    property_id: int,
    payload: PropertyUpdate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("admin", "agent", "partner", "landlord"))],
):
    prop = db.query(Property).filter(Property.id == property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    if not _can_manage(user, prop):
        raise HTTPException(status_code=403, detail="Not your listing")

    data = payload.model_dump(exclude_unset=True)
    if "price" in data and data["price"] is not None and data["price"] < prop.price:
        data["previous_price"] = prop.price
        data["recently_reduced"] = True
    if user.role == "partner" and "approval_status" in data and user.role != "admin":
        data.pop("approval_status", None)

    for key, value in data.items():
        setattr(prop, key, value)
    db.commit()
    db.refresh(prop)
    return _to_out(prop)


@router.patch("/{property_id}/approval", response_model=PropertyOut)
def set_approval(
    property_id: int,
    payload: ApprovalUpdate,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin"))],
):
    prop = db.query(Property).filter(Property.id == property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    if payload.approval_status not in ("approved", "rejected", "pending_review", "archived", "draft"):
        raise HTTPException(status_code=400, detail="Invalid approval status")
    prop.approval_status = payload.approval_status
    prop.rejection_reason = payload.rejection_reason
    if prop.partner_id:
        notify(
            db,
            prop.partner_id,
            title=f"Listing {payload.approval_status}",
            body=f"{prop.reference}: {payload.rejection_reason or ''}",
            type="listing_decision",
            link=f"/properties/{prop.reference}",
        )
    db.commit()
    db.refresh(prop)
    return _to_out(prop)


@router.post("/{property_id}/documents", response_model=PropertyDocumentOut, status_code=201)
def add_document(
    property_id: int,
    payload: PropertyDocumentCreate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("admin", "agent", "partner", "landlord"))],
):
    prop = db.query(Property).filter(Property.id == property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    if not _can_manage(user, prop):
        raise HTTPException(status_code=403, detail="Not your listing")
    doc = PropertyDocument(property_id=prop.id, **payload.model_dump())
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.delete("/{property_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_property(
    property_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("admin", "agent"))],
):
    prop = db.query(Property).filter(Property.id == property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    if user.role == "agent" and prop.agent_id not in (None, user.id):
        raise HTTPException(status_code=403, detail="Not your listing")
    db.delete(prop)
    db.commit()
