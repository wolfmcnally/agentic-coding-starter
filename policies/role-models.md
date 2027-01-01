# Policy: Per-Role Model Pinning (harness-aware)

Each canonical `kickoff` role may select a model and optional reasoning effort, scoped by which harness is orchestrating. The model determines the delegated CLI in delegated mode; `{model: default}` runs natively. Primary mode keeps orchestration, planning, coding and gates on the current instance.

## Optional cross-harness coordination

As of 2026-11-07, cross-harness launching and communication are optional capabilities, never prerequisites. Prefer an available supported cross-harness launcher and communication surface over direct native harness launches and ad hoc peer messaging. Discover capabilities through the receiving host's available tools and current documented interfaces; do not assume a named product, server or executable exists. Evaluate launching and communication separately: a supported messaging surface can be preferred even when role execution uses the direct path.

A supported launch path must preserve the requested harness/model/effort, repository and working directory, canonical role/prompt, independent context, read/write and research posture, credential handling, recursion guard, existing preflight, immutable attempt accounting, candidate/authority binding, deadlines, output ownership and actual terminal evidence. Use the existing enforcing manager/watcher contract or a supported qualified host interface that carries those same controls; an available session-creation API alone does not establish governed role execution. Do not hand-build replacement receipts, reset review allowances, add a coordinator role or launch an extra agent merely to wrap a launch. Keep orchestration and gates on the invoking instance. The preference grants no delegation or communication authority beyond the current task.

When no supported cross-harness launch path is available, use the existing direct native dispatch path. This includes the generated, watched external-CLI path for resolved external venues and the in-harness path for native venues; transport choice never silently changes the resolved venue or model. Missing optional capabilities are reported as unavailable, not failed prerequisites. Do not install a service, require a replacement, add configuration/schema fields or change credentials, identities, permissions, access or networking merely to satisfy this preference. Record the actual route and a concrete fallback reason in existing run/report artifacts; absence of qualification evidence is not a claim that an integration is qualified.

For communication, verify the exact current recipient/session and project scope through the supported surface. Retain the exact request and its correlation with the accepted attempt; distinguish accepted launch, delivered message, progress and completed work. Delivery or acknowledgment is not completion or operator consent. Preserve provenance and original result bytes, current custody and the single-writer boundary. Ambiguous delivery or an uncertain launch remains uncertain; establish the actual state before retrying so a fallback cannot create a duplicate worker or replay a consequential instruction.

Do not retry a denied or uncertain launch through another transport. Once an attempt has been accepted or started, integration failure follows the existing governed recovery and consumed-attempt rules; direct fallback is not an escape from a denial, provider failure, permission boundary or exhausted budget. No additional retry, provider substitution, installation or access grant follows from transport selection. Qualification of one host/surface does not qualify another.

## Authority, providers and graceful fallback

`workflow` in `kickoff.yaml` owns `mode: auto|primary|delegated`, explicit `primary_models` pins per harness, `eligible_primary_models`, `review_preference: cross-vendor|same-harness`, `allowed_harnesses`, ordered `adviser_models` per invoking harness and review role, and deployment `targets`. Auto resolves an eligible primary to inline planning/coding and independent advisory review; other configured primaries use delegated approval-gated roles. Unknown deployment identities require explicit configuration. An explicit primary request cannot elevate an ineligible model. The invoking session must compare its actual harness/model metadata with the primary pin and use `preflight --primary-model <selector>` on disagreement; a configured identity is not provider-reported proof.

