# Command Reference

Repository wrappers own runtime selection and checks. Run commands from the checkout; the core wrappers also resolve their own location when invoked elsewhere.

| Command | Result |
|---|---|
| `./bin/setup` | Provisions the pinned runtime and locked dependencies and probes the real tools. |
| `./bin/python` | Runs Python from the same environment used by the checks. |
| `./bin/test` | Runs the example and methodology tests. Additional arguments select focused tests. |
| `./bin/test --vital` | Runs the locally admitted fast proof families. |
| `./bin/test --changed-from REF` | Selects proof families affected by the diff, widening to full when uncertain. |
| `./bin/check all` | Runs lint, formatting verification, tests, and policy checks; captures a bound full-gate receipt. |
| `./bin/docs setup` | Uses exact installed documentation tools or installs them under ignored repository-local runtime storage. |
| `./bin/docs build` | Builds and validates the curated manual without opening a browser. |
| `./bin/docs check` | Runs the same publication-input, build, output and link checks. |
| `./bin/docs` | Builds and opens the local manual. |
| `./bin/docs serve` | Builds, opens, and serves a loopback-only foreground preview. Ctrl-C stops it. |
| `./bin/docs deploy` | Requests publication of the latest validated, clean, pushed release candidate through the approved workflow. |
| `./bin/docs deploy continuous on` | Enables push deployment for the configured release branch using repository variables. |
| `./bin/docs deploy continuous off` | Disables push deployment; manual deployment remains usable. |
| `./bin/docs verify` | Probes the configured HTTPS site, deep pages, assets, search and private-path exclusions. |
| `./bin/kickoff-config show` | Displays maintained orchestration, strategist, and model-routing settings. |
| `./bin/kickoff-config set-strategist …` | Updates `strategist` settings (`auto_after_kickoff`, `model`, `effort`) in `kickoff.yaml`. |
| `./bin/kickoff-tree-id` | Identifies the current candidate. |
| `./bin/test-governance validate` | Checks the local proof inventory and its evidence. |
| `./bin/test native …` | Runs a declared native selection. The experimental verification workflow is opt-in. |
| `./bin/test-governance reassess` | Shows current coverage chains, measured profiles and pending reviews. |
| `./bin/test-governance compare --input-json FILE` | Compares supplied member records with a family decision offline. |
| `./bin/lessons validate` | Validates the lessons ledger. |
| `./bin/lessons candidates` | Reports lessons ready for operator consideration. |
| `./bin/install-hooks` | Opts the checkout into the tracked Git hooks. |
| `./bin/check-hooks-installed` | Distinguishes not opted in from a broken hook installation. |
| `./bin/tracker start` | Starts the background phase tracker on its persisted unoccupied high port and prints its Tailnet and loopback URLs. |
| `./bin/tracker status` | Reports tracker running state, port, bound URLs, derived phase counts, and local Mermaid cache status. |
| `./bin/tracker open` | Ensures the phase tracker is running and opens its primary URL in the browser. |
| `./bin/tracker stop` | Verifies the checkout's daemon PID and stops the phase tracker cleanly. |
| `./bin/tracker rebind` | Picks and persists a fresh unoccupied high port and restarts the phase tracker. |
| `./bin/tracker setup-assets` | Downloads and SHA-256-verifies the pinned offline Mermaid.js bundle into ignored `.kickoff/tracker/assets/`. |

`bin/README.md` in the source repository is the complete deterministic-command catalog. Use a command's `--help` before selecting a less common operation.

## Runtime overrides

`TOOLCHAIN_PYTHON` is an authoritative absolute interpreter-path override for deliberate runtime testing. Invalid or failed overrides refuse; the wrapper does not silently switch to another interpreter. Normal use follows the committed managed runtime pin.

## Documentation pins

`documentation.toml` selects mdBook 0.4.50 and mdbook-admonish 1.19.0. Setup uses exact versions and Cargo's locked dependency graph. It leaves global tools unchanged. Missing Rust/Cargo is reported as a prerequisite rather than silently installing a global toolchain.

## Phase tracker

`./bin/tracker` is active by default and projects `plan/` read-only into an adaptive light/dark browser view. On first run for a checkout it selects and persists an unoccupied high port under ignored `.kickoff/tracker/config.json`, caches a pinned SHA-256-verified Mermaid 13.0.0 bundle under `.kickoff/tracker/assets/`, and starts a detached background daemon that refreshes live whenever `multioperator` updates `plan/`. When Tailscale is running, the server binds strictly to loopback (`127.0.0.1`) and the host's private Tailscale IP(s), serving over WireGuard without `tailscale serve`, Funnel, or wildcard (`0.0.0.0`/`::`) listeners. Set `tracker.mode: loopback` or `tracker.mode: disabled` in `kickoff.yaml` (or `AGENTIC_STARTER_TRACKER=off`) to restrict or disable it.
