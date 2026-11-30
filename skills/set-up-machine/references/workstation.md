# Workstation repo

What this skill reads from the **setup sources**, and the pointer that names each repository and its clone.
There are two setup sources, and either may be `none`:

- **Dotfiles repo**, `<dotfiles-repo>`: the mechanics of the user's agent setup, what is set up and how tools are driven, with no personal information, preferences, reasons or team conventions. It can be public, and any machine can read it, such as a company machine that uses it alone.
- **Workstation repo**, `<workstation-repo>`: everything personal, usually private.

`/maintain-environment` starts either one: its `references/workstation.md` covers starting a workstation repo and a dotfiles repo, and where a change belongs.
After that, each repository's own `DESIGN.md` says where each thing lives and how to change it.

The setup sources are the source and the machine's files are output: every run rewrites the shared file from `scripts/render.py instructions`, and a personal permission's entries in each harness's settings, from the repositories.

**When the user has no setup source,** set up the machine without one. The personal parts of the shared file are then their own source, and this skill keeps them as they are. Say in the report that `/maintain-environment` can start a dotfiles repo or a workstation repo.

## Pointer

`~/.config/agents/source.md` names `<dotfiles-repo>`, `<path-to-dotfiles-repo>`, `<workstation-repo>` and `<path-to-workstation-repo>` on this machine, in the order this skill reads them.
This skill needs it to find the repositories before it generates anything.
It sits outside every repository, so it stays private by being local.

```markdown
# Setup sources

Where this machine's agent setup comes from, in the order set-up-machine reads them. Written by set-up-machine.

- Dotfiles repository: `<dotfiles-repo>`
- Dotfiles clone: `<path-to-dotfiles-repo>`
- Repository: `<workstation-repo>`
- Clone: `<path-to-workstation-repo>`
```

`- Repository:` and `- Clone:` name the workstation repo, so a pointer written before the dotfiles repo, titled `# Workstation repo`, still reads.
Each clone path starts `~/` or `/`.
A person with no dotfiles repo has `- Dotfiles repository: none` and no `Dotfiles clone:` line; a person with no workstation repo has `- Repository: none` and no `Clone:` line, so the next run doesn't ask again.
The pointer's four values are the Tool column of the `dotfiles-repo`, `path-to-dotfiles-repo`, `workstation-repo` and `path-to-workstation-repo` rows in the shared file, written as the pointer writes them, or `none`.
The same repository can't be both.

- **When the pointer is missing:** ask the user once, in Inspect, for `<dotfiles-repo>` and `<path-to-dotfiles-repo>`, and `<workstation-repo>` and `<path-to-workstation-repo>`, or whether they have none of either. The diff writes the pointer as an `added` line, the same as any other file.
- **When the pointer has no `- Dotfiles repository:` line:** it was written before the dotfiles repo, and the user hasn't been asked. Ask once, in Inspect, and the diff adds both dotfiles lines, `none` too, as an `updated` line. Until then `verify.py` reports it on its `setup` line as a `gap`, and `render.py` leaves the two dotfiles rows out of the shared file.
- **When the pointer records none and the user names a repo:** the diff rewrites the pointer with both values as an `updated` line.
- **When a clone path doesn't exist:** the diff clones the repository there, as an install command run before any file is written. Until then `verify.py` fails the `setup` line, naming the clone.

## Two sources

This skill reads the dotfiles repo's `setup/` first, then the workstation repo's, and merges them into one setup.
Every file is optional in each repository.
The workstation repo may override a public default of the dotfiles repo where a rule below says so, and nowhere else.

| File | How the two merge | A problem |
|---|---|---|
| `setup/instructions.toml` | The roles of both files. In each section, the dotfiles topics in file order, then the workstation topics in file order. | A topic `id` or a role both files have: a `FAIL` naming both files, since neither wins. A pointer role in either file. No file in either repository. |
| `setup/permissions.json` | The rows of both files. A row is never overridden, so a deny can't be loosened silently. | An id both files use, or an id the rule table uses: a `FAIL` naming both files. |
| `setup/installs.json` | `groups`, `skills`, `ignore`, `plugins` and `commands` are each concatenated, the dotfiles entries first, and checked as one file. An entry may name a group the other file defines. | A group name defined twice, a plugin name given twice to one harness, a `commands` name used twice, or an `ignore` name a `skills` entry installs. Each problem names the file each entry came from. |
| `setup/harnesses.json` | Each path resolves inside its own repository's clone. For the same harness, environment and kind, the workstation file wins. | A path out of its own repository, as below. |

