# Starter Releases

## 1.15.0 — 2026-12-31

Introduces **`strategist`** as a fifth first-class canonical role and universal methodology enhancement for inter-phase oversight, updates Starter's shipped default role pins across all roles to OpenAI and Gemini models only (marking legacy Anthropic selectors supported but deprecated), and codifies generous runaway-only timeouts with no turn limits for strategic work.

The new `strategist` capability (`briefs/strategist-role.md`, `policies/strategist.md`, `.claude/agents/strategist.md`, `.codex/agents/strategist.toml`, `.claude/skills/strategist/SKILL.md`, and `.agents/skills/strategist`) runs automatically in a fresh independent sub-worker both after initial product plan creation (`stamp` with concrete phases and cold `teach`/`learn` retrofits over existing codebases) and after each `kickoff` finishes delivery (`kickoff` `close.md` Step 15) — so operators never need to invoke it manually during setup or phase close — while `/strategist [<prompt>]` (Claude Code / Antigravity) or `$strategist [<prompt>]` (Codex) is primarily used to query or steer repository strategy directly. A top-level `strategist` section in `kickoff.yaml` places `auto_after_kickoff: true` directly beside `model: neon` and `effort: high`, validated and edited via `./bin/kickoff-config show strategist`, `set-strategist`, and `reset strategist`. The strategist stays read-only on product code, audits delivered ground truth and git churn against project intent, scrutinizes the remaining plan for ways to reach the same goals and quality bar with less total effort (detecting multi-phase rewrite churn, parameterization and reuse opportunities, progressive retirement of parallel implementations, and automated fitness-function candidates), routinely evaluates whether currently `ready` phases should run in parallel (applying shared-foundation-first ordering, semantic-vs-textual conflict checks, and isolated git worktrees merged serially by the orchestrator onto the designated working branch) or serially, writes one conflict-free append-only report and time-bound watch list per run under `plan/strategy/`, and validates, gates (`./bin/check all`), commits, and pushes (when an upstream exists) any bounded `plan/` corrections as a separate strategic commit while parking product fixes or major scope/brief changes for the operator. Strategist defaults to generous runaway-only clocks (`hard_timeout_seconds: 3600`, `idle_timeout_seconds: 1200`, no turn limits) and an originating-search budget of `12`.

All shipped defaults and presets in `kickoff.yaml`, `lib/agentic_starter/workflow.py`, `bin/kickoff-config`, `policies/role-models.md`, `.claude/skills/roles/SKILL.md`, `bin/README.md`, `README.md`, and the curated manual now use OpenAI and Gemini models only: Antigravity (`agy`) primary `neon` (`gemini-4-neon`, advised by `gpt-6.3-astra` at `high`), Codex (`codex`) primary `gpt-6.3-astra` (advised by `neon` at `high`), strategist `neon` at `high`, and `quality`/`balanced`/`economy` presets built from `gpt-6.3-astra`, `gpt-6.2-sol`, and `neon`. `workflow.validate` no longer requires legacy harness keys when only OpenAI and Gemini harnesses are configured; legacy Anthropic selectors and harness plumbing remain supported but deprecated for existing configurations.

Minor release: introduces a new first-class canonical role, universal skill, durable `plan/strategy/` report surface, post-kickoff automation with a configuration toggle, and updated OpenAI/Gemini shipped role pins. No recipient is inferred upgraded, no example package is published, and tagging `v1.15.0` is held pending operator authorization.

Transfers:

- **Strategist role, skill, and post-kickoff automation:** `briefs/strategist-role.md`, `policies/strategist.md`, `.claude/agents/strategist.md`, `.codex/agents/strategist.toml`, `.claude/skills/strategist/SKILL.md`, `.agents/skills/strategist`, `plan/strategy/.gitkeep`, updates to `policies/four-canonical-agents.md`, `policies/role-timeouts.md`, `policies/research-authority.md`, `.claude/skills/kickoff/SKILL.md`, `.claude/skills/kickoff/close.md` (Step 15), `.claude/skills/roles/SKILL.md`, `.claude/skills/stamp/SKILL.md`, `.claude/skills/teach/SKILL.md`, `.claude/skills/learn/SKILL.md`, `briefs/agentic-bootstrap.md`, `briefs/methodology.md`, `AGENTS.md`, `bin/README.md`, `README.md`, `manual/src/workflow.md`, `manual/src/skills.md`, and `manual/src/tools.md`. Travel together; preserve recipient-local `strategist` pins, `auto_after_kickoff` choices, and existing `plan/strategy/` reports.
- **OpenAI and Gemini default role pins and strategist config schema:** `kickoff.yaml`, `lib/agentic_starter/workflow.py`, `bin/kickoff-config`, `policies/role-models.md`, and the updated proofs in `tests/test_kickoff_config.py`, `tests/test_research_authority.py`, and `tests/test_methodology_toolchain_contract.py`. Travel together; preserve recipient-local `kickoff.yaml` model pins, comments, and `extensions`, and admit updated proofs through the recipient's own test-governance ledger.

## 1.14.0 — 2026-12-30

Adds an active-by-default local and Tailnet phase tracker projected strictly from `plan/`, introduces `deferred` as a fifth canonical phase lifecycle state with a structural no-waiting-root invariant, and requires parallel or worktree-based phases to integrate back into the designated working branch before phase completion.

The new `./bin/tracker` server is zero-configuration: on first run per checkout it chooses and persists an unoccupied high port under ignored `.kickoff/tracker/config.json`, caches a pinned SHA-256-verified Mermaid 13.0.0 bundle under `.kickoff/tracker/assets/`, defaults `--root` to its owning repository even when invoked from another working directory, and starts a detached background server that refreshes automatically whenever `multioperator` mutates `plan/`. When Tailscale is running, it binds strictly to loopback (`127.0.0.1`) and the host's private Tailscale IP(s) without `tailscale serve`, Funnel, or wildcard (`0.0.0.0`/`::`) listeners. The adaptive light/dark browser view displays short and full project titles, the live checkout path, a five-status interactive legend (`in-progress` blue, `ready` amber, `waiting` red, `deferred` purple, `complete` green), an interactive top-down Mermaid dependency DAG (with Fit, 100%, zoom bounded to `[Fit, 100%]`, scroll/pinch zoom whose clamped wheel events bubble up to scroll the page, drag pan, node-to-row jump, and `localStorage`-persisted **Deferred** and **Complete** switches off by default), and a keyboard-accessible expandable task table with SSE live updates. The public mdBook manual and `README.md` are updated to cover the `1.13.2`–`1.14.0` additions.

