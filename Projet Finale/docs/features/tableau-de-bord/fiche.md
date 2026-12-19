# Suivre ses prêts et emprunts

Proposition à relire en binôme.

L'historique regroupe toutes les réservations. Un étudiant doit pouvoir repérer en un coup d'œil ce qu'il doit rendre ou récupérer et évaluer l'usage de son matériel. Pour le vérifier, demander à deux étudiants de retrouver le prochain retour et le nombre de retards depuis leur compte.

| Critère | Résultat attendu |
|---|---|
| TB1 | Le tableau est privé. Seul le jeton détermine le compte. Les indicateurs d'un nouveau compte sont à zéro et la note est absente. |
| TB2 | Un prêteur voit le nombre d'annonces, de prêts terminés, d'avis et la moyenne de toutes les notes reçues. |
| TB3 | Les revenus estimés additionnent les durées réservées au tarif enregistré pour chaque prêt terminé. Un changement de prix ne modifie pas les totaux passés. |
| TB4 | Une réservation active commencée compte comme prêt ou emprunt en cours. Un retour dû aujourd'hui n'est pas en retard. Les annulations et les réservations futures sont exclues. |
| TB5 | Les cinq premières échéances de ces réservations sont triées par date, avec le rôle et un lien vers l'objet. Les totaux couvrent toutes les échéances. |

## Périmètre et choix à discuter

Les indicateurs portent sur toute la période. Une estimation sur les jours réservés suffit en l'absence de paiement et de date de retour réelle. L'ancien tarif des réservations existantes est inconnu. La reprise utilise le tarif affiché lors de la migration.

Taille M. Le risque principal vient d'un mélange des rôles entre comptes ou d'un double comptage après jointure. Le serveur calcule les agrégats et limite la liste des retours. Les exports, les règlements et les graphiques mensuels sont hors périmètre.
