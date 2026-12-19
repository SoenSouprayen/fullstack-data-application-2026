# Matrice d'autorisation

L'authentification répond à « qui êtes-vous ? » ; l'autorisation répond à « avez-vous le droit ? ». Un visiteur sans jeton reçoit 401 avec WWW-Authenticate: Bearer. Un utilisateur connecté qui enfreint une règle de propriété reçoit 403.

| Action | Anonyme | Propriétaire de l'objet | Emprunteur | Autre utilisateur connecté |
|---|---|---|---|---|
| GET /items et GET /items/{id} | 200 | 200 | 200 | 200 |
| GET /items/categories | 200 | 200 | 200 | 200 |
| GET /tableau-de-bord | 401 | 200, son bilan | 200, son bilan | 200, son bilan |
| POST /items | 401 | 201, objet à son nom | 201, objet à son nom | 201, objet à son nom |
| PUT /items/{id} | 401 | 200 | 403 | 403 |
| PATCH /items/{id} | 401 | 200 | 403 | 403 |
| DELETE /items/{id} | 401 | 204 sans réservation, sinon 409 | 403 | 403 |
| POST /reservations | 401 | 403, pas son propre matériel | 201 si créneau libre | 201 si créneau libre |
| GET /reservations | 401 | 200, ses prêts et emprunts | 200, ses prêts et emprunts | 200, liste filtrée à ses propres relations |
| GET /reservations/{id} | 401 | 200 | 200 | 403 |
| PATCH /reservations/{id} | 401 | 200 si active | 200 si active | 403 |
| POST /reservations/{id}/cloture | 401 | 200 si active | 403 | 403 |
| POST /reservations/{id}/avis | 401 | 403 | 201 si terminée et sans avis | 403 |
| PATCH /auth/me | 401 | 200, son nom | 200, son nom | 200, son nom |
| GET /auth/me | 401 | 200, son compte | 200, son compte | 200, son compte |

Les codes supposent une ressource existante et des données valides. Une ressource absente donne 404, une donnée invalide 422, un créneau déjà pris ou une deuxième annulation 409. Le catalogue reste public. Les réservations contiennent des informations privées : j'ajoute donc une règle de lecture limitée à l'emprunteur et au propriétaire du matériel. Un filtre item_id ne permet pas de contourner cette règle.

## Où sont les contrôles ?

Le tableau de bord déduit le compte du jeton. Les revenus et les notes reçues portent sur les objets de ce compte. Les échéances incluent les objets prêtés et empruntés. Le tarif journalier de chaque réservation vient de l’annonce verrouillée au moment de la réservation.

CurrentUser protège les routes et relit le compte en base. ItemService contrôle la propriété avant modification ou suppression. ReservationService interdit de réserver son propre objet et contrôle l'accès au détail et à l'annulation. Le repository applique le filtre de visibilité de la liste en SQL, avant la pagination.

Le serveur déduit owner_id et borrower_id du compte authentifié. Ces champs ne font plus partie des schémas d'entrée. Dans cette version, les champs inconnus sont ignorés : envoyer owner_id=Bob avec le jeton d'Alice crée bien un objet pour Alice. Le même test existe pour borrower_id. On pourrait choisir le bonus extra="forbid", mais l'attendu serait alors 422 plutôt que 201.

## Tests

Les trois profils (anonyme, propriétaire, autre) sont paramétrés pour chaque route items. Les quatre profils des réservations incluent aussi l'emprunteur. La suite vérifie l'historique filtré, l'identité issue du jeton et la propriété du service sans HTTP. Les clients Alice et Bob sont deux instances TestClient distinctes : ajouter un en-tête sur l'un ne connecte pas les autres.

Les tests de dates et de chevauchement de la séance 4 sont conservés et adaptés à l'authentification : neuf positions de créneaux, périodes jointives autorisées, annulation puis réutilisation du créneau, matériel indisponible. Les données de test sont annulées après chaque cas dans une base PostgreSQL distincte.
