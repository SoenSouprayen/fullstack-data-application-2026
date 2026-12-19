from urllib.parse import quote

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.api_client import ApiError
from app.auth import COOKIE_JETON, safe_next
from app.routers import auth, items, reservations
from app.templating import BASE_DIR, templates

app = FastAPI(title="Emprent de Materiel-ESIEE PARIS")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.include_router(auth.router)
app.include_router(items.router)
app.include_router(reservations.router)


@app.get("/")
def home():
    return RedirectResponse("/items", status_code=303)


@app.exception_handler(ApiError)
def api_error_page(request: Request, exc: ApiError):
    if exc.status_code == 401:
        path = request.url.path
        # Après connexion, revenir sur une page GET, sans rejouer un POST.
        if path == "/items" and request.method == "POST":
            path = "/items/new"
        elif path.endswith("/reservations"):
            path = path.removesuffix("/reservations")
        elif path.endswith(("/modifier", "/supprimer")):
            path = path.rsplit("/", 1)[0]
        elif "/reservations/" in path and path.startswith("/items/"):
            path = path.split("/reservations/", 1)[0]
        response = RedirectResponse(
            "/connexion?suivant=" + quote(safe_next(path), safe=""), status_code=303
        )
        response.delete_cookie(COOKIE_JETON)
        return response
    return templates.TemplateResponse(
        request=request,
        name="erreur.html",
        context={"message": " ".join(exc.messages())},
        status_code=exc.status_code,
    )
