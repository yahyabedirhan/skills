"""Grok Build's `grok` CLI: everything it reads is in `~/.grok/`, as `references/grok-build/cli.md` describes.

Its instructions are `~/.grok/AGENTS.md`, a link to the shared file, and `~/.grok/rules/harness-instructions.md`. Its settings, permission lists, sandbox, memory switch, MCP servers and declared config's keys are in `~/.grok/config.toml`. Its hook is `~/.grok/hooks/set-up-machine.json`. Grok also loads Claude Code's and Cursor's files unless `[compat.claude]` and `[compat.cursor]` turn that off; set-up-machine turns it off, so the shared file loads once and only this harness's hook runs.
"""
from __future__ import annotations

import re
from pathlib import Path

from . import GROK, HARNESS, LABEL, check_plugins as _plugins, check_skills as _skills, env_problem
from . import read_grok as read, write_grok as write  # noqa: F401  (the hook's read and write)
from .. import claude_code
from ... import checks
from ...checks import (Cell, any_wired_problem, as_list, cell, dig, harness_instructions_problem, link_problem, na,
                       on_path, personal_problems, read_json, read_toml)

ID = HARNESS
ENV = "cli"
CONFIG = GROK / "config.toml"
HOOKS = GROK / "hooks/set-up-machine.json"
HARNESS_INSTRUCTIONS = GROK / "rules/harness-instructions.md"
# The run mode and sandbox profile set-up-machine sets: the classifier reviews risky calls, and
# shell commands write only to the working folder, `~/.grok/` and temp.
PERMISSION_MODE = "auto"
SANDBOX = "workspace"
NO_TOML = ("gap", "this Python has no tomllib, so ~/.grok/config.toml can't be read")


def present(home: Path) -> bool:
    return (home / CONFIG).exists() or on_path(home, "grok")


def _config(ctx) -> tuple:
    """(the config table, None), or (None, the problem)."""
    if checks.tomllib is None:
        return None, NO_TOML
    data = read_toml(ctx.home / CONFIG)
    return (data, None) if data is not None else (None, ("FAIL", f"{ctx.show(ctx.home / CONFIG)} isn't valid TOML"))


def check_instructions(ctx) -> Cell:
    """`AGENTS.md` links to the shared file, Grok's own instructions match their source, memory is off, and Grok loads no Claude Code or Cursor rules, agents or skills beside them."""
    config, bad = _config(ctx)
    if bad:
        return cell([bad])
    problems = [link_problem(ctx, ctx.home / GROK / "AGENTS.md"),
                harness_instructions_problem(ctx, HARNESS, ctx.home / HARNESS_INSTRUCTIONS)]
    if dig(config, "memory", "enabled") is not False:
        problems.append(("FAIL", f"[memory] enabled isn't false in {ctx.show(ctx.home / CONFIG)}"))
    problems += _compat_problems(ctx, config, ("rules", "agents", "skills", "mcps"))
    return cell([p for p in problems if p])


def check_guardrails(ctx) -> Cell:
    """The hook file runs the hook with `--env cli` for every tool, no Claude Code or Cursor hook runs beside it, and each personal permission has its entry in Grok's lists or Claude Code's, which Grok always merges."""
    config, bad = _config(ctx)
    if bad:
        return cell([bad])
    path = ctx.home / HOOKS
    commands = [h.get("command") for group in as_list(dig(read_json(path) or {}, "hooks", "PreToolUse"))
                if isinstance(group, dict) and group.get("matcher") in (None, "", ".*", "*")
                for h in as_list(group.get("hooks")) if isinstance(h, dict)]
    problems = [any_wired_problem(ctx, path, commands, HARNESS) or env_problem(ctx, path, commands, ENV)]
    problems += _compat_problems(ctx, config, ("hooks",))
    lists = claude_code.native_lists(read_json(ctx.home / ".claude/settings.json") or {})
    for name, entries in native_lists(config).items():
        lists[name] += entries
    problems += personal_problems(ctx, lists, ctx.home / CONFIG)
    return cell([p for p in problems if p])


