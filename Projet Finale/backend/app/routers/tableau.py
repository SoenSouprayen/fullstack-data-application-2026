from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.repositories.tableau import TableauRepository
from app.schemas.tableau import TableauRead
from app.services.tableau import TableauService

router = APIRouter(tags=["tableau de bord"])


@router.get("/tableau-de-bord", response_model=TableauRead)
def tableau_de_bord(current_user: CurrentUser, db: DbSession):
    return TableauService(TableauRepository(db)).resume(current_user)
