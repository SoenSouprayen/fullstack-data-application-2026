# Étape 5 — Mesurer l'effet des index

## Protocole

Mesures réellement exécutées le 13 novembre 2026 avec PostgreSQL 16.16, dans Docker sur architecture aarch64. Après exécution des scripts d'initialisation et du script de mesure, la base contient les 4 matériels initiaux et les 200 000 matériels générés, soit **200 004 lignes**.

Le script reproductible est `sql/mesures.sql`. Il exécute `ANALYZE` avant chaque comparaison après ajout d'un index. Les chiffres ci-dessous utilisent **Execution Time**, pas le temps total affiché par psql ni le coût estimé du plan.

## Résultats

| Recherche | Index présent | Nœud observé | Lignes retournées | Execution Time |
|---|---|---|---:|---:|
| Titre exact `Item de test 123456` | Aucun index sur titre | Seq Scan | 1 | 8,254 ms |
| Même titre exact | B-tree `items_titre_idx` | Index Scan | 1 | 0,047 ms |
| `LIKE '%123456'` | B-tree sur titre | Seq Scan | 1 | 12,421 ms |
| `disponible = TRUE` | B-tree sur disponible | Seq Scan | 200 004 | 14,472 ms |
| `disponible = FALSE` | Même index sur disponible | Index Scan | 0 | 0,041 ms |
| `LIKE 'Item de test 123456%'` | B-tree standard sur titre | Seq Scan | 1 | 9,770 ms |
| Même préfixe | B-tree avec `varchar_pattern_ops` | Index Scan | 1 | 0,057 ms |

**Facteur d'accélération pour l'égalité : 8,254 / 0,047 ≈ 176.** Autrement dit, cette exécution est environ 176 fois plus rapide après création de l'index.

Un `Seq Scan` parcourt la table ; un `Index Scan` utilise l'index pour trouver les lignes utiles avant de récupérer leurs colonnes. Pour l'égalité, le premier plan élimine 200 003 lignes, alors que le second recherche directement la valeur dans l'index.

## Comprendre les cas subtils

**(a) Joker au début.** Le B-tree est ordonné par le début du titre : `LIKE '%123456'` ne fournit aucun début fixe permettant de cibler une zone de l'index, donc le plan observé parcourt la table.

**(b) Booléen.** Tous les matériels sont disponibles : lire les 200 004 lignes avec un parcours séquentiel est préférable pour `TRUE`, tandis que l'index permet de constater rapidement l'absence de ligne `FALSE`.

Le résultat de `FALSE` est bien **zéro ligne**, pas une réservation qui aurait rendu le vélo indisponible : l'étape d'atomicité annule cette modification. Un index sur un booléen n'est donc ni toujours utile ni toujours inutile ; cela dépend de la proportion des valeurs recherchées.

**Bonus : joker à la fin.** Le préfixe est exploitable, mais ici la base utilise la collation `en_US.utf8` : l'index standard n'est pas utilisé pour ce motif, alors que l'index `varchar_pattern_ops` produit un `Index Scan`. La réponse dépend donc aussi de la collation et de la classe d'opérateurs, pas seulement de la position du `%`.

## Limites de la comparaison

Il s'agit d'une mesure ponctuelle, pas d'un benchmark statistique. Le cache, la charge de la machine et l'échantillonnage des statistiques peuvent modifier les temps. La création de l'index lit aussi la table et peut réchauffer le cache. L'observation importante est le changement de plan ; le facteur 176 ne constitue pas une promesse de performance générale. Les index accélèrent certaines lectures mais occupent de la place et doivent être entretenus lors des écritures.

Références : [types d'index PostgreSQL 16](https://www.postgresql.org/docs/16/indexes-types.html), [generate_series](https://www.postgresql.org/docs/16/functions-srf.html).
