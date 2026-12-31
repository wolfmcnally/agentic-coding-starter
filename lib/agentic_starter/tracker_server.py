"""Zeroconf local + Tailnet background server and CLI for the Starter phase tracker."""

from __future__ import annotations

import argparse
import errno
import fcntl
import ipaddress
import json
import os
import queue
import random
import secrets
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from collections.abc import Callable
from datetime import UTC, datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from agentic_starter import tracker

CONFIG_SCHEMA = 1
SERVER_SCHEMA = 1
PORT_MIN = 49152
PORT_MAX = 65535
RESERVED_PORTS = frozenset({18080, 3017})
TAILSCALE_IPV4_NET = ipaddress.IPv4Network("100.64.0.0/10")
TAILSCALE_IPV6_NET = ipaddress.IPv6Network("fd7a:115c:a1e0::/48")

TRACKER_ENV_DISABLE = "AGENTIC_STARTER_TRACKER"
TAILSCALE_JSON_ENV = "AGENTIC_STARTER_TRACKER_TAILSCALE_JSON"
TAILSCALE_BIN_ENV = "AGENTIC_STARTER_TRACKER_TAILSCALE_BIN"

CSP_HEADER = (
    "default-src 'self'; "
    "script-src 'self'; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; "
    "connect-src 'self'"
)


def config_path(root: Path) -> Path:
    return tracker.tracker_state_dir(root) / "config.json"


def server_state_path(root: Path) -> Path:
    return tracker.tracker_state_dir(root) / "server.json"


def lock_path(root: Path) -> Path:
    return tracker.tracker_state_dir(root) / "server.lock"


def log_path(root: Path) -> Path:
    return tracker.tracker_state_dir(root) / "server.log"


