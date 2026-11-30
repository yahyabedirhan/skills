"""The setup sources: the dotfiles repo and the workstation repo, read in that order.

The pointer, `~/.config/agents/source.md`, names each repo and its clone, or says there is none:
`<dotfiles-repo>` and `<path-to-dotfiles-repo>`, the public mechanics of the agent setup, and
`<workstation-repo>` and `<path-to-workstation-repo>`, everything personal. This module reads
each repo's `setup/` folder through it, and merges the two:

- `setup/instructions.toml`: the roles and topics of the shared global instructions file, which
  `instructions.py` reads and renders;
- `setup/permissions.json`: personal permissions, rows in the rule table's format;
- `setup/installs.json`: the skills and plugins every machine gets, and its install groups;
- `setup/harnesses.json`: where each harness's own instructions and declared config are.

It also reads this machine's answers about optional install groups, `~/.config/agents/machine.json`.

The steps: read the pointer, read each file that exists in each repo, merge them by the rules in
`references/workstation.md` > 'Two sources', and record a problem that names the file for each one
that is missing, malformed or in conflict with the other repo's. The verifier prints those problems
as FAIL lines. The hook uses only `personal_rows`. `references/workstation.md` is the format.
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from . import rules as rule_table

POINTER = Path(".config/agents/source.md")
SHARED = Path(".config/agents/AGENTS.md")
MACHINE = Path(".config/agents/machine.json")  # this machine's answers: {"groups": {"<group>": true | false}}
# The roles the pointer fills, as (role, source name, which value): `setup/instructions.toml` leaves them out.
POINTER_ROLES = (("dotfiles-repo", "dotfiles", "repository"), ("path-to-dotfiles-repo", "dotfiles", "clone_text"),
                 ("workstation-repo", "workstation", "repository"),
                 ("path-to-workstation-repo", "workstation", "clone_text"))
HARNESS_SECTION = "## Instructions"
OSES = {"macos": "darwin", "linux": "linux"}
INSTALL_KINDS = ("groups", "skills", "ignore", "plugins", "commands")


@dataclass
class Source:
    """One setup source the pointer names: the dotfiles repo or the workstation repo."""
    name: str  # "dotfiles" or "workstation"
    repository: str = ""  # `<owner>/<repo>`, or "" when the pointer says none
    clone: Path | None = None
    clone_text: str = ""  # the clone path as the pointer writes it, such as `~/code/setup`

    def cloned(self) -> bool:
        return self.clone is not None and self.clone.is_dir()


@dataclass
class Setup:
    """What the setup sources ask for, merged, as one machine reads them."""
    dotfiles: Source = field(default_factory=lambda: Source("dotfiles"))
    workstation: Source = field(default_factory=lambda: Source("workstation"))
    dotfiles_asked: bool = False  # whether the pointer has a `- Dotfiles repository:` line, `none` too
    # {pointer role: value} as the pointer gives it, before any --source override; without a pointer, every one is
    # `none`; the dotfiles rows are left out until the pointer has asked about a dotfiles repo
    pointer_rows: dict = field(default_factory=dict)
    problems: list = field(default_factory=list)  # one sentence per missing, malformed or conflicting file
    rows: list = field(default_factory=list)  # personal permissions from both repos, as rule-table Rules
    installs: dict = field(default_factory=dict)  # both `installs.json` files merged, or {} without either
    groups: dict = field(default_factory=dict)  # {group name: its `installs.json` definition}
    answers: dict = field(default_factory=dict)  # {group name: true | false}, from `machine.json`
    # {harness: {"instructions" | "config": Path, "environments": {env: {"instructions" | "config": Path}}}}
    harness_files: dict = field(default_factory=dict)

    @property
    def sources(self) -> list:
        """The repos the pointer names, in the order they are read: the dotfiles repo, then the workstation repo."""
        return [s for s in (self.dotfiles, self.workstation) if s.repository]

    @property
    def clone(self) -> Path | None:
        """The clone of the last source that is cloned: the workstation repo's, else the dotfiles repo's.
        A cloud session runs on this repo, so its cloud checks read this clone's own files."""
        return next((s.clone for s in reversed(self.sources) if s.cloned()), None)

    def names(self) -> str:
        """The sources as the report names them, such as `<dotfiles-repo> + <workstation-repo>`."""
        return " + ".join(s.repository for s in self.sources)

    def origin(self, path: Path) -> Source | None:
        """The source whose clone holds `path`, or None."""
        for source in self.sources:
            if source.clone is not None and Path(path).resolve().is_relative_to(source.clone.resolve()):
                return source
        return None

    def relative(self, path: Path) -> str:
        """`path` relative to the clone that holds it, such as `harnesses/cursor/instructions.md`."""
        source = self.origin(path)
        return Path(path).resolve().relative_to(source.clone.resolve()).as_posix() if source else str(path)

    def wanted(self, entry: dict) -> bool:
        """Whether this machine takes an entry: one outside a group, or in a group that isn't optional, always;
        one in an optional group only when this machine answered yes for that group."""
        group = self.groups.get(entry.get("group"))
        return not group or not group.get("optional") or self.answers.get(entry["group"]) is True

    def unanswered(self) -> list:
        """The optional groups this machine has no answer for yet, which machine setup asks about once."""
        return sorted(n for n, g in self.groups.items() if g.get("optional") and n not in self.answers)

    def entries(self, kind: str) -> list:
        """The `installs.json` entries of one kind, such as `skills`, that this machine takes."""
        return [e for e in self.installs.get(kind, []) if self.wanted(e)]

    def plugins(self, harness: str) -> list:
        """The `installs.json` plugin entries for this harness that apply to this machine's OS and groups."""
        here = "darwin" if sys.platform == "darwin" else "linux"
        return [e for e in self.entries("plugins")
                if harness in e["harnesses"] and (not e.get("os") or any(OSES.get(o) == here for o in e["os"]))]

    def file(self, harness: str, kind: str, env: str | None = None) -> Path | None:
        """The environment's own file when `harnesses.json` names one, else the harness's shared one."""
        entry = self.harness_files.get(harness, {})
        own = entry.get("environments", {}).get(env, {}).get(kind) if env else None
        return own or entry.get(kind)


