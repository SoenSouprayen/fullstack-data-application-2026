from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse

from app.api_client import ApiError, api_client
from app.auth import Token, get_token
from app.templating import templates

router = APIRouter()


def detail_page(request, item_id, *, status_code=200, errors=None, values=None, message=None):
    return templates.TemplateResponse(
        request=request,
        name="items/detail.html",
        context={
            "item": api_client.get_item(item_id),
            "reservations": api_client.list_reservations(item_id, token=get_token(request))
            if get_token(request)
            else [],
            "errors": errors or [],
            "values": values or {},
            "message": message,
        },
        status_code=status_code,
    )


@router.get("/items")
def list_items(request: Request):
    return templates.TemplateResponse(
        request=request, name="items/list.html", context={"items": api_client.list_items(limit=100)}
    )


# La route fixe doit précéder /items/{item_id}.
@router.get("/items/new")
def new_item(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="items/form.html",
        context={"values": {"disponible": True}, "errors": []},
    )


@router.post("/items")
def create_item(
    request: Request,
    token: Token,
    titre: str = Form(""),
    description: str = Form(""),
    tarif_jour: str = Form(""),
    disponible: bool = Form(False),
):
    # Garder des chaînes permet de confier aussi les erreurs de format au backend.
    values = {
        "titre": titre,
        "description": description or None,
        "tarif_jour": tarif_jour,
        "disponible": disponible,
    }
    try:
        item = api_client.create_item(values, token=token)
    except ApiError as exc:
        if exc.status_code != 422:
            raise
        return templates.TemplateResponse(
            request=request,
            name="items/form.html",
            context={"values": values, "errors": exc.messages()},
            status_code=422,
        )
    return RedirectResponse(f"/items/{item['id']}", status_code=303)


@router.get("/items/{item_id}")
def detail(request: Request, item_id: int, message: str | None = None):
    confirmations = {"reservee": "Réservation enregistrée.", "annulee": "Réservation annulée."}
    return detail_page(request, item_id, message=confirmations.get(message))
