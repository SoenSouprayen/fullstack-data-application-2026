from fastapi import APIRouter, HTTPException, Path, Query

from app.schemas.reservation import (
    ReservationCreate,
    ReservationRead,
    ReservationUpdate,
)

router = APIRouter(prefix="/reservations", tags=["reservations"])
FAKE_DB: dict[int, dict] = {}


def _next_id():
    return max(FAKE_DB, default=0) + 1


def find_reservation(reservation_id):
    if reservation_id not in FAKE_DB:
        raise HTTPException(404, f"Réservation {reservation_id} introuvable")
    return FAKE_DB[reservation_id]


@router.post("", response_model=ReservationRead, status_code=201)
def create_reservation(payload: ReservationCreate):
    reservation_id = _next_id()
    reservation = {"id": reservation_id, **payload.model_dump(), "statut": "active"}
    FAKE_DB[reservation_id] = reservation
    return reservation


@router.get("", response_model=list[ReservationRead])
def list_reservations(
    item_id: int | None = Query(None, ge=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    reservations = list(FAKE_DB.values())
    if item_id is not None:
        reservations = [r for r in reservations if r["item_id"] == item_id]
    return reservations[skip : skip + limit]


@router.get("/{reservation_id}", response_model=ReservationRead)
def get_reservation(reservation_id: int = Path(ge=1)):
    return find_reservation(reservation_id)


@router.post("/{reservation_id}/annuler", response_model=ReservationRead)
def cancel_reservation(reservation_id: int = Path(ge=1)):
    reservation = find_reservation(reservation_id)
    if reservation["statut"] == "annulee":
        raise HTTPException(409, "La réservation est déjà annulée")
    reservation["statut"] = "annulee"
    return reservation


@router.patch("/{reservation_id}", response_model=ReservationRead)
def update_reservation(payload: ReservationUpdate, reservation_id: int = Path(ge=1)):
    return cancel_reservation(reservation_id)
