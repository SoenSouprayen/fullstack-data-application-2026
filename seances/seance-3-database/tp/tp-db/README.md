# TP séance 3 — GearShare

Ce dossier contient le travail des étapes 0 à 6. Tout le code métier est en SQL, comme demandé. Les explications détaillées se trouvent dans les commentaires des scripts, dans `TRANSACTIONS.md`, `REVIEW-schema.md` et `MESURES.md`.

## 0. Démarrer PostgreSQL

Depuis ce dossier, avec Docker Desktop lancé :

```bash
docker compose up -d --wait
docker compose ps
docker compose exec db psql -U gearshare -d gearshare
```

Dans psql :

```sql
SELECT version();
\dt
\d items
\d reservations
\q
```

Le service utilise PostgreSQL 16. Le port 5432 permet la connexion depuis l'ordinateur. Le volume nommé conserve les données à l'arrêt ; le montage `:ro` permet au conteneur de lire les scripts sans les modifier. Le healthcheck vérifie que PostgreSQL accepte les connexions.

## 1 et 2. Schéma et données

Sur un volume vide, PostgreSQL exécute dans l'ordre `01-schema.sql`, `02-seed.sql`, puis `03-schema-v2.sql`. On obtient 3 utilisateurs, 4 matériels, 3 réservations et les tables de l'extension encore vides. Les identifiants sont générés par la base.

Pour reconstruire **uniquement la base de ce TP**, en effaçant les données de son volume :

```bash
docker compose down -v
docker compose up -d --wait
```

C'est l'option A demandée : les scripts d'initialisation ne se rejouent que si le volume est vide. Pour observer exactement les étapes intermédiaires, démarrer avec `sql/init/` vide puis appliquer les fichiers un par un, comme dans l'énoncé ; une base livrée complète contient déjà la v2.

```bash
docker compose exec -T db psql -X -U gearshare -d gearshare < sql/etape-2.sql
```

Les erreurs de ce script sont volontaires. La première suppression de Bob est refusée car il est emprunteur. Le script essaie ensuite la cascade dans une transaction et annule l'expérience : les données et la clé étrangère initiales reviennent. La réponse métier et les chemins des cascades sont expliqués dans `REVIEW-schema.md`.

## 3. Les huit requêtes

```bash
docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U gearshare -d gearshare < sql/requetes.sql
```

À exécuter avant l'ajout des 200 000 matériels. Chaque résultat attendu est en commentaire. Le point essentiel est la requête 4 : `LEFT JOIN` conserve la Perceuse même sans réservation et `COUNT(r.id)` donne bien zéro. `ILIKE` ignore la casse mais pas l'accent de « Vélo ».

## 4. Transactions

Suivre les deux terminaux A et B dans `TRANSACTIONS.md`, puis :

```bash
docker compose exec -T db psql -X -U gearshare -d gearshare < sql/transactions-atomicite.sql
```

`BEGIN` ouvre un ensemble de modifications, `COMMIT` les valide et `ROLLBACK` les annule. Si une instruction échoue, la transaction est en erreur : les commandes suivantes sont refusées et `COMMIT` répond `ROLLBACK`. Le vélo reste donc disponible et aucune réservation de novembre n'est conservée.

## 5. Mesures des index

Sur le jeu initial, une seule fois :

```bash
docker compose exec -T db psql -X -U gearshare -d gearshare < sql/mesures.sql
```

`generate_series` fabrique les 200 000 numéros ; `random()` fournit les tarifs, convertis en `NUMERIC` et arrondis à deux décimales. `ANALYZE` met à jour les statistiques utilisées pour choisir un plan. `EXPLAIN ANALYZE` exécute la requête et affiche son travail réel. Les temps et leur interprétation sont dans `MESURES.md`. Reconstruire la base avant de rejouer ce script, sinon les matériels sont dupliqués et les index existent déjà.

## 6. Extension et review

Lire `sql/init/03-schema-v2.sql` puis `REVIEW-schema.md` : avis, tags, relation plusieurs-à-plusieurs et exclusion des périodes actives qui se chevauchent.

```bash
docker compose exec -T db psql -X -U gearshare -d gearshare < sql/tests-contraintes.sql
```

Les erreurs attendues portent les noms indiqués en commentaire. Les `SAVEPOINT` permettent de revenir avant chaque essai invalide et de continuer ; le `ROLLBACK` final enlève toutes les données d'essai. Les séquences d'identifiants peuvent avancer malgré une annulation : les trous sont normaux.

Les propositions « pour aller plus loin » du sujet sont facultatives. Le bonus demandé sur `LIKE 'préfixe%'` est mesuré dans l'étape 5.
