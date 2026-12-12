"""The sources: every repo the source list names, and each one's machine record, loaded and combined.

The source list, `~/.config/agents/sources.toml`, names each source this machine reads, in order, with
its `name`, `repository` and `clone`. A source with a `setup/` folder speaks for itself: only that
folder, in the default pattern, and the files it points at are read, and the rest of the repository is
ignored. A source without a `setup/` folder is read by the agent as a whole, and the agent records what
it takes in the source's machine record, `~/.config/agents/sources/<name>/setup/`, in the default
pattern. A record is read in its source's list position, and a record's file replaces the source's file
of the same name, so the agent can narrow what a source gives this machine. A source's optional
`instructions` in the list are the person's free text for the agent: no script reads their content,
and the agent records their effect in the machine record. The default-pattern files:

- `setup/instructions.toml`: the roles and topics of the shared global instructions file, which
  `instructions.py` reads and composes;
- `setup/permissions.json`: personal permissions, rows in the rule table's format;
- `setup/installs.json`: the skills, plugins and commands every machine gets, and its install groups;
- `setup/harnesses.json`: where each harness's own instructions and declared config are;
- `setup/releasing.md`: shared release rules, which set-up-project reads, not this module.

It also reads `~/.config/agents/machine.json`, what this machine answered once: its answers about
optional install groups, and its `target`, `local` or `remote`. No script can tell a laptop from a
server, so the target is recorded, and an entry or topic that names a `target` is matched against it.

The steps: read the source list, find each clone and record, read each default-pattern file that exists,
combine them by the rules in `references/setup-source.md` > 'Default pattern', and record one `SourceError`
for each file that is malformed or breaks a combine rule, and one `Note` for each source with no
`setup/` folder and no record, which the agent reads by judgement. Errors are recorded, never raised.
The verifier prints them as FAIL lines, and `compose.py` prints them and exits 1. The hook uses only
`personal_rows`.

The old pointer, `~/.config/agents/source.md`, is read once, only to propose the source list with the
same values; nothing else is read from it.
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from . import instructions as shared
from . import rules as rule_table
from .errors import Note, SourceError

try:
    import tomllib
except ImportError:  # Python before 3.11, as the pre-tool hook may run: `read_sources` reports it
    tomllib = None

SOURCE_LIST = Path(".config/agents/sources.toml")
OLD_POINTER = Path(".config/agents/source.md")  # read only to propose the source list
RECORDS = Path(".config/agents/sources")  # a source's machine record is RECORDS/<name>/setup/
SHARED = Path(".config/agents/AGENTS.md")
# This machine's answers: {"groups": {"<group>": true | false}, "target": "local" | "remote"}
MACHINE = Path(".config/agents/machine.json")
TARGETS = ("local", "remote")
DEFAULT_PATTERN = ("instructions.toml", "permissions.json", "installs.json", "harnesses.json", "releasing.md")
HARNESS_SECTION = "## Instructions"
OSES = {"macos": "darwin", "linux": "linux"}
INSTALL_KINDS = ("groups", "skills", "ignore", "plugins", "commands")
NAME = re.compile(r"[a-z0-9][a-z0-9-]*")
# A placeholder in an `installs.json` string: `<`, a name in the role-name pattern, `>`, with nothing else
# inside. Text such as `<owner>/<repo>` in a command matches too, so a command never writes a bare
# lowercase word in angle brackets; `< file`, `<X>` or `<a b>` don't match and stay as written.
PLACEHOLDER = re.compile(r"<([a-z0-9][a-z0-9-]*)>")
REPOSITORY = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
LIST = "Source list"
INSTALLS = "Default pattern > setup/installs.json"
HARNESSES = "Default pattern > setup/harnesses.json"
PERMISSIONS = "Default pattern > setup/permissions.json"


@dataclass
class Source:
    """One source the source list names, or the machine record of one."""
    name: str  # the unique label from the source list, such as `shared`
    repository: str = ""  # `<owner>/<repo>`, or "" for a source `--source` added that the list doesn't name
    clone: Path | None = None  # the clone, or for a record its folder, `~/.config/agents/sources/<name>`
    clone_text: str = ""  # the clone path as the list writes it, such as `~/code/setup`
    record: bool = False
    instructions: str = ""  # the person's free text on how to use this source here; the agent follows it, no script reads it

    @property
    def root(self) -> Path | None:
        return self.clone

    @property
    def label(self) -> str:
        """How an error names it: the source name, or `<name> (machine record)`."""
        return f"{self.name} (machine record)" if self.record else self.name

    def cloned(self) -> bool:
        return self.clone is not None and self.clone.is_dir()


@dataclass
class Setup:
    """What the sources ask for, combined in list order, as one machine reads them."""
    home: Path = field(default_factory=Path.home)
    list_path: Path = field(default_factory=lambda: Path.home() / SOURCE_LIST)
    sources: list = field(default_factory=list)  # Sources in list order; `--source` adds unlisted ones at the end
    errors: list = field(default_factory=list)  # Errors: a file that is malformed or breaks a combine rule
    notes: list = field(default_factory=list)  # Notes: what the agent reads by judgement
    rows: list = field(default_factory=list)  # personal permissions from every layer, as rule-table Rules
    installs: dict = field(default_factory=dict)  # every `installs.json` combined, or {} without one
    groups: dict = field(default_factory=dict)  # {group name: its `installs.json` definition}
    answers: dict = field(default_factory=dict)  # {group name: true | false}, from `machine.json`
    target: str | None = None  # `local` or `remote`, from `machine.json`; None until the machine records it
    machine: dict = field(default_factory=dict)  # `machine.json` as read, {} when missing or malformed
    # {harness: {"instructions" | "config": Path, "environments": {env: {"instructions" | "config": Path}}}}
    harness_files: dict = field(default_factory=dict)

    def layers(self) -> list:
        """What is read, in order: each cloned source, then its machine record when it has one."""
        found = []
        for source in self.sources:
            if source.cloned():
                found.append(source)
            record = Source(source.name, source.repository, self.home / RECORDS / source.name, record=True)
            if (record.clone / "setup").is_dir():
                found.append(record)
        return found

    def paths(self, name: str) -> list:
        """(layer, path) for one default-pattern file, such as `installs.json`, in list order: per source, its
        machine record's file when the record has one, else the source's own. A record's file replaces its
        source's, so the agent can narrow what a source gives this machine."""
        found = {}
        for layer in self.layers():
            path = layer.root / "setup" / name
            if path.is_file():
                found[layer.name] = (layer, path)
        return list(found.values())

    def source_rows(self) -> list:
        """(name, repository, clone) for each source the list names: the shared file's two rows per source."""
        return [(s.name, s.repository, s.clone_text) for s in self.sources if s.repository]

    @property
    def clone(self) -> Path | None:
        """The clone of the last source in the list that is cloned. A cloud session runs on this repo,
        so its cloud checks read this clone's own files."""
        return next((s.clone for s in reversed(self.sources) if s.cloned()), None)

    def names(self) -> str:
        """The sources as the report names them, such as `shared (<owner>/<repo>) + private (…)`."""
        records = [layer.name for layer in self.layers() if layer.record]
        text = " + ".join(f"{s.name} ({s.repository or s.clone_text})" for s in self.sources)
        return text + (f", with machine records for {', '.join(records)}" if records else "")

    def origin(self, path: Path) -> Source | None:
        """The source or record whose folder holds `path`, or None."""
        for layer in self.layers():
            if Path(path).resolve().is_relative_to(layer.root.resolve()):
                return layer
        return None

    def relative(self, path: Path) -> str:
        """`path` relative to the folder that holds it, such as `harnesses/grok-build/instructions.md`."""
        layer = self.origin(path)
        return Path(path).resolve().relative_to(layer.root.resolve()).as_posix() if layer else str(path)

    def wanted(self, entry: dict) -> bool:
        """Whether this machine takes an entry: one outside a group, or in a group that isn't optional, always;
        one in an optional group when this machine answered yes for that group, or, without an answer,
        when the group's `default` is true."""
        group = self.groups.get(entry.get("group"))
        if not group or not group.get("optional"):
            return True
        return self.answers.get(entry["group"], group.get("default", False)) is True

    def unanswered(self) -> list:
        """The optional groups this machine has no answer for yet, which machine setup asks about once.
        A group with a `default` is never asked about: without an answer, its default decides."""
        return sorted(n for n, g in self.groups.items()
                      if g.get("optional") and "default" not in g and n not in self.answers)

    def entries(self, kind: str) -> list:
        """The `installs.json` entries of one kind, such as `skills`, that this machine takes."""
        return [e for e in self.installs.get(kind, []) if self.wanted(e)]

    def applies(self, entry: dict) -> bool:
        """Whether an `installs.json` entry or an instructions topic reaches this machine, by its optional
        `os` and `target` arrays: both must match, and a field left out, or empty, matches every machine.
        `os` is matched against `sys.platform`. `target` is matched against `machine.json`; with no target
        recorded yet, an entry that names one is left out, since it is about something a machine of the
        other kind may lack, and `verify.py` asks for the target as a gap."""
        here = "darwin" if sys.platform == "darwin" else "linux"
        if entry.get("os") and not any(OSES.get(o) == here for o in entry["os"]):
            return False
        return not entry.get("target") or self.target in entry["target"]

    def targeted(self) -> list:
        """Where `installs.json` names a `target`, such as `installs.json commands[0]`: these, and the topics
        that name one, need this machine's target."""
        return [f"installs.json {kind}[{i}]" for kind in INSTALL_KINDS
                for i, e in enumerate(self.installs.get(kind, [])) if isinstance(e, dict) and e.get("target")]

    def plugins(self, harness: str) -> list:
        """The `installs.json` plugin entries for this harness that apply to this machine's OS, target and groups."""
        return [e for e in self.entries("plugins") if harness in e["harnesses"] and self.applies(e)]

    def file(self, harness: str, kind: str, env: str | None = None) -> Path | None:
        """The environment's own file when a `harnesses.json` names one, else the harness's shared one."""
        entry = self.harness_files.get(harness, {})
        own = entry.get("environments", {}).get(env, {}).get(kind) if env else None
        return own or entry.get(kind)


