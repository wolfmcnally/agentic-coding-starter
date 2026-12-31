"""Unit proofs for the read-only phase tracker projection and offline Mermaid cache."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "lib"))

from agentic_starter import multioperator, tracker  # noqa: E402


def _seed_synthetic_repo(root: Path, *, with_kickoff_titles: bool = False) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    (root / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
    (root / "briefs").mkdir(parents=True, exist_ok=True)
    (root / "briefs" / "BRIEF.md").write_text(
        "---\ntitle: Demo\ndate: 2026-12-30\nstatus: draft\nscope: Demo.\n---\n\n"
        "# Synthetic Project Full Title\n\nBody.\n",
        encoding="utf-8",
    )
    (root / "collaboration").mkdir(parents=True, exist_ok=True)
    (root / "collaboration" / "manifest.json").write_text(
        json.dumps(
            {
                "format": multioperator.FORMAT,
                "adopted": True,
                "mode": "fresh",
                "original_log_bytes": 0,
                "original_log_sha256": hashlib.sha256(b"").hexdigest(),
            }
        ),
        encoding="utf-8",
    )
    (root / "log" / "entries").mkdir(parents=True, exist_ok=True)
    (root / "plan" / "phases").mkdir(parents=True, exist_ok=True)
    (root / "plan" / "events").mkdir(parents=True, exist_ok=True)
    if with_kickoff_titles:
        (root / "kickoff.yaml").write_text(
            "version: 1\n"
            "project:\n"
            "  short_title: syn\n"
            "  full_title: Configured Synthetic Full Title\n",
            encoding="utf-8",
        )

    phases = [
        ("alpha-done-phase", "Completed foundation", "1", [], "completed", None, None),
        (
            "beta-active-phase",
            "Active core build",
            "2",
            ["alpha-done-phase"],
            "in-progress",
            "op",
            "claim-1",
        ),
        (
            "gamma-ready-phase",
            "Queued next slice",
            "3",
            ["alpha-done-phase"],
            "next",
            "op",
            None,
        ),
        (
            "delta-deferred-phase",
            "Deferred experiment",
            "4",
            [],
            "deferred",
            None,
            None,
        ),
        (
            "epsilon-waiting-active",
            "Waits on active and ready",
            "5",
            ["beta-active-phase", "gamma-ready-phase"],
            "not-started",
            None,
            None,
        ),
        (
            "zeta-deferred-dependent",
            "Deferred downstream of deferred",
            "6",
            ["delta-deferred-phase"],
            "deferred",
            None,
            None,
        ),
    ]
    for index, (pid, title, order, deps, state, owner, claim) in enumerate(phases, start=1):
        (root / "plan" / "phases" / f"{pid}.md").write_text(
            "---\n"
            f"id: {pid}\n"
            f"title: {title}\n"
            f"order: '{order}'\n"
            "parent: null\n"
            f"depends_on: {json.dumps(deps)}\n"
            "informs: []\n"
            "---\n\n"
            f"# {title}\n\n"
            "## Goal\n\n"
            f"Deliver `{pid}` with **clarity**.\n\n"
            "## Deliverables\n\n"
            "- Item one\n"
            "- Item two\n",
            encoding="utf-8",
        )
        ev_id = f"{index:032x}"
        event: dict[str, object] = {
            "id": ev_id,
            "phase": pid,
            "previous": None,
            "from": None,
            "state": state,
            "owner": owner,
            "writer": "op",
            "reason": f"Genesis {state}",
        }
        if claim:
            event["claim"] = claim
        (root / "plan" / "events" / f"{ev_id}.json").write_text(json.dumps(event), encoding="utf-8")
    return root


def test_projection_derives_five_statuses_and_omits_deferred_and_complete_from_dag(
    tmp_path: Path,
) -> None:
    root = _seed_synthetic_repo(tmp_path / "demo-checkout")
    snap = tracker.project_plan(root)

    assert snap["counts"] == {
        "in-progress": 1,
        "ready": 1,
        "waiting": 1,
        "deferred": 2,
        "complete": 1,
        "total": 6,
    }, f"WRONG STATUS COUNTS: {snap['counts']}"

    by_id = {p["id"]: p for p in snap["phases"]}
    assert (
        by_id["alpha-done-phase"]["status"] == "complete"
        and by_id["beta-active-phase"]["status"] == "in-progress"
        and by_id["gamma-ready-phase"]["status"] == "ready"
        and by_id["gamma-ready-phase"]["is_next"] is True
        and by_id["delta-deferred-phase"]["status"] == "deferred"
        and by_id["epsilon-waiting-active"]["status"] == "waiting"
        and by_id["zeta-deferred-dependent"]["status"] == "deferred"
    ), "DERIVED STATUSES WRONG"

    dag = snap["dag"]
    assert dag["included_ids"] == [
        "beta-active-phase",
        "gamma-ready-phase",
        "epsilon-waiting-active",
    ], f"DAG INCLUDED DEFERRED OR COMPLETE PHASES: {dag['included_ids']}"
    # Every DAG node with no in-DAG predecessor must be in-progress or ready (never waiting).
    included_set = set(dag["included_ids"])
    for pid in dag["included_ids"]:
        in_dag_deps = [d for d in by_id[pid]["depends_on"] if d in included_set]
        if not in_dag_deps:
            assert by_id[pid]["status"] in {"in-progress", "ready"}, (
                f"WAITING NODE WITHOUT ACTIONABLE PREDECESSOR: {pid}"
            )
    assert dag["edge_count"] == 2, f"UNEXPECTED DAG EDGE COUNT: {dag['edge_count']}"
    assert (
        "p_beta_active_phase --> p_epsilon_waiting_active" in dag["mermaid_light"]
        and "p_gamma_ready_phase --> p_epsilon_waiting_active" in dag["mermaid_light"]
        and "alpha-done-phase" not in dag["mermaid_light"]
        and "delta-deferred-phase" not in dag["mermaid_light"]
        and "zeta-deferred-dependent" not in dag["mermaid_light"]
        and dag["mermaid_light"] != dag["mermaid_dark"]
    ), "MERMAID DAG EDGES OR THEME CLASSDEFS WRONG"

    variants = dag["variants"]
    assert (
        variants["deferred"]["included_ids"]
        == [
            "beta-active-phase",
            "gamma-ready-phase",
            "delta-deferred-phase",
            "epsilon-waiting-active",
            "zeta-deferred-dependent",
        ]
        and "p_delta_deferred_phase --> p_zeta_deferred_dependent"
        in variants["deferred"]["mermaid_light"]
        and "alpha-done-phase" not in variants["deferred"]["mermaid_light"]
    ), f"DEFERRED DAG VARIANT WRONG: {variants['deferred']}"
    assert (
        variants["complete"]["included_ids"]
        == [
            "alpha-done-phase",
            "beta-active-phase",
            "gamma-ready-phase",
            "epsilon-waiting-active",
        ]
        and "p_alpha_done_phase --> p_beta_active_phase" in variants["complete"]["mermaid_light"]
        and "delta-deferred-phase" not in variants["complete"]["mermaid_light"]
    ), f"COMPLETE DAG VARIANT WRONG: {variants['complete']}"
    assert len(variants["all"]["included_ids"]) == 6, (
        f"ALL DAG VARIANT WRONG: {variants['all']['included_ids']}"
    )


def test_projection_escapes_html_and_mermaid_and_resolves_titles(
    tmp_path: Path,
) -> None:
    root = _seed_synthetic_repo(tmp_path / "fallback-dir", with_kickoff_titles=False)
    fallback_snap = tracker.project_plan(root)
    assert fallback_snap["project"]["short_title"] == "fallback-dir", "SHORT TITLE FALLBACK WRONG"
    assert fallback_snap["project"]["full_title"] == "Synthetic Project Full Title", (
        "FULL TITLE FALLBACK WRONG"
    )
    assert fallback_snap["project"]["path"] == str(root.resolve()), "PROJECT PATH WRONG"

    configured = _seed_synthetic_repo(tmp_path / "configured-dir", with_kickoff_titles=True)
    phase_file = configured / "plan" / "phases" / "beta-active-phase.md"
    phase_file.write_text(
        "---\n"
        "id: beta-active-phase\n"
        "title: Active core build\n"
        "order: '2'\n"
        "parent: null\n"
        "depends_on: [alpha-done-phase]\n"
        "informs: []\n"
        "---\n\n"
        "## Goal\n\n"
        "Guard against <script>alert(1)</script> and [bad](javascript:alert(2)).\n",
        encoding="utf-8",
    )
    snap = tracker.project_plan(configured)
    assert snap["project"]["short_title"] == "syn", "EXPLICIT SHORT TITLE IGNORED"
    assert snap["project"]["full_title"] == "Configured Synthetic Full Title", (
        "EXPLICIT FULL TITLE IGNORED"
    )
    beta = next(p for p in snap["phases"] if p["id"] == "beta-active-phase")
    goal_html = beta["sections"][0]["html"]
    assert (
        "<script>" not in goal_html
        and "&lt;script&gt;alert(1)&lt;/script&gt;" in goal_html
        and 'href="javascript:' not in goal_html
    ), f"UNSAFE HTML OR JAVASCRIPT LINK PASSED THROUGH: {goal_html}"


def test_mermaid_asset_cache_refuses_sha256_mismatch_and_caches_valid_bundle(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "asset-repo"
    root.mkdir()
    good_bytes = b"window.mermaid = { render: async () => ({ svg: '<svg/>' }) };\n"
    good_sha = hashlib.sha256(good_bytes).hexdigest()
    monkeypatch.setattr(
        tracker,
        "mermaid_pin",
        lambda: {
            "version": "13.0.0-test",
            "url": "https://example.invalid/mermaid.min.js",
            "sha256": good_sha,
            "license": "MIT",
        },
    )

    with pytest.raises(tracker.TrackerError, match="sha256 mismatch"):
        tracker.ensure_mermaid_asset(root, downloader=lambda _url: b"corrupted-payload")

    cache_file = tracker.mermaid_cache_path(root)
    assert not cache_file.exists(), "CORRUPTED MERMAID PAYLOAD WAS WRITTEN TO CACHE"

    result = tracker.ensure_mermaid_asset(root, downloader=lambda _url: good_bytes)
    assert (
        result["cached"] is True
        and result["sha256"] == good_sha
        and cache_file.read_bytes() == good_bytes
    ), "VALID MERMAID PAYLOAD WAS NOT CACHED ATOMICALLY"


def test_frontend_assets_have_no_external_urls_and_support_color_mode() -> None:
    index_html = (tracker.ASSETS_DIR / "index.html").read_text(encoding="utf-8")
    app_css = (tracker.ASSETS_DIR / "app.css").read_text(encoding="utf-8")
    app_js = (tracker.ASSETS_DIR / "app.js").read_text(encoding="utf-8")

    for name, content in (("index.html", index_html), ("app.css", app_css)):
        assert "http://" not in content and "https://" not in content, (
            f"EXTERNAL NETWORK URL IN {name}"
        )
    js_without_svg_ns = app_js.replace("http://www.w3.org/2000/svg", "")
    assert "http://" not in js_without_svg_ns and "https://" not in js_without_svg_ns, (
        "EXTERNAL NETWORK URL IN app.js"
    )
    assert (
        'name="color-scheme" content="light dark"' in index_html
        and "@media (prefers-color-scheme: dark)" in app_css
        and 'matchMedia("(prefers-color-scheme: dark)")' in app_js
        and 'removeAttribute("style")' not in app_js
        and 'getAttribute("data-id")' in app_js
        and 'id="dag-show-deferred"' in index_html
        and 'id="dag-show-complete"' in index_html
        and "localStorage" in app_js
    ), "ADAPTIVE LIGHT/DARK COLOR MODE, MERMAID V13 STYLE, OR DAG TOGGLES BROKEN"