`lib/agentic_starter/multioperator.py` adds `deferred` as a first-class lifecycle state in `plan/events/` and structurally refuses any non-deferred phase depending on a `deferred` phase so every root node in the default DAG is always `in-progress` or `ready`. `policies/human-in-the-loop.md`, `policies/phase-status.md`, and `kickoff`'s preflight/close guides now require parallel or side-branch phases to integrate back into the operator's designated working branch (`main`/`master` or an explicitly chosen branch), re-prove the integrated tree, and retire temporary worktrees and branches via nonforced commands before closing `completed`.

Minor release: introduces a new universal capability (phase tracker), extends the canonical phase lifecycle with `deferred`, and strengthens phase-close working-branch integration. No recipient is inferred upgraded, and no example package is published.

Transfers:

- **Local and Tailnet phase tracker:** `bin/tracker`, `lib/agentic_starter/tracker.py`, `lib/agentic_starter/tracker_server.py`, `lib/agentic_starter/tracker_assets/` (`index.html`, `app.css`, `app.js`, `mermaid-pin.json`), `docs/mermaid-13.0.0/LICENSE`, the `docs/README.md` catalog row, `briefs/phase-tracker.md`, the `AGENTS.md` Methodology briefs catalog entry, `bin/README.md`, `bin/setup` best-effort Mermaid cache priming, `bin/kickoff-config` optional `project` and `tracker` validation, `tests/conftest.py` (`AGENTIC_STARTER_TRACKER=off` test isolation), `tests/test_tracker.py`, `tests/test_tracker_server.py`, and `.claude/skills/stamp/SKILL.md`. Travel together; preserve recipient-local `kickoff.yaml` values, comments, and ignored `.kickoff/tracker/` runtime state.
- **Canonical `deferred` phase state and structural DAG invariant:** `lib/agentic_starter/multioperator.py`, `bin/check-catalogs`, `policies/phase-status.md`, `tests/test_multioperator.py`, and `tests/test_methodology_toolchain_contract.py`. Travel together; admit new and modified proofs through the recipient's own test-governance ledger rather than copying Starter's ledgers.
- **Working-branch integration before phase completion:** `policies/human-in-the-loop.md` (`Working-branch integration before phase completion` and aligned `Delivery resource disposition`), `policies/phase-status.md` (`Complete only accepted work`), `.claude/skills/kickoff/preflight.md` (Step 1), and `.claude/skills/kickoff/close.md` (Steps 12 and 14). Travel together.

## 1.13.2 — 2026-12-27

Refines Starter's constitution and `discipline` audit guidance with idiomatic-code, literate-clarity, and verified-code checks. `AGENTS.md` adds the **Literate clarity** architectural invariant (tightening four adjacent invariants within the 20480-byte root budget) so code favors domain vocabulary and idiomatic types first and uses concise prose only for non-obvious rationale, invariants, relationships, and proof arguments. The `discipline` skill adds **Non-idiomatic code** and **Unclear intent** as explicit antipattern lenses alongside YAGNI, DRY, and KISS, and extends **Defensive overengineering** with language-agnostic verified-code entailment, boundary/safety counterexample, and audit-by-default guardrails.

Patch release: refinements to existing constitution and `discipline` audit guidance without a new capability or breaking change. No recipient is inferred upgraded, and no example package is published.

Transfers:

- **Literate clarity in the constitution:** the `Literate clarity` architectural invariant in `AGENTS.md`, adapted within the recipient's own root instruction budget.
- **Discipline skill lens refinements:** `.claude/skills/discipline/SKILL.md` and `.claude/skills/discipline/references/lenses.md` (adding `Non-idiomatic code` and `Unclear intent`, and extending `Defensive overengineering` with verified-code guardrails). Travel together; preserve the recipient's `.agents/skills/discipline` symlink and existing workflow.

## 1.13.1 — 2026-12-21

Clarifies that formal verification is experimental and opt-in. Default setup and checks do not install or run a verifier. The example stays available as optional reading.

Transfers:

- **Experimental verification guidance:** `policies/build-gates.md` and `policies/test-suite-governance.md`; copying the workflow does not adopt a verifier or change a recipient’s checks.

## 1.13.0 — 2026-12-21

Adds the universal `discipline` skill for evidence-led code and test audits, correction plans, and authorized fixes. It keeps proven defects separate from decisions about remedies, records changes to execution order without renumbering tranches, and reports single-finding tranches without duplicating the finding. Bare invocation remains read-only.

Primary workflows can use separately launched Antigravity advice when its actual model, role, posture, and result satisfy the existing contract. An experimental formal verification workflow is available by explicit project opt-in.

Minor release: introduces a new universal skill and formal verification workflow. No recipient is inferred upgraded, and no example package is published.

Transfers:

- **Engineering discipline:** `.claude/skills/discipline/` including all references, the `.agents/skills/discipline` directory symlink, the catalog entry, and the corresponding stamp, learn, teach, bootstrap, and manual guidance. Adoption alone does not authorize an audit or edits.
- **Verification and evidence-based test retirement:** `lib/agentic_starter/verification.py`, `policies/test-suite-governance.md`, `policies/build-gates.md`, `briefs/test-suite-value-governance.md`, verification guides and kickoff resources, the associated test-governance helpers, `tests/test_verification.py`, and `tests/fixtures/verification/`. Preserve recipient-local proof scope, manifest, artifacts, measurements, and witness records.
- **Externally launched Antigravity advice:** the affected kickoff roles and resources, `bin/kickoff-config`, `bin/kickoff-evidence`, `bin/check-receipt`, `lib/agentic_starter/workflow.py`, model and orchestration policies, and their targeted proofs. Preserve exact declared routes and independently observed posture; a synthetic run does not establish a live credential, provider route, or recipient adoption.

## 1.12.0 — 2026-12-17

Prevents unbounded disk growth from test fixtures and retained qualification artifacts, adds fail-closed pruning commands, and carries the reconciled exact model-routing and declared Codex `persistent` effort support.