def load(home: Path, table: list, harness_ids) -> Setup:
    """The source list and every default-pattern file it leads to, combined. Errors are recorded, never raised.
    `harness_ids` maps each harness id to the environments it has."""
    setup = read_sources(home)
    layers = setup.layers()
    if not layers:
        return setup
    setup.rows = _personal_rows(setup.paths("permissions.json"), table, setup.errors)
    setup.installs = combined_installs(setup, harness_ids, setup.errors)
    setup.groups = {g["name"]: g for g in setup.installs.get("groups", [])}
    setup.answers = _answers(setup.machine, home / MACHINE, setup.errors)
    _check_defaults(setup.machine, home / MACHINE, setup.errors)
    for layer, path in setup.paths("harnesses.json"):  # in list order, so a later source's file wins
        _merge_files(setup.harness_files, _harness_files(layer, path, dict(harness_ids), setup.errors))
    return setup


def read_sources(home: Path, overrides: dict | None = None) -> Setup:
    """The sources from the source list, each clone checked, and a note for each source with no `setup/`
    folder and no machine record. Errors are recorded, never raised.

    `overrides` maps a source name to a clone to read instead of the one the list names, as
    `compose.py --source` gives it; a name the list doesn't have is added at the end. With an
    override, a missing source list is no error. The source rows still come from the list,
    so a composition from another checkout describes this machine."""
    setup, overrides = Setup(home=home, list_path=home / SOURCE_LIST), overrides or {}
    listed = _read_list(setup, bool(overrides))
    # `machine.json` is read here, not in `load`, since `compose.py` composes the shared file from this
    # Setup alone, and the topics a machine gets depend on its target.
    setup.machine, setup.target = _machine(home / MACHINE, setup.errors)
    for source in setup.sources:
        if source.name in overrides:
            source.clone = Path(overrides[source.name]).expanduser().resolve()
    for name, clone in overrides.items():
        if name not in {s.name for s in setup.sources}:
            path = Path(clone).expanduser().resolve()
            setup.sources.append(Source(name, "", path, str(path)))
    for source in setup.sources:
        if source.cloned():
            continue
        if source.name in overrides:
            setup.errors.append(SourceError(
                "missing-clone", source.name, str(source.clone), "--source", "the folder doesn't exist",
                "a clone of the source", LIST, "give --source a folder that holds the source's clone"))
        elif listed:
            setup.errors.append(SourceError(
                "missing-clone", source.name, str(setup.list_path), f"[[source]] `{source.name}`",
                f"its clone, {source.clone_text}, doesn't exist", f"a clone of {source.repository} there", LIST,
                f"clone it: `gh repo clone {source.repository} {source.clone_text}`, or fix `clone`"))
    # A source with a `setup/` folder speaks for itself; only one without it is read by the agent as a whole.
    for source in setup.sources:
        record = home / RECORDS / source.name / "setup"
        if source.instructions:
            setup.notes.append(Note(source.name, f"the source list gives instructions for it: {source.instructions}"))
        if source.cloned() and not (source.clone / "setup").is_dir() and not record.is_dir():
            setup.notes.append(Note(source.name, "no setup/ folder and no machine record; the agent reads it as a "
                                                 "whole and proposes a machine record"))
    return setup


