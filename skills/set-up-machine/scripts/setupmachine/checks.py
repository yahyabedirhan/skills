"""What every harness check shares: the cell it returns, the run's context, and small helpers.

A harness module checks one setup area at a time and returns a `Cell`: one of the four statuses, with a detail sentence for each problem it found. A check collects its problems as (status, sentence) pairs and calls `cell`, which picks the worst status:

- `FAIL`: the machine lacks what `setup/` asks for;
- `gap`: the harness can't do it, or the check can't see it;
- `ok`: nothing is missing;
- `n/a`: the area does not apply to this harness; `na` makes it.

The helpers below read a file the same way for every harness: JSON, TOML, a link to the shared file, the hook script a wired command runs, the keys a declared config sets, the skills a harness can see, and the personal permission entries a harness's native lists hold.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from . import commands, rules as rule_table, sources

try:
    import tomllib  # Python 3.11+; an older Python reports a TOML check as a gap
except ImportError:
    tomllib = None

HOOK_SCRIPT = "pre_tool_hook.py"
REFERENCES = Path(__file__).resolve().parents[2] / "references"
# The line of a generated hook file that names the hook command; the template holds a placeholder there.
COMMAND_LINE = re.compile(r"^const COMMAND = (.*);$", re.M)
LOCK = Path(".agents/.skill-lock.json")
# Where an installed skill lives; the hook is wired to its copy there, as `SKILL.md` > 'Wiring' describes.
INSTALLED_SKILLS = (".agents/skills", ".claude/skills")
# Which native list a personal permission's entries go to, by the row's level.
LISTS = {"deny": "deny", "ask": "ask", "allow-and-report": "allow", "allow": "allow"}
# The declared config keys that only pick a harness's model and its reasoning effort, by harness id; Grok
# Build's are dotted leaf keys. A declared value for one of them is a default: set-up-machine applies it
# when `machine.json` > `defaults` doesn't record it as applied, so the user can try another model on the
# machine without the check reporting it. Every other declared key must hold its value.
DEFAULT_KEYS = {
    "claude-code": ("model", "effortLevel"),
    "codex": ("model", "model_reasoning_effort"),
    "grok-build": ("models.default", "models.default_reasoning_effort"),
    "opencode": ("model",),
    "pi": ("defaultProvider", "defaultModel", "defaultThinkingLevel"),
}


@dataclass
class Cell:
    status: str
    details: list = field(default_factory=list)


@dataclass
class Context:
    """One verifier run: the home folder, what `setup/` asks for, and the resolved harness folders."""
    home: Path
    setup: sources.Setup
    rows: list  # the rule table and the personal permissions
    codex_home: Path
    pi_dir: Path

    @property
    def shared(self) -> Path:
        return self.home / sources.SHARED

    def show(self, path) -> str:
        """A path as the report prints it: the home folder as `~`."""
        text = str(path)
        return "~" + text[len(str(self.home)):] if text.startswith(str(self.home) + "/") else text


def cell(problems: list) -> Cell:
    """The cell for a list of (status, sentence) problems: FAIL over gap over ok."""
    statuses = {status for status, _ in problems}
    status = "FAIL" if "FAIL" in statuses else "gap" if "gap" in statuses else "ok"
    return Cell(status, [text for _, text in problems])


def na(reason: str) -> Cell:
    return Cell("n/a", [reason])


def read_json(path: Path):
    """The JSON object in a file: {} when the file is missing, None when it isn't a JSON object."""
    try:
        data = json.loads(path.read_text())
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def read_toml(path: Path):
    """The TOML table in a file: {} when missing, None when malformed or this Python has no tomllib."""
    if tomllib is None:
        return None
    try:
        return tomllib.loads(path.read_text())
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        return None


def dig(data, *keys):
    """data[k1][k2]…, or None where a level is missing or isn't a table."""
    for key in keys:
        data = data.get(key) if isinstance(data, dict) else None
    return data


def as_list(value) -> list:
    """A JSON value as a list: itself when it is one, else empty."""
    return value if isinstance(value, list) else []


def on_path(home: Path, *names: str) -> bool:
    """Whether one of the CLIs is on PATH. Only the real home counts it; a fixture home has only its folders."""
    return home == Path.home().resolve() and any(shutil.which(name) for name in names)


