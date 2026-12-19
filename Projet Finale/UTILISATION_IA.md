# Utilisation de l’IA dans le projet

J’ai utilisé **Codex**, l’assistant de programmation d’OpenAI, pour m’aider à développer et à tester l’application de prêt de matériel. Je lui ai demandé de proposer des améliorations, puis j’ai choisi deux fonctionnalités et je lui ai demandé de les implémenter dans le projet existant.

## Contributions de Codex

- **[Catégories de matériel](docs/features/categories/fiche.md)** — Codex a ajouté le choix de la catégorie lors de la création et de la modification d’une annonce. Il a aussi intégré le filtre au catalogue pour le combiner avec le nom du matériel et les dates de réservation.
- **[Tableau de bord personnel](docs/features/tableau-de-bord/fiche.md)** — Codex a écrit les requêtes de calcul, la route de l’API et la page qui affiche les prêts, les emprunts, les retards, les avis reçus et les revenus estimés du compte connecté.

Codex a également rédigé les fiches et les plans de ces deux fonctionnalités, écrit les migrations de la base de données et ajouté des tests avec pytest. Il m’a aussi aidé à vérifier les fonctionnalités existantes, notamment les réservations, les avis et les droits d’accès.

## Comment le travail a été vérifié

Pour vérifier l’efficacité des tests, Codex a introduit trois erreurs, une par une, dans une copie temporaire du projet. Les [tests du catalogue](backend/tests/test_categories.py) ont détecté la désactivation du filtre par catégorie. Les [tests du tableau de bord](backend/tests/test_tableau.py) ont détecté l’affichage des retours d’un autre utilisateur et une erreur de calcul des revenus.

Par exemple, pour un prêt de cinq jours à 8,50 € par jour, le revenu estimé doit rester de 42,50 € même si le propriétaire augmente ensuite son tarif à 20 €. Dans la copie modifiée, le calcul utilisait le nouveau tarif et donnait 100 €. Le test a bien échoué. Cet exemple explique pourquoi l’application conserve le tarif au moment de la réservation.

La [revue du projet](docs/revue-projet.md) détaille les essais réalisés et leurs limites. Codex a aussi rédigé cette note à ma demande.
