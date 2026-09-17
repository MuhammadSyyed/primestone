from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.auth import (
    ROLES,
    authenticate_user,
    create_access_token,
    get_current_user,
    get_user_by_email,
    hash_password,
)
from app.config import settings
from app.database import get_db
from app.models import User
from app.schemas import SiteInfo, Token, UserCreate, UserOut, UserUpdate

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.get("/site", response_model=SiteInfo)
def site_info():
    return SiteInfo(
        name=settings.SITE_NAME,
        tagline=settings.SITE_TAGLINE,
        address=settings.SITE_ADDRESS,
        phone=settings.SITE_PHONE,
        email=settings.SITE_EMAIL,
        established=settings.SITE_ESTABLISHED,
        associate_offices=settings.SITE_ASSOCIATE_OFFICES,
        ombudsman=settings.SITE_OMBUDSMAN,
        cmp=settings.SITE_CMP,
    )


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Annotated[Session, Depends(get_db)]):
    if get_user_by_email(db, payload.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    role = payload.role if payload.role in ("buyer", "landlord", "partner") else "buyer"
    user = User(
        email=payload.email.lower(),
        hashed_password=hash_password(payload.password),
        role=role,
        full_name=payload.full_name,
        phone=payload.phone,
        title=payload.title,
        partner_status="pending" if role == "partner" else "unverified",
        verified=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[Session, Depends(get_db)],
):
    user = authenticate_user(db, form_data.username.lower(), form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    token = create_access_token(
        data={"sub": user.email, "role": user.role},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return Token(access_token=token)


@router.get("/me", response_model=UserOut)
def me(user: Annotated[User, Depends(get_current_user)]):
    return user


@router.put("/me", response_model=UserOut)
def update_me(
    payload: UserUpdate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(user, key, value)
    db.commit()
    db.refresh(user)
    return user


@router.get("/roles")
def list_roles():
    return {"roles": list(ROLES)}
