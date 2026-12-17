# Run a Phase

Use a phase to deliver one coherent outcome with explicit acceptance criteria. A phase may touch several files or surfaces. Split it when a consequential decision, independently accepted prerequisite, deployment seam, or human judgment separates the outcomes.

## Select and load the work

`plan/phases/` defines permanent three-word phase ids, scope and dependencies. `plan/events/` holds immutable lifecycle and ownership records; each phase has one current head. `plan/INDEX.md` links every actual definition and supplies context, without a status table. If no definitions exist, it explains how to add and link authorized work. Use `./bin/multioperator status --root .` for event-derived heads or `./bin/multioperator render --root .` for disposable views. Select the next work for the current owner, and name an active phase explicitly to resume it. Selection does not transfer custody.

Invoke `kickoff` with no argument to select the next phase, or name a phase. In Claude Code:

```text
/kickoff phase first-product-slice
```

In Codex:

```text
$kickoff phase first-product-slice
```

The agent reads the index, target and parent when needed, cited briefs and pinned references, dependencies, preceding completed phase, applicable policies, and the execution resource for the current stage.

## Plan, implement, and review

An eligible primary owns product planning, coding, and acceptance decisions. Independent advisers inspect the plan and implementation, preferably through a permitted different provider. A single-provider setup uses a fresh same-provider instance. Advisers supply evidence and severity; the primary resolves findings and records consequential dispositions.

Constrained primaries use delegated planner/coder roles and approval-gated reviewer/critic loops. The configured mode determines authority; a review lane determines which stages run. Ordinary product work defaults to the full lane. An explicit user invocation is required for the product one-shot lane.

Methodology improvements follow a different standing route: the primary assesses, implements, self-checks, validates, commits, and fast-forward-pushes authorized work. Independent role loops are not invoked. `teach` and `learn` still require the operator to approve their concrete transfer plan before recipient writes.

Planners and implementers must keep work within the authorized scope, reuse existing solutions, and avoid speculative behavior and needless complexity. Independent plan reviewers and code critics sweep for the same problems. A concrete finding identifies where the problem is and a simpler in-scope alternative that preserves the requirements. These duties apply in both authority modes without adding approval steps.

## Prove and deliver the candidate

Use focused tests during implementation. Finish the implementation checks with the changed-path selection below. One successful result must cover that command, the current product and the active command manifest together. If you replace the manifest, rerun the selection even if the code stayed the same.

```sh
./bin/test --changed-from '@{upstream}'
```

After all tracked close writes, run the full handoff gate once on the exact tree being delivered. Make no further tracked changes after it passes.

```sh
./bin/check all
```

Candidate identity binds product review. Full-tree identity binds the handoff gate and delivery. A changed candidate invalidates evidence that depended on its previous bytes. Unknown classifications or failed queries refuse; they never become a reassuring default.

When every executable gate passes, delivery stages explicit attributable paths, commits with hooks enabled, verifies the resulting commit and clean tree, and fast-forward-pushes to the existing upstream. Unexpected changes, divergence, ambiguous upstream, or unresolved hook refusal park delivery.

```admonish note title="Delivery and acceptance are separate"
Passing checks proves the executable criteria that were actually run. It does not prove the product feels right, that a visual result is acceptable, or that a human demo has been completed. Those criteria remain the operator's.
```

## Close or park truthfully

Record remaining work, evidence, lessons, and outcomes in immutable activity entries. Accepted phase completion binds the real retained evidence, captured owner/claim and exact event predecessor; parent completion requires its own accepted close. Failed gates keep the phase open. Human-only actions belong in the action queue. A park says what blocks progress and what evidence or decision will unblock it.

## Finish resource cleanup

Record each temporary worktree's owner and purpose when it is created. After integration, account for temporary worktrees, temporary branches and generated outputs created for the work. Retire them after ownership is released, commands have ended, and required evidence survives in its canonical durable home. Otherwise retain each for a named current purpose or report the exact blocker. Useful incremental build directories, dependency caches and environments may stay; cleanup should not force an unnecessary rebuild or create redundant archives.

Routine cleanup uses nonforced commands on verified integrated, scope-owned resources. Active work, unique unmerged history, uncertain custody and required evidence are preserved. A dirty flag alone does not settle whether anything unique remains. Record actual outcomes privately, then use the live evidence manager's `verify-completion` command to check the disposition record and read back resource state. The repository’s human-in-the-loop policy defines its record format and permission boundaries. Source delivery and completed cleanup are separate claims; a queued cleanup request is neither execution nor completion.

Before a release, run `./bin/check-release-worktrees` at the start of release preparation and again immediately before each tag or publication. It passes only when the repository has exactly one registered worktree, the checkout being released, and that checkout has no tracked, staged or untracked change. It only reads; each worktree's owner resolves what it reports.

Test runs isolate throwaway `uv run --script` environments and execution-telemetry spools so fixtures never accumulate permanent caches or dead telemetry directories outside the checkout. Keep durable audit receipts and digests without retaining unbounded historical copies of heavy build trees; prune aged accepted runs with `./bin/kickoff-evidence prune` and dead telemetry roots with `./bin/execution-telemetry prune-stale-roots` (both dry-run by default; pass `--apply` to delete).
