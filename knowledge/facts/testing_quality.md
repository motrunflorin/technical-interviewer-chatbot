# Testing and Code Quality

## Test levels

- Unit tests verify small isolated behavior.
- Integration tests verify components working together.
- End-to-end tests verify complete user flows.
- Regression tests prevent fixed problems from returning.
- Performance tests measure throughput, latency, or resource use.

## Good tests

- A test should have a clear purpose.
- Arrange, act, and assert make structure obvious.
- Test behavior rather than implementation details.
- Include boundary values and failure paths.
- Keep tests deterministic and independent.
- Use descriptive names.

## Test doubles

- Stubs return predefined data.
- Mocks verify interaction.
- Fakes provide lightweight working implementations.
- Excessive mocking can hide integration problems.
- Mock external boundaries, not every internal function.

## Code quality

- Use meaningful names.
- Keep functions focused.
- Remove duplication when it represents the same concept.
- Handle errors at appropriate boundaries.
- Add logging where it helps diagnosis.
- Use formatters, linters, and type checkers consistently.

## Interview signals

- A junior candidate should explain unit tests and assertions.
- A mid-level candidate should discuss integration tests, mocks, and edge cases.
- A senior candidate should discuss test strategy, reliability, maintainability, and CI.
