"""The problems the source loader and the renderer report, in a form an agent can act on without asking.

Each problem has a stable code from `references/setup-source.md` > 'Error codes', the source it came
from, the file, where in the file, what is wrong, what the contract expects, the contract section that
says so, and the fix. `line` prints it for a person, `short` fits it on the verifier's `setup` line,
and `as_dict` gives the same fields for `--json`.

A note is not a problem: it says what the agent reads by judgement, such as a source with no
default-pattern content, and never sets an exit code.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

CONTRACT = "setup-source.md"


@dataclass(frozen=True)
class Problem:
    code: str  # a stable code, such as `duplicate-topic`
    source: str  # the source name, `<name> (machine record)`, `source list` or `machine`
    file: str  # the file, as a path
    where: str  # where in the file, such as "topic `git-commits`", or ""
    problem: str  # what is wrong
    expected: str  # what the contract expects
    section: str  # the contract section, such as "Default pattern > setup/instructions.toml"
    fix: str  # what to change, and where

    @property
    def contract(self) -> str:
        return f"{CONTRACT} > " + " > ".join(f"'{part}'" for part in self.section.split(" > "))

    def line(self) -> str:
        """The problem for a person: a heading line, then one indented line per field."""
        at = f", {self.where}" if self.where else ""
        fix = self.fix.rstrip().replace("\n", "\n    ")  # a multi-line fix, such as a file to write, stays indented
        return (f"error {self.code}: {self.source}: {self.file}{at}\n"
                f"  problem: {self.problem}\n  expected: {self.expected}\n"
                f"  fix: {fix}\n  contract: {self.contract}")

    def short(self) -> str:
        """The problem on one line, for the verifier's `setup` line."""
        at = f" {self.where}" if self.where else ""
        fix = self.fix.rstrip().replace("\n", " ")
        return f"[{self.code}] {self.source}: {self.file}{at}: {self.problem}; fix: {fix} ({self.contract})"

    def as_dict(self) -> dict:
        return {**asdict(self), "contract": self.contract}


@dataclass(frozen=True)
class Note:
    source: str
    text: str
    section: str = "Source reading"

    def line(self) -> str:
        return f"note: {self.source}: {self.text} ({CONTRACT} > '{self.section}')"

    def as_dict(self) -> dict:
        return {**asdict(self), "contract": f"{CONTRACT} > '{self.section}'"}
