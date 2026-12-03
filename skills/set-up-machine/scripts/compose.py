#!/usr/bin/env python3
"""Print what the sources compose, so the agent shows it as a diff and writes it as it is.

usage: `compose.py instructions` [--home DIR] [--source NAME=PATH ...] [--json]
       `compose.py installs`     [--home DIR] [--source NAME=PATH ...] [--json]

- `instructions` prints the complete shared global instructions file, `~/.config/agents/AGENTS.md`,
  from the sources' `setup/instructions.toml` and this skill's `global-instructions.toml`.
- `installs` prints every source's `setup/installs.json` combined, in list order, as JSON, with each
  `<role>` placeholder replaced by the role's value.

The sources are the ones the source list, `<home>/.config/agents/sources.toml`, names, each followed by
its machine record, `<home>/.config/agents/sources/<name>/setup/`; `--home` defaults to the real home.
`--source NAME=PATH` reads the source NAME from the clone at PATH instead, such as a branch's worktree;
a NAME the list doesn't have is added at the end. The list still fills each source's two rows.
It reads and never writes.

The shared file is per machine: a topic's optional `os` and `target` are matched against this
machine's platform and the `target` in `<home>/.config/agents/machine.json`.

Output: the text on stdout. Each note, such as a source the agent reads by judgement or a topic left
out because this machine has no recorded target, goes to stderr and never fails the run. On an error it prints each one to stderr with its code, source, file, place,
error, expected value, fix and contract section, prints nothing to stdout, and exits 1.
`--json` prints one object on stdout instead: {"ok", "output", "errors", "notes"}, with the same
fields. `references/setup-source.md` > 'Error codes' lists the codes. Python 3.11+, for tomllib.
"""
from __future__ import annotations

import sys

if sys.version_info < (3, 11):
    sys.exit(f"compose.py needs Python 3.11 or later, for tomllib; this is Python {sys.version.split()[0]}")

import argparse  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))

from setupmachine import instructions, sources  # noqa: E402
from setupmachine.harnesses import ENVIRONMENTS  # noqa: E402
from setupmachine.errors import Note, SourceError  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Print what the sources compose. It writes nothing.")
    parser.add_argument("what", choices=("instructions", "installs"))
    parser.add_argument("--home", type=Path, default=Path.home(), help="the home folder whose source list names the sources")
    parser.add_argument("--source", action="append", default=[], metavar="NAME=PATH",
                        help="read the source NAME from this clone instead; repeat for more sources")
    parser.add_argument("--json", action="store_true", help="print one JSON object with the output, errors and notes")
    args = parser.parse_args()
    overrides = {}
    for value in args.source:
        name, _, path = value.partition("=")
        if not sources.NAME.fullmatch(name) or not path:
            parser.error(f"--source takes NAME=PATH, with a lowercase name such as shared, not `{value}`")
        if name in overrides:
            parser.error(f"--source {name} is given twice")
        overrides[name] = Path(path)
    home = args.home.expanduser().resolve()
    setup = sources.read_sources(home, overrides)
    errors, output = list(setup.errors), None
    if not errors and not setup.sources:
        errors.append(SourceError("no-source", "source list", str(setup.list_path), "",
                                "the source list names no source, so there is nothing to compose",
                                "one [[source]] or more", "Source list",
                                "add a source to the list, or keep the shared file as its own source"))
    if not errors and args.what == "instructions":
        output, errors = instructions.shared_file(setup)
        # The output is for this machine: a topic whose `target` this machine hasn't recorded is left out.
        # The note says so, so the agent asks for the target instead of reading the output as complete.
        left_out = instructions.targeted_topics(setup) if setup.target is None else []
        if left_out:
            setup.notes.append(Note("machine", f"~/{sources.MACHINE} records no `target`, so the topics "
                                    f"{', '.join(left_out)} are left out: ask the user once whether this machine "
                                    "is local or remote, and record it", instructions.SECTION))
    elif not errors:
        installs = sources.combined_installs(setup, ENVIRONMENTS, errors)
        output = json.dumps(installs, indent=2) + "\n"
    if args.json:
        print(json.dumps({"ok": not errors, "output": None if errors else output,
                          "errors": [p.as_dict() for p in errors],
                          "notes": [n.as_dict() for n in setup.notes]}, indent=2))
        return 1 if errors else 0
    for note in setup.notes:
        print(note.line(), file=sys.stderr)
    if errors:
        print("\n".join(p.line() for p in errors), file=sys.stderr)
        return 1
    sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