def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(payload, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
        tmp = Path(handle.name)
    tmp.replace(path)


def _read_json(path: Path) -> dict[str, Any] | None:
    if not path.is_file() or path.is_symlink():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def tracker_mode(root: Path) -> str:
    """Resolve effective tracker mode: `auto` (default), `loopback`, or `disabled`."""
    env_val = os.environ.get(TRACKER_ENV_DISABLE, "").strip().lower()
    if env_val in {"off", "0", "false", "disabled"}:
        return "disabled"
    if env_val == "loopback":
        return "loopback"
    cfg_mode = tracker.load_kickoff_tracker_config(root)["tracker"].get("mode")
    if isinstance(cfg_mode, str) and cfg_mode.strip().lower() in {
        "auto",
        "loopback",
        "disabled",
    }:
        return cfg_mode.strip().lower()
    return "auto"


def parse_tailscale_status(raw: dict[str, Any]) -> dict[str, Any]:
    """Extract validated private Tailscale IPs and MagicDNS name from `tailscale status --json`."""
    if not isinstance(raw, dict) or raw.get("BackendState") != "Running":
        return {"connected": False, "ipv4": None, "ipv6": None, "dns_name": None}

    self_node = raw.get("Self") if isinstance(raw.get("Self"), dict) else {}
    candidates: list[str] = []
    for source in (raw.get("TailscaleIPs"), self_node.get("TailscaleIPs")):
        if isinstance(source, list):
            for entry in source:
                if isinstance(entry, str) and entry not in candidates:
                    candidates.append(entry)

    ipv4: str | None = None
    ipv6: str | None = None
    for item in candidates:
        try:
            addr = ipaddress.ip_address(item)
        except ValueError:
            continue
        if isinstance(addr, ipaddress.IPv4Address) and addr in TAILSCALE_IPV4_NET and ipv4 is None:
            ipv4 = str(addr)
        elif (
            isinstance(addr, ipaddress.IPv6Address) and addr in TAILSCALE_IPV6_NET and ipv6 is None
        ):
            ipv6 = str(addr)

    dns_raw = self_node.get("DNSName")
    dns_name = (
        dns_raw.rstrip(".") if isinstance(dns_raw, str) and dns_raw.strip().rstrip(".") else None
    )
    if ipv4 is None and ipv6 is None:
        return {"connected": False, "ipv4": None, "ipv6": None, "dns_name": None}
    return {"connected": True, "ipv4": ipv4, "ipv6": ipv6, "dns_name": dns_name}


def detect_tailnet(
    *,
    status_provider: Callable[[], dict[str, Any] | None] | None = None,
) -> dict[str, Any]:
    """Probe Tailscale status without mutating host network config; fail closed to off-tailnet."""
    if status_provider is not None:
        raw = status_provider()
        return parse_tailscale_status(raw or {})
    injected = os.environ.get(TAILSCALE_JSON_ENV)
    if injected is not None:
        if not injected.strip():
            return {"connected": False, "ipv4": None, "ipv6": None, "dns_name": None}
        try:
            return parse_tailscale_status(json.loads(injected))
        except json.JSONDecodeError:
            return {"connected": False, "ipv4": None, "ipv6": None, "dns_name": None}
    binary = os.environ.get(TAILSCALE_BIN_ENV, "tailscale")
    try:
        completed = subprocess.run(
            [binary, "status", "--json"],
            check=False,
            capture_output=True,
            text=True,
            timeout=3,
        )
    except (OSError, subprocess.SubprocessError):
        return {"connected": False, "ipv4": None, "ipv6": None, "dns_name": None}
    if completed.returncode != 0 or not completed.stdout.strip():
        return {"connected": False, "ipv4": None, "ipv6": None, "dns_name": None}
    try:
        return parse_tailscale_status(json.loads(completed.stdout))
    except json.JSONDecodeError:
        return {"connected": False, "ipv4": None, "ipv6": None, "dns_name": None}


def can_bind(address: str, port: int) -> bool:
    """Return True iff a TCP socket can bind to `(address, port)` right now."""
    family = socket.AF_INET6 if ":" in address else socket.AF_INET
    with socket.socket(family, socket.SOCK_STREAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        if family == socket.AF_INET6 and hasattr(socket, "IPV6_V6ONLY"):
            sock.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
        try:
            sock.bind((address, port))
            return True
        except OSError:
            return False


def choose_unoccupied_port(
    bind_addresses: list[str],
    *,
    probe: Callable[[str, int], bool] | None = None,
    rng: random.Random | None = None,
    attempts: int = 80,
) -> int:
    """Pick a random unoccupied high port bindable on every target address."""
    check = probe or can_bind
    generator = rng or random.SystemRandom()
    seen: set[int] = set()
    for _ in range(attempts):
        candidate = generator.randint(PORT_MIN, PORT_MAX)
        if candidate in RESERVED_PORTS or candidate in seen:
            continue
        seen.add(candidate)
        if all(check(addr, candidate) for addr in bind_addresses):
            return candidate
    raise tracker.TrackerError(
        f"could not find an unoccupied high port in {PORT_MIN}-{PORT_MAX} after {attempts} attempts"
    )


def resolve_bind_plan(
    root: Path,
    *,
    tailnet_info: dict[str, Any] | None = None,
    force_loopback: bool = False,
) -> dict[str, Any]:
    """Compute exact bind addresses (never 0.0.0.0 or ::) and advertised URLs."""
    mode = "loopback" if force_loopback else tracker_mode(root)
    tailnet = (
        {"connected": False, "ipv4": None, "ipv6": None, "dns_name": None}
        if mode == "loopback"
        else (tailnet_info if tailnet_info is not None else detect_tailnet())
    )
    addresses = ["127.0.0.1"]
    optional_addresses: list[str] = []
    if tailnet["connected"]:
        if tailnet["ipv4"]:
            addresses.append(tailnet["ipv4"])
        if tailnet["ipv6"]:
            optional_addresses.append(tailnet["ipv6"])
    return {
        "mode": mode,
        "tailnet": tailnet,
        "required_addresses": addresses,
        "optional_addresses": optional_addresses,
    }


def load_or_create_port(
    root: Path,
    bind_addresses: list[str],
    *,
    rebind: bool = False,
    probe: Callable[[str, int], bool] | None = None,
) -> int:
    """Load persisted checkout port or allocate and persist a fresh unoccupied high port."""
    cfg_file = config_path(root)
    existing = _read_json(cfg_file)
    if (
        not rebind
        and existing
        and isinstance(existing.get("port"), int)
        and PORT_MIN <= existing["port"] <= PORT_MAX
    ):
        return existing["port"]
    port = choose_unoccupied_port(bind_addresses, probe=probe)
    _atomic_json(
        cfg_file,
        {
            "schema": CONFIG_SCHEMA,
            "port": port,
            "created_at": datetime.now(UTC).isoformat(),
        },
    )
    return port


def advertised_urls(
    port: int, tailnet: dict[str, Any], bound_addresses: list[str]
) -> dict[str, Any]:
    """Compute loopback, Tailnet, and primary URLs from actually bound addresses."""
    loopback_url = f"http://127.0.0.1:{port}/"
    tailnet_bound = any(addr != "127.0.0.1" for addr in bound_addresses)
    tailnet_url: str | None = None
    if tailnet_bound and tailnet.get("connected"):
        if tailnet.get("dns_name"):
            tailnet_url = f"http://{tailnet['dns_name']}:{port}/"
        elif tailnet.get("ipv4"):
            tailnet_url = f"http://{tailnet['ipv4']}:{port}/"
        elif tailnet.get("ipv6"):
            tailnet_url = f"http://[{tailnet['ipv6']}]:{port}/"
    return {
        "loopback_url": loopback_url,
        "tailnet_url": tailnet_url,
        "primary_url": tailnet_url or loopback_url,
    }


def _plan_fingerprint(root: Path) -> str:
    """Fast mtime+size fingerprint of plan/ and kickoff.yaml to detect external edits."""
    parts: list[str] = []
    for relative in ("plan/phases", "plan/events"):
        directory = root / relative
        if directory.is_dir():
            for item in sorted(directory.iterdir()):
                try:
                    stat = item.stat()
                except OSError:
                    continue
                parts.append(f"{relative}/{item.name}:{stat.st_mtime_ns}:{stat.st_size}")
    for file_rel in ("kickoff.yaml", "briefs/BRIEF.md", "README.md"):
        candidate = root / file_rel
        if candidate.is_file():
            try:
                stat = candidate.stat()
            except OSError:
                continue
            parts.append(f"{file_rel}:{stat.st_mtime_ns}:{stat.st_size}")
    return "|".join(parts)


class _SSEBroker:
    """Fan-out queue for live browser SSE clients."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._clients: list[queue.Queue[str]] = []

    def subscribe(self) -> queue.Queue[str]:
        q: queue.Queue[str] = queue.Queue(maxsize=16)
        with self._lock:
            self._clients.append(q)
        return q

    def unsubscribe(self, q: queue.Queue[str]) -> None:
        with self._lock:
            if q in self._clients:
                self._clients.remove(q)

    def broadcast(self, revision: str) -> None:
        with self._lock:
            clients = list(self._clients)
        for q in clients:
            try:
                q.put_nowait(revision)
            except queue.Full:
                try:
                    q.get_nowait()
                except queue.Empty:
                    pass
                try:
                    q.put_nowait(revision)
                except queue.Full:
                    pass


class _TrackerHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(
        self,
        server_address: tuple[str, int],
        handler_class: type[BaseHTTPRequestHandler],
        runtime: TrackerRuntime,
    ) -> None:
        self.address_family = socket.AF_INET6 if ":" in server_address[0] else socket.AF_INET
        self.runtime = runtime
        super().__init__(server_address, handler_class)

    def server_bind(self) -> None:
        if self.address_family == socket.AF_INET6 and hasattr(socket, "IPV6_V6ONLY"):
            self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
        super().server_bind()


class TrackerRuntime:
    """Shared in-process state for one checkout's multi-bound tracker HTTP/SSE servers."""

    def __init__(self, root: Path, token: str, port: int, bind_plan: dict[str, Any]) -> None:
        self.root = root.resolve()
        self.token = token
        self.port = port
        self.bind_plan = bind_plan
        self.broker = _SSEBroker()
        self.stop_event = threading.Event()
        self._lock = threading.Lock()
        self._fingerprint = ""
        self._snapshot = tracker.write_snapshot(self.root)
        self._fingerprint = _plan_fingerprint(self.root)
        self.servers: list[_TrackerHTTPServer] = []
        self.bound_addresses: list[str] = []
        self.started_at = datetime.now(UTC).isoformat()

    def current_snapshot(self, *, force: bool = False) -> dict[str, Any]:
        with self._lock:
            fp = _plan_fingerprint(self.root)
            if force or fp != self._fingerprint:
                try:
                    updated = tracker.write_snapshot(self.root)
                except tracker.TrackerError:
                    return self._snapshot
                changed = updated["revision"] != self._snapshot["revision"]
                self._snapshot = updated
                self._fingerprint = fp
                if changed:
                    self.broker.broadcast(updated["revision"])
            return self._snapshot

    def trigger_refresh(self) -> None:
        self.current_snapshot(force=True)

    def start_servers(self) -> list[str]:
        required = list(self.bind_plan["required_addresses"])
        optional = list(self.bind_plan["optional_addresses"])
        created: list[_TrackerHTTPServer] = []
        bound: list[str] = []
        try:
            for address in required:
                if address in {"0.0.0.0", "::"}:
                    raise tracker.TrackerError("refusing wildcard bind address")
                srv = _TrackerHTTPServer((address, self.port), _TrackerHandler, self)
                created.append(srv)
                bound.append(address)
            for address in optional:
                if address in {"0.0.0.0", "::"}:
                    continue
                try:
                    srv = _TrackerHTTPServer((address, self.port), _TrackerHandler, self)
                    created.append(srv)
                    bound.append(address)
                except OSError:
                    continue
        except OSError as exc:
            for srv in created:
                srv.server_close()
            if exc.errno == errno.EADDRINUSE:
                raise tracker.TrackerError(
                    f"persisted tracker port {self.port} is already in use; "
                    "run `./bin/tracker rebind` to select a new unoccupied port"
                ) from exc
            raise tracker.TrackerError(f"failed to bind tracker server: {exc}") from exc

        self.servers = created
        self.bound_addresses = bound
        for srv in self.servers:
            thread = threading.Thread(
                target=srv.serve_forever, kwargs={"poll_interval": 0.25}, daemon=True
            )
            thread.start()
        watcher = threading.Thread(target=self._watch_loop, daemon=True)
        watcher.start()
        return bound

    def _watch_loop(self) -> None:
        while not self.stop_event.wait(0.75):
            self.current_snapshot(force=False)

    def shutdown(self) -> None:
        self.stop_event.set()
        self.broker.broadcast("__shutdown__")
        for srv in self.servers:
            srv.shutdown()
            srv.server_close()
        self.servers.clear()

    def metadata(self) -> dict[str, Any]:
        urls = advertised_urls(self.port, self.bind_plan["tailnet"], self.bound_addresses)
        return {
            "schema": SERVER_SCHEMA,
            "pid": os.getpid(),
            "token": self.token,
            "root": str(self.root),
            "port": self.port,
            "bind_addresses": list(self.bound_addresses),
            "started_at": self.started_at,
            **urls,
        }


class _TrackerHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return

    def _send_bytes(
        self,
        body: bytes,
        content_type: str,
        *,
        status: int = HTTPStatus.OK,
        head_only: bool = False,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Content-Security-Policy", CSP_HEADER)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

    def do_HEAD(self) -> None:
        self._handle_read(head_only=True)

    def do_GET(self) -> None:
        self._handle_read(head_only=False)

    def _handle_read(self, *, head_only: bool) -> None:
        runtime: TrackerRuntime = self.server.runtime  # type: ignore[attr-defined]
        path = self.path.split("?", 1)[0]

        if path in {"/", "/index.html"}:
            data = (tracker.ASSETS_DIR / "index.html").read_bytes()
            self._send_bytes(data, "text/html; charset=utf-8", head_only=head_only)
            return

        if path == "/assets/app.css":
            data = (tracker.ASSETS_DIR / "app.css").read_bytes()
            self._send_bytes(data, "text/css; charset=utf-8", head_only=head_only)
            return

        if path == "/assets/app.js":
            data = (tracker.ASSETS_DIR / "app.js").read_bytes()
            self._send_bytes(data, "application/javascript; charset=utf-8", head_only=head_only)
            return

        if path == "/assets/mermaid.min.js":
            pin = tracker.mermaid_pin()
            cached = tracker.mermaid_cache_path(runtime.root, pin)
            if tracker.verify_cached_mermaid(cached, pin["sha256"]):
                self._send_bytes(
                    cached.read_bytes(),
                    "application/javascript; charset=utf-8",
                    head_only=head_only,
                )
            else:
                self._send_bytes(
                    b"// Mermaid bundle not cached yet\n",
                    "application/javascript; charset=utf-8",
                    status=HTTPStatus.NOT_FOUND,
                    head_only=head_only,
                )
            return

        if path == "/api/snapshot":
            snap = runtime.current_snapshot(force=False)
            payload = json.dumps(snap, sort_keys=True, ensure_ascii=False).encode("utf-8")
            self._send_bytes(payload, "application/json; charset=utf-8", head_only=head_only)
            return

        if path == "/api/health":
            info = runtime.metadata()
            payload = json.dumps(
                {
                    "ok": True,
                    "token": info["token"],
                    "root": info["root"],
                    "pid": info["pid"],
                    "port": info["port"],
                    "revision": runtime.current_snapshot(force=False)["revision"],
                },
                sort_keys=True,
            ).encode("utf-8")
            self._send_bytes(payload, "application/json; charset=utf-8", head_only=head_only)
            return

        if path == "/events" and not head_only:
            self._serve_sse(runtime)
            return

        self._send_bytes(
            b"Not Found\n",
            "text/plain; charset=utf-8",
            status=HTTPStatus.NOT_FOUND,
            head_only=head_only,
        )

    def _serve_sse(self, runtime: TrackerRuntime) -> None:
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.send_header("Content-Security-Policy", CSP_HEADER)
        self.end_headers()
        q = runtime.broker.subscribe()
        try:
            current = runtime.current_snapshot(force=False)["revision"]
            self.wfile.write(f"event: update\ndata: {current}\n\n".encode())
            self.wfile.flush()
            while not runtime.stop_event.is_set():
                try:
                    rev = q.get(timeout=15)
                except queue.Empty:
                    self.wfile.write(b": keepalive\n\n")
                    self.wfile.flush()
                    continue
                if rev == "__shutdown__":
                    break
                self.wfile.write(f"event: update\ndata: {rev}\n\n".encode())
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass
        finally:
            runtime.broker.unsubscribe(q)


def _probe_health(port: int, expected_token: str, expected_root: str) -> dict[str, Any] | None:
    """Verify a running tracker daemon via loopback `/api/health` and token match."""
    url = f"http://127.0.0.1:{port}/api/health"
    try:
        with urllib.request.urlopen(url, timeout=1.5) as response:
            if response.status != 200:
                return None
            data = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
        return None
    if (
        isinstance(data, dict)
        and data.get("ok") is True
        and data.get("token") == expected_token
        and data.get("root") == expected_root
    ):
        return data
    return None


def _pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def running_server_info(root: Path) -> dict[str, Any] | None:
    """Return verified live server metadata, or None (cleaning stale state when dead)."""
    resolved = str(root.resolve())
    state = _read_json(server_state_path(root))
    if not state:
        return None
    pid = state.get("pid")
    port = state.get("port")
    token = state.get("token")
    if (
        not isinstance(pid, int)
        or not isinstance(port, int)
        or not isinstance(token, str)
        or not _pid_alive(pid)
    ):
        return None
    health = _probe_health(port, token, resolved)
    if health is None:
        return None
    return state


def _with_lock(root: Path, action: Callable[[], Any]) -> Any:
    lp = lock_path(root)
    lp.parent.mkdir(parents=True, exist_ok=True)
    with lp.open("a+b") as handle:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        return action()


def start_daemon(
    root: Path,
    *,
    rebind: bool = False,
    force_loopback: bool = False,
    best_effort_assets: bool = True,
) -> dict[str, Any]:
    """Ensure the checkout's background tracker daemon is running and return its metadata."""
    resolved = root.resolve()

    def _do_start() -> dict[str, Any]:
        if best_effort_assets:
            tracker.ensure_mermaid_asset(resolved, best_effort=True)
        tracker.write_snapshot(resolved)

        if not rebind:
            live = running_server_info(resolved)
            if live is not None:
                try:
                    os.kill(live["pid"], signal.SIGUSR1)
                except OSError:
                    pass
                return live
        else:
            _stop_unlocked(resolved)

        plan = resolve_bind_plan(resolved, force_loopback=force_loopback)
        port = load_or_create_port(resolved, plan["required_addresses"], rebind=rebind)
        token = secrets.token_hex(16)
        env = os.environ.copy()
        lib_dir = str(Path(__file__).resolve().parents[1])
        existing_pp = env.get("PYTHONPATH", "")
        env["PYTHONPATH"] = f"{lib_dir}:{existing_pp}" if existing_pp else lib_dir

        cmd = [
            sys.executable,
            "-m",
            "agentic_starter.tracker_server",
            "_serve",
            "--root",
            str(resolved),
            "--port",
            str(port),
            "--token",
            token,
        ]
        if force_loopback or plan["mode"] == "loopback":
            cmd.append("--loopback")

        lf = log_path(resolved)
        lf.parent.mkdir(parents=True, exist_ok=True)
        with lf.open("ab") as log_handle, open(os.devnull, "rb") as devnull:
            proc = subprocess.Popen(
                cmd,
                stdin=devnull,
                stdout=log_handle,
                stderr=log_handle,
                env=env,
                start_new_session=True,
                close_fds=True,
            )

        deadline = time.monotonic() + 6.0
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                tail = lf.read_text(encoding="utf-8", errors="replace").splitlines()[-8:]
                raise tracker.TrackerError(
                    "tracker daemon exited before becoming healthy: " + " | ".join(tail)
                )
            live = _probe_health(port, token, str(resolved))
            if live is not None:
                state = _read_json(server_state_path(resolved))
                if state and state.get("token") == token:
                    return state
            time.sleep(0.08)

        try:
            proc.terminate()
        except OSError:
            pass
        raise tracker.TrackerError(f"tracker daemon timed out waiting for health on port {port}")

    return _with_lock(resolved, _do_start)


def _stop_unlocked(root: Path) -> bool:
    state_file = server_state_path(root)
    live = running_server_info(root)
    if live is None:
        if state_file.exists():
            state_file.unlink(missing_ok=True)
        return False
    pid = live["pid"]
    try:
        os.kill(pid, signal.SIGTERM)
    except OSError:
        state_file.unlink(missing_ok=True)
        return False
    deadline = time.monotonic() + 4.0
    while time.monotonic() < deadline:
        if not _pid_alive(pid):
            break
        time.sleep(0.05)
    state_file.unlink(missing_ok=True)
    return True


def stop_daemon(root: Path) -> bool:
    """Stop this checkout's verified tracker daemon if running."""
    return _with_lock(root.resolve(), lambda: _stop_unlocked(root.resolve()))


def status_report(root: Path) -> dict[str, Any]:
    """Return full status of the tracker, persisted port, live URLs, and phase counts."""
    resolved = root.resolve()
    cfg = _read_json(config_path(resolved))
    live = running_server_info(resolved)
    pin = tracker.mermaid_pin()
    mermaid_ok = tracker.verify_cached_mermaid(
        tracker.mermaid_cache_path(resolved, pin), pin["sha256"]
    )
    snap: dict[str, Any] | None = None
    snap_error: str | None = None
    try:
        snap = tracker.project_plan(resolved)
    except tracker.TrackerError as exc:
        snap_error = str(exc)
    return {
        "running": live is not None,
        "mode": tracker_mode(resolved),
        "root": str(resolved),
        "persisted_port": cfg.get("port") if cfg else None,
        "pid": live.get("pid") if live else None,
        "bind_addresses": live.get("bind_addresses", []) if live else [],
        "loopback_url": live.get("loopback_url") if live else None,
        "tailnet_url": live.get("tailnet_url") if live else None,
        "primary_url": live.get("primary_url") if live else None,
        "mermaid_cached": mermaid_ok,
        "mermaid_version": pin["version"],
        "counts": snap["counts"] if snap else None,
        "revision": snap["revision"] if snap else None,
        "error": snap_error,
    }


def on_plan_changed(root: Path) -> None:
    """Non-blocking hook invoked by methodology tools whenever plan/ structure or state changes."""
    resolved = root.resolve()
    mode = tracker_mode(resolved)
    if mode == "disabled":
        return
    try:
        tracker.write_snapshot(resolved)
    except tracker.TrackerError as exc:
        print(f"TRACKER WARN: could not refresh snapshot: {exc}", file=sys.stderr)
        return
    try:
        live = running_server_info(resolved)
        if live is not None:
            os.kill(live["pid"], signal.SIGUSR1)
        else:
            start_daemon(resolved, force_loopback=(mode == "loopback"), best_effort_assets=True)
    except (tracker.TrackerError, OSError) as exc:
        print(f"TRACKER WARN: background server unavailable: {exc}", file=sys.stderr)


def _run_foreground_daemon(root: Path, port: int, token: str, *, force_loopback: bool) -> int:
    plan = resolve_bind_plan(root, force_loopback=force_loopback)
    runtime = TrackerRuntime(root, token, port, plan)
    runtime.start_servers()
    _atomic_json(server_state_path(root), runtime.metadata())

    def handle_stop(signum: int, frame: object) -> None:
        runtime.stop_event.set()

    def handle_refresh(signum: int, frame: object) -> None:
        threading.Thread(target=runtime.trigger_refresh, daemon=True).start()

    signal.signal(signal.SIGTERM, handle_stop)
    signal.signal(signal.SIGINT, handle_stop)
    if hasattr(signal, "SIGUSR1"):
        signal.signal(signal.SIGUSR1, handle_refresh)

    try:
        while not runtime.stop_event.wait(0.5):
            continue
    finally:
        runtime.shutdown()
        state = _read_json(server_state_path(root))
        if state and state.get("token") == token:
            server_state_path(root).unlink(missing_ok=True)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="tracker",
        description="Local and Tailnet phase tracker projected from plan/.",
    )
    parser.add_argument("--root", type=Path, default=None)
    sub = parser.add_subparsers(dest="command", required=True)

    start_cmd = sub.add_parser("start", help="Ensure the background tracker server is running")
    start_cmd.add_argument("--loopback", action="store_true", help="Bind loopback only")
    start_cmd.add_argument("--json", action="store_true")

    stop_cmd = sub.add_parser("stop", help="Stop this checkout's tracker server")
    stop_cmd.add_argument("--json", action="store_true")

    status_cmd = sub.add_parser("status", help="Show tracker server state, URLs, and phase counts")
    status_cmd.add_argument("--json", action="store_true")

    open_cmd = sub.add_parser("open", help="Ensure tracker is running and open it in the browser")
    open_cmd.add_argument("--loopback", action="store_true", help="Bind loopback only")

    refresh_cmd = sub.add_parser("refresh", help="Re-project plan/ and notify any running server")
    refresh_cmd.add_argument("--start", action="store_true", help="Also start server if stopped")
    refresh_cmd.add_argument("--json", action="store_true")

    rebind_cmd = sub.add_parser("rebind", help="Pick a fresh unoccupied high port and restart")
    rebind_cmd.add_argument("--loopback", action="store_true", help="Bind loopback only")
    rebind_cmd.add_argument("--json", action="store_true")

    assets_cmd = sub.add_parser(
        "setup-assets", help="Download and verify pinned Mermaid.js locally"
    )
    assets_cmd.add_argument("--best-effort", action="store_true")
    assets_cmd.add_argument("--json", action="store_true")

    serve_cmd = sub.add_parser("_serve", help=argparse.SUPPRESS)
    serve_cmd.add_argument("--root", type=Path, dest="serve_root")
    serve_cmd.add_argument("--port", type=int, required=True)
    serve_cmd.add_argument("--token", required=True)
    serve_cmd.add_argument("--loopback", action="store_true")

    args = parser.parse_args(argv)
    invoked_from = Path(os.environ.get("TRACKER_INVOKED_FROM") or Path.cwd())
    raw_root = getattr(args, "serve_root", None) or args.root
    if raw_root is None:
        default_root = os.environ.get("TRACKER_REPO_ROOT")
        root = Path(default_root) if default_root else Path(__file__).resolve().parents[2]
    else:
        root = raw_root if raw_root.is_absolute() else (invoked_from / raw_root)
    root = root.resolve()

    try:
        if args.command == "_serve":
            return _run_foreground_daemon(root, args.port, args.token, force_loopback=args.loopback)

        if args.command == "setup-assets":
            result = tracker.ensure_mermaid_asset(root, best_effort=args.best_effort)
            if args.json:
                print(json.dumps(result, sort_keys=True))
            elif result["cached"]:
                print(f"TRACKER ASSETS OK mermaid {result['version']} ({result['path']})")
            else:
                print(
                    f"TRACKER ASSETS DEFERRED: {result.get('error', 'offline')}",
                    file=sys.stderr,
                )
            return 0 if (result["cached"] or args.best_effort) else 1

        if args.command == "start":
            info = start_daemon(root, force_loopback=args.loopback)
            if args.json:
                print(json.dumps(info, sort_keys=True))
            else:
                print(f"Tracker running (PID {info['pid']}, port {info['port']})")
                print(f"  Primary:  {info['primary_url']}")
                if info.get("tailnet_url"):
                    print(f"  Tailnet:  {info['tailnet_url']}")
                print(f"  Loopback: {info['loopback_url']}")
            return 0

        if args.command == "rebind":
            info = start_daemon(root, rebind=True, force_loopback=args.loopback)
            if args.json:
                print(json.dumps(info, sort_keys=True))
            else:
                print(f"Tracker rebound (PID {info['pid']}, port {info['port']})")
                print(f"  Primary:  {info['primary_url']}")
                if info.get("tailnet_url"):
                    print(f"  Tailnet:  {info['tailnet_url']}")
                print(f"  Loopback: {info['loopback_url']}")
            return 0

        if args.command == "stop":
            stopped = stop_daemon(root)
            if args.json:
                print(json.dumps({"stopped": stopped, "root": str(root)}, sort_keys=True))
            else:
                print("Tracker stopped" if stopped else "Tracker was not running")
            return 0

        if args.command == "status":
            report = status_report(root)
            if args.json:
                print(json.dumps(report, sort_keys=True))
            else:
                state_word = f"running (PID {report['pid']})" if report["running"] else "stopped"
                print(
                    f"Tracker: {state_word}  mode={report['mode']}  port={report['persisted_port']}"
                )
                if report["primary_url"]:
                    print(f"  Primary:  {report['primary_url']}")
                if report["tailnet_url"]:
                    print(f"  Tailnet:  {report['tailnet_url']}")
                if report["loopback_url"]:
                    print(f"  Loopback: {report['loopback_url']}")
                if report["counts"]:
                    c = report["counts"]
                    print(
                        "  Phases:   "
                        f"in-progress={c['in-progress']} ready={c['ready']} "
                        f"waiting={c['waiting']} deferred={c['deferred']} complete={c['complete']}"
                    )
                print(
                    f"  Mermaid:  {report['mermaid_version']} "
                    f"({'cached' if report['mermaid_cached'] else 'not cached'})"
                )
            return 0

        if args.command == "open":
            info = start_daemon(root, force_loopback=args.loopback)
            webbrowser.open(info["primary_url"])
            print(f"Opened {info['primary_url']}")
            return 0

        if args.command == "refresh":
            snap = tracker.write_snapshot(root)
            live = running_server_info(root)
            if live is not None:
                try:
                    os.kill(live["pid"], signal.SIGUSR1)
                except OSError:
                    pass
            elif args.start and tracker_mode(root) != "disabled":
                live = start_daemon(root)
            result = {
                "revision": snap["revision"],
                "counts": snap["counts"],
                "running": live is not None,
                "primary_url": live.get("primary_url") if live else None,
            }
            if args.json:
                print(json.dumps(result, sort_keys=True))
            else:
                print(f"Tracker refreshed (revision {snap['revision']})")
                if result["primary_url"]:
                    print(f"  Primary:  {result['primary_url']}")
            return 0

        return 2
    except tracker.TrackerError as exc:
        print(f"TRACKER ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
