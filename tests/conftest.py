"""Synthetic qualifying runs use persistent storage; disposable fixtures clean up normally."""

import atexit
import os
import shutil
import tempfile
from pathlib import Path

import pytest

ISOLATED_UV_CACHE_MARKER = "AGENTIC_STARTER_UV_SCRIPT_CACHE_ISOLATED"
TELEMETRY_DIR_ENV = "AGENTIC_STARTER_EXECUTION_TELEMETRY_DIR"


def isolate_fixture_git_signing(environment: dict[str, str]) -> None:
    """Fixture repositories never sign: the operator's signing setup is not under test.

    A machine that signs every commit hands that setting to each throwaway repository a
    test creates, and a signing agent asked to sign many commits at once refuses some of
    them. Git reads these variables after every configuration file, so the override holds
    whatever the machine configures. Entries a caller already supplied are kept, and a
    nested test run that inherits these does not add them twice.
    """
    count = int(environment.get("GIT_CONFIG_COUNT", "0") or "0")
    supplied = {environment.get(f"GIT_CONFIG_KEY_{index}") for index in range(count)}
    for key in ("commit.gpgsign", "tag.gpgsign"):
        if key in supplied:
            continue
        environment[f"GIT_CONFIG_KEY_{count}"] = key
        environment[f"GIT_CONFIG_VALUE_{count}"] = "false"
        count += 1
    environment["GIT_CONFIG_COUNT"] = str(count)


def isolate_fixture_execution_telemetry(
    environment: dict[str, str], runtime_root: Path
) -> Path | None:
    """Direct pytest runs keep fixture telemetry out of the machine's shared state root."""
    if environment.get(TELEMETRY_DIR_ENV):
        return None
    runtime_root.mkdir(parents=True, exist_ok=True)
    spool = Path(tempfile.mkdtemp(prefix="telemetry-", dir=runtime_root))
    environment[TELEMETRY_DIR_ENV] = str(spool)
    atexit.register(shutil.rmtree, spool, True)
    return spool


def isolate_fixture_uv_script_cache(environment: dict[str, str], runtime_root: Path) -> Path | None:
    """Direct pytest runs keep ephemeral `uv run --script` virtualenvs out of shared cache."""
    if environment.get(ISOLATED_UV_CACHE_MARKER) or environment.get("PYTEST_XDIST_WORKER"):
        return None
    explicit = environment.get("UV_CACHE_DIR")
    if explicit:
        source = Path(explicit).expanduser()
    elif environment.get("XDG_CACHE_HOME"):
        source = Path(environment["XDG_CACHE_HOME"]).expanduser() / "uv"
    else:
        source = Path.home() / ".cache" / "uv"
    runtime_root.mkdir(parents=True, exist_ok=True)
    overlay = Path(tempfile.mkdtemp(prefix="uv-script-cache-", dir=runtime_root))
    if source.is_dir():
        for entry in source.iterdir():
            if entry.name in (
                "environments-v2",
                ".lock",
                "CACHEDIR.TAG",
            ) or entry.name.startswith(".tmp"):
                continue
            try:
                (overlay / entry.name).symlink_to(entry)
            except OSError:
                continue
    (overlay / "environments-v2").mkdir(exist_ok=True)
    environment["UV_CACHE_DIR"] = str(overlay)
    environment[ISOLATED_UV_CACHE_MARKER] = "1"
    atexit.register(shutil.rmtree, overlay, True)
    return overlay


_PROOF_RUNTIME = Path(__file__).resolve().parents[1] / ".kickoff" / "proof-runtime"
os.environ.setdefault("AGENTIC_STARTER_TRACKER", "off")
isolate_fixture_git_signing(os.environ)
isolate_fixture_execution_telemetry(os.environ, _PROOF_RUNTIME)
isolate_fixture_uv_script_cache(os.environ, _PROOF_RUNTIME)


@pytest.fixture
def tmp_path():
    _PROOF_RUNTIME.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="case-", dir=_PROOF_RUNTIME) as directory:
        yield Path(directory)
