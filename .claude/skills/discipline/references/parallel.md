# Parallel execution

Use five concurrent workers as the default review limit. An explicit count replaces that limit in either direction. Serial or zero workers means the lead does the same passes directly. Fill available slots with useful, independent review slices up to the requested or default limit, subject to harness and repository limits. Queue remaining slices and dispatch them as slots free up. If delegation is unavailable, review serially and report the actual execution.

## Review

- The lead records the repository revision plus any relevant working-tree or staged changes, the target, the review lenses, and the constraints. All reviewers inspect that same state. If it changes, recheck affected evidence before accepting their results.
- Split a broad target by subsystem or dependency boundary. Split a narrow target by complementary lenses when there is enough work to justify it. Assign cross-cutting issues such as duplicated business rules or shared contracts explicitly so they do not fall between slices.
- Give each worker the scope, permitted context, lenses, evidence standard, expected output, and relevant restrictions. Review workers are read-only and report locations, mechanisms, impact, plausible counterexamples, candidate corrections, verification, and coverage gaps. Keep any further delegation within the same budget and authorization.
- Collect the result of every assigned review before synthesizing the audit. If a worker fails, cover its slice directly where practical or report the coverage gap. Check material claims against source, merge reports by root cause, and resolve disagreements against requirements and callers.

## Apply

Use parallel implementation only when apply and parallel edits are within the request and the repository permits them. Apply the same concurrency ceiling unless the user gives a separate limit for edits. Give each writer an explicit change set and exclusive edit paths. Check for shared contracts, fixtures, generated outputs, and test state in addition to path overlap. Sequence changes with those dependencies or give the shared change a single owner. Use worktrees only when authorized by the applicable instructions.

Each writer reports their diff and check results. The lead reviews each change against the agreed scope, verifies the integrated result with the relevant checks, and reports integration gaps. Serial implementation remains available with any degree of parallel review.