def _read_list(setup: Setup, overridden: bool) -> bool:
    """Fill `setup.sources` from the source list; whether it was read. A missing list is an error, unless
    `--source` gives the sources; an old pointer is an error whose fix is the list to write."""
    path = setup.list_path

    def error(code, where, what, expected, fix):
        setup.errors.append(SourceError(code, "source list", str(path), where, what, expected, LIST, fix))

    if not path.is_file():
        old = setup.home / OLD_POINTER
        if old.is_file():
            setup.errors.append(SourceError(
                "old-source-md", "source list", str(old), "", "this is the old pointer, which is no longer read",
                "~/.config/agents/sources.toml", LIST,
                f"write {path} with the same values, then delete {old}:\n{migration(old)}"))
        elif not overridden:
            error("missing-source-list", "", "there is no source list",
                    "~/.config/agents/sources.toml, with `version = 1` and one [[source]] per source, or none",
                    "ask the user which sources this machine reads, in order, or none, and write the list")
        return False
    if tomllib is None:
        error("old-python", "", "reading TOML needs Python 3.11 or later, for tomllib", "Python 3.11 or later",
                "run the script with a newer python3")
        return False
    try:
        data = tomllib.loads(path.read_text())
    except (OSError, tomllib.TOMLDecodeError) as exc:
        error("bad-toml", "", f"isn't valid TOML: {exc}", "valid TOML", "correct the syntax at the line named")
        return False
    for key in sorted(set(data) - {"version", "source"}):
        error("unknown-key", f"`{key}`", f"unknown key `{key}`", "only `version` and [[source]]", f"remove `{key}`")
    if data.get("version") != 1:
        error("bad-version", "`version`", f"`version` is {data.get('version')!r}", "`version = 1`",
                "set `version = 1` at the top of the list")
    entries = data.get("source", [])
    if not isinstance(entries, list):
        error("bad-field", "`source`", "`source` isn't an array of tables", "[[source]] entries",
                "write each source as [[source]]")
        return False
    names, repositories = {}, {}
    for i, entry in enumerate(entries):
        where = f"[[source]] {i + 1}"
        if not isinstance(entry, dict):
            error("bad-field", where, "the source isn't a table", "a [[source]] table", "write it as [[source]]")
            continue
        name, repository, clone, text = (entry.get(k) for k in ("name", "repository", "clone", "instructions"))
        if isinstance(name, str) and name:
            where = f"[[source]] `{name}`"
        before = len(setup.errors)
        for key in sorted(set(entry) - {"name", "repository", "clone", "instructions"}):
            error("unknown-key", where, f"unknown key `{key}`", "only name, repository, clone and instructions",
                    f"remove `{key}`, or move what it says into `instructions`")
        if not isinstance(name, str) or not NAME.fullmatch(name):
            error("bad-field", where, f"`name` is {name!r}", "a lowercase label of letters, digits and `-`",
                    "set `name` to a short label, such as `shared`")
        elif name in names:
            error("duplicate-source", where, f"the name is also source {names[name]}", "each name once",
                    "rename one of the two sources, or remove one")
        if not isinstance(repository, str) or not REPOSITORY.fullmatch(repository):
            error("bad-field", where, f"`repository` is {repository!r}", "`<owner>/<repo>`",
                    "set `repository` to the GitHub `<owner>/<repo>`")
        elif repository in repositories:
            error("duplicate-source", where, f"the repository is also source {repositories[repository]}",
                    "each repository once", "remove one of the two entries")
        if not isinstance(clone, str) or not clone.startswith(("~/", "/")):
            error("bad-field", where, f"`clone` is {clone!r}", "a path starting with `~/` or `/`",
                    "set `clone` to where the repository is cloned on this machine")
        # `instructions` is the person's free text for the agent: only its type is checked, never its content.
        if text is not None and not isinstance(text, str):
            error("bad-field", where, "`instructions` isn't a string", "free text, as a TOML string",
                    "write `instructions` as one string")
        if len(setup.errors) > before:
            continue
        names[name], repositories[repository] = i + 1, i + 1
        folder = Path(str(setup.home) + clone[1:]) if clone.startswith("~/") else Path(clone)
        setup.sources.append(Source(name, repository, folder, clone, instructions=text or ""))
    return True


