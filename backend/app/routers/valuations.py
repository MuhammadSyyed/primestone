from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_optional_user, require_roles
from app.database import get_db
from app.models import User, ValuationRequest
from app.schemas import (
    InstantValuationIn,
    InstantValuationOut,
    StatusUpdate,
    ValuationCreate,
    ValuationOut,
)
from app.services.valuation import estimate_value

router = APIRouter(prefix="/api/valuations", tags=["valuations"])


@router.post("/instant", response_model=InstantValuationOut)
def instant_valuation(payload: InstantValuationIn):
    return InstantValuationOut(**estimate_value(
        payload.property_type,
        payload.bedrooms,
        payload.listing_type,
        payload.postcode_area,
    ))


@router.post("", response_model=ValuationOut, status_code=201)
def create_valuation(
    payload: ValuationCreate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User | None, Depends(get_optional_user)],
):
    if payload.valuation_type not in ("sales", "lettings"):
        raise HTTPException(status_code=400, detail="valuation_type must be sales or lettings")
    row = ValuationRequest(
        **payload.model_dump(),
        user_id=user.id if user else None,
        status="pending",
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.get("/mine", response_model=list[ValuationOut])
def my_valuations(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    return (
        db.query(ValuationRequest)
        .filter(ValuationRequest.user_id == user.id)
        .order_by(ValuationRequest.created_at.desc())
        .all()
    )


@router.get("", response_model=list[ValuationOut])
def list_valuations(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin", "agent"))],
):
    return db.query(ValuationRequest).order_by(ValuationRequest.created_at.desc()).all()


@router.patch("/{valuation_id}", response_model=ValuationOut)
def update_valuation_status(
    valuation_id: int,
    payload: StatusUpdate,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin", "agent"))],
):
    row = db.query(ValuationRequest).filter(ValuationRequest.id == valuation_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Not found")
    row.status = payload.status
    db.commit()
    db.refresh(row)
    return row