`~/.config/agents/machine.json` is one file per machine, for both repositories.

Keep anything personal out of the dotfiles repo: what goes in each is `/maintain-environment`'s `references/workstation.md` > 'Where a change belongs'.

## Repository layout

Both repositories have the same layout.
This skill reads only the `setup/` folder at each repository's root, and the files each `setup/harnesses.json` points at.
The rest of each repository is the user's, as `/maintain-environment`'s `references/workstation.md` describes.
`scripts/setupmachine/workstation.py` is the one module that reads these paths, in both repositories, except `setup/instructions.toml`, which `scripts/setupmachine/instructions.py` reads.
There is no fallback to an older layout: a file outside `setup/` that `setup/harnesses.json` doesn't point at is never read.

### `setup/instructions.toml`

The roles and the instruction topics this skill renders into the shared file, with the person's notes on them as TOML comments:

```toml
version = 1

[roles]
# <reason>
<role> = "<tool>"

[[topic]]
id = "<topic-id>"
section = "workflow"
title = "<topic>"
text = """
- <rule>
"""
```

- **`version`:** required, and `1`.
- **`[roles]`:** one key per role the person fills, named as this skill's `global-instructions.toml` names them. `<tool>` is a tool name or the exact command, as a non-empty string. A role left out of both files is `none` in the shared file. Leave out `dotfiles-repo`, `path-to-dotfiles-repo`, `workstation-repo` and `path-to-workstation-repo`: the pointer fills them, and a key for one is an error. In the dotfiles repo, a role is a public default with no reason, since a reason is personal.
- **`[[topic]]`:** one piece of the shared file, in file order. Each has these keys and no other:
  - `id`: a name for the topic, unique across both repositories, such as `git-commits`. It lets a topic move between the two files whole, and lets an error name it.
  - `section`: `agreement` for the Working agreement, `glossary` for the Glossary, `tool-glossary` for a tool glossary after the Environment defaults table, or `workflow` for the Personal workflow.
  - `title`: required for `tool-glossary` and `workflow`, where the topic renders as `### <title>`, such as `Herdr glossary` or `Git and delivery`; absent for `agreement` and `glossary`, whose topics are joined by a blank line under their section.
  - `text`: the topic's Markdown body, copied as it is, without its surrounding blank lines.
- **Comments:** notes, such as why a role has its value, stay in the repository; nothing renders them.
- **Errors:** a file that isn't valid TOML, lacks `version = 1`, has an unknown key or role, a topic without a valid `section`, `title` or `text`, or an `id` used twice is refused, and `render.py` names the file and the topic. There are no modes to extend, override or reorder another file's topic: a topic lives in one file.
- **The old format,** `setup/instructions.md`, is never read. A repository that still has it is an error that says to move its parts into `setup/instructions.toml`.
- Check every topic against the team test in `global-instructions.md`.

### `setup/harnesses.json`

Where each harness's own files are in the repository, so that each can sit in that harness's folder:

```json
{
  "version": 1,
  "harnesses": {
    "<harness>": {
      "instructions": "<path>", "config": "<path>",
      "environments": {"<env>": {"instructions": "<path>", "config": "<path>"}}
    }
  }
}
```

- **`version`:** required, and `1`.
- **`harnesses`:** one entry per harness that has a file of its own. `<harness>` is a harness id from `SKILL.md` > 'Harnesses', as in `installs.json`. An entry takes `instructions`, `config`, `environments`, or some of them. A harness with nothing to point at has no entry.
- **`environments`:** the files only one environment has, keyed by one of that harness's environments in `SKILL.md` > 'Harnesses'. A harness with none there has no `environments`. An environment's file wins over the harness's shared one of the same kind; without one, the environment uses the shared file.
- **`<path>`:** relative to the root of the repository that holds this `setup/harnesses.json`, such as `harnesses/cursor/instructions.md`. It stays inside that repository: an absolute path, a path through `..` out of the repository, into the other repository too, or a link that leads out of it is refused.
- **`instructions`:** the harness's instructions file, below.
- **`config`:** the harness's declared config, such as its default model, below. Every harness can have one.
- **Without the file,** no harness has instructions or declared config of its own.
- **A file that isn't valid JSON, lacks `version`, has an unknown key or harness, or a path outside the repository** is a `FAIL` that names the problem, and nothing it points at is read or written.
- **A path to a file that doesn't exist** is a `FAIL` that names the pointer, such as `harnesses.cursor.environments.cloud.instructions`, and the path it gives.

