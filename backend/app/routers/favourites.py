from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user, require_roles
from app.database import get_db
from app.models import Favourite, Property, User
from app.schemas import FavouriteOut, PropertyOut

router = APIRouter(prefix="/api/favourites", tags=["favourites"])


@router.get("", response_model=list[FavouriteOut])
def list_favourites(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    rows = (
        db.query(Favourite)
        .options(joinedload(Favourite.property).joinedload(Property.images))
        .filter(Favourite.user_id == user.id)
        .order_by(Favourite.created_at.desc())
        .all()
    )
    out = []
    for row in rows:
        item = FavouriteOut.model_validate(row)
        if row.property:
            item.property = PropertyOut.model_validate(row.property)
        out.append(item)
    return out


@router.post("/{property_id}", response_model=FavouriteOut, status_code=status.HTTP_201_CREATED)
def add_favourite(
    property_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("buyer", "landlord", "admin"))],
):
    prop = db.query(Property).filter(Property.id == property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    existing = (
        db.query(Favourite)
        .filter(Favourite.user_id == user.id, Favourite.property_id == property_id)
        .first()
    )
    if existing:
        return FavouriteOut.model_validate(existing)
    fav = Favourite(user_id=user.id, property_id=property_id)
    db.add(fav)
    db.commit()
    db.refresh(fav)
    return FavouriteOut.model_validate(fav)


@router.delete("/{property_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_favourite(
    property_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    fav = (
        db.query(Favourite)
        .filter(Favourite.user_id == user.id, Favourite.property_id == property_id)
        .first()
    )
    if fav:
        db.delete(fav)
        db.commit()
