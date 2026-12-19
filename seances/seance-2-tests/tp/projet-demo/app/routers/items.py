from fastapi import APIRouter, HTTPException, Path, Query, Response

from app.schemas.item import ItemCreate, ItemRead, ItemUpdate

router = APIRouter(prefix="/items", tags=["items"])
FAKE_DB: dict[int, dict] = {}


def _next_id():
    return max(FAKE_DB, default=0) + 1


def find_item(item_id):
    if item_id not in FAKE_DB:
        raise HTTPException(404, f"Item {item_id} introuvable")
    return FAKE_DB[item_id]


@router.post("", response_model=ItemRead, status_code=201)
def create_item(payload: ItemCreate):
    item_id = _next_id()
    FAKE_DB[item_id] = {"id": item_id, **payload.model_dump()}
    return FAKE_DB[item_id]


@router.get("", response_model=list[ItemRead])
def list_items(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    q: str | None = None,
    disponible: bool | None = None,
):
    items = list(FAKE_DB.values())
    if q:
        items = [item for item in items if q.lower() in item["titre"].lower()]
    if disponible is not None:
        items = [item for item in items if item["disponible"] == disponible]
    return items[skip : skip + limit]


@router.get("/{item_id}", response_model=ItemRead)
def get_item(item_id: int = Path(ge=1)):
    return find_item(item_id)


@router.put("/{item_id}", response_model=ItemRead)
def replace_item(payload: ItemCreate, item_id: int = Path(ge=1)):
    find_item(item_id)
    FAKE_DB[item_id] = {"id": item_id, **payload.model_dump()}
    return FAKE_DB[item_id]


@router.patch("/{item_id}", response_model=ItemRead)
def update_item(payload: ItemUpdate, item_id: int = Path(ge=1)):
    item = find_item(item_id)
    item.update(payload.model_dump(exclude_unset=True))
    return item


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int = Path(ge=1)):
    find_item(item_id)
    del FAKE_DB[item_id]
    return Response(status_code=204)