def migration(old: Path) -> str:
    """The source list with the old pointer's values, for the agent to propose in one diff line.

    This is the only read of the old pointer. It held `- <label> repository: <owner>/<repo>` lines, each
    followed by its `- <label> clone: <path>` line, in read order, or `none` for a repository it didn't have.
    Each repository becomes one [[source]], in the same order, named after the repository's own name."""
    lines, repository = ["version = 1"], None
    for match in re.finditer(r"^\s*[-*]\s*([^:\n]*?)\s*:\s*(.*?)\s*$", old.read_text(), re.M):
        label, value = match.group(1).lower(), match.group(2).strip().strip("`").strip()
        if label.endswith("repository"):
            repository = value if REPOSITORY.fullmatch(value) else None
        elif label.endswith("clone") and repository:
            name = re.sub(r"[^a-z0-9-]+", "-", repository.split("/")[1].lower()).strip("-") or "source"
            lines += ["", "[[source]]", f'name = "{name}"', f'repository = "{repository}"', f'clone = "{value}"']
            repository = None
    return "\n".join(lines) + "\n"


def personal_rows(home: Path, table: list) -> list:
    """The personal permissions of every layer, in list order; [] without a source list or a permissions file.
    An error raises RuleTableError, so the hook skips the personal rows and keeps the table's."""
    if tomllib is None:  # the hook on an older Python: no list to read means no personal rows to miss
        if not (home / SOURCE_LIST).is_file():
            return []
        raise rule_table.RuleTableError("personal permissions need Python 3.11 or later to read the source list")
    errors = []
    rows = _personal_rows(read_sources(home).paths("permissions.json"), table, errors)
    if errors:
        raise rule_table.RuleTableError("; ".join(p.short() for p in errors))
    return rows


