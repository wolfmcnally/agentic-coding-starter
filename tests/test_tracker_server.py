"""Integration and unit proofs for tracker port persistence, Tailnet bind, and daemon."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "lib"))

from agentic_starter import multioperator, tracker_server  # noqa: E402
from test_tracker import _seed_synthetic_repo  # noqa: E402


def test_tailnet_detection_and_bind_plan_never_bind_wildcard(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _seed_synthetic_repo(tmp_path / "tailnet-repo")
    monkeypatch.delenv(tracker_server.TRACKER_ENV_DISABLE, raising=False)

    running_payload = {
        "BackendState": "Running",
        "TailscaleIPs": ["100.64.12.34", "fd7a:115c:a1e0::1234", "192.168.1.50"],
        "Self": {
            "DNSName": "dev-box.example-tailnet.ts.net.",
            "TailscaleIPs": ["100.64.12.34", "fd7a:115c:a1e0::1234"],
        },
    }
    parsed = tracker_server.parse_tailscale_status(running_payload)
    assert (
        parsed["connected"] is True
        and parsed["ipv4"] == "100.64.12.34"
        and parsed["ipv6"] == "fd7a:115c:a1e0::1234"
        and parsed["dns_name"] == "dev-box.example-tailnet.ts.net"
    ), f"TAILSCALE STATUS PARSING FAILED: {parsed}"

    plan = tracker_server.resolve_bind_plan(root, tailnet_info=parsed)
    assert plan["required_addresses"] == ["127.0.0.1", "100.64.12.34"], (
        f"UNEXPECTED REQUIRED BIND ADDRESSES: {plan['required_addresses']}"
    )
    assert "0.0.0.0" not in plan["required_addresses"] and "::" not in plan["optional_addresses"], (
        "WILDCARD BIND ADDRESS ADMITTED"
    )
    urls = tracker_server.advertised_urls(54321, parsed, plan["required_addresses"])
    assert (
        urls["tailnet_url"] == "http://dev-box.example-tailnet.ts.net:54321/"
        and urls["primary_url"] == "http://dev-box.example-tailnet.ts.net:54321/"
        and urls["loopback_url"] == "http://127.0.0.1:54321/"
    ), f"TAILNET URL SELECTION WRONG: {urls}"

    stopped = tracker_server.parse_tailscale_status({"BackendState": "Stopped"})
    loopback_plan = tracker_server.resolve_bind_plan(root, tailnet_info=stopped)
    assert loopback_plan["required_addresses"] == ["127.0.0.1"], (
        "OFF-TAILNET DID NOT FALL BACK TO LOOPBACK ONLY"
    )


def test_port_persists_across_restarts_and_rebind_allocates_fresh_port(
    tmp_path: Path,
) -> None:
    root = tmp_path / "port-repo"
    root.mkdir()
    occupied = {50000}

    def fake_probe(_addr: str, port: int) -> bool:
        return port not in occupied

    first = tracker_server.load_or_create_port(root, ["127.0.0.1"], probe=fake_probe)
    assert tracker_server.PORT_MIN <= first <= tracker_server.PORT_MAX, (
        f"PORT OUT OF HIGH RANGE: {first}"
    )
    assert first not in tracker_server.RESERVED_PORTS, "RESERVED PORT CHOSEN"

    second = tracker_server.load_or_create_port(root, ["127.0.0.1"], probe=fake_probe)
    assert second == first, f"PERSISTED PORT DRIFTED: {first} -> {second}"

    occupied.add(first)
    rebound = tracker_server.load_or_create_port(root, ["127.0.0.1"], rebind=True, probe=fake_probe)
    assert rebound != first and tracker_server.PORT_MIN <= rebound <= tracker_server.PORT_MAX, (
        f"REBIND FAILED TO ALLOCATE FRESH PORT: {first} -> {rebound}"
    )

    # Invoking bin/tracker from another CWD without --root must target the owning repository.
    cli_status = subprocess.run(
        [str(REPO_ROOT / "bin" / "tracker"), "status", "--json"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert cli_status.returncode == 0 and json.loads(cli_status.stdout)["root"] == str(
        REPO_ROOT.resolve()
    ), f"TRACKER CLI WITHOUT --root RESOLVED WRONG REPO: {cli_status.stdout}{cli_status.stderr}"


def test_daemon_serves_snapshot_csp_live_refresh_and_stops_cleanly(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _seed_synthetic_repo(tmp_path / "live-daemon-repo", with_kickoff_titles=True)
    monkeypatch.setenv(tracker_server.TRACKER_ENV_DISABLE, "loopback")
    monkeypatch.setenv(tracker_server.TAILSCALE_JSON_ENV, "")

    try:
        info = tracker_server.start_daemon(root, force_loopback=True, best_effort_assets=False)
        assert info["bind_addresses"] == ["127.0.0.1"], f"UNEXPECTED BIND: {info}"
        base = info["loopback_url"]

        with urllib.request.urlopen(base, timeout=3) as resp:
            html_body = resp.read().decode("utf-8")
            csp = resp.headers.get("Content-Security-Policy", "")
            assert resp.status == 200 and "Phase Tracker" in html_body, "INDEX PAGE FAILED"
            assert "script-src 'self'" in csp, f"MISSING STRICT CSP: {csp}"

        with urllib.request.urlopen(base + "api/snapshot", timeout=3) as resp:
            before = json.loads(resp.read().decode("utf-8"))
        assert before["counts"]["deferred"] == 2 and before["counts"]["waiting"] == 1, (
            f"INITIAL SNAPSHOT COUNTS WRONG: {before['counts']}"
        )

        # Mutate plan/ via multioperator.event (defer downstream leaf) and confirm live refresh.
        heads = multioperator.validate(root)["heads"]
        multioperator.event(
            root,
            {
                "id": "f" * 32,
                "phase": "epsilon-waiting-active",
                "previous": heads["epsilon-waiting-active"]["id"],
                "from": "not-started",
                "state": "deferred",
                "owner": None,
                "writer": "op",
                "reason": "Deferred leaf during live tracker test",
            },
        )

        deadline = time.monotonic() + 3.0
        after = before
        while time.monotonic() < deadline:
            with urllib.request.urlopen(base + "api/snapshot", timeout=3) as resp:
                after = json.loads(resp.read().decode("utf-8"))
            if after["revision"] != before["revision"]:
                break
            time.sleep(0.05)

        assert (
            after["revision"] != before["revision"]
            and after["counts"]["deferred"] == 3
            and after["counts"]["waiting"] == 0
            and "epsilon-waiting-active" not in after["dag"]["included_ids"]
        ), f"LIVE REFRESH DID NOT REFLECT PLAN MUTATION: {after['counts']}"

        stopped = tracker_server.stop_daemon(root)
        assert stopped is True, "STOP DAEMON RETURNED FALSE"
        assert tracker_server.running_server_info(root) is None, "DAEMON STILL REPORTED RUNNING"
        assert not tracker_server.server_state_path(root).exists(), "SERVER STATE FILE LEFT BEHIND"
    finally:
        tracker_server.stop_daemon(root)
        assert os.environ.get(tracker_server.TRACKER_ENV_DISABLE) == "loopback"
