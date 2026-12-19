# Implémentation des avis

Statut proposé pour validation du binôme.

1. Réservations (service, router, tests) : clôture via POST avec un verrou sur la réservation, également utilisé pour l’annulation.
2. Avis (modèle, migration, repository, schéma, service, router et tests) : ajouter la table, vérifier emprunteur et état, insérer sous verrou. Le downgrade retire la table ajoutée.
3. Réputation (repository et router des annonces, schéma de réponse, tests) : agréger par annonce.
4. Frontend (client REST, routes, détail, tests) : afficher la note et proposer les actions selon le rôle.

| Critère | Vérification pytest | HTTP |
|---|---|---|
| C1 | test_ac_c_1_cloture | 200 |
| C2 | test_ac_c_2_propriete | 403 |
| C3 | test_ac_c_3_statut | 409 |
| C4 | test_ac_c_4_connexion | 401 |
| A1 | test_ac_a_1_creation | 201 |
| A2 | test_ac_a_2_connexion | 401 |
| A3 | test_ac_a_3_emprunteur | 403 |
| A4 | test_ac_a_4_statut | 409 |
| A5 | test_ac_a_5_unique | 409 |
| A6 | test_ac_a_6_note | 422 |
| A7 | test_ac_a_7_inconnue | 404 |
| R1 | test_ac_r_1_moyenne | 200 |
| R2 | test_ac_r_2_vide | 200 |

Recette : créer deux comptes, publier un objet, le réserver depuis le second compte, clôturer depuis le premier, puis noter depuis le second. Recharger l'annonce sans connexion et vérifier la note et le compteur. Soumettre une deuxième fois le formulaire et constater le conflit.

## Vérification par lot

| Lot | Commande depuis le dossier `Projet Finale` |
|---|---|
| Clôture | `docker compose run --rm backend pytest -k test_ac_c_` |
| Avis | `docker compose run --rm backend pytest -k 'test_ac_a_ or contraintes_avis'` |
| Détail | `docker compose run --rm backend pytest -k test_ac_r_` |
| Frontend | `docker compose run --rm --no-deps frontend python -m pytest -k 'avis or cloture'` |

Le retour arrière retire la table ajoutée. Il conserve les données du socle
et efface les avis soumis depuis l'introduction de la fonctionnalité.
