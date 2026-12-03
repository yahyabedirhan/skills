"""The shared global instructions file, built from the sources' `setup/instructions.toml` files.

Each source in the source list, and each source's machine record, may hold `setup/instructions.toml`:
a `[roles]` table, which tool fills each role, and `[[topic]]` entries, each a piece of Markdown for one
section of the shared file. `references/setup-source.md` > 'Default pattern' is the format.
This skill's `global-instructions.toml` holds the fixed parts: the heading, the rule line, the roles'
What it is and When none columns, where the source rows go, and the generated rules block.

The steps:

1. `load` reads one file and records a `SourceError` for each thing it refuses.
2. `merge_errors` refuses a topic id or a role that two files both have, naming both.
3. `shared_file` keeps only the topics that apply to this machine: a topic's optional `os` and
   `target` arrays work as an `installs.json` entry's do, and `sources.Setup.applies` decides.
4. `compose` puts the parts in their fixed order and returns the complete file text.

So the composed file is per machine. `compose.py instructions` prints its text, and `verify.py`
compares the machine's shared file with it; both run on the same machine and read the same
`machine.json`, so they compare like with like. Nothing here writes a file.

It needs Python 3.11+ for `tomllib`. On an older Python, `load` records that as an error instead of
failing the import, since the pre-tool hook imports the harness modules on Python 3.9 and never reads TOML.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .errors import SourceError

try:
    import tomllib
except ImportError:  # Python before 3.11: every load reports it, and nothing else breaks
    tomllib = None

DEFINITIONS = Path(__file__).resolve().parents[2] / "global-instructions.toml"
SOURCE_FILE = Path("setup/instructions.toml")
OLD_FILE = Path("setup/instructions.md")  # the Markdown format before the TOML one, never read
SECTION = "Default pattern > setup/instructions.toml"
# Each section a topic may name, with its heading in the shared file. Tool glossaries have none of
# their own: they follow the Environment defaults table.
HEADINGS = {"agreement": "## Working agreement", "glossary": "## Glossary", "tool-glossary": None,
            "workflow": "## Personal workflow"}
TITLED = {"tool-glossary", "workflow"}  # sections whose topics are composed as `### <title>`
DEFAULTS = "## Environment defaults"
TOP_KEYS = {"version", "roles", "topic"}
TOPIC_KEYS = {"id", "section", "title", "text", "os", "target"}
# The values a topic's `os` and `target` arrays take: the same words, and the same meaning, as an
# `installs.json` entry's, so one vocabulary scopes both.
SCOPES = {"os": ("macos", "linux"), "target": ("local", "remote")}
SOURCE_ROW_KEYS = ("repo-what", "repo-when-none", "path-what", "path-when-none")
# A role name that only a source row may have: `<name>-repo` or `path-to-<name>-repo`.
SOURCE_ROLE = re.compile(r"(path-to-)?[a-z0-9][a-z0-9-]*-repo")


class InstructionsError(Exception):
    """This skill's own `global-instructions.toml` is malformed: a bug in the skill, not in a source."""


@dataclass
class Role:
    name: str
    what: str
    when_none: str
    sources: bool = False  # the place of the source rows, not a role of its own


@dataclass
class Shape:
    """The fixed parts of the shared file, from `global-instructions.toml`."""
    heading: str
    rule_line: str
    defaults_line: str
    rules_block: str
    roles: list
    # {"repo-what" | "repo-when-none" | "path-what" | "path-when-none": text with `{name}`}
    source_rows: dict = field(default_factory=dict)

    def source_row_texts(self, name: str) -> dict:
        """The What it is and When none texts of one source's two rows, `{name}` filled in."""
        return {k: v.replace("{name}", name) for k, v in self.source_rows.items()}


@dataclass
class Topic:
    id: str
    section: str
    title: str | None
    text: str
    path: Path
    os: list | None = None  # the OSes the topic applies to, from SCOPES["os"]; None for every OS
    target: list | None = None  # `local`, `remote` or both; None for every machine


@dataclass
class Loaded:
    """One `setup/instructions.toml`: its source, roles, topics in file order, and what it refused."""
    path: Path
    source: str = ""
    roles: dict = field(default_factory=dict)
    topics: list = field(default_factory=list)
    errors: list = field(default_factory=list)  # Errors