def _personal_rows(paths: list, table: list, errors: list) -> list:
    """The rows of each (layer, `setup/permissions.json`), in order. A malformed file, an id the rule table already
    uses, or an id two layers use is an error: a row is never overridden, so a deny can't be loosened."""
    rows, taken = [], {r.id: ("the rule table", "rules.json") for r in table}
    for layer, path in paths:
        if _json(path, layer, errors, PERMISSIONS) is None:
            continue
        try:
            loaded = rule_table.load(path, personal=True)
        except rule_table.DuplicateRuleError as exc:
            errors.append(SourceError("duplicate-permission", layer.label, str(path), "", str(exc), "each row id once",
                                    PERMISSIONS, "merge the two rows, or rename one"))
            continue
        except rule_table.RuleTableError as exc:
            errors.append(SourceError("bad-permission", layer.label, str(path), "", str(exc),
                                    "rows in the rule table's format, as SKILL.md > 'Rule table' gives",
                                    PERMISSIONS, "correct the row the error names"))
            continue
        for row in loaded:
            if row.id in taken:
                who, where = taken[row.id]
                errors.append(SourceError(
                    "duplicate-permission", layer.label, str(path), f"row `{row.id}`",
                    f"the id is also a row of {who} ({where})",
                    "each permission id once across the rule table and every source",
                    PERMISSIONS, "keep the row in one source, or rename it; a row is never overridden"))
                continue
            taken[row.id] = (layer.label, str(path))
            rows.append(row)
    return rows


# --- `installs.json`, `harnesses.json` and `machine.json` -------------------------------------


def _json(path: Path, layer, errors: list, section: str):
    """The JSON object in a file, {} when the file is absent, None (and an error) when it's malformed."""
    if not path.exists():
        return {}
    label = layer.label if layer else "machine"
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        errors.append(SourceError("bad-json", label, str(path), "", f"isn't valid JSON: {exc}", "valid JSON", section,
                                "correct the syntax at the line and column named"))
        return None
    if not isinstance(data, dict):
        errors.append(SourceError("bad-json", label, str(path), "", "the file isn't a JSON object", "a JSON object",
                                section, "wrap the content in one object"))
        return None
    return data


def combined_installs(setup: Setup, harness_ids, errors: list) -> dict:
    """Every layer's `installs.json`, concatenated in list order, each `<role>` placeholder replaced with
    the role's value, and checked as one list."""
    return _installs(setup.paths("installs.json"), set(harness_ids), errors, shared.role_values(setup))


def _fill(value, roles: dict, unknown: list):
    """`value` with each placeholder in its strings replaced by the role's value, through lists and objects;
    object keys stay as written. Each placeholder with no role value is added to `unknown`."""
    if isinstance(value, str):
        def replace(match):
            if match.group(1) in roles:
                return roles[match.group(1)]
            unknown.append(match.group(0))
            return match.group(0)
        return PLACEHOLDER.sub(replace, value)
    if isinstance(value, list):
        return [_fill(v, roles, unknown) for v in value]
    if isinstance(value, dict):
        return {k: _fill(v, roles, unknown) for k, v in value.items()}
    return value


