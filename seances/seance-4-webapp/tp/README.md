# Séance 4 — Application web et PostgreSQL

Le sujet est réparti en deux fichiers : [TP 1 frontend](tp1-frontend.md) et [TP 2 backend/base](tp2-backend-db.md). Les deux versions sont conservées pour pouvoir comparer.

| Dossier | Contenu | Stockage |
|---|---|---|
| [gearshare-memoire](gearshare-memoire/README.md) | TP 1 : frontend et API des séances 1–2 | Dictionnaires Python |
| [gearshare](gearshare/README.md) | TP 2 : frontend, backend en couches, migrations | PostgreSQL |

Depuis ce dossier, lancer le TP 2 avec les commandes suivantes.

```bash
cd gearshare
test -f .env || cp .env.example .env
docker compose up --build -d --wait
```

Frontend : http://localhost:8080 ; documentation de l'API : http://localhost:8000/docs.

Les deux versions utilisent les mêmes ports : arrêter l'une avec `docker compose stop` depuis son dossier avant de démarrer l'autre. Elles portent des noms de projet Compose différents pour isoler leurs conteneurs. La base de séance 3 reste indépendante : celle de séance 4 ne publie pas le port PostgreSQL sur la machine.

Les réponses écrites demandées sont dans [gearshare/docs](gearshare/docs/review-migrations.md). Les README de chaque version expliquent leur fonctionnement et les commandes de vérification. Les exercices optionnels ne sont pas tous implémentés ; les tests frontend et les tests PostgreSQL sont inclus.
