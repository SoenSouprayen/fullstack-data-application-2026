# Séance 1 — API en mémoire

Depuis ce dossier, lancer `docker compose up --build`, puis ouvrir [Swagger](http://localhost:8000/docs).

- `/items` permet de créer, lister, filtrer, remplacer, modifier et supprimer du matériel.
- `/reservations` permet de créer, lister, consulter et annuler une réservation. Les deux ressources ont des stockages indépendants.
- `/health` vérifie que l’API répond.

La commande `docker compose run --rm api pytest` vérifie le démarrage et le contrat OpenAPI. Les tests de comportement sont en séance 2. Un redémarrage vide les dictionnaires.

[Contrat des réservations](../SPEC-reservations.md) · [Revue](../REVIEW.md)
