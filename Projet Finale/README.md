# Emprent de Materiel-ESIEE PARIS

Emprent de Materiel-ESIEE PARIS permet aux étudiants de publier du matériel, de le réserver pour une période et de laisser un avis après la restitution.

La note [Utilisation de l’IA dans le projet](UTILISATION_IA.md) précise les contributions de Codex au développement et aux tests.

## Démarrage local

Depuis ce dossier, avec Docker Desktop en fonctionnement, lancer les commandes suivantes.

```bash
test -f .env || cp .env.example .env
docker compose up --build -d --wait
```

Ouvrir [le catalogue](http://localhost:8080) ou [la documentation de l’API](http://localhost:8000/docs). Si un TP occupe déjà les ports 8000 et 8080, l’arrêter depuis son dossier.

Le backend applique les migrations Alembic avant de lancer FastAPI. PostgreSQL 17 conserve les données dans un volume nommé. Pour arrêter les trois services en gardant les données, utiliser `docker compose down`.

Le réglage `JWT_SECRET=GENERER_EN_LOCAL` de l’exemple génère une clé aléatoire de 32 octets par processus. Dans ce mode de démonstration, il faut se reconnecter après un redémarrage du backend. Pour garder les sessions, générer une clé avec `openssl rand -hex 32` et la placer dans le `.env` local. Ce fichier est ignoré par Git. Les cookies sont configurés pour HTTP local.

## Essai à deux comptes

1. Créer deux comptes dans deux sessions distinctes. Dans **Mon compte**, modifier le nom du premier utilisateur.
2. Avec ce compte, proposer une perceuse disponible dans **Outillage**. Vérifier le nom affiché et modifier le tarif.
3. Avec le second compte, chercher le matériel par catégorie, titre et dates. Ouvrir la fiche et réserver à partir d’aujourd’hui. L’emprunt apparaît dans **Historique** et **Tableau de bord**.
4. Refaire la recherche sur les mêmes dates. L’objet doit être absent. Un créneau qui commence le jour du retour reste possible.
5. Avec le premier compte, ouvrir le prêt depuis **Historique** et le clôturer.
6. Avec le second compte, attribuer une note. Le détail public indique la moyenne et le nombre d’avis. Une deuxième soumission est refusée.
7. Vérifier que le tableau de bord du premier compte indique le prêt terminé, le revenu estimé et la note. Modifier le prix de l’annonce et vérifier que l’estimation reste identique.

La suppression est réservée au propriétaire et possible tant que l’annonce n’a aucune réservation. Ensuite, le propriétaire peut la rendre indisponible pour conserver l’historique des deux comptes et les avis.

## Catégories et tableau de bord

Le [catalogue](http://localhost:8080/items) propose six catégories. Une ancienne annonce est classée dans **Autres**. Son propriétaire peut la reclasser avec **Modifier l’annonce**.

Après connexion, le [tableau de bord](http://localhost:8080/tableau-de-bord) présente les annonces, les prêts et emprunts en cours, les retards, les avis reçus et le bilan des prêts terminés. Les cinq premiers retours sont reliés aux fiches des objets. L’historique conserve la liste complète.

Une réservation active compte à partir du premier jour. Le retard commence le lendemain de la date de retour, à l’heure de Paris. Les revenus estimés correspondent au tarif journalier à la réservation multiplié par la durée réservée, jour du retour exclu. Seuls les prêts terminés sont comptés. Pour les réservations antérieures à la migration, le tarif retenu est celui de l’annonce lors de la mise à jour.

## Vérification

```bash
docker compose config --quiet
docker compose run --rm backend pytest --cov=app --cov-report=term-missing
docker compose run --rm --no-deps frontend python -m pytest
docker compose exec backend alembic check
```

Sur un volume neuf, PostgreSQL initialise aussi `gearshare_test`. Si cette base manque sur un ancien volume, la créer une seule fois avec `docker compose exec db createdb -U gearshare gearshare_test`. Les tests annulent leurs transactions dans cette base distincte.

## Organisation

Le frontend FastAPI rend les pages Jinja2 et appelle l’API par HTTP. Le backend valide les données avec Pydantic, applique les droits et les règles dans les services et confie les requêtes SQLAlchemy aux repositories.

| Fonctionnalité | Documents |
|---|---|
| Avis après restitution | [Fiche](docs/features/avis/fiche.md) et [plan](docs/features/avis/plan.md) |
| Recherche par créneau | [Fiche](docs/features/recherche/fiche.md) et [plan](docs/features/recherche/plan.md) |
| Compte et gestion des annonces | [Fiche](docs/features/compte/fiche.md) et [plan](docs/features/compte/plan.md) |
| Catégories | [Fiche](docs/features/categories/fiche.md) et [plan](docs/features/categories/plan.md) |
| Tableau de bord personnel | [Fiche](docs/features/tableau-de-bord/fiche.md) et [plan](docs/features/tableau-de-bord/plan.md) |

Voir aussi la [matrice des droits](docs/matrice-autorisations.md), la [revue du projet](docs/revue-projet.md) et les [instructions de travail](AGENTS.md).
