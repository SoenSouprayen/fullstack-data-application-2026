# Expériences de la séance 5

## 1. Le coût du hachage

Trois appels à hash_password dans le conteneur Python ont pris **94,36 ms, 72,40 ms et 75,36 ms**, soit **80,71 ms en moyenne** sur cette machine, avec 600 000 itérations. Ces durées varient avec la charge et le matériel. Ralentir les essais de mots de passe est précisément l'objectif.

Le sel aléatoire explique pourquoi le même mot de passe produit deux chaînes différentes. verify_password retrouve le sel et le coût dans cette chaîne. Un autre nombre d'itérations reste vérifiable : test_security.py le vérifie avec un condensat à 1 000 itérations, uniquement comme donnée de test. Le coût de création normal reste 600 000.

Le compte Démo possède un condensat factice : son login échoue en 401, sans exception. Un mot de passe incorrect et un email inconnu donnent exactement le même message. Le second cas vérifie un condensat factice pour éviter de répondre immédiatement sans calcul.

## 2. Retirer une protection pour juger les tests

Une copie temporaire de l'application et des tests a été créée dans le conteneur. Dans cette copie uniquement, DELETE /items/{id} a perdu CurrentUser ; pour garder une route exécutable, l'identité passée au service a été remplacée par celle du propriétaire de l'objet. Cela simule une suppression sans contrôle du demandeur.

Sur les trois cas DELETE de la matrice : **2 tests échouent et 1 passe**. L'anonyme obtient à tort 204 au lieu de 401 ; l'autre utilisateur obtient à tort 204 au lieu de 403 ; le propriétaire reste autorisé. La suite détecte donc ce contournement. Les fichiers du rendu et le serveur lancé n'ont pas été modifiés par cette copie temporaire.

## 3. Configuration du secret

L’expérience initiale a montré qu’une clé publique ne protège pas l’identité du compte. Le contrôle automatisé porte maintenant sur la configuration. `test_experiences.py` vérifie le refus d’une clé trop courte et la génération de deux clés distinctes avec le réglage de démonstration.

## 4. Expiration

Un JWT de durée **une minute** a été créé avec create_access_token, depuis un processus de vérification configuré pour cette durée. Il a d'abord été accepté par le serveur : /auth/me répondait 200. Après 104,9 secondes, il a été rejoué vers l'API et le frontend.

Résultat : **401 côté API**, puis **303 vers /connexion côté frontend**, avec suppression du cookie access_token. Le serveur du rendu garde JWT_EXPIRE_MINUTES=60. Des tests automatisés couvrent également un jeton déjà expiré et un jeton auquel exp manque : tous deux sont rejetés.

Le payload est limité à sub, iat et exp ; la différence exp - iat vaut 3 600 secondes pour la configuration normale. Ces valeurs sont des timestamps Unix en UTC, convertibles avec datetime.fromtimestamp(..., timezone.utc). Le payload est encodé, donc lisible sans clé ; sa modification seule invalide la signature.

## 5. Compte supprimé

Un compte Carol sans matériel ni réservation a été inscrit, puis connecté. Après suppression de ce seul compte en base, son ancien JWT encore signé correctement donne **401** sur /auth/me. La dépendance relit donc bien l'utilisateur en base à chaque appel. La même expérience existe dans test_deleted_user.

## 6. Deux utilisateurs sur le frontend

Deux clients HTTP distincts, avec deux jarres de cookies indépendantes, simulent deux sessions de navigateur. Alice et Bob s'inscrivent et se connectent séparément, puis chacun crée un objet depuis un formulaire HTML.

Les deux objets ont des owner_id différents, correspondant aux bons comptes. Bob réserve le vélo d'Alice ; Alice ne peut pas réserver son propre vélo (403), mais peut annuler la réservation de son matériel (303 côté frontend). Une deuxième réservation sur le même créneau donne 409 avec un message lisible. Déconnecté, le formulaire de réservation renvoie à la connexion.

Les en-têtes Set-Cookie ont été vérifiés : HttpOnly, SameSite=Lax et Max-Age=3600. Une connexion avec suivant=https://example.com redirige vers /items, jamais vers le domaine externe. Les tests vérifient aussi qu'une connexion échouée ne réaffiche pas le mot de passe.
