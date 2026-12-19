import os
from typing import Annotated

from fastapi import Depends, Request

COOKIE_JETON = "access_token"
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "true").lower() == "true"


def get_token(request: Request) -> str | None:
    return request.cookies.get(COOKIE_JETON)


Token = Annotated[str | None, Depends(get_token)]


def safe_next(value: str | None) -> str:
    if value in ("/", "/items", "/items/new", "/historique", "/compte", "/tableau-de-bord"):
        return value
    if value and value.startswith("/items/"):
        item_id = value.removeprefix("/items/")
        if item_id.isascii() and item_id.isdigit():
            return value
    return "/items"
