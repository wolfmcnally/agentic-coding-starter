"""Behavioral tests for the universal kickoff configuration manager."""

from __future__ import annotations

import ast
import hashlib
import json
import os
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lib"))

MANAGER = ROOT / "bin" / "kickoff-config"
# Test-owned seed with the shipped-default pins. Never seed from the live
# repo-root kickoff.yaml: it is operator-editable, so tests coupled to its
# content break on every pin change.
SEED_CONFIG = ROOT / "tests" / "fixtures" / "kickoff_config_seed.yaml"
EVIDENCE = ROOT / "bin" / "kickoff-evidence"
UV = shutil.which("uv")
assert UV is not None


HARNESS_MARKERS = ("CLAUDECODE", "CODEX_THREAD_ID", "ANTIGRAVITY_AGENT")


def seeded_config(tmp_path: Path) -> Path:
    config = tmp_path / "kickoff.yaml"
    config.write_text(SEED_CONFIG.read_text())
    return config


def run_manager(
    config: Path,
    *arguments: str,
    extra_env: dict[str, str] | None = None,
    cli: Path | None = None,
    manager: Path | None = None,
    usage_data: dict | None = None,
    cwd: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    environment = os.environ.copy()
    environment["KICKOFF_CONFIG_FILE"] = str(config)
    # The manager builds the delegated command itself, so a test can only
    # substitute the *binary* it spawns. Everything around it — flags, order,
    # sandbox, artifact wiring — is the production recipe under test.
    if cli is not None:
        environment[f"KICKOFF_CLI_{cli.name.upper()}"] = str(cli)
    environment.pop("KICKOFF_DELEGATION_DEPTH", None)
    # The invoking harness is read from inherited markers; a test names its own, so the
    # result never depends on which harness runs the suite.
    for marker in HARNESS_MARKERS:
        environment.pop(marker, None)
    if extra_env:
        environment.update(extra_env)
    if (
        arguments
        and arguments[0] in {"preflight", "prepare-external-preflight"}
        and (not (extra_env and "PATH" in extra_env) or os.pathsep in extra_env["PATH"])
    ):
        usage = config.parent / "llm-usage"
        usage.write_text(
            f"#!{sys.executable}\nimport json\nprint(json.dumps("
            + repr(
                usage_data
                if usage_data is not None
                else {
                    provider: {
                        "ok": True,
                        "windows": {"shared": {"utilization": 0, "window_seconds": 604800}},
                    }
                    for provider in ("anthropic", "openai")
                }
            )
            + "))\n"
        )
        usage.chmod(0o755)
        environment["PATH"] = str(config.parent) + os.pathsep + environment.get("PATH", "")
    return subprocess.run(
        [UV, "run", "--script", str(manager or MANAGER), *arguments],
        cwd=cwd or ROOT,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )


def fake_cli(tmp_path: Path, name: str, body: str) -> Path:
    executable = tmp_path / name
    executable.write_text(
        f'#!/bin/sh\nset -eu\nif [ "${{1:-}}" = "--version" ]; then '
        f'echo "test-cli 1.0"; exit 0; fi\n{body}\n'
    )
    executable.chmod(0o755)
    return executable


def artifact_path(tmp_path: Path, venue: str, role: str = "reviewer") -> Path:
    """Where a dispatch's role artifact lands, for stubs that must populate it."""
    return tmp_path / f"artifact-{venue}-{role}.txt"


def routing_arguments(
    tmp_path: Path,
    *,
    venue: str = "claude",
    model: str = "opus",
    effort: str = "high",
    role: str = "reviewer",
    extra: tuple[str, ...] = (),
) -> tuple[str, ...]:
    """Routing metadata plus a prompt, with the venue's artifact flag defaulted.

    The artifact flag is venue-specific by construction — Claude's verdict is
    extracted from its event stream, Codex writes its own `-o` file — so a test
    that does not care supplies neither and gets the right one.
    """
    prompt = tmp_path / f"prompt-{venue}-{role}.md"
    prompt.write_text("Adopt your canonical persona and report.\n")
    artifact_flag = "--result-file" if venue == "claude" else "--required-output-file"
    artifact: tuple[str, ...] = ()
    if artifact_flag not in extra:
        artifact = (artifact_flag, str(artifact_path(tmp_path, venue, role)))
    return (
        "--role",
        role,
        "--venue",
        venue,
        "--model",
        model,
        "--effort",
        effort,
        "--prompt-file",
        str(prompt),
        *artifact,
        *extra,
    )


def watch_arguments(
    tmp_path: Path,
    *,
    venue: str = "claude",
    model: str = "opus",
    effort: str = "high",
    role: str = "reviewer",
    extra_watch: tuple[str, ...] = (),
) -> tuple[str, ...]:
    return (
        "watch",
        *routing_arguments(
            tmp_path,
            venue=venue,
            model=model,
            effort=effort,
            role=role,
            extra=extra_watch,
        ),
        "--phase",
        "test",
        # A stub that answers finishes at once, so a generous clock costs nothing and a
        # loaded machine cannot turn a slow interpreter start into a false timeout. A test
        # that proves a timeout passes its own short clock.
        *(() if "--first-event-timeout" in extra_watch else ("--first-event-timeout", "30")),
        *(() if "--idle-timeout" in extra_watch else ("--idle-timeout", "30")),
        *(() if "--hard-timeout" in extra_watch else ("--hard-timeout", "60")),
    )


def read_record(path: Path) -> dict[str, object]:
    return json.loads(path.read_text().splitlines()[-1])


def test_show_validates_seed_config(tmp_path: Path) -> None:
    result = run_manager(seeded_config(tmp_path), "show")

    assert result.returncode == 0, result.stderr
    assert "Delegated resolution for this harness" in result.stdout


def test_show_validates_config_from_any_invoking_harness(tmp_path: Path) -> None:
    """Checks and config inspection have no blessed harness; preflight still enforces kickoff."""
    config = seeded_config(tmp_path)
    agy = {"ANTIGRAVITY_AGENT": "1"}
    shown = run_manager(config, "show", extra_env=agy)
    assert shown.returncode == 0, f"SHOW REFUSED UNBLESSED HARNESS: {shown.stderr}"
    workflow_only = run_manager(config, "show", "workflow", extra_env=agy)
    assert workflow_only.returncode == 0, workflow_only.stderr
    payload = json.loads(workflow_only.stdout)
    assert payload["invoking_harness"] == "agy"
    assert payload["permitted_for_kickoff"] is False
    assert payload["allowed_harnesses"] == ["claude", "codex"]
    assert set(payload["workflows"]) == {"claude", "codex"}
    preflight = run_manager(
        config, "preflight", "--receipt", str(tmp_path / "r.json"), extra_env=agy
    )
    assert preflight.returncode != 0 and "not permitted" in preflight.stderr


def test_scoped_edit_preserves_extensions_comments_and_timeouts(tmp_path: Path) -> None:
    config = seeded_config(tmp_path)
    original = config.read_text().replace(
        "extensions: {}", 'extensions:\n  quoted: "keep me" # preserve this comment'
    )
    original = original.replace("model: opus", 'model: "opus" # role comment', 1)
    config.write_text(original)
    timeout_block = original.split("role_timeouts:", 1)[1]

    result = run_manager(
        config,
        "set-models",
        "claude",
        "reviewer.model=sol",
        "reviewer.effort=medium",
    )

    assert result.returncode == 0, result.stderr
    updated = config.read_text()
    assert 'quoted: "keep me" # preserve this comment' in updated
    assert updated.split("role_timeouts:", 1)[1] == timeout_block
    assert "model: sol" in updated
    assert "effort: medium" in updated

    base = yaml.safe_load(updated)["role_models"]["default"]
    # Independent oracle: OpenAI + Gemini presets (planner/reviewer/coder/critic).
    matrices = {
        ("quality", "same-harness"): (("gpt-6.3-astra",) * 4, ("gpt-6.3-astra",) * 2),
        ("balanced", "same-harness"): (
            ("gpt-6.3-astra", "gpt-6.3-astra", "gpt-6.2-sol", "gpt-6.3-astra"),
            ("gpt-6.3-astra",) * 2,
        ),
        ("economy", "same-harness"): (("gpt-6.2-sol",) * 4, ("gpt-6.2-sol",) * 2),
        ("quality", "cross-vendor"): (("gpt-6.3-astra",) * 4, ("gpt-6.3-astra",) * 2),
        ("balanced", "cross-vendor"): (
            ("gpt-6.3-astra", "gpt-6.3-astra", "gpt-6.2-sol", "gpt-6.3-astra"),
            ("gpt-6.3-astra",) * 2,
        ),
        ("economy", "cross-vendor"): (("gpt-6.2-sol",) * 4, ("gpt-6.2-sol",) * 2),
    }
    starting_effort = {"gpt-6.3-astra": "high", "gpt-6.2-sol": "high"}
    for (preset, review), (codex_expected, agy_expected) in matrices.items():
        options = () if review == "same-harness" else ("--review", review)
        result = run_manager(config, "apply-preset", preset, *options)
        assert result.returncode == 0, result.stderr
        text = config.read_text()
        document = yaml.safe_load(text)
        assert document["role_models"]["default"] == base
        assert document["role_models"]["codex"] == {
            role: {"model": model, "effort": starting_effort[model]}
            for role, model in zip(
                ("planner", "reviewer", "coder", "critic"), codex_expected, strict=True
            )
        }
        assert document["role_models"]["agy"] == {
            role: {"model": model, "effort": starting_effort[model]}
            for role, model in zip(("reviewer", "critic"), agy_expected, strict=True)
        }
        assert 'quoted: "keep me" # preserve this comment' in text
        assert text.split("role_timeouts:", 1)[1] == timeout_block
        assert "# role comment" in text
        assert 'model: "' in text
        assert "Delegated resolution for this harness" in result.stdout
    shipped_models = {
        "default": {
            role: {"model": "default"} for role in ("planner", "reviewer", "coder", "critic")
        },
        "agy": {
            "reviewer": {"model": "gpt-6.3-astra", "effort": "high"},
            "critic": {"model": "gpt-6.3-astra", "effort": "high"},
        },
        "codex": {
            role: {"model": "gpt-6.3-astra", "effort": "high"}
            for role in ("planner", "reviewer", "coder", "critic")
        },
    }
    assert run_manager(config, "reset", "models").returncode == 0
    assert yaml.safe_load(config.read_text())["role_models"] == shipped_models
    assert list(yaml.safe_load(config.read_text())["role_models"]) == list(shipped_models)
    explicit = run_manager(config, "apply-preset", "economy", "--review", "same-harness")
    assert explicit.returncode == 0, explicit.stderr
    assert yaml.safe_load(config.read_text())["role_models"] != shipped_models
    config.unlink()
    assert run_manager(config, "reset", "all").returncode == 0
    reset_doc = yaml.safe_load(config.read_text())
    assert reset_doc["role_models"] == shipped_models
    assert list(reset_doc["role_models"]) == list(shipped_models)
    assert reset_doc["strategist"] == {
        "auto_after_kickoff": True,
        "model": "neon",
        "effort": "high",
    }


def test_invalid_edit_is_atomic(tmp_path: Path) -> None:
    _assert_primary_routing_and_usage(tmp_path)
    config = seeded_config(tmp_path)
    before = config.read_bytes()

    result = run_manager(
        config,
        "set-models",
        "codex",
        "reviewer.model=default",
        "reviewer.effort=high",
    )

    assert result.returncode == 2
    assert config.read_bytes() == before

    for arguments in (
        ("apply-preset", "unknown"),
        ("apply-preset", "quality", "--review", "unknown"),
        ("set-models", "codex", "coder.model=codex", "coder.effort=max"),
        ("set-models", "codex", "coder.model=astra", "coder.effort=ultra"),
    ):
        result = run_manager(config, *arguments)
        assert result.returncode == 2
        assert config.read_bytes() == before


def test_declared_codex_effort_survives_role_edit_and_dispatch(tmp_path: Path) -> None:
    from agentic_starter import workflow

    config = seeded_config(tmp_path)
    document = yaml.safe_load(config.read_text())
    settings = document["workflow"]
    model = "gpt-6.3-astra"
    target = workflow.target("astra", settings)
    del target["selector"]
    settings["targets"][model] = {**target, "model": model, "efforts": ["high", "persistent"]}
    config.write_text(yaml.safe_dump(document))

    edit = run_manager(
        config, "set-models", "codex", f"reviewer.model={model}", "reviewer.effort=persistent"
    )
    assert edit.returncode == 0, ("DECLARED EFFORT EDIT REFUSED", edit.stderr)
    saved = config.read_bytes()
    pin = yaml.safe_load(saved)["role_models"]["codex"]["reviewer"]
    for resume in ((), ("--resume-session", "existing-session")):
        args = routing_arguments(tmp_path, venue="codex", **pin, extra=resume)
        result = run_manager(config, "render-command", "--json", *args)
        command = json.loads(result.stdout) if result.returncode == 0 else []
        assert (
            "--model" in command
            and command[command.index("--model") + 1] == model
            and 'model_reasoning_effort="persistent"' in command
        ), ("EXACT ROLE PIN LOST", resume, result.stderr)

    refused = run_manager(config, "set-models", "codex", "reviewer.model=astra")
    assert (
        refused.returncode == 2
        and "unknown reasoning effort 'persistent' for 'astra'" in refused.stderr
        and config.read_bytes() == saved
    ), "CUSTOM EFFORT LEAKED TO BUILTIN"


def test_watch_extracts_fresh_claude_result_and_telemetry(tmp_path: Path) -> None:
    config = seeded_config(tmp_path)
    result_path = tmp_path / "result.txt"
    result_path.write_text("STALE")
    telemetry = tmp_path / "timings.jsonl"
    cli = fake_cli(
        tmp_path,
        "claude",
        'test "$CLAUDE_CODE_DISABLE_BACKGROUND_TASKS" = 1 || exit 79\n'
        'printf \'%s\\n\' \'{"type":"assistant","usage":{"input_tokens":3}}\'\n'
        'printf \'%s\\n\' \'{"type":"result","result":"FRESH",'
        '"usage":{"output_tokens":2}}\'',
    )
    arguments = watch_arguments(
        tmp_path,
        extra_watch=("--result-file", str(result_path)),
    )

    result = run_manager(
        config,
        *arguments,
        extra_env={"KICKOFF_TIMING_LOG": str(telemetry)},
        cli=cli,
    )

    assert result.returncode == 0, result.stderr
    assert result_path.read_text() == "FRESH"
    record = read_record(telemetry)
    assert record["outcome"] == "success"
    assert record["schema_version"] == 3
    assert record["child_exit_code"] == 0
    assert record["artifact_status"] == "fresh"
    assert record["stream_status"] == "complete"
    assert record["program"] == "claude"
    assert "input_tokens" not in record
    assert record["output_tokens"] == 2
    assert record["usage_scope"] == "invocation"
    assert record["teardown_diagnostics"] == []

    assert record["model"] == "opus" and record["effort"] == "high"
    assert record["harness_version"] == "test-cli 1.0"
    assert record["observed_model"] is None and record["observed_effort"] is None
    assert "primary model unreported" in record["observation_errors"]
    primary = {
        "type": "system",
        "subtype": "init",
        "model": "claude-opus-5",
        "claude_code_version": "2.1.261",
    }
    cases = [
        ([primary], "claude-opus-5", "2.1.261"),
        ([{**primary, "type": "assistant"}], None, "test-cli 1.0"),
        ([{**primary, "subtype": "other"}], None, "test-cli 1.0"),
        (
            [
                primary,
                {**primary, "model": "different", "claude_code_version": "different"},
            ],
            None,
            None,
        ),
        ([{**primary, "model": 9, "claude_code_version": 9}], None, None),
        ([{"type": "result", "modelUsage": {"auxiliary": {}}}], None, "test-cli 1.0"),
    ]
    for events, expected_model, expected_version in cases:
        events.append({"type": "result", "result": "FRESH"})
        cli = fake_cli(
            tmp_path,
            "claude",
            "\n".join("printf '%s\\n' '" + json.dumps(event) + "'" for event in events),
        )
        result = run_manager(
            config,
            *arguments,
            extra_env={"KICKOFF_TIMING_LOG": str(telemetry)},
            cli=cli,
        )
        assert result.returncode == 0, result.stderr
        record = read_record(telemetry)
        assert record["observed_model"] == expected_model
        assert record["harness_version"] == expected_version
        assert record["observed_effort"] is None
        assert record["model"] == "opus" and record["effort"] == "high"
        if expected_model is not None:
            assert record["observation_errors"] == []
    cli = fake_cli(tmp_path, "claude", RESULT_EVENT)
    cli.write_text(cli.read_text().replace('echo "test-cli 1.0"; exit 0', "exit 9"))
    result = run_manager(
        config, *arguments, extra_env={"KICKOFF_TIMING_LOG": str(telemetry)}, cli=cli
    )
    assert result.returncode == 0, result.stderr
    record = read_record(telemetry)
    assert record["harness_version"] is None
    assert "version command failed or returned empty output" in record["observation_errors"]
    for complete in (True, False):
        events = [
            {"type": "assistant", "message": {"content": "FRESH"}},
            {"type": "result", "is_error": True, "result": "FRESH" if complete else ""},
        ]
        cli = fake_cli(
            tmp_path,
            "claude",
            "\n".join("printf '%s\\n' '" + json.dumps(event) + "'" for event in events),
        )
        result = run_manager(
            config,
            *arguments,
            extra_env={"KICKOFF_TIMING_LOG": str(telemetry)},
            cli=cli,
        )
        assert result.returncode == 65, result.stderr
        record = read_record(telemetry)
        assert record["outcome"] == "error"
        assert record["artifact_status"] == "fresh"
        assert record["stream_status"] == ("complete" if complete else "incomplete")
        assert "explicit terminal error" in record["protocol_error"]
        assert result_path.read_text() == "FRESH"
        cli.write_text(cli.read_text() + "\nexit 7\n")
        result = run_manager(
            config,
            *arguments,
            extra_env={"KICKOFF_TIMING_LOG": str(telemetry)},
            cli=cli,
        )
        assert result.returncode == 7
        assert read_record(telemetry)["outcome"] == "error"


def process_exists(process_id: int) -> bool:
    try:
        os.kill(process_id, 0)
        return True
    except ProcessLookupError:
        return False


def stubborn_descendant_cli(tmp_path: Path, pid_file: Path) -> Path:
    return fake_cli(
        tmp_path,
        "claude",
        # The leader waits for the descendant to record itself before it speaks and exits,
        # so a slow start under load delays the proof instead of failing its setup.
        # A subshell's `$$` is its parent's, so the descendant is its own shell: the recorded
        # process is the one that ignores TERM and outlives the leader.
        f"""sh -c 'trap "" TERM; echo $$ > {pid_file}; while :; do sleep 1; done' &
while [ ! -s {pid_file} ]; do sleep 0.01; done
printf '%s\\n' '{{"type":"assistant","message":{{"content":"working"}}}}'
exit 0""",
    )


def test_timeout_kills_descendant_after_group_leader_exits(tmp_path: Path) -> None:
    pid_file = tmp_path / "descendant.pid"
    cli = stubborn_descendant_cli(tmp_path, pid_file)
    result = run_manager(
        seeded_config(tmp_path),
        *watch_arguments(
            tmp_path,
            # Only the idle clock is the subject: it fires once the leader has exited and
            # the descendant stays silent. The other two clocks cover a loaded machine's
            # process start and must not be able to end the run first.
            extra_watch=(
                "--hard-timeout",
                "60",
                "--idle-timeout",
                "0.1",
                "--first-event-timeout",
                "30",
            ),
        ),
        extra_env={"KICKOFF_TIMING_LOG": str(tmp_path / "timings.jsonl")},
        cli=cli,
    )
    assert result.returncode == 124, result.stderr
    descendant = int(pid_file.read_text())
    try:
        deadline = time.monotonic() + 2
        while process_exists(descendant) and time.monotonic() < deadline:
            time.sleep(0.02)
        assert not process_exists(descendant), "DESCENDANT SURVIVED THE TIMEOUT"
    finally:
        # The descendant ignores TERM; a failing proof must not leave it running.
        if process_exists(descendant):
            os.kill(descendant, signal.SIGKILL)


def test_watch_preserves_codex_artifact_when_terminal_stream_is_incomplete(
    tmp_path: Path,
) -> None:
    config = seeded_config(tmp_path)
    output_path = tmp_path / "last-message.txt"
    telemetry = tmp_path / "timings.jsonl"
    for resume in ((), ("--resume-session", "existing-session")):
        arguments = watch_arguments(
            tmp_path,
            venue="codex",
            model="astra",
            effort="max",
            extra_watch=("--required-output-file", str(output_path), *resume),
        )
        argv_path = tmp_path / "argv.txt"
        cli = fake_cli(
            tmp_path,
            "codex",
            f"printf '%s\\n' \"$@\" > {argv_path}\n"
            f"printf '%s\\n' '{{\"type\":\"thread.started\"}}'\n"
            f"printf '%s' 'CODEX RECOVER' > {output_path}",
        )
        result = run_manager(
            config,
            *arguments,
            extra_env={"KICKOFF_TIMING_LOG": str(telemetry)},
            cli=cli,
        )
        assert result.returncode == 66, result.stderr
        argv = argv_path.read_text().splitlines()
        assert argv[argv.index("--model") + 1] == "gpt-6-astra"
        assert 'model_reasoning_effort="max"' in argv
        if resume:
            assert "existing-session" in argv
        assert output_path.read_text() == "CODEX RECOVER"
        record = read_record(telemetry)
        assert record["outcome"] == "completed_unverified_protocol"
        assert record["artifact_status"] == "fresh"
        assert record["stream_status"] == "incomplete"
        assert record["model"] == "astra" and record["effort"] == "max"
        assert record["observed_model"] is None
        assert record["observed_effort"] is None


def rendered(
    tmp_path: Path, **routing: object
) -> tuple[list[str], subprocess.CompletedProcess[str]]:
    result = run_manager(
        seeded_config(tmp_path),
        "render-command",
        *routing_arguments(tmp_path, **routing),  # type: ignore[arg-type]
        "--json",
    )
    if result.returncode != 0:
        return [], result
    return json.loads(result.stdout), result


class TestGeneratedInvocationRecipes:
    """The recipes themselves, pinned as argv rather than as prose.

    Each of these flags earned its place by failing without it. They lived in a
    brief where every orchestrator retyped them, and each retyping was free to
    drop one silently — the failure mode that makes this class the point of
    CH-13 rather than incidental coverage.
    """

    def test_claude_coder_is_the_only_write_enabled_role(self, tmp_path: Path) -> None:
        coder, _ = rendered(tmp_path, venue="claude", model="opus", role="coder")
        assert coder[coder.index("--allowedTools") + 1] == (
            "Read,Grep,Glob,Write,Edit,Bash,WebFetch"
        )

        expected = {
            "planner": "Read,Grep,Glob,WebFetch,WebSearch",
            "reviewer": "Read,Grep,Glob,WebFetch,WebSearch",
            "critic": "Read,Grep,Glob,WebFetch",
        }
        for role, tools in expected.items():
            command, _ = rendered(tmp_path, venue="claude", model="opus", role=role)
            assert command[command.index("--allowedTools") + 1] == tools

        for model, venue, wire in (
            ("astra", "codex", "gpt-6-astra"),
            ("sol", "codex", "gpt-6.1-sol"),
            ("terra", "codex", "gpt-5.6-terra"),
            ("luna", "codex", "gpt-6-luna"),
            ("fable", "claude", "fable"),
            ("opus", "claude", "opus"),
        ):
            for resume in ((), ("--resume-session", "existing-session")):
                command, result = rendered(
                    tmp_path, venue=venue, model=model, effort="max", extra=resume
                )
                assert result.returncode == 0, result.stderr
                assert command[command.index("--model") + 1] == wire
                if venue == "claude":
                    assert command[command.index("--effort") + 1] == "max"
                    assert "--json-schema" in command
                else:
                    assert 'model_reasoning_effort="max"' in command
                    assert "--output-schema" in command
                if resume:
                    assert "existing-session" in command
        for venue, model in (("claude", "opus"), ("codex", "astra")):
            for effort in ("low", "medium", "high", "xhigh", "max"):
                command, result = rendered(tmp_path, venue=venue, model=model, effort=effort)
                assert result.returncode == 0, result.stderr
                if venue == "claude":
                    assert command[command.index("--effort") + 1] == effort
                    assert "--json-schema" in command
                else:
                    assert f'model_reasoning_effort="{effort}"' in command
                    assert "--output-schema" in command
        for venue, model, effort in (
            ("claude", "astra", "high"),
            ("codex", "fable", "high"),
            ("codex", "default", "high"),
            ("codex", "codex", "max"),
            ("codex", "astra", "ultra"),
        ):
            _, result = rendered(tmp_path, venue=venue, model=model, effort=effort)
            assert result.returncode != 0


# --- The dispatch-open/amend lifecycle and the candidate the watcher observes --

RESULT_EVENT = (
    """printf '%s\\n' '{"type":"result","result":"OK","""
    """"usage":{"input_tokens":1,"output_tokens":2}}'"""
)


def _coder_pinned_config(tmp_path: Path) -> Path:
    """Every harness section pins only the coder, to a Claude model."""
    config = tmp_path / "kickoff.yaml"
    document = yaml.safe_load(SEED_CONFIG.read_text())
    document["role_models"] = {
        "default": {
            role: {"model": "default"} for role in ("planner", "reviewer", "coder", "critic")
        },
        "claude": {"coder": {"model": "opus"}},
        "codex": {"coder": {"model": "opus"}},
    }
    config.write_text(yaml.safe_dump(document))
    return config


def test_preflight_still_aborts_on_a_failed_sentinel(tmp_path: Path) -> None:
    # Exercise the production probe with an authoritative invalid runtime.
    # A help-only command bypasses readiness and falsely reports success.
    probe = next(
        node.value
        for node in ast.parse(MANAGER.read_text()).body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "TOOLCHAIN_PROBE_COMMAND"
            for target in node.targets
        )
    )
    environment = os.environ.copy()
    environment["TOOLCHAIN_PYTHON"] = str(tmp_path / "absent-python")
    invalid_runtime = subprocess.run(
        shlex.split(ast.literal_eval(probe)),
        cwd=ROOT,
        env=environment,
        text=True,
        capture_output=True,
    )
    assert invalid_runtime.returncode != 0, invalid_runtime.stdout
    assert "TOOLCHAIN_PYTHON" in invalid_runtime.stderr

    for venue in ("claude", "codex"):
        work = tmp_path / venue
        work.mkdir()
        config = _coder_pinned_config(work)
        if venue == "codex":
            document = yaml.safe_load(config.read_text())
            for harness in ("claude", "codex"):
                document["role_models"][harness] = {"coder": {"model": "sol"}}
            config.write_text(yaml.safe_dump(document))
        missing_receipt = work / "missing-cli-receipt.json"
        missing_path = work / "empty-bin"
        missing_path.mkdir()
        missing = run_manager(
            config,
            "preflight",
            "--receipt",
            str(missing_receipt),
            extra_env={"PATH": str(missing_path)},
        )
        assert missing.returncode != 0
        assert "CLI not on PATH" in missing.stderr
        assert not missing_receipt.exists()
        observed = work / "observed.txt"
        toolchain = work / "toolchain.txt"
        executable = work / venue
        executable.write_text(
            f"#!{sys.executable}\n"
            + r"""import hashlib
import json
import os
import sys
from pathlib import Path

probe = Path(".kickoff-capability-probe")
if probe.is_file():
    token = probe.read_text(encoding="ascii")
    assert len(token) == 64 and all(c in "0123456789abcdef" for c in token)
    prompt = sys.argv[sys.argv.index("-p") + 1] if "-p" in sys.argv else sys.argv[-1]
    assert token not in prompt
    assert "sha" not in prompt.lower() and "digest" not in prompt.lower()
    Path(os.environ["PROBE_OBSERVED"]).write_text(token)
    mode = os.environ["PROBE_RESPONSE"]
    answer = "KICKOFF_PREFLIGHT_OK " + token
    if mode == "wrong":
        answer = "KICKOFF_PREFLIGHT_OK " + ("0" if token[0] != "0" else "1") + token[1:]
    elif mode == "digest":
        answer = "KICKOFF_PREFLIGHT_OK " + hashlib.sha256(token.encode("ascii")).hexdigest()
    elif mode == "sentinel":
        answer = "KICKOFF_PREFLIGHT_OK"
    elif mode == "extra":
        answer += " extra text"
    elif mode == "malformed":
        answer = "nope"
else:
    Path(os.environ["PROBE_TOOLCHAIN"]).write_text("called")
    answer = "KICKOFF_TOOLCHAIN_OK"
if "--output-last-message" in sys.argv:
    Path(sys.argv[sys.argv.index("--output-last-message") + 1]).write_text(answer)
else:
    print(json.dumps({"result": answer}))
"""
        )
        executable.chmod(0o755)
        for mode in ("malformed", "wrong", "digest", "sentinel", "extra", "readback"):
            receipt = work / f"{mode}.json"
            result = run_manager(
                config,
                "preflight",
                "--receipt",
                str(receipt),
                cli=executable,
                extra_env={
                    "PROBE_OBSERVED": str(observed),
                    "PROBE_TOOLCHAIN": str(toolchain),
                    "PROBE_RESPONSE": mode,
                    "PATH": str(work) + os.pathsep + os.environ["PATH"],
                },
            )
            token = observed.read_text()
            if mode != "readback":
                assert result.returncode != 0
                assert "preflight failed" in result.stderr
                expected = (
                    "local probe challenge"
                    if mode in ("wrong", "digest")
                    else "malformed capability response"
                )
                assert expected in result.stderr
                assert token not in result.stderr
                assert hashlib.sha256(token.encode("ascii")).hexdigest() not in result.stderr
                assert "toolchain" not in result.stdout
                assert not receipt.exists()
                assert not toolchain.exists()
                continue
            assert result.returncode == 0, result.stderr
            assert toolchain.is_file()
            document = json.loads(receipt.read_text())
            assert document["targets"]
            assert all(target["cli"] == venue for target in document["targets"])
            assert all(
                target["model"] == ("opus" if venue == "claude" else "gpt-6.1-sol")
                for target in document["targets"]
            )
            assert all(
                target["probe_sha256"] == hashlib.sha256(token.encode("ascii")).hexdigest()
                for target in document["targets"]
            )
            # The receipt names the executable it proved, so a later dispatch
            # can be held to the same one.
            assert all(target["executable"] == str(executable) for target in document["targets"])
            assert all(target["version"] for target in document["targets"])
            verified = run_manager(config, "verify-preflight-receipt", "--receipt", str(receipt))
            assert verified.returncode == 0, verified.stderr
            assert "PREFLIGHT RECEIPT VALID" in verified.stdout

            config.write_text(config.read_text() + "\n# routing configuration changed\n")
            stale = run_manager(config, "verify-preflight-receipt", "--receipt", str(receipt))
            assert stale.returncode != 0
            assert "stale routing configuration" in stale.stderr