### Harness instructions file

The file `setup/harnesses.json` points at with a harness's `instructions`. It holds instructions for that harness only, for what differs between harnesses: a sandbox, a missing ask list, a tool only one harness has.

```markdown
# <Harness> instructions

<notes>

## Instructions

- <instruction>
```

- **Copying:** everything under `## Instructions`, up to the next `## ` heading, is copied as it is into the harness's own instructions file. Other text is notes and stays in the repository. A file with no `## Instructions` section, or an empty one, is a `FAIL`.
- **Where it goes:** each harness's `index.md` > 'Global instructions' describes its file. Each generated file's header names the repository, the dotfiles repo or the workstation repo, and the path `setup/harnesses.json` gives.
  - **Cursor:** `~/.cursor/rules/harness-instructions.mdc`. A Cursor cloud agent reads its lines from the source file itself at session start, through the repo `AGENTS.md` cloud section, and the verifier checks that section points at it, as `cursor/cloud.md` > 'Instructions' describes.
  - **Claude Code:** `~/.claude/rules/harness-instructions.md` on every environment, the cloud too. A Claude Code cloud session reads its lines through the repo `CLAUDE.md` cloud section, as `claude-code/cloud.md` > 'Instructions' describes.
  - **Codex, opencode and Pi:** they read the shared file through a link, so they have no place for it: an `instructions` entry for one of them is a `gap` line.
  - **Grok Bot:** its lines go into its memory, as `grok-bot/desktop.md` describes.
- Never put a rule every harness needs here; it belongs in `setup/instructions.toml`. Check every line against the team test in `global-instructions.md`.

`verify.py` checks this file in the harness's `instructions` cell: `ok` when the generated file matches its source; `FAIL` when it is missing or differs, or when a generated file outlived its source; `gap` for a harness with no place for it, or a file of the same name the skill didn't write. A malformed `setup/harnesses.json`, or one that points at a missing file, fails the `setup` line. A generated file whose header names another path, such as one from before the source moved, differs, and the diff rewrites it.

### `setup/permissions.json`

The person's own permission rows, such as allowing a tool they added, or refusing a command only they want refused. It has the rule table's format, `{"version": 1, "rules": [<row>, …]}`, and each row the fields and `match` kinds of a rule-table row, as `SKILL.md` > 'Rule table' describes, with one more level:

- **`allow`:** the harness runs a call the row covers without a prompt, and the hook says nothing. On Codex the command also runs outside the sandbox, unreported, since Codex's only decision that skips the prompt is `allow`, as `codex/index.md` describes. Only a personal permission takes it; the rule table refuses it, since a generic rule never loosens a harness. Its `instruction` says how to go ahead, and its `covers` samples are calls it must allow.
- **`deny`, `ask` and `allow-and-report`** work as in the rule table: the hook refuses a deny row's calls and reports an allow-and-report row's, and the harnesses' native entries ask.

The checks are the rule table's, through `scripts/setupmachine/rules.py`: a malformed row is refused, and so is an id the rule table already uses. A personal permission can't loosen a table row: an `allow` row whose sample a table row denies or asks for fails `verify.py`. No file means no personal permissions.

### Declared config

The file `setup/harnesses.json` points at with a harness's `config`. It holds the keys the user chose for that harness, such as its default model and reasoning effort, in the format of the harness's own config file. set-up-machine merges those keys into that file:

