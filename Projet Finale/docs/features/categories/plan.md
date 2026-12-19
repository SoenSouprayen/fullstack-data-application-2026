# Plan des catégories

[Fiche](fiche.md) à relire en binôme.

1. Ajouter la colonne obligatoire `items.categorie` avec une valeur par défaut et une contrainte SQL. Vérifier la montée depuis la migration des avis sur une copie de test.
2. Exposer les choix par `GET /items/categories`, valider les entrées avec Pydantic et filtrer dans ItemRepository avant la limite des résultats. Réutiliser le contrôle du propriétaire.
3. Relier le sélecteur au formulaire et au catalogue. Afficher la catégorie dans la liste et le détail. Vérifier la sélection après une erreur et un changement de page.

| Critère | Test | Étape |
|---|---|---|
| CAT1 | test_ac_cat_1_publication | 1 et 2 |
| CAT2 | test_ac_cat_2_modification | 2 |
| CAT3 | test_ac_cat_3_filtre | 2 et 3 |
| CAT4 | test_ac_cat_4_validation | 2 |

Exécuter `docker compose exec backend pytest -k categories` puis `docker compose exec frontend python -m pytest -k categorie`.
En démo, publier une perceuse dans Outillage, la retrouver par créneau, changer sa catégorie et retester le filtre. Le retour à la migration des avis supprime les classements sans supprimer les objets.