Shipped primary pins use OpenAI and Gemini models only: `neon` (Gemini 4 Neon) for Antigravity (`agy`) and `gpt-6.3-astra` (GPT-6.3 Astra) for Codex (`codex`), with `allowed_harnesses: [agy, codex]` and cross-vendor review preference (`gpt-6.3-astra` advises Antigravity work; `neon` advises Codex work). Both advisers and shipped delegated Codex roles (`gpt-6.3-astra`, with `gpt-6.2-sol` for balanced/economy presets) are pinned at `high` effort. The `strategist` role lives in its own top-level `strategist` section in `kickoff.yaml`, defaulting to `auto_after_kickoff: true`, `model: neon`, and `effort: high` (governed by [`strategist.md`](strategist.md)). Legacy Anthropic models and the Claude CLI venue remain supported in `bin/kickoff-config` for existing configurations but are **deprecated** and excluded from all shipped defaults and presets. Primary effort belongs to the invoking session; check it there when native metadata is available. Kickoff does not measure primary effort or set it through `role_models`. The recommended primary effort is `high`. These are settings adopted by the operator, not measured rankings; a phase whose evidence shows the effort is too low raises effort before switching model. Single-provider users select permitted harnesses; review uses a fresh instance of the same primary model when a direct launcher exists. The primary's capability determines authority, not the adviser's vendor or relative strength. Explicitly configured weaker advisers remain advisory when the primary is eligible.

`show workflow` displays the resolution; `set-workflow --file <json>` validates and atomically replaces just that section. `reset workflow` restores its defaults. Existing quality/balanced/economy `apply-preset` commands are explicit delegated role bundles; they select delegated mode. Ordinary `role_models` pins remain authoritative in delegated mode. Resetting all or stamping ships auto primary selection with cross-provider preference. Planner/coder pins are dormant when those activities run inline. `workflow.allowed_harnesses` governs only `kickoff` qualification (`preflight` and `init`); read-only `show` inspection, `./bin/check` and commits succeed from any invoking harness or shell.

Resolve restrictions before usage queries and model probes. Missing cross-provider executables use the allowed same-provider primary instance. Other access failures are explicit; do not reinterpret transient errors or terminal policy refusals as permission to switch provider or billing route. Freeze the resolved mode, targets, usage outcome and fallback reasons in the receipt and run. Reconfiguration never erases earlier advice or resets its two-pass limit.

**Invoking harnesses.** A primary may run in Antigravity (`agy`), Codex (`codex`), or the supported-but-deprecated Claude CLI (`claude`). The harness only selects which configured pins apply; every primary establishes the same facts: its harness truthfully identified, its configured primary pin, eligibility, and an independently qualified reviewer and critic. Identity is read from the marker each harness exports to its own sessions: `CLAUDECODE=1` (Claude), a non-empty `CODEX_THREAD_ID` (Codex) or `ANTIGRAVITY_AGENT=1` (Antigravity), as observed 2026-12-10; a session with no marker is Codex, as before. A marker is inherited by every descendant, so a session carrying markers of two harnesses cannot say which one invokes it and refuses rather than crediting either. `init` refuses a receipt made under a different invoking harness. Antigravity (`agy`) with built-in `neon` (Gemini 4 Neon) and Codex (`codex`) with `gpt-6.3-astra` are enabled by default in `workflow`. Direct role launches use CLI venues (`codex`, or deprecated `claude`), so an Antigravity session runs only as an eligible primary (delegated resolution refuses), its advisers must be reachable direct-CLI targets, and a reviewer or critic that would fall back to the Antigravity primary refuses instead of using the fresh same-provider instance described above. Antigravity usage is not interpreted, so its primary is recorded as not covered by the usage check and never receives the primary refusal: a collection gap, not a passed check.

### Optional kickoff usage check

Before model-backed preflight, phase mutation or log writes, consult `llm-usage --json` once if the executable is on PATH. If absent, proceed normally with usage unavailable. Do not install it or require a replacement service. Primary utilization **>=95% in any applicable window** refuses kickoff. Secondary reviewer/critic utilization **>95% in an applicable weekly window** substitutes a fresh primary-model instance. Exactly 95% does not trigger secondary substitution. Primary refusal wins, and shared account windows still apply to both instances. Preserve the selected authority mode and access posture when substituting.

Associate shared and model-scoped limits with the selected account/backend; subscription usage does not describe a separate managed deployment. Unsupported backends proceed as not-covered. Installed-tool errors, malformed values and ambiguous relevant windows are errors, never zero usage. The tool caches its readings to stay inside its provider's rate limits. A cached reading is accepted at whatever age the tool serves it, and kickoff never asks the tool to bypass its cache; only a reported cache age that is not a real, non-negative number refuses. An unrelated failed provider does not invalidate complete relevant data. Compare unrounded percentages; report the triggering window and reset when available. No polling loop, reset redemption, paid overflow or automatic primary change is authorized.

