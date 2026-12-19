# Séance 2 — Tests de l’API

Depuis ce dossier, lancer les tests dans le conteneur.

```bash
docker compose build
docker compose run --rm api pytest --cov=app --cov-report=term-missing
```

La fixture `client` de `tests/conftest.py` vide les deux dictionnaires et ouvre un `TestClient`. Les fixtures `item_velo` et `reservation_active` préparent les données par l’API. Chaque test peut s’exécuter seul.

Les tests vérifient les filtres avant la pagination, les erreurs de saisie, le remplacement complet, la modification partielle, la suppression et la double annulation. Après un refus de modification, une nouvelle lecture vérifie que l’objet a gardé ses valeurs.

Pour essayer les routes à la main, lancer `docker compose up` puis ouvrir [Swagger](http://localhost:8000/docs).