def load(home: Path, table: list, harness_ids) -> Setup:
    """The pointer and every `setup/` file it leads to, merged. Problems are recorded, never raised.
    `harness_ids` maps each harness id to the environments it has."""
    setup = read_sources(home)
    present = [s for s in setup.sources if s.cloned()]
    if not present:
        return setup
    try:
        setup.rows = personal_rows(home, table)
    except ValueError as exc:
        setup.problems.append(str(exc))
    setup.installs = merged_installs(setup, harness_ids, setup.problems)
    setup.groups = {g["name"]: g for g in setup.installs.get("groups", [])}
    setup.answers = _answers(home / MACHINE, set(setup.groups), setup.problems)
    for source in present:  # the workstation repo is read last, so its files win
        _merge_files(setup.harness_files, _harness_files(source.clone, dict(harness_ids), setup.problems))
    return setup


def read_sources(home: Path, overrides: dict | None = None) -> Setup:
    """The two sources from the pointer, each clone checked; problems are recorded, never raised.

    `overrides` maps a source name, `dotfiles` or `workstation`, to a clone to read instead of the one
    the pointer names, as `render.py --source` gives it. With an override, a missing pointer is no
    problem. The pointer rows always come from the pointer itself, so a render from another checkout
    still describes this machine."""
    setup, overrides = Setup(), overrides or {}
    try:
        setup.dotfiles, setup.workstation, setup.dotfiles_asked = read_pointer(home)
        setup.pointer_rows = {role: getattr(getattr(setup, name), value) or "none"
                              for role, name, value in POINTER_ROLES if name == "workstation" or setup.dotfiles_asked}
    except ValueError as exc:
        if not overrides or (home / POINTER).is_file():
            setup.problems.append(str(exc))
            return setup
        setup.pointer_rows = {role: "none" for role, _, _ in POINTER_ROLES}
    for name, clone in overrides.items():
        source = getattr(setup, name)
        source.repository = source.repository or f"{name} source at {clone}"
        source.clone = Path(clone).expanduser().resolve()
        source.clone_text = source.clone_text or str(source.clone)
    for source in setup.sources:
        if not source.cloned():
            setup.problems.append(f"the pointer names {source.repository}, but its {source.name} clone, "
                                  f"{source.clone_text}, doesn't exist: clone it there"
                                  if source.name not in overrides else f"{source.clone} isn't a folder")
    return setup


