from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse

from app.api_client import ApiError, api_client
from app.auth import COOKIE_JETON, COOKIE_SECURE, Token, safe_next
from app.templating import templates

router = APIRouter()


def login_page(request, *, email="", suivant="/items", errors=None, status_code=200):
    return templates.TemplateResponse(
        request=request,
        name="auth/connexion.html",
        context={"email": email, "suivant": safe_next(suivant), "errors": errors or []},
        status_code=status_code,
    )


@router.get("/connexion")
def login_form(request: Request, suivant: str = "/items"):
    return login_page(request, suivant=suivant)


@router.post("/connexion")
def login(
    request: Request, email: str = Form(""), password: str = Form(""), suivant: str = Form("/items")
):
    try:
        result = api_client.login(email, password)
    except ApiError as exc:
        if exc.status_code not in (401, 422):
            raise
        response = login_page(
            request,
            email=email,
            suivant=suivant,
            errors=exc.messages(),
            status_code=exc.status_code,
        )
        response.delete_cookie(COOKIE_JETON)
        return response
    response = RedirectResponse(safe_next(suivant), status_code=303)
    response.set_cookie(
        COOKIE_JETON,
        result["access_token"],
        max_age=result["expires_in"],
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        path="/",
    )
    return response


@router.get("/inscription")
def register_form(request: Request):
    return templates.TemplateResponse(
        request=request, name="auth/inscription.html", context={"values": {}, "errors": []}
    )


@router.post("/inscription")
def register(
    request: Request, email: str = Form(""), password: str = Form(""), display_name: str = Form("")
):
    try:
        api_client.register(email, password, display_name)
    except ApiError as exc:
        if exc.status_code not in (409, 422):
            raise
        return templates.TemplateResponse(
            request=request,
            name="auth/inscription.html",
            context={
                "values": {"email": email, "display_name": display_name},
                "errors": exc.messages(),
            },
            status_code=exc.status_code,
        )
    return RedirectResponse("/connexion?inscription=ok", status_code=303)


@router.post("/deconnexion")
def logout():
    response = RedirectResponse("/items", status_code=303)
    response.delete_cookie(
        COOKIE_JETON, path="/", secure=COOKIE_SECURE, httponly=True, samesite="lax"
    )
    return response


@router.get("/compte")
def account(request: Request, token: Token):
    user = api_client.me(token=token)
    return templates.TemplateResponse(request, "auth/compte.html", {"user": user, "errors": []})


@router.post("/compte")
def update_account(request: Request, token: Token, display_name: str = Form("")):
    try:
        api_client.update_profile(display_name, token=token)
    except ApiError as exc:
        if exc.status_code != 422:
            raise
        user = api_client.me(token=token)
        user["display_name"] = display_name
        return templates.TemplateResponse(
            request, "auth/compte.html", {"user": user, "errors": exc.messages()}, status_code=422
        )
    return RedirectResponse("/compte?modifie=ok", status_code=303)
