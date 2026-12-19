\set ON_ERROR_STOP off
\set VERBOSITY verbose
-- Le jeu initial possède une réservation terminée : id=1.
-- SAVEPOINT permet de poursuivre après chaque erreur sans conserver de données.
BEGIN;
SAVEPOINT essai;
INSERT INTO avis(reservation_id,note) VALUES (1,6); -- avis_note_check
ROLLBACK TO essai;
INSERT INTO avis(reservation_id,note) VALUES (1,4); -- valide
SAVEPOINT doublon;
INSERT INTO avis(reservation_id,note) VALUES (1,5); -- avis_reservation_id_key
ROLLBACK TO doublon;
SAVEPOINT tag;
INSERT INTO tags(libelle) VALUES ('velo'); -- valide
INSERT INTO tags(libelle) VALUES ('velo'); -- tags_libelle_key
ROLLBACK TO tag;
SAVEPOINT absent;
INSERT INTO avis(reservation_id,note) VALUES (999,4); -- avis_reservation_id_fkey
ROLLBACK TO absent;
SAVEPOINT active;
INSERT INTO avis(reservation_id,note) VALUES (2,4); -- avis_reservation_id_fkey
ROLLBACK TO active;
SAVEPOINT statut;
INSERT INTO avis(reservation_id,statut,note) VALUES (2,'active',4); -- avis_statut_check
ROLLBACK TO statut;
SAVEPOINT maj;
UPDATE reservations SET statut='active' WHERE id=1; -- avis_reservation_id_fkey
ROLLBACK TO maj;
SAVEPOINT chevauchement;
INSERT INTO reservations(item_id,borrower_id,date_debut,date_fin) VALUES (3,3,'2026-09-11','2026-09-13'); -- reservations_no_overlap
ROLLBACK TO chevauchement;
SAVEPOINT majuscule;
INSERT INTO tags(libelle) VALUES ('SPORT'); -- tags_libelle_lower_check
ROLLBACK TO majuscule;
-- Cas positif : le prêt suivant commence à la fin du précédent.
INSERT INTO reservations(item_id,borrower_id,date_debut,date_fin) VALUES (3,3,'2026-09-12','2026-09-14');
ROLLBACK;
