---
title: Local and Tailnet Phase Tracker
date: '2026-12-30'
status: implemented
scope: Design and implementation plan for an active-by-default, zero-configuration
  local and Tailnet web tracker projected directly from plan/.
---

# Local and Tailnet Phase Tracker

A project's plan already lives as structured, version-controlled data under `plan/`, yet inspecting progress, dependencies, and blocked work across phases still requires running CLI commands or reading individual Markdown and JSON files. This brief specifies a zero-configuration local web tracker—active by default in Starter and derived projects—that projects `plan/` into an interactive browser view accessible locally and, when the host is on a Tailscale tailnet, from any device on that tailnet.

All five foundational design calls below were ratified by the operator on 2026-12-30 during initial scoping and realized in `lib/agentic_starter/multioperator.py`, `lib/agentic_starter/tracker.py`, `lib/agentic_starter/tracker_server.py`, `lib/agentic_starter/tracker_assets/`, and `bin/tracker`.

## 1. Goals and non-goals

- **Single source of truth (`plan/`).** Every phase node, dependency edge, status count, and detail view is projected deterministically from `plan/phases/<id>.md` and `plan/events/<event-id>.json`. The tracker introduces no second mutable status ledger and exposes no write endpoints.
- **Active by default and zero-configuration.** On first run for any checkout, the tracker automatically picks and persists an unoccupied high-numbered port, discovers Tailnet availability when present, starts a lightweight per-project background server, and updates whenever methodology tools modify plan structure or status.
- **Cross-device Tailnet reachability without network mutation.** When the host is on a tailnet, the tracker binds directly to the host's private Tailscale address alongside loopback so phones, tablets, and other machines on the tailnet can open the page immediately—without invoking `tailscale serve`, enabling Funnel, or altering host Tailscale configuration.
- **Offline-first rendering.** All assets—including a pinned, hash-verified Mermaid.js bundle—are served locally from ignored storage with zero external CDN requests at view time.
- **Repository hygiene and isolation.** Persisted ports, daemon metadata, rendered snapshots, and cached JavaScript bundles live exclusively under ignored checkout-local storage (`.kickoff/tracker/`), keeping the Git working tree clean and preventing local filesystem paths or host addresses from ever entering commits. Nothing lives under `project/`.
- **Non-goals.** The tracker is not a task editor, an issue-tracking database, a public internet service, or a substitute for `multioperator` custody and acceptance gates. Editing phase structure or state remains owned by the repository's methodology tools.

## 2. Ratified design decisions (2026-12-30)

| Decision | Ratified choice | Rationale and consequence |
|---|---|---|
| Tailnet exposure | Bind directly to the machine's Tailscale IP alongside loopback (`127.0.0.1`), advertising `http://<tailscale-host>:<port>/` (with Tailscale IP fallback). | Zero host config mutation, no `tailscale serve` state to leak, zero Funnel or LAN (`0.0.0.0`) exposure, traffic encrypted over WireGuard, and endpoint disappears immediately when the server stops. |
| Server lifecycle | Auto-started per-project background server kept alive across sessions and refreshed automatically whenever methodology tools change `plan/`. | Immediately reachable from other devices without holding a terminal open or installing OS-level service files (`launchd`/`systemd`); recovers cleanly on the next tool invocation after reboot. |
| `deferred` status | First-class lifecycle state in `plan/events/` alongside `not-started`, `next`, `in-progress`, and `completed`. | Preserves one authoritative append-only ledger, makes deferral/un-deferral auditable, and lets phase selection skip deferred work automatically. |
| `ready` vs. `waiting` | Derived from the dependency graph: unstarted (`not-started` or `next`) with all `depends_on` completed is `ready`; unstarted with any incomplete actionable dependency is `waiting`. | Keeps the DAG truthful without adding manual status flips when an upstream phase completes, while still surfacing `next` selection badges in the UI. |
| Mermaid.js delivery | Cache one pinned, SHA-256-verified Mermaid.js bundle into ignored `.kickoff/tracker/assets/` on setup or first run, paired with built-in vanilla JS pan/zoom/pinch/fit. | Works fully offline and across Tailnet devices without committing a multi-megabyte minified JS bundle into every derived repository. |

