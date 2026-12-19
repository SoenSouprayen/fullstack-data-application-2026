from typing import Annotated, get_args

from fastapi import APIRouter, Path, Query, Response

from app.api.deps import CurrentUser, DbSession
from app.repositories.item import ItemRepository
from app.schemas.item import Categorie, ItemCreate, ItemDetail, ItemRead, ItemSearch, ItemUpdate
from app.services.item import ItemService

router = APIRouter(prefix="/items", tags=["items"])


def service(db):
    return ItemService(ItemRepository(db))


@router.post("", response_model=ItemRead, status_code=201)
def create_item(payload: ItemCreate, current_user: CurrentUser, db: DbSession):
    return service(db).create(payload, current_user_id=current_user.id)


@router.get("", response_model=list[ItemRead])
def list_items(db: DbSession, filters: Annotated[ItemSearch, Query()]):
    return service(db).list(**filters.model_dump())


@router.get("/categories", response_model=list[Categorie])
def categories():
    return get_args(Categorie)


@router.get("/{item_id}", response_model=ItemDetail)
def get_item(db: DbSession, item_id: int = Path(ge=1)):
    item, reputation = service(db).detail(item_id)
    return ItemDetail(**ItemRead.model_validate(item).model_dump(), reputation=reputation)


@router.patch("/{item_id}", response_model=ItemRead)
def update_item(
    payload: ItemUpdate, current_user: CurrentUser, db: DbSession, item_id: int = Path(ge=1)
):
    return service(db).update(item_id, payload, current_user_id=current_user.id)


@router.put("/{item_id}", response_model=ItemRead)
def replace_item(
    payload: ItemCreate, current_user: CurrentUser, db: DbSession, item_id: int = Path(ge=1)
):
    return service(db).update(item_id, payload, current_user_id=current_user.id, partial=False)


@router.delete("/{item_id}", status_code=204, response_class=Response)
def delete_item(current_user: CurrentUser, db: DbSession, item_id: int = Path(ge=1)):
    service(db).delete(item_id, current_user_id=current_user.id)
    return Response(status_code=204)
