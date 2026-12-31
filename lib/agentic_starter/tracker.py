"""Read-only phase tracker projection from plan/ and offline Mermaid asset management."""

from __future__ import annotations

import hashlib
import html
import json
import os
import re
import tempfile
import urllib.error
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml

from agentic_starter import multioperator

TRACKER_SCHEMA = "agentic.phase-tracker.v1"
ASSETS_DIR = Path(__file__).resolve().parent / "tracker_assets"
MERMAID_PIN_PATH = ASSETS_DIR / "mermaid-pin.json"

DISPLAY_STATUSES = ("in-progress", "ready", "waiting", "deferred", "complete")
DAG_STATUSES = frozenset({"in-progress", "ready", "waiting"})

MERMAID_CLASSDEFS = {
    "light": (
        "    classDef st_in_progress fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a",
        "    classDef st_ready fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#78350f",
        "    classDef st_waiting fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d",
        "    classDef st_deferred fill:#f3e8ff,stroke:#9333ea,stroke-width:2px,color:#581c87",
        "    classDef st_complete fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d",
    ),
    "dark": (
        "    classDef st_in_progress fill:#1e3a5f,stroke:#60a5fa,stroke-width:2px,color:#eff6ff",
        "    classDef st_ready fill:#52340b,stroke:#fbbf24,stroke-width:2px,color:#fef3c7",
        "    classDef st_waiting fill:#5b191d,stroke:#f87171,stroke-width:2px,color:#fee2e2",
        "    classDef st_deferred fill:#3b1a59,stroke:#c084fc,stroke-width:2px,color:#f3e8ff",
        "    classDef st_complete fill:#143a24,stroke:#4ade80,stroke-width:2px,color:#dcfce7",
    ),
}

_STATUS_CLASS = {
    "in-progress": "st_in_progress",
    "ready": "st_ready",
    "waiting": "st_waiting",
    "deferred": "st_deferred",
    "complete": "st_complete",
}

_H1_RE = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)
_H2_RE = re.compile(r"^##\s+(.+?)\s*$")
_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_CODE_RE = re.compile(r"`([^`]+)`")
_BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")
_ITALIC_RE = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)")


class TrackerError(RuntimeError):
    """Raised when tracker projection or asset verification fails closed."""


def mermaid_pin() -> dict[str, Any]:
    """Load the committed Mermaid.js pin manifest."""
    data = json.loads(MERMAID_PIN_PATH.read_text(encoding="utf-8"))
    for key in ("version", "url", "sha256", "license"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise TrackerError(f"invalid mermaid pin manifest: missing {key}")
    if not re.fullmatch(r"[0-9a-f]{64}", data["sha256"]):
        raise TrackerError("invalid mermaid pin sha256")
    return data


def tracker_state_dir(root: Path) -> Path:
    """Return the ignored checkout-local state directory for the tracker."""
    return root.resolve() / ".kickoff" / "tracker"


def mermaid_cache_path(root: Path, pin: dict[str, Any] | None = None) -> Path:
    """Return the checkout-local cached Mermaid bundle path for the pinned version."""
    info = pin or mermaid_pin()
    return tracker_state_dir(root) / "assets" / f"mermaid-{info['version']}.min.js"


def verify_cached_mermaid(path: Path, expected_sha256: str) -> bool:
    """Return True iff the cached bundle exists as a regular file matching the pinned digest."""
    if not path.is_file() or path.is_symlink():
        return False
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    return actual == expected_sha256


def _default_download(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "agentic-coding-starter-tracker/1"},
    )
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            return response.read()
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise TrackerError(f"failed to fetch Mermaid.js from {url}: {exc}") from exc


def ensure_mermaid_asset(
    root: Path,
    *,
    downloader: Callable[[str], bytes] | None = None,
    best_effort: bool = False,
) -> dict[str, Any]:
    """Ensure the pinned, SHA-256-verified Mermaid bundle exists under .kickoff/tracker/assets/."""
    pin = mermaid_pin()
    target = mermaid_cache_path(root, pin)
    if verify_cached_mermaid(target, pin["sha256"]):
        return {
            "cached": True,
            "version": pin["version"],
            "path": str(target),
            "sha256": pin["sha256"],
        }
    fetch = downloader or _default_download
    try:
        payload = fetch(pin["url"])
    except TrackerError as exc:
        if best_effort:
            return {
                "cached": False,
                "version": pin["version"],
                "path": str(target),
                "error": str(exc),
            }
        raise
    actual = hashlib.sha256(payload).hexdigest()
    if actual != pin["sha256"]:
        message = (
            f"Mermaid.js sha256 mismatch for {pin['version']}: "
            f"expected {pin['sha256']}, got {actual}"
        )
        if best_effort:
            return {
                "cached": False,
                "version": pin["version"],
                "path": str(target),
                "error": message,
            }
        raise TrackerError(message)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
        tmp = Path(handle.name)
    tmp.replace(target)
    return {
        "cached": True,
        "version": pin["version"],
        "path": str(target),
        "sha256": actual,
    }


