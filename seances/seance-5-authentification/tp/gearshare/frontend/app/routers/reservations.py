from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse

from app.api_client import ApiError, api_client
from app.auth import Token
from app.routers.items import detail_page

router = APIRouter()


@router.post("/items/{item_id}/reservations")
def create_reservation(
    request: Request,
    token: Token,
    item_id: int,
    date_debut: str = Form(""),
    date_fin: str = Form(""),
):
    try:
        api_client.create_reservation(item_id, date_debut, date_fin, token=token)
    except ApiError as exc:
        if exc.status_code not in (422, 409):
            raise
        return detail_page(
            request,
            item_id,
            status_code=exc.status_code,
            errors=exc.messages(),
            values={"date_debut": date_debut, "date_fin": date_fin},
        )
    return RedirectResponse(f"/items/{item_id}?message=reservee", status_code=303)


@router.post("/reservations/{reservation_id}")
def cancel_reservation(
    request: Request,
    token: Token,
    reservation_id: int,
    item_id: int = Form(...),
    statut: str = Form(...),
):
    try:
        api_client.cancel_reservation(reservation_id, statut, token=token)
    except ApiError as exc:
        if exc.status_code != 409:
            raise
        return detail_page(
            request, item_id, status_code=409, errors=["Cette réservation est déjà annulée."]
        )
    return RedirectResponse(f"/items/{item_id}?message=annulee", status_code=303)
