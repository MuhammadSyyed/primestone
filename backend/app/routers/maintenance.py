import json
from datetime import datetime
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user, require_roles
from app.database import get_db
from app.models import MaintenanceTicket, Property, Tenancy, User
from app.schemas import MaintenanceCreate, MaintenanceOut, MaintenanceUpdate, PropertyOut
from app.services.notifications import notify

router = APIRouter(prefix="/api/maintenance", tags=["maintenance"])

MAINT_STATUSES = (
    "reported",
    "assigned",
    "contractor_contacted",
    "in_progress",
    "completed",
)


def _out(row: MaintenanceTicket) -> MaintenanceOut:
    return MaintenanceOut(
        id=row.id,
        property_id=row.property_id,
        reporter_id=row.reporter_id,
        category=row.category,
        description=row.description,
        photos=json.loads(row.photos_json or "[]"),
        status=row.status,
        created_at=row.created_at,
        updated_at=row.updated_at,
        property=PropertyOut.model_validate(row.property) if row.property else None,
    )


@router.post("", response_model=MaintenanceOut, status_code=status.HTTP_201_CREATED)
def report_issue(
    payload: MaintenanceCreate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    prop = db.query(Property).filter(Property.id == payload.property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    # Tenants on active tenancy, landlords, admin can report
    if user.role not in ("admin", "landlord", "agent"):
        tenancy = (
            db.query(Tenancy)
            .filter(
                Tenancy.property_id == prop.id,
                Tenancy.tenant_id == user.id,
                Tenancy.status == "active",
            )
            .first()
        )
        if not tenancy:
            raise HTTPException(status_code=403, detail="No active tenancy on this property")
    row = MaintenanceTicket(
        property_id=payload.property_id,
        reporter_id=user.id,
        category=payload.category,
        description=payload.description,
        photos_json=json.dumps(payload.photos),
        status="reported",
    )
    db.add(row)
    recipients = set()
    if prop.owner_id:
        recipients.add(prop.owner_id)
    if prop.agent_id:
        recipients.add(prop.agent_id)
    for admin in db.query(User).filter(User.role == "admin").all():
        recipients.add(admin.id)
    for uid in recipients:
        if uid != user.id:
            notify(
                db,
                uid,
                title="Maintenance reported",
                body=f"{prop.reference}: {payload.category}",
                type="maintenance",
                link=f"/properties/{prop.reference}",
            )
    db.commit()
    db.refresh(row)
    row = (
        db.query(MaintenanceTicket)
        .options(joinedload(MaintenanceTicket.property))
        .filter(MaintenanceTicket.id == row.id)
        .first()
    )
    return _out(row)


@router.get("/mine", response_model=list[MaintenanceOut])
def my_tickets(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    query = db.query(MaintenanceTicket).options(joinedload(MaintenanceTicket.property))
    if user.role == "landlord":
        query = query.join(Property).filter(Property.owner_id == user.id)
    else:
        query = query.filter(MaintenanceTicket.reporter_id == user.id)
    return [_out(r) for r in query.order_by(MaintenanceTicket.created_at.desc()).all()]


@router.get("", response_model=list[MaintenanceOut])
def list_tickets(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin", "agent"))],
    status_filter: Optional[str] = Query(None, alias="status"),
):
    query = db.query(MaintenanceTicket).options(joinedload(MaintenanceTicket.property))
    if status_filter:
        query = query.filter(MaintenanceTicket.status == status_filter)
    return [_out(r) for r in query.order_by(MaintenanceTicket.created_at.desc()).all()]


@router.patch("/{ticket_id}", response_model=MaintenanceOut)
def update_ticket(
    ticket_id: int,
    payload: MaintenanceUpdate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("admin", "agent", "landlord"))],
):
    row = (
        db.query(MaintenanceTicket)
        .options(joinedload(MaintenanceTicket.property))
        .filter(MaintenanceTicket.id == ticket_id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if user.role == "landlord" and row.property.owner_id != user.id:
        raise HTTPException(status_code=403, detail="Not your property")
    data = payload.model_dump(exclude_unset=True)
    if "status" in data and data["status"] not in MAINT_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid status")
    for k, v in data.items():
        setattr(row, k, v)
    row.updated_at = datetime.utcnow()
    notify(
        db,
        row.reporter_id,
        title="Maintenance update",
        body=f"{row.property.reference} ticket is now {row.status}",
        type="maintenance_status",
        link=f"/properties/{row.property.reference}",
    )
    db.commit()
    db.refresh(row)
    return _out(row)