## 3. Canonical state model and derived tracker statuses

### Extending `plan/events/` with `deferred`

Starter's multi-operator event model (explored in [Multi-Operator Collaboration](multi-operator-collaboration.md)) currently folds four canonical lifecycle states from `plan/events/`: `not-started`, `next`, `in-progress`, and `completed`. Adding `deferred` as a fifth canonical state preserves the single-ledger architecture and keeps deferrals immutable and attributed.

Allowed state transitions become:

- `not-started` → `next`, `in-progress`, `deferred`
- `next` → `not-started`, `in-progress`, `deferred`
- `in-progress` → `in-progress`, `completed`, `deferred` (deferring active work requires an explicit reason, leaves prior evidence and consumed review allowances intact, and does not fabricate completion)
- `deferred` → `not-started`, `next` (un-deferring returns the phase to unstarted or queued work so fresh custody verification still precedes any future `in-progress` transition)
- `completed` → terminal (no transitions out of `completed`)

Selection and validation behavior for `deferred`:

- `multioperator select` automatically skips `deferred` phases when choosing next work and refuses `--phase <id>` targeting a `deferred` phase until an explicit un-deferral event returns it to `not-started` or `next`.
- **No non-deferred phase may depend on a `deferred` phase.** `multioperator` structurally refuses deferring a phase while any non-deferred phase still depends on it (defer downstream dependents first or remove the dependency), refuses adding a non-deferred phase that depends on a `deferred` phase, and refuses un-deferring a dependent while its prerequisite remains `deferred`. Consequently, every `waiting` phase always has at least one actionable predecessor, and every root node in the tracker DAG is always `in-progress` or `ready`.
- `multioperator validate` and catalog/ledger checks enforce the updated transition graph and verify that `deferred` events carry a writer and non-empty reason.

### Deriving the five tracker display states

The tracker projects every phase definition in `plan/phases/` together with its folded event head in `plan/events/` into exactly one display status:

| Display status | Light color | Canonical derivation rule | Shown in DAG? |
|---|---|---|---|
| In Progress | Blue | Folded event head is `in-progress`. | Yes |
| Ready | Amber | Folded event head is `not-started` or `next`, and every phase listed in `depends_on` has folded state `completed` (including phases with no dependencies). | Yes |
| Waiting | Red | Folded event head is `not-started` or `next`, and at least one phase listed in `depends_on` is not `completed` (always an actionable `in-progress`, `ready`, or `waiting` phase, since non-deferred phases cannot depend on `deferred` phases). | Yes |
| Deferred | Purple | Folded event head is `deferred`. | Off by default (optional graph switch) |
| Complete | Green | Folded event head is `completed`. | Off by default (optional graph switch) |

A phase whose folded canonical state is `next` displays as `ready` (amber) when its dependencies are satisfied and carries a subtle `next` (and owner, if assigned) pill in the task table and detail panel so operator queuing stays visible without introducing a sixth color. If a `next` phase somehow becomes blocked by an uncompleted dependency (for example after a graph edit), it derives as `waiting` (red) and surfaces a diagnostic warning.

## 4. Page structure and interaction design

The tracker renders a single responsive, mobile-friendly HTML page served by the local HTTP server. It adapts automatically to the user's preferred color mode (`prefers-color-scheme: light` and `prefers-color-scheme: dark`, with `color-scheme: light dark` and semantic CSS custom properties) across all page surfaces, typography, status lights, and table rows, and listens for live OS/browser theme changes (`matchMedia('(prefers-color-scheme: dark)')`) to re-render the Mermaid DAG in matching light or dark styling with accessible contrast while preserving the current pan/zoom transform. The page is structured top-to-bottom as follows:

### 4.1 Header and project identity

