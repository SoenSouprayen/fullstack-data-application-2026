# Revue des réservations

| Vérification | Résultat et correction |
|---|---|
| Codes HTTP | La création renvoie 201. Une réservation inconnue donne 404. La première annulation donne 200, la seconde 409. |
| Réponses | Les quatre routes ont un `response_model`. La liste renvoie une liste de `ReservationRead`. |
| Dates | Le validateur de `ReservationCreate` refuse une fin antérieure ou égale au début avec 422. |
| Stockage | Le dictionnaire des réservations est indépendant de celui des objets. Le TP autorise donc une réservation pour un identifiant positif sans objet associé. |
| Identifiants | Le compteur global a été remplacé par le calcul du prochain identifiant présenté en séance 2. |
| Fonctions | Les routes utilisent `def`. Elles ne font aucun appel asynchrone. |
| Dépendances | FastAPI et Pydantic suffisent pour la ressource. pytest, pytest-cov et httpx servent aux tests. |
| Ordre des routes | Le suffixe `/annuler` ajoute un segment au chemin. Il ne peut pas être confondu avec le détail. |
| Cas absent | `POST /reservations/999/annuler` passe par la même recherche que le détail et renvoie 404 si la réservation manque. |

Lors de la revue du CRUD, un `PATCH` avec un titre nul pouvait modifier le dictionnaire avant que la validation de la réponse échoue. Le schéma refuse maintenant la requête avant toute écriture. Seule la description peut être effacée avec `null`.