def _first_h1(path: Path) -> str | None:
    if not path.is_file() or path.is_symlink():
        return None
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    if text.startswith("---\n"):
        parts = text.split("---\n", 2)
        if len(parts) == 3:
            text = parts[2]
    match = _H1_RE.search(text)
    if match:
        return match.group(1).strip()
    return None


def load_kickoff_tracker_config(root: Path) -> dict[str, Any]:
    """Read optional `project` and `tracker` sections from kickoff.yaml if present."""
    config_path = root.resolve() / "kickoff.yaml"
    if not config_path.is_file() or config_path.is_symlink():
        return {"project": {}, "tracker": {}}
    try:
        raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return {"project": {}, "tracker": {}}
    if not isinstance(raw, dict):
        return {"project": {}, "tracker": {}}
    project = raw.get("project") if isinstance(raw.get("project"), dict) else {}
    tracker = raw.get("tracker") if isinstance(raw.get("tracker"), dict) else {}
    return {"project": project, "tracker": tracker}


def resolve_project_identity(root: Path) -> dict[str, str]:
    """Resolve short title, full title, and live checkout path with zero-config fallbacks."""
    resolved = root.resolve()
    cfg = load_kickoff_tracker_config(resolved)["project"]
    short_raw = cfg.get("short_title")
    full_raw = cfg.get("full_title")
    short_title = (
        short_raw.strip() if isinstance(short_raw, str) and short_raw.strip() else resolved.name
    )
    full_title = (
        full_raw.strip()
        if isinstance(full_raw, str) and full_raw.strip()
        else (
            _first_h1(resolved / "briefs" / "BRIEF.md")
            or _first_h1(resolved / "README.md")
            or short_title
        )
    )
    return {
        "short_title": short_title,
        "full_title": full_title,
        "path": str(resolved),
    }


def _safe_inline_markdown(text: str) -> str:
    """Render minimal inline Markdown to escaped HTML with zero raw HTML or unsafe URLs."""
    escaped = html.escape(text, quote=True)
    # Protect inline code spans before link/emphasis substitution.
    code_tokens: list[str] = []

    def hold_code(match: re.Match[str]) -> str:
        code_tokens.append(f"<code>{match.group(1)}</code>")
        return f"\x00CODE{len(code_tokens) - 1}\x00"

    escaped = _CODE_RE.sub(hold_code, escaped)

    def render_link(match: re.Match[str]) -> str:
        label = match.group(1)
        href = html.unescape(match.group(2)).strip()
        lower = href.lower()
        if lower.startswith(("http://", "https://")):
            safe_href = html.escape(href, quote=True)
            return f'<a href="{safe_href}" target="_blank" rel="noopener noreferrer">{label}</a>'
        return f'<span class="ref-link" title="{html.escape(href, quote=True)}">{label}</span>'

    escaped = _LINK_RE.sub(render_link, escaped)
    escaped = _BOLD_RE.sub(r"<strong>\1</strong>", escaped)
    escaped = _ITALIC_RE.sub(r"<em>\1</em>", escaped)
    for index, token in enumerate(code_tokens):
        escaped = escaped.replace(f"\x00CODE{index}\x00", token)
    return escaped