| Harness | Declared config, for example | Merged into |
|---|---|---|
| `claude-code` | `harnesses/claude-code/environments/cli/config/settings.json` | `~/.claude/settings.json`, read by the CLI and the desktop app, as `claude-code/cli.md` describes |
| `codex` | `harnesses/codex/environments/cli/config/config.toml` | `config.toml` in the Codex config home, as `codex/index.md` describes |
| `cursor` | `harnesses/cursor/environments/cli/config/cli-config.json` | `~/.cursor/cli-config.json` |
| `opencode` | `harnesses/opencode/environments/cli/config/opencode.json` | the global config file opencode reads last: `opencode.jsonc` or `opencode.json` in `~/.config/opencode`, as `opencode/cli.md` describes |
| `pi` | `harnesses/pi/environments/cli/config/settings.json` | `settings.json` in Pi's agent folder, as `pi/cli.md` describes |

- **Each key is optional.** An omitted key declares no preference, so that setting stays user-managed. Removing a declaration leaves its persisted value in place for the user to remove.
- **A key's value is the whole value.** A nested object, such as Cursor's `selectedModel`, is written and compared as a whole. Keys the declared file doesn't name are never written or compared.
- **Declare only preferences.** Leave out credentials, trust decisions, runtime state the harness writes itself, and anything another part of this skill owns: permissions, hooks, memory and plugins.
- **Writing it:** mark each declared key `present, personal` when the value matches and `updated, personal` when it differs, showing the current and the declared value. Back up the file, write through a symlink at its target, keep every other key, and stop on a file that isn't valid JSON or TOML. Keep chosen values out of public reports, issues, pull requests and fixtures; use synthetic values there.
- **Activation:** a new session reads the change. Project config and CLI flags such as `--model` can override it: name that in the report.

`verify.py` checks each declared key in the harness's `config` column: `ok` when the harness's file holds every declared value, `FAIL` when one is missing or differs, and `n/a` with no `config` entry. It never prints the values. The column sits beside the five setup areas, not in one of them, since a default model is no setup area. A declared file that isn't valid JSON or TOML fails the cell.

### Codex config

The file `setup/harnesses.json` points at with `codex`'s `config`, such as `harnesses/codex/environments/cli/config/config.toml`. Keep explicitly chosen Codex CLI defaults in this private file. Use only the top-level keys `model`, `model_reasoning_effort`, `sandbox_mode`, `approval_policy` and `approvals_reviewer`; each is optional. `verify.py` checks `sandbox_mode`, `approval_policy` and `approvals_reviewer` in Codex's `sandbox` cell and the other keys in its `config` cell, so each key is checked once.

Validate the keys and values before proposing any write. Reject unknown keys, nested tables and unsupported values with an explicit gap; this file is an allowlist, not a copy of Codex's whole configuration. Keep credentials, model providers, project trust, profiles, hook state and runtime state in their existing homes. Existing memory and hook ownership remains with this skill's Codex adapter.

Read `codex/index.md` for installed-version support, preservation and override checks. Mark each declared preference `personal` in the diff. Keep chosen values and this repository's identity and clone path out of public reports, issues, pull requests and fixtures; use synthetic values there.

### Pi config

The file `setup/harnesses.json` points at with `pi`'s `config`, such as `harnesses/pi/environments/cli/config/settings.json`. Keep explicitly chosen Pi settings in this private file: a JSON object of top-level keys from Pi's settings reference, such as `defaultProvider`, `defaultModel`, `defaultThinkingLevel` and `enableInstallTelemetry`. Each key is optional. No `config` entry, or an omitted key, declares no preference, so leave that setting user-managed. Removing a declaration leaves its persisted value in place for the user to remove.

```json
{
  "defaultThinkingLevel": "<level>",
  "enableInstallTelemetry": false
}
```

- **No extension list here.** Pi extensions go in `plugins` in `setup/installs.json`. A copy of Pi's `packages` setting in this file is a `gap`.
- Declare only preferences. Leave out runtime state Pi writes itself, such as `deviceId` and `lastChangelogVersion`, and keep credentials, trust decisions and sessions in Pi's own files.
- A file that isn't a JSON object is a `FAIL`, and nothing from it is written.
- Read `pi/cli.md` for the merge into `<agent-dir>/settings.json`, the backup and activation. Mark each declared key `personal` in the diff. Keep chosen values out of public reports, issues, pull requests and fixtures.

