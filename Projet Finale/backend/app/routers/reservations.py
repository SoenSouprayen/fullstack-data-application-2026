from fastapi import APIRouter, Path, Query

from app.api.deps import CurrentUser, DbSession
from app.repositories.avis import AvisRepository
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository
from app.schemas.avis import AvisCreate, AvisRead
from app.schemas.reservation import (
    ReservationCreate,
    ReservationHistory,
    ReservationRead,
    ReservationUpdate,
)
from app.services.avis import AvisService
from app.services.reservation import ReservationService

router = APIRouter(prefix="/reservations", tags=["reservations"])


def service(db):
    return ReservationService(ReservationRepository(db), ItemRepository(db))


@router.post("", response_model=ReservationRead, status_code=201)
def create_reservation(payload: ReservationCreate, current_user: CurrentUser, db: DbSession):
    return service(db).create(payload, current_user_id=current_user.id)


@router.get("", response_model=list[ReservationHistory])
def list_reservations(
    current_user: CurrentUser,
    db: DbSession,
    item_id: int | None = Query(None, ge=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    return service(db).list(
        current_user_id=current_user.id, item_id=item_id, skip=skip, limit=limit
    )


@router.get("/{reservation_id}", response_model=ReservationRead)
def get_reservation(current_user: CurrentUser, db: DbSession, reservation_id: int = Path(ge=1)):
    return service(db).get(reservation_id, current_user_id=current_user.id)


@router.patch("/{reservation_id}", response_model=ReservationRead)
def cancel_reservation(
    payload: ReservationUpdate,
    current_user: CurrentUser,
    db: DbSession,
    reservation_id: int = Path(ge=1),
):
    return service(db).cancel(reservation_id, current_user_id=current_user.id)


@router.post("/{reservation_id}/cloture", response_model=ReservationRead)
def close_reservation(current_user: CurrentUser, db: DbSession, reservation_id: int = Path(ge=1)):
    return service(db).close(reservation_id, current_user_id=current_user.id)


@router.post("/{reservation_id}/avis", response_model=AvisRead, status_code=201)
def create_avis(
    payload: AvisCreate, current_user: CurrentUser, db: DbSession, reservation_id: int = Path(ge=1)
):
    reviews = AvisService(AvisRepository(db), ReservationRepository(db))
    return reviews.create(reservation_id, payload, current_user_id=current_user.id)
