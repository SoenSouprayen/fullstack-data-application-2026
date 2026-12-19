# Emprent de Materiel-ESIEE PARIS

Projet Python 3.12. Backend FastAPI, SQLAlchemy 2, Alembic et PostgreSQL 17.
Frontend FastAPI et Jinja2. Il communique avec le backend uniquement par HTTP.

- Entrées HTTP : `backend/app/routers/` et `frontend/app/routers/`.
- Schémas d'entrée et de sortie : `backend/app/schemas/`.
- Règles métier et autorisation par ressource : `backend/app/services/`.
- Requêtes et écritures : `backend/app/repositories/`.
- Modèles et migrations : `backend/app/models/` et `backend/alembic/versions/`.

Depuis ce dossier, copiez `.env.example` dans `.env` si ce fichier manque, puis lancez `docker compose up --build`.

- Backend : `docker compose run --rm backend pytest --cov=app`.
- Frontend : `docker compose run --rm --no-deps frontend python -m pytest`.
- Migration : `docker compose run --rm backend alembic revision --autogenerate -m "description"`.
- Application : `docker compose run --rm backend alembic upgrade head`.

Valider les entrées avec Pydantic. Utiliser 401 sans identité, 403 sans droit, 404
pour une ressource absente, 409 pour un conflit métier et 422 pour une entrée invalide.
L'identité provient du jeton validé. Garder les secrets dans `.env` et versionner
chaque nouvelle migration sans réécrire celles déjà appliquées.

Pour une feature, partir de la fiche et du plan. Couvrir les cas de refus et nommer
les tests d'acceptation `test_ac_<story>_<critère>_...`. Relire le diff, vérifier
les migrations et exécuter les tests des deux applications avant la PR.
