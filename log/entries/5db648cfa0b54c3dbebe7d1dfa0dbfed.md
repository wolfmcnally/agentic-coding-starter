---
{"at": "2026-12-31T01:40:18.101994+00:00", "body_sha256": "820e2c8cd5ba0855c999364fffcc9be7c19edf86c2991f7ab39db752c3c0a324", "id": "5db648cfa0b54c3dbebe7d1dfa0dbfed", "previous": "fc13404196034cf599091e887d872050", "sequence": 9, "writer": "operator"}
---
## 2026-12-31 01:40 — END — METHODOLOGY Preserve Mermaid v13 SVG CSS variables and data-id node clicks

During live testing of the synthetic demo tracker, the operator reported that dependency edges were not visible in the Mermaid DAG. Live Playwright inspection against the demo server revealed two Mermaid 13.0.0 DOM details: (1) Mermaid v13 declares its theme variables (`--_l`, `--_sw`, `--_ah`, `--_ff`, `--_fs`) on the root `<svg style="...">` attribute, so `svgEl.removeAttribute("style")` deleted every edge stroke and arrowhead fill (`stroke: none`, `fill: none`); and (2) Mermaid v13 puts the node identifier in `data-id` on `<g class="node">` rather than only in `id`.

### Scope and result

Updated `lib/agentic_starter/tracker_assets/app.js` to set `svgEl.style.maxWidth = "none"` instead of removing the entire `style` attribute, and to check `nodeGroup.getAttribute("data-id")` first in `resolvePhaseFromNodeElement`. Extended `tests/test_tracker.py::test_frontend_assets_have_no_external_urls_and_support_color_mode` with a regression guard and witnessed the modification via `./bin/test-governance admit`. Verified both dark and light modes visually in Playwright (edges, arrowheads, contrast, and node-click row expansion all confirmed working). Exclusions honored: local commit only, no push.

### Implementation candidate and checks

Implementation candidate before close bookkeeping: `sha256:dea496019fe380a3d2431f55fc9086584d244c64f92c2d9c1355efeb56a821ea`.

- Live Playwright check (light and dark schemes): verified `edgeStroke`, `edgeStrokeWidth: 2px`, `arrowFill`, `NODE CLICK EXPANDED: true`, and visually inspected both full-page screenshots.
- `./bin/test-governance admit` — modified proof witnessed red and recorded.
- Bare `./bin/check all` runs after this tracked close entry before local commit.

### Changed paths

- `lib/agentic_starter/tracker_assets/app.js` — preserve Mermaid v13 `svg.style` custom properties and resolve node clicks via `data-id`.
- `tests/test_tracker.py`, `tests/proof-plants.json`, `reports/test-governance/starter-reset.jsonl`, `reports/test-governance/starter-witnesses.jsonl` — regression guard and witnessed proof modification.
- This immutable close entry under `log/entries/`.

### Delivery and remaining human criteria

Delivery: restricted: "Only commit, don't push while we test and iterate."

Remaining human criteria: operator confirmation in their own browser(s) across desktop and Tailnet mobile/tablet.

Lessons:
- Mermaid v13 defines edge stroke and arrowhead CSS custom properties (--_l, --_sw, --_ah) in the root SVG inline style attribute; never clear svg.style wholesale, and inspect rendered DOM in a real browser (Playwright) before handing off a visual feature.
