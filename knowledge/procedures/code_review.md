# Code Review Procedure

## Review order

- Confirm the intended behavior.
- Check correctness and edge cases.
- Check error handling.
- Check security-sensitive operations.
- Check readability and naming.
- Check complexity and performance.
- Check tests and maintainability.

## Findings

- Mark severity as high, medium, or low.
- Explain why the issue matters.
- Reference the relevant function or line when possible.
- Suggest a practical fix.
- Avoid rewriting the entire solution unless requested.

## Python-specific checks

- Syntax and import errors.
- Mutable default arguments.
- Blocking calls in async functions.
- Broad exception handling.
- Resource cleanup.
- Type hints and public docstrings where useful.

## General checks

- Hardcoded credentials.
- Unsanitized input.
- Duplicate logic.
- Long functions with several responsibilities.
- Hidden side effects.
- Missing tests for failure cases.

## Output format

- Short summary.
- Key metrics.
- Findings ordered by severity.
- One positive observation.
- Suggested next steps.