def _assert_primary_routing_and_usage(tmp_path: Path) -> None:
    """Independent truth table for authority, deployment and quota decisions."""
    import copy
    from unittest.mock import patch

    import pytest
    from agentic_starter import advisory, workflow
    from agentic_starter.finding_schema import review_artifact_schema

    document = yaml.safe_load(SEED_CONFIG.read_text())
    document["workflow"] = copy.deepcopy(workflow.DEFAULT_WORKFLOW)
    config = document["workflow"]
    routed = workflow.resolve(document, "codex")
    assert routed["mode"] == "primary"
    assert [routed["roles"][r]["execution"] for r in ("planner", "coder")] == [
        "inline",
        "inline",
    ]
    assert routed["primary_model"] == "gpt-6.3-astra"
    assert [routed["roles"][r]["model"] for r in ("reviewer", "critic")] == [
        "neon",
        "neon",
    ]
    agy_routed = workflow.resolve(document, "agy")
    assert agy_routed["primary_model"] == "neon"
    assert [agy_routed["roles"][r]["model"] for r in ("reviewer", "critic")] == [
        "gpt-6.3-astra",
        "gpt-6.3-astra",
    ]
    for eligible_codex in ("gpt-6.2-sol", "astra", "sol"):
        assert workflow.resolve(document, "codex", eligible_codex)["mode"] == "primary"
    config["allowed_harnesses"] = ["codex"]
    assert workflow.resolve(document, "codex")["roles"]["reviewer"]["model"] == "gpt-6.3-astra"
    # Supported-but-deprecated claude + codex routing still validates when explicitly configured.
    config["allowed_harnesses"] = ["codex", "claude"]
    config["primary_models"] = {"codex": "sol", "claude": "opus"}
    config["eligible_primary_models"] = ["opus", "sol", "fable", "astra"]
    config["adviser_models"] = {
        "codex": {"reviewer": ["opus"], "critic": ["opus"]},
        "claude": {"reviewer": ["sol"], "critic": ["sol"]},
    }
    routed = workflow.resolve(document, "codex")
    assert routed["primary_model"] == "sol"
    assert [routed["roles"][r]["model"] for r in ("reviewer", "critic")] == [
        "opus",
        "opus",
    ]
    assert workflow.resolve(document, "claude")["primary_model"] == "opus"
    for escalation, harness in (("astra", "codex"), ("fable", "claude")):
        assert workflow.resolve(document, harness, escalation)["mode"] == "primary"
    assert workflow.resolve(document, "codex", "terra")["mode"] == "delegated"
    config["mode"] = "primary"
    with pytest.raises(workflow.WorkflowError, match="eligible"):
        workflow.resolve(document, "codex", "terra")
    config["mode"] = "auto"

    snapshot = {
        provider: {
            "ok": True,
            "windows": {
                "week": {"utilization": 0, "window_seconds": 604800},
                "short": {"utilization": 0, "window_seconds": 18000},
            },
        }
        for provider in ("openai", "anthropic")
    }
    for window in ("week", "short"):
        for percent, refused in [
            (94.999, False),
            (95, True),
            (95.001, True),
            (100, True),
        ]:
            data = copy.deepcopy(snapshot)
            data["openai"]["windows"][window]["utilization"] = percent
            if refused:
                with pytest.raises(workflow.WorkflowError, match="primary.*95"):
                    workflow.apply_usage(routed, config, data)
            else:
                assert (
                    workflow.apply_usage(routed, config, data)["roles"]["reviewer"]["model"]
                    == "opus"
                )
    for window, percent, wanted in [
        ("week", 95, "opus"),
        ("week", 95.001, "sol"),
        ("short", 100, "opus"),
    ]:
        data = copy.deepcopy(snapshot)
        data["anthropic"]["windows"][window]["utilization"] = percent
        result = workflow.apply_usage(routed, config, data)
        assert all(result["roles"][r]["model"] == wanted for r in ("reviewer", "critic"))
        assert result["mode"] == "primary"
    data["openai"]["windows"]["week"]["utilization"] = 95
    with pytest.raises(workflow.WorkflowError, match="primary"):
        workflow.apply_usage(routed, config, data)
    assert workflow.apply_usage(routed, config, None)["usage"]["state"] == "unavailable"
    with patch.object(workflow.shutil, "which", return_value=None):
        assert workflow.usage_snapshot() is None
    for bad in [None, float("nan"), True, "95"]:
        data = copy.deepcopy(snapshot)
        data["openai"]["windows"]["week"]["utilization"] = bad
        with pytest.raises(workflow.WorkflowError):
            workflow.apply_usage(routed, config, data)
    data = copy.deepcopy(snapshot)
    data["openai"]["ok"] = False
    with pytest.raises(workflow.WorkflowError):
        workflow.apply_usage(routed, config, data)
    # A cached reading is accepted at any age: the tool caches to stay inside its
    # provider's limits. Only an age that is not a real, non-negative number refuses.
    aged = copy.deepcopy(snapshot)
    aged["anthropic"]["cache_age_seconds"] = 86_400.0
    aged["openai"]["cache_age_seconds"] = 1175
    assert workflow.apply_usage(routed, config, aged)["usage"]["state"] == "measured"
    for bad_age in [float("nan"), True, "900", -1]:
        aged["openai"]["cache_age_seconds"] = bad_age
        with pytest.raises(workflow.WorkflowError, match="invalid cache age"):
            workflow.apply_usage(routed, config, aged)
    # Distinct configured advisers are resolved independently before usage routing.
    config["adviser_models"]["codex"]["critic"] = ["astra"]
    separate = workflow.resolve(document, "codex")
    saturated = copy.deepcopy(snapshot)
    saturated["anthropic"]["windows"]["week"]["utilization"] = 99
    assert separate["roles"]["reviewer"]["model"] == "opus"
    assert separate["roles"]["critic"]["model"] == "astra"
    assert workflow.apply_usage(separate, config, saturated)["roles"]["reviewer"]["model"] == "sol"
    config["adviser_models"]["codex"]["critic"] = ["opus"]
    # Shared limits cannot be excluded by model-specific mappings.
    scoped = copy.deepcopy(snapshot)
    scoped["openai"]["windows"] = {"primary_window": {"utilization": 96, "window_seconds": 18000}}
    scoped["openai"]["additional_rate_limits"] = [
        {
            "metered_feature": "sol",
            "windows": {"secondary_window": {"utilization": 1, "window_seconds": 604800}},
        }
    ]
    deployment = workflow.target("sol", config)
    deployment["usage_windows"] = ["sol/secondary_window"]
    assert len(workflow.usage_windows(scoped, deployment)) == 2
    mapped = copy.deepcopy(config)
    mapped["targets"]["sol"] = {
        key: value for key, value in deployment.items() if key != "selector"
    }
    workflow.validate(mapped)
    assert workflow.target("sol", mapped)["usage_windows"] == ["sol/secondary_window"]
    bad_alias = copy.deepcopy(mapped)
    bad_alias["targets"]["duplicate"] = bad_alias["targets"].pop("sol")
    with pytest.raises(workflow.WorkflowError, match="canonical selector"):
        workflow.validate(bad_alias)
    with pytest.raises(workflow.WorkflowError, match="primary"):
        workflow.apply_usage(routed, config, scoped)
    # A shared window flagged inactive still binds a model with no scoped window of its own;
    # only a scoped window is dropped by the flag.
    flagged = copy.deepcopy(snapshot)
    flagged["anthropic"]["windows"] = {
        "seven_day": {"utilization": 38, "window_seconds": 604800, "is_active": False},
        "five_hour": {"utilization": 7, "window_seconds": 18000, "is_active": False},
        "seven_day_fable": {
            "utilization": 61,
            "window_seconds": 604800,
            "is_active": True,
        },
        "seven_day_opus": {
            "utilization": 99,
            "window_seconds": 604800,
            "is_active": False,
        },
    }
    measured = workflow.usage_windows(flagged, workflow.target("opus", config))
    assert sorted(window["window"] for window in measured) == ["five_hour", "seven_day"]
    flagged["anthropic"]["windows"]["seven_day"]["utilization"] = 95
    with pytest.raises(workflow.WorkflowError, match="primary"):
        workflow.apply_usage(workflow.resolve(document, "claude"), config, flagged)
    # A group that names the model it meters binds that model only; an unnamed one refuses.
    reserve = copy.deepcopy(snapshot)
    reserve["openai"]["additional_rate_limits"] = [
        {
            "metered_feature": "reserve",
            "normal_model_slug": "another-model",
            "windows": {"primary_window": {"utilization": 99, "window_seconds": 604800}},
        }
    ]
    unmapped = workflow.target("sol", config)
    shared = len(workflow.usage_windows(snapshot, unmapped))
    assert len(workflow.usage_windows(reserve, unmapped)) == shared
    reserve["openai"]["additional_rate_limits"][0]["normal_model_slug"] = unmapped["model"]
    assert len(workflow.usage_windows(reserve, unmapped)) == shared + 1
    del reserve["openai"]["additional_rate_limits"][0]["normal_model_slug"]
    with pytest.raises(workflow.WorkflowError, match="ambiguous additional usage group reserve"):
        workflow.usage_windows(reserve, unmapped)
    reserve["openai"]["additional_rate_limits"][0]["normal_model_slug"] = ""
    with pytest.raises(workflow.WorkflowError, match="malformed additional usage group"):
        workflow.usage_windows(reserve, unmapped)
    # Production preflight refuses quota before any model-backed probe or receipt write.
    quota_config = tmp_path / "quota.yaml"
    quota_config.write_text(yaml.safe_dump(document))
    original = quota_config.read_bytes()
    attempted = tmp_path / "model-called"
    fake = fake_cli(
        tmp_path,
        "claude",
        f"from pathlib import Path\nPath({str(attempted)!r}).touch()\n",
    )
    saturated["openai"]["windows"]["week"]["utilization"] = 95
    refusal = run_manager(
        quota_config,
        "preflight",
        "--receipt",
        str(tmp_path / "refused.json"),
        cli=fake,
        usage_data=saturated,
    )
    assert refusal.returncode != 0 and "kickoff refused" in refusal.stderr, refusal.stderr
    assert not attempted.exists() and not (tmp_path / "refused.json").exists()
    assert quota_config.read_bytes() == original
    config["targets"]["restricted"] = {
        "harness": "claude",
        "model": "exact-managed-model",
        "provider": "anthropic",
        "backend": "managed",
        "auth": "configured",
        "efforts": ["high"],
        "usage_windows": [],
        "terms": "operator-approved restricted deployment",
        "credential_env": ["AWS_PROFILE"],
        "backend_env": {"CLAUDE_CODE_USE_BEDROCK": "1"},
    }
    assert workflow.usage_windows(data, workflow.target("restricted", config)) is None
    config["primary_models"]["claude"] = "restricted"
    config["allowed_harnesses"] = ["claude"]
    document["role_models"]["claude"] = {
        r: {"model": "restricted", "effort": "high"} for r in workflow.ROLES
    }
    restricted = workflow.resolve(document, "claude")
    assert restricted["mode"] == "delegated"
    assert all(pin["model"] == "restricted" for pin in restricted["roles"].values())
    workflow.validate(config)
    config_file = tmp_path / "restricted.yaml"
    config_file.write_text(yaml.safe_dump(document))
    rendered = run_manager(
        config_file,
        "render-command",
        "--role",
        "reviewer",
        "--venue",
        "claude",
        "--model",
        "restricted",
        "--effort",
        "high",
        "--prompt-file",
        str(_prompt(tmp_path)),
        "--result-file",
        str(tmp_path / "review.json"),
        "--json",
    )
    assert rendered.returncode == 0, rendered.stderr
    assert "exact-managed-model" in json.loads(rendered.stdout)
    # Deleting a target cannot leave stale process-global model definitions valid.
    removed = copy.deepcopy(config)
    removed["targets"] = {}
    replacement = tmp_path / "removed-target.json"
    replacement.write_text(json.dumps(removed))
    before = config_file.read_bytes()
    refused_edit = run_manager(config_file, "set-workflow", "--file", str(replacement))
    assert refused_edit.returncode != 0
    assert config_file.read_bytes() == before
    ineligible = copy.deepcopy(config)
    ineligible["mode"] = "primary"
    replacement.write_text(json.dumps(ineligible))
    refused_mode = run_manager(config_file, "set-workflow", "--file", str(replacement))
    assert refused_mode.returncode != 0
    assert config_file.read_bytes() == before

    ambient = {
        "AWS_PROFILE": "fixture-profile",
        "ANTHROPIC_API_KEY": "unintended",
        "OPENAI_API_KEY": "unintended",
        "CLAUDE_CODE_USE_VERTEX": "1",
    }
    environment = workflow.child_environment(ambient, "claude", "restricted", config)
    assert environment["AWS_PROFILE"] == "fixture-profile"
    assert environment["CLAUDE_CODE_USE_BEDROCK"] == "1"
    assert (
        not {"ANTHROPIC_API_KEY", "OPENAI_API_KEY", "CLAUDE_CODE_USE_VERTEX"} & environment.keys()
    )
    subscription = workflow.child_environment(ambient, "claude", "fable", config)
    assert (
        not {"ANTHROPIC_API_KEY", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX"}
        & subscription.keys()
    )
    with pytest.raises(workflow.WorkflowError, match="credential environment"):
        workflow.child_environment({}, "claude", "restricted", config)

    schema = review_artifact_schema("advisory-code")
    assert "verdict" not in schema["properties"]
    assert (
        "blocking"
        not in schema["properties"]["findings"]["items"]["properties"]["severity"]["enum"]
    )
    assert review_artifact_schema("code")["properties"]["verdict"]["enum"] == [
        "APPROVED",
        "REVISE",
    ]
    report = {
        "summary": "One serious suggestion",
        "findings": [
            {
                "id": "C1",
                "severity": "critical",
                "affected_paths": ["code.py"],
                "evidence": "A potential extra operating mode",
                "consequence": "Unneeded complexity",
                "suggestion": "Add a second transaction protocol",
            }
        ],
    }
    advisory.check_report(report)
    reports = [{"report_id": "code-1", "kind": "code", "report": report}]
    decision = {
        "candidate_id": "current",
        "reports_sha256": advisory.digest(reports),
        "delta_assessment": "No code change needed",
        "requirements_checked": "Single writer is the approved contract",
        "dispositions": [
            {
                "finding": "code-1:C1",
                "action": "decline",
                "reason": "The proposed concurrency mode is outside the target",
                "verification": "",
            }
        ],
    }
    advisory.validate_decision(decision, reports, "current", {"code"})
    decision["dispositions"][0]["action"] = "adopt"
    with pytest.raises(advisory.AdvisoryError, match="verification"):
        advisory.validate_decision(decision, reports, "current", {"code"})
    decision["dispositions"] = []
    with pytest.raises(advisory.AdvisoryError, match="disposition"):
        advisory.validate_decision(decision, reports, "current", {"code"})
    advisory.start(tmp_path, "phase-1", tmp_path / "run-1", "role.code-review", 1, "")
    with pytest.raises(advisory.AdvisoryError, match="cause"):
        advisory.start(tmp_path, "phase-1", tmp_path / "run-2", "role.code-review", 1, "")
    advisory.start(
        tmp_path,
        "phase-1",
        tmp_path / "run-2",
        "role.code-review",
        1,
        "Recheck substantial correction",
    )
    with pytest.raises(advisory.AdvisoryError, match="maximum two"):
        advisory.start(
            tmp_path,
            "phase-1",
            tmp_path / "run-3",
            "role.code-review",
            1,
            "Another correction",
        )


def _prompt(tmp_path: Path) -> Path:
    path = tmp_path / "prompt.txt"
    path.write_text("Inspect the candidate against the requirements.")
    return path


def test_watch_registered_review_durability_and_child_environment(
    tmp_path: Path,
) -> None:
    """Registered review IO stays durable and the child gets the delegated environment."""
    import test_kickoff_evidence as evidence

    for role, resume in (("reviewer", None), ("critic", str(uuid.uuid4()))):
        case = tmp_path / role
        case.mkdir()
        repository = evidence.repository.__wrapped__(case)
        run_dir = case / "run"
        evidence.initialize(repository, run_dir)
        operation = "role.plan-review" if role == "reviewer" else "role.code-review"
        registration = run_dir / (
            "plan-registration.json" if role == "reviewer" else "code-registration.json"
        )
        registered = evidence.run(
            "register-role-attempt",
            "--run-dir",
            str(run_dir),
            "--operation",
            operation,
            "--attempt",
            "1",
            "--role",
            role,
            "--harness",
            "claude",
            "--model",
            "opus",
            "--effort",
            "high",
            "--reason",
            "initial",
            "--output",
            str(registration),
        )
        assert registered.returncode == 0, registered.stderr
        receipt = case / "observed.json"
        cli = case / "claude"
        cli.write_text(
            f"#!{sys.executable}\n"
            "import os,sys,json\n"
            "if sys.argv[1:] == ['--version']: print('test-cli 1.0'); sys.exit(0)\n"
            f"open({str(receipt)!r},'w').write(json.dumps({{'argv':sys.argv[1:],'depth':os.environ.get('KICKOFF_DELEGATION_DEPTH'),'api_key':os.environ.get('ANTHROPIC_API_KEY')}}))\n"
            "print(json.dumps({'type':'result','result':'BOUND'}))\n"
        )
        cli.chmod(0o755)
        evidence.write_fixture_receipt(run_dir / "role-preflight.json", executable=cli)
        config = seeded_config(case)
        args = list(
            watch_arguments(
                case,
                role=role,
                extra_watch=(
                    "--telemetry-role-registration",
                    str(registration),
                    "--hard-timeout",
                    "60",
                ),
            )
        )
        args[args.index("--phase") + 1] = "1.1"
        if resume:
            args.extend(("--resume-session", resume))
        if not resume:
            with tempfile.TemporaryDirectory() as temporary:
                for flag in (
                    "--prompt-file",
                    "--result-file",
                    "--stdout-file",
                    "--stderr-file",
                ):
                    invalid = args.copy()
                    location = Path(temporary) / "unretained.txt"
                    if flag in invalid:
                        location.write_text("nonprivate fixture prompt")
                        invalid[invalid.index(flag) + 1] = str(location)
                    else:
                        invalid.extend((flag, str(location)))
                    refused = run_manager(
                        config,
                        *invalid,
                        manager=run_dir / "tools/kickoff-config",
                        cwd=repository,
                        extra_env={"PATH": str(case) + os.pathsep + os.environ.get("PATH", "")},
                    )
                    assert refused.returncode != 0 and "temporary storage" in refused.stderr, (
                        "DURABILITY WATCHER TEMPORARY IO ADMITTED: " + flag + refused.stderr
                    )
                    assert not receipt.exists(), "DURABILITY REFUSED WATCHER CREATED CHILD"
                    assert not (run_dir / "role-dispatch.jsonl").read_text().strip(), (
                        "DURABILITY REFUSED WATCHER CLAIMED DISPATCH"
                    )
        watched = run_manager(
            config,
            *args,
            manager=run_dir / "tools/kickoff-config",
            cwd=repository,
            cli=cli if resume else None,
            extra_env={
                "ANTHROPIC_API_KEY": "synthetic",
                "KICKOFF_CLI_CLAUDE": str(cli) if resume else "claude",
                "PATH": str(case) + os.pathsep + os.environ.get("PATH", ""),
            },
        )
        assert watched.returncode == 0, watched.stderr
        captures = list(run_dir.glob("native-*-stdout.jsonl"))
        errors = list(run_dir.glob("native-*-stderr.log"))
        assert len(captures) == len(errors) == 1 and "BOUND" in captures[0].read_text(), (
            "DURABILITY DEFAULT NATIVE CAPTURE LOST"
        )
        value = json.loads(receipt.read_text())
        assert value["api_key"] is None, "REVIEW CHILD INHERITED API KEY"
        assert value["depth"] == "1", "REVIEW CHILD MISSING DELEGATION DEPTH"
        argv = value["argv"]
        assert argv[argv.index("--permission-mode") + 1] == "dontAsk", "REVIEW PERMISSION MODE"
        if resume:
            assert argv[argv.index("--resume") + 1] == resume, "REVIEW RESUME NOT FORWARDED"


def test_preflight_groups_only_identical_readiness_commands(tmp_path: Path) -> None:
    """One command's read challenge may qualify several roles, never different access/tools.

    Five bounded real-manager cases cover the demonstrated duplicate cost and the
    security-relevant separation of tool capability, effort, model and write access.
    Existing command/role-authority proofs still own production dispatch permissions.
    Only local stub processes run; no provider, model, credential or approval is used.
    """
    cases = (
        ("codex", {"reviewer": ("sol", "high"), "critic": ("sol", "high")}, 1),
        ("claude", {"reviewer": ("opus", "high"), "critic": ("opus", "high")}, 2),
        ("codex", {"reviewer": ("sol", "high"), "critic": ("sol", "medium")}, 2),
        ("codex", {"reviewer": ("sol", "high"), "coder": ("sol", "high")}, 2),
        ("codex", {"reviewer": ("sol", "high"), "critic": ("astra", "high")}, 2),
    )
    for index, (venue, pins, expected) in enumerate(cases):
        work = tmp_path / str(index)
        work.mkdir()
        config = seeded_config(work)
        document = yaml.safe_load(config.read_text())
        routing = {
            role: {"model": "default"} for role in ("planner", "reviewer", "coder", "critic")
        }
        routing.update(
            {role: dict(model=model, effort=effort) for role, (model, effort) in pins.items()}
        )
        document["role_models"] = {"default": routing, "claude": {}, "codex": {}}
        config.write_text(yaml.safe_dump(document))
        calls = work / "calls.jsonl"
        executable = work / venue
        executable.write_text(
            f"#!{sys.executable}\n"
            + r"""import json
import os
import sys
from pathlib import Path

if sys.argv[1:] == ["--version"]:
    print("test-cli 1.0")
    raise SystemExit(0)
probe = Path(".kickoff-capability-probe")
if probe.is_file():
    token = probe.read_text()
    prompt = sys.argv[sys.argv.index("-p") + 1] if "-p" in sys.argv else sys.argv[-1]
    assert token not in prompt and len(token) == 64
    kind = "readiness"
    answer = "KICKOFF_PREFLIGHT_OK " + token
else:
    kind = "toolchain"
    answer = "KICKOFF_TOOLCHAIN_OK"
with Path(os.environ["PREFLIGHT_CALLS"]).open("a") as handle:
    handle.write(json.dumps({"kind": kind, "argv": sys.argv[1:]}) + "\n")
if "--output-last-message" in sys.argv:
    Path(sys.argv[sys.argv.index("--output-last-message") + 1]).write_text(answer)
else:
    print(json.dumps({"result": answer}))
"""
        )
        executable.chmod(0o755)
        receipt = work / "receipt.json"
        result = run_manager(
            config,
            "preflight",
            "--receipt",
            str(receipt),
            cli=executable,
            extra_env={"PREFLIGHT_CALLS": str(calls)},
        )
        observed = (
            []
            if not calls.exists()
            else [json.loads(line) for line in calls.read_text().splitlines()]
        )
        rows = [] if not receipt.exists() else json.loads(receipt.read_text())["targets"]
        grouped = sorted(tuple(row["roles"]) for row in rows)
        expected_groups = (
            [tuple(sorted(pins))] if expected == 1 else sorted((role,) for role in pins)
        )
        verified = run_manager(config, "verify-preflight-receipt", "--receipt", str(receipt))
        assert (
            result.returncode == 0
            and sum(call["kind"] == "readiness" for call in observed) == expected
            and sum(call["kind"] == "toolchain" for call in observed)
            == (1 if "coder" in pins else 0)
            and grouped == expected_groups
            and verified.returncode == 0
        ), "READINESS PROBE GROUPING LOST: " + repr(
            (index, observed, rows, result.stderr, verified.stderr)
        )


def test_external_preflight_binds_native_challenge_and_consumes_once(tmp_path: Path) -> None:
    """Synthetic host observations qualify parsing/binding, never a live host."""
    import copy
    from datetime import UTC, datetime, timedelta

    config = seeded_config(tmp_path)
    doc = yaml.safe_load(config.read_text())
    doc["workflow"]["mode"] = "delegated"
    doc["workflow"]["allowed_harnesses"] = ["codex"]
    doc["role_models"]["codex"] = {
        role: {
            "model": "astra" if role == "planner" else "sol",
            "effort": "medium" if role == "critic" else "high",
        }
        for role in ("planner", "reviewer", "coder", "critic")
    }
    config.write_text(yaml.safe_dump(doc))
    coordinator = {"harness": "codex", "machine_id": "fixture-machine", "session_id": "coordinator"}
    with tempfile.TemporaryDirectory(
        prefix="external-preflight-proof-", dir=ROOT / ".kickoff"
    ) as scratch:
        directory = Path(scratch) / "pending"
        owner = Path(scratch) / "owner.json"
        missing_owner = run_manager(
            config,
            "prepare-external-preflight",
            "--directory",
            str(directory),
            "--coordinator",
            json.dumps(coordinator),
            "--launcher",
            "synthetic supported host",
            "--scope",
            "one synthetic qualification",
            "--coder-posture",
            "danger-full-access",
        )
        assert missing_owner.returncode != 0 and "scoped owner evidence" in missing_owner.stderr, (
            "UNAUTHORIZED CODER POSTURE ACCEPTED"
        )
        owner.write_text(
            json.dumps(
                {
                    "source": "synthetic owner instruction",
                    "reference": "fixture",
                    "statement": "Use existing coder posture for this fixture only",
                }
            )
        )
        prepared = run_manager(
            config,
            "prepare-external-preflight",
            "--directory",
            str(directory),
            "--coordinator",
            json.dumps(coordinator),
            "--launcher",
            "synthetic supported host",
            "--scope",
            "one synthetic qualification",
            "--coder-posture",
            "danger-full-access",
            "--owner-evidence",
            str(owner),
        )
        assert prepared.returncode == 0, prepared.stderr
        request = json.loads((directory / "request.json").read_text())
        token = Path(request["probe_path"]).read_text()
        observations = []
        for index, target in enumerate(request["targets"]):
            worker = {**coordinator, "session_id": f"worker-{index}"}
            prompt = (directory / f"prompt-{index}.txt").read_text()
            assert token not in prompt, "CHALLENGE DISCLOSED IN PROMPT"
            sandbox = "dangerFullAccess" if target["write_enabled"] else "readOnly"
            now = datetime.now(UTC).isoformat()
            result = {"answer": "KICKOFF_PREFLIGHT_OK " + token, "toolchain": None}
            if target["write_enabled"]:
                result["toolchain"] = {
                    "command": "./bin/python -c pass",
                    "exit_code": 0,
                    "stdout": "",
                    "stderr": "",
                }
            assignment_id = hashlib.sha256(f"assignment-{index}".encode()).hexdigest()
            observations.append(
                {
                    "launch": {
                        "address": worker,
                        "route": {"cwd": str(ROOT)},
                        "launch": {
                            "address": worker,
                            "state": "created",
                            "effective_source": "codex-thread-start",
                            "effective": {
                                "model": target["model"],
                                "effort": target["effort"],
                                "sandbox": sandbox,
                                "sandbox_policy": {"type": sandbox},
                                "approval_policy": "never",
                            },
                            "observed_at": now,
                            "mismatches": [],
                        },
                    },
                    "assignment": {
                        "message_id": assignment_id,
                        "envelope": {
                            "sender": coordinator,
                            "to": worker,
                            "sent_at": now,
                            "body": prompt,
                        },
                    },
                    "response": {
                        "envelope": {
                            "sender": worker,
                            "to": coordinator,
                            "sent_at": now,
                            "reply_to": assignment_id,
                            "body": json.dumps(result),
                        }
                    },
                }
            )
        evidence = Path(scratch) / "observations.json"
        receipt = Path(scratch) / "receipt.json"

        def collect(rows: list[dict]) -> subprocess.CompletedProcess[str]:
            evidence.write_text(json.dumps(rows))
            return run_manager(
                config,
                "collect-external-preflight",
                "--directory",
                str(directory),
                "--observations",
                str(evidence),
                "--receipt",
                str(receipt),
            )

        controls = []
        for field, value in (
            ("model", "wrong-model"),
            ("effort", "low"),
            ("sandbox", "unknown"),
            ("approval_policy", "on-request"),
        ):
            bad = copy.deepcopy(observations)
            bad[0]["launch"]["launch"]["effective"][field] = value
            controls.append((bad, "effective routing/posture"))
        bad = copy.deepcopy(observations)
        bad[0]["launch"]["launch"]["observed_at"] = (
            datetime.fromisoformat(request["created_at"]) - timedelta(seconds=1)
        ).isoformat()
        controls.append((bad, "stale or uncorrelated"))
        bad = copy.deepcopy(observations)
        bad[0]["response"]["envelope"]["reply_to"] = "0" * 64
        controls.append((bad, "stale or uncorrelated"))
        bad = copy.deepcopy(observations)
        bad[0]["response"]["envelope"]["sender"] = coordinator
        controls.append((bad, "stale or uncorrelated"))
        bad = copy.deepcopy(observations)
        result = json.loads(bad[0]["response"]["envelope"]["body"])
        result["answer"] = "KICKOFF_PREFLIGHT_OK " + "0" * 64
        bad[0]["response"]["envelope"]["body"] = json.dumps(result)
        controls.append((bad, "challenge response refused"))
        bad = copy.deepcopy(observations)
        coder = next(i for i, t in enumerate(request["targets"]) if t["write_enabled"])
        result = json.loads(bad[coder]["response"]["envelope"]["body"])
        result["toolchain"]["exit_code"] = 1
        bad[coder]["response"]["envelope"]["body"] = json.dumps(result)
        controls.append((bad, "coder toolchain verification failed"))
        bad = copy.deepcopy(observations)
        old_worker = bad[1]["launch"]["address"]
        shared_worker = bad[0]["launch"]["address"]
        bad[1]["launch"]["address"] = shared_worker
        bad[1]["launch"]["launch"]["address"] = shared_worker
        bad[1]["assignment"]["envelope"]["to"] = shared_worker
        bad[1]["response"]["envelope"]["sender"] = shared_worker
        assert old_worker != shared_worker
        controls.append((bad, "independent identity mismatch"))
        controls.append((observations[:-1], "incomplete observations"))
        for bad, reason in controls:
            refused = collect(bad)
            assert refused.returncode != 0 and reason in refused.stderr, (
                "INVALID EXTERNAL QUALIFICATION ACCEPTED",
                reason,
                refused.stdout,
                refused.stderr,
            )
            assert not receipt.exists() and Path(request["probe_path"]).exists()
        original_request = (directory / "request.json").read_text()
        changed_request = {**request, "candidate_id": "0" * 64}
        (directory / "request.json").write_text(json.dumps(changed_request))
        drifted = collect(observations)
        assert drifted.returncode != 0 and "candidate changed" in drifted.stderr, (
            "CANDIDATE DRIFT ACCEPTED"
        )
        (directory / "request.json").write_text(original_request)
        old_request = {
            **request,
            "created_at": (datetime.now(UTC) - timedelta(seconds=300)).isoformat(),
        }
        (directory / "request.json").write_text(json.dumps(old_request))
        slow = copy.deepcopy(observations)
        earlier = (datetime.now(UTC) - timedelta(seconds=180)).isoformat()
        slow[0]["launch"]["launch"]["observed_at"] = earlier
        slow[0]["assignment"]["envelope"]["sent_at"] = earlier
        late = collect(slow)
        assert late.returncode != 0 and "preflight deadline" in late.stderr, (
            "OVERDUE PREFLIGHT ACCEPTED"
        )
        (directory / "request.json").write_text(original_request)
        accepted = collect(observations)
        assert accepted.returncode == 0, ("EXTERNAL QUALIFICATION REFUSED", accepted.stderr)
        assert not Path(request["probe_path"]).exists()
        verified = run_manager(config, "verify-preflight-receipt", "--receipt", str(receipt))
        assert verified.returncode == 0, verified.stderr
        initial = run_manager(
            config, "verify-preflight-receipt", "--receipt", str(receipt), "--for-init"
        )
        assert initial.returncode == 0, initial.stderr
        saved_receipt = receipt.read_text()
        drifted_receipt = json.loads(saved_receipt)
        drifted_receipt["external"]["request"]["candidate_id"] = "0" * 64
        receipt.write_text(json.dumps(drifted_receipt))
        stale_init = run_manager(
            config, "verify-preflight-receipt", "--receipt", str(receipt), "--for-init"
        )
        assert (
            stale_init.returncode != 0 and "candidate changed before init" in stale_init.stderr
        ), "STALE INIT QUALIFICATION ACCEPTED"
        receipt.write_text(saved_receipt)
        replay = collect(observations)
        assert replay.returncode != 0 and "already consumed" in replay.stderr, (
            "CHALLENGE REPLAY ACCEPTED"
        )
        saved = json.loads(receipt.read_text())
        saved["external"]["observations"][0]["launch"]["launch"]["effective"]["sandbox"] = (
            "dangerFullAccess"
        )
        receipt.write_text(json.dumps(saved))
        mutated = run_manager(config, "verify-preflight-receipt", "--receipt", str(receipt))
        assert mutated.returncode != 0, "MUTATED EXTERNAL RECEIPT ACCEPTED"
        # The default needs no ruling and must still prove a bounded writer.
        directory = Path(scratch) / "bounded"
        default = run_manager(
            config,
            "prepare-external-preflight",
            "--directory",
            str(directory),
            "--coordinator",
            json.dumps(coordinator),
            "--launcher",
            "synthetic supported host",
            "--scope",
            "bounded writer qualification",
        )
        assert default.returncode == 0, default.stderr
        request = json.loads((directory / "request.json").read_text())
        token = Path(request["probe_path"]).read_text()
        for index, observed in enumerate(observations):
            now = datetime.now(UTC).isoformat()
            launch = observed["launch"]["launch"]
            launch["observed_at"] = now
            if request["targets"][index]["write_enabled"]:
                launch["effective"]["sandbox"] = "workspaceWrite"
                launch["effective"]["sandbox_policy"]["type"] = "workspaceWrite"
            observed["assignment"]["envelope"]["body"] = (
                directory / f"prompt-{index}.txt"
            ).read_text()
            observed["assignment"]["envelope"]["sent_at"] = now
            observed["response"]["envelope"]["sent_at"] = now
            result = json.loads(observed["response"]["envelope"]["body"])
            result["answer"] = "KICKOFF_PREFLIGHT_OK " + token
            observed["response"]["envelope"]["body"] = json.dumps(result)
        receipt = Path(scratch) / "bounded-receipt.json"
        bounded = collect(observations)
        assert bounded.returncode == 0, ("BOUNDED EXTERNAL QUALIFICATION REFUSED", bounded.stderr)


def test_invoking_harness_is_named_by_its_own_marker_and_bound_at_init(
    tmp_path: Path,
) -> None:
    """An AGY primary qualifies on the same facts as any primary, and identity cannot drift."""
    agy, claude, codex = {"ANTIGRAVITY_AGENT": "1"}, {"CLAUDECODE": "1"}, {"CODEX_THREAD_ID": "t"}
    config = seeded_config(tmp_path)
    for environment, expected in (
        (claude, "claude"),
        (agy, "agy"),
        (codex, "codex"),
        ({}, "codex"),
    ):
        shown = run_manager(config, "show", "models", extra_env=environment)
        assert f"this harness ({expected})" in shown.stdout, (expected, shown.stderr)
    both = run_manager(config, "show", "models", extra_env={**codex, **agy})
    assert both.returncode != 0 and "ambiguous invoking harness" in both.stderr, (
        "INHERITED MARKER DECIDED IDENTITY"
    )

    stub = tmp_path / "codex"
    stub.write_text(
        f"#!{sys.executable}\nimport sys\nfrom pathlib import Path\n"
        "if sys.argv[1:] == ['--version']:\n    print('stub-codex 1.0'); raise SystemExit\n"
        "token = Path('.kickoff-capability-probe').read_text()\n"
        "out = sys.argv[sys.argv.index('--output-last-message') + 1]\n"
        "Path(out).write_text('KICKOFF_PREFLIGHT_OK ' + token)\n"
    )
    stub.chmod(0o755)
    receipt = tmp_path / "receipt.json"
    unconfigured = run_manager(config, "preflight", "--receipt", str(receipt), extra_env=agy)
    assert unconfigured.returncode != 0 and "not permitted" in unconfigured.stderr, (
        "UNCONFIGURED AGY PRIMARY NOT REFUSED"
    )

    document = yaml.safe_load(config.read_text())
    settings = document["workflow"]
    settings["allowed_harnesses"] = ["claude", "codex", "agy"]
    settings["primary_models"]["agy"] = "neon"
    config.write_text(yaml.safe_dump(document))
    missing = run_manager(config, "preflight", "--receipt", str(receipt), extra_env=agy)
    assert missing.returncode != 0 and "adviser_models pins" in missing.stderr, (
        "AGY ALLOWED WITHOUT ITS OWN ADVISER PINS"
    )
    settings["adviser_models"]["agy"] = {"reviewer": ["sol"], "critic": ["sol"]}
    settings["mode"] = "auto"
    config.write_text(yaml.safe_dump(document))
    ineligible = run_manager(config, "preflight", "--receipt", str(receipt), extra_env=agy)
    assert ineligible.returncode != 0 and "only as an eligible primary" in ineligible.stderr, (
        "AGY QUALIFIED THE DELEGATED ROUTE"
    )
    settings["eligible_primary_models"].append("neon")
    config.write_text(yaml.safe_dump(document))
    made = run_manager(config, "preflight", "--receipt", str(receipt), cli=stub, extra_env=agy)
    assert made.returncode == 0, made.stderr
    proved = json.loads(receipt.read_text())
    assert (proved["harness"], proved["workflow"]["primary_model"]) == ("agy", "neon")
    assert [target["cli"] for target in proved["targets"]] == ["codex"]
    usage = proved["workflow"]["usage"]
    assert (usage["state"], usage["primary"]) == ("not-covered", None), "UNMEASURED USAGE RECORDED"
    stranded_receipt = tmp_path / "stranded.json"
    stranded = run_manager(
        config,
        "preflight",
        "--receipt",
        str(stranded_receipt),
        extra_env={**agy, "KICKOFF_CLI_CODEX": str(tmp_path / "absent-codex")},
    )
    assert stranded.returncode != 0 and "no direct launcher" in stranded.stderr, (
        "AGY PRIMARY REVIEWED ITSELF THROUGH A NONEXISTENT LAUNCHER"
    )
    assert not stranded_receipt.exists()

    for environment, refusal in (
        (agy, None),
        (claude, "different invoking harness"),
        ({}, "different invoking harness"),
    ):
        checked = run_manager(
            config,
            "verify-preflight-receipt",
            "--receipt",
            str(receipt),
            "--for-init",
            extra_env=environment,
        )
        if refusal is None:
            assert checked.returncode == 0, checked.stderr
        else:
            assert checked.returncode != 0 and refusal in checked.stderr, (
                "RECEIPT ACCEPTED BY ANOTHER INVOKING HARNESS"
            )


def test_strategist_config_toggle_pins_and_command_rendering(tmp_path: Path) -> None:
    config = tmp_path / "kickoff.yaml"
    config.write_text((ROOT / "kickoff.yaml").read_text())
    shown = run_manager(config, "show", "strategist")
    assert shown.returncode == 0, shown.stderr
    assert "auto_after_kickoff: true" in shown.stdout, "STRATEGIST AUTO DEFAULT LOST"
    assert "model=neon" in shown.stdout and "effort=high" in shown.stdout
    assert "hard=3600s idle=1200s" in shown.stdout

    disabled = run_manager(
        config,
        "set-strategist",
        "auto_after_kickoff=false",
        "model=gpt-6.3-astra",
        "effort=high",
    )
    assert disabled.returncode == 0, disabled.stderr
    updated = yaml.safe_load(config.read_text())
    assert updated["strategist"] == {
        "auto_after_kickoff": False,
        "model": "gpt-6.3-astra",
        "effort": "high",
    }, "STRATEGIST SETTINGS DID NOT PERSIST"

    saved = config.read_bytes()
    bad = run_manager(config, "set-strategist", "auto_after_kickoff=maybe")
    assert bad.returncode == 2 and config.read_bytes() == saved, (
        "INVALID STRATEGIST TOGGLE WAS ACCEPTED OR CORRUPTED CONFIG"
    )

    rendered = run_manager(
        config,
        "render-command",
        "--json",
        *routing_arguments(
            tmp_path,
            venue="codex",
            model="gpt-6.3-astra",
            effort="high",
            role="strategist",
        ),
    )
    assert rendered.returncode == 0, rendered.stderr
    command = json.loads(rendered.stdout)
    assert command[command.index("-s") + 1] == "workspace-write", (
        "STRATEGIST LOST PLAN WRITE POSTURE"
    )
    assert "gpt-6.3-astra" in command
    assert "budget is 12 queries" in command[-1]

    restored = run_manager(config, "reset", "strategist")
    assert restored.returncode == 0, restored.stderr
    assert yaml.safe_load(config.read_text())["strategist"] == {
        "auto_after_kickoff": True,
        "model": "neon",
        "effort": "high",
    }, "STRATEGIST RESET LOST SHIPPED DEFAULTS"
