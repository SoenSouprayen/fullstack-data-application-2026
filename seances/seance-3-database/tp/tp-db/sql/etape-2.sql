\set ON_ERROR_STOP off
\set VERBOSITY verbose
-- Ces erreurs sont volontaires. Chaque instruction reste indépendante.
INSERT INTO users(email,password_hash,display_name) VALUES ('alice@esiee.fr','faux','Autre Alice');
INSERT INTO items(owner_id,titre,tarif_jour) VALUES (999,'Objet orphelin',5);
INSERT INTO items(owner_id,titre,tarif_jour) VALUES (1,'Prix négatif',-1);
INSERT INTO reservations(item_id,borrower_id,date_debut,date_fin) VALUES (1,3,'2026-11-04','2026-11-01');
INSERT INTO reservations(item_id,borrower_id,date_debut,date_fin,statut) VALUES (1,3,'2026-11-01','2026-11-04','en_attente_peut_etre');
SELECT COUNT(*) AS items_bob_avant FROM items WHERE owner_id=2;
DELETE FROM users WHERE id=2;
SELECT COUNT(*) AS items_bob_apres_refus FROM items WHERE owner_id=2;
SELECT * FROM reservations ORDER BY id;
-- Transaction de démonstration : ROLLBACK restaure la FK et les lignes.
BEGIN;
ALTER TABLE reservations DROP CONSTRAINT reservations_borrower_id_fkey;
ALTER TABLE reservations ADD CONSTRAINT reservations_borrower_id_fkey FOREIGN KEY (borrower_id) REFERENCES users(id) ON DELETE CASCADE;
DELETE FROM users WHERE id=2;
SELECT COUNT(*) AS items_bob_apres_cascade FROM items WHERE owner_id=2;
SELECT * FROM reservations ORDER BY id;
ROLLBACK;
