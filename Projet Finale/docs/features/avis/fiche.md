# Avis sur les prêts terminés

Statut proposé pour validation du binôme. MVP retenu d'après la séance 6.

Les étudiants hésitent à emprunter auprès d'un prêteur inconnu. Mesurer la part des consultations d'annonces qui aboutissent à une réservation, avant et après l'affichage des notes.

| Story | Critères d'acceptation |
|---|---|
| C — Clôturer un prêt | C1 Le propriétaire clôture un prêt actif. C2 Un autre utilisateur est refusé. C3 Un prêt non actif est refusé. C4 Sans connexion, la clôture est refusée. |
| A — Donner un avis | A1 L'emprunteur connecté note de 1 à 5 un prêt terminé avec commentaire facultatif. A2 Sans connexion, l'avis est refusé. A3 Un autre utilisateur est refusé. A4 Un prêt non terminé est refusé. A5 Un deuxième avis est refusé. A6 Une note hors bornes ou non entière est refusée. A7 Une réservation inexistante est signalée. |
| R — Consulter la réputation | R1 L'annonce affiche moyenne et nombre. R2 Une annonce sans avis affiche un état vide. |

La clôture explicite est requise et la route manque dans le socle. Un avis unique et immuable simplifie la traçabilité. Calculer la moyenne à la lecture évite une valeur dérivée à synchroniser. La modification des avis, la notation de l'emprunteur et la modération sont hors périmètre.

## Utilisateurs et impacts

- Le prêteur clôture depuis la fiche du matériel après restitution.
- L'emprunteur consulte ses prêts terminés et donne son avis.
- Le visiteur consulte la note et le nombre d'avis sur l'annonce.

| Couche | Impact |
|---|---|
| PostgreSQL | Nouvelle table avec clé étrangère, note bornée et réservation unique |
| Métier | Vérifier le propriétaire à la clôture et l'emprunteur à la notation |
| API | Exposer les deux actions et enrichir le détail public |
| Frontend | Proposer les actions par rôle et restituer les erreurs métier |

## Compromis du MVP

| Question | Options envisagées | Choix appliqué |
|---|---|---|
| Fin du prêt | Automatique à la date de fin, ou explicite | Explicite, pour représenter la restitution |
| Avis | Plusieurs contributions, ou un avis immuable | Un avis, pour garantir un poids égal par réservation |
| Agrégation | Valeur stockée, ou requête à la lecture | Lecture, pour éviter de synchroniser deux écritures |
