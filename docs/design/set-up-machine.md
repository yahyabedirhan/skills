# Design: set-up-machine

This page explains how [`set-up-machine`](../../skills/set-up-machine/SKILL.md) is built, for whoever changes it.
A newcomer needs three facts first:

- The **agent** sets up a machine.
It reads every setup source in the source list, `~/.config/agents/sources.toml`, in order, and one reference per harness, proposes one diff, and writes it.
A source with a `setup/` folder speaks for itself; the agent reads a source without one as a whole, and records what it takes in a machine record.
No script writes a harness file.
Code does the deterministic part: the agent never builds the shared global instructions file by hand, it writes what `compose.py` prints.
- Four scripts exist.
The **composer**, `scripts/compose.py`, prints the complete shared file from the sources' `setup/instructions.toml`, or their combined `installs.json`, and writes nothing, or each problem with a stable code.
The **cloud bootstrap**, `scripts/cloud_bootstrap.py`, leaves a cloud session the steps to set itself up, and sets nothing up itself.
The **hook**, `scripts/pre_tool_hook.py`, runs before every tool call and refuses what the rule table denies.
The **verifier**, `scripts/verify.py`, reads the machine and prints one table: a harness environment on each row, a setup area in each of five columns, and the declared config in a sixth.
- `scripts/setupmachine/harnesses/__init__.py` holds `ALL`, the one list of harness environments.
Everything about one harness sits in `harnesses/<harness>/` and `references/<harness>/`: one module and one page per environment, and the shared code and page beside them.

## Requirements

1. **Apply.** Bring every harness found on the machine in line with the rule table and the combined default-pattern files of the sources and their machine records: the shared global instructions, each harness's own instructions, permissions, the hook, memory off, declared config, plugins, skills and commands. One approval for one diff, a backup, then the write.
2. **Reapply.** A second run on a set-up machine proposes only what changed.
3. **Enforce.** The hook refuses each tool call a deny row matches, in every harness, and names the row's instruction.
4. **Verify.** One run answers "did every harness get what `setup/` asks for?" It exits 1 when any cell is `FAIL`.
5. **Readable.** A person who opens a script reads, at its top, what it is for and the steps it takes.
6. **Error handling.** A missing clone, a malformed default-pattern file, or a combine conflict between sources is a problem with a stable code, the source, the file, the place, the expected value, the fix and the contract section, as `references/setup-source.md` > 'Error codes' lists; `verify.py` prints it as a `FAIL` line. A source with no `setup/` folder is a note, never an error. What a source holds and whether it fits its purpose is never checked by code. The hook fails open when its script is missing, except in Pi, which has no native rules under it.
7. **Out of scope:** writing harness files from a script, pinned versions, unit tests kept in the repo, and checking upstream release versions from the verifier, which the agent does in Inspect.

## Entities and relationships

- **Rule table** (`rules.json`): every global rule once, by meaning, with samples. Personal rows from `setup/permissions.json` join it.
- **Setup source**: anything the skill reads to set up a machine, named in the **source list**, `~/.config/agents/sources.toml`, in order. Any number of sources, or none. `sources.Source` holds one.
- **Machine record**: `~/.config/agents/sources/<name>/setup/`, the default-pattern files the agent recorded for one source on this machine, read in its source's list position; a record's file replaces the source's file of the same name.
- **Default pattern**: the `setup/` files, each optional, and how sources combine, in `skills/set-up-machine/references/setup-source.md` > 'Default pattern'.
- **Instruction topic**: one `[[topic]]` of a `setup/instructions.toml`, with an `id` unique across all sources and records, a `section`, a `title` where the section needs one, its Markdown `text`, and optional `os` and `target` arrays that limit it to some machines. `instructions.Topic` holds it, and `sources.Setup.applies` decides whether this machine gets it.
- **Shared file composition**: the complete shared file, from the fixed parts and roles in `global-instructions.toml`, the topics and roles of every source, and two rows per source from the source list. `instructions.render` builds it; `compose.py` prints it and `verify.py` compares the machine's file with it.
- **Combined setup**: what every source and record asks for together, by the combine rules of 'Default pattern'. `sources.Setup` holds it, with its problems and notes.
- **Problem**: one finding with a stable code; `problems.Problem` holds it, and every script prints it the same way.
- **Harness**: one coding agent, with the environments it runs in; `skills/set-up-machine/SKILL.md` > 'Harnesses' lists them. Each environment knows its own paths, its hook payload, and how to check each setup area.
- **Setup area**: instructions, guardrails, sandbox, plugins, skills. Five of the verifier's six columns.
- **Declared config**: the keys a harness's `config` file in a source sets, such as its default model, merged into the harness's own config file. The verifier's last column, `config`.
- **Hook**: decides one tool call against the rule rows.
- **Verifier**: runs the global checks, then each harness's area checks, and prints the table.