def _render_markdown_block(text: str) -> str:
    """Convert paragraphs, lists, and fenced code blocks to strictly escaped HTML."""
    lines = text.strip().splitlines()
    if not lines:
        return ""
    blocks: list[str] = []
    paragraph: list[str] = []
    list_items: list[str] = []
    list_tag: str | None = None
    in_code = False
    code_lines: list[str] = []

    def flush_paragraph() -> None:
        if paragraph:
            blocks.append(f"<p>{_safe_inline_markdown(' '.join(paragraph))}</p>")
            paragraph.clear()

    def flush_list() -> None:
        nonlocal list_tag
        if list_items and list_tag:
            items = "".join(f"<li>{_safe_inline_markdown(item)}</li>" for item in list_items)
            blocks.append(f"<{list_tag}>{items}</{list_tag}>")
            list_items.clear()
            list_tag = None

    for raw in lines:
        stripped = raw.strip()
        if stripped.startswith("```"):
            flush_paragraph()
            flush_list()
            if in_code:
                blocks.append(f"<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre>")
                code_lines.clear()
                in_code = False
            else:
                in_code = True
            continue
        if in_code:
            code_lines.append(raw)
            continue
        if not stripped:
            flush_paragraph()
            flush_list()
            continue
        bullet = re.match(r"^[-*]\s+(.+)$", stripped)
        numbered = re.match(r"^\d+\.\s+(.+)$", stripped)
        if bullet:
            flush_paragraph()
            if list_tag not in (None, "ul"):
                flush_list()
            list_tag = "ul"
            list_items.append(bullet.group(1))
            continue
        if numbered:
            flush_paragraph()
            if list_tag not in (None, "ol"):
                flush_list()
            list_tag = "ol"
            list_items.append(numbered.group(1))
            continue
        flush_list()
        paragraph.append(stripped)

    if in_code and code_lines:
        blocks.append(f"<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre>")
    flush_paragraph()
    flush_list()
    return "".join(blocks)


def parse_phase_sections(body: str) -> list[dict[str, str]]:
    """Extract the summary and named H2 sections from a phase Markdown body as safe HTML."""
    sections: list[dict[str, str]] = []
    current_heading = "Overview"
    current_lines: list[str] = []

    def commit() -> None:
        rendered = _render_markdown_block("\n".join(current_lines))
        if rendered:
            sections.append({"heading": current_heading, "html": rendered})

    for line in body.splitlines():
        if re.match(r"^#\s+", line):
            continue
        h2 = _H2_RE.match(line)
        if h2:
            commit()
            current_heading = h2.group(1).strip()
            current_lines = []
        else:
            current_lines.append(line)
    commit()
    return sections


def _mermaid_node_id(phase_id: str) -> str:
    """Return a deterministic Mermaid-safe identifier that cannot collide with keywords."""
    return "p_" + re.sub(r"[^a-zA-Z0-9]", "_", phase_id)


def _mermaid_label(text: str) -> str:
    """Escape text for a double-quoted Mermaid flowchart node label."""
    cleaned = text.replace("\\", "\\\\").replace('"', "&quot;").replace("\n", " ")
    return cleaned.replace("<", "&lt;").replace(">", "&gt;")


def derive_display_status(
    phase_id: str,
    definitions: dict[str, dict[str, Any]],
    heads: dict[str, dict[str, Any]],
) -> str:
    """Map canonical phase state + dependency completion to one of the five tracker states."""
    canonical = heads[phase_id]["state"]
    if canonical == "in-progress":
        return "in-progress"
    if canonical == "deferred":
        return "deferred"
    if canonical == "completed":
        return "complete"
    if canonical in {"not-started", "next"}:
        deps = definitions[phase_id]["depends_on"]
        if all(heads[dep]["state"] == "completed" for dep in deps):
            return "ready"
        return "waiting"
    raise TrackerError(f"unsupported canonical phase state: {canonical}")


def _build_mermaid_variant(
    phases: list[dict[str, Any]],
    allowed_statuses: frozenset[str],
) -> dict[str, Any]:
    """Generate one top-down Mermaid DAG variant for a chosen status subset."""
    included = [p for p in phases if p["status"] in allowed_statuses]
    included_set = {p["id"] for p in included}
    node_map: dict[str, str] = {}
    lines: list[str] = ["flowchart TD"]

    for phase in included:
        node_id = _mermaid_node_id(phase["id"])
        node_map[node_id] = phase["id"]
        label = _mermaid_label(phase["id"])
        style_class = _STATUS_CLASS[phase["status"]]
        lines.append(f'    {node_id}["{label}"]:::{style_class}')

    edge_count = 0
    for phase in included:
        target = _mermaid_node_id(phase["id"])
        for dep in phase["depends_on"]:
            if dep in included_set:
                source = _mermaid_node_id(dep)
                lines.append(f"    {source} --> {target}")
                edge_count += 1

    base = "\n".join(lines)
    mermaid_light = base + "\n" + "\n".join(MERMAID_CLASSDEFS["light"]) + "\n"
    mermaid_dark = base + "\n" + "\n".join(MERMAID_CLASSDEFS["dark"]) + "\n"
    return {
        "included_ids": [p["id"] for p in included],
        "edge_count": edge_count,
        "node_map": node_map,
        "mermaid_light": mermaid_light if included else "",
        "mermaid_dark": mermaid_dark if included else "",
    }


