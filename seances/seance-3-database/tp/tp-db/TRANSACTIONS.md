# Étape 4 — Comprendre les transactions

Ouvrir deux terminaux dans `tp-db/` et lancer dans chacun :

```bash
docker compose exec db psql -U gearshare -d gearshare
```

## Isolation : terminal A et terminal B

Exécuter les lignes dans l'ordre du tableau. B ne doit pas ouvrir une transaction longue avec un autre niveau d'isolation.

| Ordre | Terminal A | Terminal B | Résultat à observer |
|---|---|---|---|
| 1 | `BEGIN;` | | Transaction ouverte. |
| 2 | `UPDATE items SET tarif_jour=99.00 WHERE id=1;` | | Modification non validée. |
| 3 | `SELECT tarif_jour FROM items WHERE id=1;` | | A voit 99.00. |
| 4 | | `SELECT tarif_jour FROM items WHERE id=1;` | B voit 8.50. |
| 5 | `ROLLBACK;` | | A annule. |
| 6 | `SELECT tarif_jour FROM items WHERE id=1;` | même SELECT | Les deux voient 8.50. |
| 7 | `BEGIN; UPDATE items SET tarif_jour=99.00 WHERE id=1;` | | Nouvel essai. |
| 8 | | `SELECT tarif_jour FROM items WHERE id=1;` | B voit encore 8.50. |
| 9 | `COMMIT;` | | Modification validée. |
| 10 | `SELECT tarif_jour FROM items WHERE id=1;` | même SELECT | Les deux voient 99.00. |

En isolation par défaut READ COMMITTED, chaque requête lit les données validées avant le début de cette requête. B peut continuer à lire l'ancienne valeur pendant que A travaille : une lecture simple n'attend pas cette mise à jour.

Pour revenir au jeu initial après l'expérience :

```sql
UPDATE items SET tarif_jour=8.50 WHERE id=1;
```

## Atomicité

Exécuter `sql/transactions-atomicite.sql`. Les deux premières écritures réussissent provisoirement, puis l'emprunteur inexistant fait échouer la transaction. Le SELECT suivant répond `current transaction is aborted, commands ignored until end of transaction block` (SQLSTATE 25P02). Le `COMMIT` répond **ROLLBACK** : aucune des écritures n'est conservée.

Résultat : aucune réservation de novembre, et le vélo est toujours disponible (`t`). Une transaction garantit « tout ou rien ». Côté SQLAlchemy, il faudra effectuer un rollback après une erreur avant de réutiliser la session.