def link_problem(ctx: Context, link: Path):
    """A problem when `link` isn't a symlink to the shared file; None when it is."""
    if link.is_symlink() and link.resolve() == ctx.shared.resolve():
        return None
    if link.exists() or link.is_symlink():
        return ("FAIL", f"{ctx.show(link)} isn't a link to the shared file; move its lines there, then link it")
    return ("FAIL", f"no {ctx.show(link)}; link it to the shared file")


def generated_problem(ctx: Context, path: Path, want: str):
    """None when a generated file holds exactly `want`; a gap when someone else wrote the file."""
    if not path.is_file():
        return ("FAIL", f"no {ctx.show(path)}; set-up-machine generates it")
    text = path.read_text()
    if "Generated by set-up-machine" not in text:
        return ("gap", f"{ctx.show(path)} wasn't written by set-up-machine; left alone")
    return None if text == want else ("FAIL", f"{ctx.show(path)} is stale; generate it again")


def harness_instructions_problem(ctx: Context, harness: str, path: Path, front: str = "", env: str | None = None):
    """The file holding what only `harness` needs matches the `## Instructions` section of the file `setup/harnesses.json` names for it, or for its environment `env` alone when given, under a marker naming that source; None when it does. With no source declared, a generated file left at `path` has outlived it."""
    source = ctx.setup.file(harness, "instructions") if env is None else (
        ctx.setup.harness_files.get(harness, {}).get("environments", {}).get(env, {}).get("instructions"))
    if source is None:
        if path.is_file() and "Generated by set-up-machine" in path.read_text():
            return ("FAIL", f"{ctx.show(path)} outlived its source in setup/harnesses.json; remove it")
        return None
    body = sources.section(source.read_text(), sources.HARNESS_SECTION)
    if not body:
        return ("FAIL", f"{ctx.show(source)} has no `{sources.HARNESS_SECTION}` section")
    origin = ctx.setup.origin(source)
    owner = "a source" if origin is None else f"the {origin.name} {'machine record' if origin.record else 'repo'}"
    mark = (f"<!-- Generated by set-up-machine from {owner}'s "
            f"{ctx.setup.relative(source)}. "
            "Edit that file and run `/set-up-machine`; changes here are overwritten. -->")
    return generated_problem(ctx, path, f"{front}{mark}\n\n{body}\n")


def clone_gaps(ctx: Context) -> list:
    """A gap per source the source list names whose clone isn't on this machine, such as a cloud VM
    that couldn't attach or clone it: the checks that read that repo can't see it."""
    return [("gap", f"{s.repository} isn't cloned at {s.clone_text}: attach and clone it, "
                    "or its setup/ files are left out") for s in ctx.setup.sources if not s.cloned()]


def hook_script(command: str, harness: str, home: Path):
    """The hook script a wired command runs for this harness, or None when it runs none. `~/`, `$HOME` and `${HOME}` in its path are the home folder, as the shell expands them."""
    try:
        words = shlex.split(command)
    except ValueError:
        return None
    script = next((w for w in words if w.endswith(HOOK_SCRIPT)), None)
    if script is None or f"--harness {harness}" not in " ".join(words):
        return None
    script = script.replace("${HOME}", str(home)).replace("$HOME", str(home))
    return Path(str(home) + script[1:]) if script.startswith("~/") else Path(script)


def wiring_problem(ctx: Context, where: Path, command, harness: str):
    """A problem when `command` doesn't run an existing hook script, in the installed skill, for this harness; None when it does. A checkout or worktree can be deleted, so it doesn't count."""
    script = hook_script(command, harness, ctx.home) if isinstance(command, str) else None
    if script is None:
        return ("FAIL", f"{ctx.show(where)} doesn't run the pre-tool hook with --harness {harness}")
    installed = [ctx.home / folder for folder in INSTALLED_SKILLS]
    if not any(Path(os.path.normpath(script)).is_relative_to(folder) for folder in installed):
        return ("FAIL", f"{ctx.show(where)} is wired to {ctx.show(script)}, which is not the installed skill")
    if not script.is_file():
        return ("FAIL", f"{ctx.show(where)} runs {ctx.show(script)}, which doesn't exist")
    return None