- **Project title header:** Displays both the project's **short title** (compact badge or primary short label) and **full title** (full descriptive heading).
- **Zero-config title resolution:** Optional explicit fields in `kickoff.yaml` (`project.short_title` and `project.full_title`, seeded when stamping a new project) take precedence when present. When omitted, `short_title` falls back to the checkout directory basename and `full_title` falls back to the first `#` heading in `briefs/BRIEF.md` (then `README.md`, then `short_title`).
- **Full filesystem path:** Rendered directly beneath the header in monospace (e.g., `/path/to/your-project`), resolved live from the checkout root at serve/render time so worktrees and clones are visually unmistakable and absolute paths are never committed.

### 4.2 Status legend

Directly below the filesystem path sits a horizontal summary legend showing live phase counts for all five display states, each paired with its colored light and explicit text label (never relying on color alone):

- **In Progress** (blue) — count
- **Ready** (amber) — count
- **Waiting** (red) — count
- **Deferred** (purple) — count
- **Complete** (green) — count

Clicking a legend item toggles filtering on the task table below (with an active highlight and one-click clear) while keeping all five total counts visible.

### 4.3 Interactive Mermaid dependency DAG

Directly below the legend sits a framed interactive Mermaid diagram container:

- **Included nodes and optional switches:** By default, only phases with derived status `in-progress` (blue), `ready` (amber), or `waiting` (red) appear in the DAG. Two graph-level switches—**Deferred** (purple) and **Complete** (green), both off by default and persisted in browser `localStorage`—let the operator optionally include deferred and/or complete phases and their connecting dependency edges in the graph.
- **Node content and styling:** Each node displays the phase's permanent ID (e.g., `starter-template-adoption`) styled to match its status color light (blue, amber, or red) with accessible text contrast and a hover tooltip showing the phase's short description.
- **Edge direction and flow:** Generated as `flowchart TD` with directed edges from prerequisite to dependent (`upstream --> downstream`) for every `depends_on` edge whose endpoints are both present in the DAG. Because non-deferred phases cannot depend on `deferred` phases, every `waiting` node is structurally guaranteed to have at least one incoming edge from an actionable predecessor, and every root node (no incoming edges) in the DAG is always `in-progress` (blue) or `ready` (amber), flowing downward to `waiting` (red) phases below.
- **Viewport controls and gestures:**
  - Toolbar buttons for **Fit** (scales and centers the full DAG inside the viewport), **100% / Reset**, **Zoom In (`+`)**, **Zoom Out (`-`)**, and a live scale percentage readout.
  - **Scroll-to-zoom** via mouse wheel or trackpad, anchored to the pointer position, bounded between the current Fit scale (minimum zoom) and 100% (maximum zoom). Any scroll event that cannot change the zoom (already at the Fit floor or 100% ceiling) is not prevented and bubbles up normally to scroll the page.
  - **Pinch-to-zoom** via two-finger touch gestures on mobile/tablet devices and trackpad pinch (`wheel` with `ctrlKey`).
  - **Drag-to-pan** via pointer drag on desktop and single-finger drag on touch devices.
- **Cross-navigation:** Clicking a node in the DAG scrolls smoothly to its row in the task table below, highlights it, and expands its detail view.
- **Empty and degraded states:** When zero phases are active or pending (all complete or deferred, or an empty plan), the container renders a clear empty-state message instead of an empty diagram. If the pinned Mermaid.js asset is not yet cached and the host is offline, the container displays a clear notice naming the cache command (`./bin/tracker setup-assets`) alongside the raw Mermaid source while keeping the rest of the page fully functional.

### 4.4 Expandable task table

Directly below the DAG sits the phase task table, ordered deterministically by each phase's rational `order` key with permanent `id` as tie-breaker:

- **Collapsed row columns:**
  1. **Status light:** Colored indicator dot matching the legend (`in-progress` blue, `ready` amber, `waiting` red, `deferred` purple, `complete` green) with an accessible status label.
  2. **Phase ID:** Permanent three-word phase slug in monospace (plus an unobtrusive `next` tag when canonical state is `next`).
  3. **Short description:** The phase's `title` from `plan/phases/<id>.md` frontmatter.
