# Choix des migrations au démarrage

## Réponses aux quatre questions

1. **Deuxième démarrage.** `alembic upgrade head` lit `alembic_version`. Si la version est déjà la dernière, il ne rejoue pas la création des tables et ne touche pas aux données. Le seed cherche les utilisateurs de démonstration avant d'en ajouter : il ne les duplique pas.
2. **Une migration échoue.** Le script utilise `set -e` : il s'arrête dès qu'une commande échoue. Uvicorn ne démarre donc pas. `docker compose ps -a` montre le backend arrêté avec un code non nul ; `docker compose logs backend` donne l'erreur Alembic/PostgreSQL. Au premier lancement, le frontend attend le healthcheck du backend et ne démarre pas non plus.
3. **Trois instances en production.** Avec un entrypoint, les trois pourraient tenter la même migration en même temps et entrer en conflit. Avant de déployer plusieurs instances, il faudrait un job de migration unique, exécuté par le déploiement, puis seulement démarrer les instances. Le seed de démonstration ne doit pas servir en production.
4. **Mode reload.** Oui : l'entrypoint s'exécute au lancement du conteneur, avant le superviseur Uvicorn. Une modification de fichier recharge seulement le processus Python, sans relancer l'entrypoint. Si je crée une migration pendant le développement, je dois l'appliquer explicitement ou redémarrer le conteneur.

## Choix retenu : entrypoint.sh

Pour ce TP avec une seule instance, je choisis l'entrypoint : il garde exactement trois services et l'ordre est facile à suivre. La base devient healthy, le backend applique les migrations, ajoute les deux utilisateurs de démonstration, puis démarre Uvicorn. Le frontend attend ensuite que `/health` réponde.

Le `exec` remplace le processus shell par Uvicorn, qui reçoit correctement les signaux d'arrêt. Les commandes de maintenance (`pytest`, `alembic`) passent directement par `exec`, sans migrations implicites : cela permet notamment un `downgrade` volontaire.

Les migrations appartiennent à Alembic ; il n'y a pas de `create_all()` ni de migration dans le démarrage de FastAPI. `create_all()` est réservé à la base de test.
