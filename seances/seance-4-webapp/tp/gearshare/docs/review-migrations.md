# Review des migrations et changements de contrat

## Configuration et transaction

Dans Docker, DATABASE_URL utilise l'hôte `db`, nom du service joignable sur le réseau Compose. `localhost` depuis le backend désignerait le backend lui-même. Le frontend reçoit uniquement API_BASE_URL : il n'a ni accès PostgreSQL ni identifiants de base.

Si une route lève une exception après un ajout ou même après un flush, get_db annule la transaction : l'objet n'est pas conservé. Le cas testé d'un propriétaire inexistant renvoie 404, sans insertion en base. Le service détecte ce cas avant l'écriture ; une violation de contrainte restant possible est traduite en conflit et provoque aussi un rollback.

Je choisis un gestionnaire global des exceptions métier pour centraliser les codes 404, 409 et 403 et éviter de répéter le même try/except dans chaque route. Les services restent utilisables sans FastAPI.

## Migration initiale

La migration `5ad602492a42_schema_initial.py` a été générée avec `--autogenerate` puis relue. Elle crée users avant items puis reservations, avec identités, contraintes nommées, CHECK, unicité de l'email et index sur les trois clés étrangères. Les cascades reprennent le schéma de base de la séance 3 ; borrower_id garde le comportement par défaut. Le downgrade supprime les index et tables dans l'ordre inverse.

Le TP 2 demande trois modèles : on reprend donc le schéma users/items/reservations, sans importer l'extension avis/tags de l'étape 6 de la séance 3. Autre différence explicitement demandée dans le TP 2 : `Numeric(8,2)`, alors que le fichier SQL de séance 3 utilisait `NUMERIC(10,2)`. Les horodatages restent avec fuseau et les montants exacts.

Le cycle upgrade head → downgrade base → upgrade head a été exécuté sans erreur sur la base neuve du TP. Un downgrade base efface les tables et leurs données : sa réversibilité concerne la structure, pas la récupération magique des lignes supprimées.

## Exercice du renommage

Deux lignes ont été insérées : Vélo de ville à 8.50 et Perceuse à 5.00. Après renommage du champ du modèle en prix_jour, Alembic a généré :

```python
op.add_column('items', sa.Column('prix_jour', sa.Numeric(precision=8, scale=2), nullable=False))
op.drop_column('items', 'tarif_jour')
```

**Prédiction :** Alembic ne reconnaît pas un renommage. Sur ces deux lignes, l'ajout NOT NULL sans valeur par défaut échouerait immédiatement : la transaction PostgreSQL serait annulée. Si on rendait cet ajout possible sans copier les valeurs, la suppression de tarif_jour ferait perdre les tarifs, pas les lignes des objets.

La migration temporaire a été corrigée ainsi :

```python
def upgrade():
    op.alter_column('items', 'tarif_jour', new_column_name='prix_jour',
                    existing_type=sa.Numeric(8, 2))


def downgrade():
    op.alter_column('items', 'prix_jour', new_column_name='tarif_jour',
                    existing_type=sa.Numeric(8, 2))
```

Après upgrade, SELECT id,titre,prix_jour a renvoyé les deux montants 8.50 et 5.00. Après downgrade -1, SELECT id,titre,tarif_jour a renvoyé les mêmes montants. La migration temporaire a ensuite été supprimée et le modèle remis à tarif_jour, comme demandé. La contrainte de tarif a suivi le renommage dans PostgreSQL.

## N+1 : mesure avant et après

Quand Pydantic construit ItemRead, il lit son champ `owner`. Sans chargement anticipé, cet accès à `item.owner` provoque une requête SQL par propriétaire non encore chargé dans la session, même sans boucle écrite dans le router.

| Jeu de 20 matériels | Avant, chargement paresseux | Après, selectinload |
|---|---:|---:|
| Même propriétaire | 2 SELECT | 2 SELECT |
| 20 propriétaires distincts | 21 SELECT | 2 SELECT |

La nuance compte : SQLAlchemy réutilise un propriétaire déjà chargé. Vingt matériels du même utilisateur ne suffisent donc pas à montrer 21 requêtes ! Le second jeu met réellement en évidence le problème.

La correction est `select(Item).options(selectinload(Item.owner))` dans ItemRepository.list : une requête charge les matériels, l'autre leurs propriétaires avec IN. Le script `python -m app.mesure_n1` compare les deux requêtes sur la base de test en lisant le nom de chaque propriétaire. Il vide la session entre les essais pour éviter que le cache ne fausse la comparaison. Compter les `SELECT` entre le nom du groupe et la ligne « 20 matériels ». Le script termine par un rollback.

## Modifications du frontend

Le TP 1 reste dans `../gearshare-memoire/` ; le frontend de cette version peut appeler le backend en mémoire. La version finale reste séparée de la base par son ApiClient.

- **Création d'un item :** owner_id est devenu obligatoire. Sans adaptation, le backend renvoie 422 et le formulaire affiche `owner_id : Field required`. La route frontend ajoute provisoirement owner_id=1, avec TODO séance 5. Le seed crée ce propriétaire au premier démarrage, et un emprunteur de démonstration (id 2 sur une base neuve).
- **Tarif :** Decimal est sérialisé comme une chaîne JSON, par exemple `"8.50"`. Les templates l'affichent déjà correctement : aucun calcul métier n'est effectué dans le frontend et aucun changement n'est nécessaire.
- **Réservations :** le formulaire affiche les erreurs 422 et 409, en conservant les dates saisies. Cette gestion était prévue dans le frontend commun aux deux TP : aucune autre modification n'a été nécessaire au passage à PostgreSQL.
- **Emprunteur :** la base impose borrower_id. Le backend utilise provisoirement 2 si le champ est absent ; le contrat du formulaire reste donc inchangé. Un appelant API peut fournir borrower_id explicitement. L'authentification remplacera cette valeur de démonstration en séance 5.
- **Propriétaire en lecture :** ItemRead contient désormais owner limité à id et display_name. Les champs ajoutés ne cassent pas les templates existants ; aucun email ni hash n'est exposé.

Dans le TP 1, l'API de séance 2 annulait via POST /reservations/{id}/annuler : une route PATCH a été ajoutée pour respecter le contrat de séance 4, en gardant l'ancienne route et les tests. La liste des réservations accepte aussi skip pour permettre sa pagination. Les fichiers des séances précédentes sont conservés ; les copies sont réorganisées dans backend/ pour que les deux versions restent exécutables dans ce dépôt de cours.
