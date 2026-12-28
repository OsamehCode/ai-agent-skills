---
name: api-design
description: Design or review an HTTP/RPC API — resources, status codes, error shapes, pagination, idempotency, versioning, and auth — so clients can integrate without surprises. Use when creating endpoints, changing a public contract, or reviewing an API before others depend on it.
---

# API Design

An API is a promise other people's code will depend on. Design the contract
before the implementation, and treat every field as permanent until proven
otherwise.

## When to use

- Creating new endpoints or a new service boundary.
- Changing request/response shapes, status codes, or error formats.
- Reviewing an API before external (or cross-team) clients integrate.
- Not for: purely internal function signatures — use normal code design.

## Workflow

1. **Start from client use cases, not tables.** Write the 3–5 calls a
   client actually makes, with example payloads, before naming resources.
   If a use case needs 6 round trips, the API shape is wrong.
2. **Model resources and verbs consistently.** Nouns in paths
   (`/orders/{id}/items`), HTTP verbs for actions, one naming convention
   (snake_case *or* camelCase) everywhere, plural collections, stable IDs
   that are opaque to clients.
3. **Define the contract explicitly.** Request/response schemas with types,
   required vs optional, nullability, constraints (length, range, enum
   values), and examples. Generate or validate against an OpenAPI/JSON
   Schema description where the stack supports it.
4. **Errors are part of the contract.** One error envelope
   (`code`, `message`, `details`, `request_id`), machine-readable codes
   clients can branch on, correct status codes (400 validation, 401
   unauthenticated, 403 unauthorized, 404, 409 conflict, 422 semantic,
   429 rate-limited, 5xx only for server faults). Never leak stack traces.
5. **Design for retries and concurrency.** Idempotency keys on unsafe
   creates/payments; `ETag`/`If-Match` or version fields for concurrent
   updates; safe methods (GET/PUT/DELETE) actually idempotent.
6. **Paginate every list.** Cursor-based for large/changing sets, offset
   only for small stable ones. Always cap page size, return total or
   `next_cursor` consistently, and define a stable sort order.
7. **Version and evolve additively.** Adding optional fields is safe;
   renaming/removing/retyping is a breaking change needing a new version
   or a deprecation window with real dates. Unknown fields from clients:
   ignore or reject — decide and document.
8. **Auth, limits, and observability.** Who may call what (per-object
   authz), rate limits with `Retry-After`, request IDs in logs and
   responses, timeouts and payload size limits stated up front.
9. **Document with runnable examples.** Every endpoint: a copy-pasteable
   request and its real response, including one error case.

## Checklist

- [ ] Client use cases written before endpoints
- [ ] Consistent naming, verbs, IDs, and field casing
- [ ] Schemas with types, constraints, required/optional, examples
- [ ] Single error envelope; correct status codes; machine-readable codes
- [ ] Idempotency for retries; concurrency control for updates
- [ ] All lists paginated with caps and stable ordering
- [ ] Evolution policy: additive changes, deprecation windows, versioning
- [ ] Authz per object, rate limits, request IDs, size/timeout limits
- [ ] Docs include real request/response and error examples

## Anti-patterns

- **Exposing the database schema** — table-shaped APIs freeze your storage
  design into a public contract.
- **200 OK with `{"success": false}`** — clients, proxies, and monitors
  all key off status codes; use them honestly.
- **Breaking changes in a patch release** — removed fields and tightened
  validation break clients silently; version or deprecate.
- **Unbounded lists** — `GET /everything` works in dev and melts in
  production.
- **Chatty APIs** — forcing N+1 client round trips because the resource
  graph was modeled instead of the use case.

## Verification

- Write the client code (or a contract test) against the design before
  building the server; friction found here is free.
- Contract tests assert response shapes and error codes in CI so the
  implementation cannot drift from the promise.
- Review every field asking: "could we ever need to change this?" If yes,
  make it optional/extensible now.
