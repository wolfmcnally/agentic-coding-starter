# Kickoff — Preflight and phase entry

## Resolve authority and usage first

Before Step 0a, compare native session metadata with `workflow.primary_models`. Set `PRIMARY_SELECTOR` to the [confirmed deployment selector](../../../policies/role-models.md#selecting-an-exact-session-model) for this run. Check native effort separately. Stop on an unknown or ambiguous route. `./bin/kickoff-config show workflow` displays the configured resolution. For the actual kickoff, `preflight --primary-model <selector> --receipt <path>` resolves the confirmed primary, applies allowed destinations, consults optional `llm-usage`, then probes only the selected independent targets. The primary refuses at >=95% of any applicable limit; a secondary >95% weekly becomes a fresh primary instance. Missing usage tooling proceeds normally. Follow `policies/role-models.md` for errors, backends and identity evidence.

Use the receipt's workflow roles and mode for the whole run. In primary mode planner/coder entries are inline and are neither probed nor dispatched. The separate role-pin resolution described below is the delegated branch. Startup telemetry, authority capture and both gates remain shared. Primary-mode authorized child decomposition is written directly by the primary, not a planner agent.


Read this resource before executing its branch. Enter through [SKILL.md](SKILL.md); its resource table defines the order. Before any failure, resume or operator-input branch, read [recovery.md](recovery.md).

Before selecting a launch mechanism, inspect available supported cross-harness launching and communication under [optional cross-harness coordination](../../../policies/role-models.md#optional-cross-harness-coordination). Prefer those capabilities when they preserve the actual role execution and evidence contract; otherwise retain the direct native/watched-CLI path and record why the optional capability is unavailable. Transport selection does not alter model routing, preflight, authority, permissions, attempt budgets or custody. A missing optional integration is not a preflight failure, and communication availability alone does not establish launch support.

### Step 0a: Resolve per-role model/venue

For an initial implementation or delegated follow-up, resolve once per session before role work begins, per [`policies/role-models.md`](../../../policies/role-models.md). This resolves a `(venue, model, effort)` for **each of the four roles** from `kickoff.yaml`'s harness-aware `role_models` section. A direct follow-up fix skips this step.

1. **Recursion guard.** If the env var `KICKOFF_DELEGATION_DEPTH` is set, this session is *itself* a delegated role invoked by an outer `kickoff` run; **every role runs native** and no further delegation happens. Skip the rest of Step 0a.
2. **Detect the orchestrating harness `H`:** `./bin/kickoff-config` names it from the invoking session's own marker (`claude`, `codex` or `agy`) and refuses markers of two harnesses, per [invoking harnesses](../../../policies/role-models.md).
3. **Read + resolve.** Run `./bin/kickoff-config show models` — it validates the complete human-editable `kickoff.yaml` and prints the resolved `model` plus optional separate `effort` field per role for the current harness. (The resolution rule is: `role_models[H][role]` if set, else `role_models['default'][role]` if set, else `{model: default}`.) Models and their supported effort subsets are defined in [`policies/role-models.md`](../../../policies/role-models.md#human-editable-configuration), including `astra`. The shipped pins are same-harness on each provider's lead coding model; quality, balanced, economy and explicit cross-vendor review expand into ordinary pins through `apply-preset`.
4. **Map each resolved value to a venue:**
   - `default` → **native** (in-harness subagent on the session model). No CLI.
   - `claude` → the `claude` CLI, its configured default model (no `--model`).
   - `codex` → the `codex` CLI, its configured default model (no `-m`).
   - `opus` / `fable` → the `claude` CLI, `--model opus|fable`.
   - `astra` → the `codex` CLI, `--model gpt-6-astra`.
   - `sol` / `luna` → the `codex` CLI, `--model gpt-6.1-sol|gpt-6-luna`; `terra` → `--model gpt-5.6-terra`.
   - For a custom selector, use the declared harness and exact model from `workflow.targets`.
   - A separate effort field adds `-c 'model_reasoning_effort="<effort>"'` to Codex initial and resume invocations, or `--effort <effort>` to Claude initial and resume invocations. An absent effort field preserves the configured/default effort.

Remember each role's resolved `(venue, model, effort)` and the orchestrating harness for Steps 3–6 and the Step 10 END block. Freeze this resolution with the run’s tool/config bundle. Roles do not re-resolve during the run, even when implementation edits live pins; new settings begin the next run. A non-`default` model retains its resolved external deployment — do **not** short-circuit "model == session model" into an unpinned native role. The direct path uses the CLI recipe; an explicitly owner-directed qualified host follows dispatch’s directed-role branch with the same frozen pins. A transport restriction never silently changes the workflow mode. This does not qualify host preflight or permit a direct probe/launch the task forbids.

### Step 0b: Preflight and retain the role-topology receipt

Before identifying a phase, changing a status marker, writing `LOG.md`, or invoking any role for an initial implementation or delegated follow-up, allocate an opaque persistent preflight directory and run:

```
mkdir -p .kickoff/preflight
```

```bash
PREFLIGHT_DIR="$(mktemp -d "$PWD/.kickoff/preflight/run.XXXXXXXX")"
```

```bash
./bin/kickoff-config preflight --primary-model "${PRIMARY_SELECTOR:?}" --receipt "$PREFLIGHT_DIR/role-preflight.json"
```

For a Neon adviser the [external Antigravity route](../../../policies/role-models.md#external-antigravity-advice) is required. Verify the primary session’s actual model and effort first. For a task-authorized external launcher, use the [opt-in externally launched preflight](../../../policies/role-models.md#opt-in-externally-launched-preflight) instead of the direct command above. Prepare the hidden-file challenge with `prepare-external-preflight --primary-model "${PRIMARY_SELECTOR:?}"`, launch only the exact requested tuples through the supported host, send each generated prompt unchanged and retain the genuine native launch plus correlated assignment/reply. Collect those observations with `collect-external-preflight` into `role-preflight.json`; pass that receipt to init normally. Neither a preparatory role output nor a hand-produced receipt qualifies preflight. Direct launches remain supported without any integration; a task-specific direct-launch prohibition is not permission to skip preflight. The optional route's known coder-posture ruling applies only to that scoped coder, never reviewers or global settings.

The direct deterministic preflight resolves the same role pins as Step 0a and makes one live real-read call for every unique non-native `(CLI, model, effort, access mode)` target. It creates unpredictable ASCII text in an isolated temporary working directory and requires the venue to read and return that exact text; the manager validates the response and computes the file SHA-256 for the receipt, using the production credential scrubs, model/effort overrides, headless flags, stdin closure, and read-only versus write-enabled posture. The Codex probe adds `--skip-git-repo-check` solely because that directory is intentionally not a checkout. The active orchestrator needs no probe because the current session already proves it is authenticated; every role that will run through a subprocess is probed, including a deliberately configured same-vendor pin. Identical readiness commands are probed once per preflight and their receipt covers every associated role; different model, effort, access or actual tool arguments remain separate. Qualification sharing never shares role authority, approval, registration or actual work.

The direct preflight validates the full upstream path needed by the phase: CLI presence, usable authentication, model entitlement, network reachability, current flag compatibility, sandbox/access posture, a response within the 120-second hang guard, and access to the unpredictable local bytes. A known echoed sentinel, status command, or credential-file check is insufficient. The receipt binds the routing-config digest, orchestrating harness, exact target descriptors, shared probe digest, and the executable and version each venue resolved to; an all-native topology receives the same receipt shape with an empty target set.

**Direct coder toolchain probe.** For every write-enabled target (the coder, when pinned), the preflight additionally asks the venue to run the repository's cheapest toolchain probe (currently `./bin/python -c pass`, owned by `TOOLCHAIN_PROBE_COMMAND`) from the checkout and reply with `KICKOFF_TOOLCHAIN_OK` or the failure text. This one does **not** abort: a venue whose sandbox cannot reach the toolchain (a uv cache outside its allowed paths, a missing system tool) is reported as `Role venue preflight: WARNING — coder venue cannot run the toolchain: <diagnostic>`, and the orchestrator records for Step 5 that the unverified-handoff guard will run the focused sequence natively on every coder return. Without this, the coder discovers the gap mid-phase, hands off unverified, and the critic spends its round on formatting.

**Launch every role from the shell that ran preflight.** The watcher refuses a venue executable or version other than the receipt's, before it claims a launch. Invoke the pinned watcher directly; a wrapper run by a nested shell can order `PATH` differently and resolve another install.

**Any failure aborts `kickoff` immediately.** Report the failed target and the script's diagnostic, then stop. Do not fall back to native, identify or decompose the phase, append a phase event, append a START/END block, or invoke an agent. After the user fixes authentication or the other upstream error, tell them to rerun `/kickoff` in Claude Code or `$kickoff` in Codex from a clean pre-phase state. If every role is native, or the recursion guard makes every role native, preflight still writes and verifies the empty-target receipt.

### Step 0c: Load per-role execution budgets

For an initial implementation or delegated follow-up, run `./bin/kickoff-config show timeouts` and retain the first-event timeout, each role's hard deadline and idle watchdog from `kickoff.yaml`'s `role_timeouts` section, per [`policies/role-timeouts.md`](../../../policies/role-timeouts.md). A direct follow-up fix skips this step. The three clocks apply to **every invocation or resumed revision round**, on every venue. The shipped seed values are below; when a project has deliberately recalibrated its config, the validated config output governs:

- planner — 1,800 s hard / 600 s idle;
- reviewer — 1,800 s hard / 600 s idle;
- coder — 7,200 s hard / 1,200 s idle;
- critic — 2,700 s hard / 600 s idle;
- every role — first structured event within 120 s.

For every external CLI call, including resumes, invoke the production command through `./bin/kickoff-config watch` with `--role`, resolved `--venue`, `--model`, `--effort`, phase id, and named stdout/stderr/result artifacts. Pass Claude's extracted result path as `--result-file`; pass Codex's `--output-last-message` path as `--required-output-file`. The wrapper closes stdin, verifies routing flags, truncates result paths, streams progress, terminates the process group on first-event/idle/hard timeout, and appends local telemetry. It returns the child status, 124 on timeout, 65 on unrecoverable protocol failure, or 66 (`completed-unverified-protocol`) when a successful child left a fresh artifact but no complete terminal stream.

Exit 66 is not success. Preserve the artifact and verify the exact role shape, the expected candidate id, and its structured change/finding evidence through `bin/kickoff-evidence`. If all checks pass, continue without rerunning the intelligence work and record `[protocol recovered: terminal stream incomplete]` for Step 10. If any check fails, follow [governed recovery](../../../policies/role-models.md#governed-recovery), retaining the failed evidence and selected model/effort. Codex emits JSONL with `--json`; Claude emits JSONL with `--output-format stream-json --verbose`. Preserve each role's timing record for Step 10.

For native subagents, use the same role-specific hard and idle budgets through the harness's wait/status mechanism. Progress means a real agent event, status transition, or tool result; the orchestrator's own polling is not progress. If the harness cannot expose idle timing, enforce the hard deadline and record first-event/idle as `unavailable`. Keep the user informed at least every 60 seconds while waiting.

Run `./bin/kickoff-config show research` and retain the role authority and originating-query budgets from `kickoff.yaml`. Planner and reviewer may search and retrieve; coder and critic may retrieve plan/brief-identified resources and same-host structural neighbors but may not originate searches. Installed MCP servers and plugins remain available by default unless the project or phase explicitly narrows them. Every dispatch receives the resolved directive from `bin/kickoff-config`; do not hand-author a weaker prompt. See [`policies/research-authority.md`](../../../policies/research-authority.md).

### Step 1: Identify the phase

Read `plan/INDEX.md` for context and use `./bin/multioperator select --root . --owner <operator>` for the current operator's queued phase, or add `--phase <id>` for explicitly authorized work. Read the selected `plan/phases/<id>.md`, its actual `parent`, dependencies and immediately preceding completed work relevant to the outcome. A state view is derived, never an editable ledger. Missing, blocked, ambiguously selected or differently owned work refuses; report the actual diagnostic. Verify the existing external claim/release and current command/native boundary before mutation. See [phase-status.md](../../../policies/phase-status.md).

An active phase must be named explicitly to resume; selection never transfers ownership.

Then resolve the **review lane** per [`policies/review-lanes.md`](../../../policies/review-lanes.md): read `review_lane:` from the target phase file's frontmatter. Absent or `full` → **full** lane. `light` → **light** lane: Step 4 (plan review) will be skipped; the code critic still runs and guards the lane. You may upgrade a declared `light` to `full` when the phase's actual deliverables look non-mechanical — note the upgrade and why. Never downgrade `full` to `light` on your own.

**One-shot is invocation-only.** If the invocation line carries the `one-shot` token, check eligibility (binding-spec bar + isolation, per the policy): eligible → run the one-shot lane (Steps 3–4 skipped; coder → orchestrator vet → code critic → normal acceptance close; the mechanically derived role set drops `role.plan` and the `orchestration.planning` stage); ineligible → refuse with the stated reason and run the phase file's declared lane. A frontmatter `review_lane: one-shot` is invalid — refuse and ask. Escalation (a park, a write-set widening, a second gate failure, or the critic's `Escalate: full lane`) cannot continue in the same evidence run: finalize the one-shot run truthfully as paused, re-init a fresh full-lane run, carry open findings forward in the revision packet, and record `one-shot → full (escalated: <reason>)` in the END block.

Also resolve the **evidence lane**: read optional `evidence_lane:` frontmatter (absent or `full` → full apparatus; `light` → structural tests, the operator gate, and the mandatory seal at close, with role registration/span joins/stage envelopes validated-if-present). Refuse a `light` declaration whose deliverables touch an authority surface, irreversible or external state, or a deploy seam; you may upgrade `light` → `full`, never downgrade. Report both lanes in the opening report and END block.

Tell the user which phase you are picking up, the path to its file (`plan/phases/<id>.md`), the resolved review lane, the designated working branch (default `main`/`master` or the operator's chosen branch, plus any linked worktree path, owner, and purpose if running in parallel), and that gate-proved work will be integrated onto that working branch, committed, and fast-forward-pushed at close (delivery is not acceptance) unless they restrict it now (`policies/human-in-the-loop.md`). Stating the delivery posture in the first minute is what makes a restriction cheap to give — it costs one sentence before any commit exists.

### Step 1a: Assess outcome boundaries (major phases only)

A phase is one independently acceptable outcome. Assess decomposition at entry; absent child files, multiple modules/tests/docs, surface count, session length, and a model's reputation are not reasons to split. A coherent change stays intact.

Split only at an unresolved consequential decision, an independently accepted prerequisite, a distinct deployment/migration/human seam, or a demonstrated model-coherence limit. Name the boundary and its evidence in the opening report. An unresolved consequential decision goes to the operator before implementation; it is not a private choice delegated to the coder. Ordinary implementation steps remain inside the approved phase. Completed phases remain completed.

When an authorized outcome boundary requires a child, choose a new permanent three-word id, declare its explicit `parent` and dependencies, and add its definition/genesis with `multioperator add`. Give it the exact rational order required by the graph; never renumber existing identities. Primary mode plans inline; delegated product mode uses the existing planner route after reading dispatch guidance. Do not invent subsequent consequential scope. Existing parents remain active; the child's entry needs its own real coordinated claim.

**A sketched phase is elaborated here, before authority capture.** When the selected phase file is a bootstrap sketch, write it out in full before the startup authority boundary below: Goal, Decomposition, the consequential decisions it pins, Deliverables, Acceptance and the `User Demo:` line, bounded by its cited briefs. The primary writes it in primary mode; in delegated mode `phase-planner` does, after reading [dispatch.md](dispatch.md). List every decision the elaboration newly pins. Mark each one that departs from a cited brief or reference, or that is a product, architecture, authorization or custody call and not an engineering choice. Make that judgment by looking: where the project has a reference implementation or earlier behaviour, check what it does for each pin that describes what a user experiences before deciding the pin does not depart from it. A brief's silence on such a behaviour is a reason to mark the pin, not permission to choose. Marked decisions go to the operator through [recovery.md](recovery.md)'s operator-input park before capture, and each ruling is recorded in the phase file or its owning brief. The plan-review prompt says the phase text was elaborated in this run and is itself under review, and carries the list. The END block names the elaboration and the list. Never plan directly from a sketch: the phase file is a captured authority, and whatever it says when captured is what the plan and both reviews treat as settled.

All major phases should already have bootstrap sketches. A missing selected major-phase file is a bootstrap-completeness failure to surface, not permission to invent one here. The outcome test and roadmap rationale live in [the methodology brief](../../../briefs/methodology.md#the-eleven-steps).

### Startup authority boundary

After successful preflight and selection, append the selected phase's `in-progress` event with exact predecessor, current owner and real claim reference **before** capturing authorities. Resuming preserves its existing claim or performs a supported release/new-claim handoff. Definitions never carry status. Completed-phase inter-phase corrections do not reopen their events; follow recovery guidance. Initialization captures the current canonical owner/claim and phase definition automatically.


When the approved work changes governing prose, perform the approved preparation first, retain its exact reports and candidate lineage, and close that run truthfully parked. Capture the final authorities and already-in-progress canonical event in a fresh run before genuine remaining executable work. Read [planned continuation](recovery.md#planned-continuation): eligible work carries its independently approved plan through the existing full-cycle route; otherwise run fresh planning and independent plan review. Do not rewrite stored hashes, waive authority checks, manufacture edits, or claim preparation closes the phase. Later governing changes require another truthful park/rebind.

### Step 1b: Start telemetry and initialize candidate-bound evidence

After target resolution and any decomposition, start exactly one repository trace with `./bin/execution-telemetry start --scope-root . --scope engine --scope-id engine --run-type kickoff --operation phase.<id>`. Retain the returned trace id and root span id. Immediately open a `reconciliation` child named `orchestration.setup`, attempt 1, before allocating the evidence directory.

Allocate a **new** opaque persistent run directory under `.kickoff/runs/` (create the parent, then use `mktemp -d "$PWD/.kickoff/runs/run.XXXXXXXX"`), or omit `--run-dir` on `init` to use its persistent default. Never reuse an earlier or interrupted path. Keep all qualifying packets, raw review output and required proof captures there; temporary paths are only disposable execution scratch. Initialize it through `./bin/kickoff-evidence init` per [the orchestration-evidence policy](../../../policies/orchestration-evidence.md). Pass the phase id, authority list, trace id, root span id, open setup span id, resolved review lane, resolved evidence lane, and follow-up route ([which route](../../../policies/review-lanes.md#follow-up-revisions-are-proportional)). Authorities, in governing order, are `plan/INDEX.md`; target and parent phase files; cited briefs; declared dependencies; the immediately preceding completed phase; `AGENTS.md`; and every applicable policy. Never declare a contract file the approved plan will change — the manifest hashes whole files, so a declared write-set member guarantees an authority-drift refusal at acceptance ([orchestration-evidence.md](../../../policies/orchestration-evidence.md)). `plan/INDEX.md` is ordinary active context; no status flip or post-capture edit is allowed. Completion is a separate append-only event bound to the accepted run. Also pass `--preflight-receipt "$PREFLIGHT_DIR/role-preflight.json"`; initialization copies and revalidates the receipt against the current routing configuration. Use repo-relative paths with optional `::locator` suffixes. Initialization failure stops the run; preserve the already-in-progress canonical event and report the failed initialization without claiming role work began.

Initialization pins `kickoff-evidence`, `kickoff-tree-id`, `kickoff-command-zero`, `execution-telemetry`, `kickoff-config`, `kickoff.yaml`, the candidate-boundary policy, and their runtime libraries beneath `$RUN_DIR/tools/`. From that point use the pinned `EVIDENCE_TOOL`, `TELEMETRY_TOOL`, `WATCHER_TOOL`, and command-zero tool for every evidence, role, gate, recovery, finalization, summary, and dashboard action.

The root owns sequential, non-overlapping `reconciliation` stages: `orchestration.setup`, `orchestration.planning`, `orchestration.implementation`, `orchestration.acceptance`, and `orchestration.close`. Close one before opening the next and increment a stage's attempt on re-entry. Role, wait, and gate spans may nest or overlap, but aggregation assigns specific work first and counts only the stage's exclusive remainder as orchestration. Never fabricate a missing span.

For a follow-up correction that remains phase work, create a fresh trace and evidence run against the correction brief and current tree. An operator-selected inter-phase correction uses ordinary repository checks and correction bookkeeping without initializing a fictitious phase run; see [recovery.md](recovery.md#follow-up-entry). Runtime state remains outside the repository; only the finalized privacy projection enters `EXECUTION_LOG.jsonl`.

### Step 2: Open the log after authority capture

Verify that the current event still matches the owner/claim captured at initialization. A changed head requires truthful rebind through the existing recovery route, never a stored-hash edit. Construct the complete START body in durable run storage, then use `./bin/multioperator append --root . --writer <operator> --body <body.md> --at <observed-UTC>`. Each append is a fresh immutable entry; no flat-file log is created. See [log-discipline.md](../../../policies/log-discipline.md).

Format:

```
## <YYYY-MM-DD HH:MM> — START
<Phase heading>

Execution trace: <trace-id>
Baseline: <commit id> — <baseline-dependent criteria> <only when such criteria exist>

Planned work:
- <deliverable 1>
- <deliverable 2>
- ...
```

Use the phase's "Deliverables" list from `plan/phases/<id>.md` verbatim (trimmed to the bullet text). If the phase has no Deliverables section, fall back to the phase's Goal paragraph rephrased as bullets. `Execution trace:` is the trace id opened in Step 1. Include the `Baseline:` line only when an acceptance criterion compares against prior state ("unchanged before and after"); record the commit id it compares against per `policies/acceptance-empirical.md` § Baseline-dependent criteria. On re-entering a paused phase, append `START (resumed)` rather than a bare START (`policies/log-discipline.md` § Multi-session phases).

Close `orchestration.setup` successfully and immediately open `orchestration.planning`. Recompute the candidate through `$EVIDENCE_TOOL current-candidate`; never dispatch from a remembered initialization id. START is bookkeeping, but authority integrity is checked independently. For one-shot or an eligible planned continuation, open `orchestration.implementation` instead of the omitted planning stage.