Throwaway test runs that copied `uv run --script` tools into temporary checkouts previously minted permanent virtualenvs under `$UV_CACHE_DIR/environments-v2/` on every invocation and leaked dead repo-key directories into `~/.local/state/agentic-starter/execution-telemetry/`. `lib/agentic_starter/test_runner.py` and `tests/conftest.py` now confine ephemeral script virtualenvs to a disposable `environments-v2` overlay symlinked to the shared immutable `uv` cache buckets (staying offline and fast, with cleanup on exit) and redirect unset `AGENTIC_STARTER_EXECUTION_TELEMETRY_DIR` to a disposable spool. `./bin/execution-telemetry prune-stale-roots [--apply]` safely removes dead telemetry repo-key directories whose readable traces all point to nonexistent `engine_root` paths, and `./bin/kickoff-evidence prune [--runs-root <dir>] [--keep-recent <N>] [--max-age-days <D>] [--apply]` prunes aged accepted run directories while failing closed to preserve active/unclosed, failed/parked, recent and ancestor-referenced runs. `policies/orchestration-evidence.md` and `policies/build-gates.md` separate durable audit receipts from heavy reproducible trees so package and qualification harnesses prune prior completed sibling runs instead of accumulating unbounded copies. The `teach` and `learn` skills now require a retroactive leak audit and bounded cleanup plan whenever this bundle transfers.

Also includes two workflow fixes: (1) `./bin/kickoff-config show` and `./bin/check` are now harness-agnostic—`workflow.allowed_harnesses` governs only `kickoff` qualification (`preflight` and `init`), so checks and commits never fail because an unconfigured harness ran them; and (2) the exact-selector preflight and declared Codex `persistent` effort fix (with the earlier local-only publication hold lifted by the operator and archived in `user-actions-archived/excellent-angelfish.md`): `bin/kickoff-config`, `policies/role-models.md`, `.claude/skills/kickoff/preflight.md`, `.claude/skills/roles/SKILL.md` and `bin/README.md` carry the confirmed deployment selector through preflight and allow `persistent` effort only for a Codex target that explicitly declares it, leaving shipped defaults unchanged.

Minor release: adds fixture cache/telemetry isolation, fail-closed evidence and telemetry pruning commands, bounded-storage policy rules, retroactive transfer remediation and declared Codex `persistent` effort support; nothing externally consumed breaks.

Transfers:

- **Storage hygiene, fixture isolation and retroactive leak remediation:** `tests/conftest.py`, `lib/agentic_starter/test_runner.py`, `lib/agentic_starter/execution_telemetry.py`, `bin/execution-telemetry`, `bin/kickoff-evidence`, `policies/orchestration-evidence.md`, `policies/build-gates.md`, `.claude/skills/teach/SKILL.md`, `.claude/skills/learn/SKILL.md`, `manual/src/workflow.md`, the matching entries in `bin/README.md`, and the new proofs in `tests/test_test_governance.py`, `tests/test_execution_telemetry.py` and `tests/test_kickoff_evidence.py`. Travel together. A recipient with its own `tests/conftest.py` merges `isolate_fixture_execution_telemetry` and `isolate_fixture_uv_script_cache` alongside `isolate_fixture_git_signing`. Retroactively during transfer, audit the recipient's own test, packaging and qualification scripts for unpruned per-run retention of heavy trees (`build/evidence/`, `.kickoff/`, `.gates/`, external state dirs), update those scripts to prune older completed sibling runs while keeping the latest, and include dry-run-first cleanup (`./bin/kickoff-evidence prune`, `./bin/execution-telemetry prune-stale-roots`, `uv cache prune`, and enumerated stale evidence/cache dirs) in the approved Stage 3 plan. Admit arriving proofs locally; Starter's own proof records never transfer.
- **Confirmed preflight selector, harness-agnostic config checks and declared Codex `persistent` effort:** `bin/kickoff-config`, `policies/role-models.md`, `policies/build-gates.md`, `.claude/skills/kickoff/preflight.md`, `.claude/skills/roles/SKILL.md`, the `kickoff-config` entry in `bin/README.md`, and the regressions in `tests/test_kickoff_config.py`. Travel together; preserve recipient model pins and admit the proofs locally.

## 1.11.1 — 2026-12-13

A passing check on an earlier set of commands could combine with a different check on the current set and let a phase close. Starter now requires one successful result for the prescribed changed-path test on the current product under the active command manifest. If you replace the manifest, rerun the selection. The full handoff gate still follows all tracked close writes.

Primary agents now read a shorter procedure for inline planning, implementation and independent advice. Delegated work keeps its approval steps. Review requirements and evidence defaults are unchanged.

This patch corrects enforcement and instructions for the existing workflow.

Transfers:

- **Implementation acceptance** — carry `bin/kickoff-evidence`, the regression in `tests/test_kickoff_evidence.py`, the build-gates, orchestration-evidence and review-lanes policies, and matching kickoff acceptance and close instructions together.
- **Mode-specific instructions** — carry the kickoff entry and its adjacent resources including `primary.md`, the learn, teach and stamp inventories, cross-harness parity policy, catalog checker, catalog and toolchain contract tests, and corresponding bootstrap and orchestration references together. Reconcile both sets of instructions in one pass. Admit proofs locally and leave Starter's proof records behind.

## 1.11.0 — 2026-12-10

Makes phase qualification independent of which harness runs it. `kickoff-config` now names the invoking harness from that harness's own native marker instead of assuming any non-Claude session is Codex: `CLAUDECODE=1` for Claude Code, `CODEX_THREAD_ID` for Codex and `ANTIGRAVITY_AGENT=1` for Antigravity, with no marker still meaning Codex. Two markers at once refuse as ambiguous rather than letting an inherited marker decide identity, and `kickoff-evidence init` refuses a preflight receipt created by a different invoking harness. Later validation, acceptance and close in another harness are unaffected; only init binds the harness the preflight qualified. A project may opt in an Antigravity primary by listing `agy` in `workflow.allowed_harnesses` and pinning `primary_models.agy`, an eligible primary model (built-in `neon`) and `adviser_models.agy`. Antigravity runs kickoff only as an eligible primary in primary mode, with independent advisers on a directly launched harness; delegated mode and fallback to the Antigravity primary refuse. Its usage windows are recorded as not covered, a collection gap rather than a failed requirement. The default configuration, Claude and Codex behavior and their verifiers are unchanged, and no existing valid configuration is refused. The opt-in route was qualified by a live synthetic Antigravity primary run through preflight, init, independent plan review and code critique, the implementation-candidate gate and accepted close; that run's evidence stays private and is not a recipient claim.

Also includes the already-landed rule that every commit message identifies the phase, PR, bug report or operator directive that put its change in scope, with the root instruction kept within its byte budget.

