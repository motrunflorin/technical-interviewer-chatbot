# Debugging and Incident Analysis

## General debugging

- Reproduce the problem if possible.
- Reduce it to the smallest failing case.
- Compare expected and actual behavior.
- Inspect logs, inputs, configuration, and recent changes.
- Form one hypothesis at a time.
- Verify the fix with a regression test.

## Concurrency debugging

- Look for shared mutable state.
- Check lock ordering.
- Check missing synchronization.
- Look for blocking work in async code.
- Use timestamps and correlation IDs.
- Reproduce with stress or repeated execution.

## Production incidents

- Protect users first.
- Stabilize the system before deep analysis.
- Record a timeline.
- Identify impact and scope.
- Communicate status clearly.
- Avoid blame during investigation.

## Root-cause analysis

- Separate trigger from underlying weakness.
- Explain why detection or prevention failed.
- Add corrective actions with owners and priority.
- Include monitoring, tests, or process improvements.
- Verify that actions are completed.

## Interview evaluation

- Reward systematic reasoning.
- Reward evidence-driven hypotheses.
- Penalize random changes without measurement.
