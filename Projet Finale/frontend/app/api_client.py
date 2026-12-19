import os
from typing import Any

import httpx


class ApiError(Exception):
    def __init__(self, status_code: int, detail: Any):
        super().__init__(str(detail))
        self.status_code = status_code
        self.detail = detail

    def messages(self) -> list[str]:
        # FastAPI renvoie une liste pour une validation, une chaîne pour un 404.
        if isinstance(self.detail, list):
            return [
                f"{e.get('loc', ['champ'])[-1]} : {e.get('msg', 'Valeur invalide')}"
                if isinstance(e, dict)
                else str(e)
                for e in self.detail
            ]
        return [str(self.detail or "Une erreur est survenue.")]


class ApiClient:
    def __init__(self, base_url: str, timeout: float = 10):
        self._http = httpx.Client(base_url=base_url, timeout=timeout)

    def _send(self, method: str, url: str, *, token: str | None = None, **kwargs):
        try:
            headers = {"Authorization": f"Bearer {token}"} if token else {}
            response = self._http.request(method, url, headers=headers, **kwargs)
        except httpx.RequestError as exc:
            raise ApiError(503, "Le service est momentanément indisponible.") from exc
        if response.is_error:
            try:
                detail = response.json().get("detail", "Erreur du backend")
            except (ValueError, AttributeError):
                detail = "Réponse invalide du backend."
            raise ApiError(response.status_code, detail)
        return response.json() if response.content else None

    def list_items(self, **params):
        return self._send("GET", "/items", params=params)

    def categories(self):
        return self._send("GET", "/items/categories")

    def tableau(self, *, token):
        return self._send("GET", "/tableau-de-bord", token=token)

    def get_item(self, item_id: int):
        return self._send("GET", f"/items/{item_id}")

    def create_item(self, data: dict, *, token: str | None):
        return self._send("POST", "/items", token=token, json=data)

    def update_item(self, item_id, data, *, token):
        return self._send("PATCH", f"/items/{item_id}", token=token, json=data)

    def delete_item(self, item_id, *, token):
        return self._send("DELETE", f"/items/{item_id}", token=token)

    def list_reservations(self, item_id: int | None = None, *, token: str | None):
        # Récupérer toutes les pages pour ne pas cacher les réservations anciennes.
        result, skip = [], 0
        while True:
            params = {"skip": skip, "limit": 100}
            if item_id is not None:
                params["item_id"] = item_id
            page = self._send("GET", "/reservations", token=token, params=params)
            result.extend(page)
            if len(page) < 100:
                return result
            skip += 100

    def create_reservation(
        self, item_id: int, date_debut: str, date_fin: str, *, token: str | None
    ):
        return self._send(
            "POST",
            "/reservations",
            token=token,
            json={"item_id": item_id, "date_debut": date_debut, "date_fin": date_fin},
        )

    def cancel_reservation(self, reservation_id: int, statut: str, *, token: str | None):
        return self._send(
            "PATCH", f"/reservations/{reservation_id}", token=token, json={"statut": statut}
        )

    def me(self, *, token):
        return self._send("GET", "/auth/me", token=token)

    def update_profile(self, display_name, *, token):
        return self._send("PATCH", "/auth/me", token=token, json={"display_name": display_name})

    def close_reservation(self, reservation_id, *, token):
        return self._send("POST", f"/reservations/{reservation_id}/cloture", token=token)

    def create_avis(self, reservation_id, note, commentaire, *, token):
        return self._send(
            "POST",
            f"/reservations/{reservation_id}/avis",
            token=token,
            json={"note": note, "commentaire": commentaire},
        )

    def login(self, email: str, password: str):
        return self._send("POST", "/auth/login", data={"username": email, "password": password})

    def register(self, email: str, password: str, display_name: str):
        return self._send(
            "POST",
            "/auth/register",
            json={"email": email, "password": password, "display_name": display_name},
        )


api_client = ApiClient(base_url=os.environ["API_BASE_URL"])
