from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user, require_roles
from app.database import get_db
from app.models import Property, Tenancy, User
from app.schemas import PropertyOut, StatusUpdate, TenancyCreate, TenancyOut

router = APIRouter(prefix="/api/tenancies", tags=["tenancies"])


def _out(row: Tenancy) -> TenancyOut:
    item = TenancyOut.model_validate(row)
    if row.property:
        item.property = PropertyOut.model_validate(row.property)
    return item


@router.post("", response_model=TenancyOut, status_code=status.HTTP_201_CREATED)
def create_tenancy(
    payload: TenancyCreate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("admin", "landlord", "agent"))],
):
    prop = db.query(Property).filter(Property.id == payload.property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    landlord_id = payload.landlord_id or prop.owner_id or user.id
    if user.role == "landlord":
        landlord_id = user.id
    row = Tenancy(
        property_id=payload.property_id,
        tenant_id=payload.tenant_id,
        landlord_id=landlord_id,
        rent=payload.rent,
        deposit=payload.deposit,
        start_date=payload.start_date,
        end_date=payload.end_date,
        status=payload.status,
        notes=payload.notes,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    row = (
        db.query(Tenancy)
        .options(joinedload(Tenancy.property))
        .filter(Tenancy.id == row.id)
        .first()
    )
    return _out(row)


@router.get("/mine", response_model=list[TenancyOut])
def my_tenancies(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    query = db.query(Tenancy).options(joinedload(Tenancy.property))
    if user.role == "landlord":
        query = query.filter(Tenancy.landlord_id == user.id)
    else:
        query = query.filter(Tenancy.tenant_id == user.id)
    return [_out(r) for r in query.order_by(Tenancy.created_at.desc()).all()]


@router.get("", response_model=list[TenancyOut])
def list_tenancies(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin", "agent"))],
):
    rows = (
        db.query(Tenancy)
        .options(joinedload(Tenancy.property))
        .order_by(Tenancy.created_at.desc())
        .all()
    )
    return [_out(r) for r in rows]


@router.patch("/{tenancy_id}", response_model=TenancyOut)
def update_tenancy(
    tenancy_id: int,
    payload: StatusUpdate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("admin", "landlord", "agent"))],
):
    row = (
        db.query(Tenancy)
        .options(joinedload(Tenancy.property))
        .filter(Tenancy.id == tenancy_id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Tenancy not found")
    if user.role == "landlord" and row.landlord_id != user.id:
        raise HTTPException(status_code=403, detail="Not your tenancy")
    row.status = payload.status
    db.commit()
    db.refresh(row)
    return _out(row)
