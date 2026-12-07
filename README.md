# Peach Dot

**Peach Corp — Personal AI Agent**

Peach Dot est un projet d'agent IA hybride conçu pour servir d'assistant personnel et d'assistant Peach Corp, depuis le web et l'iPhone.

## Objectifs
- Comprendre une demande et la décomposer en étapes.
- Utiliser des outils selon les permissions accordées.
- Organiser une mémoire avec deux espaces séparés : Personnel et Peach Corp.
- Exécuter des tâches autorisées et rendre compte du résultat.
- Demander une confirmation avant toute action sensible.

## Architecture prévue
- **Backend :** Python + FastAPI
- **Orchestration agent :** LangGraph
- **Web :** Next.js
- **iOS :** SwiftUI
- **Données :** PostgreSQL, puis pgvector pour la recherche sémantique
- **Tâches en arrière-plan :** Redis + Celery (phase ultérieure)

Le développement commencera par un backend minimal. Les technologies pourront évoluer selon les besoins et les coûts.

## Structure
```text
backend/
  agent/
  memory/
  tools/
  security/
web/
ios/
documentation/
```

## Documentation
- [Architecture V1](documentation/architecture.md)
- [Sécurité et permissions](documentation/security-and-permissions.md)
- [Feuille de route](documentation/roadmap.md)

## Développement
Le projet est en phase de fondation. Les étapes de mise en œuvre seront ajoutées progressivement.

## Sécurité
Ne jamais committer de clés API, mots de passe, jetons ou fichiers contenant des secrets. Utiliser des variables d'environnement locales.
