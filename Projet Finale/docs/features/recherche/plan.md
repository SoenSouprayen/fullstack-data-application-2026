# Implémentation de la recherche

Statut proposé pour validation du binôme.

1. Valider le couple de dates dans le schéma de query et appliquer un NOT EXISTS corrélé avant pagination dans le repository des annonces.
2. Ajouter le formulaire GET au catalogue et relayer les erreurs de saisie.
3. Relancer les suites backend et frontend, puis comparer deux recherches jointives et chevauchantes sur le même objet.

| Critère | Test |
|---|---|
| D1 | test_ac_d_1_disponibles |
| D2 | test_ac_d_2_jointif |
| D3 | test_ac_d_3_dates |

Vérification backend : `docker compose run --rm backend pytest tests/test_recherche.py`.
Vérification frontend : `docker compose run --rm --no-deps frontend python -m pytest -k recherche`.
Ce lot utilise les dates et l'index de réservation existants. Il ne nécessite
aucune migration.
