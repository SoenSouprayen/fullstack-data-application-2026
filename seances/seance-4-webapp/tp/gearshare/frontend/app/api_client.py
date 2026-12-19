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

    def _send(self, method: str, url: str, **kwargs):
        try:
            response = self._http.request(method, url, **kwargs)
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

    def get_item(self, item_id: int):
        return self._send("GET", f"/items/{item_id}")

    def create_item(self, data: dict):
        return self._send("POST", "/items", json=data)

    def list_reservations(self, item_id: int):
        # Récupérer toutes les pages pour ne pas cacher les réservations anciennes.
        result, skip = [], 0
        while True:
            page = self._send(
                "GET", "/reservations", params={"item_id": item_id, "skip": skip, "limit": 100}
            )
            result.extend(page)
            if len(page) < 100:
                return result
            skip += 100

    def create_reservation(self, item_id: int, date_debut: str, date_fin: str):
        return self._send(
            "POST",
            "/reservations",
            json={"item_id": item_id, "date_debut": date_debut, "date_fin": date_fin},
        )

    def cancel_reservation(self, reservation_id: int, statut: str):
        return self._send("PATCH", f"/reservations/{reservation_id}", json={"statut": statut})


api_client = ApiClient(base_url=os.environ["API_BASE_URL"])
