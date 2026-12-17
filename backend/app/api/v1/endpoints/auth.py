"""Authentication, account management, and user settings endpoints."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.session import get_db
from app.models.user import User, UserProfile, UserSettings
from app.schemas.auth import (
    TokenResponse,
    UserLoginRequest,
    UserOut,
    UserRegisterRequest,
    UserSettingsOut,
    UserSettingsUpdate,
    UserUpdateRequest,
)
from app.security.auth import create_access_token, hash_password, verify_password
from app.security.dependencies import get_current_user, record_audit_log

router = APIRouter(tags=["Authentication & Users"])
settings = get_settings()


def _set_auth_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key="physiotrack_access_token",
        value=token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        max_age=settings.access_token_expire_minutes * 60,
        path="/",
    )


@router.post("/auth/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: UserRegisterRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    """Register a new local user account with initialized empty profile and settings."""
    email_norm = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == email_norm).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    now = datetime.now(timezone.utc)
    user = User(
        email=email_norm,
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name,
        gdpr_consent_at=now if payload.gdpr_consent else None,
    )
    db.add(user)
    db.flush()

    db.add(UserProfile(user_id=user.id))
    db.add(UserSettings(user_id=user.id, language=payload.language))
    record_audit_log(
        db,
        user_id=user.id,
        action="user_registered",
        resource_type="user",
        resource_id=user.id,
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id)
    _set_auth_cookie(response, token)
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/auth/login", response_model=TokenResponse)
def login(
    payload: UserLoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    """Authenticate user with email/password and return JWT + httpOnly session cookie."""
    email_norm = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email_norm, User.is_active.is_(True)).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    token = create_access_token(user.id)
    _set_auth_cookie(response, token)
    record_audit_log(
        db,
        user_id=user.id,
        action="user_login",
        resource_type="user",
        resource_id=user.id,
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/auth/logout")
def logout(response: Response):
    """Clear httpOnly authentication cookie."""
    response.delete_cookie("physiotrack_access_token", path="/")
    return {"message": "Logged out successfully"}


@router.get("/users/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.put("/users/me", response_model=UserOut)
def update_me(
    payload: UserUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.full_name is not None:
        current_user.full_name = payload.full_name
    if payload.new_password:
        if not payload.current_password or not verify_password(payload.current_password, current_user.hashed_password):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")
        current_user.hashed_password = hash_password(payload.new_password)
    record_audit_log(db, user_id=current_user.id, action="user_updated", resource_type="user", resource_id=current_user.id)
    db.commit()
    db.refresh(current_user)
    return current_user


@router.delete("/users/me", status_code=status.HTTP_200_OK)
def delete_my_account_gdpr(
    response: Response,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """GDPR Right to Erasure: permanently delete user account and all cascading health data."""
    uid = current_user.id
    db.delete(current_user)
    db.commit()
    response.delete_cookie("physiotrack_access_token", path="/")
    return {"message": "Account and all associated personal data permanently deleted", "user_id": uid}


@router.get("/users/me/settings", response_model=UserSettingsOut)
def get_settings_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    s = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    if s is None:
        s = UserSettings(user_id=current_user.id)
        db.add(s)
        db.commit()
        db.refresh(s)
    return s


@router.put("/users/me/settings", response_model=UserSettingsOut)
def update_settings_me(
    payload: UserSettingsUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    s = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    if s is None:
        s = UserSettings(user_id=current_user.id)
        db.add(s)
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(s, k, v)
    db.commit()
    db.refresh(s)
    return s
