from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_optional_user, require_roles
from app.database import get_db
from app.models import MortgageEnquiry, User
from app.schemas import (
    MortgageCalcIn,
    MortgageCalcOut,
    MortgageEnquiryCreate,
    MortgageEnquiryOut,
    StatusUpdate,
)
from app.services.mortgage import calculate_mortgage

router = APIRouter(prefix="/api/mortgage", tags=["mortgage"])


@router.post("/calculate", response_model=MortgageCalcOut)
def calc(payload: MortgageCalcIn):
    return MortgageCalcOut(**calculate_mortgage(
        payload.property_price,
        payload.amount_to_borrow,
        payload.annual_interest_rate,
        payload.years,
    ))


@router.post("/enquiries", response_model=MortgageEnquiryOut, status_code=201)
def create_enquiry(
    payload: MortgageEnquiryCreate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User | None, Depends(get_optional_user)],
):
    row = MortgageEnquiry(
        **payload.model_dump(),
        user_id=user.id if user else None,
        status="pending",
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.get("/enquiries", response_model=list[MortgageEnquiryOut])
def list_enquiries(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin", "agent"))],
):
    return db.query(MortgageEnquiry).order_by(MortgageEnquiry.created_at.desc()).all()


@router.get("/enquiries/mine", response_model=list[MortgageEnquiryOut])
def my_enquiries(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    return (
        db.query(MortgageEnquiry)
        .filter(MortgageEnquiry.user_id == user.id)
        .order_by(MortgageEnquiry.created_at.desc())
        .all()
    )


@router.patch("/enquiries/{enquiry_id}", response_model=MortgageEnquiryOut)
def update_enquiry(
    enquiry_id: int,
    payload: StatusUpdate,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin", "agent"))],
):
    row = db.query(MortgageEnquiry).filter(MortgageEnquiry.id == enquiry_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Not found")
    row.status = payload.status
    db.commit()
    db.refresh(row)
    return row