### Explicit deployment targets

A custom selector in `workflow.targets` declares `harness`, exact `model`, `provider`, `backend`, `auth: subscription|configured`, supported `efforts`, applicable `usage_windows` (empty uses known shared/model windows), `terms`, `credential_env`, and `backend_env`. Configured backends require a nonempty operator-supplied handling authority in `terms`; successful preflight is not ZDR certification. Use the existing harness's configured backend and credentials. Subscription targets scrub ambient API keys; configured targets retain their intended backend credentials. A selector must identify one actual route; never use an alias to silently change providers. New cloud SDK adapters and resource provisioning are outside this contract.

### Selecting an exact session model

`--primary-model` takes a selector. A native catalog entry alone cannot register it. Match the actual session to an existing selector for the same model, harness, provider, backend and access terms. If none exists, obtain project authority for that route and declare it once under `workflow.targets`. Never repoint a pinned alias to infer a newer version.

For example, the local Codex catalog listed `persistent` for `gpt-6.3-astra` and omitted it for `gpt-6-astra` (As of 2026-12-13, Retrieved 2026-12-13). For an approved direct OpenAI subscription, merge this entry into `workflow.targets`. The example limits independent roles to two explicit efforts.

```yaml
gpt-6.3-astra:
  harness: codex
  model: gpt-6.3-astra
  provider: openai
  backend: direct
  auth: subscription
  efforts: [high, persistent]
  usage_windows: []
  terms: operator-configured subscription access
  credential_env: []
  backend_env: {}
```

To authorize inline planning and coding in `auto`, append the selector to `workflow.eligible_primary_models`. Declaration alone leaves an ineligible Codex primary delegated. Forced primary mode refuses it. Keep `primary_models` and existing role and adviser pins intact. With the native session set to the exact pair, pass `--primary-model gpt-6.3-astra` to direct preflight or external preparation. Verify the receipt’s selector, mode and independent roles. Inline effort stays null in the receipt. A separately pinned Codex role can request `persistent` only if its target declares it. Check availability and handling terms on the actual host.

## Human-editable configuration

Model routing lives under `workflow`, `strategist`, and `role_models` in the repo-root [`kickoff.yaml`](../kickoff.yaml). The file is deliberately human-editable. Model and effort are separate fields:

```yaml
strategist:
  auto_after_kickoff: true
  model: neon
  effort: high

role_models:
  default:
    planner: {model: default}
    reviewer: {model: default}
    coder: {model: default}
    critic: {model: default}
  agy:
    reviewer: {model: gpt-6.3-astra, effort: high}
    critic: {model: gpt-6.3-astra, effort: high}
  codex:
    planner: {model: gpt-6.3-astra, effort: high}
    reviewer: {model: gpt-6.3-astra, effort: high}
    coder: {model: gpt-6.3-astra, effort: high}
    critic: {model: gpt-6.3-astra, effort: high}
```

Harness sections `agy`, `codex`, and (supported-deprecated) `claude` override the base `default` layer. Intra-phase roles `planner`, `reviewer`, `coder`, and `critic` map to the four intra-phase agent definitions; `strategist` maps to `.claude/agents/strategist.md` and owns its own top-level `strategist` block (`auto_after_kickoff`, `model`, `effort`). A non-default direct-CLI model always uses its implied CLI, including when its vendor matches the orchestrator.

| Selector | Venue / explicit model | Supported explicit effort |
|---|---|---|
| default | Native session | None |
| neon | Antigravity (`agy`) / gemini-4-neon | low, medium, high, xhigh |
| codex | Codex CLI configured model | low, medium, high, xhigh |
| gpt-6.3-astra | Codex CLI / gpt-6.3-astra | low, medium, high, xhigh, max |
| gpt-6.2-sol | Codex CLI / gpt-6.2-sol | low, medium, high, xhigh, max |
| astra | Codex CLI / gpt-6-astra | low, medium, high, xhigh, max |
| sol, luna | Codex CLI / gpt-6.1-sol, gpt-6-luna | low, medium, high, xhigh, max |
| terra | Codex CLI / gpt-5.6-terra | low, medium, high, xhigh, max |