```text
agent ──reads──▶ SKILL.md ──▶ references/<harness>/<env>.md ──▶ writes the environment's files
agent ──reads──▶ sources.toml ──▶ each source's setup/ + its machine record, in list order ──combine──▶ one Setup   (the skill never writes a source)
agent ──runs──▶ compose.py instructions ──▶ instructions.shared_file(Setup) ──▶ the text the agent diffs and writes
harness ──calls──▶ pre_tool_hook.py ──▶ hook.decide ──▶ rules + personal rows
verify.py ──▶ global checks (source list, shared file == instructions.shared_file(Setup), rule samples)
          ──▶ for h in ALL: h.check_<area>() ──▶ table
```

## Class design

```text
skills/set-up-machine/
├── SKILL.md                    # sources, outputs, the steps, verification
├── rules.json                  # the rule table, with samples per row
├── global-instructions.toml    # the shared file's fixed parts, and each role's What it is and When none
├── references/
│   ├── <harness>/              # one folder per harness
│   │   ├── index.md            #   what its environments share, when it has more than one
│   │   └── <env>.md            #   one per environment, same headings: Presence detection, Instructions, Guardrails,
│   │                           #   Sandbox, Plugins, Skills, Config, Hook wiring, Limitations, Verification
│   ├── setup-source.md         # the contract: source list, source reading, default pattern, purpose, examples, error codes
│   ├── global-instructions.md  # the shared file's shape
│   ├── rule-table.md           # a row's fields, match kinds, spellings
│   ├── remote-machine.md, new-remote-machine.md
│   # opencode/opencode-plugin.js, pi/pi-extension.ts: the hook's wiring files for those harnesses
└── scripts/
    ├── cloud_bootstrap.py      # cloud setup script: leaves the agent the bootstrap steps and one allow rule
    ├── pre_tool_hook.py        # entry: payload in → decide → the harness's answer out
    ├── compose.py               # entry: print the shared file or the combined installs; problems to stderr or --json, exit 1
    ├── verify.py               # entry: global checks, the table, the exit code
    └── setupmachine/
        ├── rules.py            # load and validate rows; glob and MCP-name helpers
        ├── commands.py         # read shell text the way the shell runs it
        ├── hook.py             # decide(call, rows) → deny, ask, report or nothing
        ├── sources.py          # the source list, every source's and record's setup/ files, and how they combine
        ├── errors.py           # SourceError and Note: the code, source, file, place, fix and contract section
        ├── instructions.py     # load setup/instructions.toml, refuse duplicates across sources, compose the shared file
        ├── checks.py           # Cell, Context and the helpers every harness check shares
        └── harnesses/
            ├── __init__.py     # ALL: the one list of environments; --harness and --env select from it
            ├── <harness>/
            │   ├── __init__.py # what its environments share, such as the hook payload
            │   └── <env>.py    # one environment: paths, read/write hook payload, check per area
            └── codex/         # shared local checks, cli.py and desktop.py
```

**An environment module** exposes the same names, so a reader learns one and knows them all:

| Name | What it is |
|---|---|
| `ID`, `LABEL` | `"grok-build"`, `"Grok Build"`: the harness, the same for each of its environments; the key in `setup/harnesses.json` and `installs.json`, and the hook's `--harness` |
| `ENV` | `"cloud"`: the environment, what `--env` selects; the row reads `Grok Build / cloud`. Every environment module defines `ENV` |
| `present(home)` | its folder exists, or its CLI is on `PATH` |
| `read(payload)` | the hook payload as one `ToolCall`; the hook takes the module `--env` names, or the harness's first one |
| `write(denials, asks)` | the harness's answer to the hook |
| `check_instructions(ctx)` … `check_skills(ctx)`, `check_config(ctx)` | one `Cell(status, detail)` per column |

- **Statuses:** `ok`; `FAIL`; `gap` when the harness can't do it or the check can't see it; and `n/a` when the area does not apply.
- **Exit code:** only `FAIL` sets exit code 1.
- **Cell:** the worst of its checks: `FAIL`, then `gap`, then `ok`.
- **Declared config:** `checks.declared_problems` compares a declared config with the harness's file for every harness, key by key, each value as a whole.
  - Codex reads both sides as TOML, and the other harnesses as JSON.
  - Codex's declared `sandbox_mode`, `approval_policy` and `approvals_reviewer` are checked in its sandbox column, and its other keys in config, so one wrong value is one `FAIL`.
  - `checks.DEFAULT_KEYS` names the keys that only pick a model and its reasoning effort. `checks.default_problem` checks them against `machine.json` > `defaults`, the hash of each declared value setup applied, so a model the user tries on the machine is no `FAIL`. `verify.py --defaults-record` prints that record.
- **Codex trust hash:** `verify.py --codex-trust-hash COMMAND` prints the hash Codex needs to trust the hook, since `references/codex/index.md` gives it to the user.

## Implementation (traced)

**A new machine:**