def _installs(paths: list, harness_ids: set, errors: list, roles: dict | None = None) -> dict:
    """The `installs.json` files, concatenated in list order, each placeholder filled from `roles`, with
    the combined list checked as one file: no placeholder without a role value,
    each plugin entry for the fields the verifier reads, a group defined once, a plugin name given to a
    harness once, a command name used once, and no `ignore` name a skills entry installs. Each error
    names the source and file its entry came from. A malformed entry refuses the whole list; a plugin name
    given to one harness twice is reported and the list is kept."""
    merged = {kind: [] for kind in INSTALL_KINDS}
    where = {kind: [] for kind in INSTALL_KINDS}  # per entry, (layer, path, `<kind>[<index in that file>]`)

    def error(code, at, what, expected, fix):
        layer, path, place = at
        errors.append(SourceError(code, layer.label, str(path), place, what, expected, INSTALLS, fix))

    def first(at) -> str:
        return f"{at[0].label} {at[2]}"

    for layer, path in paths:
        data = _json(path, layer, errors, INSTALLS)
        if data is None:
            return {}
        for key in sorted(set(data) - set(INSTALL_KINDS)):
            error("unknown-key", (layer, path, f"`{key}`"), f"unknown key `{key}`",
                    f"only {', '.join(INSTALL_KINDS)}", f"remove `{key}`")
            return {}
        for kind in INSTALL_KINDS:
            items = data.get(kind, [])
            if not isinstance(items, list):
                error("bad-field", (layer, path, f"`{kind}`"), f"`{kind}` isn't a list", "a list",
                        f"write `{kind}` as a JSON array")
                return {}
            merged[kind] += items
            where[kind] += [(layer, path, f"{kind}[{i}]") for i in range(len(items))]
    if not any(merged.values()):
        return {}
    # Placeholders are filled before any check, so each check sees the values a machine uses.
    unfilled = False
    for kind in INSTALL_KINDS:
        for i, (entry, at) in enumerate(zip(merged[kind], where[kind])):
            unknown = []
            merged[kind][i] = _fill(entry, roles or {}, unknown)
            for placeholder in dict.fromkeys(unknown):
                unfilled = True
                error("unknown-placeholder", at, f"`{placeholder}` names no role with a value",
                        "a placeholder naming a role the shared file gives a value: a role a source's "
                        "setup/instructions.toml sets, or a source row from the source list",
                        f"fix the name, set the role in a source's setup/instructions.toml, or write the value "
                        f"in place of `{placeholder}`")
    if unfilled:
        return {}
    seen = {}
    for entry, at in zip(merged["plugins"], where["plugins"]):
        harnesses = entry.get("harnesses") if isinstance(entry, dict) else None
        if not isinstance(harnesses, list) or not harnesses or not set(harnesses) <= harness_ids:
            error("unknown-harness", at, f"`harnesses` is {harnesses!r}",
                    f"a list from {', '.join(sorted(harness_ids))}", "name each harness by its id")
            return {}
        kind_ok = (entry.get("kind") == "bundle" and isinstance(entry.get("source"), str)
                   or entry.get("kind") == "mcp" and isinstance(entry.get("server"), dict))
        if not isinstance(entry.get("name"), str) or not kind_ok:
            error("bad-field", at, "the plugin lacks a field", "a `name`, and a `source` (bundle) or a `server` (mcp)",
                    "add the missing field")
            return {}
        for harness in harnesses:  # the same name may serve different harnesses, each once
            if (entry["name"], harness) in seen:
                error("duplicate-install", at, f"{harness} gets the plugin name {entry['name']!r} twice, first in "
                        f"{first(seen[(entry['name'], harness)])}", "each plugin name once per harness",
                        "remove one entry, or keep it in the source whose purpose fits it")
            seen[(entry["name"], harness)] = at
    for entry, at in zip(merged["skills"], where["skills"]):
        if not isinstance(entry, dict) or not isinstance(entry.get("source"), str):
            error("bad-field", at, "the skills entry has no `source`", "a `source`, `<owner>/<repo>`", "add `source`")
            return {}
    # A group is defined once, in `groups`, and an entry names it in `group`, so which groups exist,
    # and which are optional, is read in one place. `default` fits only an optional group: it answers for
    # a machine that hasn't, so the user is asked only about groups without one.
    names = {}
    for group, at in zip(merged["groups"], where["groups"]):
        ok = (isinstance(group, dict) and isinstance(group.get("name"), str) and isinstance(group.get("optional"), bool)
              and isinstance(group.get("summary"), str) and set(group) <= {"name", "optional", "summary", "default"}
              and ("default" not in group or (group["optional"] and isinstance(group["default"], bool))))
        if not ok:
            error("bad-field", at, "the group is malformed",
                    "a `name`, an `optional` true or false, a `summary`, and on an optional group an optional "
                    "`default` true or false", "write the group with those keys only")
            return {}
        if group["name"] in names:
            error("duplicate-install", at, f"the group {group['name']!r} is also defined in "
                    f"{first(names[group['name']])}", "each group defined once", "remove one definition")
            return {}
        names[group["name"]] = at
    for kind in ("skills", "plugins", "commands"):
        for entry, at in zip(merged[kind], where[kind]):
            if isinstance(entry, dict) and "group" in entry and entry["group"] not in names:
                error("unknown-group", at, f"the entry names the group {entry['group']!r}",
                        "a group some `groups` list defines", "define the group, or fix the name")
                return {}
    commands = {}
    for entry, at in zip(merged["commands"], where["commands"]):
        name = entry.get("name") if isinstance(entry, dict) else None
        if not isinstance(name, str):
            error("bad-field", at, "the command has no `name`", "a `name`", "add `name`")
            return {}
        if name in commands:
            error("duplicate-install", at, f"the command name {name!r} is also used in {first(commands[name])}",
                    "each command name once", "remove one entry, or rename it")
            return {}
        commands[name] = at
    # An ignored skill is never installed, so a name a skills entry installs can't be ignored as well.
    # Only names an entry lists are known here; a whole-source entry's names come from its tree in Inspect.
    installed = {n: at for entry, at in zip(merged["skills"], where["skills"])
                 for n in (entry.get("skills") if isinstance(entry.get("skills"), list) else []) if isinstance(n, str)}
    for name, at in zip(merged["ignore"], where["ignore"]):
        if isinstance(name, str) and name in installed:
            error("ignored-install", at, f"it ignores {name!r}, which {first(installed[name])} installs",
                    "an ignored skill no entry installs", "remove the name from `ignore`, or from the skills entry")
            return {}
    return {kind: items for kind, items in merged.items() if items}


