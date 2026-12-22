---
name: discipline
description: Audit a codebase, subsystem, path, diff, or test suite for consequential software engineering and test-suite antipatterns, plan bounded corrections, or apply and verify approved fixes. Use for explicit code-health, engineering discipline, design debt, unnecessary complexity, duplication, non-idiomatic code, unclear intent, resource-waste, or test optimization reviews.
---

# Engineering discipline

## Establish the contract

- **Audit** reports evidence and candidate corrections. **Plan** adds ordered, verifiable change sets. Both are read-only for the target tree. **Apply** does the audit and planning needed to carry out corrections the user authorized, then verifies them. Infer mode from the user's wording. Default to audit when they give no action. An apply request authorizes in-scope, behavior-preserving corrections. Treat changes to supported behavior, public contracts, persistent formats, or scope as decisions unless already authorized.
- State the defect or mismatch separately from any choice of remedy. Use existing authority for clear defaults; ask only about unresolved tradeoffs or required approvals, and say what each blocks. A blocked remedy does not make the observed defect disappear.
- Record the target (symbols, paths, subsystem, diff with its base, or whole repository), requested lenses, repository state being reviewed, and applicable instructions. With no target, use the current task's identified code or the current repository if there is no narrower target. Name exclusions, including generated or vendored code when skipped. Read adjacent callers, tests, and contracts as evidence where allowed. Keep edits inside the agreed target.
- Read the applicable requirements, architectural decisions, tests, and existing implementations before judging intent. For a diff, distinguish newly introduced problems from pre-existing ones. Preserve concurrent work and follow repository rules for tests, editing, and delivery.

In Claude Code and Antigravity (AGY), use `/discipline`. In Codex, use `$discipline` with the same request:

- `/discipline audit the current diff, serial`
- `/discipline audit tests/ for dominated tests, flakiness, and parallelization blockers`
- `/discipline plan corrections for the storage subsystem with up to 4 reviewers`
- `/discipline apply behavior-preserving corrections under src/indexing, parallel review and serial edits`

## Audit

1. Start with the named code, changed execution paths, or the subsystem's main entry points. For a whole repository, map modules and prioritize high-traffic paths, shared rules and APIs, and code that repeatedly causes defects or slows changes. Use [the antipattern lenses](references/lenses.md)—including YAGNI, DRY, KISS, idiomatic code, and literate clarity—to guide searches and test candidates, and [test optimization practices](references/testing.md) whenever tests or test harnesses are in scope. Focus on lenses relevant to each path. Report direct, sampled, and skipped coverage briefly.
2. Default to up to five concurrent read-only review workers. Use the user-specified limit when given, including higher limits and serial execution. Follow [the coordination procedure](references/parallel.md) for work partitioning, applicable limits, and serial fallback.
3. For each candidate, locate the code and the relevant requirement, invariant, convention, caller, or workload. Trace the mechanism to a concrete consequence. Identify a plausible reason the current design is necessary and check it against the evidence. Search hits, complexity scores, import counts, duplicate text, and unreferenced symbols are leads. Check for false positives such as separate business rules, external callers, plugin entry points, and real compatibility constraints.
4. Lead with the changes worth making. For each root cause, give its location, the concrete cost or failure, the smallest practical correction, and the check that would prove it. Call out uncertainty or risky changes where they affect the decision. Drop cosmetic findings, rejected candidates, and taxonomy labels that add no value. If nothing warrants a change, say so and give the coverage.

## Organize findings into tranches

After the audit has a complete set of supported findings, consolidate duplicates and present the actionable findings as ordered, independently verifiable tranches. This applies to audit, plan, and apply; a partial audit must label any tranches provisional. Use [the grouping and ordering guide](references/tranches.md): group by shared outcome and proof, order by hard dependencies then impact and urgency, and keep contract decisions and deferred work visible. Give each tranche a stable ID, findings, direct prerequisites, intended outcome, and acceptance check. A small audit may yield one tranche; do not manufacture batches when there are no actionable findings.

## Plan and apply

1. In plan mode, name affected edit paths and callers, and the smallest change that meets each tranche's acceptance check. In apply mode, use the authorized tranches as the checklist. The tranche report does not authorize edits, workers or releases.
2. In apply mode, use the plan as a working checklist and proceed through authorized change sets. Check the current code and relevant baseline tests before editing, and revalidate stale findings. Use existing tests where they prove the invariant and add focused coverage where the current suite cannot expose the failure. Make small coherent changes and inspect each diff. Preserve external behavior, edge cases, and older supported data on behavior-preserving changes.
3. Verify through the normal entry point with focused correctness checks and the applicable repository gates. For test optimizations, prove preserved fault detection and check parallel and order-independent isolation where changed. Benchmark only when the current instructions and project policy permit it, and only in the permitted environment. When timing is deferred, prohibited, or unavailable, a code-level account of removed work or before-and-after Big-O, with relevant input dimensions, can establish the improvement. Report trade-offs and what remains unmeasured; do not claim a measured speedup. When benchmarking is in scope, compare bounded, representative workloads with equivalent inputs and outputs before and after.
4. Report findings corrected, deferred, or disproved, actual verification outcomes, and remaining coverage or decision gaps. Distinguish pre-existing failures from regressions using baseline evidence. Stop after the scoped corrections and verification. Additional findings can be reported without enlarging the run.

See [research sources](references/sources.md) for the design rationale and related skills.
