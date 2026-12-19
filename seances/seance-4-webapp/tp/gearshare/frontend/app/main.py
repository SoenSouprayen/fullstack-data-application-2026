from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.api_client import ApiError
from app.routers import items, reservations
from app.templating import BASE_DIR, templates

app = FastAPI(title="GearShare — frontend")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.include_router(items.router)
app.include_router(reservations.router)


@app.get("/")
def home():
    return RedirectResponse("/items", status_code=303)


@app.exception_handler(ApiError)
def api_error_page(request: Request, exc: ApiError):
    return templates.TemplateResponse(
        request=request,
        name="erreur.html",
        context={"message": " ".join(exc.messages())},
        status_code=exc.status_code,
    )
