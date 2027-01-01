# bin/ — Deterministic script reference

`bin/` is the repo's home for **deterministic executables** — the mechanistic half of the methodology. Per [`policies/mechanistic-vs-intelligence.md`](../policies/mechanistic-vs-intelligence.md), work that is exact, repeatable, and judgment-free lives here as a plain script rather than in an agent: it runs identically every time, costs nothing to invoke, is unit-testable, and behaves the same under every harness (Claude Code, Codex, …).

## Convention

- **Invoke repo-relative:** `./bin/<name>`. Shell entry points resolve their own
  symlink chains before deriving the repository root, then `cd` there where
  needed, so they work from any working directory and through single-hop or
  chained launch symlinks.
- **One concern per script.** A script does one mechanical job and exits with a meaningful status code (0 = clean/done, non-zero = findings/failure).
- **Document every script here** — what it does, when to run it, and its exit/refusal behavior — so this README is the operator-facing index for the directory. Derived projects extend this list as they add their own mechanistic scripts.
- **Reach for `bin/` deliberately.** When a phase needs a repeatable check, a mechanical sweep, a generator, or a reconciler, that is `bin/` work, not agent work. When it needs judgment, it is not. The triage rule is [`policies/mechanistic-vs-intelligence.md`](../policies/mechanistic-vs-intelligence.md).

## Scripts

### `docs` — build, review and publish the curated manual

`./bin/docs setup` uses exact installed mdBook/admonish versions or installs locked tools under `.kickoff/docs-tools`; the compiler pin is explicit and global tools are unchanged. `./bin/docs` builds and opens the local book. `build` and `check` validate curated sources, generated links/anchors/assets and search/print. `serve` opens a foreground loopback preview; `--url` accepts an existing approved Tailnet proxy URL and creates no route. `deploy` requires the clean latest pushed configured release branch and an already approved Pages workflow; `deploy continuous on|off` changes the explicit push switch without removing manual deployment. `verify` probes the live site and private-path exclusions. A refusal exits nonzero; dispatch does not claim deployment completion or live/browser verification. See [software documentation](../policies/software-documentation.md) and [the manual](../manual/src/SUMMARY.md).

### `check-candidate-partition` — validate declared paths

`./bin/check-candidate-partition` validates the live declaration and every tracked path. `./bin/check-candidate-partition --staged` validates indexed declaration bytes against the complete index. Missing, malformed, or incomplete classification exits nonzero; a valid declaration reports its digest and tracked-path count. The declaration format and review boundary are owned by [orchestration evidence](../policies/orchestration-evidence.md). The checker runs in the policy gate and opt-in commit hook; it does not install hooks or mutate Git configuration.

### `setup` — provision the pinned, locked environment

Validates the `uv` prerequisite and the complete Python profile, then
synchronizes the selected interpreter and exact locked dependencies. Before
reporting success it imports the example package and pytest and runs
`ruff --version` inside that environment. It works from any current directory
and refuses a stale or missing lockfile.

```bash
./bin/setup
```

### `test` — full or focused repository tests

With no arguments, runs the deliverable tests and root methodology tests.
Arguments are forwarded to pytest from the repository root, so focused paths
are stable from any caller directory.

```bash
./bin/test
./bin/test tests/test_check.py -q
./bin/test --vital
./bin/test --changed-from HEAD~1
```

```bash
./bin/test --reuse
```

A project whose deliverable has its own suite in another language supplies an executable `bin/test-native`. The full run then runs it as a second supervised lane after pytest and proves the tree only when both pass; `./bin/test native <arguments>` runs it alone. `lib/agentic_starter/native_suite.py` is the supervisor for that lane.

`--reuse` is the lane the full gate uses: it runs the families that changes since the last fully passing tree can affect, everything when that tree or the runtime is unknown, and nothing when no covered or read path changed. A bare `./bin/test` always runs everything and, on a pass, records the tree that later reuse runs compare against.

The governed lanes use the recipient-local `tests/proof-estate.yaml`. Vital
runs every locally admitted fast family; changed runs the union of every family
mapped to the live diff. Invalid governance, an unresolved ref, or an unmapped
code path widens to the full suite; mapped code also selects the families of files that name it. The changed-path selection is the implementation-candidate gate; the handoff gate is the full `bin/check all`.

### `python` — repository-selected Python

Runs Python from the same managed, locked environment as setup and the gates.
Use it for one-off scripts and diagnostics instead of assuming a host
`python3.x` executable. The shared dependency-chain probe runs before the
requested command.

```bash
./bin/python --version
./bin/python -c 'print("hello")'
```

The managed interpreter from `project/.python-version` is the default. To test
one specific interpreter deliberately, set an executable absolute path:

```bash
TOOLCHAIN_PYTHON=/absolute/path/to/python ./bin/check all
```

That override is authoritative. An invalid path, incompatible interpreter, or
failed dependency probe stops the command; no managed or ambient fallback is
tried. Select a base interpreter outside `project/.venv`; an interpreter inside
the environment uv manages is rejected before synchronization can replace it.

### `_python-toolchain` — shared runtime resolver, probe and sync exclusion

