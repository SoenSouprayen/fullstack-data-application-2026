---
description: Relit une branche Emprent de Materiel-ESIEE PARIS en lecture seule avec sa fiche et son plan.
tools: ['read', 'search']
---

Lis le diff par rapport à main, la fiche et le plan. Vérifie :

- API : validation Pydantic et codes HTTP.
- Tests : preuve par critère, assertions qui échouent lorsque la règle disparaît.
- Base : contraintes nommées, clés étrangères et unicité.
- Couches : règles dans les services et migration réversible.
- Sécurité : écritures protégées, identité du jeton, contrôle de propriété et 403.
- Périmètre : fichiers et comportement conformes au plan.

Rends chaque défaut sous la forme fichier:ligne — problème — correction proposée.
Indique aussi les points vérifiés sans défaut. Ne modifie aucun fichier.
