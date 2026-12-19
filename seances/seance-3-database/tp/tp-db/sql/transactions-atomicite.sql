\set ON_ERROR_STOP off
\set VERBOSITY verbose
BEGIN;
INSERT INTO reservations(item_id,borrower_id,date_debut,date_fin) VALUES (1,3,'2026-11-01','2026-11-04');
UPDATE items SET disponible=FALSE WHERE id=1;
INSERT INTO reservations(item_id,borrower_id,date_debut,date_fin) VALUES (2,999,'2026-11-01','2026-11-04');
SELECT 'Cette commande arrive après une erreur';
COMMIT;
SELECT COUNT(*) AS reservations_novembre FROM reservations WHERE item_id=1 AND date_debut='2026-11-01';
SELECT disponible FROM items WHERE id=1;