def _machine(path: Path, errors: list) -> tuple:
    """(`machine.json` as an object, this machine's target or None). A missing file is {} and no target.
    A malformed file, or a target other than `local` or `remote`, is an error, and the target is None,
    so what names a target is left out rather than guessed. Other keys, such as `groups`, are read by
    their own functions, so the file can grow without this one changing."""
    if not path.is_file():
        return {}, None
    data = _json(path, None, errors, INSTALLS)
    if not data:
        return {}, None
    target = data.get("target")
    if target is not None and target not in TARGETS:
        errors.append(SourceError("bad-field", "machine", str(path), "`target`", f"`target` is {target!r}",
                                "`\"local\"` for the machine the user sits at, `\"remote\"` for a server or cloud session",
                                INSTALLS, "set `target` to local or remote, after asking the user which this machine is"))
        target = None
    return data, target


def _check_defaults(data: dict, path: Path, errors: list) -> None:
    """An error when `machine.json` > `defaults`, the declared defaults setup applied, isn't {harness:
    {key: hash}}. A malformed record would otherwise read as nothing applied, and setup would overwrite
    a model the user is trying."""
    defaults = data.get("defaults", {})
    if isinstance(defaults, dict) and all(
            isinstance(keys, dict) and all(isinstance(h, str) for h in keys.values()) for keys in defaults.values()):
        return
    errors.append(SourceError("bad-field", "machine", str(path), "`defaults`", "it isn't a harness-to-key-to-hash mapping",
                            "`defaults` mapping each harness id to {key: hash}", f"{HARNESSES} > Declared config",
                            "write it again from `verify.py --defaults-record`, keeping only the keys setup applied"))


def _answers(data: dict, path: Path, errors: list) -> dict:
    """This machine's answers about optional groups, from `machine.json` as `_machine` read it; {} without any.
    An answer for a group no `installs.json` defines any more is kept, so a group that comes back isn't asked again."""
    answers = data.get("groups", {})
    if not isinstance(answers, dict) or not all(isinstance(v, bool) for v in answers.values()):
        errors.append(SourceError("bad-field", "machine", str(path), "`groups`", "an answer isn't true or false",
                                "`groups` mapping each group name to true or false", INSTALLS,
                                "set each answer to true or false"))
        return {}
    return answers


