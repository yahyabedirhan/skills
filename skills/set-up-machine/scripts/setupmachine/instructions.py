"""The shared global instructions file, built from the setup sources' `setup/instructions.toml` files.

Each setup source, the dotfiles repo and then the workstation repo, may hold `setup/instructions.toml`:
a `[roles]` table, which tool fills each role, and `[[topic]]` entries, each a piece of Markdown for one
section of the shared file. `references/workstation.md` > `setup/instructions.toml` is the format.
This skill's `global-instructions.toml` holds the fixed parts: the heading, the rule line, the roles'
What it is and When none columns, and the generated rules block.

The steps:

1. `load` reads one file and records an error, naming the file, for each thing it refuses.
2. `merge_errors` refuses a topic id or a role that two files both have, naming both files.
3. `render` puts the parts in their fixed order and returns the complete file text.

`shared_file` runs the three for a merged `workstation.Setup`; `render.py instructions` prints its
text, and `verify.py` compares the machine's shared file with it. Nothing here writes a file.

It needs Python 3.11+ for `tomllib`. On an older Python, `load` records that as an error instead of
failing the import, since the pre-tool hook imports the harness modules on Python 3.9 and never reads TOML.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

try:
    import tomllib
except ImportError:  # Python before 3.11: every load reports it, and nothing else breaks
    tomllib = None

DEFINITIONS = Path(__file__).resolve().parents[2] / "global-instructions.toml"
SOURCE_FILE = Path("setup/instructions.toml")
OLD_FILE = Path("setup/instructions.md")  # the Markdown format before the TOML one, never read
# Each section a topic may name, with its heading in the shared file. Tool glossaries have none of
# their own: they follow the Environment defaults table.
HEADINGS = {"agreement": "## Working agreement", "glossary": "## Glossary", "tool-glossary": None,
            "workflow": "## Personal workflow"}
TITLED = {"tool-glossary", "workflow"}  # sections whose topics render as `### <title>`
DEFAULTS = "## Environment defaults"
TOP_KEYS = {"version", "roles", "topic"}
TOPIC_KEYS = {"id", "section", "title", "text"}


class InstructionsError(Exception):
    """This skill's own `global-instructions.toml` is malformed: a bug in the skill, not in a setup source."""


@dataclass
class Role:
    name: str
    what: str
    when_none: str
    pointer: bool = False  # the pointer fills it, so no setup source may


@dataclass
class Shape:
    """The fixed parts of the shared file, from `global-instructions.toml`."""
    heading: str
    rule_line: str
    defaults_line: str
    rules_block: str
    roles: list


@dataclass
class Topic:
    id: str
    section: str
    title: str | None
    text: str
    path: Path


@dataclass
class Loaded:
    """One `setup/instructions.toml`: its roles, its topics in file order, and what it refused."""
    path: Path
    roles: dict = field(default_factory=dict)
    topics: list = field(default_factory=list)
    errors: list = field(default_factory=list)


def definitions(path: Path = DEFINITIONS) -> Shape:
    """The fixed parts and the roles. A malformed file raises InstructionsError."""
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
        if not isinstance(entry.get("name"), str) or not isinstance(entry.get("what"), str) \
                or not isinstance(entry.get("when-none"), str):
            raise InstructionsError(f"{path}: each [[role]] needs a name, what and when-none")
        roles.append(Role(entry["name"], entry["what"], entry["when-none"], entry.get("pointer") is True))
    return Shape(data["heading"], data["rule-line"], data["defaults-line"], data["rules-block"].strip("\n"), roles)


