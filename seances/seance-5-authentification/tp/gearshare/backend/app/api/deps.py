from collections.abc import Iterator
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflitMetier, EmailDejaUtilise
from app.core.security import decode_access_token
from app.db.session import SessionLocal
from app.models import User
from app.repositories.user import UserRepository


def get_db() -> Iterator[Session]:
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if exc.orig.diag.constraint_name == "users_email_key":
            raise EmailDejaUtilise("Cet email est déjà utilisé.") from exc
        raise ConflitMetier("L'opération entre en conflit avec les données existantes.") from exc
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


DbSession = Annotated[Session, Depends(get_db)]


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login", auto_error=False)


def get_current_user(db: DbSession, token: Annotated[str | None, Depends(oauth2_scheme)]) -> User:
    error = HTTPException(401, "Identifiants invalides", headers={"WWW-Authenticate": "Bearer"})
    if token is None:
        raise error
    try:
        user_id = decode_access_token(token)
    except (jwt.PyJWTError, ValueError, TypeError, KeyError, OverflowError):
        raise error from None
    user = UserRepository(db).get(user_id)
    if user is None:
        raise error
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