```text
agent
  Inspect   read the source list; read each source as Source reading says, proposing a machine record
            for one without setup/; read each references/<h>.md for each harness found;
            ask once per optional install group with no default this machine hasn't answered, and once for its
            target, local or remote, when something names one (machine.json)
  Compose   compose.py instructions; on a problem, fix the source with its fix and rerun; ask only for a judgement
  Diff      the shared file against the composed file; per harness: shared file link or copy, own instructions, rule entries, hook wiring,
            memory off, declared config keys, plugins, skills and commands from installs.json
  Approve   one approval (installs-only diffs need none)
  Back up   ~/.config/agents/backups/<UTC time>/
  Write     exactly the approved diff; the shared file is the composed file, as it is
  Verify    python3 scripts/verify.py
  Live      a real session of each harness in the session host, one probe each,
            then the disk and the screen read (references/live-check.md)
```

**The verifier:**

```text
verify.main
  sources.load(home)                  → source list, every source's and record's files combined, problems and notes
  global lines
    setup    no problem + the shared file equals instructions.shared_file(setup); names the sources and notes
    rules    every rule sample gets its row's answer from hook.decide
  for h in ALL if h.present(home)
    row = [h.check_instructions(ctx), …, h.check_skills(ctx), h.check_config(ctx)]
  print the table, then one line per FAIL and gap cell
  exit 1 if any FAIL
```

**A refused call (the Grok Build desktop app runs `rm -rf x`):**

```text
pre_tool_hook.py --harness grok-build --env desktop
  grok_build.desktop.read(payload)   → ToolCall(tool="Shell", command="rm -rf x")
  hook.decide(call, rows)            → deny: row rm-rf, with its instruction
  grok_build.desktop.write(denials)  → {"permission": "deny", ...}
```

## Decisions

- **One package per harness, one module per environment.** Grok Build runs as a CLI, a desktop app and a cloud agent; each reads different files, so each is graded on its own row. What they share sits once in the package's `__init__.py`. Its environments even send two hook payload formats, so a wiring names its environment with `--env`, and the hook takes that module's `read` and `write`. A harness with one environment is a package too, so a second environment is one new module. An id names a harness only, never an environment: the environment is its own dimension, in `ENV`, in `--env` and in `setup/harnesses.json`'s `environments`.

- **`config` is a verifier column beside the five setup areas, not a sixth setup area.** A default model or reasoning effort is a personal choice, not part of setting a harness up: it is neither instructions, guardrails, sandbox, plugins nor skills. Pi's declared settings do not belong in the sandbox column, and Codex would otherwise allow only sandbox keys, so a declared model would have nowhere to go. Every harness can declare a config, the sandbox column holds sandbox state only, and the last column checks the declared keys, `n/a` without a declared config.

- **One kind of source, combined, not one setup per source.** Any repo can be a source, and a machine reads any number of them in list order. Every source is read the same way: a `setup/` folder speaks for itself, and the agent reads a source without one and records what it takes in a machine record, in the same default pattern. Every check after the load sees one setup. A topic id, a role and a permission id have one owner across all sources and records, so a deny can't be loosened and nothing wins silently; installs are concatenated, and a harness file of one kind comes from the last source that names it. The skill never names a kind of source: each source's purpose is its owner's, in their own instructions.

- **The shared file is composed by code, checked by the same code.** The agent used to rebuild the shared file by hand and the verifier derived it again by slicing Markdown, so the two could disagree. Now `instructions.render` builds the whole file from TOML sources, and both `compose.py` and `verify.py` call it: one derivation, no string matching. The agent keeps the judgement: the diff and its approval, errors the code reports, a hand-edited line to move into a source, a harness's format change, and the live check. A topic id or a role in two sources is an error, never a silent winner.

## Extensibility

| Change | What you touch |
|---|---|
| Add a harness | a row in `skills/set-up-machine/SKILL.md` > 'Harnesses'; `harnesses/<h>/<env>.py` with the names above; one line in `ALL`; `references/<h>/<env>.md` with the same headings |
| Add an environment to a harness | its name in its row of `skills/set-up-machine/SKILL.md` > 'Harnesses'; `harnesses/<h>/<env>.py`, moving shared code into `harnesses/<h>/__init__.py`; one line in `ALL`; `references/<h>/<env>.md`, and `references/<h>/index.md` for what the environments share |
| Add a Codex environment | add its adapter and reference page; keep local shared configuration separate from hosted execution |
| Add a role | one `[[role]]` in `skills/set-up-machine/global-instructions.toml`; the table and the source check read it |
| Add a global rule | one row with samples in `rules.json`; each harness reference already says how a row becomes native entries |
| Add a setup area | the glossary's setup areas first; one `check_<area>` in every harness module; one column |
| Declare a new config key | the `config` file in a source only; the `config` column compares every key it sets |
| Add a setup source | one `[[source]]` in the machine's source list; nothing in the skill |
| Add a default-pattern file | its format and combine rule in `references/setup-source.md` > 'Default pattern'; its error codes in 'Error codes'; `sources.load` |
| A harness changes its file format | its `references/<h>/` and its `harnesses/<h>/` only |

Not now: unit tests in the repo. A maintainer writes throwaway tests in `.scratch/` while changing a script, and the rule samples, run by the verifier, are the check that stays.