Minor release: the opt-in Antigravity primary is a new, additive capability; nothing externally consumed breaks.

Transfers:

- **Harness-neutral invoking identity and opt-in Antigravity primary:** `bin/kickoff-config`, `lib/agentic_starter/workflow.py`, `policies/role-models.md`, kickoff `preflight.md` and `close.md`, and the proofs in `tests/test_kickoff_config.py` with the init-marker isolation in `tests/test_kickoff_evidence.py`. Travel together. A recipient admits the arriving proof in its own test-governance ledger with its own red witnesses and plant records; Starter's admission, witness and plant rows never transfer. Enabling an Antigravity primary stays a recipient decision in its own `kickoff.yaml`.
- **Commit-message scope provenance:** `policies/commit-staging.md` and the hard-rule sentence in `AGENTS.md`, adapted within the recipient's own root instruction budget.

## 1.10.4 — 2026-11-30

Makes scope discipline, DRY, YAGNI and KISS binding duties for planning and implementation, including inline primary work. Independent plan reviewers and code critics must sweep the authorized change for concrete scope creep, duplicated solutions, speculative behaviors and unjustified complexity, identifying affected locations and simpler in-scope alternatives. One shared role-policy section owns the rule; canonical role instructions and all dispatch paths require loading it. Existing advisory/delegated authority, review limits, permissions and delivery gates are unchanged. No new approval mechanism, fresh stamp or recipient rollout.

Transfers:

- **Binding scope and simplicity duties:** `policies/four-canonical-agents.md`, all four canonical `.claude/agents/` role bodies and their existing thin wrappers, kickoff resources `dispatch.md`, `planning.md` and `implementation.md`, `manual/src/workflow.md`, and the instruction-delivery contract in `tests/test_methodology_toolchain_contract.py`. Preserve recipient-local proof decisions and receipts; no inherited proof or live model-adherence claim.

## 1.10.3 — 2026-11-30

Repairs phase discovery for new and adopted event-ledger projects. `plan/INDEX.md` links actual phase definitions with titles and context, points to authoritative lifecycle events and the existing status/render commands, and never maintains a competing status table. Migration output includes the converted phase links; an empty retrofit explains how to add and link authorized definitions while retaining narrative plans as history. Starter's own index now links its real definition and removes active pre-migration status/numbering instructions, preserving its dated retirement record. Legacy numeric/status input still uses its existing migration parser. No fresh stamp or recipient rollout is part of this repair. Release qualification also corrects an existing cancellation-test fixture race: it flushes the first chatter before signaling readiness, so cancellation cannot precede the output being tested. The production supervisor, assertions and deadlines are unchanged.

Also includes the already-landed clarification that hosted mdBook publication is required for **an open-source release on public GitHub with an mdBook**, not merely public or source-available code. Non-open-source, nonpublic, non-mdBook and other-host paths retain their existing release model and privacy guards. Existing signed release history is unchanged.

Transfers:

- **Linked event-ledger phase discovery:** `lib/agentic_starter/multioperator.py` with the affected portable proofs in `tests/test_multioperator.py`, `policies/phase-status.md`, `policies/multi-operator-migration.md`, `.claude/skills/stamp/SKILL.md`, `briefs/agentic-bootstrap.md` and the index guidance in `manual/src/repository.md` and `manual/src/workflow.md`. Adapt the recipient's own `plan/INDEX.md` to its actual definitions and context; do not copy Starter's placeholder, status or history. Local proof receipts/ledgers do not transfer as recipient evidence.
- **Cancellation fixture readiness:** the focused fixture ordering in `tests/test_test_governance.py`; normal supervisor behavior and assertions are unchanged. Receiver-local modification proof remains local.
- **Open-source-only documentation scope:** `policies/software-documentation.md`, `.claude/skills/docs/SKILL.md`, `manual/src/documentation.md`, `briefs/open-source-releases.md` and the updated contract in `tests/test_documentation.py`.

## 1.10.2 — 2026-11-30

Completes the public release procedure: a public GitHub project with an mdBook manual publishes its audited generated documentation through an already approved Pages workflow and verifies it anonymously before claiming release completion. The root README and every published package's own README must prominently link to the absolute hosted manual, including the actual README bytes shipped inside downloaded registry artifacts. The recipe preserves repository-subpath links/assets, least-scoped permissions, private-source/secret/preview exclusions and existing non-mdBook/non-GitHub/nonpublic routes. Manual deployment suffices; no continuous-deployment switch, new grant or new deploy engine is required. Starter's root README now prominently links to its hosted manual.

This batch also includes the already delivered repairs to the optional directed-role and preflight routes: delegated roles keep their frozen pins, independent worker/result identities and actual observed posture, and an opt-in externally launched hidden-file challenge produces the existing preflight receipt without pretending a direct CLI was tested. A known broader coder posture requires an explicit task-scoped owner ruling; read-only roles and direct launches remain unchanged. These repairs were qualified with synthetic fixtures, not a claim of live host authentication or recipient adoption. The operator explicitly requested a patch release for this completed batch. No recipient is inferred upgraded, and the isolated example package is not published as a registry package.

Transfers:

- **Public release documentation and shipped package README links:** `policies/software-documentation.md`, `.claude/skills/docs/SKILL.md`, `briefs/open-source-releases.md`, `manual/src/documentation.md`, the generic `manual/github-pages.yml` recipe and its contract in `tests/test_documentation.py`. Adapt the recipient's existing documentation entry point, actual generated output, hosted URL, workflow and every published package README; verify actual registry artifacts with recipient-local evidence. Starter's installed workflow, root README and Starter-only release policy/notes are not copied as recipient identity or authority.
- **Directed delegated role evidence repair:** `bin/kickoff-evidence` with `tests/test_kickoff_evidence.py`, `policies/orchestration-evidence.md` and the kickoff resources `dispatch.md`, `planning.md`, `implementation.md`, `preflight.md`. Preserve recipient routing and actual owner/posture evidence; synthetic fixtures are not native receipts.
- **Optional externally launched preflight repair:** `bin/kickoff-config`, `bin/kickoff-evidence`, `tests/test_kickoff_config.py`, `policies/role-models.md`, kickoff `preflight.md`, `briefs/cross-agent-invocation.md` and the affected `bin/README.md` entries. Existing direct/no-integration use remains supported. Recipient-local raw evidence, proof admissions and witness ledgers never transfer as proof.

## 1.10.1 — 2026-11-30

