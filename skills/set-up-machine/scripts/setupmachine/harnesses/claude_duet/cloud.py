"""Claude Duet threads: each one a Claude Code session in its own cloud container, which the app starts
with no setup script, user settings or hook from the user, as `references/claude-duet/cloud.md` describes.

A thread runs Claude Code, so the hook reads and answers in Claude Code's format. No hook runs in a thread,
so the agent checks a command by hand, and every ask row is refused: nothing shows the hook that the user
will be asked. A file the agent writes during the thread doesn't load, so the checks compare the files
with their sources, and the instructions cell names the gap.
"""
from __future__ import annotations

import dataclasses
import os
from pathlib import Path

from .. import claude_code
from ...checks import Cell, cell, harness_instructions_problem, link_problem, na, read_json
from ...hook import ToolCall

ID, LABEL = "claude-duet", "Claude Duet"
ENV = "cloud"
FOLDER = claude_code.FOLDER
# The agent writes this file as the first setup step: nothing else tells a thread from a Claude Code cloud
# session, since both set CLAUDE_CODE_REMOTE=true. claude_code/cloud.py reads it too.
MARKER = Path(".local/share/agents/claude-duet.json")
# What only Claude Duet needs, beside Claude Code's own file, since a thread runs Claude Code.
DUET_RULES = FOLDER / "rules/duet-instructions.md"
# The by-hand check runs the hook script in the skills clone, beside this verifier: a thread installs no
# skill, since the app has the agent ask the user before it installs what a source lists.
HOOK_SCRIPT = Path(__file__).resolve().parents[3] / "pre_tool_hook.py"
# The keys a declared Claude Duet config may set, as `references/claude-duet/cloud.md` > 'Config' lists them.
KEYS = ("connectors", "channels")


def present(home: Path) -> bool:
    return (home / MARKER).is_file()


# --- the hook ------------------------------------------------------------------------------


def read(payload: dict) -> ToolCall:
    """Claude Code's PreToolUse payload, which the agent pipes in by hand. No hook runs, so no prompt is
    sure to reach the user: every ask row is refused."""
    call = claude_code.read(payload)
    return dataclasses.replace(call, unattended="Claude Duet, where the agent checks the call by hand",
                               no_native_ask=True)


write = claude_code.write


# --- the checks ----------------------------------------------------------------------------


def check_instructions(ctx) -> Cell:
    """`CLAUDE.md` links to the shared file, Claude Code's and Claude Duet's own rule files match their
    sources, and auto memory is off. The files load only when the agent reads them."""
    problems = [link_problem(ctx, ctx.home / FOLDER / "CLAUDE.md"),
                harness_instructions_problem(ctx, claude_code.ID, ctx.home / claude_code.HARNESS_INSTRUCTIONS),
                harness_instructions_problem(ctx, ID, ctx.home / DUET_RULES)]
    if ctx.setup.file(ID, "instructions") is None:
        problems.append(("gap", "setup/harnesses.json names no instructions for Claude Duet"))
    # The app sets the variable for each thread; on another machine, as with a `--home` fixture, it is unset.
    if os.environ.get("CLAUDE_CODE_DISABLE_AUTO_MEMORY") != "1":
        problems.append(("gap", "CLAUDE_CODE_DISABLE_AUTO_MEMORY isn't 1 here, so auto memory may be on"))
    problems.append(("gap", "a file written during the thread doesn't load; the agent reads each one"))
    return cell([p for p in problems if p])


def check_guardrails(ctx) -> Cell:
    """No hook runs in a thread. The by-hand check runs the hook script in the skills clone."""
    if not HOOK_SCRIPT.is_file():
        return Cell("FAIL", [f"no pre_tool_hook.py at {HOOK_SCRIPT} for the by-hand check; clone the skills repo"])
    return Cell("gap", [f"no hook runs in a thread: check a command by hand with {HOOK_SCRIPT.name} "
                        "--harness claude-duet; auto mode and the app's own approvals decide each call"])


def check_sandbox(ctx) -> Cell:
    return na("the app runs each thread in its own container; no file shows its network")


def check_plugins(ctx) -> Cell:
    """Connectors come from the claude.ai account, so each one `installs.json` or the declared config names
    is a gap the user confirms in the app."""
    names = [e["name"] for e in ctx.setup.plugins(ID)] + [n for n in _declared(ctx).get("connectors", [])
                                                          if isinstance(n, str)]
    if not names:
        return na("no connector is declared for Claude Duet; connectors come from the claude.ai account")
    return Cell("gap", [f"{name}: connect it in the app and check its sign-in; no file shows it"
                        for name in dict.fromkeys(names)])


def check_skills(ctx) -> Cell:
    """A thread installs no skill: the app has the agent ask the user before it installs what a source lists,
    and a skill installed during the thread isn't a slash command anyway. The agent reads each listed skill's
    `SKILL.md` in its source repo's clone."""
    return Cell("gap", ["skills aren't installed in a thread; the agent reads each listed skill's SKILL.md "
                        "in its source repo's clone"])


def check_config(ctx) -> Cell:
    """The declared config's connectors are checked in the plugins column; its channels live in the app."""
    source = ctx.setup.file(ID, "config", ENV)
    if source is None:
        return na("setup/harnesses.json names no Claude Duet config")
    declared = _declared(ctx)
    if not declared:
        return Cell("FAIL", [f"{ctx.show(source)} isn't a JSON object"])
    problems = [("gap", f"{source.name}: `{key}` has no Claude Duet setting; it is set in the app")
                for key in declared if key not in KEYS]
    if declared.get("channels"):
        problems.append(("gap", f"{len(declared['channels'])} channels: check each in the app; no file shows them"))
    return cell(problems)


def _declared(ctx) -> dict:
    source = ctx.setup.file(ID, "config", ENV)
    data = read_json(source) if source is not None else {}
    return data if isinstance(data, dict) else {}
