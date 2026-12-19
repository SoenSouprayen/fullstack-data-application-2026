\set ON_ERROR_STOP on
\timing on
-- À lancer une seule fois sur le seed initial, après les transactions.
INSERT INTO items(owner_id,titre,tarif_jour)
SELECT 1, 'Item de test ' || n, round((1 + random()*50)::numeric, 2)
FROM generate_series(1,200000) AS serie(n);
ANALYZE items;
\echo EXACT_AVANT
EXPLAIN ANALYZE SELECT * FROM items WHERE titre='Item de test 123456';
CREATE INDEX items_titre_idx ON items(titre);
ANALYZE items;
\echo EXACT_APRES
EXPLAIN ANALYZE SELECT * FROM items WHERE titre='Item de test 123456';
\echo SUFFIXE
EXPLAIN ANALYZE SELECT * FROM items WHERE titre LIKE '%123456';
CREATE INDEX items_disponible_idx ON items(disponible);
ANALYZE items;
SELECT disponible,COUNT(*) FROM items GROUP BY disponible;
\echo DISPONIBLE_TRUE
EXPLAIN ANALYZE SELECT * FROM items WHERE disponible=TRUE;
\echo DISPONIBLE_FALSE
EXPLAIN ANALYZE SELECT * FROM items WHERE disponible=FALSE;
SELECT datcollate, datctype FROM pg_database WHERE datname = current_database();
\echo PREFIXE_STANDARD
EXPLAIN ANALYZE SELECT * FROM items WHERE titre LIKE 'Item de test 123456%';
-- Bonus : comparer à l'index adapté aux motifs, même avec une locale non C.
CREATE INDEX items_titre_pattern_idx ON items(titre varchar_pattern_ops);
ANALYZE items;
\echo PREFIXE_PATTERN
EXPLAIN ANALYZE SELECT * FROM items WHERE titre LIKE 'Item de test 123456%';