`verify.py` checks each declared key in Pi's `config` cell, as 'Declared config' says; a `packages` key there is a `gap`.

### `setup/installs.json`

What each machine installs beyond the harnesses' configuration: skills, plugins, and anything else that needs a command, such as a session host's integration. With the file in either repository, the two files together are the whole list, including the user's own skills repo, so a machine gets nothing they leave out. Without it in either, the skill installs `<skills-repo>`.

```json
{
  "groups": [
    { "name": "<group>", "optional": true, "summary": "<what the group gives a machine>" }
  ],
  "skills": [
    { "source": "<skills-repo>" },
    { "source": "<owner>/<app-repo>", "skills": ["<skill>"], "group": "<group>" }
  ],
  "ignore": ["<skill>"],
  "plugins": [
    {
      "name": "<plugin>",
      "kind": "bundle",
      "source": "<plugin>@<marketplace>",
      "marketplace": "<owner>/<repo>",
      "harnesses": ["claude-code", "cursor", "codex"],
      "mcp_policy": {
        "enabled_tools": ["<tool>"],
        "disabled_tools": ["<tool>"],
        "approval_mode": "prompt",
        "require_oauth": true
      }
    },
    {
      "name": "<pi-extension>",
      "kind": "bundle",
      "source": "npm:<pi-package>@latest",
      "harnesses": ["pi"]
    },
    {
      "name": "<server>",
      "kind": "mcp",
      "server": { "url": "<url>" },
      "harnesses": ["cursor", "pi"]
    }
  ],
  "commands": [
    {
      "name": "<plugin>",
      "target": ["remote"],
      "check": "<check-command>",
      "install": "<install-command>"
    }
  ]
}
```

- **`skills`:** each entry has a `source`, a GitHub `owner/repo`, and an optional `skills` array of skill names in it. Without `skills`, the entry means every skill in the source, including one added to it later.
- **`ignore`:** skill names a machine may have that the list leaves out on purpose, such as an experiment on one machine or a hand-made skill the lock doesn't track. Mark an installed skill on this list `ignored`, not `extra`, and never install, update or remove it, since it is the user's on that machine.
- **`plugins`:** what each harness plugs in for new tools, the plugins setup area. An entry has a `name`, a `kind` and the `harnesses` that should have it, as ids from `SKILL.md` > 'Harnesses'. An entry names a harness, never an environment: every environment of the harness it reaches gets it. Two entries may share a `name` when they name different harnesses, such as an `exa` bundle for Claude Code and an `exa` server for Pi; each harness gets a name once.
  - `kind: "bundle"`: a plugin installed as one unit with its MCP servers, skills and hooks. `source` is `<plugin>@<marketplace>`, as Claude Code and Codex name it. `marketplace` is the GitHub `<owner>/<repo>` to add first, for a marketplace the harness does not know yet.
  - `mcp_policy` is optional and the same object for every harness on the entry. Its fields are `enabled_tools`, `disabled_tools`, `approval_mode` and `require_oauth`. `approval_mode` is `auto`, `prompt`, `writes` or `approve`. `require_oauth` asks for a sign-in check. It is not a setting the harness stores. Credentials never enter the list.
  - Tool lists come from `setup/permissions.json` and the rule table. A deny or allow row that names this entry's server supplies the tools. Leave `enabled_tools` and `disabled_tools` unset when a row already names the tool. The adapters derive each harness's list from those rows.
  - A Pi bundle names an installable package and only the `pi` harness. Use `npm:<name>@latest`, `git:<host>/<owner>/<repo>`, or an `https://` Git URL. It takes no `marketplace`. Refuse a Pi source on an entry that names another harness, and a `<plugin>@<marketplace>` source on one that names `pi`, since no harness takes both forms. Refuse two entries for the same Pi extension.
  - `kind: "mcp"`: a standalone MCP server. `server` is the entry the harness's config takes, with a `url`, or a `command` and its `args`.
  - An optional `os` works as below; `target` isn't taken, since `verify.py` can't tell a remote machine from a local one.
  - Each harness reference's **Plugins** section says how it gets each kind, or names the gap.
