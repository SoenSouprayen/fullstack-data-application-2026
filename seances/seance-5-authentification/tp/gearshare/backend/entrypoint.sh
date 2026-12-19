#!/bin/sh
set -e
# Les commandes de maintenance (pytest, alembic) ne démarrent pas le serveur.
if [ "$1" = "uvicorn" ]; then
    alembic upgrade head
    python -m app.seed
fi
exec "$@"