Legacy Anthropic selectors remain supported in `bin/kickoff-config` for existing configurations, but are deprecated and excluded from shipped defaults and presets.

Effort is a separate optional field; omission retains the selected CLI/model's configured effort. The table is a supported subset, not a claim that other settings cannot exist. `ultra` is not enabled. Invalid model/venue or model/effort combinations fail before write or spawn. Capability metadata is not live entitlement; recipient-local preflight remains decisive for execution.

The routing, workflow, strategist, timeout, run-budget, and research-budget schemas are strict: unknown harnesses, roles, or fields fail validation so direct-edit typos cannot disappear silently. Project-specific data belongs under top-level `extensions`, where arbitrary keys are preserved and ignored by the current resolver. Invalid configuration fails before any command runs or write occurs.

## Manager and direct edits

`bin/kickoff-config` validates the complete document and owns mechanistic operations:

- `show [all|models|strategist|research|timeouts|budgets|workflow]` resolves and prints configuration;
- `set-models` updates only `role_models`;
- `set-strategist` updates only `strategist` (`auto_after_kickoff`, `model`, `effort`);
- `apply-preset` expands a named OpenAI/Gemini preset (`quality`, `balanced`, `economy`) into `role_models` and review preference;
- `reset [models|strategist|research|timeouts|budgets|workflow|all]` resets the named section(s) to shipped defaults;
- `preflight [--primary-model <selector>] --receipt <path>` validates live external venues and writes a config-bound receipt;
- `verify-preflight-receipt` revalidates that receipt against current routing.

It uses round-trip YAML parsing, preserves comments, ordering, quoting, and data under `extensions`, and atomically replaces the file only after full validation. `roles` is its thin natural-language wrapper. Direct human edits are equally supported and take effect after `show models` validates them.

## Resolution (kickoff Step 0a)

Resolve once per evidence run and retain its frozen tool/config bundle through all rounds, including when implementation edits the live configuration. New settings apply to the next run. The invoking harness is detected as described under Invoking harnesses.

1. If `KICKOFF_DELEGATION_DEPTH` is set, every role runs native and no child delegates again.
2. For role `R`, use `role_models[H][R]`, else `role_models.default[R]`, else `{model: default}`.
3. Map the model to its implied CLI and add the separate effort field to the CLI invocation.
4. Preserve the resolved `(venue, model, effort)` for every round and the END block.

Planner, reviewer, and critic remain read-only; the coder remains write-enabled.

Read/write posture and research authority are independent. Per [`research-authority.md`](research-authority.md), planner and reviewer may originate search and retrieval; coder and critic may retrieve plan/brief-named resources but may not originate search. Ambient MCP servers and plugins are allow-by-default and are not disabled by model routing. A project or phase may explicitly narrow them.

**A tool stance is only as guaranteed as its venue's enforcement.** Measured in a donor project: a delegated Claude-venue role launched with a restricted `--allowedTools` list still executed tools outside it — a planner launched without `Bash` made twenty-four Bash calls of which one was denied, despite an explicit taboo in its role definition. Treat that flag as a strong hint and the role's tool stance as self-policed discipline, not a sandbox; the Codex venue's `-s read-only` enforces the read-only stance structurally. Where a stance must be guaranteed rather than requested, route the role to a venue that enforces it.

## Governed recovery

Preserve failed artifacts and dispatch evidence, classify the failure, and park unless an existing explicitly authorized recovery preserves the selected model, effort, and required authority. Native dispatch is admissible only when the harness can explicitly honor those same selections; otherwise that route is unavailable. Never inherit an agent-wrapper model pin, silently downgrade, change effort, or switch providers to make a failed call appear successful. Terminal policy refusals do not authorize automatic retries or provider switching. Do not identify refusals by matching words in prose; structured terminal errors remain failures even when a text artifact exists. Alias string equality and auxiliary usage-model maps cannot prove a provider substitution.