- **Click-to-expand detail panel:** Clicking anywhere on a row (or pressing Enter/Space when focused, with proper `aria-expanded` semantics) toggles an inline detail drawer showing structured information read directly from `plan/`:
  - Lifecycle metadata: derived status, canonical event state, owner (if any), parent phase (if any), `depends_on` list (with live status lights and clickable links that jump to each dependency row), `informs` list, rational `order`, and latest event reason and timestamp.
  - Phase narrative sections from `plan/phases/<id>.md`: Goal, Deliverables, Acceptance criteria, Brief refs, and Out of scope—rendered cleanly to sanitized HTML with strict escaping (zero raw HTML or script passthrough).

### 4.5 Live refresh

Open browser tabs subscribe to a lightweight Server-Sent Events endpoint (`/events`) backed by a monotonic projection revision token (with graceful reconnection on sleep/network switch). Whenever `plan/` changes and the tracker refreshes, connected desktop and Tailnet mobile browsers fetch the updated JSON payload and re-render in place—preserving expanded row IDs, active legend filters, and (when the DAG topology is unchanged) the user's current pan/zoom transform.

## 5. Zeroconf networking, port persistence, and Tailnet behavior

### 5.1 Port selection and persistence

- All checkout-local tracker state lives under `.kickoff/tracker/` (already gitignored and already excluded from Dropbox syncing by the repository toolchain initializer):
  - `.kickoff/tracker/config.json` — persisted port (`port`), bind policy (`auto` default, or `loopback`), and schema version.
  - `.kickoff/tracker/server.json` — active daemon PID, process start verification token, bound addresses, advertised loopback and Tailnet URLs, and startup UTC timestamp.
  - `.kickoff/tracker/server.lock` — advisory file lock serializing start/stop/refresh transitions.
  - `.kickoff/tracker/snapshot.json` — latest atomically written projection from `plan/` (revision digest + structured phase/DAG data).
  - `.kickoff/tracker/assets/mermaid-<version>.min.js` — cached, SHA-256-verified Mermaid.js bundle.
- On first run when `.kickoff/tracker/config.json` has no persisted port, the selector chooses a random unoccupied high-numbered TCP port in `49152–65535` (explicitly excluding any project-reserved ports such as `18080` and `3017`), verifies bindability on the actual target bind address(es), and writes `config.json` atomically before starting the server.
- Subsequent runs reuse that persisted port so bookmarked URLs on phones, tablets, and browsers stay stable for the life of the checkout. Separate clones or worktrees on the same machine each hold their own `.kickoff/tracker/config.json` and therefore never collide.
- If the persisted port is later occupied by an unrelated process, the server fails closed with a clear diagnostic naming the conflicting port and offers `./bin/tracker rebind` to explicitly pick and persist a fresh unoccupied port rather than silently drifting the bookmark URL.

### 5.2 Tailnet detection and dual-socket binding

- Tailnet detection probes the local Tailscale CLI (`tailscale status --json`, with an injectable test seam so tests never query the live host). Detection succeeds only when `BackendState == "Running"` and a valid Tailscale IP in `100.64.0.0/10` (and optional Tailscale IPv6 `fd7a:115c:a1e0::/48`) is present on the host.
- **When on a tailnet:** The server opens listening sockets bound strictly to `127.0.0.1:<port>` **and** `<tailscale-ipv4>:<port>` (plus `<tailscale-ipv6>:<port>` when available). It **never** binds `0.0.0.0` or `::`, so devices on an untrusted local Wi-Fi or LAN cannot reach it. It advertises `http://<magicdns-dnsname>:<port>/` (stripping any trailing dot from `Self.DNSName`, falling back to `http://<tailscale-ipv4>:<port>/` when MagicDNS is unset) as the primary URL, alongside `http://127.0.0.1:<port>/`.
- **When not on a tailnet** (Tailscale absent, logged out, stopped, or `bind: loopback` configured): The server binds strictly to `127.0.0.1:<port>` and advertises `http://127.0.0.1:<port>/`.
- **Strict containment boundary:** The tracker never executes `tailscale serve`, `tailscale funnel`, firewall mutations, or ACL changes. It serves strictly read-only HTTP (`GET`/`HEAD`) over Tailscale's private WireGuard tunnel; terminating the daemon immediately closes the socket.
- **Distinction from documentation previews:** Existing software-documentation preview guidance restricts mdBook preview to loopback and forbids implicit Tailnet route changes. The tracker's direct private-Tailscale-IP bind is a separate, explicitly ratified capability that still honors the zero-route-mutation, zero-Funnel, zero-LAN-exposure boundary. Projects or operators that prefer loopback-only or disabled mode can set `tracker.mode: loopback` or `tracker.mode: disabled` in `kickoff.yaml` (or `AGENTIC_STARTER_TRACKER=off` in environment).

