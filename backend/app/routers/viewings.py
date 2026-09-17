from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user, require_roles
from app.database import get_db
from app.models import Property, User, ViewingRequest
from app.schemas import PropertyOut, ViewingCreate, ViewingOut, ViewingUpdate
from app.services.notifications import notify

router = APIRouter(prefix="/api/viewings", tags=["viewings"])

VIEWING_STATUSES = ("requested", "accepted", "rejected", "rescheduled", "completed")


def _out(row: ViewingRequest) -> ViewingOut:
    item = ViewingOut.model_validate(row)
    if row.property:
        item.property = PropertyOut.model_validate(row.property)
    return item


@router.post("", response_model=ViewingOut, status_code=status.HTTP_201_CREATED)
def request_viewing(
    payload: ViewingCreate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    prop = db.query(Property).filter(Property.id == payload.property_id).first()
    if not prop or prop.approval_status != "approved":
        raise HTTPException(status_code=404, detail="Property not found")
    row = ViewingRequest(
        property_id=payload.property_id,
        user_id=user.id,
        preferred_at=payload.preferred_at,
        notes=payload.notes,
        status="requested",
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
            title="Viewing requested",
            body=f"{prop.reference} — preferred {payload.preferred_at.isoformat()}",
            type="viewing",
            link=f"/properties/{prop.reference}",
        )
    db.commit()
    db.refresh(row)
    row = (
        db.query(ViewingRequest)
        .options(joinedload(ViewingRequest.property))
        .filter(ViewingRequest.id == row.id)
        .first()
    )
    return _out(row)


@router.get("/mine", response_model=list[ViewingOut])
def my_viewings(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    rows = (
        db.query(ViewingRequest)
        .options(joinedload(ViewingRequest.property))
        .filter(ViewingRequest.user_id == user.id)
        .order_by(ViewingRequest.preferred_at.desc())
        .all()
    )
    return [_out(r) for r in rows]


@router.get("", response_model=list[ViewingOut])
def list_viewings(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("admin", "agent", "partner"))],
    status_filter: Optional[str] = Query(None, alias="status"),
):
    query = db.query(ViewingRequest).options(joinedload(ViewingRequest.property))
    if user.role == "agent":
        query = query.join(Property).filter(Property.agent_id == user.id)
    elif user.role == "partner":
        query = query.join(Property).filter(Property.partner_id == user.id)
    if status_filter:
        query = query.filter(ViewingRequest.status == status_filter)
    return [_out(r) for r in query.order_by(ViewingRequest.created_at.desc()).all()]


@router.patch("/{viewing_id}", response_model=ViewingOut)
def update_viewing(
    viewing_id: int,
    payload: ViewingUpdate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("admin", "agent", "partner"))],
):
    row = (
        db.query(ViewingRequest)
        .options(joinedload(ViewingRequest.property))
        .filter(ViewingRequest.id == viewing_id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Viewing not found")
    prop = row.property
    if user.role == "agent" and prop.agent_id != user.id:
        raise HTTPException(status_code=403, detail="Not your viewing")
    if user.role == "partner" and prop.partner_id != user.id:
        raise HTTPException(status_code=403, detail="Not your viewing")
    data = payload.model_dump(exclude_unset=True)
    if "status" in data and data["status"] not in VIEWING_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid status")
    for k, v in data.items():
        setattr(row, k, v)
    notify(
        db,
        row.user_id,
        title="Viewing update",
        body=f"{prop.reference} viewing is now {row.status}",
        type="viewing_status",
        link=f"/properties/{prop.reference}",
    )
    db.commit()
    db.refresh(row)
    return _out(row)
