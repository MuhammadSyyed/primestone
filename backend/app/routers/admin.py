from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import ROLES, require_roles
from app.database import get_db
from app.models import (
    Enquiry,
    Favourite,
    MaintenanceTicket,
    Property,
    RentalApplication,
    User,
    ViewingRequest,
)
from app.schemas import AnalyticsOverview, UserOut

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/users", response_model=list[UserOut])
def list_users(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin"))],
):
    return db.query(User).order_by(User.created_at.desc()).all()


@router.patch("/users/{user_id}/role", response_model=UserOut)
def set_role(
    user_id: int,
    role: str,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin"))],
):
    if role not in ROLES:
        raise HTTPException(status_code=400, detail="Invalid role")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.role = role
    db.commit()
    db.refresh(user)
    return user


@router.get("/analytics", response_model=AnalyticsOverview)
def analytics(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin"))],
):
    active = (
        db.query(Property)
        .filter(Property.approval_status == "approved", Property.status == "available")
        .count()
    )
    sale = (
        db.query(Property)
        .filter(Property.listing_type == "sale", Property.approval_status == "approved")
        .count()
    )
    rent = (
        db.query(Property)
        .filter(Property.listing_type == "rent", Property.approval_status == "approved")
        .count()
    )
    return AnalyticsOverview(
        active_properties=active,
        sale_count=sale,
        rent_count=rent,
        pending_approvals=db.query(Property)
        .filter(Property.approval_status == "pending_review")
        .count(),
        users=db.query(User).count(),
        partners=db.query(User).filter(User.role == "partner").count(),
        enquiries=db.query(Enquiry).count(),
        viewings=db.query(ViewingRequest).count(),
        applications=db.query(RentalApplication).count(),
        favourites=db.query(Favourite).count(),
        maintenance_open=db.query(MaintenanceTicket)
        .filter(MaintenanceTicket.status != "completed")
        .count(),
    )
