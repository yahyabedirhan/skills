#!/usr/bin/env python3
"""Leave a Claude Code cloud session the steps to set itself up from its sources.

A cloud environment's setup script runs as root before Claude Code starts, on whatever repo the session is on.
At that point only public repos can be cloned: a private repo is reachable only after the agent attaches it with `add_repo`.
So this script does not set anything up. It writes four files that let the agent do it, as references/claude-code/cloud.md > 'Bootstrap' describes:

1. `~/.config/agents/sources.toml`: the source list, from its arguments: each `<source-repo>` in the order given, then `<setup-repo>` last.
   Each source is named after its repo, lowercased with any other character than a letter, digit or `-` made `-`, and cloned at `/home/user/<repo>`.
   These arguments are the session's only record of which sources it reads and where each clone is: every later script reads the list and never searches.
2. `~/.claude/CLAUDE.md`: before any other work, attach and clone each other source, attach the setup repo, clone it, run its setup command, and attach any repo that command reports it can't reach.
3. `~/.claude/settings.json`: an allow rule for exactly that setup command, so auto mode doesn't refuse it. Every other key is kept.
4. `~/.config/agents/machine.json`: `"target": "remote"`, since a cloud session is never the machine the user sits at.
   Every other key, such as the `groups` answers, is kept. A topic or install entry with `"target": ["local"]` then stays off the session.

Usage, from the environment's setup script field:

    curl -fsSL https://raw.githubusercontent.com/<owner>/<skills-repo>/main/skills/set-up-machine/scripts/cloud_bootstrap.py | python3 - <setup-repo> <setup-command> [<source-repo> ...]

`<setup-repo>` is `<owner>/<repo>`: the source that holds the cloud setup command.
`<setup-command>` is a script path inside that repo; it runs as `bash <clone>/<setup-command> <clone>`.
Each `<source-repo>`, also `<owner>/<repo>`, is another source in the source list: the session attaches and clones each first, in the order given.
Each clone is `/home/user/<repo>`, where a cloud session keeps its repos.
A source the session can't attach or clone is a gap the agent names in its report; the setup goes on without it, and `verify.py` reports the missing clone.

It is safe to run again: it writes the same source list, instructions and target each time, replacing any list already there, and prints what it wrote. It always exits 0, printing the usage on bad arguments:
a setup script that exits non-zero stops the session from starting, and a session without these files still starts, only without the setup.
Standard library only.
"""
import json
import re
import sys
from pathlib import Path

REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")


def source_name(repository: str) -> str:
    """The source list name for a repo: its own name, lowercased, each run of other characters made `-`."""
    return re.sub(r"[^a-z0-9-]+", "-", repository.split("/")[1].lower()).strip("-")


args = sys.argv[1:]
repos = [args[0]] + args[2:] if len(args) >= 2 else []
# Each repo must give a distinct, non-empty source name, since the list refuses a name twice.
if len(args) < 2 or not REPO.fullmatch(args[0]) or args[1].startswith("/") or ".." in args[1].split("/") \
        or not all(REPO.fullmatch(r) for r in args[2:]) or len(set(repos)) != len(repos) \
        or not all(source_name(r) for r in repos) or len({source_name(r) for r in repos}) != len(repos):
    print("usage: cloud_bootstrap.py <owner>/<repo> <setup-command path inside the repo> [<owner>/<source-repo> ...]; "
          "nothing written")
    sys.exit(0)
repo, command, others = args[0], args[1], args[2:]
clone = f"/home/user/{repo.split('/')[1]}"
run = f"bash {clone}/{command} {clone}"
claude = Path.home() / ".claude"
claude.mkdir(parents=True, exist_ok=True)

# The source list, in the format set-up-machine reads (references/setup-source.md > 'Source list'): the other
# sources in the order given, then the setup repo, which a cloud session runs on. A name is the repo's own name in
# the list's name format; two repos whose names would be the same are refused above with the usage.
# The values are checked against REPO above, so json.dumps writes each as a valid TOML string.
entries = []
for source in others + [repo]:
    entries.append(f"[[source]]\nname = {json.dumps(source_name(source))}\nrepository = {json.dumps(source)}\n"
                   f"clone = {json.dumps('/home/user/' + source.split('/')[1])}\n")
agents = Path.home() / ".config" / "agents"
agents.mkdir(parents=True, exist_ok=True)
(agents / "sources.toml").write_text("# Written by the set-up-machine skill's cloud_bootstrap.py, from the cloud "
                                     "environment's setup script.\nversion = 1\n\n" + "\n".join(entries))
print(f"wrote {agents / 'sources.toml'}: {', '.join(others + [repo])}")

# The instruction. The setup command later replaces this file with the full instructions, so it holds only the bootstrap.
# A repo the command can't reach, such as a private skill source, is attached by name from its log, so this file never lists one.
# The other sources are the exception: the setup reads them with the setup repo, so each is attached first, by name.
steps = [f"Call `add_repo` for `{other}` with read access, and clone it to `/home/user/{other.split('/')[1]}` unless it "
         "is already there. If it can't be attached or cloned, go on, and name it as a gap in your report."
         for other in others]
steps += [
    f"Call `add_repo` for `{repo}` with read access, and clone it to `{clone}` unless it is already there.",
    f"Run `{run}`.",
    "If its output or log names a repo it has no access to, call `add_repo` for that repo with read access, "
    f"and run step {len(steps) + 2} again, once.",
    "Read `~/.claude/CLAUDE.md` and the files in `~/.claude/rules/` again, and follow them.",
]
sources = ", ".join(f"`{r}`" for r in others + [repo])
(claude / "CLAUDE.md").write_text(f"""# Cloud bootstrap

Written by the set-up-machine skill's cloud_bootstrap.py, from the cloud environment's setup script.

Before any other work, set up this session from {sources}:

""" + "".join(f"{i}. {step}\n" for i, step in enumerate(steps, 1)))
print(f"wrote {claude / 'CLAUDE.md'}")

# This machine's target, merged into a machine.json the image may already have: only `target` is set.
# No script can tell a local machine from a remote one, so set-up-machine reads the target from this file;
# a cloud session is always remote, so the bootstrap records it and the agent never has to ask.
# A malformed file is left as it is, and set-up-machine's verifier then reports it.
machine = agents / "machine.json"
try:
    recorded = json.loads(machine.read_text()) if machine.is_file() else {}
except ValueError:
    recorded = None
if isinstance(recorded, dict):
    recorded["target"] = "remote"
    machine.write_text(json.dumps(recorded, indent=2) + "\n")
    print(f"wrote {machine}: target remote")
else:
    print(f"{machine} isn't a JSON object, so no target was written; set-up-machine's verifier reports the file")

# The allow rule, merged into the settings the image may already have: only this one entry is added.
path = claude / "settings.json"
try:
    settings = json.loads(path.read_text()) if path.is_file() else {}
except ValueError:
    print(f"{path} isn't valid JSON, so no allow rule was written; auto mode may refuse the setup command")
    sys.exit(0)
allow = settings.setdefault("permissions", {}).setdefault("allow", [])
rule = f"Bash({run})"
if rule not in allow:
    allow.append(rule)
path.write_text(json.dumps(settings, indent=2) + "\n")
print(f"wrote {path}: allows `{run}`")