Existing bounded verdict-only and incomplete-stream recoveries retain their own conditions and budgets. This rule grants no additional retry authority. Report the failed request, any authorized recovery and its basis, and the actual dispatch venue.

## Mandatory live preflight (kickoff Step 0b)

Before phase identification, decomposition, status mutation, log writes or agent invocation, set `PRIMARY_SELECTOR` to the confirmed selector for this session and run the direct check below when using the direct route.

```bash
./bin/kickoff-config preflight --primary-model "${PRIMARY_SELECTOR:?}" --receipt "$RUN_DIR/role-preflight.json"
```

The manager qualifies each unique readiness command once per preflight, grouped by resolved CLI, model, effort, access mode and actual probe tool arguments. The receipt lists every role that command covers. Codex roles sharing those arguments share the file-read challenge even when their later research authority differs; Claude roles with different allowed-tool arguments remain separate. This shares capability qualification only, never role authority, approval, dispatch registration or work. No failed result or prior-run receipt is reused to skip a required check. It writes unpredictable ASCII text to an isolated local file and requires the venue to read and return that exact text beside `KICKOFF_PREFLIGHT_OK`. The text is absent from the prompt; echoing a prompt sentinel is insufficient. The manager validates the response and computes the SHA-256 of the file bytes for the receipt, so read-only roles need no hashing tool or shell permission. The receipt binds the configuration digest, harness, resolved targets, and shared probe digest. All-native routing writes the same schema with no targets. For each target it also records the absolute executable the venue name resolved to and the version that executable reported. The watcher resolves the venue again in the environment it will launch in and refuses, before any span, launch claim or dispatch row, when the executable or its version differs from the receipt's. A machine can hold two installs of one CLI, and which is first on `PATH` can differ between the shell that ran preflight and the one that launches a role; a green preflight proves only the install it ran. The refusal is a prelaunch rejection: launch from the environment that ran preflight, or run preflight again. Production credential scrubs, model/effort and research flags, stdin closure, approval posture, and read-only/write-enabled access still apply.

Preflight is fail-closed. A missing CLI, unusable authentication, unavailable model, network or sandbox error, flag incompatibility, timeout, malformed response, wrong challenge response, stale configuration, or incomplete target set aborts `kickoff` before phase state exists. Only the declared preflight/usage fallback above may change a target; other upstream failures have no implicit native fallback.

### Opt-in externally launched preflight

Direct preflight remains the default and needs no cross-harness service. When an authorized task selects an available external launcher, `prepare-external-preflight` and `collect-external-preflight` qualify that route without invoking a model CLI or adding a transport dependency. The supported observations are first-party Codex `codex-thread-start` with explicit model and effort and the limited Antigravity advisory exchange below. Other formats refuse. This is capability qualification, not a provider guarantee or authentication of coordinator-supplied evidence. The external receipt explicitly retains those coordinator-attested native observations instead of claiming a local CLI executable/version. It cannot qualify a direct watcher launch. Missing optional integration still leaves the ordinary direct route supported; an explicit task restriction against direct launches remains binding.

Prepare before phase entry, using an empty persistent ignored directory, exact coordinator address, launcher label and task scope. `prepare-external-preflight --directory <directory> --coordinator <JSON-address> --launcher <label> --scope <task>` resolves the existing workflow and usage rules, freezes the current checkout/configuration and emits `request.json`, a nonsecret unpredictable local challenge file and one `prompt-N.txt` for each unique target. Launch each target through the selected supported host with its exact model, effort and access; send the generated prompt bytes unchanged. The token is never in the prompt. Grouping shares capability qualification only, never formal role identity or authority. A known existing full-access coder posture requires the verified task-scoped owner instruction through `--coder-posture danger-full-access --owner-evidence <JSON-file>`; the evidence uses the existing direction fields `source`, `reference`, `statement`. This grants no setting change or wider reviewer posture. For Codex the default coder requires `workspaceWrite` and other roles require `readOnly`, with approval `never` in either case.

