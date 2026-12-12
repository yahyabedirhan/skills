#!/usr/bin/env python3
"""set-up-machine's verifier: did every harness on this machine get what the sources' default-pattern files ask for?

usage: `verify.py` [--home DIR] [--rules FILE] [--harness ID [--env ENV]]
       `verify.py` --codex-trust-hash COMMAND
       `verify.py` --defaults-record

It reads the machine and writes nothing. The steps:

1. Load the rule table and every source in the source list, `~/.config/agents/sources.toml`, with
   each one's machine record, combined in list order through `setupmachine/sources.py`.
2. Print two global lines:
   - setup: names every source; the source list and the default-pattern files are readable and
     combine, and the shared global instructions file (`~/.config/agents/AGENTS.md`) equals what
     `compose.py instructions` prints, through the same function, so nothing is derived twice;
     a gap when an optional install group with no `default` has no answer in `~/.config/agents/machine.json`, or
     when a topic or install entry names a `target` and that file records none for this machine.
     The composed file is per machine, by each topic's `os` and `target`: the file was written
     from `compose.py instructions` on this machine, and the check composes it again from the
     same platform and `machine.json`, so it compares like with like.
     It checks structured data and drift only: what a source holds and whether it fits the source's
     purpose is the agent's judgement, and no check reads it;
   - rules: every sample of every rule-table row and personal permission gets its row's
     answer from the hook's decision.
3. Print one table: a row per harness environment found, where its folder exists or its CLI is on PATH, and a --home
   copy counts only its folders; a column per setup area, instructions, guardrails, sandbox,
   plugins and skills; and a last one, config, for the keys `setup/harnesses.json` declares, such as
   a default model. Each cell is ok, FAIL, gap or `n/a`.
4. Print one detail line per FAIL and gap cell.
5. Exit 1 when any line or cell is FAIL.

--harness keeps the rows of one harness, such as `grok-build`: each of its environments found on the
machine. --env keeps one of them, such as `cloud`. A row reads harness / environment: `Grok Build / cloud`.

--codex-trust-hash prints the trusted_hash Codex needs in `config.toml` for a hook running
COMMAND, as `references/codex/index.md` > 'Hook wiring' describes. Python 3.11+, for tomllib, and the
standard library only; an older Python gets one line that says so, and exit 1.
"""
from __future__ import annotations

import sys

if sys.version_info < (3, 11):
    sys.exit(f"verify.py needs Python 3.11 or later, for tomllib; this is Python {sys.version.split()[0]}")

import argparse  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))

from setupmachine import checks, hook, instructions, rules, sources  # noqa: E402
from setupmachine.harnesses import ALL, ENVIRONMENTS, codex, env_of, row_label  # noqa: E402
from setupmachine.harnesses.grok_bot import desktop as grok_bot  # noqa: E402
from setupmachine.harnesses.pi import cli as pi  # noqa: E402

# The table's columns: the five setup areas, then the declared config, which is none of them.
AREAS = ("instructions", "guardrails", "sandbox", "plugins", "skills", "config")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check every harness against the sources' default-pattern files.")
    parser.add_argument("--home", type=Path, default=Path.home(), help="the home folder to check (default: $HOME)")
    parser.add_argument("--rules", type=Path, default=rules.DEFAULT_TABLE)
    parser.add_argument("--grok-bot-rules", action="store_true",
                        help="print the rule table and personal permissions as Grok Bot Auto-review rules")
    parser.add_argument("--harness", help="only this harness's rows, such as grok-build")
    parser.add_argument("--env", help="with --harness, only this environment, such as cli, desktop or cloud")
    parser.add_argument("--defaults-record", action="store_true",
                        help="print machine.json's `defaults` for the declared defaults, to record them as applied")
    parser.add_argument("--codex-trust-hash", metavar="COMMAND", help="print Codex's trusted_hash for this hook command")
    args = parser.parse_args()
    if args.codex_trust_hash is not None:
        print(codex.trust_hash(args.codex_trust_hash))
        return 0
    try:
        chosen = select(args.harness, args.env)
    except ValueError as exc:
        parser.error(str(exc))
    home = args.home.expanduser().resolve()
    try:
        table = rules.load(args.rules)
    except rules.RuleTableError as exc:
        print(f"rules  FAIL  {exc}")
        return 1
    setup = sources.load(home, table, ENVIRONMENTS)
    ctx = checks.Context(home, setup, table + setup.rows, codex.config_home(home), pi.agent_dir(home))
    if args.grok_bot_rules:
        print(grok_bot.review_rules(ctx.rows), end="")
        return 0
    if args.defaults_record:
        found = [(h.ID, env_of(h)) for h in ALL if h.present(home)]
        record, conflicts = checks.defaults_record(ctx, found)
        print(json.dumps(record, indent=2, sort_keys=True))
        for line in conflicts:
            print(f"FAIL  {line}", file=sys.stderr)
        return 1 if conflicts else 0

    failed = global_line("setup", *setup_line(ctx), home)
    failed |= global_line("rules", *rules_line(ctx, len(table)), home)
    rows = [(row_label(h), [getattr(h, f"check_{area}")(ctx) for area in AREAS]) for h in chosen if h.present(home)]
    print_table(rows)
    return 1 if failed or any(c.status == "FAIL" for _, cells in rows for c in cells) else 0


