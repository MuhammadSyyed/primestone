from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.auth import require_roles
from app.database import get_db
from app.models import (
    CommissionDeal,
    Enquiry,
    Favourite,
    Property,
    User,
    ViewingRequest,
)
from app.schemas import (
    CommissionDealCreate,
    CommissionDealOut,
    PartnerVerifyUpdate,
    PropertyOut,
    UserOut,
)

router = APIRouter(prefix="/api/partner", tags=["partner"])


def _deal_out(row: CommissionDeal) -> CommissionDealOut:
    item = CommissionDealOut.model_validate(row)
    if row.property:
        item.property = PropertyOut.model_validate(row.property)
    return item


@router.get("/me", response_model=UserOut)
def partner_me(user: Annotated[User, Depends(require_roles("partner", "admin"))]):
    return user


@router.get("/properties", response_model=list[PropertyOut])
def partner_properties(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("partner"))],
):
    rows = (
        db.query(Property)
        .options(joinedload(Property.images), joinedload(Property.documents))
        .filter(Property.partner_id == user.id)
        .order_by(Property.created_at.desc())
        .all()
    )
    return [PropertyOut.model_validate(p) for p in rows]


@router.get("/stats")
def partner_stats(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("partner"))],
):
    props = db.query(Property).filter(Property.partner_id == user.id).all()
    prop_ids = [p.id for p in props]
    enquiries = (
        db.query(Enquiry).filter(Enquiry.property_id.in_(prop_ids)).count() if prop_ids else 0
    )
    viewings = (
        db.query(ViewingRequest).filter(ViewingRequest.property_id.in_(prop_ids)).count()
        if prop_ids
        else 0
    )
    favourites = (
        db.query(Favourite).filter(Favourite.property_id.in_(prop_ids)).count() if prop_ids else 0
    )
    views = sum(p.view_count or 0 for p in props)
    by_status: dict[str, int] = {}
    for p in props:
        by_status[p.approval_status] = by_status.get(p.approval_status, 0) + 1
    return {
        "properties": len(props),
        "by_approval": by_status,
        "views": views,
        "favourites": favourites,
        "enquiries": enquiries,
        "viewings": viewings,
        "conversion_rate": round((enquiries / views) * 100, 1) if views else 0,
    }


@router.get("/deals", response_model=list[CommissionDealOut])
def list_deals(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("partner", "admin"))],
):
    query = db.query(CommissionDeal).options(joinedload(CommissionDeal.property))
    if user.role == "partner":
        query = query.filter(CommissionDeal.partner_id == user.id)
    return [_deal_out(r) for r in query.order_by(CommissionDeal.created_at.desc()).all()]


@router.post("/deals", response_model=CommissionDealOut, status_code=201)
def create_deal(
    payload: CommissionDealCreate,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin"))],
):
    prop = db.query(Property).filter(Property.id == payload.property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    partner = db.query(User).filter(User.id == payload.partner_id, User.role == "partner").first()
    if not partner:
        raise HTTPException(status_code=404, detail="Partner not found")
    expected = payload.expected_profit
    share = payload.partner_share
    if share is None and expected is not None and payload.rate is not None:
        share = round(expected * (payload.rate / 100.0), 2)
    row = CommissionDeal(
        property_id=payload.property_id,
        partner_id=payload.partner_id,
        model=payload.model,
        rate=payload.rate,
        fixed_fee=payload.fixed_fee,
        expected_profit=expected,
        partner_share=share if share is not None else payload.fixed_fee,
        status=payload.status,
        agreement_notes=payload.agreement_notes,
        statement_text=payload.statement_text,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    row = (
        db.query(CommissionDeal)
        .options(joinedload(CommissionDeal.property))
        .filter(CommissionDeal.id == row.id)
        .first()
    )
    return _deal_out(row)


@router.get("/partners", response_model=list[UserOut])
def list_partners(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin"))],
):
    return (
        db.query(User)
        .filter(User.role == "partner")
        .order_by(User.created_at.desc())
        .all()
    )


@router.patch("/partners/{user_id}", response_model=UserOut)
def verify_partner(
    user_id: int,
    payload: PartnerVerifyUpdate,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin"))],
):
    if payload.partner_status not in ("unverified", "pending", "verified", "rejected"):
        raise HTTPException(status_code=400, detail="Invalid partner status")
    user = db.query(User).filter(User.id == user_id, User.role == "partner").first()
    if not user:
        raise HTTPException(status_code=404, detail="Partner not found")
    user.partner_status = payload.partner_status
    if payload.verified is not None:
        user.verified = payload.verified
    else:
        user.verified = payload.partner_status == "verified"
    db.commit()
    db.refresh(user)
    return user
