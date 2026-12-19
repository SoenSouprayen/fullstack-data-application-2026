from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    AccesRefuse,
    ConflitMetier,
    EmailDejaUtilise,
    ErreurMetier,
    Introuvable,
)
from app.routers import auth, items, reservations, tableau

app = FastAPI(title="Emprent de Materiel-ESIEE PARIS — API", version="0.6.0")
app.include_router(auth.router)
app.include_router(items.router)
app.include_router(reservations.router)
app.include_router(tableau.router)


@app.get("/health", tags=["monitoring"])
def health():
    return {"status": "ok"}


@app.exception_handler(ErreurMetier)
def business_error(request: Request, exc: ErreurMetier):
    statuses = {Introuvable: 404, ConflitMetier: 409, AccesRefuse: 403, EmailDejaUtilise: 409}
    return JSONResponse(status_code=statuses.get(type(exc), 400), content={"detail": str(exc)})


@app.exception_handler(RequestValidationError)
def validation_error(request: Request, exc: RequestValidationError):
    # Ne pas recopier le mot de passe saisi dans une réponse d'erreur 422.
    errors = [
        {key: error[key] for key in ("type", "loc", "msg") if key in error}
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": jsonable_encoder(errors)})
