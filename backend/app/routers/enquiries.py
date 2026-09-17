from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user, get_optional_user, require_roles
from app.database import get_db
from app.models import Enquiry, Property, User
from app.schemas import EnquiryCreate, EnquiryOut, PropertyOut, StatusUpdate
from app.services.notifications import notify

router = APIRouter(prefix="/api/enquiries", tags=["enquiries"])

LEAD_STATUSES = ("new", "contacted", "viewing", "application", "completed", "closed")


def _out(row: Enquiry) -> EnquiryOut:
    item = EnquiryOut.model_validate(row)
    if row.property:
        item.property = PropertyOut.model_validate(row.property)
    return item


@router.post("", response_model=EnquiryOut, status_code=status.HTTP_201_CREATED)
def create_enquiry(
    payload: EnquiryCreate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User | None, Depends(get_optional_user)] = None,
):
    prop = db.query(Property).filter(Property.id == payload.property_id).first()
    if not prop or prop.approval_status != "approved":
        raise HTTPException(status_code=404, detail="Property not found")
    row = Enquiry(
        property_id=payload.property_id,
        user_id=user.id if user else None,
        full_name=payload.full_name,
        email=payload.email,
        phone=payload.phone,
        message=payload.message,
        status="new",
    )
    db.add(row)
    recipients = set()
    if prop.agent_id:
        recipients.add(prop.agent_id)
    if prop.partner_id:
        recipients.add(prop.partner_id)
    for admin in db.query(User).filter(User.role == "admin").all():
        recipients.add(admin.id)
    for uid in recipients:
        notify(
            db,
            uid,
            title="New enquiry",
            body=f"{prop.reference}: {payload.full_name}",
            type="enquiry",
            link=f"/properties/{prop.reference}",
        )
    db.commit()
    db.refresh(row)
    row = (
        db.query(Enquiry)
        .options(joinedload(Enquiry.property))
        .filter(Enquiry.id == row.id)
        .first()
    )
    return _out(row)


@router.get("/mine", response_model=list[EnquiryOut])
def my_enquiries(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    rows = (
        db.query(Enquiry)
        .options(joinedload(Enquiry.property))
        .filter(Enquiry.user_id == user.id)
        .order_by(Enquiry.created_at.desc())
        .all()
    )
    return [_out(r) for r in rows]


@router.get("", response_model=list[EnquiryOut])
def list_enquiries(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("admin", "agent", "partner"))],
    status_filter: Optional[str] = Query(None, alias="status"),
):
    query = db.query(Enquiry).options(joinedload(Enquiry.property))
    if user.role == "agent":
        query = query.join(Property).filter(Property.agent_id == user.id)
    elif user.role == "partner":
        query = query.join(Property).filter(Property.partner_id == user.id)
    if status_filter:
        query = query.filter(Enquiry.status == status_filter)
    return [_out(r) for r in query.order_by(Enquiry.created_at.desc()).all()]


@router.patch("/{enquiry_id}", response_model=EnquiryOut)
def update_enquiry(
    enquiry_id: int,
    payload: StatusUpdate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("admin", "agent", "partner"))],
):
    if payload.status not in LEAD_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid status")
    row = db.query(Enquiry).options(joinedload(Enquiry.property)).filter(Enquiry.id == enquiry_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Enquiry not found")
    prop = row.property
    if user.role == "agent" and prop.agent_id != user.id:
        raise HTTPException(status_code=403, detail="Not your lead")
    if user.role == "partner" and prop.partner_id != user.id:
        raise HTTPException(status_code=403, detail="Not your lead")
    row.status = payload.status
    if row.user_id:
        notify(
            db,
            row.user_id,
            title="Enquiry update",
            body=f"Your enquiry on {prop.reference} is now {payload.status}",
            type="enquiry_status",
            link=f"/properties/{prop.reference}",
        )
    db.commit()
    db.refresh(row)
    return _out(row)
