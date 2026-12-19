# Cas de tests des réservations

Créneau actif de référence : **du 10 au 15 septembre 2026**. Chaque cas est testé indépendamment sur le même état initial, dans une transaction annulée après le test. Le matériel est disponible et les deux utilisateurs existent.

| Cas | Existant | Demandé | Code attendu | Code obtenu |
|---|---|---|---:|---:|
| Avant | 10–15 septembre | 1–5 septembre | 201 | 201 |
| Après | 10–15 septembre | 16–20 septembre | 201 | 201 |
| Chevauchement au début | 10–15 septembre | 8–12 septembre | 409 | 409 |
| Chevauchement à la fin | 10–15 septembre | 13–18 septembre | 409 | 409 |
| Englobant | 10–15 septembre | 8–18 septembre | 409 | 409 |
| Inclus | 10–15 septembre | 11–14 septembre | 409 | 409 |
| Jointif à droite | 10–15 septembre | 15–18 septembre | 201 | 201 |
| Jointif à gauche | 10–15 septembre | 5–10 septembre | 201 | 201 |
| Identique | 10–15 septembre | 10–15 septembre | 409 | 409 |

## Décision et condition

Je choisis des périodes `[début, fin[` : le jour de fin est exclu. Deux réservations qui se touchent sont donc autorisées.

Il n'y a pas de conflit si la demande se termine avant ou au début du créneau existant, OU commence après ou à sa fin. En prenant le contraire, on obtient :

```text
début_existant < fin_demandée ET fin_existante > début_demandé
```

Cette condition couvre aussi le cas englobant, contrairement à un simple test du début demandé.

Les neuf cas sont automatisés dans `backend/tests/test_reservations.py` avec `pytest.mark.parametrize`, sur PostgreSQL. Le même fichier vérifie : dates inversées → 422 ; matériel absent → 404 ; matériel indisponible → 409 ; annulation active → 200 ; deuxième annulation → 409 ; réservation annulée qui libère le créneau → nouvelle création 201. Une réservation n'interdit pas tous les autres créneaux : elle ne passe donc pas automatiquement l'item à indisponible.
