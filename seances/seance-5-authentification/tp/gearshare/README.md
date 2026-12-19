# Séance 5 — Authentification et autorisation

Cette version prolonge le backend en couches et le frontend de la séance 4. Les fichiers de séance 4 sont conservés dans leur dossier ; cette copie utilise son propre projet Compose et son propre volume. La migration initiale est inchangée : la table users possède déjà password_hash.

## Lancer

Depuis ce dossier, avec Docker Desktop lancé, exécuter les commandes suivantes.

```bash
test -f .env || cp .env.example .env
docker compose up --build -d --wait
```

La valeur `GENERER_EN_LOCAL` génère une clé aléatoire de 32 octets au lancement du processus. Avec ce réglage, les sessions expirent aussi au redémarrage du backend. Pour garder la même clé, produire une valeur avec `openssl rand -hex 32` et la placer dans `JWT_SECRET` dans le fichier local `.env` ignoré par Git. Garder la valeur d’exemple dans `.env.example`.

- Application : http://localhost:8080
- Inscription : http://localhost:8080/inscription
- Connexion : http://localhost:8080/connexion
- Documentation API et bouton Authorize : http://localhost:8000/docs

Créer deux comptes depuis le formulaire. Les utilisateurs de démonstration hérités du TP 4 ont un mot de passe factice et ne permettent pas de se connecter.

Les séances 4 et 5 utilisent les mêmes ports : arrêter la séance 4 avant de lancer celle-ci. Pour arrêter la séance 5 en conservant les données :

```bash
docker compose down
```

Ne pas ajouter -v si les données doivent rester.

## Comprendre le fonctionnement

**Inscription.** Le schéma valide l'email, le nom et un mot de passe de 12 à 128 caractères. Le service vérifie que l'email est libre, hache le mot de passe puis ajoute l'utilisateur. La réponse contient seulement id, email et display_name. Un doublon donne 409.

**Hachage.** PBKDF2-HMAC-SHA256 applique 600 000 itérations avec un sel aléatoire de 16 octets. Le format stocké est `algorithme$coût$sel$condensat` : pas besoin de colonne séparée pour le sel. Deux personnes ayant le même mot de passe ont des condensats différents. La vérification relit le coût et utilise hmac.compare_digest. Un ancien condensat x est refusé sans erreur 500.

**Connexion.** POST /auth/login reçoit un formulaire OAuth2 : username contient l'email. Le service vérifie le mot de passe puis le backend signe un JWT HS256, valable 60 minutes. Son payload ne contient que sub (identifiant sous forme de chaîne), iat (émission) et exp (expiration). Il est lisible sans clé : la signature garantit son intégrité, pas sa confidentialité.

**Requêtes protégées.** CurrentUser lit le Bearer, vérifie le JWT puis relit le compte en base. Un jeton absent, invalide, expiré ou lié à un compte supprimé reçoit toujours 401 avec WWW-Authenticate: Bearer. Les services vérifient ensuite la propriété : une personne connectée sans le droit nécessaire reçoit 403.

**Identité.** Le propriétaire d'un nouvel objet et l'emprunteur d'une réservation viennent de CurrentUser. Le client ne choisit plus owner_id ou borrower_id dans son corps JSON. Un utilisateur ne peut pas réserver son propre matériel. Les réservations ne sont visibles que par leur emprunteur et le propriétaire du matériel.

**Frontend.** Le navigateur garde le JWT dans un cookie access_token, HttpOnly et SameSite=Lax. Sa durée vaut expires_in ; Secure dépend de COOKIE_SECURE (false seulement pour HTTP local). Chaque route passe son propre jeton en paramètre à ApiClient : rien n'est stocké dans une variable de jeton partagée. Le frontend ne vérifie pas la signature et ne reçoit pas JWT_SECRET.

**Déconnexion et expiration.** Le bouton de déconnexion envoie un POST et supprime le cookie. Un 401 du backend provoque aussi sa suppression, puis une redirection vers la connexion. suivant n'accepte que des pages internes connues. Une connexion réussie renvoie 303, puis le navigateur effectue un GET : il ne rejoue pas une réservation précédente.

## Tester

PostgreSQL crée automatiquement `gearshare_test` sur un volume neuf. Sur un ancien volume où la base manque, lancer une fois `docker compose exec db createdb -U gearshare gearshare_test`.

```bash
docker compose run --rm backend pytest -q
docker compose exec frontend python -m pytest -q
docker compose exec backend alembic check
```

Les 84 tests du backend et les 21 tests du frontend passent. Alembic ne détecte aucun écart entre les modèles et les migrations.

Les tests de hachage ne nécessitent pas de base :

```bash
docker compose run --rm --no-deps backend pytest tests/test_security.py -v
```

La suite utilise des transactions annulées après chaque test, sans effacer les comptes de démonstration. Les clients Alice et Bob sont distincts et portent de vrais jetons. Les tests couvrent aussi les dates, les chevauchements et les annulations de la séance 4.

## Vérifier avec l'API

```bash
curl -i -X POST http://localhost:8000/auth/register -H 'Content-Type: application/json' -d '{"email":"nouveau@esiee.fr","password":"motdepasse-long-test","display_name":"Nouveau"}'
curl -i -X POST http://localhost:8000/auth/login -d 'username=nouveau@esiee.fr&password=motdepasse-long-test'
curl -i -X POST http://localhost:8000/items -H 'Content-Type: application/json' -d '{"titre":"Vélo","tarif_jour":8.50}'
```

Le dernier appel donne 401 sans jeton. Dans /docs, cliquer sur Authorize et fournir les identifiants du compte pour tester les opérations authentifiées. Les cadenas apparaissent sur les routes protégées ; le catalogue reste public.

Pour vérifier la propriété sans afficher les condensats :

```bash
docker compose exec db psql -U gearshare -d gearshare -c 'SELECT id,titre,owner_id FROM items ORDER BY id;'
```

## Réponses et relecture

- [Matrice des autorisations](docs/matrice-autorisations.md) : droits par route et décisions sur l'historique privé.
- [Expériences](docs/experiences.md) : coût du hachage, secret faible, expiration, compte supprimé et test de retrait de protection.
- [Relecture de sécurité](docs/relecture-securite.md) : checklist du sujet, recherche de secrets et limites du JWT.

Un JWT volé reste utilisable jusqu'à son expiration, même après suppression du cookie. Le TP garde une durée de 60 minutes, sans refresh token ni révocation en base. En production, il faudrait HTTPS, COOKIE_SECURE=true et des protections supplémentaires selon les besoins, dont la limitation des tentatives de connexion et un jeton CSRF. Les autres exercices facultatifs ne sont pas tous implémentés.
