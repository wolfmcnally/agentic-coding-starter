# Kickoff — Planning and plan review

## Primary-mode Steps 3–4

Read and apply the shared [scope and simplicity duties](../../../policies/four-canonical-agents.md#scope-and-simplicity-duties) to inline planning and independent plan advice.

When the frozen workflow mode is primary, the invoking instance reads the phase/briefs, writes the coherent implementation plan, settles consequential decisions and uses the existing plan capture and concreteness check. Keep the orchestration.planning span; do not register or launch a planner role. Follow the selected review lane's authorized stage omissions.

For required plan advice, register reviewer on the receipt's target and dispatch in an independent context through the pinned watcher. The watcher selects the advisory schema and atomically records the phase-bound launch allowance. Ingest its report with the actual dispatch candidate and review span. The primary implements, declines or defers recommendations based on evidence. Record consequential dispositions and keep scope decisions with the operator. One comprehensive pass is normal; a second requires `register-role-attempt --cause <concrete reason>` before launch and is the maximum, including failed launches and continuations. Do not re-run a reviewer just to obtain agreement.

When the phase file was elaborated at entry ([preflight.md](preflight.md) Step 1a), the review prompt says so and lists the newly pinned decisions, so the reviewer inspects the phase text and not only the plan against it. This applies in both authority modes.

Keep plan advice and decisions for final primary acceptance. Then proceed to inline implementation. The remaining planner/reviewer approval loop in this resource is exclusively for delegated mode.


Read this resource before executing its branch. Enter through [SKILL.md](SKILL.md); its resource table defines the order. Read [dispatch.md](dispatch.md) before every role invocation. Before any failure, resume or operator-input branch, read [recovery.md](recovery.md).

### Step 3: Plan

The venue branches below describe ordinary direct dispatch. For a task-specific owner-directed delegated launcher, use [dispatch’s directed-role procedure](dispatch.md) for both planner and reviewer; preserve their frozen routing, independent contexts and the delegated plan/review contract.

**Native venue** (planner unpinned, per Step 0a): delegate the planning stage to the `phase-planner` subagent (Claude Code) / the `phase-planner` agent (Codex), enforcing the planner budget from Step 0c. Pass it:

- The phase identifier (e.g., `Phase 1.3`) and heading.
- The full phase text from `plan/phases/<id>.md` (copy/paste, do not summarize).
- The evidence run directory and current candidate id.
- Nothing about the agent's own procedure — the role definition already covers the reading protocol and output format.

**Delegated venue** (per Step 0a): write a prompt that tells the external agent to read `.claude/agents/phase-planner.md`, then invoke the registered attempt through `$WATCHER_TOOL watch`. The planner is read-only. Preserve its session id for revision rounds. A post-preflight runtime failure follows [governed recovery](../../../policies/role-models.md#governed-recovery); close and preserve the failed attempt before any authorized recovery, and report it in Step 10.

Wait for the plan. Write the exact plan artifact into the run directory and invoke `$EVIDENCE_TOOL capture-plan --run-dir <run> --plan <artifact>`. The returned plan hash is the identity reviewed in Step 4. A malformed planner report or failed capture follows the same governed recovery rule; do not send unbound plan text to review.

**Mechanical pre-review.** Before spending a review round, run `./bin/check-plan-concreteness --plan <artifact>` (its own block; read the refusal). It refuses a plan that cites an identifier occurring nowhere in the tree and undeclared in the plan's `## Definitions Read` table, names a path that does not exist and is not a declared new file, writes a command that cannot run (missing script, unknown `--flag`, `<placeholder>`, pinned candidate id), or defers a lookup to the coder. On refusal, re-run the planner with the exact `ERROR` rows as feedback — a new registered attempt with reason `revision`, not a review round and not a convergence signal — then re-capture and re-check. Two consecutive refusals on the same rows park the phase for the operator. Only a passing plan proceeds to Step 4.

On every revision, preserve the exact earlier reviewed plan artifacts and add each one, oldest to newest, as `--prior-plan <artifact>`. The checker also refuses a plan over 600 lines, a single-round increase greater than one third, or the second growth event in the review history. Those refusals stop the planner/reviewer loop immediately: remove redundancy before proposing a split, and route any consequential decomposition or scope decision to the operator. Do not weaken the refusal. More material is not evidence of convergence.

### Step 4: Review the plan

**Light lane** (per Step 1's lane resolution): skip this step entirely. Record `Plan review: skipped (light lane)` for the END block and proceed to Step 5. Everything below applies to the full lane only.

**Native venue** (per Step 0a): delegate the review stage to the `plan-reviewer` agent. Pass it:

- The phase reference and heading.
- The full phase text from `plan/phases/<id>.md`.
- The full plan text from Step 3.
- The plan hash, current candidate id, and evidence run directory.
- On revision rounds, the prior finding ledger and generated plan-revision packet.

**Delegated venue** (the non-`default` model `reviewer` resolved to in Step 0a): run the role in that CLI per [`policies/role-models.md`](../../../policies/role-models.md). The shipped pins use same-harness review; explicit pins or presets may select cross-vendor review. Add the resolved model and effort flags to the recipe below and preserve them on resume; everything else is identical. A later runtime failure follows [governed recovery](../../../policies/role-models.md#governed-recovery) and is reported in Step 10.

1. Write the full phase text and the full plan text to durable run-scoped files (fresh files directly under `$RUN_DIR`). Do not include the planner's own confidence statements or open-questions commentary beyond the plan text itself.
2. Write a prompt file instructing the external agent to: read `.claude/agents/plan-reviewer.md` and adopt that role for this review; review the plan in `<plan temp file>` against the phase text in `<phase temp file>`; use the supplied plan hash, candidate id, evidence run directory, and revision packet/ledger when present; assume the planner was careful but missed something; emit the exact `## Finding Evidence` JSON block; and end with the exact verdict header (`## Verdict: APPROVED` or `## Verdict: REVISE`). Note that `AskUserQuestion` is unavailable in this venue — an unresolved owner decision is recorded as a `blocked-owner` finding whose `required_outcome` states the exact question and its defensible answers, and the verdict is `REVISE`; the orchestrator relays it (below). **Scope the reading mandate** — the reviewer has a read-only checkout and its own Read/Grep, so name the handful of load-bearing files to read (the sources the plan actually reshapes), not "read all the sources the plan touches." An unbounded "read everything" instruction on a large multi-file phase can exhaust the external reviewer's own context (and trip its internal compaction, which can fail on a network stall) before it reaches a verdict — see [`briefs/cross-agent-invocation.md`](../../../briefs/cross-agent-invocation.md) §4.
3. Invoke the registered attempt through `$WATCHER_TOOL watch`. It generates the read-only venue command and schema-constrains the complete artifact from the same finding vocabularies the evidence validator uses. Preserve the session id. Exit 66 remains recoverable only after exact role-shape, artifact, candidate, and finding validation.
4. Gate on ordinary three-signal success, or handle exit 66 through Step 0c's explicit recovery. In either case, write the exact reviewer response to a fresh artifact, require exactly one `## Verdict:` header, and run `$EVIDENCE_TOOL ingest-findings --run-dir <run> --kind plan --candidate <current-candidate-id> --review-span-id <reviewer-intelligence-span-id> --artifact <review-artifact>`. **`--review-span-id` is required** — the convergence metrics attach to that span, and a finalized trace cannot be repaired retroactively, so `timing-summary` refuses for the whole run until the pass is measured. An omission is recoverable rather than terminal: acceptance validation refuses an accepted, successful review dispatch whose span lacks metrics, so the gap surfaces while a re-ingest still costs one command; and where the batch was structurally uningestable, `kickoff-evidence attach-derived-metrics` records an overlay that `validate` recomputes from the run's artifacts and honors either side of finalization. Neither is a reason to omit the flag: re-ingesting an earlier artifact to satisfy a validator drives `verified → open` and reopens resolved findings, which is why the flag is still required here. Failure of role shape, finding schema/transition, or candidate identity follows [governed recovery](../../../policies/role-models.md#governed-recovery). After ingesting the response, mark the plan just reviewed through `$EVIDENCE_TOOL mark-plan-reviewed --run-dir <run> --plan <plan-artifact> --expected-plan <plan-hash>`.

**If `APPROVED`**: proceed to Step 5. Show the user a brief summary plus any explicitly advisory Observations (do not wait for explicit approval unless the user asked to review plans themselves).

**If `REVISE` and any finding is `blocked-owner`**: do not re-run the planner on that finding — it is a question the planner cannot answer. Open an operator-input park, put the finding's `required_outcome` to the operator in the `plain` register, formulated as [`ask`](../ask/SKILL.md) prescribes (recommended option first, 2–4 concrete options, one concept per question): natively through the harness's structured ask-user control when the operator is present, or, while the run is unattended, as a parked artifact plus a `user-actions/` item that the operator answers on return. On the answer, record the ruling in the phase file or the owning brief, transition the finding `blocked-owner → open` with the ruling in `disposition`, and re-run the planner with it. Findings that are not `blocked-owner` proceed in the same round as below.

**If `REVISE`**: re-run `phase-planner` with the stable finding ledger and reviewer's narrative feedback. Capture the updated plan, then run `capture-plan` and generate a `--kind plan` revision packet. Re-review in the same venue with the packet, full updated plan, and ledger — external session resume is preferred; a fresh call receives all three. Use the venue's resume recipe, not its initial-call flags. Run the mechanical pre-review on every recaptured plan. Continue only while at least one blocking finding advances and no equal-or-worse finding reopens; an `evidence-substituted` ingest refusal means the reviewer re-aimed a prior finding — return the refusal to the reviewer for a re-emission with a new id before judging convergence. Rebase to a complete review when the packet requires it. Escalate on recurrence, oscillation, authority disagreement, or two rounds without lower severity or uncertainty. The 10-cycle runaway backstop still applies.

Before dispatching another planner after any `REVISE`, apply [`policies/four-canonical-agents.md`](../../../policies/four-canonical-agents.md) § "Failure-backed scope and the outward-spiral stop." Ask which documented failure or requirement justifies each new defensive premise, whether it stays inside the authorized actors/platforms/concurrency/deployment envelope, and whether the round moves the fixed target closer or outward. A deeper defect inside the target may continue; an unsupported new premise becomes `blocked-owner` and parks before another planning pass. Counts are supporting evidence only. After divergence, any extension request states the disputed premise in the `plain` register rather than presenting finding ids or counts alone.
