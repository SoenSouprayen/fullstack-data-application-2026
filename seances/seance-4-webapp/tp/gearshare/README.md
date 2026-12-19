# TP 2 — GearShare avec PostgreSQL

## Démarrer depuis ce dossier

```bash
test -f .env || cp .env.example .env
docker compose up --build -d --wait
docker compose ps
```

- Pages : http://localhost:8080
- Documentation interactive : http://localhost:8000/docs
- Santé : http://localhost:8000/health

Copier .env.example est nécessaire au premier lancement. Le fichier .env est ignoré par Git. Docker Compose crée la base, attend qu'elle soit prête, puis l'entrypoint applique Alembic avant de lancer l'API. Le frontend attend ensuite le backend. Il n'y a aucune commande SQL préalable à lancer manuellement.

Deux utilisateurs de démonstration sont ajoutés automatiquement : Démo, propriétaire id 1, et Emprunteur démo, id 2 sur une base neuve. Ils utilisent des chaînes factices pour les mots de passe. Il n'y a pas encore d'authentification : ces valeurs provisoires seront remplacées en séance 5. Le catalogue est vide au premier lancement : cliquer sur « Proposer un objet » pour commencer.

## Comprendre les couches

| Dossier backend/app | Rôle dans le TP |
|---|---|
| routers | Reçoit HTTP, appelle le service et renvoie le schéma de réponse. |
| schemas | Valide le JSON et choisit ce qui est exposé dans les réponses. |
| services | Applique les règles : matériel disponible, prêt non chevauchant, annulation possible. |
| repositories | Exécute les requêtes SQLAlchemy et fait flush, sans commit. |
| models | Décrit les tables, relations, types et contraintes PostgreSQL. |
| db et api/deps.py | Gère l'engine et une session/transaction par requête. |
| core | Configuration et exceptions métier. |

Exemple : créer une réservation passe par router → schéma validé → service → repository → PostgreSQL. Le service vérifie les règles et le repository cherche les éventuels chevauchements. Une exception métier est traduite en HTTP dans un seul gestionnaire global.

Un modèle représente une ligne de table ; un schéma décrit une entrée ou une sortie de l'API. ItemRead expose le propriétaire avec seulement id et display_name, sans email ni password_hash. NUMERIC/Decimal conserve des montants exacts : le tarif apparaît comme une chaîne JSON, par exemple "8.50".

Le frontend possède ses dépendances et son ApiClient. Il ne charge jamais les modèles SQLAlchemy et ne reçoit pas les identifiants PostgreSQL. API_BASE_URL utilise le nom réseau backend, et DATABASE_URL utilise db.

## Vérifier l'API et la persistance

```bash
curl -X POST http://localhost:8000/items -H 'Content-Type: application/json' -d '{"owner_id":1,"titre":"Vélo de ville","tarif_jour":8.50}'
curl http://localhost:8000/items
curl -i http://localhost:8000/items/999999
docker compose exec db psql -U gearshare -d gearshare -c 'SELECT id,titre,tarif_jour FROM items;'
docker compose restart
```

Recharger ensuite /items : les objets sont toujours présents grâce au volume nommé. Un POST avec owner_id inexistant reçoit 404, sans insertion. Une exception après flush annule aussi les écritures : ce cas est couvert par un test de la vraie dépendance get_db.

Les routes de réservation permettent création, liste paginée/filtrée, détail et annulation par PATCH. Une fin inférieure ou égale au début donne 422 ; un chevauchement actif donne 409. Deux périodes jointives sont autorisées. La page de détail affiche les messages et garde les dates saisies.

## Tests PostgreSQL

La base dédiée est créée au premier démarrage sur un volume neuf.

```bash
docker compose exec backend pytest -q
docker compose exec frontend python -m pytest -q
```

Sur un ancien volume où cette base est absente, la créer une fois avec `docker compose exec db createdb -U gearshare gearshare_test`. Les tests utilisent TEST_DATABASE_URL et refusent une configuration qui cible la base principale. Chaque test travaille dans une transaction annulée à la fin. Les séquences peuvent avancer malgré le rollback : les identifiants ne sont pas forcément consécutifs.

Vérification effectuée : **17 tests backend et 7 tests frontend passent**. `alembic check` ne détecte aucun écart entre modèles et migration. Le démarrage depuis un volume vide et la conservation des données après redémarrage ont aussi été vérifiés.

La version en mémoire conserve les tests de séance 2 inchangés. Ceux du backend PostgreSQL sont adaptés au nouveau contrat : propriétaire obligatoire, données relationnelles et règles métier. Ils ne simulent pas PostgreSQL.

Mesure reproductible du N+1 sur la base de test :

```bash
docker compose exec backend python -m app.mesure_n1
```

Le SQL est affiché uniquement pendant cette expérience ; SQL_ECHO=false reste la valeur du rendu.

## Migrations et réponses écrites

```bash
docker compose exec backend alembic current
docker compose exec backend alembic check
docker compose exec db psql -U gearshare -d gearshare -c 'SELECT * FROM alembic_version;'
```

La migration initiale est versionnée et réversible. L'exercice temporaire de renommage a été appliqué et annulé ; sa correction et les résultats sont expliqués dans les documents demandés :

- [Choix des migrations](docs/choix-migrations.md) : quatre questions et justification de l'entrypoint.
- [Review des migrations](docs/review-migrations.md) : renommage, transactions, N+1 et contrat frontend.
- [Cas de chevauchement](docs/cas-tests-chevauchement.md) : dates, codes attendus et obtenus.
- [Review des couches](docs/review-couches.md) : grille complétée et règles métier.

Pour reconstruire depuis une base vide, uniquement si les données du TP peuvent être effacées :

```bash
docker compose down -v
docker compose up --build -d --wait
```

Sans -v, le volume et les données sont conservés. Pour arrêter simplement : `docker compose stop`.