Source-only helper used by `setup`, `test`, `check`, and `python`. It validates the Python bundle, resolves the managed default or authoritative override, and runs the real project-and-tool dependency probe with the same selection arguments used by the eventual command. On macOS its initialiser also creates `.kickoff/` and marks it excluded from Dropbox syncing on every run, whether or not the checkout is inside a Dropbox folder; a failed marking stops the entry point ([build gates](../policies/build-gates.md#runtime-state-stays-out-of-file-syncing)). It is part of the atomic toolchain contract and is not invoked directly.

### `check` — authoritative repository build gate

The single authoritative entry point for automated repository checks. It resolves the repo root from its own location, validates the complete toolchain bundle, probes the selected locked environment, then runs the selected named mode with the identical runtime selection. Its `test` mode delegates to `bin/test`. `all` validates immutable logs, execution reports and catalogs before expensive work, then runs lint, format verification, tests, and deterministic policy checks in order; the policy lane repeats those three checks on the final tree. Child failures retain their exact status and emit a terminal `CHECK <name> FAIL`; success ends with `CHECK ALL PASS`. The test lane of `all` runs through `bin/test --reuse`, so proofs whose inputs are unchanged since the last fully passing tree are not repeated; `all --no-reuse` runs every test. `report` runs every lane to the end for diagnosis, names each failed or incomplete lane in a final `CHECK REPORT` line, and never stores a receipt. Each lane's terminal line carries its elapsed seconds. Every `all` run also captures a complete durable log and terminal run metadata under `.kickoff/check-all/`; success stores a receipt bound to the exact candidate, environment fingerprint, and log digest.

```bash
./bin/check
```

```bash
./bin/check test
```

```bash
./bin/check vital
./bin/check changed HEAD~1
```

Universal contract: [`policies/build-gates.md`](../policies/build-gates.md).
`stamp`, `learn`, and `teach` preserve the atomic interface while adapting its
implementation to the destination's language, runtime policy, metadata, and
lockfile. Behavioral coverage lives in
`tests/test_toolchain_entrypoints.py`, `tests/test_check.py`, and
`tests/test_check_receipt.py`.

### `test-governance` — test value, authoring witnesses, and safe selection

Inventories families, expanded leaves, gates and hooks; validates preserved baseline/ledger replay, explicit pending review, witness references and direct risks; reports diagnostic runtime without thresholds or automatic reruns; records authoring observations; and selects vital/changed feedback. `lib/agentic_starter/test_runner.py` supplies the Python profile's separately qualified process-group supervision, which sets no elapsed limit. A cancelled run, or one that leaves work behind, is incomplete evidence with its reason named, never a pass or a red witness. Runtime startup remains outside this guard. The supervisor puts tests in their own session and forwards TERM, INT and HUP; killing the supervisor with SIGKILL can orphan that group. Enclosing tools must allow cleanup or track both owned groups. Deliberately detached descendants need separate cleanup.

`admit --input-json <file>` is the one-step form for a new or changed proof: it plants the described defect as an exact text replacement, requires the named failure, restores the tree, and records the witness receipt and the admission or modification row together. It refuses before planting anything when the result could not be recorded, so give it every unadmitted proof in one input, with `retirements` for any proofs the same change removes and `families` for any family definition it changes, and it keeps each planted defect in `tests/proof-plants.json` so a proof can later be admitted elsewhere without restating it. It also provides `select --reuse` and the `reuse begin` and `reuse finish` commands that `bin/test` uses to record the last fully passing tree; do not run those by hand.

For [verification claims](../policies/test-suite-governance.md#verification-claims), declare the binding in the working estate before admission. `validate` and `reassess` report the measured profile and replacement chains. `compare --input-json FILE` compares supplied member evidence against a local target snapshot. Inspect each row for drift, pending work, due exceptions and unknowns. A comparison never installs tools or changes the member. `author` can record a `reassess` decision for a previously consolidated scenario. The supervised native lane checks fresh results and retains candidate-bound receipts under ignored `.kickoff/verification/`. See `tests/test_verification.py` and `tests/fixtures/verification/` for the disposable example.

`witness begin` runs the named command and requires it to pass, then journals the
named files. Plant the defect in those files, and `witness finish` requires the
same command to fail with the `--expect` text and the declared `--failure-exit` (default 1; completed failure codes 1–123), restores and verifies the original
bytes, and appends the receipt. When `tests/proof-estate.yaml` declares
`witness_failure_lines`, the `--expect` text must appear on a line matching that
pattern, so an echoed assertion message cannot stand in for the failure itself; this
template declares pytest's `E ` lines, and an `--expect` of `AssertionError: <message>`
names the failure precisely. `witness abort` restores an interrupted run.
`validate` refuses while a witness is pending.

```bash
./bin/test-governance inventory
./bin/test-governance validate
./bin/test-governance select --tier vital --format lines
./bin/test-governance select --changed-from HEAD~1 --format lines
./bin/test-governance report
./bin/test-governance witness begin --proof <proof-id> --defect "<what is planted>" --expect "<text of the failure>" --command "./bin/test <selector> -q" -- <path>
./bin/test-governance witness finish
./bin/test-governance witness abort
./bin/test-governance reassess
```

Universal contract:
[`policies/test-suite-governance.md`](../policies/test-suite-governance.md).
Behavioral coverage lives in `tests/test_test_governance.py` and
`tests/test_pre_commit.py`; the manifest and reports are recipient-local state.

Post-reset evolution is replayed from the append-only audit ledger. A
`proof_admission` adds one proof with its evidence and needs a witness receipt, a
`proof_repair` records a historical correction, a `proof_modification` links numbered witness receipts (semantic freshness requires review) for a changed test, and a `proof_retirement` removes one
currently active proof. There is no count budget.

### `mutate` — mutation survey of the proofs

Plants generated faults in a disposable copy of the candidate tree, runs the
proofs that guard each file, and prints one JSON document: `state`, the tool,
the scope, the counts, and each surviving fault's path, line and change. The
live tree is never mutated. It is not a gate and has no score to reach. It is
opt-in: nothing runs it by default, and the `mutate` skill is how an operator
asks for one.

`state` is `measured`, `partial` when the declared budget ran out, or
`unmeasured` when the manifest's `mutation` block declares no tool. Failing
tests or a failing tool exit non-zero. This repository's tool is cosmic-ray,
a locked development dependency.

```bash
./bin/mutate --changed-from '@{upstream}'
./bin/mutate --all --path 'lib/agentic_starter/*.py' --budget-seconds 3600
```

Universal contract:
[`policies/build-gates.md`](../policies/build-gates.md) § Language profiles;
use: [`policies/test-suite-governance.md`](../policies/test-suite-governance.md)
§ Mutation survey. Behavioral coverage lives in `tests/test_mutation.py`.

### `kickoff-command-zero` — cheap ordered acceptance preflight

Validates the active immutable command manifest, real-read venue receipt, and
stage topology; runs every manifest-declared selector dry-run; then checks
format and log policy. It stops on the first failure.

```bash
./bin/kickoff-command-zero --run-dir "$RUN_DIR"
```


uncommitted block only by unique content digest. `normalize-final-newline` is
closed to the three admitted bookkeeping files.

```bash
./bin/normalize-final-newline --path plan/INDEX.md --check
```

### `check-receipt` — durable full-gate record and exact reuse

Internal manager used by `bin/check all` and the pre-push hook. It identifies
the complete candidate through `kickoff-tree-id`, records running and terminal
metadata plus the full gate log, and writes a reusable success receipt only
after the candidate, environment, and durable artifacts verify. Its environment
descriptor comes through `bin/python`, so the implementation, actual version,
resolved executable and base-executable identities and digests, platform, and
uv version describe the runtime that ran the gate rather than the standalone
receipt helper. Candidate and environment identities remain separate; no venv
or external runtime tree is added to the candidate hash. Pre-push reuse
additionally requires a clean tree and every non-deleted pushed ref to equal
`HEAD`; any miss, malformed record, descriptor failure, corruption, or query
failure runs the full gate. It is normally not invoked directly.

Universal contract: [`policies/build-gates.md`](../policies/build-gates.md).
Behavioral coverage lives in `tests/test_check_receipt.py`.

### `install-hooks` — opt in to tracked Git hooks

Configures only the current checkout's `core.hooksPath` to `.githooks`. The
pre-commit hook runs the fast structural checks (harness parity, toolchain callers,
the staged log, the staged candidate partition and proof-estate validation); the
pre-push hook reuses a verified exact full-gate receipt or runs
`./bin/check all` on any miss. Installation is explicit and idempotent.
A different existing hooks path is preserved and reported; only `--force`
replaces it. `--dry-run` reports the proposed change without writing Git
configuration.

```bash
./bin/install-hooks --dry-run
```

```bash
./bin/install-hooks
```

Universal contract: [`policies/build-gates.md`](../policies/build-gates.md).
Behavioral coverage lives in `tests/test_install_hooks.py`.

### `check-hooks-installed` — opt-in-aware hook-liveness witness

`core.hooksPath` is local Git configuration that does not survive a clone and
can be silently repointed, disabling the tracked hooks with no error anywhere.
This witness makes that state visible: an unset path passes as the healthy
not-opted-in state (with a pointer to `./bin/install-hooks`), a set-but-wrong
path fails as silent disablement, and `.githooks/pre-commit` / `pre-push`
must exist and stay executable regardless of opt-in. Runs inside the `check`
policy lane.

```bash
./bin/check-hooks-installed
```

Behavioral coverage lives in `tests/test_check_hooks_installed.py`.

### `check-release-worktrees` — one clean checkout before a release

A release is cut from one checkout, and work left in another registered worktree of the same repository cannot be seen from it. This check passes only when the repository has exactly one registered worktree, the checkout being released, and that checkout has no tracked, staged or untracked change. Any other registered worktree fails it, clean or not; so does a locked, prunable, bare, missing or unreadable registration, a record without its commit and branch-or-detached fields, and a listing that changes while it is read. It reads `git worktree list --porcelain -z` and `git status --porcelain=v1 -z --untracked-files=all`, so a path containing spaces or newlines is read exactly. It only reads: it never removes, prunes, moves, resets or unlocks anything. Exit 0 is a pass, 1 a refusal naming each worktree and its observed state, and 2 a Git failure, which is never read as clean.

```bash
./bin/check-release-worktrees
```

Run it at the start of release preparation and again immediately before each tag or publication, per [`policies/human-in-the-loop.md`](../policies/human-in-the-loop.md#before-a-tag-or-publication-one-clean-checkout). It is not part of `./bin/check all`. Behavioral coverage lives in `tests/test_check_release_worktrees.py`.

### `kickoff-config` — human-editable `kickoff` configuration and enforcement

Validates and safely edits repo-root `kickoff.yaml`, whose `workflow`, `strategist`, `role_models`, `role_timeouts`, `research_budgets`, and `run_budgets` sections hold authority routing, strategist settings (`auto_after_kickoff`, `model`, `effort`), separate model/effort fields, execution budgets, per-role originating-search budgets, and the per-phase self-resume budget. Round-trip YAML handling preserves human comments and extension data. The manager also owns fail-closed real-read venue preflight and its config-bound receipt, generated cross-harness commands, strict review-output schemas, immutable role-attempt registration, progress-aware supervision, fresh-artifact enforcement, exact execution spans, and evidence-based timeout recommendations. A Python script run via `uv` with PEP 723 `ruamel.yaml`. Governed by [`policies/role-models.md`](../policies/role-models.md), [`policies/strategist.md`](../policies/strategist.md), [`policies/role-timeouts.md`](../policies/role-timeouts.md), [`policies/research-authority.md`](../policies/research-authority.md), [`policies/execution-telemetry.md`](../policies/execution-telemetry.md), and [`policies/fail-closed-resume.md`](../policies/fail-closed-resume.md).

```bash
./bin/kickoff-config show
```

```bash
./bin/kickoff-config show strategist
```

```bash
./bin/kickoff-config set-strategist auto_after_kickoff=false
```

```bash
./bin/kickoff-config set-models codex coder.model=gpt-6.2-sol coder.effort=high
```

```bash
./bin/kickoff-config apply-preset balanced
./bin/kickoff-config apply-preset quality --review cross-vendor
./bin/kickoff-config reset models
```

Presets update the OpenAI/Gemini role pins (`gpt-6.3-astra`, `gpt-6.2-sol`, and `neon` for cross-vendor Codex advice) while preserving the base layer, comments and other sections; omitted review mode is same-harness. Shipped defaults use auto mode with OpenAI and Gemini models (`agy: neon`, `codex: gpt-6.3-astra`) and cross-vendor advice, plus `strategist` (`auto_after_kickoff: true`, `model: neon`, `effort: high`). Legacy Anthropic selectors remain supported but deprecated. The [role policy](../policies/role-models.md#authority-providers-and-graceful-fallback) owns the matrix. These editing operations make no model call, so an unavailable model can be replaced before retrying fail-closed preflight.

Watcher diagnostics distinguish requested `model`/`effort` from optional `harness_version`, `observed_model`, `observed_effort`, and `observation_errors`. Missing observations render as `unreported`; provider aliases and auxiliary usage maps are not evidence of a changed request. See [reporting semantics](../policies/role-models.md#end-block-reporting).

```bash
./bin/kickoff-config show budgets
```

```bash
./bin/kickoff-config set-budgets self_resume=3
```

```bash
./bin/kickoff-config preflight --primary-model "${PRIMARY_SELECTOR:?}" --receipt "$RUN_DIR/role-preflight.json"
```

```bash
./bin/kickoff-config verify-preflight-receipt --receipt "$RUN_DIR/role-preflight.json"
```

Set `PRIMARY_SELECTOR` to the [confirmed session selector](../policies/role-models.md#selecting-an-exact-session-model) before preflight. An authorized optional host can instead use `prepare-external-preflight --primary-model "${PRIMARY_SELECTOR:?}" --directory <path> --coordinator <JSON-address> --launcher <label> --scope <task>`, then `collect-external-preflight --directory <path> --observations <file> --receipt <path>` with actual correlated native observations. Follow [externally launched preflight](../policies/role-models.md#opt-in-externally-launched-preflight) for supported observations, the one-time hidden-file challenge, coder proof and scoped posture evidence. The normal direct route remains independent of any integration; init uses the same verifier with its additional `--for-init` checkout check.

```bash
./bin/kickoff-config render-command --role reviewer --venue codex --model sol --effort high --prompt-file /absolute/run/reviewer.prompt --required-output-file /absolute/run/reviewer.result
```

```bash
./bin/kickoff-config recommend-timeouts
```

Behavioral coverage lives in `tests/test_kickoff_config.py`; `./bin/check all`
lints and format-checks the manager and runs its tests alongside the canonical
gate/hook tests and isolated example package tests.

The watcher records child-process status, fresh artifact status, and terminal
event-stream completeness independently. Ordinary success requires all three.
Exit 66 preserves a fresh artifact from a successful child whose stream was
incomplete so `kickoff` can explicitly validate its role shape, evidence, and
candidate before accepting it; exit 65 remains an unrecoverable protocol
failure.

Universal: `stamp` and `teach` carry the manager, policies, tests, and seed config. Target values, comments, `extensions` data, and raw `.kickoff/` telemetry stay target-owned.

### `kickoff-tree-id` — complete review candidate identity

Hashes the complete reviewable Git working tree: tracked content whether
staged or unstaged, deletions, normalized executable modes, symlink targets,
and nonignored untracked files. Ignored runtime state is excluded, and staging
alone does not change the identity. With `--json`, emits the ordered
path/mode/content-hash manifest without source contents. Escaping symlinks and
unsupported entry types fail closed. A clean submodule contributes its checked
out commit; a dirty submodule fails closed because one superproject hash
cannot safely summarize its unresolved candidate.

```bash
./bin/kickoff-tree-id
```

```bash
./bin/kickoff-tree-id --json
```

Governed by
[`policies/orchestration-evidence.md`](../policies/orchestration-evidence.md);
behavioral coverage lives in `tests/test_kickoff_tree_id.py`.

### `kickoff-evidence` — run-scoped review and gate evidence

`kickoff-evidence verify-completion --repository <root> --record <durable-json>` reads back scope-owned delivery resource dispositions without executing cleanup. See [delivery resource disposition](../policies/human-in-the-loop.md#delivery-resource-disposition) for the record contract and authority boundaries.

Initializes and validates the authority, change, finding, packet, role-attempt,
trace-binding, candidate-lineage, timing-summary, and gate records for one
`kickoff` run. It extracts exact JSON evidence blocks from role artifacts,
enforces stable finding identity and state transitions, detects authority/risk
rebases, compiles deterministic revision packets, and rejects stale or
unjoined evidence. `ingest-findings` requires `--review-span-id` (convergence
metrics attach to the review pass's own intelligence span, and a finalized
trace cannot be repaired retroactively); a non-review ingest passes
`--no-review-span '<reason>'`, which records the owned omission in the run's
`review-metrics-omitted.jsonl`. `run-gate` checks artifact-path preconditions
before the gated command runs and records an artifact absent afterward with no
digest plus a loud warning rather than stranding the closed gate span. Run
`--help` or a subcommand's `--help` for the full schema-driven interface.
`validate --level integrity` proves only the facts actually recorded;
`validate --level acceptance` adds every required success event. `status`
reports missing acceptance roles and allowed next actions. `close` materializes
one idempotent accepted, parked, or failed terminal record and appends its exact
log block once; parked and failed closes require a validated failure signature.

`run-gate` prints the immutable execution hash with diagnostics explicitly unreviewed. Inspect the complete command output, then use `review-gate --gate <hash> --warning-count <observed-count> --summary <assessment>` with the same run directory. Diagnostic observations live in `gate-reviews.jsonl`; corrections require the prior review hash through `--supersedes` and do not create new execution rows. Acceptance refuses any managed execution without a valid diagnostic review. Imported nonfinal evidence continues to carry an already observed count through `record-gate`.

`prune [--runs-root <dir>] [--keep-recent <N>] [--max-age-days <D>] [--apply]` identifies or removes aged accepted run directories under `.kickoff/runs` (dry-run by default), failing closed to preserve active/unclosed runs, failed/parked runs, runs referenced in `ancestor_acceptance` by any kept run, the newest `--keep-recent` accepted runs (default 5), and runs modified within `--max-age-days` (default 14).

```bash
./bin/kickoff-evidence --help
```

```bash
./bin/kickoff-evidence validate --run-dir /absolute/run/directory --level acceptance
```

Governed by
[`policies/orchestration-evidence.md`](../policies/orchestration-evidence.md);
behavioral coverage lives in `tests/test_kickoff_evidence.py`.

### `execution-telemetry` — exact shared execution trace

Records append-only stage, role, wait, tool, and gate spans in one trace;
records phase-level operator-input parks in a separate append-only ledger;
reconciles interrupted spools; computes union-based makespan, concurrency, and
park totals; and projects a privacy-safe phase handoff. Same-boot parks are
monotonic and exact, cross-boot parks are visibly non-exact, and any open park
fails close. The handoff is the only input to the committed HTML report.

```bash
./bin/execution-telemetry --help
```

`prune-stale-roots [--apply]` scans the execution-telemetry state root (dry-run by default) and removes only repo-key directories whose readable traces all point to nonexistent `engine_root` paths, preserving live repositories and unreadable/ambiguous directories.

Governed by
[`policies/execution-telemetry.md`](../policies/execution-telemetry.md);
behavioral coverage lives in `tests/test_execution_telemetry.py`.

### `check-execution-dashboards` — validate committed reports

Regenerates and validates every committed phase report and its aggregate index,
rejecting stale output, unsafe paths, network dependencies, and unsanitized
runtime data. An empty archive is valid before the first completed phase.

```bash
./bin/check-execution-dashboards
```

```bash
./bin/check-execution-dashboards --regenerate
```

`--regenerate` rewrites any tracked report file that differs from its regeneration, from tracked inputs only. It renders every existing report from that report's own accepted trace, handoff and park observations, applies every check to the result, and writes only after the whole archive has validated; a failure leaves every file as it was. It never selects a different accepted trace, never rewrites a handoff and never touches the trace ledger. Run it when a later trace for a phase, such as a cancelled or failed attempt, has changed a report that was already rendered. The plain form never writes.

### `tracker` — local and Tailnet phase tracker

Serves a read-only, adaptive light/dark browser dashboard projected strictly from `plan/` (`plan/phases/` and `plan/events/`). On first run for a checkout, chooses and persists an unoccupied high port (`49152–65535`) under ignored `.kickoff/tracker/config.json`, caches a pinned SHA-256-verified Mermaid.js bundle under `.kickoff/tracker/assets/`, and starts a detached per-project background server. When Tailscale is running, binds directly to `127.0.0.1` and the host's private Tailscale IP(s) (never `0.0.0.0`, never `tailscale serve` or Funnel) and advertises the Tailnet URL alongside loopback. `multioperator` mutations (`add`, `order`, `event`, `render`) automatically refresh the snapshot and notify or start the server unless `tracker.mode: disabled` or `AGENTIC_STARTER_TRACKER=off` is set.

```bash
./bin/tracker start
```

```bash
./bin/tracker status
```

```bash
./bin/tracker stop
```

```bash
./bin/tracker open
```

```bash
./bin/tracker rebind
```

```bash
./bin/tracker setup-assets
```

Governed by [`policies/phase-status.md`](../policies/phase-status.md) and [`briefs/phase-tracker.md`](../briefs/phase-tracker.md); behavioral coverage lives in `tests/test_tracker.py` and `tests/test_tracker_server.py`.

### `serve-execution-dashboard` — local report server

Serves `reports/execution/` on loopback for browser review. `kickoff` uses its
`--open` mode as the final end-of-phase handoff after the report has passed
validation.

```bash
./bin/serve-execution-dashboard --open
```

### `lessons` — lessons-ledger validation and queries

Validates every file in `lessons/` and `lessons-archived/` against the ledger
schema (closed key set, enums, slug uniqueness across both directories,
well-formed occurrences) and answers the two mechanical queries the harvest
and sweep loops need: filtered listings and graduation-ready candidates
(three or more occurrences, still open). Queries fail closed on an invalid
ledger. Filing, occurrence-appending, and graduation remain judgment work
outside this tool.

```bash
./bin/lessons validate
```

```bash
./bin/lessons list --scope methodology --status candidate
```

```bash
./bin/lessons candidates
```

Open lessons with no new occurrence in sixty days, proposed at the next sweep for closing as not recurring:

```bash
./bin/lessons aged
```

Governed by [`policies/lessons.md`](../policies/lessons.md); behavioral
coverage lives in `tests/test_lessons.py`.

### `treatise` — editorial-record validation

Validates every brief whose frontmatter carries a `treatise:` mapping: the
required keys, the field shapes, and ISO dates on directives, renderings, and
external facts. A leftover `briefs/<name>.yaml` sidecar beside its brief fails,
because the record has one home. The checks are about shape; the history of the
`directives` log lives in version control.

```
./bin/treatise validate
```

```
./bin/treatise show
```

`validate` is the default subcommand. Exit 0 when every treatise validates, 1 on
a violation, 2 when `briefs/` cannot be read.

Governed by [`policies/treatise.md`](../policies/treatise.md); behavioral
coverage in `tests/test_treatise.py`.

### `check-harness-parity` — canonical/mirror consistency

Verifies the top-level instruction symlink, skill-directory symlinks, and thin
Codex agent pointers against their canonical Claude definitions.

```bash
./bin/check-harness-parity
```

### `check-toolchain-callers` — repository runtime boundary

Inventories active scripts, hooks, workflows, and instructions and rejects
raw dependency-bearing runtime or test commands that bypass repository-owned
entry points.

```bash
./bin/check-toolchain-callers
```

### `check-catalogs` — document and phase-ledger fitness functions

Verifies the durable-document catalogs stay closed under sync: every
`policies/*.md` and `briefs/*.md` file is indexed in `AGENTS.md` and every
indexed entry resolves to a file (no orphans either way). It also validates
current-candidate repository-internal Markdown links — both tracked and
nonignored untracked files, path *and* the
`#fragment`, resolved against the target document's own headings, so a link
cannot be green and dead at once; a fragment into a non-Markdown target has no
derivable anchor set and is skipped rather than guessed at. It enforces the
one-way citation direction from
[`policies/briefs-and-policies.md`](../policies/briefs-and-policies.md): a file
under `briefs/` may not link into `policies/` or `plan/`, because the thinking
predates the rule derived from it. It enforces the `docs/` contract from
[`policies/docs.md`](../policies/docs.md): whenever `docs/` holds anything
beyond its README, `docs/README.md` must exist and link every top-level entry,
and no file under `docs/` other than that catalog may link outside `docs/`,
because pinned third-party material never references the project. And it
validates the complete phase lifecycle:
each phase-table row has one recognized status, at most one row is `⬅️`, idle
incomplete work has exactly one next row, and active or complete work may have
none. Link scanning exempts fenced code blocks *and* inline code spans — a
link quoted inside backticks is a quoted edit target, not a live link. It also
enforces [`policies/phase-status.md`](../policies/phase-status.md) over
per-phase files: a `status:` frontmatter field or a `Status: ✅`-shaped
declaration line in any `plan/phase-*.md` fails; narrative emoji mentions in
prose stay fine. A `depends_on` or `informs` value that is not a phase id, a
file path above all, fails with the id to write, since the ordering check
could not read it. `--closing-phase <id>` additionally refuses a completed
child that neither completes its parent nor leaves that parent in progress
with another drafted incomplete direct child.

```bash
./bin/check-catalogs
```

Behavioral coverage lives in `tests/test_check_catalogs.py`.

### `check-plan-concreteness` — mechanical pre-review of a plan artifact

Runs between plan capture and plan review inside `kickoff` (Step 3), over the
planner's artifact rather than the repository, so the reviewer's round is not
spent on what a script can refuse. It fails closed on the four defect shapes
that a month of plan-review rejections across three projects showed to be the
most frequent and the most mechanical: a backticked identifier that occurs
nowhere in the tree and is not declared in the plan's `## Definitions Read`
table (a name the planner never read — `Mode.FAST` for a member that
is `FAST_PATH`); a `Definitions Read` row whose file or line does not
define what it claims; a cited path that does not exist and is not a declared
new file; a command that cannot run as written — absent repository script,
a `--flag` no argparse definition in that script spells, a `<placeholder>`
token, or a 64-hex candidate id pinned before the implementation that will
change it; and a lookup deferred to the coder (`or equivalent`, `TBD`, "verify
before coding"). Shell pass-through wrappers such as `bin/test` are not
flag-checked, since their arguments reach another program. Exit 0 prints
`PLAN CONCRETENESS PASS`; exit 1 prints one `ERROR\t<check>\t<line>\t<message>`
row per refusal; exit 2 is a usage or I/O error. The plan may live anywhere;
`--root` names the repository it describes. Revision runs repeat
`--prior-plan <artifact>` in chronological order; the checker stops a plan
over 600 lines, growth greater than one third in one round, or the second
growth event in the artifact history.

```bash
./bin/check-plan-concreteness --plan /absolute/path/to/plan.md --root .
```

Behavioral coverage lives in `tests/test_check_plan_concreteness.py`.

### `check-plan-delivery` — did the tree receive what the plan named

Mechanistic post-implementation check `kickoff` runs after `capture-change`
and before the code critic is dispatched (Step 5). About one code finding in
seven over a month was the critic discovering an item the approved plan named
and the coder never wrote; a script reads the plan's own inventory against the
tree instead. Every `### New Files` path must exist; every `### Deleted
Files` path must be gone (`deleted-file-present` otherwise); every identifier the
plan's `## Definitions Read` table declares `introduced` must occur in the
tree; every backticked `test_*` node and `path::member` cited under Testing
Strategy, Build Gate Sequence, or Acceptance must exist. An item that is
missing but named under the coder report's `### Notes` or `### Files to
Delete` (`--deviations <report>`) is reported as `DEVIATION` rather than
`ERROR`, so a declared narrowing reaches the critic without failing the
check. Shares its parser with `check-plan-concreteness` through
`lib/agentic_starter/plan_artifact.py`, so the two cannot disagree about what
a plan says. Exit 0 prints `PLAN DELIVERY PASS`; exit 1 prints one
`ERROR\t<check>\t<line>\t<message>` row per missing item; exit 2 is a
usage or I/O error.

```bash
./bin/check-plan-delivery --plan /absolute/path/to/approved-plan.md --root . --deviations /absolute/path/to/coder-report.md
```

Behavioral coverage lives in `tests/test_check_plan_delivery.py`.

### `review-verdicts` — harvest review verdicts from harness traces

The mechanistic half of the `sweep-planning` skill. Walks the machine's Claude
Code (`~/.claude/projects/`) and Codex (`~/.codex/sessions/`) session
transcripts for the last `--since-days` (default 31), extracts every
`## Verdict: APPROVED|REVISE` block with the `## Finding Evidence` batch that
precedes it, drops the template echoes that outnumber real verdicts (a header
inside a quoted persona file, a grep hit, a line-numbered read), and
deduplicates cross-harness copies of one review by normalized text. Prints
verdicts by project, harness, kind, and week; findings by severity,
classification, and state; and the **re-aimed ids** — finding ids that carried
more than one distinct evidence text while they stayed actionable, each of
which is a review round the ledger cannot explain. `--kind plan|code|all`
selects the review loop, `--project <basename>` (repeatable) narrows to one
repository, `--json <path>` writes the complete dataset for the skill's
judgment half; verdicts with no finding ids (pre-evidence-plane narratives)
are reported as unclassified and carried in the JSON. Reads the trace roots
only; never writes under `~/.claude` or `~/.codex`. Exit 2 when neither root
exists.

```bash
./bin/review-verdicts --since-days 31 --kind plan --json "$SCRATCH/verdicts.json"
```

Behavioral coverage lives in `tests/test_review_verdicts.py`.

### `check-shell-syntax` — shell-script parse gate

Runs `bash -n` over every shell script (selected by shebang) under `bin/` and
`.githooks/`, so a parse error in a gate or hook script is caught by the gate
rather than surfacing the next time that script runs — possibly inside the
failure path it guards. Exit 0 clean; exit 1 with one `ERROR:` line per
failing file. Part of `./bin/check policy` as `policy-shell-syntax`.

```bash
./bin/check-shell-syntax
```

Behavioral coverage lives in `tests/test_shell_syntax.py`.

### `new-name` — ledger slug generator

Prints one random, memorable, hyphenated slug (default two words) for naming
`lessons/` and `user-actions/` files. Filters connective filler tokens and
refuses candidates that collide with any existing basename across all four
ledger directories (`lessons/`, `lessons-archived/`, `user-actions/`,
`user-actions-archived/`). Exit 2 on a word count below 2; exit 1 if no
acceptable slug is found within the attempt budget.

```bash
./bin/new-name        # two words (the ledger convention)
./bin/new-name 3      # three words
```

Behavioral coverage lives in `tests/test_new_name.py`.


Phase numbers of work that has not started follow its order of execution. To
insert a phase ahead of waiting work, this script moves the waiting phase at
that number, every later waiting sibling and all their sub-phases up by one:
it renames the phase files, rewrites their `id`, `depends_on` and `informs`
fields, the phase table, the dependency graph and every plan link, and adds a
dated renumbering record to the ledger. It refuses when a phase that is in
progress or completed would move, or when a `depends_on` or `informs` value is
not a phase id and so could not be carried to the new number. It rewrites no
dated prose: it lists the mentions it left for a reader.

```bash
```

Then add the new phase's file and its row at the number that was opened.
Governed by [`policies/phase-status.md`](../policies/phase-status.md) § Numbers
follow the order of upcoming work; `bin/check-catalogs` refuses a plan whose
waiting phases are numbered out of their declared order. Behavioral coverage
lives in `tests/test_multioperator.py`.

### `check-anonymization.sh` — pre-publish leak guard *(starter-only)*

Scans every tracked file, and every new file not yet staged, for the two *mechanizable* leak classes — real absolute/home paths and commit-SHA-like tokens — and exits non-zero on any finding. Optionally reads a gitignored local name denylist (`bin/anonymization-denylist.local`, seeded from the committed `.example`) and greps for those private names too. Run it before any push.

```bash
./bin/check-anonymization.sh          # scan; exit 1 on findings
./bin/check-anonymization.sh --help   # usage
```

Starter-only: this script enforces [`policies/anonymize-log-references.md`](../policies/anonymize-log-references.md), which exists because *this* template repo is public. `stamp` and `teach` do not transfer it — a private downstream project has nothing to anonymize against itself. The `bin/` convention and the triage policy above **are** universal and do propagate.

The pinned `grant-advice-exception` subcommand records an already verified User instruction for exactly one additional code review. It binds the current candidate, scope, run/registration and original two-claim prefix; it is not a generic limit override or an authentication surface. See [single-use owner exception](../policies/orchestration-evidence.md#single-use-owner-exception) for evidence fields, cancellation/rebinding and custody requirements.

## Primary authority and advisory evidence

`kickoff-config show workflow` explains inline ownership, independent advisers and fallback routing. `set-workflow --file <json>` atomically installs a complete workflow configuration; `preflight` applies optional usage limits before model probes and freezes the resolved route. Presets select the delegated workflow explicitly.

`kickoff-evidence` registers only independent reviewers in primary mode. Its watcher-owned `start-advice` consumes the phase-wide pass allowance. `ingest-findings` stores advisory reports separately; `accept-primary --input <json>` records primary dispositions and final-candidate acceptance; `carry-advice --source-run <prior>` preserves observations across continuations. Status and timing distinguish advisory observations from delegated verdicts. Shared implementation lives in `lib/agentic_starter/workflow.py` and `lib/agentic_starter/advisory.py`; transfer them with the managers and finding schema.

`review-verdicts --advisory-run <run-directory>` reads canonical advisory observations and primary decisions into separate dataset arrays, without treating declined advice as a rejection loop. Repeat the option for selected runs; historical transcript verdict harvesting remains unchanged. A stored primary decision is historical evidence, not proof that today's working tree is accepted.

### A registration that was never launched

`kickoff-evidence record-unlaunched-attempt --run-dir <run> --registration <registration.json> --refusal-artifact <file inside the run>` records that a registered attempt was refused before anything launched. It is accepted only while no dispatch row, execution span or advisory claim exists for the attempt, and validation re-proves that each time. `register-role-attempt` refuses a later attempt of an operation while an earlier one was never dispatched and names the relaunch. The supervised test runner builds each script tool's cached environment once before starting parallel workers.

### A review the owner directed outside the watcher

`kickoff-evidence record-owner-directed-review --run-dir <run> --operation <review operation> --harness <claude|codex> --model <model> [--effort <effort>] --launcher <text> --scope <text> --owner-evidence <file>` records the owner's task-specific direction that a review use a named reviewer or launcher. It replaces the frozen reviewer for that operation's next attempts only. `kickoff-evidence attest-directed-launch --run-dir <run> --registration <registration.json> --launch-evidence <file> --prompt <file> --observed-model <value|unknown> --observed-effort <value|unknown> --posture <read-only|not-read-only|unknown>` retains what the launcher reported. The attempt is otherwise registered, claimed, timed, dispatched and ingested as usual, and `status` lists it under `owner_directed_reviews` as attested rather than witnessed. Rule: [orchestration evidence](../policies/orchestration-evidence.md#owner-directed-review-outside-the-watcher).

### Immutable advice-source recovery

`kickoff-evidence attest-advice-source --run-dir <fresh-continuation> --source-run <historical-run> --predecessor-run <earlier-run>` records a continuation-local provenance receipt for a historical numbering gap that ordinary export refuses. Invoke the fresh continuation's pinned tool, then use ordinary `carry-advice` and fresh primary acceptance. Repeat `--predecessor-run` for distinct original role predecessors; duplicate or ambiguous originals refuse. All originals remain read-only; the earlier source must independently validate all role joins, and its unique accepted launch must precede the missing attempt in the same phase budget. The receipt binds metadata, captured plans, closed spans and the original budget prefix. Repeated identical admission is idempotent; conflicts, changed originals, missing claims, wrong work items and unmatched spans refuse. An un-ingested earlier artifact is never promoted to an accepted report. This command neither launches a reviewer nor resets or consumes an allowance. See [evidence policy](../policies/orchestration-evidence.md).

An attested continuation starts its own role numbering at 1 if any additional review is separately authorized; the receipt preserves historical provenance and does not assign local attempt numbers or authorize another pass.

## Durable evidence and interruption

`kickoff-evidence init` first runs the checkout's own `bin/check-catalogs` and refuses, capturing nothing, when it fails. It defaults to an opaque `.kickoff/runs/` directory and refuses known temporary storage; keep preflight and all required outputs persistent too. Gate artifacts, diagnostics and revision packets are retained by content address and rehashed during validation. See [evidence storage](../policies/orchestration-evidence.md#retained-artifact-validation-and-interrupted-adoption).

`execution-telemetry interrupt --trace-id <old> --successor-trace-id <new> --custody-evidence <file>` records a separately checked cross-boot interruption/successor observation without closing or rewriting the old trace. See [clock and custody requirements](../policies/execution-telemetry.md#cross-boot-interruption-observation). It supplies no missing original review evidence or new review allowance.

- `multioperator` — transition rehearsal and maintenance (`rehearse`, `validate`, `add`, `order`, `event`, `append`, `render`). `validate` verifies every retained acceptance byte that is present and reports ignored evidence absent from the checkout as `EVIDENCE NOT HELD` without refusing; `transfer-preflight` also returns the receiver's recorded methodology provenance and the source releases it has not recorded; `append` refuses a methodology close that is not an END or PARK record. For terminal log records, use `append-terminal --root . --writer <operator> --content <content.json>` to compose and publish through the immutable writer, or `compose-terminal --content <content.json> --output <fresh-block.md>` to prepare the exact body for evidence close. Supply the shared `title`, `body` and explicit `lessons` array as defined in [log discipline](../policies/log-discipline.md#follow-up-correction-format); the tool never infers a lessons answer. See [the migration runbook](../policies/multi-operator-migration.md#0-unified-migration-runbook). Use `transfer-preflight --intent methodology|capability --entry teach|learn --donor <source> --recipient <destination>` for symmetric read-only routing. The same `rehearse` command accepts the explicit existing-product retrofit recipe in [the transfer runbook](../policies/multi-operator-migration.md#9-symmetric-transfer-and-existing-product-retrofit), retaining narrative history and seeding prospective records without adoption. It never grants ownership or runs Git rollback; rehearsal is not adoption. `transfer-ancestry --donor <source> --recipient <destination> [--release <revision>]` reports, for each shared file that differs, the source revision nearest the recipient's copy, the recipient lines no source revision ever held and the conflicts a merge on that ancestor leaves; it is read-only. `adopt --root <target>` records the owner's adoption of a delivered conversion, refusing while the plan index still carries the rehearsal banner; it is the only manifest change the staged validator admits.

- `multioperator` — structured records and isolated migration rehearsal; current-format semantics require separate qualification.

### Mechanical record authoring

The owning tools accept semantic input instead of agent-copied structural templates. `lib/agentic_starter/input_io.py` shares only bounded checked-file publication: canonical repository-relative destinations, expected preimages for edits, validation before publication and create collisions without overwrite. It does not choose content, approval, classifications or evidence. Existing independent validators and delivery gates remain authoritative.

| Surface | Supported writer | Supplied meaning and retained limits |
|---|---|---|
| Lessons | `lessons create/recur/edit --slug <name> --input-json <file>` | Candidate content or one actual occurrence; existing edits need `--expect-sha256`. Archived recurrence preserves disposition and body. |
| Treatise metadata | `treatise write --brief briefs/<name>.md --input-json <file> --expect-sha256 <digest>` | Full initial editorial meaning or changed fields; date/serialization generated, unrelated content retained. |
| Candidate declaration | `check-candidate-partition --write-input <file>` | Approved active/bookkeeping arrays; schema and YAML generated; edits need `--expect-sha256`. |
| Proof metadata | `test-governance author --input-json <file> --expect-manifest <digest> --expect-ledger <digest>` | families/records arrays; evidence/decisions explicit, bindings derived, ordinary full validation before publication. |
| Dashboard handoff | `execution-telemetry compose-handoff --phase <id> --input-json <file> --output <durable-relative-file>` | Substantive presentation fields; phase/schema generated, privacy validator reused, edits need `--expect-sha256`. |
| Harness mirrors | `check-harness-parity --sync-role <role>` or `--sync-skill <skill>` | Canonical source generates mirror; existing preimage required; custom fields and directory collisions refuse. |
| Catalogs/skeletons | `check-catalogs --create-input <file>` then `--register-input <file> --expect-sha256 <digest>` | Explicit document content and zone; structure, links, placement and destination checked. |

Read each owning policy's Mechanical authoring section for the semantic fields and failure boundaries. These methods do not migrate other repositories, normalize historical evidence, grant permission or establish human acceptance.

### Parallel test execution

`bin/test` retains full, changed and focused selection. Its Python supervisor defaults independent pytest selections to resource-bounded xdist workers with load-group scheduling and no crashed-worker restart. A single-function selection runs serially to avoid startup cost. Explicit pytest `-n <count>` selects a bounded diagnostic concurrency (`-n 0` is serial); a nested wrapper inside a worker always uses zero workers. A serial group uses pytest's `xdist_group` marker for an actual shared resource. Locks, caches and temporary paths must still belong to their fixture; grouping is not cleanup. Full-gate logs, test identities and receipts remain authoritative.
