"""Grok Build cloud agents, formerly Cursor's: one VM per run, the hook file at `/agent`, and the repo `AGENTS.md`
cloud section, as `references/grok-build/cloud.md` describes.

The checks read the repo the agent runs on: the clone of the last source in the source list that is
cloned. A source the list names that isn't cloned is a `gap`.

The cloud agents run Cursor's engine, so read and write are Cursor's. The project hook
calls the script with `--harness grok-build --env cloud`.
"""
from __future__ import annotations

import os
import re
import shlex
from pathlib import Path

from . import HARNESS, LABEL as _LABEL, read_cursor as _read, write_cursor as _write
from ...checks import Cell, cell, clone_gaps, na, read_json, skill_problems
from ...sources import HARNESS_SECTION, section

ID, LABEL = HARNESS, _LABEL
ENV = "cloud"
SOCKET = Path("/run/cursor/api.sock")
ENV_FILE = Path(".cursor/environment.json")
AGENTS = Path("AGENTS.md")
# The section Cursor documents for cloud-only instructions in the repo `AGENTS.md`.
CLOUD_SECTION = "## Cursor Cloud specific instructions"
# The daemon runs from `/agent` and loads project hooks only from this file, at startup.
HOOKS = Path("/agent/.cursor/hooks.json")
# A cloud agent runs these. beforeMCPExecution is in the file for the CLI and does not run here.
RAN = ("beforeShellExecution", "beforeReadFile", "preToolUse")
NOT_RAN = "beforeMCPExecution"
# The keys a declared config may set, as `references/grok-build/cloud.md` > 'Config' lists them.
KEYS = ("secrets",)
_HARNESS = re.compile(r"--harness(?:\s+|=)grok-build(?:\s|$)")
_ENV = re.compile(r"--env(?:\s+|=)cloud(?:\s|$)")


def present(home: Path) -> bool:
    """A cloud VM has the agent API socket. A `--home` fixture on that VM still sees it,
    the same way a CLI on PATH is seen from the real machine."""
    return SOCKET.is_socket()


def read(payload: dict):
    return _read(payload)


def write(denials: list, asks=()) -> str:
    return _write(denials, asks)


# --- the checks ----------------------------------------------------------------------------


def check_instructions(ctx) -> Cell:
    """The clone has an environment file with an install command, and the repo `AGENTS.md` has
    Cursor's cloud section, which links the cloud instructions file the agent applies itself."""
    gaps = clone_gaps(ctx)
    if ctx.setup.clone is None:
        return cell(gaps + [("gap", "no clone of a source: can't see .cursor/environment.json or AGENTS.md")])
    env_path = ctx.setup.clone / ENV_FILE
    declared = ctx.setup.file(ID, "instructions", ENV)
    if not env_path.is_file():
        if declared is None:
            return cell(gaps + [("gap", "this repo has no .cursor/environment.json")])
        return cell(gaps + [("FAIL", f"no {ctx.show(env_path)}")])
    data = read_json(env_path)
    problems = gaps
    if not isinstance(data, dict) or not isinstance(data.get("install"), str) or not data["install"].strip():
        problems.append(("FAIL", f"{ctx.show(env_path)} needs an install command"))
    if declared is None:
        problems.append(("gap", "setup/harnesses.json names no instructions for Grok Build's cloud environment"))
        return cell(problems)
    if not section(declared.read_text(), HARNESS_SECTION):
        problems.append(("FAIL", f"{ctx.show(declared)} has no `{HARNESS_SECTION}` section"))
    agents = ctx.setup.clone / AGENTS
    body = section(agents.read_text(), CLOUD_SECTION) if agents.is_file() else ""
    relative = ctx.setup.relative(declared)
    if not body:
        problems.append(("FAIL", f"{ctx.show(agents)} has no `{CLOUD_SECTION}` section; the agent reads it at start"))
    elif relative not in body:
        problems.append(("FAIL", f"{ctx.show(agents)}'s `{CLOUD_SECTION}` section doesn't point at {relative}"))
    return cell(problems)


