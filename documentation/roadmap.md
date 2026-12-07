# Peach Dot — Roadmap

## Phase 0 — Foundation
- [x] Create private GitHub repository.
- [x] Document initial architecture and security boundaries.
- [ ] Add minimal FastAPI backend.
- [ ] Run the health endpoint locally.

## Phase 1 — Safe agent core
- [ ] Choose the first model provider (local or hosted).
- [ ] Add provider configuration without committing secrets.
- [ ] Implement a basic agent flow.
- [ ] Add workspace-aware conversation state.
- [ ] Add structured logs and error handling.

## Phase 2 — Memory and tools
- [ ] Add PostgreSQL persistence.
- [ ] Define memory retention and deletion behavior.
- [ ] Add tools through a strict allowlist.
- [ ] Add approval gates for sensitive actions.
- [ ] Add audit history and task cancellation.

## Phase 3 — Interfaces
- [ ] Build the Next.js web client.
- [ ] Build the SwiftUI iOS client.
- [ ] Add secure sign-in and session handling.
- [ ] Keep Personal and Peach Corp workspaces visually and technically distinct.

## Phase 4 — Background autonomy
- [ ] Add scheduled and background jobs.
- [ ] Add notifications and task status updates.
- [ ] Add retries, timeouts, and resource limits.
- [ ] Test recovery after interruption.

## Release principle

Do not enable unattended external actions until authentication, workspace isolation, approval controls, audit logs, and cancellation have been tested.