Retain one JSON observations list in request target order. Each row is `{launch, assignment, response}`. For Codex, `launch` is the unchanged supported host response, including its outer `address` and `route.cwd` and nested native `launch` with exact address, effective model/effort/sandbox/sandbox_policy/approval_policy, observation timestamp, source and mismatch list; `assignment` retains the actual message id and envelope; `response` retains the actual returning envelope. Exact coordinator/worker addresses, checkout, ordered timestamps, prompt bytes, `reply_to` and worker result all join. Collection refuses responses outside the existing preflight deadline; the coordinator retains and enforces the host’s live timeout/stop controls, since the collector does not launch or supervise workers. Targets require independent workers, and no worker may be the coordinator. Unknown or mismatched observations refuse; requested values never substitute for effective observations. Responses must follow the generated JSON result contract. For the coder, that contract includes the owning toolchain command's real exit/stdout/stderr from the checkout; a nonzero exit refuses external qualification. Legitimate empty output is retained. The direct path's separately reported toolchain warning/native-handoff behavior remains unchanged.

`collect-external-preflight --directory <directory> --observations <file> --receipt <path>` verifies through the existing receipt verifier, rejects changed checkout/configuration, missing/mutated challenge, incomplete targets, stale/uncorrelated replies, wrong token, routing/posture mismatch or failed coder toolchain, then exclusively consumes the challenge and writes the normal config/workflow-bound receipt with its external evidence. Never construct observations to pass the verifier. Retain failed native records and report the actual failure; this route grants no implicit retry, provider switch or direct fallback. A consumed challenge cannot issue another receipt. Init additionally verifies the prepared checkout identity; later validation rechecks the frozen evidence without pretending the phase's evolved product is the preflight candidate. Keep receipts and raw local evidence private. Native settings, worker lifecycle, credentials, research restrictions, actual role attempts, permission denials, deadlines and all existing gates remain binding.

### External Antigravity advice

A primary can use a qualified external host for Neon plan review and code critique. Include `agy` in allowed_harnesses and choose `[neon]` in the invoking harness’s adviser_models for both roles with cross-vendor preference. Set each effort on the invoking harness’s reviewer and critic role pins. Omit both primary_models.agy and adviser_models.agy to permit advice alone. Keep delegated-model pins separate. The direct watcher cannot launch Neon. Never substitute another model or turn an unsupported route into a direct launch. Usage for this adviser is not measured by the direct-provider check.

Use the primary session’s exact address as coordinator. Start a fresh independent session in the canonical checkout for each distinct probe and each actual attempt. Start idle, then send the generated assignment unchanged. The coordinator retains actual launch output, the prepared assignment with message_id and envelope, and the returning envelope in response. Require the same nexus, a canonical assignment digest, exact reply_to, addresses, body and ordered timestamps. Confirm native receipt before treating uncertain input as delivered. Do not resend uncertain input.

For agy, the address, created state and route.cwd are on the outer launch response. Its launch object must show agy-native-readback, no mismatches, and matching requested and effective model, effort and Auto mode. Require the original pre-input creation observation from native ACP config options. Use the requested model and effort separately. Stop on absent evidence, a provider mismatch or a post-creation error. Selected effort is a setting, not a measurement of inference.