def merged_installs(setup: Setup, harness_ids, problems: list) -> dict:
    """Both cloned sources' `installs.json`, merged and checked as one list, as 'Two sources' says."""
    return _installs([s.clone / "setup/installs.json" for s in setup.sources if s.cloned()], set(harness_ids), problems)


def read_pointer(home: Path) -> tuple:
    """(dotfiles Source, workstation Source, whether the dotfiles repo was asked about) from the pointer.

    `- Repository:` and `- Clone:` name the workstation repo, so a pointer from before the dotfiles repo
    still reads. A pointer without a `- Dotfiles repository:` line hasn't asked about one yet: its
    dotfiles Source is empty and the third value is False.
    """
    path = home / POINTER
    if not path.is_file():
        raise ValueError(f"no pointer at {path}: ask the user for their dotfiles repo and workstation repo, "
                         "or none, and write it")
    text = path.read_text()
    if _field(text, "Repository") is None:
        raise ValueError(f"{path} has no `- Repository:` line")
    workstation = _source(path, text, "workstation", "Repository", "Clone")
    asked = _field(text, "Dotfiles repository") is not None
    dotfiles = _source(path, text, "dotfiles", "Dotfiles repository", "Dotfiles clone") if asked else Source("dotfiles")
    for source in (dotfiles, workstation):
        if source.clone_text.startswith("~/"):
            source.clone = Path(str(home) + source.clone_text[1:])
    if dotfiles.repository and dotfiles.repository == workstation.repository:
        raise ValueError(f"{path} names {workstation.repository} as both the dotfiles and the workstation repo")
    return dotfiles, workstation, asked


def _source(path: Path, text: str, name: str, repo_field: str, clone_field: str) -> Source:
    repository = _field(text, repo_field) or ""
    if repository.lower() == "none":
        return Source(name)
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise ValueError(f"{path}: the {name} repository `{repository}` isn't `<owner>/<repo>`")
    clone = _field(text, clone_field) or ""
    if not clone.startswith(("~/", "/")):
        raise ValueError(f"{path} needs a `- {clone_field}:` path starting with `~/` or `/`")
    return Source(name, repository, Path(clone), clone)


def personal_rows(home: Path, table: list) -> list:
    """The personal permissions from each repo's `setup/permissions.json`, the dotfiles repo's first;
    [] without a pointer, repo or file.

    A malformed row, an id the rule table already uses, or an id both files use raises RuleTableError:
    a row is never overridden, so a deny can't be loosened by the other repo.
    """
    try:
        sources = [s for s in read_pointer(home)[:2] if s.repository and s.cloned()]
    except ValueError:
        return []
    rows, taken = [], {r.id: "the rule table (rules.json)" for r in table}
    for source in sources:
        path = source.clone / "setup/permissions.json"
        if not path.is_file():
            continue
        for row in rule_table.load(path, personal=True):
            if row.id in taken:
                raise rule_table.RuleTableError(f"{path}: the id {row.id!r} is already a row of {taken[row.id]}")
            taken[row.id] = str(path)
            rows.append(row)
    return rows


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


def _field(text: str, name: str):
    match = re.search(rf"^\s*[-*]\s*{name}:\s*(.*?)\s*$", text, re.M)
    return _plain(match.group(1)) if match else None