def _harness_files(layer: Source, path: Path, harness_ids: dict, errors: list) -> dict:
    """{harness: {kind: path, "environments": {env: {kind: path}}}} from one layer's `harnesses.json`. A
    harness's `environments` key holds what only one of its environments has; each path must be a file
    inside that layer's folder."""
    data = _json(path, layer, errors, HARNESSES)
    if not data:
        return {}

    def error(code, where, what, expected, fix):
        errors.append(SourceError(code, layer.label, str(path), where, what, expected, HARNESSES, fix))

    for key in sorted(set(data) - {"version", "harnesses"}):
        error("unknown-key", f"`{key}`", f"unknown key `{key}`", "only `version` and `harnesses`", f"remove `{key}`")
    if data.get("version") != 1:
        error("bad-version", "`version`", f"`version` is {data.get('version')!r}", "\"version\": 1",
                "set \"version\": 1")
        return {}
    if not isinstance(data.get("harnesses", {}), dict):
        error("bad-field", "`harnesses`", "`harnesses` isn't an object", "an object keyed by harness id",
                "write `harnesses` as an object")
        return {}
    files = {}
    kinds = {"instructions", "config"}
    for harness, entry in data.get("harnesses", {}).items():
        where = f"harnesses.{harness}"
        if harness not in harness_ids:
            error("unknown-harness", where, f"`{harness}` isn't a harness id",
                    f"one of {', '.join(sorted(harness_ids))}", "use the harness id from SKILL.md > 'Harnesses'")
            continue
        if not isinstance(entry, dict) or not set(entry) <= kinds | {"environments"}:
            extra = sorted(set(entry) - kinds - {"environments"}) if isinstance(entry, dict) else []
            error("unknown-key", where, f"unknown keys {', '.join(extra) or '(not an object)'}",
                    "an object with instructions, config, environments or some of them", "remove the other keys")
            continue
        found = files.setdefault(harness, {})
        found.update(_kind_files(layer, where, {k: v for k, v in entry.items() if k in kinds}, error))
        envs = entry.get("environments", {})
        known = harness_ids[harness]
        if not isinstance(envs, dict):
            error("bad-field", f"{where}.environments", "`environments` isn't an object",
                    "an object keyed by environment", "write `environments` as an object")
            continue
        for env, own in envs.items():
            at = f"{where}.environments.{env}"
            if env not in known:
                error("unknown-harness", at, f"`{env}` isn't an environment of {harness}",
                        f"one of {', '.join(sorted(known)) or 'none'}", "use an environment from SKILL.md > 'Harnesses'")
                continue
            if not isinstance(own, dict) or not own or not set(own) <= kinds:
                error("unknown-key", at, "the environment entry is empty or has other keys",
                        "instructions, config or both", "keep only instructions and config")
                continue
            found.setdefault("environments", {})[env] = _kind_files(layer, at, own, error)
    return files


def _merge_files(into: dict, files: dict):
    """Combine one layer's `harnesses.json` files with those read before it: for the same harness,
    environment and kind, the later layer's file wins."""
    for harness, entry in files.items():
        found = into.setdefault(harness, {})
        for kind, path in entry.items():
            if kind != "environments":
                found[kind] = path
        for env, own in entry.get("environments", {}).items():
            found.setdefault("environments", {}).setdefault(env, {}).update(own)


def _kind_files(layer: Source, where: str, entry: dict, error) -> dict:
    files = {}
    for kind, value in entry.items():
        target = layer.root / str(value)
        if not isinstance(value, str) or not target.resolve().is_relative_to(layer.root.resolve()):
            error("path-outside-repo", f"{where}.{kind}", f"`{value}` leads out of the source",
                    "a path relative to the source's root that stays inside it",
                    "move the file into the source and give its path from the source's root")
            continue
        if not target.is_file():
            error("missing-file", f"{where}.{kind}", f"`{value}` isn't a file", "a file inside the source",
                    "create the file, or fix the path")
            continue
        files[kind] = target
    return files


# --- Markdown helpers ----------------------------------------------------------------------


def section(text: str, heading: str):
    """The text under a `## ` heading, up to the next `## ` heading or generated block; None without one."""
    lines = text.split("\n")
    starts = [i for i, line in enumerate(lines) if line.strip() == heading]
    if not starts:
        return None
    body = []
    for line in lines[starts[0] + 1:]:
        if line.startswith("## ") or line.startswith("<!-- set-up-machine:"):
            break
        body.append(line)
    return "\n".join(body).strip()
