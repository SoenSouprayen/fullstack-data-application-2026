# Review du schéma — séance 3

## Ma décision sur la suppression d'un compte

Pour GearShare, je préfère désactiver ou anonymiser un compte plutôt que le supprimer physiquement : les autres utilisateurs doivent conserver l'historique des prêts sur son matériel, ainsi que ses propres emprunts. Pour le TP, je conserve exactement les cascades demandées en v1 ; elles ne représentent pas cette future politique de conservation.

## Comprendre les mécanismes

- Une clé primaire identifie une ligne. `GENERATED ALWAYS AS IDENTITY` produit automatiquement son numéro.
- `NOT NULL` impose une valeur ; `UNIQUE` interdit les doublons ; `CHECK` vérifie une condition ; une clé étrangère impose que la ligne référencée existe.
- La clé étrangère de l’avis référence le couple `(id, statut)` de la réservation. PostgreSQL demande que ce couple soit unique. Dans `avis`, le statut vaut toujours `terminee` grâce à `DEFAULT`, `NOT NULL` et `CHECK`. Un avis sur un prêt actif et la réouverture d’un prêt déjà noté sont donc refusés.
- Cette solution ajoute une colonne constante et un index unique. Elle remplace deux fonctions et deux déclencheurs par les contraintes vues en cours.
- Un seul avis est possible grâce à `UNIQUE (reservation_id)`. La note est un entier de 1 à 5 et le commentaire est facultatif.
- L'auteur de l'avis est l'emprunteur indiqué par la réservation. Vérifier que l'utilisateur connecté est bien cet emprunteur reste une responsabilité de l'API : le SQL du TP ne possède pas d'identité de connexion par utilisateur métier.
- `item_tags` représente la relation plusieurs-à-plusieurs : une ligne est une association matériel/tag. Sa clé composite interdit de poser deux fois le même tag sur le même matériel.
- La contrainte d'exclusion `reservations_no_overlap` interdit deux périodes actives qui se recoupent sur le même matériel, y compris lors d'écritures concurrentes. `btree_gist` permet de combiner l'égalité sur l'identifiant et le chevauchement des dates. La période est `[début, fin[` : deux locations consécutives sont autorisées.

## Grille de review

| Point de contrôle | OK / KO | Ce que j'ai vérifié ou corrigé |
|---|---|---|
| Chaque table a une clé primaire | OK | Identité pour les entités, clé composite pour item_tags. |
| Clés étrangères déclarées avec REFERENCES | OK | Chaque relation référence une clé primaire existante. |
| ON DELETE explicites et cohérents | OK avec réserve v1 | Associations supprimées en cascade ; avis en RESTRICT pour protéger l'historique. borrower_id garde le NO ACTION implicite imposé par l'énoncé. Les cascades de v1 sont conservées pour l'exercice, mais à revoir en production selon la décision ci-dessus. |
| Un seul avis par réservation | OK | Contrainte avis_reservation_id_key. |
| Note bornée de 1 à 5 | OK | Contrainte avis_note_check. |
| Clé primaire composite item/tag | OK | item_tags_pkey sur (item_id, tag_id). |
| Libellé unique | OK | tags_libelle_key ; tags_libelle_lower_check impose les minuscules et refuse le vide. |
| Contraintes nommées | OK | PK, FK, UNIQUE, CHECK et EXCLUDE ont un nom explicite. NOT NULL reste une propriété de colonne en PostgreSQL 16. |
| Index sur les clés étrangères | OK | Index explicites pour owner_id, item_id, borrower_id et tag_id. UNIQUE indexe avis.reservation_id ; la PK composite couvre item_tags.item_id. |
| Non-chevauchement | OK | Contrainte EXCLUDE partielle sur les réservations actives. |
| Montants et horodatages | OK | NUMERIC(10,2), TIMESTAMPTZ ; DATE pour les jours de location. |

`ON DELETE RESTRICT` sur les avis peut aussi bloquer une suppression en cascade depuis un matériel : c'est une protection volontaire des avis. Le script d'expérience de l'étape 2 est lancé sans avis, sur le seed initial.

## Étape 2 : les erreurs attendues

Messages obtenus lors des essais invalides (serveur en anglais) :

```text
23505: duplicate key value violates unique constraint "users_email_key"
23503: insert or update on table "items" violates foreign key constraint "items_owner_id_fkey"
23514: new row for relation "items" violates check constraint "items_tarif_jour_check"
23514: new row for relation "reservations" violates check constraint "reservations_dates_check"
23514: new row for relation "reservations" violates check constraint "reservations_statut_check"
23503: update or delete on table "users" violates foreign key constraint "reservations_borrower_id_fkey" on table "reservations"
```

| Essai | Contrainte attendue | Pourquoi la base refuse |
|---|---|---|
| Email Alice en double | users_email_key | L'email existe déjà. |
| Propriétaire 999 | items_owner_id_fkey | Aucun utilisateur 999. |
| Tarif négatif | items_tarif_jour_check | Le montant doit être strictement positif. |
| Fin avant début | reservations_dates_check | La fin doit suivre le début. |
| Statut inventé | reservations_statut_check | Seulement active, annulee ou terminee. |
| Suppression de Bob | reservations_borrower_id_fkey | Bob est emprunteur de la réservation 1. |

Avant la suppression : Bob a 2 items. Après le refus : il en a encore 2 et les 3 réservations existent. Une instruction SQL est atomique : la suppression ne peut pas réussir à moitié.

Avec la FK emprunteur temporairement passée à CASCADE : Bob disparaît et possède 0 item ; les 3 réservations disparaissent. La réservation 1 est perdue par Alice (propriétaire du vélo), via borrower_id → Bob. La réservation 2 est perdue par Alice (emprunteuse de la tente), via owner_id → items de Bob → item_id. La réservation 3 est perdue par Chloé (emprunteuse de l'appareil), par le même chemin. Le script annule cette expérience par ROLLBACK ; une reconstruction complète permet aussi de retrouver le seed.

## Vérification de l'extension

`sql/tests-contraintes.sql` contient les quatre INSERT invalides demandés et des cas supplémentaires : avis sur prêt actif, changement du statut d'un prêt avec avis, chevauchement et tag en majuscules. Chaque erreur attendue est indiquée en commentaire. Des points de sauvegarde permettent de continuer après chaque échec ; le ROLLBACK final enlève les données d'essai. Les séquences peuvent néanmoins avoir avancé, même après une erreur ou un ROLLBACK : un identifiant n'est pas un compteur sans trous.

Références : [contraintes PostgreSQL 16](https://www.postgresql.org/docs/16/ddl-constraints.html), [btree_gist](https://www.postgresql.org/docs/16/btree-gist.html).