Fixes `stamp` rejecting empty or seed-only destinations because Finder left `.DS_Store` files. The preflight ignores those files at any depth and still refuses unrelated content. The stamped repository keeps a root Git ignore rule for `.DS_Store` files at every depth.

Transfers:

- **Stamp destination guidance:** `briefs/agentic-bootstrap.md`. The `stamp` skill itself is Starter-only.

## 1.10.0 — 2026-11-21

Removes the elapsed limit on tests. The test supervisor used to end any test command at a deadline declared in the proof manifest, 1800 seconds by default, and the template's own fixtures declared limits of 20 and 5 seconds. On a loaded machine a recipient's nested fixture ran all five of its cases to a pass in a little over 20 seconds and was reported incomplete, with the same status and message a cancellation or a leftover child would have produced. The operator ruled that the methodology should encourage a short wait after a change and must never end a test for taking long. Nothing in the test path now carries a deadline: a command runs until it finishes, and a slow run that finishes keeps its own result. Stopping a run that will not finish belongs to the operator or the enclosing tool, by cancelling it. The supervisor still returns the incomplete status, now with the reason named: the signal that cancelled the run, the signal that ended the command, the command's own exit status when it left a member of its process group running, or a descendant outside the group that still holds the captured output. Captured output is read without a clock, so a child that keeps the output open can no longer hide a leftover process until a deadline. The template's own tests lose their helper timeouts on ordinary tool calls and the timed rendezvous in the parallel fixture; clocks remain only where time is the subject, such as a product's own timeout or a wait for a process to stop after a signal. Role clocks for model invocations, the opt-in mutation survey's budget and the documentation tool's command limit are separate subjects and are unchanged.

The manifest key `hang_timeout_seconds` is retired and validation refuses a manifest that still carries it. A recipient deletes that one line in the same change that takes the new supervisor; its receipts, ledger, recorded timings and judgments are untouched. A recipient that passes `timeout=` to `run_command` in its own code removes the argument.

Transfers:

- **No elapsed limit on tests:** `lib/agentic_starter/test_runner.py`, `lib/agentic_starter/native_suite.py` and `lib/agentic_starter/test_governance.py` with `tests/test_test_governance.py` and `tests/test_toolchain_entrypoints.py`, the fourteen recorded defects in `tests/proof-plants.json` for eleven added and three changed proofs, the retirement of eight proofs, the removal of `hang_timeout_seconds` from `tests/proof-estate.yaml`, `policies/test-suite-governance.md`, `policies/build-gates.md`, the usage text of `bin/test`, the `test-governance` entry in `bin/README.md`, `briefs/test-suite-value-governance.md`, `briefs/methodology.md`, `briefs/agentic-bootstrap.md` and the `stamp`, `teach` and `learn` skills. A recipient admits the arriving proofs in its own ledger and retires the eight that left.
- **Helper timeouts removed from the template's tests:** `tests/test_check_catalogs.py`, `tests/test_check_plan_concreteness.py`, `tests/test_check_plan_delivery.py`, `tests/test_check_receipt.py`, `tests/test_execution_dashboard.py`, `tests/test_execution_telemetry.py`, `tests/test_kickoff_config.py`, `tests/test_kickoff_evidence.py`, `tests/test_kickoff_tree_id.py`, `tests/test_lessons.py`, `tests/test_methodology_toolchain_contract.py`, `tests/test_multioperator.py`, `tests/test_new_name.py`, `tests/test_research_authority.py`, `tests/test_review_verdicts.py`, `tests/test_shell_syntax.py` and `tests/test_treatise.py`. No assertion changed in these, so no proof is re-admitted. A recipient with its own adapted copies removes the same arguments and audits its own tests for helper timeouts on ordinary work.

## 1.9.0 — 2026-11-20

Adds a mechanical check that a release is cut from the only checkout there is. A product release was tagged from a clean checkout while another registered worktree of the same repository held unexamined tracked and untracked changes; nothing looked at it. `./bin/check-release-worktrees` now passes only when the repository has exactly one registered worktree, the checkout being released, and that checkout has no tracked, staged or untracked change. Any other registered worktree fails it, clean or not, as does a locked, prunable, bare, missing or unreadable registration, a record without its identity fields, and a Git command that fails. It only reads, and never removes, prunes or resets anything. The human-judgment policy requires it at the start of release preparation, before the costly gate, and again immediately before each tag or publication; it is deliberately not part of the ordinary full gate, because a linked worktree is legitimate during development. The same policy now prevents the state earlier: a temporary worktree's owner and purpose are recorded when it is created, the coordinator receiving a lane or phase confirms its unique work is delivered or preserved and retires it with nonforced commands at handback, and a dirty or abandoned handoff keeps a named owner and a precise hold instead of being discarded.

Transfers:

- **One clean checkout before a release:** `bin/check-release-worktrees` with `tests/test_check_release_worktrees.py`, its recorded defects in `tests/proof-plants.json`, the `release-worktrees` family in `tests/proof-estate.yaml`, the delivery-resource and release sections of `policies/human-in-the-loop.md`, the `check-release-worktrees` entry in `bin/README.md`, the handback sentence in the kickoff skill's `close.md`, the cleanup section of `manual/src/workflow.md` and the copy list in `.claude/skills/stamp/SKILL.md`. A recipient adds the two runs of the check to its own release procedure; a recipient with registered worktrees resolves each with its owner before its next release, and nothing is removed for it.

## 1.8.0 — 2026-11-20

Removes turn caps from the methodology. No agent invocation carries a turn quota any more: the per-role `claude_max_turns` setting, the `--max-turns` flag the launcher passed to the Claude CLI, the fixed caps on the sign-in and toolchain probes, the procedure for assessing and continuing a review that hit its cap, the `watch --cap-hit-assessment` option and the `rescue` registration reason are all gone, with their tests and documentation. The first-event, idle and hard clocks are unchanged and are now the only per-invocation guards on every venue; the limits on review passes and loop cycles, research budgets and the watcher's local turn count are also unchanged. **A recipient must delete the `claude_max_turns` lines from its own `kickoff.yaml` when it adopts this release, because the validator now refuses the key.** The release also carries four fixes to bookkeeping checks. The full gate runs the catalog and report checks before lint and tests, so a stale tree stops in about a second instead of after the costly lanes. Report regeneration validates the whole archive as it would stand before it writes anything, and never rewrites a handoff. Registering a document the catalog already lists writes nothing and succeeds. And a run refuses to start on a tree that fails the catalog check.