def _plain(cell: str) -> str:
    cell = cell.strip()
    return cell[1:-1].strip() if len(cell) >= 2 and cell[0] == cell[-1] == "`" else cell


# --- `installs.json` and `harnesses.json` ---------------------------------------------------


def _json(path: Path, problems: list):
    """The JSON object in a file, {} when the file is absent, None (and a problem) when it's malformed."""
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        problems.append(f"{path} isn't valid JSON")
        return None
    if not isinstance(data, dict):
        problems.append(f"{path} must be a JSON object")
        return None
    return data


def _installs(paths: list, harness_ids: set, problems: list) -> dict:
    """Both `installs.json` files, concatenated in read order, with the merged list checked as one file:
    each plugin entry for the fields the verifier reads, a group defined once, a plugin name given to a
    harness once, a command name used once, and no `ignore` name a skills entry installs. Each problem
    names the file its entry came from. A malformed entry refuses the whole list; a plugin name given
    to one harness twice is reported and the list is kept, as it was with one file."""
    merged = {kind: [] for kind in INSTALL_KINDS}
    where = {kind: [] for kind in INSTALL_KINDS}  # per merged entry, `<file>: <kind>[<index in that file>]`
    for path in paths:
        data = _json(path, problems)
        if data is None:
            return {}
        for kind in INSTALL_KINDS:
            items = data.get(kind, [])
            if not isinstance(items, list):
                problems.append(f"{path}: `{kind}` must be a list")
                return {}
            merged[kind] += items
            where[kind] += [f"{path}: {kind}[{i}]" for i in range(len(items))]
    if not any(merged.values()):
        return {}
    seen = {}
    for entry, at in zip(merged["plugins"], where["plugins"]):
        harnesses = entry.get("harnesses") if isinstance(entry, dict) else None
        if not isinstance(harnesses, list) or not harnesses or not set(harnesses) <= harness_ids:
            problems.append(f"{at} needs `harnesses`, a list from {', '.join(sorted(harness_ids))}")
            return {}
        kind_ok = (entry.get("kind") == "bundle" and isinstance(entry.get("source"), str)
                   or entry.get("kind") == "mcp" and isinstance(entry.get("server"), dict))
        if not isinstance(entry.get("name"), str) or not kind_ok:
            problems.append(f"{at} needs a `name`, and a `source` (bundle) or a `server` (mcp)")
            return {}
        for harness in harnesses:  # the same name may serve different harnesses, each once
            if (entry["name"], harness) in seen:
                problems.append(f"{at}: {harness} gets the name {entry['name']!r} twice, "
                                f"first in {seen[(entry['name'], harness)]}")
            seen[(entry["name"], harness)] = at
    for entry, at in zip(merged["skills"], where["skills"]):
        if not isinstance(entry, dict) or not isinstance(entry.get("source"), str):
            problems.append(f"{at} needs a `source`, `<owner>/<repo>`")
            return {}
    # A group is defined once, in `groups`, and an entry names it in `group`, so which groups exist,
    # and which are optional, is read in one place.
    names = {}
    for group, at in zip(merged["groups"], where["groups"]):
        ok = (isinstance(group, dict) and isinstance(group.get("name"), str) and isinstance(group.get("optional"), bool)
              and isinstance(group.get("summary"), str) and set(group) <= {"name", "optional", "summary"})
        if not ok:
            problems.append(f"{at} needs a `name`, an `optional` true or false, and a `summary`")
            return {}
        if group["name"] in names:
            problems.append(f"{at} defines the group {group['name']!r} again, first in {names[group['name']]}")
            return {}
        names[group["name"]] = at
    for kind in ("skills", "plugins", "commands"):
        for entry, at in zip(merged[kind], where[kind]):
            if isinstance(entry, dict) and "group" in entry and entry["group"] not in names:
                problems.append(f"{at} names the group {entry['group']!r}, which `groups` doesn't define")
                return {}
    commands = {}
    for entry, at in zip(merged["commands"], where["commands"]):
        name = entry.get("name") if isinstance(entry, dict) else None
        if not isinstance(name, str):
            problems.append(f"{at} needs a `name`")
            return {}
        if name in commands:
            problems.append(f"{at} uses the command name {name!r} again, first in {commands[name]}")
            return {}
        commands[name] = at
    # An ignored skill is never installed, so a name a skills entry installs can't be ignored as well.
    # Only names an entry lists are known here; a whole-source entry's names come from its tree in Inspect.
    installed = {n: at for entry, at in zip(merged["skills"], where["skills"])
                 for n in (entry.get("skills") if isinstance(entry.get("skills"), list) else []) if isinstance(n, str)}
    for name, at in zip(merged["ignore"], where["ignore"]):
        if isinstance(name, str) and name in installed:
            problems.append(f"{at} ignores {name!r}, which {installed[name]} installs")
            return {}
    return {kind: items for kind, items in merged.items() if items}


