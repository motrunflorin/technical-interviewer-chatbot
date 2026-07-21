# Backend and APIs

## HTTP basics

- GET retrieves data and should not change server state.
- POST creates or triggers work.
- PUT usually replaces a complete resource.
- PATCH applies a partial update.
- DELETE removes a resource.
- Common status codes include 200, 201, 204, 400, 401, 403, 404, 409, 422, and 500.

## REST design

- Use nouns for resources and HTTP methods for actions.
- Keep naming consistent across endpoints.
- Return predictable error structures.
- Validate input at the API boundary.
- Use pagination for large collections.
- Make retryable operations idempotent when possible.
- Version public APIs when breaking changes are unavoidable.

## Backend architecture

- Separate routing, validation, business logic, storage, and external integrations.
- Keep configuration outside business logic.
- Use dependency injection for clients, repositories, and test doubles.
- Avoid mixing database operations directly into route handlers.
- Log request identifiers and important errors.
- Prefer explicit timeouts for network calls.

## FastAPI concepts

- Pydantic models validate request and response data.
- Dependencies can provide authentication, database sessions, and shared services.
- Async endpoints help for I/O-bound work, not CPU-heavy computation.
- Background tasks are suitable only for light, non-critical work.
- Middleware can add logging, timing, CORS, or tracing.

## Interview signals

- A junior candidate should explain methods, status codes, and validation.
- A mid-level candidate should discuss layering, errors, pagination, and testing.
- A senior candidate should cover idempotency, observability, resilience, and evolution.