def check_guardrails(ctx) -> Cell:
    """The events a cloud agent runs, in the one file its daemon loads, resolve to an existing
    `pre_tool_hook.py`. beforeMCPExecution does not run here."""
    path = HOOKS
    if not path.is_file():
        return Cell("FAIL", [f"no {path}: the daemon loads hooks only from it, at startup; the Build writes it"])
    hooks = read_json(path)
    hooks = hooks.get("hooks") if isinstance(hooks, dict) else None
    hooks = hooks if isinstance(hooks, dict) else {}
    problems = []
    for event in RAN:
        commands = [h.get("command") for h in (hooks.get(event) or []) if isinstance(h, dict)]
        problem = _resolves(ctx, path, commands)
        if problem:
            problems.append((problem[0], f"{event}: {problem[1]}"))
    problems.append(("gap", f"{NOT_RAN} does not run on a cloud agent"))
    return cell(problems)


def check_sandbox(ctx) -> Cell:
    return Cell("gap", ["network mode is set in the dashboard; nothing on the VM shows it"])


def check_plugins(ctx) -> Cell:
    return Cell("gap", ["MCP servers are connected in the dashboard; nothing on the VM lists them"])


def check_skills(ctx) -> Cell:
    """Each listed skill is in a folder the cloud agent scans."""
    folders = [ctx.home / ".cursor/skills", ctx.home / ".agents/skills"]
    for source in (s for s in ctx.setup.sources if s.cloned()):
        folders += [source.clone / ".cursor/skills", source.clone / ".agents/skills"]
    return cell(skill_problems(ctx, folders))


def check_config(ctx) -> Cell:
    """The declared config's `secrets` are set as environment variables, by name only."""
    source = ctx.setup.file(ID, "config", ENV)
    if source is None:
        return na("setup/harnesses.json names no Grok Build cloud config")
    declared = read_json(source)
    if not source.is_file() or declared is None:
        return Cell("FAIL", [f"{ctx.show(source)} isn't a JSON object"])
    problems = []
    for key in declared:
        if key not in KEYS:
            problems.append(("gap", f"{source.name}: `{key}` has no Grok Build cloud setting"))
    secrets = [s for s in declared.get("secrets", []) if isinstance(s, str)]
    if secrets and ctx.home != Path.home().resolve():
        problems.append(("gap", "secrets are checked only in the real home"))
    elif secrets:
        missing = [s for s in secrets if not os.environ.get(s)]  # the name only: a value is never read out
        if missing:
            problems.append(("FAIL", f"secret {', '.join(missing)} is not set; add it in the dashboard"))
    return cell(problems)


def _resolves(ctx, path: Path, commands: list):
    """None when one command runs an existing `pre_tool_hook.py` for Cursor's payload, with `--env cloud`."""
    if not commands or not isinstance(commands[0], str):
        return ("FAIL", f"{ctx.show(path)} has no command")
    command = commands[0]
    script = _script(command)
    if script is None or not _HARNESS.search(command) or not _ENV.search(command):
        return ("FAIL", f"{ctx.show(path)} does not run pre_tool_hook.py --harness grok-build --env cloud")
    if not script.is_file():
        return ("FAIL", f"{ctx.show(path)} runs {ctx.show(script)}, which doesn't exist")
    return None


def _script(command: str):
    """The `pre_tool_hook.py` path a command names, with $HOME and ~/ expanded."""
    try:
        words = shlex.split(command)
    except ValueError:
        return None
    raw = next((w for w in words if w.endswith("pre_tool_hook.py")), None)
    if raw is None:
        return None
    home = str(Path.home())
    expanded = raw.replace("${HOME}", home).replace("$HOME", home)
    if expanded.startswith("~/"):
        expanded = home + expanded[1:]
    return Path(expanded)
