from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse

from app.api_client import ApiError, api_client
from app.auth import Token, get_token
from app.templating import templates

router = APIRouter()


def detail_page(request, item_id, *, status_code=200, errors=None, values=None, message=None):
    token = get_token(request)
    return templates.TemplateResponse(
        request=request,
        name="items/detail.html",
        context={
            "item": api_client.get_item(item_id),
            "reservations": api_client.list_reservations(item_id, token=token) if token else [],
            "user": api_client.me(token=token) if token else None,
            "errors": errors or [],
            "values": values or {},
            "message": message,
        },
        status_code=status_code,
    )


@router.get("/items")
def list_items(
    request: Request,
    q: str = "",
    categorie: str = "",
    date_debut: str = "",
    date_fin: str = "",
    page: int = 1,
):
    values = {"q": q, "categorie": categorie, "date_debut": date_debut, "date_fin": date_fin}
    page = max(page, 1)
    filters = {name: value for name, value in values.items() if value}
    items, errors, status = [], [], 200
    try:
        items = api_client.list_items(limit=21, skip=(page - 1) * 20, **filters)
    except ApiError as exc:
        if exc.status_code != 422:
            raise
        errors, status = exc.messages(), exc.status_code
    return templates.TemplateResponse(
        request=request,
        name="items/list.html",
        status_code=status,
        context={
            "items": items[:20],
            "categories": api_client.categories(),
            "values": values,
            "errors": errors,
            "previous": request.url.include_query_params(page=page - 1) if page > 1 else None,
            "next": request.url.include_query_params(page=page + 1) if len(items) > 20 else None,
        },
    )


def item_form_data(
    titre: str = Form(""),
    categorie: str = Form(""),
    description: str = Form(""),
    tarif_jour: str = Form(""),
    disponible: bool = Form(False),
):
    values = {
        "titre": titre,
        "description": description or None,
        "tarif_jour": tarif_jour,
        "disponible": disponible,
    }
    if categorie:
        values["categorie"] = categorie
    return values


def item_form(request, values, item_id=None, errors=None):
    return templates.TemplateResponse(
        request,
        "items/form.html",
        {
            "values": values,
            "categories": api_client.categories(),
            "item_id": item_id,
            "errors": errors or [],
        },
        status_code=422 if errors else 200,
    )


@router.get("/items/new")
def new_item(request: Request):
    return item_form(request, {"disponible": True, "categorie": "Autres"})


@router.post("/items")
def create_item(request: Request, token: Token, values: dict = Depends(item_form_data)):
    try:
        item = api_client.create_item(values, token=token)
    except ApiError as exc:
        if exc.status_code != 422:
            raise
        return item_form(request, values, errors=exc.messages())
    return RedirectResponse(f"/items/{item['id']}", status_code=303)


@router.get("/items/{item_id}")
def detail(
    request: Request,
    item_id: int,
    message: str | None = None,
    date_debut: str = "",
    date_fin: str = "",
):
    confirmations = {
        "reservee": "Réservation enregistrée.",
        "annulee": "Réservation annulée.",
        "terminee": "Prêt clôturé.",
        "avis": "Avis enregistré.",
        "modifie": "Annonce modifiée.",
    }
    dates = {"date_debut": date_debut, "date_fin": date_fin}
    return detail_page(request, item_id, message=confirmations.get(message), values=dates)


@router.get("/items/{item_id}/modifier")
def edit_item(request: Request, token: Token, item_id: int):
    user = api_client.me(token=token)
    item = api_client.get_item(item_id)
    if user["id"] != item["owner_id"]:
        raise ApiError(403, "Seul le propriétaire peut modifier cette annonce.")
    return item_form(request, item, item_id)


@router.post("/items/{item_id}/modifier")
def update_item(
    request: Request, token: Token, item_id: int, values: dict = Depends(item_form_data)
):
    try:
        api_client.update_item(item_id, values, token=token)
    except ApiError as exc:
        if exc.status_code != 422:
            raise
        return item_form(request, values, item_id, exc.messages())
    return RedirectResponse(f"/items/{item_id}?message=modifie", status_code=303)


@router.post("/items/{item_id}/supprimer")
def delete_item(request: Request, token: Token, item_id: int):
    try:
        api_client.delete_item(item_id, token=token)
    except ApiError as exc:
        if exc.status_code != 409:
            raise
        return detail_page(request, item_id, status_code=409, errors=exc.messages())
    return RedirectResponse("/items", status_code=303)