def template_problem(ctx: Context, path: Path, template: str, harness: str):
    """A problem when a generated hook file (Pi's extension, opencode's plugin) isn't its template with a command that runs the hook; None when it is. A file without the template's first line is someone else's: a gap. The caller reports a missing file."""
    want = (REFERENCES / template).read_text()
    text = path.read_text()
    if not text.startswith(want.split("\n", 1)[0]):
        return ("gap", f"{ctx.show(path)} wasn't written by set-up-machine; left alone")
    match = COMMAND_LINE.search(text)
    try:
        words = json.loads(match.group(1)) if match else None
    except ValueError:
        words = None
    if not isinstance(words, list) or not all(isinstance(w, str) for w in words):
        return ("FAIL", f"{ctx.show(path)} has no `const COMMAND = [...]` line holding a JSON list of words")
    if COMMAND_LINE.sub("const COMMAND = __HOOK_COMMAND__;", text, count=1) != want:
        return ("FAIL", f"{ctx.show(path)} differs from references/{template}; write it again from the template")
    return wiring_problem(ctx, path, shlex.join(words), harness)


def any_wired_problem(ctx: Context, where: Path, commands: list, harness: str):
    """None when one of the commands runs the hook; else why the first one doesn't, or that none is there."""
    problems = [wiring_problem(ctx, where, c, harness) for c in commands]
    if None in problems:
        return None
    return problems[0] if problems else ("FAIL", f"{ctx.show(where)} has no pre-tool hook for every tool")


def default_hash(value) -> str:
    """What `machine.json` > `defaults` records for an applied default: the SHA-256 of the declared value as
    compact JSON with sorted keys, so the record holds no personal value and a changed declaration shows."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def default_problem(ctx: Context, harness: str, key: str, value, have, target: Path):
    """None when the default key `key` needs nothing; else the FAIL that says what setup must do.

    The default is settled when `machine.json` records the declared value as applied: the machine's own
    value is then the user's, such as a model they are trying. Without that record, the machine must hold
    the declared value, and setup then records it, which needs no approval."""
    applied = ctx.setup.machine.get("defaults", {})
    applied = applied.get(harness, {}) if isinstance(applied, dict) else {}
    if isinstance(applied, dict) and applied.get(key) == default_hash(value):
        return None
    if have == value:
        return ("FAIL", f"the default {key} isn't recorded as applied in ~/.config/agents/machine.json; record it")
    return ("FAIL", f"the declared default {key} isn't applied to {ctx.show(target)} yet; apply it and record it")


def declared_problems(ctx: Context, source: Path, declared, target: Path, actual, keys=None, harness=None) -> list:
    """A FAIL per key the declared config sets that `target` doesn't hold with the same value.

    `declared` and `actual` are the two files as read_json or read_toml read them: a dict, or None when the file is malformed. A key's value is compared whole, so a nested object must match as a whole; keys the declared file doesn't name are left alone. `keys`, when given, limits the check to those names. A key in `harness`'s DEFAULT_KEYS is checked by default_problem instead. The values are never printed: they are personal.
    """
    if declared is None:
        return [("FAIL", f"{ctx.show(source)} isn't a valid config object")]
    if actual is None:
        return [("FAIL", f"{ctx.show(target)} isn't a valid config object")]
    problems = []
    for key, value in declared.items():
        if keys is not None and key not in keys:
            continue
        if key in DEFAULT_KEYS.get(harness, ()):
            problem = default_problem(ctx, harness, key, value, actual.get(key), target)
            problems += [problem] if problem else []
        elif actual.get(key) != value:
            problems.append(("FAIL", f"{key} in {ctx.show(target)} differs from the declared {source.name}"))
    return problems


def leaf_keys(table: dict, prefix: str = "") -> dict:
    """{dotted name: value} for every leaf key of a nested table, as Grok Build's config compares them."""
    found = {}
    for key, value in table.items():
        if isinstance(value, dict):
            found.update(leaf_keys(value, f"{prefix}{key}."))
        else:
            found[f"{prefix}{key}"] = value
    return found