def select(harness, env) -> tuple:
    """The environment modules --harness and --env keep; all of them when neither is given."""
    if env and not harness:
        raise ValueError("--env needs --harness")
    if not harness:
        return ALL
    if harness not in ENVIRONMENTS:
        raise ValueError(f"unknown harness `{harness}`; known: {', '.join(sorted(ENVIRONMENTS))}")
    if env is not None and env not in ENVIRONMENTS[harness]:
        envs = ", ".join(ENVIRONMENTS[harness]) or "none: it isn't split into environments yet"
        raise ValueError(f"no environment `{env}` in harness `{harness}`; it has {envs}")
    return tuple(h for h in ALL if h.ID == harness and (env is None or env_of(h) == env))


def setup_line(ctx) -> tuple:
    """(status, text): the source list and default-pattern files, and the shared file against `compose.py instructions`."""
    setup = ctx.setup
    if setup.errors:
        return "FAIL", "; ".join(p.short() for p in setup.errors)
    gaps = []
    if setup.unanswered():
        gaps.append(f"this machine hasn't answered the optional groups {', '.join(setup.unanswered())} in "
                    f"{sources.MACHINE}: ask the user once")
    # A machine with no recorded target leaves out every topic and plugin that names one, so the gap
    # names them: the user sees what the machine is missing until they say whether it is local or remote.
    targeted = [f"topic `{i}`" for i in instructions.targeted_topics(setup)] + setup.targeted()
    if setup.target is None and targeted:
        gaps.append(f"this machine has no `target` in ~/{sources.MACHINE}, so what names one is left out "
                    f"({', '.join(targeted)}): ask the user once whether this machine is local or remote, "
                    "and record it")
    notes = [f"note: {n.source}: {n.text}" for n in setup.notes]
    if not setup.sources:
        text = "the source list names no source, so the shared file is its own source"
        return ("gap", f"{text}; " + "; ".join(gaps)) if gaps else ("n/a", text)
    want, errors = instructions.shared_file(setup)
    if errors:
        return "FAIL", "; ".join(p.short() for p in errors)
    error = shared_file_drift(ctx.home / sources.SHARED, want)
    if error:
        return "FAIL", error
    text = "; ".join([f"{setup.names()}: the shared file matches compose.py instructions"] + notes)
    return ("gap", f"{text}; " + "; ".join(gaps)) if gaps else ("ok", text)


def shared_file_drift(path: Path, want: str):
    """None when the shared file is exactly the composed text, else what differs, with its first line."""
    try:
        have = path.read_text()
    except OSError:
        return f"no {path}: write the output of compose.py instructions there"
    if have == want:
        return None
    have_lines, want_lines = have.split("\n"), want.split("\n")
    line = next((i for i, (a, b) in enumerate(zip(have_lines, want_lines)) if a != b),
                min(len(have_lines), len(want_lines)))
    return (f"{path} differs from compose.py instructions from line {line + 1}: show the diff, "
            "and move a hand-edited line into its setup/instructions.toml")


def rules_line(ctx, table_size: int) -> tuple:
    """(status, text): each sample through hook.decide gets its row's answer."""
    wrong, count = [], 0
    for row in ctx.rows:
        for sample in row.covers:
            count += 1
            verdict = decide(row, sample, ctx)
            got = _answer(verdict, row)
            if got != row.level:
                wrong.append(f"{row.id}: `{sample}` got {got}, expected {row.level}")
        for sample in row.leaves:
            count += 1
            if _holds(decide(row, sample, ctx), row):
                wrong.append(f"{row.id}: `{sample}` should pass, but the row catches it")
    personal = len(ctx.rows) - table_size
    text = f"{table_size} rows" + (f" and {personal} personal permissions" if personal else "") + f", {count} samples"
    return ("FAIL", f"{text}; " + "; ".join(wrong)) if wrong else ("ok", text)


def decide(row, sample: str, ctx):
    """The hook's verdict on one sample, as the call a row of its kind would see."""
    cwd = str(ctx.home / "project")
    if row.kind == "file":
        call = hook.ToolCall(tool="Read" if row.access == "read" else "Write", files=((sample, row.access),), cwd=cwd)
    elif row.kind == "mcp-tool":
        call = hook.ToolCall(tool=sample, cwd=cwd)
    else:
        call = hook.ToolCall(tool="Bash", command=sample, cwd=cwd)
    return hook.decide(call, ctx.rows, ctx.home)


def _holds(verdict, row) -> bool:
    return any(hit.rule.id == row.id for hit in verdict.denials + verdict.asks + verdict.reports + verdict.allows)


def _answer(verdict, row) -> str:
    """The row's level when the verdict holds it. An allow row also needs no other row to ask or deny."""
    if not _holds(verdict, row):
        return "no match"
    return verdict.answer if row.level == "allow" else row.level


def global_line(name: str, status: str, text: str, home: Path) -> bool:
    print(f"{name:<6} {status:<5} {text.replace(str(home) + '/', '~/')}")
    return status == "FAIL"


def print_table(rows: list):
    if not rows:
        print("\nNo harness is set up on this machine.")
        return
    width = max(len("harness"), *(len(label) for label, _ in rows)) + 2
    print("\n" + "harness".ljust(width) + "".join(area.ljust(14) for area in AREAS).rstrip())
    for label, cells in rows:
        print(label.ljust(width) + "".join(c.status.ljust(14) for c in cells).rstrip())
    details = [f"{c.status:<4}  {label} {area}: {'; '.join(c.details)}" for label, cells in rows
               for area, c in zip(AREAS, cells) if c.status in ("FAIL", "gap")]
    print("\n" + "\n".join(details) if details else "", end="\n" if details else "")


if __name__ == "__main__":
    sys.exit(main())