def _answers(path: Path, groups: set, problems: list) -> dict:
    """This machine's answers about optional groups, from `machine.json`; {} when the file is missing.
    An answer for a group `installs.json` no longer defines is kept, so a group that comes back isn't asked again."""
    if not path.is_file():
        return {}
    data = _json(path, problems)
    answers = data.get("groups", {}) if data else {}
    if not isinstance(answers, dict) or not all(isinstance(v, bool) for v in answers.values()):
        problems.append(f"{path}: `groups` must map each group name to true or false")
        return {}
    return answers


def _harness_files(clone: Path, harness_ids: dict, problems: list) -> dict:
    """{harness: {kind: path, "environments": {env: {kind: path}}}} from `harnesses.json`. A harness's
    `environments` key holds what only one of its environments has; each path must be a file inside the repo."""
    path = clone / "setup/harnesses.json"
    data = _json(path, problems)
    if not data:
        return {}
    if data.get("version") != 1 or not isinstance(data.get("harnesses", {}), dict):
        problems.append(f"{path} needs \"version\": 1 and a `harnesses` object")
        return {}
    files = {}
    kinds = {"instructions", "config"}
    for harness, entry in data.get("harnesses", {}).items():
        if harness not in harness_ids or not isinstance(entry, dict) or not set(entry) <= kinds | {"environments"}:
            problems.append(f"{path}: `harnesses.{harness}` must be a known harness with instructions, config, "
                            "environments or some of them")
            continue
        found = files.setdefault(harness, {})
        found.update(_kind_files(clone, path, f"harnesses.{harness}", {k: v for k, v in entry.items() if k in kinds},
                                 problems))
        envs = entry.get("environments", {})
        known = harness_ids[harness]
        if not isinstance(envs, dict):
            problems.append(f"{path}: `harnesses.{harness}.environments` must be an object")
            continue
        for env, own in envs.items():
            if env not in known or not isinstance(own, dict) or not own or not set(own) <= kinds:
                problems.append(f"{path}: `harnesses.{harness}.environments.{env}` must be one of "
                                f"{', '.join(sorted(known)) or 'none'}, with instructions, config or both")
                continue
            found.setdefault("environments", {})[env] = _kind_files(
                clone, path, f"harnesses.{harness}.environments.{env}", own, problems)
    return files


def _merge_files(into: dict, files: dict):
    """Merge one repo's `harnesses.json` files into those read before it: for the same harness, environment
    and kind, the later repo's file wins."""
    for harness, entry in files.items():
        found = into.setdefault(harness, {})
        for kind, path in entry.items():
            if kind != "environments":
                found[kind] = path
        for env, own in entry.get("environments", {}).items():
            found.setdefault("environments", {}).setdefault(env, {}).update(own)


def _kind_files(clone: Path, path: Path, where: str, entry: dict, problems: list) -> dict:
    files = {}
    for kind, value in entry.items():
        target = clone / str(value)
        if not target.resolve().is_relative_to(clone.resolve()) or not target.is_file():
            problems.append(f"{path}: `{where}.{kind}` is `{value}`, which isn't a file in the repo")
            continue
        files[kind] = target
    return files