**Auto does not enforce a read-only sandbox.** This opt-in route is for advisory work where the project accepts a read-only instruction and candidate checks. Use the [external advice protocol](orchestration-evidence.md#external-antigravity-advice) and retain the actual posture. If enforced containment is required or the host cannot meet research, credential, access or supervision restrictions, refuse before launch. Never change permissions, grant trust or infer compliance from a clean final tree.

## Invocation and resume

`bin/kickoff-config` owns the production command. `render-command` emits the exact inspectable argv; `watch` generates and launches it from role, venue, model, effort, prompt, artifact, resume, and timeout metadata. Callers never hand-build a Claude or Codex command. The manager alone owns auth scrubs, recursion depth, access posture, research capability flags/directives, artifact wiring, and model/effort flags. Roles resume the same external session across revision rounds.

Before dispatch, `kickoff-evidence register-role-attempt` creates an immutable per-attempt registration. The watcher accepts that registration—not the append-only ledger—and binds it to exact intelligence and nested wait spans. Review roles receive a strict structured-output schema generated from the same finding vocabularies the evidence validator enforces — constraint at generation, because post-hoc validation makes the cheapest repair (one more turn saying "invalid token, re-emit") unavailable, and a single invented vocabulary token can discard an entire expensive review batch. The post-hoc validator stays in the path for what strict structured-output subsets cannot express (id shapes, non-empty text, transition legality). A missing registration, routing mismatch, stale artifact, malformed schema result, or bad span join fails closed.

### Credential precedence

Both CLIs rank an environment API key **above** their subscription OAuth, and *set does not mean valid*. Claude Code injects a session-scoped `ANTHROPIC_API_KEY` into its children, so any delegation chain beginning in a Claude Code session can carry a key that fails direct API auth; a stale `OPENAI_API_KEY` likewise outranks a ChatGPT-plan login, flipping billing or failing outright — while the CLI's status display still reports the plan login. Neither CLI's status display reliably reveals which credential is live.

Under the subscription auth model an environment key is never the intended credential, so the dispatch manager scrubs it unconditionally at the spawn point: `ANTHROPIC_API_KEY`, `CLAUDECODE`, and `CLAUDE_CODE_ENTRYPOINT` for the Claude venue; `OPENAI_API_KEY` and `CODEX_API_KEY` for the Codex venue. The scrub costs nothing when no key is present and never harms keychain OAuth or an explicit OAuth token. Do not rely on the parent's hygiene: Codex strips key-shaped variables from its children's environment, but Claude Code forwards the full environment *and adds* its own key. An API-key-authenticated project inverts this: pass the key inline to a single invocation, never as a job-level export.

### Review handoff

Pass a review role the raw artifact and the requirements, adversarially framed — never the implementer's self-assessment, and never its build-status narrative. This is measured, not stylistic: the strongest published experience report (cited in [`../briefs/cross-agent-invocation.md`](../briefs/cross-agent-invocation.md) §1) found a cold artifact produced roughly 9.4 mean findings against 2.4–4.0 when the implementer's narrative was included, and critical-severity tagging roughly halved under even mild framing.

**Hand the reviewer a map, not a payload, and never reject a venue on diff size.** An external reviewer runs against a read-only checkout with its own Read and Grep, exactly like a native subagent, so a large change travels as the changed-file list plus `git diff --stat`; inline a full diff only when it is small enough to read whole. Flag machine-regenerated blobs — fixtures, snapshot data, lockfiles — as spot-check material so a diff dominated by generated data does not *read* as unreviewably large. Computing the diff's byte count and falling back to native without ever making the external call confuses an on-disk artifact with tokens in a context window; a reviewer never loads a whole diff at once. Delegation is discarded on the three-signal success gate below, never on a pre-computed size estimate.

**Generate each round's invocation from explicit parameters.** Deriving round N's launcher from round N−1 by search-replacing a token silently no-ops when the token does not match, and the new round is then handed the *previous* round's prompt. The symptom mimics model misbehavior exactly — a reviewer re-raising already-fixed findings, a coder reporting "already done" — and gets misdiagnosed as drift. Assert the prompt file exists before spawning. When a delegated agent's output contradicts what you believe you sent it, suspect the plumbing before the model.

A delegated call is an ordinary success only when all three hold:

1. its output artifact exists and is non-empty;
2. it has the role's required output shape or exact verdict header; and
3. its child succeeded and its terminal event stream completed inside the first-event, idle-progress, and hard deadlines.

The watchdog records child status, artifact freshness, and stream completeness independently. Exit 66 (`completed-unverified-protocol`) preserves a fresh artifact from a successful child whose terminal stream was incomplete. The orchestrator may use it only after validating the role shape, ingesting and validating any finding/change evidence, and confirming the expected candidate id per [`orchestration-evidence.md`](orchestration-evidence.md). It records the protocol recovery in the END block. Failed verification follows [Governed recovery](#governed-recovery).

After successful preflight, a non-zero child, timeout, network failure, stale or missing artifact, malformed output, candidate mismatch, or unrecoverable protocol error remains a failed attempt under [Governed recovery](#governed-recovery).

## END-block reporting

Every END block records preflight, orchestrating harness, and each role's requested model, effort and venue separately from provider observations. The watcher's existing `model` and `effort` fields mean requested values. Optional local diagnostic fields are `harness_version`, `observed_model`, `observed_effort`, and `observation_errors`; they do not change required trace, registration or receipt schemas. Null observations render as `unreported`, never as the request copied into an observation.

The selected CLI's bounded, scrubbed `--version` operation supplies a version observation when available; failure records null and a diagnostic without changing routing. Qualified Claude `system`/`init` metadata may supply its top-level `model` and `claude_code_version`; conflicting primary values remain null with an observation error. Effort for both venues and Codex primary model remain unreported until a primary source field is qualified. Do not infer identity from assistant prose, requested argv, or auxiliary usage-model maps.

Record authorized recovery and verified protocol recovery separately, retaining failed evidence. Any configured-versus-dispatched venue difference is repeated with a 🚨 and its authority in the user-facing summary. Timing and candidate-bound summaries remain required by [`role-timeouts.md`](role-timeouts.md) and [`orchestration-evidence.md`](orchestration-evidence.md).

## Propagation

`kickoff.yaml`, `bin/kickoff-config`, `bin/kickoff-evidence`, the finding schema, the exact telemetry substrate, `roles`, this policy, and the timeout policy are one universal configuration/execution bundle. `stamp` carries it. `teach` upgrades its schema and mechanics while preserving target values, comments, `extensions` data, ambient MCP/plugin availability, and local operational state. `learn` may absorb general mechanics but never donor operational state.

## Relationship to other policies

- [`four-canonical-agents.md`](four-canonical-agents.md) owns role names, semantics, tool stances, verdicts, and convergence limits.
- [`research-authority.md`](research-authority.md) owns search/retrieval authority, allow-by-default venue resources, egress boundaries, and query budgets.
- [`role-timeouts.md`](role-timeouts.md) owns execution budgets, process-group termination, telemetry, and recalibration.
- [`mechanistic-vs-intelligence.md`](mechanistic-vs-intelligence.md) puts validation and editing in `bin/kickoff-config`; model-choice judgment stays with the human or `roles` interpretation.
- [`human-in-the-loop.md`](human-in-the-loop.md) still governs completion and delivery: a delegated venue may not commit, push, advance a gate, or claim subjective acceptance, whichever vendor reviewed. Only the orchestrator delivers, and only after the phase closes with every gate green.

### Configured backend credentials

Custom workflow targets declare `credential_env` (names of existing environment variables to preserve) and `backend_env` (exact non-secret routing switches). Managed targets require explicit backend routing and a nonempty `terms` authority. Subscription dispatch scrubs direct API credentials and managed-routing overrides; configured dispatch restores only its declared credential names and routing switches. Missing declared credentials refuse. Model identifiers must be unambiguous across targets. Harness configuration remains operator-owned; these declarations neither certify compliance nor grant a new service destination.

Shared usage windows always apply, even with an explicit `usage_windows` mapping. Additional named groups use `group/window` identifiers. A group that names the model it meters applies to a target of that model and to no other, so a fallback allowance for a different model neither counts against a target nor needs a mapping (As of 2026-10-01, one provider reports such a group on some subscription accounts). An unmapped additional group that names no model, and whose applicability is therefore unknown, refuses instead of silently ignoring a possible limit. An explicitly inactive scoped or additional window is excluded; a shared window binds whatever activity flag the provider reports, because a model with no scoped window of its own is metered by the shared ones (As of 2026-10-07, one provider reported its shared weekly and session windows inactive while a model-scoped window was active, which left the default primary with nothing to measure). The usage adapter records what the installed CLI supplies and cannot recover missing provider fields that an upstream formatter has already replaced with defaults.

In primary mode, each review role tries its ordered `adviser_models` selectors permitted by `allowed_harnesses`, followed by a fresh instance of the primary. A same-harness preference goes directly to that fresh primary instance. Missing executables may advance through this declared list; usage-driven substitution goes directly to the primary as specified above. Review effort comes from the corresponding role pin; a fallback uses the target default effort. The operator may configure different reviewers and critics without changing inline planner/coder ownership.
