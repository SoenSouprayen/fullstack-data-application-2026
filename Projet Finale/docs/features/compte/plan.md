# Plan de gestion du compte

Proposition à relire en binôme.

1. Ajouter un schéma de modification du nom et une opération sur le compte connecté. Réutiliser la table users et la route /auth/me. Exécuter les tests P1 à P3.
2. Conserver le contrôle du propriétaire dans le service des annonces. Vérifier la présence de réservations avant la suppression pour éviter la cascade. Les colonnes et l'index existent déjà. Exécuter P4 et P5.
3. Relier la page de compte, le formulaire de modification et les actions du propriétaire au client HTTP. Vérifier les redirections, les refus et la conservation des valeurs.

| Critère | Test | Résultat API |
|---|---|---|
| P1 | test_ac_p_1_nom | 200 |
| P2 | test_ac_p_2_connexion | 401 |
| P3 | test_ac_p_3_validation | 422 |
| P4 | test_ac_p_4_disponibilite | 200 ou 403 |
| P5 | test_ac_p_5_historique | 204 ou 409 |

Depuis le dossier `Projet Finale`, lancer `docker compose run --rm backend pytest -k test_ac_p_` puis `docker compose run --rm --no-deps frontend python -m pytest`. Depuis le navigateur, modifier le nom, publier une annonce, la réserver avec un second compte et vérifier que le propriétaire peut la rendre indisponible tout en conservant l'historique.
