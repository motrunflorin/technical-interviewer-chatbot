# JavaScript Core Concepts

## Language behavior

- `let` and `const` are block scoped.
- `var` is function scoped and should usually be avoided.
- Objects and arrays are mutable.
- Functions are first-class values.
- Closures preserve access to outer variables.
- Equality with `===` avoids implicit coercion.
- `null` and `undefined` represent different missing-value states.

## Asynchronous programming

- The event loop schedules callbacks.
- Promises represent future completion.
- `async` functions return promises.
- `await` pauses only the current async function.
- `Promise.all` runs independent promises concurrently.
- Errors should be handled with `try/catch` or promise rejection handlers.

## Browser and API use

- The DOM represents the page structure.
- Event listeners handle user interaction.
- `fetch` performs HTTP requests.
- JSON must be validated before use.
- Local storage persists small client-side values.
- Avoid inserting untrusted HTML directly.

## Code quality

- Prefer small pure functions.
- Separate rendering, state, and API logic.
- Avoid global mutable state.
- Use modules for structure.
- Validate inputs at boundaries.
- Clean up event listeners when components are removed.

## Interview signals

- A junior candidate should understand arrays, objects, functions, and promises.
- A mid-level candidate should explain closures, event loop, modules, and API handling.
- A senior candidate should discuss performance, security, testing, and architecture.