## 6. Daemon lifecycle, methodology integration, and asset caching

### 6.1 CLI and background daemon (`./bin/tracker`)

A deterministic executable `./bin/tracker` (backed by `lib/agentic_starter/tracker.py` and `lib/agentic_starter/tracker_server.py`, invoked through `./bin/python`) owns all tracker operations:

- `./bin/tracker start` — ensures `.kickoff/tracker/` is initialized, primes the projection from `plan/`, ensures the background daemon is running on the persisted port, and prints the active Tailnet and loopback URLs.
- `./bin/tracker stop` — verifies the recorded PID belongs to this checkout's tracker daemon (matching command/token before signaling), sends `SIGTERM`, waits for clean shutdown, and removes `server.json`.
- `./bin/tracker status` — reports running/stopped state, PID, persisted port, bound interfaces, URLs, phase counts by derived status, Mermaid cache state, and last refresh timestamp.
- `./bin/tracker open` — ensures the server is running and opens the Tailnet URL (or loopback URL if off-tailnet) in the default browser.
- `./bin/tracker refresh` — re-projects `plan/` into `snapshot.json` and signals any running server to push an SSE update (without failing if stopped, or auto-starting when active-by-default is enabled).
- `./bin/tracker rebind` — stops the current server if running, picks and persists a new unoccupied high port, and restarts.
- `./bin/tracker setup-assets` — downloads the pinned Mermaid.js release into `.kickoff/tracker/assets/`, verifies its exact SHA-256 digest, and atomically installs it.

