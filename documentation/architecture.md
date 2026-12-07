# Peach Dot — Architecture V1

## 1. Vision

Peach Dot is a hybrid AI agent with two distinct workspaces:
- **Personal** — tasks and information belonging to the account owner.
- **Peach Corp** — authorized work for Peach Corp projects.

The agent should plan multi-step tasks, use approved tools, keep useful context, and report what it did. Autonomy is bounded by explicit permissions.

## 2. High-level design

```text
iPhone app (SwiftUI)       Web app (Next.js)
          \                 /
           HTTPS / JSON API
                  |
          Backend (FastAPI)
                  |
       Agent orchestration layer
             (LangGraph)
          /       |        \
       Memory   Toolset   Policy checks
          |       |        |
     PostgreSQL  APIs   Approval gate
       + pgvector
                  |
       Background jobs (later)
          Redis + Celery
```

## 3. V1 implementation order

1. Establish a small FastAPI backend and health endpoint.
2. Define request/response contracts and workspace separation.
3. Add authentication before exposing the API outside a trusted local environment.
4. Add a model provider behind a replaceable adapter.
5. Add LangGraph orchestration and short-term conversation state.
6. Add persistent memory with PostgreSQL; introduce pgvector when semantic retrieval is needed.
7. Add tools one by one, each with a narrow permission scope.
8. Add the web and iOS clients.
9. Add background execution, scheduling, and notifications after audit and cancellation controls exist.

## 4. Technology choices

| Layer | Initial choice | Reason |
|---|---|---|
| API | Python + FastAPI | Small, typed HTTP backend |
| Agent flow | LangGraph | Explicit, inspectable multi-step workflows |
| Web | Next.js | Web client |
| iOS | SwiftUI | Native iPhone experience |
| Database | PostgreSQL | Durable structured data |
| Semantic search | pgvector | Add when memory retrieval needs it |
| Jobs | Redis + Celery | Later phase, not required for first local prototype |

These are initial choices, not irreversible commitments. Keep model and storage integrations behind interfaces so they can be changed.

## 5. Repository layout

```text
backend/
  app/
    main.py       # FastAPI application and health route
    schemas.py    # API contracts
    agent.py      # Agent entry point (not yet connected to a model)
documentation/
  architecture.md
  security-and-permissions.md
  roadmap.md
web/              # Next.js client (future)
ios/              # SwiftUI client (future)
```

## 6. First milestone

The first milestone is a runnable local API with a health check. The chat route remains deliberately unimplemented until authentication, model selection, workspace isolation, and approval policies are in place.