def definitions(path: Path = DEFINITIONS) -> Shape:
    """The fixed parts, the roles and the source rows. A malformed file raises InstructionsError."""
    if tomllib is None:
        raise InstructionsError("set-up-machine needs Python 3.11 or later to read TOML")
    try:
        data = tomllib.loads(path.read_text())
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise InstructionsError(f"{path}: {exc}") from exc
    keys = ("heading", "rule-line", "defaults-line", "rules-block")
    if data.get("version") != 1 or not all(isinstance(data.get(k), str) for k in keys):
        raise InstructionsError(f"{path} needs version = 1 and the strings {', '.join(keys)}")
    roles = []
    for entry in data.get("role", []):
        if entry.get("sources") is True:
            roles.append(Role("", "", "", sources=True))
            continue
        if not isinstance(entry.get("name"), str) or not isinstance(entry.get("what"), str) \
                or not isinstance(entry.get("when-none"), str):
            raise InstructionsError(f"{path}: each [[role]] needs a name, what and when-none, or sources = true")
        roles.append(Role(entry["name"], entry["what"], entry["when-none"]))
    source_rows = data.get("source-rows", {})
    if sum(r.sources for r in roles) != 1 or not isinstance(source_rows, dict) \
            or not all(isinstance(source_rows.get(k), str) for k in SOURCE_ROW_KEYS):
        raise InstructionsError(f"{path} needs one [[role]] with sources = true, and [source-rows] with "
                                f"{', '.join(SOURCE_ROW_KEYS)}")
    return Shape(data["heading"], data["rule-line"], data["defaults-line"], data["rules-block"].strip("\n"),
                 roles, source_rows)


def load(path: Path, shape: Shape | None = None, source: str = "") -> Loaded:
    """One source file, checked against the format; each error names the source, the file and the place."""
    loaded = Loaded(Path(path), source)

    def error(code, where, what, expected, fix):
        loaded.errors.append(SourceError(code, source, str(path), where, what, expected, SECTION, fix))

    if tomllib is None:
        error("old-python", "", "reading TOML needs Python 3.11 or later, for tomllib",
                "Python 3.11 or later", "run the script with a newer python3")
        return loaded
    try:
        data = tomllib.loads(Path(path).read_text())
    except OSError as exc:
        error("bad-toml", "", f"can't read it ({exc.strerror})", "a readable file", "check the file's permissions")
        return loaded
    except tomllib.TOMLDecodeError as exc:
        error("bad-toml", "", f"isn't valid TOML: {exc}", "valid TOML",
                "correct the syntax at the line the error names")
        return loaded
    shape = shape or definitions()
    known = {r.name for r in shape.roles if not r.sources}
    for key in sorted(set(data) - TOP_KEYS):
        error("unknown-key", f"`{key}`", f"unknown key `{key}`", "only version, [roles] and [[topic]]",
                f"remove `{key}`, or move its content into a [[topic]]")
    if data.get("version") != 1:
        error("bad-version", "`version`", f"`version` is {data.get('version')!r}", "`version = 1`",
                "set `version = 1` at the top of the file")
    roles = data.get("roles", {})
    if not isinstance(roles, dict):
        error("bad-field", "`roles`", "`roles` isn't a table", "a [roles] table", "write the roles under [roles]")
        roles = {}
    for name, value in roles.items():
        where = f"[roles] `{name}`"
        if name not in known and SOURCE_ROLE.fullmatch(name):
            error("source-role", where, f"`{name}` is a source row", "no source row in a source's [roles]",
                    f"remove `{name}`: the source list, ~/.config/agents/sources.toml, fills it")
        elif name not in known:
            error("unknown-role", where, f"unknown role `{name}`",
                    "a role that set-up-machine's global-instructions.toml defines",
                    "rename it to a defined role, or remove it")
        elif not isinstance(value, str) or not value.strip():
            error("bad-field", where, f"the role `{name}` has no value", "a non-empty string",
                    f"set `{name} = \"<tool>\"`, or remove it so the row reads none")
        else:
            loaded.roles[name] = value
    topics = data.get("topic", [])
    if not isinstance(topics, list):
        error("bad-field", "`topic`", "`topic` isn't an array of tables", "[[topic]] entries",
                "write each topic as [[topic]]")
        topics = []
    seen = set()
    for i, entry in enumerate(topics):
        where = f"topic {i + 1}"
        if not isinstance(entry, dict):
            error("bad-field", where, "the topic isn't a table", "a [[topic]] table", "write it as [[topic]]")
            continue
        if isinstance(entry.get("id"), str) and entry["id"]:
            where = f"topic `{entry['id']}`"
        before = len(loaded.errors)
        for key in sorted(set(entry) - TOPIC_KEYS):
            error("unknown-key", where, f"unknown key `{key}`", "only id, section, title, text, os and target",
                    f"remove `{key}`")
        topic_id, section, title, text = (entry.get(k) for k in ("id", "section", "title", "text"))
        if not isinstance(topic_id, str) or not topic_id:
            error("bad-field", where, "the topic has no `id`", "an `id`, unique across every source",
                    "add `id = \"<topic-id>\"`")
        elif topic_id in seen:
            error("duplicate-topic", where, "this file uses the id twice", "each topic id once",
                    "merge the two topics, or rename one")
        if section not in HEADINGS:
            error("bad-field", where, f"`section` is {section!r}", f"one of {', '.join(HEADINGS)}",
                    "set `section` to the shared file section the topic belongs in")
        elif section in TITLED and (not isinstance(title, str) or not title.strip()):
            error("bad-field", where, f"a {section} topic has no `title`", "a `title`, composed as `### <title>`",
                    "add `title = \"<topic>\"`")
        elif section not in TITLED and title is not None:
            error("bad-field", where, f"a {section} topic has a `title`", f"no `title` in the {section} section",
                    "remove `title`")
        if not isinstance(text, str) or not text.strip():
            error("bad-field", where, "the topic has no `text`", "a non-empty `text`",
                    "add the topic's Markdown as `text`, or remove the topic")
        # `os` and `target` are checked here, on every machine, so a typo fails everywhere instead of
        # silently leaving the topic out on the machines whose value it was meant to name. An empty
        # array is refused too: it would match no machine, which removing the topic says more plainly.
        for key, allowed in SCOPES.items():
            value = entry.get(key)
            if value is None:
                continue
            if not isinstance(value, list) or not value or not all(isinstance(v, str) for v in value):
                error("bad-field", where, f"`{key}` is {value!r}", f"a non-empty array from {', '.join(allowed)}",
                        f"write `{key} = [\"{allowed[0]}\"]`, or remove `{key}` so the topic reaches every machine")
            elif set(value) - set(allowed):
                unknown = ", ".join(sorted(set(value) - set(allowed)))
                error("bad-field", where, f"`{key}` names {unknown}", f"only {', '.join(allowed)}",
                        f"use the {key} words `installs.json` uses: {', '.join(allowed)}")
        if len(loaded.errors) > before:
            continue
        seen.add(topic_id)
        loaded.topics.append(Topic(topic_id, section, title, text.strip("\n").rstrip(), Path(path),
                                   entry.get("os"), entry.get("target")))
    return loaded


