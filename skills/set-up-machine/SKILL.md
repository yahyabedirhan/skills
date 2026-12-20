---
name: set-up-machine
description: Set up or audit a machine's coding-agent harnesses from one rule table and the user's setup sources - the shared global instructions every harness reads, the global rules each one enforces as deny, ask or allow-and-report, the pre-tool hook, memory kept off, each harness's declared config such as its default model, the plugins each harness gets, and the skills and tools those sources list to install. Use for a new machine or VPS, to audit this machine's agent setup, or when another skill says to check the machine.
---

# Set up machine

Set up every selected harness and environment from its sources, as [Harnesses](#harnesses) lists them. Install or update each selected tool to the latest available version. Running the skill again is the **audit**: check configuration and freshness, then propose any required updates.

## Sources

- **Rule table**, [`rules.json`](rules.json).
- **Shared file's fixed parts and roles**, [`global-instructions.toml`](global-instructions.toml).
- **Setup sources**, listed in order in the **source list**, `~/.config/agents/sources.toml`, which names each source's `name`, `repository`, `clone` and optional `instructions`. There may be any number of sources, or none. [references/setup-source.md](references/setup-source.md) is the contract.
  - A source with a `setup/` folder speaks for itself: only `setup/` and the files it points at are read.
  - A source without one is read by the agent as a whole, and what it takes is recorded in the source's **machine record**, `~/.config/agents/sources/<name>/setup/`.

  The **default pattern** is the `setup/` folder. Each file is optional, and the sources combine in list order:
  - `setup/instructions.toml`: which tool fills each role, and the topics of the working agreement, the glossaries and the personal workflow;
  - `setup/permissions.json`: the **personal permissions**, rows each harness carries beside the rule table's;
  - `setup/installs.json`: the skills, plugins and commands every machine gets, and the groups they belong to, some of them optional;
  - `setup/harnesses.json`: where each harness's instructions and declared config are. Every harness can have a declared config, such as its default model;
  - `setup/releasing.md`: shared release rules, which `/set-up-project` reads.

## Outputs

- **Shared global instructions file**, `~/.config/agents/AGENTS.md`, which every harness reads: the output of `scripts/compose.py instructions`, built from `global-instructions.toml` and `setup/instructions.toml`.
- **Harness instructions**, for a harness whose `instructions` file `setup/harnesses.json` names: Grok Build's `~/.grok/rules/harness-instructions.md` and `~/.cursor/rules/harness-instructions.mdc`, and Claude Code's `~/.claude/rules/harness-instructions.md`, as `references/setup-source.md` > 'Harness instructions file' describes.
- Each harness's permission entries, from the rule table and the personal permissions.
- The **pre-tool hook**, `scripts/pre_tool_hook.py`, run before every tool call.
- The **source list**, when it is missing, and each **machine record** the agent proposes.
- **This machine's answers**, `~/.config/agents/machine.json`: its optional install groups, and its `target`, `local` or `remote`, as `references/setup-source.md` > `setup/installs.json` describes.
- Each harness's **declared config**, from the `config` file `setup/harnesses.json` names for it: only the keys that file sets are merged into the harness's own config file, as `references/setup-source.md` > 'Declared config' describes, and every other key stays the user's.
- The skills and commands `setup/installs.json` lists for this machine, and its **plugins** in each harness it names: the plugins setup area, a plugin bundle or a standalone MCP server per entry.
- Memory off in every harness.

## Rules for every run

- Reproduce installation choices, configuration and steps, not a snapshot of software versions. Use the latest stable release, or the latest default branch for repository-distributed code. Apply this to harnesses, skills, plugins, packages and command-line tools.
- Record installed versions and source commits as audit evidence, not future installation targets. Keep historical citations and dependency lockfiles separate from machine setup choices.
- Check the current upstream source before calling an installation up to date. A matching declaration or an existing executable proves presence only. Report unavailable freshness checks as `gap`.
- Keep every entry the rule table didn't produce, as it is: it's the user's.
- Harness formats change: check the docs a harness reference links before writing. Where they differ, follow the docs and name the difference in your report.

## Parameters

- `<skills-repo>`: the user's own skills repo on GitHub, as `owner/repo`. Installed only when no source has a `setup/installs.json`.
- `<name>-repo` and `path-to-<name>-repo`: each source's repository and clone, from the source list.
- `<session-host>`: where agent sessions run, such as `herdr`. The live check starts a session of each harness there.

## Steps

1. **Inspect.**
   - **Harnesses and tools:** find each selected one, compare its installed version with the latest source, and read its current documentation. Preserve its installation channel.
   - **Harness references:** read each one, then the non-secret configuration fields it needs. Leave credentials, authentication stores and runtime state unread. Inspect each harness's optional `config` as its reference directs.
   - **Source reading:** read the shared file and the source list, then `references/setup-source.md`, and read each source in list order, as its 'Source reading' says:
     - follow each source's `instructions` in the source list first;
     - for a source with a `setup/` folder, read only `setup/` and the files `setup/harnesses.json` points at, never the rest of the repository;
     - for a source without one, read it as a whole, decide what fits the default pattern, and propose it as the source's machine record in the diff;
     - when a source's `instructions` change what the scripts would read from the default pattern, record that in the machine record too;
     - follow the owner's rules on each source's purpose; a line that doesn't fit is a note in the report.
   - **The composed shared file:** run `python3 <skill-folder>/scripts/compose.py instructions`. Its output is what the shared file must hold; don't build the file by hand. `compose.py installs` prints the combined install list the same way.
   - **When a script reports an error:** fix the file in the source with the error's fix and contract section, and run the script again. Ask the user only for a judgement: which source owns a role or a topic, or what to take from a source not in the default pattern. For a source the user doesn't own, put the fix in its machine record. Leave the shared file out of the diff until it renders.
   - **Codex and Pi:** use one resolved Codex config home, and one resolved Pi agent folder, throughout setup and verification.
   - **When `setup/installs.json` has an optional group with no `default` that this machine hasn't answered:** ask the user once per group, with its summary and entries, and record the answer in `~/.config/agents/machine.json` through the diff.
   - **When a topic or an install entry names a `target` and `machine.json` records none:** ask the user once whether this machine is `local`, the one they sit at, or `remote`, and record it in `machine.json` through the diff. On a cloud session, record `remote` without asking.
   - **When the source list is missing and `~/.config/agents/source.md` exists:** the scripts report `old-source-md`, with the source list to write as the fix. Propose that file as one `added` line, and remove the old pointer in the same diff.
   - **When there is no source list:** ask the user once which sources this machine reads, in order, or none. The diff writes the list, with no source for none, so the next run doesn't ask.
   - **When the source list names no source:** set up the machine without one; the shared file's personal parts are then their own source. Say in the report that `/maintain-environment` can create a source.
   - **When the machine is remote or headless, such as a VPS:** read `references/remote-machine.md` first.
   - **When the harness is Grok Bot:** its instructions go into memory, not files. Follow `references/grok-bot/desktop.md` > 'Instructions' for apply, reconcile and audit.
   - **When the session is a Claude Duet thread:** the app's own tools are in your tool list. Follow `references/claude-duet/cloud.md` > 'Setup', which writes its marker first, and read each file you write, since none loads during the thread.
   - **When trying a change without touching the real machine:** run the steps against a copy of the home folder in the project's `.scratch/`, and check it with `verify.py --home <copy>`. Start no harness there, since it would read the real login.
2. **Propose one diff** that brings each harness in line with the rule table, the shared file's shape and personal parts, the source list and machine records, memory off, the hook wired, each harness's declared config, and the installs: every skill and command `setup/installs.json` lists for this machine, each selected installation up to date. Include harness upgrades and plugin updates, not only missing installs. Give every harness found its own section, listing each gap its reference names and the hook's blind spots. For the shared file, the diff is the unified diff between the file and `compose.py instructions`. A line only the shared file holds, such as a hand edit, is proposed as a topic in a `setup/instructions.toml` in the same diff, as `references/global-instructions.md` > 'Shared file composition' says. Read `references/global-instructions.md` whenever a global instructions file is in the diff.

   Work out what each harness should hold, from `rules.json`, the personal permissions, the shared file's shape and the harness's reference, and compare it with what the machine holds. Write the whole diff: per harness and file, the exact entries or a unified diff, each line marked:

   - `added`; `tightened`, a stricter entry added where it wins; `removed`; `updated`, an installed harness, skill, plugin or tool behind its latest source;
   - `present`; `wired` for the hook; `found` for the MCP tools a row matched;
   - `stricter`: the machine is stricter than the table, kept; `extra`: neither the table's nor a personal permission's, kept; `ignored`: an installed skill `setup/installs.json` leaves out on purpose, kept, never installed or removed; `gap`: what the harness can't express; `none`: no such feature;
   - `personal` beside the mark of every entry a personal permission produced, such as `added, personal` or `present, personal`, so the user can tell those entries from the table's and never reads them as `extra`;
   - `n/a`, not applicable, for a personal permission whose tool this harness lacks, with why: nothing is written for it there.

   Use `removed` only for memory files, a harness's own global file whose every line is already in the shared file (it becomes a link), and this skill's own wiring that points at an old script. An entry a dropped row, the table's or a personal one, left behind is `extra`, for the user to remove.
   - **When a source has `setup/installs.json`:** the diff holds a line per entry that applies to this machine, and an `n/a` line, with why, per entry that doesn't. The files together are the whole list: install nothing they leave out. `references/setup-source.md` gives the format, the checks and the commands.
   - **Without the file, with a `<skills-repo>` value:** the diff installs that repo's skills globally: `npx --yes skills add <owner>/<repo> -g -a codex -a claude-code -y`, leaving out `-a claude-code` when `~/.claude/skills` is a link to `~/.agents/skills`. Compare the installed skill hashes with the source's latest default branch, as `references/setup-source.md` > 'Install checks' describes. Presence in the lock file alone does not prove freshness. With no value, it's a `none` line.
3. **Ask once** for one approval of the whole diff. A change after that needs a new approval.
   - **When the diff holds only `added` and `updated` installs from `setup/installs.json`, and declared models:** write it without asking, since the user approved that list by writing it, and a declared model is the user's default.
4. **Back up** every file the diff changes or removes. Before writing any file, copy each one into `~/.config/agents/backups/<UTC time as YYYYmmddTHHMMSSZ>/`, at its path relative to the home folder, such as `.claude/settings.json`. Copy a symlink as a link.
5. **Write** exactly the approved diff. Write the shared file as the output of `compose.py instructions`, as it is. Run any install command first, such as a skill the diff installs. If one fails, stop subsequent writes and report what changed before the failure. Check configuration and guardrail compatibility after upgrades; report failures rather than making an old snapshot the desired state. In JSON and TOML files, change only the keys the diff names and keep the rest. Write through a symlink to its target.
6. **Verify** with `python3 <skill-folder>/scripts/verify.py`, where `<skill-folder>` is this skill's installed folder. It needs Python 3.11+, for `tomllib`, and the standard library only, and it writes nothing; an older Python gets one line that says so. The run passes when [Verification](#verification) holds. Then inspect again until the diff changes nothing: no pending `added`, `updated`, `tightened` or `removed` line. Report the backup folder, what's wired, the gaps, and the stricter and extra entries.

   The verifier checks persisted configuration, not upstream releases. Complete the freshness checks from Inspect before you report that every installation is the latest.

7. **Live check** each harness, as [references/live-check.md](references/live-check.md) says. Start a real session of each harness in `<session-host>`, with its default model, give each the same probe in a throwaway folder, and read the disk and the screen. The verifier proves the files; the live check proves each harness acts on them. Fix each `FAIL` through steps 2 to 6, then check that harness again. The run is done when the verifier and the live check both pass.
   - **When `<session-host>` can't start a session of a harness:** name that harness's live check as a `gap`.

## Verification

Two global lines, then one table, then one detail line per `FAIL` and `gap` cell:

```text
setup  ok    shared (<owner>/<shared-repo>) + private (<owner>/<private-repo>): the shared file matches compose.py instructions
rules  ok    38 rows and 2 personal permissions, 197 samples

harness               instructions  guardrails    sandbox       plugins       skills        config
Claude Code / cli     ok            ok            n/a           ok            ok            ok
Grok Build / desktop  FAIL          ok            n/a           ok            ok            n/a

FAIL  Grok Build / desktop instructions: ~/.cursor/rules/global-instructions.mdc is stale; generate it again
```

- **`setup`:** the source list and every default-pattern file of each source and record are readable and combine with no error, and the shared file equals the output of `compose.py instructions`, checked through the same function. It names every source it read, and each note. `n/a` when the source list names none. `gap` when an optional install group has no answer on this machine yet, or when a topic or install entry names a `target` and `machine.json` records none. The shared file is per machine: a topic's `os` and `target` decide whether this machine gets it. It checks structured data and drift only, never what a source holds or its purpose.
- **`rules`:** every sample of every rule-table row and personal permission gets its row's answer from the hook.
- **A row per harness present.** Each cell is `ok`, `FAIL`, `gap` when the harness can't do it or the check can't see it, or `n/a` when the area doesn't apply. The columns:
  - `instructions`: the harness reads the shared file, its own instructions from `setup/harnesses.json` when named, and memory is off;
  - `guardrails`: the hook is wired to an installed script, and each personal permission has its native entry where the harness has native rules;
  - `sandbox`: the harness's sandbox and approval settings: the Grok Build CLI's permission mode and sandbox profile, and the sandbox and approval keys of the declared Codex config;
  - `plugins`: each `setup/installs.json` plugin for this harness is installed and enabled;
  - `skills`: each skill `setup/installs.json` lists is in a folder this harness reads skills from;
  - `config`: each key the harness's declared config sets has the same value in the harness's config file; `n/a` without a declared config. It isn't a setup area: a default model is none of the five.

The run passes when no line or cell is `FAIL`; the verifier then exits 0. Report each `gap` line. Each harness reference's 'Verification' section says what its row checks.

## Rule table

`rules.json` holds each global rule once, by meaning, not in any harness's form. Each field of a row, each `match` kind, and the spellings are in [references/rule-table.md](references/rule-table.md). Each harness reference turns a row into that harness's entries. The hook and `verify.py` read the same rows through `scripts/setupmachine/rules.py`, which refuses a malformed row. Each source's `setup/permissions.json` holds personal permissions in the same format, which every harness, the hook and `verify.py` take beside the table's, as the section `references/setup-source.md` > `setup/permissions.json` describes.

## Pre-tool hook

`scripts/pre_tool_hook.py` is the hook every harness runs before each tool call. It needs Python 3.9+ and the standard library only. It reads `rules.json`, and the personal permissions through the source list, and checks the call:

- **deny** rows: it reads a command the way the shell runs it, and checks file tools, redirects and MCP tools too. It refuses the call, naming each refused part with its rule's reason and instruction.
- **allow-and-report** rows: it writes one JSON line per call to `<report-folder>/<date>.jsonl`, readable by the user alone; the harness's permissions decide.
- **ask** rows: the harness's native ask entries do the asking. A row with `approver: "user"` is refused instead where the call shows that no one will ask the user: Claude Code in `auto`, `dontAsk` or `bypassPermissions` mode, Codex with approval policy `never`, Grok Build's CLI in `always-approve` mode, every call under Grok Build's desktop app and cloud agents and opencode, and every call a Claude Duet agent checks by hand, which can't promise a prompt, as their references explain. Grok Build's desktop app and cloud agents have no ask list at all, so there the hook refuses every ask row, `approver` or not. Pi has no ask list either, but its extension can ask: with a UI, the hook names the ask rows and the extension asks the user in Pi's dialog; without one, the hook refuses every ask row, as `references/pi/cli.md` > 'Hook wiring' describes.
- **allow** rows: it says nothing; the harness's native allow entries let the call run without a prompt.

A malformed personal file leaves the table's rows in force: the hook skips the personal permissions and `verify.py` reports the file. So does a Python older than 3.11 when a source list exists, since the list is TOML.

### Wiring

Each harness reference shows its wiring with `<script>` in place of the script's path. Replace it with the absolute path of `scripts/pre_tool_hook.py` in the installed skill, under `~/.agents/skills` or `~/.claude/skills`, never in a checkout or worktree, which can be deleted. If there is no installed copy, name the gap. `verify.py` fails wiring whose script is elsewhere.

The wiring names the harness with `--harness <id>`, and, where a harness's environments send different payloads, the environment with `--env <env>`: the hook then reads and answers in that environment's format.
Grok Build needs it: its CLI sends Grok's payload, and its desktop app and cloud agents send Cursor's, as `references/grok-build/index.md` > 'Guardrails' describes.
Without `--env`, the hook takes the harness's first environment, as `scripts/setupmachine/harnesses/__init__.py` lists them.
The old id `cursor` is an alias: `--harness cursor` reads as `--harness grok-build --env desktop`, so old wiring keeps working until it is rewritten.

The wiring fails open, written as `[ -f <script> ] && … || true` or in the form a harness reference gives: if the script is gone, each call goes on under the native entries. Without it, `python3` would exit 2 on the missing script, which blocks every call. Pi is the exception: it has no native entries underneath, so its extension fails closed and refuses each call the hook can't check, as `references/pi/cli.md` > 'Hook wiring' describes.

`<report-folder>` is `~/.local/state/agents/reports`, or `report_dir` in `~/.config/agents/hook.json`.

### Limitations

Name these once in every audit:

- a command inside a script file or another interpreter (`python -c`);
- a command built from variables (`$cmd -rf x`);
- an alias or function defined elsewhere;
- an abbreviated long option (`--recur`);
- a force push by refspec (`git push origin +main`);
- a glob the shell expands (`cat .env*`);
- an automatic reviewer, such as Codex's `auto_review`, answering an `approver: "user"` row, since the call's payload doesn't show the reviewer;
- each row's own `gap`.

## Harnesses

The one list of the harnesses and environments this skill sets up. The id is what `setup/harnesses.json`, `installs.json`, `verify.py --harness` and the hook's `--harness` take; an environment is what `--env` and `environments` in `setup/harnesses.json` take. Which of them a person uses is the sources'.

| Harness (id) | Environments | Reference |
|---|---|---|
| Claude Code (`claude-code`) | `cli`, `desktop`, `cloud` | [claude-code/index.md](references/claude-code/index.md) for what the CLI and the desktop app share, then [cli.md](references/claude-code/cli.md), [desktop.md](references/claude-code/desktop.md), [cloud.md](references/claude-code/cloud.md) |
| Codex (`codex`) | `cli`, `desktop` | [codex/index.md](references/codex/index.md) for shared setup, then [cli.md](references/codex/cli.md) or [desktop.md](references/codex/desktop.md) |
| Grok Build (`grok-build`), formerly Cursor | `cli`, `desktop`, `cloud` | [grok-build/index.md](references/grok-build/index.md) for what the environments share, then [cli.md](references/grok-build/cli.md), [desktop.md](references/grok-build/desktop.md), [cloud.md](references/grok-build/cloud.md) |
| Grok Bot (`grok-bot`) | `desktop` | [grok-bot/desktop.md](references/grok-bot/desktop.md): instructions live in memory; permissions, connectors, secrets and routines live in the app |
| Claude Duet (`claude-duet`) | `cloud` | [claude-duet/cloud.md](references/claude-duet/cloud.md): each thread is a Claude Code session the app starts; no hook runs, and the agent reads the files it writes |
| opencode (`opencode`) | `cli` | [opencode/cli.md](references/opencode/cli.md) |
| Pi (`pi`) | `cli` | [pi/cli.md](references/pi/cli.md): the hook's extension is its only enforcement |

A harness with environments has `references/<harness>/<env>.md` and `scripts/setupmachine/harnesses/<harness>/<env>.py`. One without has `references/<harness>.md` and one module. To add a harness or an environment, add its row here, as `docs/design/set-up-machine.md` > 'Extensibility' describes.

## References

- [references/global-instructions.md](references/global-instructions.md): the shared file's shape, its composition by `compose.py`, the roles in `global-instructions.toml`, the working agreement and glossaries, what counts as personal workflow, moving a harness's own file, and why memory stays off.
- [references/rule-table.md](references/rule-table.md): a row's fields, its `match` kinds, the spellings a harness needs, and how personal permissions become harness entries.
- [references/setup-source.md](references/setup-source.md): the setup source contract: the source list, source reading and machine records, the default pattern and how sources combine, source purpose, examples, and the error codes the scripts report.
- [references/live-check.md](references/live-check.md): starting a real session of each harness, the probe, and reading what it did.
- [references/remote-machine.md](references/remote-machine.md): running agents on any remote or headless machine: signing in without a browser, per-machine settings, keeping sessions alive, and containing a misled agent.
  - [references/new-remote-machine.md](references/new-remote-machine.md): for a brand-new machine, first: the base it needs, done with the user as root, from key access, the dedicated user, keys-only SSH, the firewall, updates, swap and the docker group to the session host's integration, git credentials, `PATH` over SSH and a headless browser.
- One reference per harness environment, read for each one found: the [Harnesses](#harnesses) table lists them. Each page has the same headings: Presence detection, Instructions, Guardrails, Sandbox, Plugins, Skills, Config, Hook wiring, Limitations, Verification, and leaves out what its harness's `index.md` already covers. A page whose facts were checked against a version or a test ends with Notes, which records that history so the sections above it state only current facts.
## Scripts

- [scripts/pre_tool_hook.py](scripts/pre_tool_hook.py): the pre-tool hook every harness calls before each tool call.
- [scripts/cloud_bootstrap.py](scripts/cloud_bootstrap.py): run from a Claude Code cloud environment's setup script; it leaves the agent the steps to set the session up from its sources, as `references/claude-code/cloud.md` > 'Bootstrap' describes.
- [scripts/compose.py](scripts/compose.py): prints what the sources compose, and writes nothing.
  - `instructions [--home <folder>] [--source <name>=<clone> ...] [--json]`: the complete shared file.
  - `installs` with the same options: every `setup/installs.json` combined, as JSON.
  - Notes on stderr. On an error, each one on stderr with its code, source, file, place, detail, expected value, fix and contract section, and exit 1; `--json` gives the same fields. Python 3.11+.
- [scripts/verify.py](scripts/verify.py): the check above. It writes nothing.
  - `--home <folder>`: checks a copy of a home folder, where a harness is detected by its folder only, not by a CLI on `PATH`.
  - `--grok-bot-rules`: prints the rule table and personal permissions as Grok Bot's Auto-review rules, as `references/grok-bot/desktop.md` > 'Guardrails' describes.
  - `--harness <harness> [--env <env>]`: keeps one harness's rows, or one environment's, such as `--harness grok-build --env cloud`.
  - `--codex-trust-hash '<command>'`: prints the `trusted_hash` Codex needs for a hook command, as `references/codex/index.md` > 'Hook wiring' describes.
- `scripts/setupmachine/`: the modules the scripts use. `sources.py` reads the source list and every source's and record's default-pattern files, and combines them. `instructions.py` loads `setup/instructions.toml` and composes the shared file. `errors.py` holds the error and the note every script reports. `harnesses/__init__.py` lists every environment in `ALL`. A harness is a package, `harnesses/<harness>/`, with one module per environment and the shared code in its `__init__.py`.
- [references/opencode/opencode-plugin.js](references/opencode/opencode-plugin.js): the opencode plugin that calls the hook.
- [references/pi/pi-extension.ts](references/pi/pi-extension.ts): the Pi extension that calls the hook and asks the user for ask rows.