def build_mermaid_dag(
    phases: list[dict[str, Any]],
) -> dict[str, Any]:
    """Generate the default active/pending DAG plus optional Deferred/Complete toggle variants."""
    default = _build_mermaid_variant(phases, DAG_STATUSES)
    variants = {
        "active": default,
        "deferred": _build_mermaid_variant(phases, DAG_STATUSES | {"deferred"}),
        "complete": _build_mermaid_variant(phases, DAG_STATUSES | {"complete"}),
        "all": _build_mermaid_variant(phases, DAG_STATUSES | {"deferred", "complete"}),
    }
    return {**default, "variants": variants}


def project_plan(root: Path) -> dict[str, Any]:
    """Project `plan/` into the canonical read-only tracker snapshot."""
    resolved = root.resolve()
    try:
        definitions, events = multioperator.records(resolved)
        heads = multioperator.fold(definitions, events)
    except (
        multioperator.Refusal,
        OSError,
        ValueError,
        KeyError,
        yaml.YAMLError,
    ) as exc:
        raise TrackerError(f"cannot project plan/: {exc}") from exc

    events_by_phase: dict[str, list[dict[str, Any]]] = {}
    for ev in events:
        events_by_phase.setdefault(ev["phase"], []).append(ev)

    derived = {pid: derive_display_status(pid, definitions, heads) for pid in definitions}
    ordered_ids = sorted(
        definitions,
        key=lambda pid: (Fraction(definitions[pid]["order"]), pid),
    )

    counts = {status: 0 for status in DISPLAY_STATUSES}
    phase_rows: list[dict[str, Any]] = []
    for pid in ordered_ids:
        meta = definitions[pid]
        head = heads[pid]
        status = derived[pid]
        counts[status] += 1
        phase_path = multioperator.safe(resolved, f"plan/phases/{pid}.md")
        _, body = multioperator.frontmatter(phase_path.read_bytes())
        deps = [
            {
                "id": dep,
                "title": definitions[dep]["title"],
                "status": derived[dep],
                "canonical_state": heads[dep]["state"],
            }
            for dep in meta["depends_on"]
        ]
        phase_rows.append(
            {
                "id": pid,
                "title": str(meta["title"]),
                "order": str(meta["order"]),
                "parent": meta.get("parent"),
                "status": status,
                "canonical_state": head["state"],
                "is_next": head["state"] == "next",
                "next_blocked_warning": head["state"] == "next" and status == "waiting",
                "owner": head.get("owner"),
                "reason": head.get("reason"),
                "writer": head.get("writer"),
                "event_count": len(events_by_phase.get(pid, [])),
                "depends_on": list(meta["depends_on"]),
                "dependencies": deps,
                "informs": list(meta.get("informs", [])),
                "sections": parse_phase_sections(body),
            }
        )

    dag = build_mermaid_dag(phase_rows)
    identity = resolve_project_identity(resolved)
    pin = mermaid_pin()
    mermaid_cached = verify_cached_mermaid(mermaid_cache_path(resolved, pin), pin["sha256"])

    core = {
        "schema": TRACKER_SCHEMA,
        "project": identity,
        "counts": {**counts, "total": len(phase_rows)},
        "dag": dag,
        "phases": phase_rows,
        "mermaid": {
            "version": pin["version"],
            "cached": mermaid_cached,
        },
    }
    revision = hashlib.sha256(
        json.dumps(core, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()[:16]
    return {
        **core,
        "revision": revision,
        "generated_at": datetime.now(UTC).isoformat(),
    }


def snapshot_path(root: Path) -> Path:
    return tracker_state_dir(root) / "snapshot.json"


def write_snapshot(root: Path) -> dict[str, Any]:
    """Atomically write the projected tracker snapshot under `.kickoff/tracker/snapshot.json`."""
    snapshot = project_plan(root)
    target = snapshot_path(root)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(snapshot, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode(
        "utf-8"
    )
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
        tmp = Path(handle.name)
    tmp.replace(target)
    return snapshot