def merge_errors(sources: list) -> list:
    """A topic id or a role that two files both have: neither wins, and the error names both."""
    errors, ids, roles = [], {}, {}
    fix = ("keep it in the source whose purpose fits it (setup-source.md > 'Source purpose'), "
           "and remove it from the other")
    for loaded in sources:
        for topic in loaded.topics:
            if topic.id in ids:
                first = ids[topic.id]
                errors.append(SourceError("duplicate-topic", loaded.source, str(loaded.path), f"topic `{topic.id}`",
                                      f"the topic id is also in {first.source} ({first.path})",
                                      "each topic id in one source or machine record", SECTION, fix))
            ids.setdefault(topic.id, loaded)
        for name in loaded.roles:
            if name in roles:
                first = roles[name]
                errors.append(SourceError("duplicate-role", loaded.source, str(loaded.path), f"[roles] `{name}`",
                                      f"the role is also set in {first.source} ({first.path})",
                                      "each role set in one source or machine record", SECTION, fix))
            roles.setdefault(name, loaded)
    return errors


def compose(sources: list, source_rows: list, shape: Shape | None = None) -> str:
    """The complete shared file from loaded sources that have no errors, in list order.

    `source_rows` is one (name, repository, clone) per source in the source list, in list order:
    each gets a `<name>-repo` and a `path-to-<name>-repo` row where the shape places them."""
    shape = shape or definitions()
    topics = [t for loaded in sources for t in loaded.topics]
    roles = {name: value for loaded in sources for name, value in loaded.roles.items()}
    parts = [shape.heading, shape.rule_line]
    for section in ("agreement", "glossary"):
        body = _body(topics, section)
        if body:
            parts += [HEADINGS[section], body]
    rows = ["| Role | Tool | What it is | When none |", "|---|---|---|---|"]
    for role in shape.roles:
        if not role.sources:
            rows.append(f"| `{role.name}` | {_tool_cell(roles.get(role.name, 'none'))} | {role.what} | "
                        f"{role.when_none} |")
            continue
        for name, repository, clone in source_rows:
            texts = shape.source_row_texts(name)
            rows.append(f"| `{name}-repo` | {_tool_cell(repository)} | {texts['repo-what']} | "
                        f"{texts['repo-when-none']} |")
            rows.append(f"| `path-to-{name}-repo` | {_tool_cell(clone)} | {texts['path-what']} | "
                        f"{texts['path-when-none']} |")
    parts += [DEFAULTS, shape.defaults_line, "\n".join(rows)]
    glossaries = _body(topics, "tool-glossary")
    if glossaries:
        parts.append(glossaries)
    parts.append(shape.rules_block)
    workflow = _body(topics, "workflow")
    if workflow:
        parts += [HEADINGS["workflow"], workflow]
    return "\n\n".join(parts) + "\n"