- **`commands`:** each entry has a `name`, a `check` (`<check-command>`) and an `install` (`<install-command>`). Run each as written, as a shell command in the home folder, never wrapped in `sh -c`, since the rule table's `shell-inline-command` row refuses that. Separate readiness from freshness. A presence-only `check` proves readiness, not latest. Compare the installed tool with its current upstream source before marking it `present`; include its documented update command in the diff when outdated.
- **`target` and `os`:** optional arrays on any entry. `target` takes `local`, the machine the user sits at, and `remote`, a machine Inspect treats as remote or headless. `os` takes `macos` and `linux`. An entry applies when both match this machine; a field left out matches every machine. An entry that doesn't apply is an `n/a` line naming the field.
- **`groups`:** named sets of entries, each defined once with a `name`, `optional` (true or false) and a `summary` that says what the group gives a machine. Any entry may name one group in `group`. An entry outside a group, or in a group whose `optional` is false, applies to every machine its `target` and `os` match.
  - An optional group installs only on a machine whose user said yes to it. Each machine keeps its own answers in `~/.config/agents/machine.json`, as `{"groups": {"<group>": true}}`.
  - **When an optional group has no answer on this machine:** in Inspect, ask the user once per group, naming the group, its `summary` and its entries, and record the answer in `machine.json` with the diff, `added` too. Until then `verify.py` reports the group on its `setup` line as a `gap`.
  - An entry of a group this machine said no to is an `n/a` line naming the group. Nothing installs, and nothing installed is removed: a group the user drops later leaves its installs for the user to remove.
- All five arrays are optional. Refuse the file, with a `gap` line and no installs from it, when it isn't valid JSON, an entry has an unknown key or misses a required one, an entry names a group `groups` doesn't define, a group or a `commands` name is defined twice, or an `ignore` name is also one a `skills` entry installs, since a guessed entry could install the wrong thing. With two repositories, the two files are checked as one, as 'Two sources' says, and a refusal refuses both.

Check each entry that applies, then put what's missing in the diff:

- **A skill:** `~/.agents/.skill-lock.json` records each installed skill with its `source`, `skillPath` and `skillFolderHash`, the git tree hash of the skill's folder when it was installed. Read the source's tree in one call, `gh api "repos/<owner>/<repo>/git/trees/HEAD?recursive=1"`; a skill is a folder holding a `SKILL.md`, and its entry's `sha` is the folder's current hash.
  - `added` when a skill the entry names, or any skill in a whole-source entry, has no lock entry from that source. Install it with `npx --yes skills add <owner>/<repo> -g -a codex -y`, adding `-s <skill>` for each named skill, and `-a claude-code` only when `~/.claude/skills` isn't a link to `~/.agents/skills`, since the CLI would link the folder into itself.
  - `updated` when the lock's `skillFolderHash` differs from the folder's `sha` in the tree. Update with `npx --yes skills update <skill> -g -y`, using the same scope and harness flags as its install command. Recheck `skillFolderHash` against the latest default-branch tree.
  - `present` when the hashes match.
  - When the tree call fails, such as with no `gh` login, report a freshness `gap`. Check presence without calling the installed copy up to date.
  - **When a skill's name is already installed from another source,** a lock entry with that name and a different `source`, **or two entries in the file both provide it:** mark it `gap`, name both sources, and install nothing for that name. The lock holds one skill per name, so `npx skills add` would silently replace the other source's copy on every machine. The user resolves it by dropping one source, or by naming skills so the two no longer overlap.
  - **When a listed skill's name matches a harness's built-in slash command:** add a `gap` line naming the harness and the command, and still install it. One of the two may hide the other in that harness, which the user should know about, but the skill is theirs to keep.
  - `extra` for an installed skill in the lock that no entry provides and `ignore` doesn't name: kept, for the user to add to the file, add to `ignore` or remove.
- **A plugin:** compare its installed code with the latest package or marketplace source, then follow the harness reference's **Plugins** section. A matching configuration source is not a freshness check. `verify.py` checks each entry in the `plugins` cell of each harness it names: `FAIL` when it is missing, disabled or different, `gap` when the harness can't take that kind, and `n/a` when no entry applies to the harness on this OS. A malformed list fails the `setup` line, and nothing from it is installed.
  - Move a `commands` entry that installs a Claude Code plugin into `plugins`; the same plugin in both is installed twice.
