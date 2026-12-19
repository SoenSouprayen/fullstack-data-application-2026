from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from app.api.deps import CurrentUser, DbSession
from app.core.config import settings
from app.core.security import create_access_token
from app.repositories.user import UserRepository
from app.schemas.user import TokenRead, UserCreate, UserRead, UserUpdate
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=201)
def register(payload: UserCreate, db: DbSession):
    return AuthService(UserRepository(db)).register(payload)


@router.post("/login", response_model=TokenRead)
def login(db: DbSession, form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = AuthService(UserRepository(db)).authenticate(email=form.username, password=form.password)
    if user is None:
        raise HTTPException(
            401, "Email ou mot de passe incorrect", headers={"WWW-Authenticate": "Bearer"}
        )
    return TokenRead(
        access_token=create_access_token(user.id), expires_in=settings.jwt_expire_minutes * 60
    )


@router.get("/me", response_model=UserRead)
def me(current_user: CurrentUser):
    return current_user


@router.patch("/me", response_model=UserRead)
def update_profile(payload: UserUpdate, current_user: CurrentUser, db: DbSession):
    return AuthService(UserRepository(db)).update_profile(current_user, payload)
