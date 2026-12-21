# Group and order audit tranches

A tranche is the smallest coherent batch that leaves the system valid with an outcome a reviewer can verify. Organize the completed findings, not the order in which reviewers discovered them. A tranche may contain several small commits or one fix and its focused test. It is not a release, sprint, or quota.

## Group by what must change together

1. Reconcile findings first. Collapse duplicate symptoms of one root cause while keeping evidence and affected behaviors. Keep distinct causes separate even if they share a file or an antipattern label.
2. Group findings that protect the same invariant, fix the same user-visible outcome, or need the same atomic change and acceptance check. Include the smallest useful regression test with the fix; capture current behavior first if unclear. Broader test cleanup is separate unless needed to prove the fix.
3. Split along independently testable and reviewable seams. A maintainer should be able to review, land, or reverse a batch without taking unrelated changes with it. If a change cannot land separately without breaking an invariant, keep it together and say why. Do not invent intermediate implementations or speculative cleanup.
4. Shared files, fixtures or stores signal possible conflicts, not automatic dependencies. Give overlapping changes one owner or serialize them. Disjoint ready tranches can proceed independently if execution is authorized.

## Order by dependencies and consequence

1. Name direct prerequisites by tranche ID. A dependency must be necessary for implementation, verification, or safe delivery. Put prerequisites first, then prioritize the tranches that are ready. If there is a cycle, split out a smaller enabler or merge only the changes that must land atomically.
2. Among ready tranches, prefer confirmed high-impact or urgent problems, such as incorrect results, data loss, or a blocked workflow. If evidence for a potentially serious problem is weak, propose a focused diagnostic or regression before a broad fix. A small enabler may go first if it unlocks higher-value work. Use reach, evidence strength, risk, effort and reversibility as tie-breakers; do not invent scores or estimates.
3. Separate behavior-preserving cleanup from contract decisions, migrations and authorization-dependent work. Name the decision or evidence needed and only the tranches it blocks. Defer speculative, uncertain or low-payoff items with a reason or revisit trigger.

4. Keep tranche IDs stable. When a decision changes readiness or dependencies, state the revised execution order and why before applying. An accepted recommendation is not permission to edit.

## Present the result

When one finding is one tranche, give it once under that tranche’s ID. Add an execution sequence only when useful; do not repeat the findings in a second inventory. Use one compact row or bullet per tranche: **ID | outcome and findings | direct prerequisites (or none) | ready/blocked | acceptance check**. Retain findings' evidence and verification limits. In plan mode add affected paths and a safe delivery or rollback seam when useful. In apply mode retain the IDs and report actual results, blockers and deferrals. Check that each actionable finding is accounted for once.

**Example:** A color round-trip bug and its exact-value regression belong together. A locale-dependent serialization bug can proceed independently, or be marked decision-blocked if it changes a public format. Shared test-helper cleanup goes later if worthwhile; it is not a prerequisite merely because it touches those tests.

## Sources

- [DORA: Working in small batches](https://dora.dev/capabilities/working-in-small-batches/) supports independently testable, valuable batches and early feedback.
- [Google Engineering Practices: Small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html) recommends self-contained changes with tests.
- [Martin Fowler: Workflows of Refactoring](https://martinfowler.com/articles/workflowsOfRefactoring/fallback.html) distinguishes behavior changes, small behavior-preserving steps and preparatory work.
- [Google SRE: Postmortem Culture](https://sre.google/workbook/postmortem-culture/) grounds corrective actions in specific causes, impact and follow-up.

The dependency checklist and output format apply those principles to audit findings; they are not a universal ranking formula.
