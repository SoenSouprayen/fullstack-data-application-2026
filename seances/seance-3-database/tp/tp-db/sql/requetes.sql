-- 1
SELECT titre, tarif_jour FROM items WHERE disponible AND tarif_jour < 10 ORDER BY tarif_jour, id;
-- Perceuse | 5.00 ; Vélo de ville | 8.50

-- 2
SELECT titre FROM items WHERE titre ILIKE '%velo%' ORDER BY id;
-- 0 ligne : « Vélo » contient é, pas e. La requête demandée est correcte !
SELECT titre FROM items WHERE titre ILIKE '%vélo%' ORDER BY id;
-- Vélo de ville (contre-exemple pour comprendre l'accent).

-- 3
SELECT i.titre, u.display_name AS proprietaire FROM items i JOIN users u ON u.id = i.owner_id ORDER BY i.id;
-- Vélo de ville | Alice ; Perceuse | Alice ; Tente 2 places | Bob ; Appareil photo | Bob

-- 4
SELECT i.titre, COUNT(r.id) AS nombre_reservations FROM items i
LEFT JOIN reservations r ON r.item_id = i.id GROUP BY i.id, i.titre ORDER BY i.id;
-- Vélo de ville | 1 ; Perceuse | 0 ; Tente 2 places | 1 ; Appareil photo | 1

-- 5
SELECT u.display_name, COUNT(i.id) AS nombre_items, ROUND(AVG(i.tarif_jour), 2) AS tarif_moyen
FROM users u JOIN items i ON i.owner_id = u.id GROUP BY u.id, u.display_name ORDER BY u.id;
-- Alice | 2 | 6.75 ; Bob | 2 | 16.00

-- 6
SELECT i.titre, u.display_name AS emprunteur, r.date_debut FROM reservations r
JOIN items i ON i.id = r.item_id JOIN users u ON u.id = r.borrower_id
WHERE r.statut = 'active' AND r.date_debut > DATE '2026-09-01' ORDER BY r.id;
-- Tente 2 places | Alice | 2026-09-10 ; Appareil photo | Chloé | 2026-09-15

-- 7
SELECT titre, tarif_jour FROM items ORDER BY tarif_jour DESC, id LIMIT 2 OFFSET 1;
-- Tente 2 places | 12.00 ; Vélo de ville | 8.50

-- 8
SELECT r.id, i.titre, i.tarif_jour * (r.date_fin - r.date_debut) AS chiffre_affaires_potentiel
FROM reservations r JOIN items i ON i.id = r.item_id WHERE r.statut = 'active' ORDER BY r.id;
-- 2 | Tente 2 places | 24.00 ; 3 | Appareil photo | 100.00