Transfers:

- **Turn caps removed:** `bin/kickoff-config` and `bin/kickoff-evidence` with `tests/test_kickoff_config.py`, `tests/fixtures/kickoff_config_seed.yaml`, the two retired proofs' removal from `tests/proof-plants.json`, `policies/role-timeouts.md`, `policies/role-models.md`, `policies/four-canonical-agents.md`, the kickoff skill's `preflight.md`, `planning.md`, `implementation.md` and `dispatch.md`, `.claude/skills/teach/SKILL.md`, `briefs/cross-agent-invocation.md`, `briefs/deterministic-orchestration.md`, `briefs/eacp-pattern-map.md`, `manual/src/workflow.md` and the `kickoff-config` entry in `bin/README.md`. The recipient removes `claude_max_turns` from its own `kickoff.yaml`, keeps its clock values, and retires the two cap-hit proofs in its own proof records.
- **Catalog and report checks before the costly lanes:** `bin/check` with `tests/test_check.py` and its recorded defects.
- **Regeneration that validates before it writes:** `bin/check-execution-dashboards` with `tests/test_execution_dashboard.py`, its recorded defect and `policies/execution-telemetry.md`.
- **Repeatable catalog registration:** `bin/check-catalogs` with `tests/test_check_catalogs.py`, its recorded defect and `policies/briefs.md`.
- **Catalog check at run start:** `bin/kickoff-evidence` with `tests/test_kickoff_evidence.py`, its recorded defect and `policies/orchestration-evidence.md`.
- **Tool catalog:** the matching entries in `bin/README.md`.
- **Omitted from the 1.7.0 list:** `briefs/open-source-releases.md` and `briefs/transfer-management.md` changed in 1.7.0 and were not named there. A recipient that adopted 1.7.0 from its list takes them with this release.

## 1.7.0 — 2026-11-14

Fixes the template defects that three layout migrations and five upgrades exposed, so that a full transfer into a project on the earlier layout, or one whose product is not Python, no longer depends on a worker inventing workarounds. Two capabilities are new. A project whose deliverable has its own test suite in another language now declares it with one executable, `bin/test-native`; `./bin/test` then runs it as a second lane after pytest, under the same hang supervision and never inside a pytest worker, and records a tree as proven only when both lanes pass. And `./bin/test-governance admit` now records the retirements and family changes a catch-up needs in the same input as the arriving proofs, since neither half is valid alone. The layout converter reports every line it renames, leaves a Markdown sentence that names both constitution files for a person to settle, repoints a link to a retired tool where it used to leave a link to nothing, and reports the proof families it removed. The record tool reads a relative path from the caller's directory, where it used to validate its own repository and blame the constitution. The route check's refusal of a recipient whose adoption is not declared now names the recorded release and the owner's command that lifts it. A timeout proof that recorded the wrong process, and so could not fail on its subject, is corrected. The transfer skill gains the one-cutover rule for a target whose proof records are current, the call-site check for a changed function signature, gate prerequisites assessed before anything is written, the commit form and no-attribution rule for workers, and the rule that a failed gate is reported, not rerun. The documentation policy now requires the README and the manual's first page to open with the problem the package solves.

Transfers:

- **Native suite as a second supervised lane:** `bin/test` and `lib/agentic_starter/native_suite.py` with `tests/test_toolchain_entrypoints.py`, their recorded defects in `tests/proof-plants.json`, `policies/build-gates.md` and the `bin/test` entry in `bin/README.md`. A recipient that built its own equivalent replaces it with the supplied lane and a `bin/test-native` of its own.
- **Catch-up admission with retirements:** `lib/agentic_starter/test_governance.py` with `tests/test_test_governance.py`, its recorded defect, `policies/test-suite-governance.md` and the `test-governance` entry in `bin/README.md`.
- **Converter report and reference handling:** `lib/agentic_starter/multioperator_transition.py` with `tests/test_multioperator.py` and its recorded defect.
- **Relative paths and the undeclared-cutover refusal:** `bin/multioperator` and `lib/agentic_starter/multioperator.py` with `tests/test_multioperator.py` and its recorded defect.
- **Corrected timeout proof:** `tests/test_kickoff_config.py` with its recorded defect.
- **Transfer skill guidance:** `.claude/skills/teach/SKILL.md`.
- **README and manual open with the problem:** `policies/software-documentation.md`.

## 1.6.0 — 2026-11-12

Lets a run truthfully accept a review the owner directed outside the default launcher. A recipient's owner directed, for one task, a reviewer other than the one the run had frozen, started by a launcher other than the watcher. The review was real, but the evidence tool refused to register it, so nothing after registration could be recorded and the phase could not be accepted. The watcher remains the default and nothing new is required to use it. Two commands are new. `kickoff-evidence record-owner-directed-review` records the owner's verified, task-specific direction; it replaces the frozen reviewer for that review's next attempts and changes nothing else. `kickoff-evidence attest-directed-launch` retains what the launcher reported, with every unobserved value recorded as `unknown`. The attempt is still registered, spends its ordinary pass, is timed, bound to the candidate before and after, ingested and dispositioned; a directed review without its attestation is refused, and `status` reports such reviews as attested by the primary rather than witnessed by the tool. No launcher is named or required.

Transfers:

- **Owner-directed review outside the watcher:** `bin/kickoff-evidence` with `tests/test_kickoff_evidence.py`, its recorded defect in `tests/proof-plants.json`, `policies/orchestration-evidence.md`, `.claude/skills/kickoff/dispatch.md` and the `kickoff-evidence` entry in `bin/README.md`.

## 1.5.1 — 2026-11-11

Fixes three faults in the test setup that a batch transfer of 1.5.0 to four recipients exposed, none of them in the methodology's own rules. Throwaway repositories that tests create inherited the machine's commit signing; on a machine that signs every commit, a signing agent asked for many signatures at once refused some, and fixture commits failed intermittently under parallel workers in three recipients. Test repositories now never sign, whatever the machine configures. Stand-in programs that tests expect to answer were given one or two seconds to speak, which a loaded machine could not always meet; they now get a generous clock, and only the proof that a timeout fires keeps a short one. The script-environment preparation from 1.5.0 can now build into a cache the caller names, for a project that gives each test worker a private cache, where the supervisor's own build is never used. `test-governance validate` now says how many proofs await admission instead of listing the first three as if they were all. The `teach` skill gains the rules for a batch of targets and three limits of the ancestry report.

