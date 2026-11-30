#!/usr/bin/env python3
"""Print what the setup sources generate, so the agent shows it as a diff and writes it as it is.

usage: `render.py instructions` [--home DIR] [--source dotfiles=PATH] [--source workstation=PATH]
       `render.py installs`     [--home DIR] [--source dotfiles=PATH] [--source workstation=PATH]

- `instructions` prints the complete shared global instructions file, `~/.config/agents/AGENTS.md`,
  from each source's `setup/instructions.toml` and this skill's `global-instructions.toml`.
- `installs` prints both sources' `setup/installs.json` merged, the dotfiles entries first, as JSON.

The sources are the ones the pointer, `<home>/.config/agents/source.md`, names; `--home` defaults to the
real home. `--source NAME=PATH` reads that source from the clone at PATH instead, such as a branch's
worktree; the pointer still fills the four pointer rows. It reads and never writes.

On failure it prints one line per problem to stderr, each naming its file, prints nothing to stdout,
and exits 1. `references/workstation.md` gives the formats and the merge rules. Python 3.11+, for tomllib.
"""
from __future__ import annotations

import sys

if sys.version_info < (3, 11):
    sys.exit(f"render.py needs Python 3.11 or later, for tomllib; this is Python {sys.version.split()[0]}")

import argparse  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))

from setupmachine import instructions, workstation  # noqa: E402
from setupmachine.harnesses import ENVIRONMENTS  # noqa: E402

SOURCES = ("dotfiles", "workstation")


def main() -> int:
    parser = argparse.ArgumentParser(description="Print what the setup sources generate. It writes nothing.")
    parser.add_argument("what", choices=("instructions", "installs"))
    parser.add_argument("--home", type=Path, default=Path.home(), help="the home folder whose pointer names the sources")
    parser.add_argument("--source", action="append", default=[], metavar="NAME=PATH",
                        help="read the dotfiles or workstation source from this clone instead")
    args = parser.parse_args()
    overrides = {}
    for value in args.source:
        name, _, path = value.partition("=")
        if name not in SOURCES or not path:
            parser.error(f"--source takes dotfiles=PATH or workstation=PATH, not `{value}`")
        if name in overrides:
            parser.error(f"--source {name} is given twice")
        overrides[name] = Path(path)
    setup = workstation.read_sources(args.home.expanduser().resolve(), overrides)
    problems = list(setup.problems)
    if not problems and not setup.sources:
        problems.append("the pointer names no setup source, so there is nothing to render")
    if not problems and args.what == "instructions":
        text, problems = instructions.shared_file(setup)
    elif not problems:
        installs = workstation.merged_installs(setup, ENVIRONMENTS, problems)
        text = json.dumps(installs, indent=2) + "\n"
    if problems:
        for problem in problems:
            print(problem.replace("\n", " "), file=sys.stderr)
        return 1
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
