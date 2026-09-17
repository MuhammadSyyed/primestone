from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user, require_roles
from app.database import get_db
from app.models import Property, RentalApplication, User
from app.schemas import ApplicationCreate, ApplicationOut, PropertyOut, StatusUpdate
from app.services.notifications import notify

router = APIRouter(prefix="/api/applications", tags=["applications"])

APP_STATUSES = ("submitted", "under_review", "accepted", "rejected", "withdrawn")


def _out(row: RentalApplication) -> ApplicationOut:
    item = ApplicationOut.model_validate(row)
    if row.property:
        item.property = PropertyOut.model_validate(row.property)
    return item


@router.post("", response_model=ApplicationOut, status_code=status.HTTP_201_CREATED)
def apply(
    payload: ApplicationCreate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    prop = db.query(Property).filter(Property.id == payload.property_id).first()
    if not prop or prop.approval_status != "approved":
        raise HTTPException(status_code=404, detail="Property not found")
    if prop.listing_type != "rent":
        raise HTTPException(status_code=400, detail="Applications only for rental listings")
    row = RentalApplication(
        property_id=payload.property_id,
        user_id=user.id,
        notes=payload.notes,
        household_size=payload.household_size,
        employment_status=payload.employment_status,
        status="submitted",
    )
    db.add(row)
    recipients = set()
    if prop.agent_id:
        recipients.add(prop.agent_id)
    if prop.owner_id:
        recipients.add(prop.owner_id)
    for admin in db.query(User).filter(User.role == "admin").all():
        recipients.add(admin.id)
    for uid in recipients:
        notify(
            db,
            uid,
            title="New rental application",
            body=f"{prop.reference} — {user.full_name}",
            type="application",
            link=f"/properties/{prop.reference}",
        )
    db.commit()
    db.refresh(row)
    row = (
        db.query(RentalApplication)
        .options(joinedload(RentalApplication.property))
        .filter(RentalApplication.id == row.id)
        .first()
    )
    return _out(row)


@router.get("/mine", response_model=list[ApplicationOut])
def my_applications(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    rows = (
        db.query(RentalApplication)
        .options(joinedload(RentalApplication.property))
        .filter(RentalApplication.user_id == user.id)
        .order_by(RentalApplication.created_at.desc())
        .all()
    )
    return [_out(r) for r in rows]


@router.get("", response_model=list[ApplicationOut])
def list_applications(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("admin", "agent", "landlord", "partner"))],
    status_filter: Optional[str] = Query(None, alias="status"),
):
    query = db.query(RentalApplication).options(joinedload(RentalApplication.property))
    if user.role == "agent":
        query = query.join(Property).filter(Property.agent_id == user.id)
    elif user.role == "landlord":
        query = query.join(Property).filter(Property.owner_id == user.id)
    elif user.role == "partner":
        query = query.join(Property).filter(Property.partner_id == user.id)
    if status_filter:
        query = query.filter(RentalApplication.status == status_filter)
    return [_out(r) for r in query.order_by(RentalApplication.created_at.desc()).all()]


@router.patch("/{application_id}", response_model=ApplicationOut)
def update_application(
    application_id: int,
    payload: StatusUpdate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("admin", "agent", "landlord"))],
):
    if payload.status not in APP_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid status")
    row = (
        db.query(RentalApplication)
        .options(joinedload(RentalApplication.property))
        .filter(RentalApplication.id == application_id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Application not found")
    row.status = payload.status
    notify(
        db,
        row.user_id,
        title="Application update",
        body=f"Your application on {row.property.reference} is now {payload.status}",
        type="application_status",
        link=f"/properties/{row.property.reference}",
    )
    db.commit()
    db.refresh(row)
    return _out(row)