Transfers:

- **Fixture repositories that never sign:** `tests/conftest.py` with `tests/test_test_governance.py` and its recorded defect in `tests/proof-plants.json`. A recipient with its own `tests/conftest.py` merges the function and its one call.
- **Generous clocks for stand-ins that answer:** `tests/test_kickoff_config.py` and `tests/test_kickoff_evidence.py`.
- **Script environments in a named cache:** `lib/agentic_starter/test_runner.py` with `tests/test_test_governance.py` and its recorded defect.
- **Admission count in validation:** `lib/agentic_starter/test_governance.py`.
- **Batch transfers and ancestry limits:** `.claude/skills/teach/SKILL.md` and `policies/build-gates.md`.

## 1.5.0 — 2026-11-10

Closes two faults found in recipients on the day 1.4.0 shipped. First, a launcher refusal before launch could leave a registered review attempt that nothing accounted for: the next attempt number was registered instead of relaunching, and acceptance refused the run much later with no truthful way to record what had happened. The registrar now refuses a later attempt of an operation while an earlier one was never dispatched and names the relaunch, and `kickoff-evidence record-unlaunched-attempt` records the remaining case, a registration that can never be launched. That record is a third truthful state, not a waiver: it binds the exact registration and a refusal record retained in the run, and it is refused, when written and at every validation, if any dispatch row, execution span or advisory claim exists for the attempt. A run pinned to an earlier tool bundle needs `repin-tools` under its owner's custody before it can use it. Second, parallel test workers could race the first build of a script tool's cached dependency environment and fail unrelated proofs; the supervised runner now builds those environments once before starting workers. A minor release: one new command, no behavior removed. No recipient is inferred upgraded.

Transfers:

- **Never-launched attempts and the registrar's relaunch rule:** `bin/kickoff-evidence` with `tests/test_kickoff_evidence.py`, its recorded defects in `tests/proof-plants.json`, `.claude/skills/kickoff/dispatch.md`, `.claude/skills/kickoff/recovery.md`, `policies/orchestration-evidence.md` and the entry in `bin/README.md`.
- **Script environments built before parallel workers:** `lib/agentic_starter/test_runner.py` with `tests/test_test_governance.py`, its recorded defect, and `policies/build-gates.md`.

## 1.4.0 — 2026-11-10

Makes migrating a recipient from the pre-migration layout a repeatable procedure, from what the first such migration through `teach` found. Two commands are new. `multioperator transfer-ancestry` reports, for each shared file that differs, the source revision nearest the recipient's copy, the recipient lines no source revision ever held, and the conflicts a merge on that ancestor leaves; merging against one assumed base had silently dropped content a recipient never received. `multioperator adopt` records an owner's adoption of a conversion that was committed undeclared, which until now had no route: the staged validator refused every manifest change. The teach procedure now says how to merge edited files, routes a legacy recipient to the first post-migration release as a whole before an ordinary upgrade, and warns that the rehearsal's caller inventory understates a cutover. Test governance gains the operator's ruling on when one planted defect may witness several proofs, and twenty-nine verified defects are recorded for proofs a catching-up recipient inherits. This template's own plan index no longer opens with the rehearsal banner. A minor release: new capability, nothing removed. No recipient is inferred upgraded.

Transfers:

- **Transfer ancestry report and adoption declaration:** `lib/agentic_starter/multioperator.py` with `tests/test_multioperator.py`, their recorded defects in `tests/proof-plants.json`, and the `multioperator` entry in `bin/README.md`.
- **Edited-file merging and the legacy-recipient route:** `.claude/skills/teach/SKILL.md` and `policies/multi-operator-migration.md`.
- **Shared-defect limits:** `policies/test-suite-governance.md`.
- **Recorded defects for inherited proofs:** `tests/proof-plants.json`.

## 1.3.2 — 2026-11-10

Fixes an intermittent false failure in the process supervisor that runs tests, gates and witness commands. Under parallel load a command that had finished normally was occasionally reported as `TEST INCOMPLETE` with `owned group cleanup could not signal`, because for a few milliseconds after a command's last process exits the system refuses a probe of its process group, and the supervisor read one refusal as a child still running. It failed full gates in two repositories in one day and reproduced at about four per thousand short commands. The supervisor now probes again within its cleanup grace before deciding; a group that proves gone is a finished command, and one still unprovable at the deadline is reported incomplete as before. A patch release: one fix, no new capability. No recipient is inferred upgraded.

Transfers:

- **Supervisor liveness probe that settles a refusal:** `lib/agentic_starter/test_runner.py` with `tests/test_test_governance.py` and its recorded defect in `tests/proof-plants.json`.

## 1.3.1 — 2026-11-10

Fixes found by the first transfer of 1.3.0 to a recipient, and one rule learned from that recipient. `./bin/test-governance admit` now checks that its result can be recorded before it plants anything, and refuses with nothing witnessed when it cannot; given part of a batch it previously recorded a witness and then refused. It keeps each planted defect in `tests/proof-plants.json`, which travels with the tests, so a recipient admits an arriving proof by replaying the recorded defect and observing the failure itself instead of rediscovering what to plant. The two gate proofs that need a failing policy check now fail the test-timing check every adopter carries, not the template-only anonymization check, so they travel unchanged. A project adopting parallel test execution now qualifies its existing suite by one full parallel run, not a serial baseline, and labels subtests and parametrized cases with plain text. Nothing here adds work to a gate or test run: a defect is planted once, when a proof is admitted or changed. This is a patch release: fixes and one refinement, no new capability. No recipient is inferred upgraded.

Transfers:

- **Admission that refuses before witnessing, and recorded defects:** `lib/agentic_starter/test_governance.py` with `tests/test_test_governance.py` and `tests/proof-plants.json`; `policies/test-suite-governance.md`; the `teach`, `learn` and `stamp` skills.
- **Gate proofs that fail a universal lane:** `tests/test_check.py`. A recipient that hand-adapted these two proofs may keep its adaptation.
- **Parallel adoption qualified through the worker boundary:** `policies/test-suite-governance.md` and the transfer skills.

## 1.3.0 — 2026-11-10