The HTTP server uses Python stdlib (`http.server.ThreadingHTTPServer` plus a small multi-socket select/thread listener for dual loopback + Tailscale binding) with zero new runtime dependencies. Static frontend files (`index.html`, `app.js`, `app.css`) ship under `lib/agentic_starter/tracker_assets/` and are served with `Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'` (allowing Mermaid's inline SVG styles while keeping scripts strictly `'self'`).

### 6.2 Automatic refresh from methodology tools

Because the tracker is active by default and `plan/` is its source of truth, every methodology command that creates, reorders, or transitions a phase triggers a fast, idempotent `tracker.on_plan_changed(root)` hook right after the authoritative write succeeds:

- `bin/multioperator add` (new phase definition + genesis event)
- `bin/multioperator order` (rational order key change)
- `bin/multioperator event` (state transition including `next`, `in-progress`, `deferred`, `completed`, un-deferral, and handoff)
- `bin/multioperator render` (disposable view regeneration)
- `bin/kickoff-evidence close` (when publishing phase completion events)
- `kickoff` skill start/park/close workflows (surfacing the active tracker URL in operator reports)

**Non-blocking failure isolation:** When invoked automatically by `multioperator` or `kickoff`, `on_plan_changed` always writes the updated `snapshot.json` first and then attempts to start or notify the daemon. If daemon startup is disabled (`AGENTIC_STARTER_TRACKER=off` or `tracker.mode: disabled`) or blocked by a sandbox/CI network restriction, the hook emits a single concise warning to stderr and returns without failing the parent `multioperator` or `kickoff` command. Direct `./bin/tracker start|stop|rebind|setup-assets` invocations still fail closed with nonzero exit codes on errors.

**Test suite isolation:** Automated test harnesses set `AGENTIC_STARTER_TRACKER=off` by default (just as telemetry state is redirected in `tests/conftest.py`), preventing unit tests from spawning lingering background daemons or probing the live host Tailscale interface. Dedicated tracker tests inject fake port probers, fake Tailscale status outputs, and isolated temporary checkouts and clean up every started test server deterministically.

### 6.3 Offline Mermaid.js pin and cache

- Pin one exact Mermaid.js ESM/UMD browser bundle version, upstream source URL, license note, and SHA-256 checksum in `lib/agentic_starter/tracker_assets/mermaid-pin.json` (with the upstream MIT license and pin metadata recorded under `docs/`).
- `./bin/setup` runs `./bin/tracker setup-assets --best-effort` (or installs if absent and online) so newly set-up checkouts immediately hold the verified local bundle in `.kickoff/tracker/assets/` without failing offline setups.
- The first `./bin/tracker start` also attempts to populate the cache if absent, verifying the exact SHA-256 digest before placing the file and failing over gracefully to the offline notice + raw Mermaid source fallback when offline.
- Pan, zoom, pinch, fit, and scale are implemented directly in `lib/agentic_starter/tracker_assets/app.js` using standard SVG `transform` matrix math and Pointer/Wheel/Touch events—no second JavaScript dependency is required.

## 7. Implementation plan for Starter

Adding the tracker to Starter is methodology work routed through Starter's primary one-shot methodology path, broken into six coherent, verifiable workstreams that can land in one qualified batch or sequenced incremental commits:

### Workstream 1 — Canonical `deferred` phase state in `multioperator`

- Update `lib/agentic_starter/multioperator.py` to add `deferred` to canonical phase states and enforce the transition table (`not-started`/`next`/`in-progress` → `deferred`; `deferred` → `not-started`/`next`; `completed` terminal).
- Update `multioperator select` to skip `deferred` phases and block selection of any phase whose `depends_on` includes a `deferred` phase.
- Update `multioperator render` (`.collaboration-views/PLAN.md`) and `bin/check-catalogs` so `deferred` renders cleanly and passes all ledger validation checks.
- Add/admit unit proofs in `tests/test_multioperator.py` covering `deferred` transitions, un-deferral, selection exclusion, dependency blocking by deferred phases, and invalid `completed` → `deferred` refusal.

### Workstream 2 — Tracker projection engine (`lib/agentic_starter/tracker.py`)

- Implement read-only loading of `plan/phases/*.md` and `plan/events/*.json` reusing `multioperator`'s canonical parser and validator so the tracker and CLI can never disagree about state, order, or dependencies.
- Implement the derived five-status classifier (`in-progress`, `ready`, `waiting`, `deferred`, `complete`), legend counter, and deterministic rational-order sorting.
- Implement Mermaid `flowchart TD` generation including only `in-progress`, `ready`, and `waiting` nodes and their connecting dependency edges, with strict identifier/label escaping and status class definitions.
- Implement zero-config project title resolution (`kickoff.yaml` `project.short_title`/`project.full_title` with directory basename and `briefs/BRIEF.md`/`README.md` H1 fallbacks) and Markdown-to-safe-HTML section extraction for expandable row details.
- Add unit proofs in `tests/test_tracker.py` covering all five statuses, dependency-derived `ready` vs. `waiting`, exclusion of `deferred` and `complete` from the DAG, `next` badge preservation, escaping against HTML/Mermaid injection, title fallbacks, and empty/malformed plans.

### Workstream 3 — Offline Mermaid.js cache and interactive frontend

- Select and pin an exact Mermaid.js release (`mermaid-pin.json` with exact SHA-256 digest and license pin under `docs/`), and implement the hash-verified downloader (`setup-assets`) writing atomically into `.kickoff/tracker/assets/`.
- Author `lib/agentic_starter/tracker_assets/index.html`, `app.css`, and `app.js` implementing:
  - Automatic light/dark color-mode adaptation (`prefers-color-scheme`, `color-scheme: light dark`, high-contrast theme tokens for all five status colors, and live Mermaid theme re-rendering on system theme changes).
  - Header with short title, full title, and full filesystem path.
  - Five-status color legend with counts and interactive table filtering.
  - Mermaid DAG rendering with Fit, 100%, `+`/`-`, scale readout, pointer-anchored scroll zoom, two-finger touch & trackpad pinch zoom, drag pan, node-to-row jump, and offline/empty-plan fallback.
  - Expandable task table (status light, ID, short description; click/keyboard expand for metadata, clickable dependencies, and phase sections).
  - SSE live-reload client preserving UI state across updates.
- Add proofs verifying SHA-256 mismatch refusal, offline fallback markup, CSP headers, and zero external network URLs in served HTML/CSS/JS.

### Workstream 4 — Zeroconf port persistence, Tailnet binding, and `./bin/tracker` daemon

- Implement `lib/agentic_starter/tracker_server.py` and the `./bin/tracker` executable (`start`, `stop`, `status`, `open`, `refresh`, `rebind`, `setup-assets`).
- Implement persisted random high-port selection (`49152–65535`, avoiding reserved ports, atomic `.kickoff/tracker/config.json`) and explicit conflict refusal + `rebind`.
- Implement `tailscale status --json` detection (with injectable test seam) and dual-socket binding to `127.0.0.1` + Tailscale IP only (asserting `0.0.0.0` is never bound and `tailscale serve`/`funnel` are never invoked).
- Implement detached daemon management with `.kickoff/tracker/server.lock`, PID + process-identity verification before `SIGTERM`, clean stale-PID recovery, and `/events` SSE broadcast on refresh.
- Add integration proofs in `tests/test_tracker_server.py` covering first-run port persistence, restart port stability, conflict refusal and rebind, Tailnet vs. loopback-only URL selection, dual-bind isolation, live SSE refresh, and clean daemon teardown.

### Workstream 5 — Methodology tool hooks and configuration

- Wire non-blocking `tracker.on_plan_changed(root)` into `multioperator` mutations (`add`, `order`, `event`, `render`) and `kickoff-evidence close`.
- Update `kickoff` skill resources (`preflight.md`, `close.md`, `recovery.md`) to surface the active tracker URL and reflect `deferred` state awareness.
- Extend `kickoff.yaml` validation in `bin/kickoff-config` to recognize optional `project` (`short_title`, `full_title`) and `tracker` (`mode: auto|loopback|disabled`) sections while preserving comments and unknown extensions.
- Hook `./bin/setup` to prime the pinned Mermaid cache when online without failing offline checkouts, and configure `tests/conftest.py` to disable auto-daemon spawning during unrelated tests.

### Workstream 6 — Policies, documentation, transfer scaffolding, and verification

- Amend the phase-status policy for the `deferred` lifecycle state and author a dedicated tracker policy (or section) defining the single-source-of-truth contract, active-by-default behavior, private Tailnet-IP bind boundary, and test/CI isolation.
- Update `bin/README.md`, `AGENTS.md` (staying within the 20,480-byte root budget), `stamp`, `teach`, `learn`, `briefs/agentic-bootstrap.md`, and `manual/` chapters so stamped and taught projects receive the tracker automatically with their own `short_title` and `full_title` seeded.
- Admit all new proofs through `./bin/test-governance admit` with planted defects, run `./bin/check-anonymization.sh`, and qualify the complete tree with bare `./bin/check all`.
- Perform operator visual and perceptual acceptance (human-only): inspect the rendered tracker in both light and dark color modes on desktop and on a second Tailnet device (phone or tablet), exercising fit, zoom, pinch, drag-pan, row expand/collapse, legend filtering, and live reload across a real `multioperator` state change.

## 8. Open details to settle at implementation time

- **Exact Mermaid.js version and hash:** Pin the current stable Mermaid.js v11.x browser build and verify its SHA-256 digest and MIT license text at implementation time.
- **Parent/child visual presentation:** Decide during Workstream 2 whether child phases (`parent != null`) render indented under their parent in the task table (with a parent badge in the detail drawer) or flat in rational `order` with a parent chip, while keeping DAG edges strictly `depends_on`.
- **Optional `tracker` configuration placement:** Confirm whether `project.short_title`, `project.full_title`, and `tracker.mode` live directly in `kickoff.yaml` (one fewer root file) or in a dedicated `tracker.toml`.
- **Daemon idle lifecycle:** Confirm whether the background server stays running indefinitely until `./bin/tracker stop` or reboot (simplest and matches always-reachable Tailnet bookmarks), or optionally supports a configurable idle timeout.