def check_sandbox(ctx) -> Cell:
    """Grok runs in Auto mode with the workspace sandbox."""
    config, bad = _config(ctx)
    if bad:
        return cell([bad])
    where = ctx.show(ctx.home / CONFIG)
    problems = []
    if dig(config, "ui", "permission_mode") != PERMISSION_MODE:
        problems.append(("FAIL", f"{where} lacks [ui] permission_mode = \"{PERMISSION_MODE}\""))
    if dig(config, "sandbox", "profile") != SANDBOX:
        problems.append(("FAIL", f"{where} lacks [sandbox] profile = \"{SANDBOX}\""))
    return cell(problems)


def check_plugins(ctx) -> Cell:
    config, bad = _config(ctx)
    if bad:
        return cell([bad])
    servers = config.get("mcp_servers") if isinstance(config.get("mcp_servers"), dict) else {}
    return _plugins(ctx, servers, f"[mcp_servers] of {ctx.show(ctx.home / CONFIG)}")


def check_skills(ctx) -> Cell:
    return _skills(ctx, GROK)


def check_config(ctx) -> Cell:
    """Each leaf key the declared config sets, such as `[models] default`, has the same value in `~/.grok/config.toml`. Keys the declared file leaves out stay the user's, so tables are compared key by key."""
    source = ctx.setup.file(ID, "config", ENV)
    if source is None:
        return na(f"setup/harnesses.json names no {LABEL} CLI config")
    if checks.tomllib is None:
        return cell([NO_TOML])
    declared = read_toml(source)
    if declared is None:
        return cell([("FAIL", f"{ctx.show(source)} isn't valid TOML")])
    config, bad = _config(ctx)
    if bad:
        return cell([bad])
    flat, have = checks.leaf_keys(declared), checks.leaf_keys(config)
    problems = []
    for key in _differing(declared, config) + [k for k in checks.DEFAULT_KEYS[ID] if k in flat]:
        if key in checks.DEFAULT_KEYS[ID]:
            problem = checks.default_problem(ctx, ID, key, flat[key], have.get(key), ctx.home / CONFIG)
            problems += [problem] if problem and problem not in problems else []
        else:
            problems.append(("FAIL", f"{key} in {ctx.show(ctx.home / CONFIG)} differs from the declared {source.name}"))
    return cell(problems)


def _differing(declared: dict, actual, prefix: str = "") -> list:
    """The dotted names of the declared leaf keys `actual` doesn't hold with the same value. The values are never printed: they are personal."""
    found = []
    for key, value in declared.items():
        name, have = f"{prefix}{key}", actual.get(key) if isinstance(actual, dict) else None
        if isinstance(value, dict):
            found += _differing(value, have, f"{name}.")
        elif have != value:
            found.append(name)
    return found


def _compat_problems(ctx, config: dict, keys: tuple) -> list:
    """A FAIL per compatibility loader in `keys` that isn't off for Claude Code and for Cursor."""
    return [("FAIL", f"[compat.{tool}] {key} isn't false in {ctx.show(ctx.home / CONFIG)}")
            for tool in ("claude", "cursor") for key in keys if dig(config, "compat", tool, key) is not False]


def native_lists(config: dict) -> dict:
    """`[permission]`'s deny, ask and allow entries, as (kind, text) pairs: the compact lists, such as `Bash(rm -rf *)` and `MCPTool(server__tool)`, and the verbose `rules`."""
    lists = {"deny": [], "ask": [], "allow": []}
    for name in lists:
        for entry in as_list(dig(config, "permission", name)):
            parsed = _mcp_entry(entry) or claude_code._entry(entry)
            if parsed:
                lists[name].append(parsed)
    for rule in as_list(dig(config, "permission", "rules")):
        if isinstance(rule, dict) and rule.get("action") in lists:
            parsed = _rule_entry(rule)
            if parsed:
                lists[rule["action"]].append(parsed)
    return lists


def _mcp_entry(entry):
    match = re.fullmatch(r"MCPTool\((.+)\)", entry) if isinstance(entry, str) else None
    return ("mcp", f"mcp__{match.group(1)}") if match else None


def _rule_entry(rule: dict):
    """A verbose rule, `{ action, tool, pattern }`, as a (kind, text) pair; None for a tool the rows don't name."""
    tool, pattern = rule.get("tool"), rule.get("pattern")
    if not isinstance(pattern, str) or not pattern:
        return None
    if tool == "bash":
        return ("command", re.sub(r" \*$", "", pattern))
    if tool in ("read", "edit"):
        return ("path", pattern)
    if tool == "mcp":
        return ("mcp", f"mcp__{pattern}")
    return None
