from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_optional_user, require_roles
from app.database import get_db
from app.models import Testimonial, User
from app.schemas import TestimonialCreate, TestimonialOut

router = APIRouter(prefix="/api/testimonials", tags=["testimonials"])


@router.get("", response_model=list[TestimonialOut])
def list_testimonials(db: Annotated[Session, Depends(get_db)]):
    return (
        db.query(Testimonial)
        .filter(Testimonial.approved.is_(True))
        .order_by(Testimonial.created_at.desc())
        .all()
    )


@router.post("", response_model=TestimonialOut, status_code=201)
def create_testimonial(
    payload: TestimonialCreate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User | None, Depends(get_optional_user)],
):
    approved = bool(user and user.role in ("admin", "agent"))
    row = Testimonial(
        **payload.model_dump(),
        user_id=user.id if user else None,
        approved=approved,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.get("/all", response_model=list[TestimonialOut])
def list_all(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin", "agent"))],
):
    return db.query(Testimonial).order_by(Testimonial.created_at.desc()).all()


@router.patch("/{testimonial_id}/approve", response_model=TestimonialOut)
def approve(
    testimonial_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin", "agent"))],
):
    row = db.query(Testimonial).filter(Testimonial.id == testimonial_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Not found")
    row.approved = True
    db.commit()
    db.refresh(row)
    return row


@router.delete("/{testimonial_id}", status_code=204)
def delete_testimonial(
    testimonial_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin", "agent"))],
):
    row = db.query(Testimonial).filter(Testimonial.id == testimonial_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Not found")
    db.delete(row)
    db.commit()