def shared_file(setup) -> tuple:
    """(text, errors) for a loaded `sources.Setup`: the text when every file loads and merges cleanly,
    else None and one SourceError per error."""
    try:
        shape = definitions()
    except InstructionsError as exc:
        return None, [SourceError("bad-skill-file", "set-up-machine", str(DEFINITIONS), "", str(exc),
                              "a valid global-instructions.toml", "Default pattern",
                              "reinstall the set-up-machine skill; this is a bug in the skill, not in a source")]
    errors = []
    known = {r.name for r in shape.roles if not r.sources}
    for source in setup.sources:
        clash = [row for row in (f"{source.name}-repo", f"path-to-{source.name}-repo") if row in known]
        if clash:
            errors.append(SourceError("name-clash", "source list", str(setup.list_path), f"[[source]] `{source.name}`",
                                  f"its rows would be named {', '.join(clash)}, which is a role",
                                  "a source name no role uses", "Source list",
                                  "rename the source in ~/.config/agents/sources.toml"))
    layers = setup.layers()
    errors += [SourceError("old-instructions-md", layer.label, str(layer.root / OLD_FILE), "",
                       "this is the old Markdown format and is no longer read",
                       "setup/instructions.toml", SECTION,
                       f"move its parts into {layer.root / SOURCE_FILE}, one [[topic]] per section or `###` heading, "
                       "and delete it")
               for layer in layers if (layer.root / OLD_FILE).is_file()]
    sources = [load(path, shape, layer.label) for layer, path in setup.paths(SOURCE_FILE.name)]
    if not sources and not errors:
        names = ", ".join(layer.label for layer in layers) or "no source"
        errors.append(SourceError(
            "no-instructions", names, str(SOURCE_FILE), "",
            "no source or machine record has setup/instructions.toml, so the shared file has no source",
            "setup/instructions.toml in at least one source or machine record", "Source reading",
            "read the sources and the current shared file, and record what fits as "
            "~/.config/agents/sources/<name>/setup/instructions.toml in the run's diff"))
    errors += [e for loaded in sources for e in loaded.errors]
    # Duplicates are checked across every topic, before any is left out, so a source that is valid on
    # one machine is valid on all of them.
    errors += merge_errors(sources)
    if errors:
        return None, errors
    for loaded in sources:
        loaded.topics = [t for t in loaded.topics if setup.applies(vars(t))]
    return compose(sources, setup.source_rows(), shape), []


def targeted_topics(setup) -> list:
    """The ids of the topics, in every source and record, that name a `target`. A machine with no recorded
    target leaves each one out, so `verify.py` asks for the target when this list isn't empty. A file
    that doesn't load gives no ids here; the shared file's own check reports its errors."""
    try:
        shape = definitions()
    except InstructionsError:
        return []
    return [t.id for layer, path in setup.paths(SOURCE_FILE.name)
            for t in load(path, shape, layer.label).topics if t.target]


def role_values(setup) -> dict:
    """{role name: value} for a loaded `sources.Setup`: each role a source's `setup/instructions.toml` sets,
    and each source's two rows, `<name>-repo` and `path-to-<name>-repo`, as the shared file shows them.
    A role no source sets has no entry. A file that doesn't load gives no roles here; the shared file's
    own check reports its errors."""
    try:
        shape = definitions()
    except InstructionsError:
        shape = None
    values = {}
    if shape is not None:
        for layer, path in setup.paths(SOURCE_FILE.name):
            values.update(load(path, shape, layer.label).roles)
    for name, repository, clone in setup.source_rows():
        values[f"{name}-repo"], values[f"path-to-{name}-repo"] = repository, clone
    return values


def _body(topics: list, section: str) -> str:
    chunks = [f"### {t.title}\n\n{t.text}" if section in TITLED else t.text for t in topics if t.section == section]
    return "\n\n".join(chunks)


def _tool_cell(value: str) -> str:
    """A Tool cell: `none` as it is, any other value as code. A `|` is escaped, since it would end the cell."""
    if value == "none":
        return "none"
    value = value.replace("|", "\\|")
    return f"`` {value} ``" if "`" in value else f"`{value}`"
