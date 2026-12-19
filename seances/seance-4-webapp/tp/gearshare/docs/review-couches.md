# Review de la verticale reservations

| Point de contrôle | OK / KO | Vérification ou correction |
|---|---|---|
| Aucun SQL ni requête SQLAlchemy dans le router | OK | Le router construit le service et lui passe le schéma validé. |
| Aucune HTTPException dans le service | OK | Introuvable et ConflitMetier sont des exceptions Python sans code HTTP. |
| Aucun commit dans le repository | OK | Les écritures utilisent flush ; get_db valide la requête entière. |
| response_model sur les quatre routes | OK | ReservationRead, ou liste de ReservationRead. |
| Lecture depuis un objet SQLAlchemy, sans champ interne | OK | from_attributes=True ; aucun mot de passe ni email dans les réponses. |
| Chevauchement dans tous les cas | OK | debut_existant < fin_demandee ET fin_existante > debut_demande ; cas englobant et inclus testés. |
| Pas de f-string dans une requête SQL | OK | Les expressions SQLAlchemy lient les paramètres ; les f-strings des messages ne sont pas du SQL. |
| Pas de N+1 sur GET /reservations | OK | Le schéma ne parcourt pas item ni borrower : une requête suffit. Si on enrichit ce schéma, il faudra un chargement explicite. |
| Migration relue et downgrade testé | OK | Tables dans l'ordre users, items, reservations ; suppression dans l'ordre inverse ; aller-retour exécuté. |
| Dépendances justifiées | OK | SQLAlchemy : ORM ; psycopg : PostgreSQL ; Alembic : migrations ; pydantic-settings : configuration. Le frontend utilise pytest pour les tests de pages. |

## Règles et transactions

Le service vérifie l'existence et la disponibilité du matériel, l'existence de l'emprunteur et le chevauchement. Le repository contient la requête de recherche de conflit. Le schéma Pydantic rejette une fin antérieure ou égale au début. Les CHECK PostgreSQL protègent également les dates et le statut.

Deux demandes simultanées pourraient toutes deux lire « aucun conflit ». Le service verrouille donc la ligne de l'item avec `FOR UPDATE` avant de vérifier : la deuxième requête attend la validation de la première et relit ensuite les réservations. La modification de disponibilité prend le même verrou. L’annulation verrouille directement la réservation. Cette garantie suppose que les réservations passent par ce service ; des écritures SQL directes peuvent encore créer des chevauchements. Une contrainte EXCLUDE serait un complément en base.

La dépendance get_db fait commit en cas de succès, rollback en cas d'exception, puis ferme toujours la session. Un flush ne remplace pas un commit. Les repositories ne décident donc pas chacun de leur transaction.

Le compte de démonstration n'est pas une authentification. L'emprunteur temporaire vaut 2 et le propriétaire envoyé par le frontend vaut 1 ; ces choix sont marqués TODO séance 5. Les autorisations utilisateur seront traitées à cette séance.