def defaults_record(ctx: Context, environments: list) -> tuple:
    """(record, conflicts): `machine.json` > `defaults` as setup writes it once every declared default is
    applied, {harness: {key: default_hash(declared value)}}, and a sentence per default key that two of
    this machine's environments declare differently. `environments` holds (harness id, environment or
    None) for each environment found on this machine, so the record hashes the file each check reads."""
    record, conflicts = {}, []
    for harness, env in environments:
        path = ctx.setup.file(harness, "config", env)
        if harness not in DEFAULT_KEYS or path is None:
            continue
        declared = read_toml(path) if path.suffix == ".toml" else read_json(path)
        if not isinstance(declared, dict):
            continue
        flat = leaf_keys(declared) if harness == "grok-build" else declared
        for key in (k for k in DEFAULT_KEYS[harness] if k in flat):
            entry, value = record.setdefault(harness, {}), default_hash(flat[key])
            if entry.get(key, value) != value:
                conflicts.append(f"{harness} environments declare different values for {key}; declare it once")
            entry[key] = value
    return record, conflicts


def json_config_cell(ctx: Context, harness: str, label: str, target: Path, read=read_json, env=None) -> Cell:
    """The config cell of a harness whose declared config is JSON: each declared key holds its value in `target`, read with `read`. `n/a` when `setup/harnesses.json` names no config for it."""
    source = ctx.setup.file(harness, "config", env)
    if source is None:
        return na(f"setup/harnesses.json names no {label} config")
    return cell(declared_problems(ctx, source, read_json(source), target, read(target), harness=harness))


def skill_problems(ctx: Context, folders: list) -> list:
    """A problem per `installs.json` skills entry whose skills this harness can't see in its folders.

    An entry naming skills wants each name. An entry without names wants every skill `~/.agents/.skill-lock.json` records from that source, and at least one.
    """
    lock = (read_json(ctx.home / LOCK) or {}).get("skills")
    lock = {n: rec for n, rec in lock.items() if isinstance(rec, dict)} if isinstance(lock, dict) else {}
    problems = []
    for entry in ctx.setup.entries("skills"):
        source = entry["source"]
        names = entry.get("skills") or sorted(n for n, rec in lock.items() if rec.get("source") == source)
        if not names:
            problems.append(("FAIL", f"no skill from {source} is installed ({ctx.show(ctx.home / LOCK)})"))
            continue
        missing = [n for n in names if not any((folder / n / "SKILL.md").is_file() for folder in folders)]
        if missing:
            where = " or ".join(ctx.show(f) for f in folders)
            problems.append(("FAIL", f"{source}: {', '.join(missing)} not in {where}"))
    return problems


def personal_problems(ctx: Context, lists: dict, where: Path) -> list:
    """A problem per personal permission with no entry in the native list its level goes to.

    `lists` maps a list name, deny, ask or allow, to its entries, each a (kind, text) pair: ("command", "rm -rf"), ("path", "~/.ssh/**") or ("mcp", "mcp__server__tool"). A list the harness lacks is left out of `lists`, and its rows are skipped. A row with no native entry by its harness reference is skipped too: an MCP row before a tool listing names its tools, a command whose program isn't on PATH, or a kind of command row no prefix can express.
    """
    problems = []
    for row in ctx.setup.rows:
        name = LISTS[row.level]
        if name not in lists or any(_entry_of(row, kind, text, ctx.home) for kind, text in lists[name]):
            continue
        if row.kind == "mcp-tool" or not native_command_row(row):
            continue
        problems.append(("FAIL", f"personal permission {row.id} has no `{name}` entry in {ctx.show(where)}"))
    return problems


def native_command_row(row) -> bool:
    """Whether a row gets native entries: every file row, and a command row a prefix can express whose program is on PATH."""
    if row.kind != "command":
        return True
    plain = not (row.bare or row.flags_only or row.variables or row.files)
    return plain and any(shutil.which(p) for p in row.programs)


def _entry_of(row, kind: str, text: str, home: Path) -> bool:
    """Whether a native entry is one this row produces: what the entry names, the row covers."""
    if kind == "mcp" and row.kind == "mcp-tool":
        return bool(rule_table.matching_tools(row, [text]))
    if kind == "command" and row.kind == "command":
        argvs = commands.simple_commands(text)
        return len(argvs) == 1 and commands.covers(row, argvs[0])
    if kind == "path" and row.kind == "file":
        cwd = str(home / "project")
        path = str(home) + text[1:] if text.startswith("~/") else text if text.startswith(("/", "**/")) else \
            os.path.join(cwd, text[2:] if text.startswith("./") else text)
        return any(rule_table.glob_regex(g, cwd, home).match(path) for g in row.paths)
    return False
