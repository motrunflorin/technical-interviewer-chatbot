# Code Complexity Analysis

## Interpret metrics

- Decision points approximate branching complexity.
- Nesting depth indicates how difficult control flow may be to follow.
- Long functions may contain several responsibilities.
- Loop count alone does not determine time complexity.
- AST metrics do not measure runtime cost or data size.

## Analysis

- Identify functions with the largest decision count and nesting.
- Explain which control-flow paths increase maintenance risk.
- Separate cyclomatic complexity from Big O complexity.
- Recommend extraction only when it improves cohesion or testability.
- Do not label code bad solely because one metric is high.

## Output

- Summarize module metrics.
- Highlight the most complex functions.
- Give one or two targeted simplifications.
- State the limitations of the approximation.
