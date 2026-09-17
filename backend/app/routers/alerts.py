from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user, require_roles
from app.database import get_db
from app.models import Property, PropertyAlert, User
from app.schemas import AlertCreate, AlertOut, AlertUpdate, PropertyOut
from app.services.alerts import matching_properties

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.get("/admin/all", response_model=list[AlertOut])
def list_all_alerts(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_roles("admin", "agent"))],
):
    return db.query(PropertyAlert).order_by(PropertyAlert.created_at.desc()).all()


@router.get("", response_model=list[AlertOut])
def list_my_alerts(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    return (
        db.query(PropertyAlert)
        .filter(PropertyAlert.user_id == user.id)
        .order_by(PropertyAlert.created_at.desc())
        .all()
    )


@router.post("", response_model=AlertOut, status_code=201)
def create_alert(
    payload: AlertCreate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    if payload.intent not in ("buy", "rent"):
        raise HTTPException(status_code=400, detail="intent must be buy or rent")
    alert = PropertyAlert(**payload.model_dump(), user_id=user.id)
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


@router.put("/{alert_id}", response_model=AlertOut)
def update_alert(
    alert_id: int,
    payload: AlertUpdate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    alert = db.query(PropertyAlert).filter(PropertyAlert.id == alert_id).first()
    if not alert or alert.user_id != user.id:
        raise HTTPException(status_code=404, detail="Alert not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(alert, key, value)
    db.commit()
    db.refresh(alert)
    return alert


@router.delete("/{alert_id}", status_code=204)
def delete_alert(
    alert_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    alert = db.query(PropertyAlert).filter(PropertyAlert.id == alert_id).first()
    if not alert or alert.user_id != user.id:
        raise HTTPException(status_code=404, detail="Alert not found")
    db.delete(alert)
    db.commit()


@router.get("/{alert_id}/matches", response_model=list[PropertyOut])
def alert_matches(
    alert_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    alert = db.query(PropertyAlert).filter(PropertyAlert.id == alert_id).first()
    if not alert or (alert.user_id != user.id and user.role not in ("admin", "agent")):
        raise HTTPException(status_code=404, detail="Alert not found")
    props = db.query(Property).filter(Property.status == "available").all()
    return matching_properties(props, alert)