def load(path: Path, shape: Shape | None = None) -> Loaded:
    """One source file, checked against the format; each problem is an error that names the file."""
    loaded = Loaded(Path(path))
    errors = loaded.errors
    if tomllib is None:
        errors.append(f"{path}: reading it needs Python 3.11 or later, for tomllib")
        return loaded
    try:
        data = tomllib.loads(Path(path).read_text())
    except OSError as exc:
        errors.append(f"{path}: can't read it ({exc.strerror})")
        return loaded
    except tomllib.TOMLDecodeError as exc:
        errors.append(f"{path} isn't valid TOML: {exc}")
        return loaded
    shape = shape or definitions()
    known = {r.name: r for r in shape.roles}
    for key in sorted(set(data) - TOP_KEYS):
        errors.append(f"{path}: unknown key `{key}`; the file takes version, [roles] and [[topic]]")
    if data.get("version") != 1:
        errors.append(f"{path} needs `version = 1`")
    roles = data.get("roles", {})
    if not isinstance(roles, dict):
        errors.append(f"{path}: `roles` must be a table")
        roles = {}
    for name, value in roles.items():
        if name not in known:
            errors.append(f"{path}: unknown role `{name}`; the roles are in set-up-machine's global-instructions.toml")
        elif known[name].pointer:
            errors.append(f"{path}: `{name}` is a role the pointer fills; leave it out")
        elif not isinstance(value, str) or not value.strip():
            errors.append(f"{path}: the role `{name}` needs a non-empty string")
        else:
            loaded.roles[name] = value
    topics = data.get("topic", [])
    if not isinstance(topics, list):
        errors.append(f"{path}: `topic` must be an array of tables, written [[topic]]")
        topics = []
    seen = set()
    for i, entry in enumerate(topics):
        where = f"{path}: topic {i + 1}"
        if not isinstance(entry, dict):
            errors.append(f"{where} must be a table")
            continue
        if isinstance(entry.get("id"), str) and entry["id"]:
            where = f"{path}: topic `{entry['id']}`"
        problems = [f"unknown key `{k}`" for k in sorted(set(entry) - TOPIC_KEYS)]
        topic_id, section, title, text = (entry.get(k) for k in ("id", "section", "title", "text"))
        if not isinstance(topic_id, str) or not topic_id:
            problems.append("needs an `id`")
        elif topic_id in seen:
            problems.append("uses its id twice in this file")
        if section not in HEADINGS:
            problems.append(f"needs a `section`, one of {', '.join(HEADINGS)}")
        elif section in TITLED and (not isinstance(title, str) or not title.strip()):
            problems.append(f"needs a `title`, since a {section} topic renders as `### <title>`")
        elif section not in TITLED and title is not None:
            problems.append(f"takes no `title` in the {section} section")
        if not isinstance(text, str) or not text.strip():
            problems.append("needs a non-empty `text`")
        if problems:
            errors.extend(f"{where} {p}" for p in problems)
            continue
        seen.add(topic_id)
        loaded.topics.append(Topic(topic_id, section, title, text.strip("\n").rstrip(), Path(path)))
    return loaded


def merge_errors(sources: list) -> list:
    """A topic id or a role that two files both have: neither wins, and the error names both files."""
    errors, ids, roles = [], {}, {}
    for loaded in sources:
        for topic in loaded.topics:
            if topic.id in ids:
                errors.append(f"the topic id `{topic.id}` is in both {ids[topic.id]} and {loaded.path}; keep it in one")
            ids.setdefault(topic.id, loaded.path)
        for name in loaded.roles:
            if name in roles:
                errors.append(f"the role `{name}` is in both {roles[name]} and {loaded.path}; keep it in one")
            roles.setdefault(name, loaded.path)
    return errors


def render(sources: list, pointer_rows: dict, shape: Shape | None = None) -> str:
    """The complete shared file from loaded sources that have no errors, in read order.

    `pointer_rows` maps each pointer role to its value; a pointer role it leaves out has no row,
    as when the pointer hasn't asked about a dotfiles repo yet."""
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
        if role.pointer and role.name not in pointer_rows:
            continue
        value = pointer_rows[role.name] if role.pointer else roles.get(role.name, "none")
        rows.append(f"| `{role.name}` | {_tool_cell(value)} | {role.what} | {role.when_none} |")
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
    """(text, errors) for a merged `workstation.Setup`: the text when every source file loads and merges
    cleanly, else None and one error per problem, each naming its file."""
    try:
        shape = definitions()
    except InstructionsError as exc:
        return None, [str(exc)]
    cloned = [s for s in setup.sources if s.cloned()]
    errors = [f"{s.clone / OLD_FILE} is the old Markdown format and is no longer read: "
              f"move its parts into {s.clone / SOURCE_FILE} and delete it"
              for s in cloned if (s.clone / OLD_FILE).is_file()]
    sources = [load(s.clone / SOURCE_FILE, shape) for s in cloned if (s.clone / SOURCE_FILE).is_file()]
    if not sources and not errors:
        errors.append(f"no {SOURCE_FILE} in {' or '.join(str(s.clone) for s in cloned) or 'any setup source'}")
    errors += [e for loaded in sources for e in loaded.errors]
    errors += merge_errors(sources)
    if errors:
        return None, errors
    return render(sources, setup.pointer_rows, shape), []


def _body(topics: list, section: str) -> str:
    chunks = [f"### {t.title}\n\n{t.text}" if section in TITLED else t.text for t in topics if t.section == section]
    return "\n\n".join(chunks)


def _tool_cell(value: str) -> str:
    """A Tool cell: `none` as it is, any other value as code. A `|` is escaped, since it would end the cell."""
    if value == "none":
        return "none"
    value = value.replace("|", "\\|")
    return f"`` {value} ``" if "`" in value else f"`{value}`"
