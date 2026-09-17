import json
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Property, SavedSearch, User
from app.schemas import PropertyOut, SavedSearchCreate, SavedSearchOut, SavedSearchUpdate

router = APIRouter(prefix="/api/saved-searches", tags=["saved-searches"])


def _out(row: SavedSearch) -> SavedSearchOut:
    return SavedSearchOut(
        id=row.id,
        user_id=row.user_id,
        name=row.name,
        filters=json.loads(row.filters_json or "{}"),
        alert_enabled=row.alert_enabled,
        created_at=row.created_at,
    )


@router.get("", response_model=list[SavedSearchOut])
def list_saved(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    rows = (
        db.query(SavedSearch)
        .filter(SavedSearch.user_id == user.id)
        .order_by(SavedSearch.created_at.desc())
        .all()
    )
    return [_out(r) for r in rows]


@router.post("", response_model=SavedSearchOut, status_code=status.HTTP_201_CREATED)
def create_saved(
    payload: SavedSearchCreate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    row = SavedSearch(
        user_id=user.id,
        name=payload.name,
        filters_json=json.dumps(payload.filters),
        alert_enabled=payload.alert_enabled,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _out(row)


@router.put("/{search_id}", response_model=SavedSearchOut)
def update_saved(
    search_id: int,
    payload: SavedSearchUpdate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    row = (
        db.query(SavedSearch)
        .filter(SavedSearch.id == search_id, SavedSearch.user_id == user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Saved search not found")
    data = payload.model_dump(exclude_unset=True)
    if "filters" in data:
        row.filters_json = json.dumps(data.pop("filters"))
    for k, v in data.items():
        setattr(row, k, v)
    db.commit()
    db.refresh(row)
    return _out(row)


@router.delete("/{search_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_saved(
    search_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    row = (
        db.query(SavedSearch)
        .filter(SavedSearch.id == search_id, SavedSearch.user_id == user.id)
        .first()
    )
    if row:
        db.delete(row)
        db.commit()


@router.get("/{search_id}/matches", response_model=list[PropertyOut])
def match_saved(
    search_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    row = (
        db.query(SavedSearch)
        .filter(SavedSearch.id == search_id, SavedSearch.user_id == user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Saved search not found")
    filters = json.loads(row.filters_json or "{}")
    query = db.query(Property).filter(
        Property.approval_status == "approved",
        Property.status == "available",
    )
    if filters.get("listing_type"):
        query = query.filter(Property.listing_type == filters["listing_type"])
    if filters.get("property_type") and filters["property_type"] not in ("All", "Residential"):
        query = query.filter(Property.property_type == filters["property_type"])
    if filters.get("min_beds"):
        query = query.filter(Property.bedrooms >= int(filters["min_beds"]))
    if filters.get("max_price"):
        query = query.filter(Property.price <= float(filters["max_price"]))
    if filters.get("min_price"):
        query = query.filter(Property.price >= float(filters["min_price"]))
    if filters.get("postcode"):
        query = query.filter(Property.postcode.ilike(f"%{filters['postcode']}%"))
    if filters.get("garden"):
        query = query.filter(Property.garden.is_(True))
    if filters.get("parking"):
        query = query.filter(Property.parking.is_(True))
    return [PropertyOut.model_validate(p) for p in query.order_by(Property.created_at.desc()).limit(50).all()]