- **A command:** run its readiness `check` and compare its version with current upstream metadata. Use `added` when absent, `updated` when outdated, and `present` only when both checks pass. Use the documented updater for an existing installation, preserving its channel. Report unavailable freshness evidence as `gap`. Run readiness and freshness checks again after installation or update. Configuration-only commands need no software version comparison.

Never put a secret in the file: it is a repository, and the commands run as written. A command that needs a credential reads it from where the tool already keeps it.

## Shared file generation

With a setup source, `scripts/render.py instructions` prints the whole shared file: the fixed parts from this skill's `global-instructions.toml`, and the roles and topics of both `setup/instructions.toml` files, merged as 'Two sources' says, in the order `global-instructions.md` gives.
No agent rebuilds the file by hand, and no check derives it again: code does the deterministic part, and the agent does what needs judgement.

1. Run `python3 <skill-folder>/scripts/render.py instructions`. It reads and writes nothing else.
2. Show the diff between its output and `~/.config/agents/AGENTS.md` in the run's one diff.
3. On approval, write the output as it is.

The agent handles what the code can't decide:

- **When render reports an error:** show it, and ask the user how to fix it at its source, such as which repository a topic or a role belongs in when both have it. Write nothing to the shared file until it renders.
- **When the shared file holds a line neither repository has,** such as a line the user edited by hand: propose it as a topic, or a line of one, in the workstation clone's `setup/instructions.toml` in the same diff, before the shared file is rewritten, so nothing is lost; in the dotfiles clone's only when there is no workstation repo and the line passes 'Where a change belongs'. In the report, name the file for the user to commit and push in their own repository.
- **When `setup/instructions.toml` doesn't exist yet in either repository:** the diff creates it in the workstation repo, else in the dotfiles repo, from the shared file's current values in the shape above, or from an old `setup/instructions.md`, one topic per section or `###` heading.

`verify.py` checks the result on its `setup` line through the same function as `render.py`: `ok` when the shared file equals the rendered text, naming the sources, such as `<dotfiles-repo> + <workstation-repo>`; `n/a` when the pointer names neither; `gap` when the pointer hasn't asked about a dotfiles repo yet; and `FAIL` when the pointer is missing, a named clone is missing, render reports an error, or the shared file differs, naming the first line that differs.

`scripts/render.py installs` prints both `setup/installs.json` files merged and checked as 'Two sources' says, as JSON.
Both commands take `--home <folder>` for the pointer under another home, and `--source dotfiles=<clone>` or `--source workstation=<clone>` to read one source from another clone, such as a branch's worktree, while the pointer still fills its four rows.
On an error each prints one line per problem to stderr, naming the file, and exits 1.

## Personal permissions generation

Turn each personal permission into each harness's entries the way that harness's reference turns a rule-table row, written beside the table's entries in the same files. Mark every entry a personal permission produced `personal` in the diff, so the user tells it from the table's and never reads it as `extra`.

- **Scope:** a command row applies where one of its programs is on `PATH`; an MCP-tool row in a harness that lists a tool it matches, by the listing that harness's reference gives; a file row in every harness. Elsewhere it's an `n/a` line naming the missing tool, and nothing is written there, since an entry for a tool the harness lacks only adds noise.
- **Rejection guidance:** keep personal permissions' details in the permission file and harness entries. The hook supplies their reasons and alternatives; do not append them to the shared file's compact rules block. Notes on when to use a tool belong in the personal workflow.
- **When the machine holds an `extra` entry that is the person's own choice,** such as an allow for a tool they added by hand: propose it as a personal permission in the workstation clone's `setup/permissions.json`, or the dotfiles clone's when it passes 'Where a change belongs' and there is no workstation repo, in the same diff, so the next machine gets it too, and name the file in the report for the user to commit there.
- **When a personal permission is removed:** the entries it left behind are `extra`, for the user to remove.

`verify.py` runs each personal permission's samples through the hook with the table's on its `rules` line, and fails the `setup` line for a malformed file, or an id both repositories use. Each harness's `guardrails` cell is `FAIL` when a personal permission lacks its native entry there. It skips a row whose tool the harness lacks, an MCP-tool row, whose entries wait for a tool listing, and a kind of command row no native entry can express.
