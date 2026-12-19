from datetime import date

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse

from app.api_client import ApiError, api_client
from app.auth import Token
from app.routers.items import detail_page
from app.templating import templates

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
        return detail_page(request, item_id, status_code=409, errors=exc.messages())
    return RedirectResponse(f"/items/{item_id}?message=annulee", status_code=303)


@router.get("/tableau-de-bord")
def tableau_de_bord(request: Request, token: Token):
    tableau = api_client.tableau(token=token)
    tableau["jour"] = date.fromisoformat(tableau["jour"])
    for retour in tableau["retours"]:
        retour["date_fin"] = date.fromisoformat(retour["date_fin"])
    return templates.TemplateResponse(request, "reservations/tableau.html", {"stats": tableau})


@router.get("/historique")
def history(request: Request, token: Token):
    return templates.TemplateResponse(
        request=request,
        name="reservations/history.html",
        context={
            "reservations": api_client.list_reservations(token=token),
            "user": api_client.me(token=token),
        },
    )


@router.post("/items/{item_id}/reservations/{reservation_id}/cloture")
def close_reservation(request: Request, token: Token, item_id: int, reservation_id: int):
    try:
        api_client.close_reservation(reservation_id, token=token)
    except ApiError as exc:
        if exc.status_code != 409:
            raise
        return detail_page(request, item_id, status_code=409, errors=exc.messages())
    return RedirectResponse(f"/items/{item_id}?message=terminee", status_code=303)


@router.post("/items/{item_id}/reservations/{reservation_id}/avis")
def create_avis(
    request: Request,
    token: Token,
    item_id: int,
    reservation_id: int,
    note: str = Form(""),
    commentaire: str = Form(""),
):
    # Transmettre un entier JSON quand la valeur du formulaire est un entier.
    try:
        value = int(note)
    except ValueError:
        value = note
    try:
        api_client.create_avis(reservation_id, value, commentaire or None, token=token)
    except ApiError as exc:
        if exc.status_code not in (409, 422):
            raise
        return detail_page(
            request,
            item_id,
            status_code=exc.status_code,
            errors=exc.messages(),
            values={"avis_id": reservation_id, "note": note, "commentaire": commentaire},
        )
    return RedirectResponse(f"/items/{item_id}?message=avis", status_code=303)
