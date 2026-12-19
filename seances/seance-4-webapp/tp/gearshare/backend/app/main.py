from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import AccesRefuse, ConflitMetier, ErreurMetier, Introuvable
from app.routers import items, reservations

app = FastAPI(title="GearShare API", version="0.4.0")
app.include_router(items.router)
app.include_router(reservations.router)


@app.get("/health", tags=["monitoring"])
def health():
    return {"status": "ok"}


@app.exception_handler(ErreurMetier)
def business_error(request: Request, exc: ErreurMetier):
    statuses = {Introuvable: 404, ConflitMetier: 409, AccesRefuse: 403}
    return JSONResponse(status_code=statuses.get(type(exc), 400), content={"detail": str(exc)})
