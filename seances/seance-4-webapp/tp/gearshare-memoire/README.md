# TP 1 — Frontend sur une API en mémoire

## Lancer

Depuis ce dossier :

```bash
docker compose up --build -d --wait
docker compose ps
docker compose exec backend pytest -q
docker compose exec frontend python -m pytest -q
```

Ouvrir http://localhost:8080 pour les pages et http://localhost:8000/docs pour l'API. Le backend reprend les 38 cas de la séance 2 et ajoute un test de l’annulation par PATCH. Les sept tests frontend utilisent pytest, TestClient et monkeypatch pour remplacer les appels HTTP.

Le projet de séance 2 est copié ici puis réorganisé pour conserver les fichiers des séances précédentes. Les tests et les imports restent identiques. L'API reçoit une route PATCH de réservation, exigée par ce TP, tout en gardant son ancienne route d'annulation ; skip est ajouté à la liste des réservations.

## Comment les deux applications travaillent ensemble

Le navigateur demande une page au frontend. La route frontend appelle ApiClient ; lui seul utilise httpx pour joindre le backend. La réponse JSON est ensuite insérée dans un template Jinja2. La base.html contient l'en-tête et le style partagés. Aucun JavaScript ni accès direct à une base n'est nécessaire.

API_BASE_URL vaut http://backend:8000 dans Compose. Ici localhost serait une erreur : depuis le conteneur frontend, il désigne le frontend lui-même. L'adresse du backend n'est pas écrite dans les routes.

## Formulaires et erreurs

Le formulaire de création envoie titre, description, tarif et disponibilité. Une case non cochée n'envoie aucun champ : Form(False) gère ce cas. La description vide devient None. Les chaînes du formulaire sont envoyées au backend, qui valide les types et les règles.

Après une création ou une action réussie, le frontend répond 303 : le navigateur fait ensuite un GET. Recharger la page ne refait donc pas le POST et ne crée pas de doublon. C'est Post/Redirect/Get.

Les erreurs 422 sont présentées près du formulaire, avec les valeurs déjà saisies. ApiError.messages() transforme aussi la liste d'erreurs de FastAPI en messages champ par champ. Le frontend ne décide pas si les dates sont cohérentes : il transmet la demande au backend.

La page de détail liste les réservations, permet d'en créer et d'annuler les actives. Le formulaire HTML envoie POST au frontend, qui traduit l'annulation en PATCH vers le backend. Une double annulation affiche « Cette réservation est déjà annulée. » avec le code 409.

Jinja2 échappe les valeurs par défaut : un titre `<b>Test XSS</b>` apparaît comme du texte. Aucun filtre safe n'est ajouté. La route /items/new précède /items/{item_id} pour éviter de lire new comme un entier.

## Expériences et observations

- Création valide : 303 puis page de détail ; le rechargement ne duplique pas l'objet.
- Titre de deux caractères ou tarif nul : 422 ; le formulaire conserve les valeurs.
- Dates inversées : 422 affiché sur la page de détail.
- Item absent : page HTML 404.
- Backend arrêté : page HTML 503, sans trace Python.
- Mauvaise adresse http://localhost:8000 dans ApiClient depuis le frontend : ApiError 503.
- Double annulation : 409, message lisible.

Pour refaire l'expérience d'arrêt :

```bash
docker compose stop backend
# Recharger /items : réponse 503.
docker compose start backend
# Recharger /items : liste vide.
```

Les dictionnaires ont disparu avec le processus. Le frontend ne stockait rien : c'est le backend qui a oublié les objets. Le TP 2 remplace ce stockage sans changer le principe des pages.

Pour libérer les ports avant de passer au TP 2 :

```bash
docker compose stop
```
