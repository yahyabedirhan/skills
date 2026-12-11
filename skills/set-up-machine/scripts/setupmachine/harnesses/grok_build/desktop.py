"""Grok Build's desktop app, formerly Cursor's: it runs Cursor's engine and reads `~/.cursor/`, its rules, hooks, MCP servers and skills, but no permission lists and no run mode from a file, as `references/grok-build/desktop.md` describes.
"""
from __future__ import annotations

from pathlib import Path

from . import FOLDER, HARNESS, LABEL, check_desktop_guardrails, check_desktop_instructions, check_skills as _skills
from . import check_plugins as _plugins, read_cursor as read, write_cursor as write  # noqa: F401
from ...checks import Cell, dig, na, on_path, read_json

ID = HARNESS
ENV = "desktop"
# What the desktop app writes, and where it is installed.
MARKS = ("argv.json", "extensions")
APPS = (Path("/Applications/Grok Build.app"), Path("/Applications/Cursor.app"))


def present(home: Path) -> bool:
    return (any((home / FOLDER / mark).exists() for mark in MARKS) or any(app.exists() for app in APPS)
            or on_path(home, "grok-build"))


def check_instructions(ctx) -> Cell:
    return check_desktop_instructions(ctx)


def check_guardrails(ctx) -> Cell:
    """The hook only: the desktop app has no allow or deny list."""
    return check_desktop_guardrails(ctx)


def check_sandbox(ctx) -> Cell:
    return na("the desktop app's run mode is in its own settings, not in a file")


def check_plugins(ctx) -> Cell:
    servers = dig(read_json(ctx.home / FOLDER / "mcp.json") or {}, "mcpServers") or {}
    return _plugins(ctx, servers, "~/.cursor/mcp.json")


def check_skills(ctx) -> Cell:
    return _skills(ctx, FOLDER)


def check_config(ctx) -> Cell:
    return na(f"the declared {LABEL} config is the CLI's config.toml; the desktop app keeps its own model choice")