Less paperwork for the same guarantees. A direct methodology change the operator asked for in the current session now needs one log record, its close, which states what was authorized beside what was delivered; a separate scope record before the work remains for transfers, work spanning sessions and agent-initiated work. A new or changed test is admitted with one command, `./bin/test-governance admit`, which plants the described defect, requires the named failure, restores the tree, and records the witness receipt and the admission together; it records nothing for a test it did not see fail. A stale generated dashboard file, the most frequent record-keeping gate failure in sampled recipients, now names its repair, and `./bin/check-execution-dashboards --regenerate` rewrites the archive from tracked inputs. Every new or changed assertion is still observed failing, every close still carries Lessons, and the gate still refuses a stale file. This is a minor release. No recipient is inferred upgraded.

Transfers:

- **Single-record methodology close:** `policies/review-lanes.md`, `policies/log-discipline.md`.
- **One-step proof admission:** `lib/agentic_starter/test_governance.py` and `bin/test-governance` with `tests/test_test_governance.py`; `policies/test-suite-governance.md`.
- **Dashboard regeneration:** `bin/check-execution-dashboards` with `tests/test_execution_dashboard.py`; `policies/execution-telemetry.md` and the kickoff close resource.

## 1.2.0 — 2026-11-10

The full gate no longer re-runs tests whose inputs have not changed. Its test lane compares the tree with the last tree on which every proof family passed, on the same runtime, and runs only the families the changed-path selection maps to what differs: one family for a new log entry, none when nothing a test covers or reads changed, and every test whenever the comparison cannot be trusted. The push receipt still binds the exact whole tree. `./bin/check all --no-reuse` and a bare `./bin/test` always run everything, and an uncached run that fails a family reuse would have skipped reports `TEST REUSE UNSOUND` and discards the record. A deliverable's own test runner can now be declared as proof families of kind `command`, so a Swift, Rust or Node suite takes part in selection and reuse instead of always running in full. Paths the candidate partition classes as bookkeeping are treated as data in selection and no longer widen a run. Language profiles gain a Swift entry and name each runner's parallel switch. A Starter release is now qualified by the uncached gate. This is a minor release: it adds capabilities and changes which tests the gate executes, not what it certifies. No recipient is inferred upgraded.

Transfers:

- **Test reuse against the last proven tree:** `lib/agentic_starter/test_governance.py`, `bin/test-governance`, `bin/test`, `bin/check` with `tests/test_test_governance.py`, `tests/test_toolchain_entrypoints.py`, `tests/test_check.py`; `policies/build-gates.md`, `policies/test-suite-governance.md`. Requires `bin/kickoff-tree-id`, `bin/check-receipt` and `candidate-partition.yaml`, which the receiver already carries.
- **Native-runner proof families:** the `command` kind in the same engine; the receiver declares its own families.
- **Parallel execution by profile and the Swift profile:** `policies/build-gates.md` and the `stamp` skill; the receiver applies its own runner's switch.

## 1.1.0 — 2026-11-10

The build gate can now say everything that is wrong with a tree in one run, and a checkout that does not hold a project's private evidence can pass it. `./bin/check report` runs every lane to the end, names each failed or incomplete lane, and never stores a receipt; `./bin/check all` is unchanged and still stops at the first failure. Every lane now prints its elapsed seconds. Retained acceptance evidence under the ignored `.kickoff/` directory that is absent from a checkout, as on a fresh clone or a second machine, is reported as `EVIDENCE NOT HELD` and no longer refuses the gate; evidence that is present but altered still refuses, and publishing a new completion still requires the bytes. A methodology close must now be an END or PARK record composed with its Lessons, and can no longer be appended under a bare heading. Receivers carry a machine-readable record of the release they have adopted, and the transfer preflight lists the releases a receiver has not recorded. Repeated tool names in the transfer skills' bundle lists were collapsed. This is a minor release: it adds capabilities and relaxes one refusal, with no change to existing commands. No recipient is inferred upgraded.

Transfers:

- **Gate report mode and lane timing:** `bin/check` with `tests/test_check.py`; `policies/build-gates.md`.
- **Evidence not held, methodology close guard, provenance preflight:** `bin/multioperator` and `lib/agentic_starter/multioperator.py` with `tests/test_multioperator.py`; `policies/phase-status.md`, `policies/log-discipline.md`.
- **Receiver provenance record:** `collaboration/methodology-provenance.json`, written by the receiving transfer; `teach`, `learn` and `stamp` skills; `policies/starter-releases.md`.

## 1.0.2 — 2026-11-10

On macOS the command wrappers now mark the ignored runtime-state directory `.kickoff/` as excluded from Dropbox syncing. The shared toolchain helper creates the directory and writes both Dropbox ignore attributes on every `./bin/setup`, `./bin/test` and `./bin/check` run, whether or not the checkout is currently inside a Dropbox folder, and stops if the marking fails. The rule travels with the helper through `stamp` and `teach`, so a project that receives it is marked on its next wrapper run. Dropbox removes an already-synced `.kickoff/` from its server and other devices once it is marked and keeps the local copy. Other platforms and other sync services are unchanged. Released as a patch at the operator's direction; no recipient upgrade is inferred.

## 1.0.1 — 2026-11-10

Corrected the mini-method's copyable setup and delivery instructions to match the full methodology: agents commit and non-force fast-forward-push approved work without separate human approval after applicable checks, explicit staging and custody verification. Delivery uses only an existing authorized upstream and publication scope, verifies the actual remote result, and preserves task-specific holds, hooks, native permission denials and human subjective acceptance. Setup still never creates or changes a remote. This is a patch refinement, with no new capability or inferred recipient upgrade.

## 1.0.0 — 2026-11-07

First named baseline of the continuously evolving agentic-development methodology hub. The signed annotated tag `v1.0.0` identifies the complete qualified source commit after normal delivery; these notes alone do not establish that the tag exists or that any recipient adopted it.

- Unified teach/learn preconditions and recipient outcomes in both directions, with supported existing-product retrofit, preserved narrative history and no fabricated historical acceptance.
- Preferred available supported cross-harness launch and communication capabilities while retaining direct native/watched-CLI fallback and existing authority, permission, custody, budget and evidence controls.
- Shared identical readiness commands within one preflight while keeping different model, effort, access and tool-capability probes separate. Each real role retains its own authority, registration and work.
- Established feature/minor, fix-or-refinement/patch and rare rewrite-or-breaking/major release numbering, exact source provenance and the distinct outside, pre-1.0.0 and verified named-adoption states.

Earlier verified Starter-derived methodology is designated `pre-1.0.0`; never-adopted repositories are `outside`. No older history is retagged and no receiver upgrade is inferred. See the Starter-only [release policy](policies/starter-releases.md).
