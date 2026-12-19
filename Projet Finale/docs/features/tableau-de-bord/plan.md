# Plan du tableau de bord

[Fiche](fiche.md) à relire en binôme.

1. Enregistrer le tarif journalier de l'annonce dans chaque réservation, côté service. Reprendre les anciens tarifs par jointure pendant la migration. Tester une modification de prix après réservation.
2. Dans le repository, agréger les prêts terminés et les avis, puis limiter les échéances affichées indépendamment des compteurs. Le service fournit la date à Paris. Protéger `GET /tableau-de-bord` par CurrentUser.
3. Ajouter le lien de navigation, la page Jinja2 et l'appel HTTP authentifié. Tester la redirection de connexion, les valeurs vides et les liens vers les annonces.

| Critère | Test | Étape |
|---|---|---|
| TB1 | test_ac_tb_1_prive | 2 et 3 |
| TB2 | test_ac_tb_2_notes | 2 |
| TB3 | test_ac_tb_3_tarif | 1 et 2 |
| TB4 | test_ac_tb_4_dates | 2 |
| TB5 | test_ac_tb_5_echeances | 2 et 3 |

Exécuter `docker compose exec backend pytest -k tableau` puis `docker compose exec frontend python -m pytest -k tableau`.
En démo, comparer les deux comptes avant et après clôture, noter le prêt et modifier le tarif de l'annonce. Le retour à la migration des catégories retire les tarifs mémorisés. Les réservations sont conservées.
