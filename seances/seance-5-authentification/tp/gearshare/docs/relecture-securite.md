# Relecture de la sécurité

| Point du sujet | Vérification |
|---|---|
| Secret hors du code | JWT_SECRET obligatoire dans Settings ; .env local ignoré, secret aléatoire de 32 octets (64 caractères hexadécimaux). .env.example contient uniquement un texte de remplacement. |
| .env hors Git et de l'historique | git check-ignore confirme l'exclusion ; git log --all -- chemin/.env ne donne aucune entrée. Aucun commit n'a été créé par ce TP. |
| Frontend sans secret | Compose transmet seulement API_BASE_URL et COOKIE_SECURE ; aucun JWT_SECRET. |
| Hachage correct | PBKDF2-HMAC-SHA256, 600 000 itérations, sel de 16 octets provenant de secrets.token_bytes. |
| Format auto-descriptif | Algorithme, coût, sel hexadécimal, condensat hexadécimal séparés par $. verify_password relit le coût stocké. |
| Comparaison constante | hmac.compare_digest compare les condensats. |
| Condensat malformé | False pour les anciens x, formats invalides, coût nul/négatif/démesuré ; aucune erreur 500. |
| Aucun hash dans les réponses | UserRead ne contient que id, email, display_name ; OwnerRead ne contient que id et display_name. |
| Mot de passe borné | Inscription : 12 à 128 caractères ; champ exclu du repr Pydantic. Les erreurs 422 ne recopient pas les valeurs saisies. |
| JWT limité | Payload uniquement sub, iat et exp ; sub est une chaîne. |
| Expiration et algorithme | Claims exigés explicitement, décodage avec algorithms=["HS256"] ; PyJWT vérifie exp. |
| Compte relu | get_current_user utilise UserRepository.get après décodage. |
| 401 uniforme | Jeton absent, invalide, expiré ou compte supprimé : même corps et WWW-Authenticate: Bearer. |
| Routes protégées | Toutes les écritures métier et toutes les routes reservations utilisent CurrentUser. Inscription et login restent publics par définition. |
| Identité fiable | Aucun owner_id/borrower_id contrôlable dans les entrées ; identité passée par le router depuis CurrentUser. |
| Propriété dans les services | AccesRefuse est traduit globalement en 403 ; EmailDejaUtilise est bien traduit en 409. |
| Login discret | Même 401 et même message pour email inconnu et mauvais mot de passe. Un hash factice vérifié évite le retour immédiat sur email absent. |
| Pas de secrets dans les logs | SQL_ECHO=false ; aucun print de mots de passe ou jetons ; pas de corps de requête dans les logs applicatifs. |
| Jetons non partagés | Paramètre token par appel ApiClient ; ni attribut de jeton ni en-tête Authorization global. |
| Cookie | HttpOnly, SameSite=Lax, durée expires_in ; Secure configurable et false uniquement pour HTTP local. |
| Actions en POST | Inscription, connexion, création, réservation, annulation et déconnexion passent par POST côté frontend. |
| Retour local | suivant limité à une liste de chemins internes ; URL externe, //, antislash et caractères de contrôle refusés. |

## Recherche de secrets

Les occurrences de « password », « secret » et « token » dans les sources sont attendues : noms de champs/configuration, fonctions de hachage/JWT et tests utilisant des valeurs factices. Les tests vérifient que le réglage local génère une clé aléatoire et refusent les clés courtes. Aucune valeur du .env réel n'est recopiée dans un fichier versionnable.

## Limites de cette séance

Un JWT signé n'est pas chiffré : son contenu reste lisible. Il est valable 60 minutes ; après déconnexion, le navigateur perd son cookie, mais une copie volée du JWT reste utilisable jusqu'à son expiration. Il n'y a pas encore de liste de révocation ni de refresh token. La suppression d'un compte invalide cependant ses jetons au prochain appel grâce à la relecture en base.

SameSite=Lax et l'absence d'action en GET réduisent le risque CSRF ; un jeton CSRF apporterait une protection supplémentaire aux formulaires. HTTPS et COOKIE_SECURE=true sont nécessaires pour un déploiement réel. La limitation des tentatives de connexion et le re-hachage automatique sont des extensions, pas des fonctionnalités de ce rendu.

Les comptes Démo hérités du seed gardent un condensat factice : ils ne peuvent pas se connecter. Il faut s'inscrire pour utiliser la séance 5. Les données de démonstration ne constituent pas des identifiants de production.
