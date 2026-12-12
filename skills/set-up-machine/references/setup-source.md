# Setup source

A setup source is anything set-up-machine reads to set up a machine.
It can be the user's own repo, a team's repo, or any open-source repo.
This page is the contract every source follows, and the pattern an agent follows to create or read one.

There is one kind of source, and one default pattern: the `setup/` files below.
Every source is read the same way, as 'Source reading' says.
Scripts check the structured data and report each error with a code from 'Error codes'.
What a source holds, and whether it fits the source's purpose, is the agent's judgement, and no script checks it.

`/maintain-environment` creates a source, as its 'Source creation' procedure says.

## Source list

`~/.config/agents/sources.toml` names the sources this machine reads, in order.
It is local to the machine and sits outside every repository, so it stays private.
set-up-machine writes it through the run's diff.

```toml
version = 1

[[source]]
name = "<name>"
repository = "<owner>/<repo>"
clone = "~/<path>"
instructions = "<how to use this source on this machine>"
```

- **`version`:** required, and `1`.
- **`[[source]]`:** one entry per source, in the order set-up-machine reads them. The list may hold any number of sources, and none is valid.
- **`name`:** a unique label of lowercase letters, digits and `-`, such as `shared`. Errors, notes and the machine record use it.
- **`repository`:** the GitHub `<owner>/<repo>`, unique in the list.
- **`clone`:** where the repository is cloned on this machine, starting with `~/` or `/`.
- **`instructions`:** optional free text, written by the person, saying how set-up-machine uses this source on this machine. The agent follows it in 'Source reading'. No script reads its content.

Each source adds two rows to the Environment defaults table of the shared file, in list order: `<name>-repo` with its repository and `path-to-<name>-repo` with its clone.
No source sets these rows.
A source name whose rows would be named like a defined role, such as `skills`, is the error `name-clash`.

A machine reads a source only when it can clone the source.
A source that isn't cloned at its `clone` is the error `missing-clone`.

**Source list migration.**
The old pointer, `~/.config/agents/source.md`, is no longer read.
When it exists and the source list doesn't, the scripts report `old-source-md` and give, as the fix, the source list with the same repositories and clones.
The agent proposes that file as one `added` line in the diff, and removes the old pointer in the same diff.

**When there is no source list:** ask the user once which sources this machine reads, in order, or none.
The diff writes the list, with no `[[source]]` for none, so the next run doesn't ask again.

## Source reading

The one flow for every source, run in list order:

1. **A source with a `setup/` folder speaks for itself.** set-up-machine uses `setup/` and the files it points at, such as a harness file `setup/harnesses.json` names. It ignores everything else in that repository, such as a journal, notes or decision pages, and the agent never reads those for setup.
2. **A source without a `setup/` folder** is read by the agent as a whole. The agent decides what fits the default pattern, and records it in the source's machine record.
3. **A source's `instructions` in the source list** come before both rules. They can narrow, widen or redirect what the agent takes, including taking a file outside `setup/` or leaving a `setup/` file out.

The **machine record** is `~/.config/agents/sources/<name>/setup/`, in the default pattern.
set-up-machine reads it in its source's list position, right after the source.
A record's file replaces the source's file of the same name, so a record can narrow what a source gives this machine.
A record's other files are added to what the source gives.

- **Writing:** the agent writes a record only on approval, shown in the run's diff as each file's full content.
- **Instructions that change what scripts read:** when a source's `instructions` change what the scripts would read from the default pattern, such as leaving out the source's `setup/installs.json`, the agent records that in the record, such as a narrower `installs.json`. `compose.py` and `verify.py` follow the record.
- **Refreshing:** when the source or its `instructions` change, the agent reads the source again and proposes the record's changes in the diff.
- **Ownership:** the agent never edits a source the user doesn't own. What it takes from such a source goes into the record.

The person who adds a source owns the result.
The agent proposes what it takes from each source as one diff, and the person approves it.

A source with no `setup/` folder and no record is a note, never an error: `no setup/ folder and no machine record; the agent reads it as a whole and proposes a machine record`.
A source with `instructions` is also a note, so the agent sees them in every run.

## Default pattern

The files at `setup/` in a source's root, or in its machine record.
Each file is optional.
set-up-machine reads only these files and the files `setup/harnesses.json` points at.
`scripts/setupmachine/sources.py` reads every file below except `setup/instructions.toml`, which `scripts/setupmachine/instructions.py` reads; `setup/releasing.md` is read by `/set-up-project`.

How sources combine, in list order:

| File | How sources combine |
|---|---|
| `setup/instructions.toml` | The roles of every file. In each section, the topics of each file in list order, each file's topics in file order. A topic `id` and a role each have one owner across all sources and records. |
| `setup/permissions.json` | The rows of every file. A permission `id` has one owner across the rule table, all sources and records, so a deny can't be loosened. |
| `setup/installs.json` | Each array concatenated in list order, then validated as one file. |
| `setup/harnesses.json` | For the same harness, environment and kind, the last source that names it wins. |
| `setup/releasing.md` | The last source that has one. |

A record's file of the same name replaces its source's file before they combine, as 'Source reading' says.

### `setup/instructions.toml`

The roles and the instruction topics set-up-machine composes into the shared file, with the owner's notes on them as TOML comments:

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
- **`[roles]`:** one key per role the source fills, named as set-up-machine's `global-instructions.toml` names them. `<tool>` is a tool name or the exact command, as a non-empty string. A role no source sets is `none` in the shared file. A `<name>-repo` or `path-to-<name>-repo` key is the error `source-role`, since the source list fills those rows.
- **`[[topic]]`:** one piece of the shared file, with these keys and no other:
  - `id`: a name for the topic, unique across all sources and records, such as `git-commits`. It lets a topic move between sources whole, and lets an error name it.
  - `section`: `agreement` for the Working agreement, `glossary` for the Glossary, `tool-glossary` for a tool glossary after the Environment defaults table, or `workflow` for the Personal workflow.
  - `title`: required for `tool-glossary` and `workflow`, where the topic is composed as `### <title>`; absent for `agreement` and `glossary`, whose topics are joined by a blank line under their section.
  - `text`: the topic's Markdown body, copied as it is, without its surrounding blank lines.
  - `os` and `target`: optional arrays that limit the topic to some machines, with the words and meaning they have in `setup/installs.json`. Use them for a rule about a tool only some machines have, such as a backup command on the user's Mac: `target = ["local"]` and `os = ["macos"]`.
- **Topics for some machines:** a topic applies when both its `os` and its `target` match this machine; a field left out matches every machine. `os` is matched against the machine's platform, and `target` against the `target` in `~/.config/agents/machine.json`, as `setup/installs.json` > `target` and `os` says.
  - A topic that doesn't apply is left out of this machine's shared file. So the shared file is per machine, and `verify.py` compares it with `compose.py instructions` run on the same machine.
  - **When a topic names a `target` and `machine.json` records none:** the topic is left out until the target is recorded, since it is about something the machine may lack. `compose.py` says so in a note, and `verify.py` reports it on its `setup` line as a `gap`.
  - A value that isn't a non-empty array of those words is `bad-field`, naming the topic, on every machine, so a typo can't quietly drop a topic.
  - A topic id is unique across all sources whatever its `os` and `target`, so a source is valid on every machine.
- **Comments:** notes, such as why a role has its value, stay in the source; nothing composes them.
- **The old format,** `setup/instructions.md`, is never read. A source that still has it is the error `old-instructions-md`.
- There are no modes to extend, override or reorder another source's topic: a topic lives in one file.
- Check every topic against the team test in `global-instructions.md` > 'Personal workflow'.

`global-instructions.md` > 'Shared file composition' says how the agent writes the shared file from these files.

### `setup/permissions.json`

The owner's own permission rows, such as an allow for a tool they added, or a deny only they want.
It has the rule table's format, `{"version": 1, "rules": [<row>, …]}`, and each row the fields and `match` kinds of a rule-table row, as `rule-table.md` describes, with one more level:

- **`allow`:** the harness runs a call the row covers without a prompt, and the hook says nothing. On Codex the command also runs outside the sandbox, unreported, since Codex's only decision that skips the prompt is `allow`, as `codex/index.md` describes. Only a personal permission takes it; the rule table refuses it, since a generic rule never loosens a harness. Its `instruction` says how to go ahead, and its `covers` samples are calls it must allow.
- **`deny`, `ask` and `allow-and-report`** work as in the rule table.

`scripts/setupmachine/rules.py` checks each row: a malformed row is `bad-permission`, and an id used twice is `duplicate-permission`.
A personal permission can't loosen a table row: an `allow` row whose sample a table row denies or asks for fails `verify.py`.
`rule-table.md` > 'Personal permissions generation' says how each row becomes harness entries.

### `setup/installs.json`

What each machine installs beyond the harnesses' configuration: skills, plugins, and anything else that needs a command, such as a session host's integration.
The files of all sources together are the whole list, including the user's own skills repo, so a machine gets nothing they leave out.
Without the file in any source, set-up-machine installs `<skills-repo>`.

```json
{
  "groups": [
    { "name": "<group>", "optional": true, "summary": "<what the group gives a machine>" },
    { "name": "<other-group>", "optional": true, "default": false, "summary": "<installed only where the user asks>" }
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
      "harnesses": ["claude-code", "grok-build", "codex"],
      "mcp_policy": {
        "enabled_tools": ["<tool>"],
        "disabled_tools": ["<tool>"],
        "approval_mode": "prompt",
        "require_oauth": true
      }
    },
    { "name": "<pi-extension>", "kind": "bundle", "source": "npm:<pi-package>@latest", "harnesses": ["pi"] },
    { "name": "<server>", "kind": "mcp", "server": { "url": "<url>" }, "harnesses": ["grok-build", "pi"] }
  ],
  "commands": [
    { "name": "<plugin>", "target": ["remote"], "check": "<check-command>", "install": "<install-command>" }
  ]
}
```

- **`skills`:** each entry has a `source`, a GitHub `owner/repo`, and an optional `skills` array of skill names in it. Without `skills`, the entry means every skill in the source, including one added to it later.
- **`ignore`:** skill names a machine may have that the list leaves out on purpose, such as an experiment on one machine or a hand-made skill the lock doesn't track. Mark an installed skill on this list `ignored`, not `extra`, and never install, update or remove it.
- **`plugins`:** what each harness plugs in for new tools, the plugins setup area. An entry has a `name`, a `kind` and the `harnesses` that should have it, as ids from `SKILL.md` > 'Harnesses'. An entry names a harness, never an environment. Two entries may share a `name` when they name different harnesses; each harness gets a name once.
  - `kind: "bundle"`: a plugin installed as one unit with its MCP servers, skills and hooks. `source` is `<plugin>@<marketplace>`, as Claude Code and Codex name it. `marketplace` is the GitHub `<owner>/<repo>` to add first, for a marketplace the harness does not know yet.
  - `mcp_policy` is optional and the same object for every harness on the entry. Its fields are `enabled_tools`, `disabled_tools`, `approval_mode` (`auto`, `prompt`, `writes` or `approve`) and `require_oauth`, a sign-in check, not a setting the harness stores. Credentials never enter the list.
  - Tool lists come from `setup/permissions.json` and the rule table: a deny or allow row that names this entry's server supplies the tools. Leave `enabled_tools` and `disabled_tools` unset when a row already names the tool.
  - A Pi bundle names an installable package and only the `pi` harness: `npm:<name>@latest`, `git:<host>/<owner>/<repo>`, or an `https://` Git URL, with no `marketplace`. Refuse a Pi source on an entry that names another harness, a `<plugin>@<marketplace>` source on one that names `pi`, and two entries for the same Pi extension.
  - `kind: "mcp"`: a standalone MCP server. `server` is the entry the harness's config takes, with a `url`, or a `command` and its `args`.
  - An optional `os` and `target` work as below; `verify.py` checks only the plugins that apply to this machine.
  - Each harness reference's **Plugins** section says how it gets each kind, or names the gap.
- **`commands`:** each entry has a `name`, a `check` and an `install`. Run each as written, as a shell command in the home folder, never wrapped in `sh -c`, since the rule table's `shell-inline-command` row refuses that.
- **`target` and `os`:** optional arrays on any entry. `target` takes `local`, the machine the user sits at, and `remote`, a remote or headless machine, such as a VPS or a cloud session. `os` takes `macos` and `linux`. An entry applies when both match this machine; a field left out matches every machine. An entry that doesn't apply is an `n/a` line naming the field.
  - No script can tell a local machine from a remote one, so each machine records its target once, in `~/.config/agents/machine.json`, as `"target": "local"` or `"target": "remote"`, beside its `groups` answers. Any other value is `bad-field`.
  - **When an entry or a topic names a `target` and `machine.json` records none:** in Inspect, ask the user once whether this machine is local or remote, and record the answer in `machine.json` with the diff. Until then, what names a target is left out, and `verify.py` reports it on its `setup` line as a `gap`.
  - A cloud session is always `remote`: the Claude Code cloud bootstrap records it, and on another cloud environment the agent records it without asking.
- **`groups`:** named sets of entries, each defined once with a `name`, `optional` (true or false), a `summary` and, on an optional group, an optional `default` (true or false). Any entry may name one group in `group`, defined in any source. An entry outside a group, or in a group whose `optional` is false, applies to every machine its `target` and `os` match.
  - An optional group installs only on a machine whose user said yes to it. Each machine keeps its answers in `~/.config/agents/machine.json`, as `{"groups": {"<group>": true}, "target": "local"}`.
  - **When an optional group has a `default`:** a machine without an answer takes the default, and nobody is asked. Use `"default": false` for a group that installs only where the user asks for it, such as a vendor's plugin used on one machine. When the user asks for the group on a machine, record `true` for it in `machine.json` with the diff.
  - **When an optional group has no `default` and no answer on this machine:** in Inspect, ask the user once per group, naming the group, its `summary` and its entries, and record the answer in `machine.json` with the diff. Until then `verify.py` reports the group on its `setup` line as a `gap`.
  - An entry of a group this machine said no to is an `n/a` line naming the group. Nothing installed is removed: a group the user drops later leaves its installs for the user to remove.
- **Placeholders:** any string value in an entry, such as a skills `source` or a command's `check` and `install`, may name a role as `<role>`. A script replaces it with the role's value before it checks or uses the entry, and `compose.py installs` prints the replaced list.
  - The roles are the ones the shared file gives a value: each role a source's `setup/instructions.toml` sets, and each source's two rows, `<name>-repo` and `path-to-<name>-repo`. A role no source sets has no value.
  - A placeholder is exactly `<`, a name of lowercase letters, digits and `-` that starts with a letter or digit, and `>`. Every match is a placeholder, so a command never writes such a word in angle brackets as literal text. Other text in angle brackets, such as `< file`, `<X>` or `<a b>`, is not a placeholder and stays as written. Object keys are never replaced.
  - The value replaces the placeholder exactly as the shared file's Tool cell shows it, such as `~/code/setup`. A shell expands a leading `~/` only outside quotes, so write a path placeholder unquoted at the start of a word, such as `test -d <path-to-setup-repo>/tools`.
  - A placeholder with no role value is an `unknown-placeholder` error, and refuses the whole combined list.
  - Use a placeholder wherever an entry names a source repo or its clone, so the value is defined once, in the source list or in `setup/instructions.toml`.
- All five arrays are optional. A malformed entry refuses the whole combined list, since a guessed entry could install the wrong thing.
- Never put a secret in the file: it is a repository, and the commands run as written. A command that needs a credential reads it from where the tool already keeps it.

#### Install checks

Check each entry that applies, then put what's missing in the diff:

- **A skill:** `~/.agents/.skill-lock.json` records each installed skill with its `source`, `skillPath` and `skillFolderHash`, the git tree hash of the skill's folder when it was installed. Read the source's tree in one call, `gh api "repos/<owner>/<repo>/git/trees/HEAD?recursive=1"`; a skill is a folder holding a `SKILL.md`, and its entry's `sha` is the folder's current hash.
  - `added` when a skill the entry names, or any skill in a whole-source entry, has no lock entry from that source. Install it with `npx --yes skills add <owner>/<repo> -g -a codex -y`, adding `-s <skill>` for each named skill, and `-a claude-code` only when `~/.claude/skills` isn't a link to `~/.agents/skills`.
  - `updated` when the lock's `skillFolderHash` differs from the folder's `sha` in the tree. Update with `npx --yes skills update <skill> -g -y`, with the same scope and harness flags as its install command.
  - `present` when the hashes match.
  - When the tree call fails, such as with no `gh` login, report a freshness `gap`.
  - **When a skill's name is already installed from another source, or two entries both provide it:** mark it `gap`, name both sources, and install nothing for that name, since `npx skills add` would replace the other source's copy.
  - **When a listed skill's name matches a harness's built-in slash command:** add a `gap` line naming the harness and the command, and still install it.
  - `extra` for an installed skill in the lock that no entry provides and `ignore` doesn't name: kept, for the user to add to a file, add to `ignore` or remove.
- **A plugin:** compare its installed code with the latest package or marketplace source, then follow the harness reference's **Plugins** section. `verify.py` checks each entry in the `plugins` cell of each harness it names. Move a `commands` entry that installs a Claude Code plugin into `plugins`.
- **A command:** run its readiness `check` and compare its version with current upstream metadata. Use `added` when absent, `updated` when outdated, and `present` only when both checks pass. Use the documented updater, preserving its channel. Run both checks again after an install or update.

### `setup/harnesses.json`

Where each harness's own files are in the source, so that each can sit in that harness's folder:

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
- **`harnesses`:** one entry per harness that has a file of its own, keyed by a harness id from `SKILL.md` > 'Harnesses'. An entry takes `instructions`, `config`, `environments`, or some of them.
- **`environments`:** the files only one environment has, keyed by one of that harness's environments. An environment's file wins over the harness's shared one of the same kind.
- **`<path>`:** relative to the root of the source, or record, that holds this file. It stays inside it: an absolute path, a path through `..`, or a link that leads out is the error `path-outside-repo`, and a path to no file is `missing-file`.

#### Harness instructions file

The file a harness's `instructions` names. It holds instructions for that harness only, for what differs between harnesses: a sandbox, a missing ask list, a tool only one harness has.

```markdown
# <Harness> instructions

<notes>

## Instructions

- <instruction>
```

- **Copying:** everything under `## Instructions`, up to the next `## ` heading, is copied as it is into the harness's own instructions file. Other text is notes. A file with no `## Instructions` section, or an empty one, is a `FAIL`.
- **Where it goes:** each harness's reference > 'Instructions' describes its file. Each generated file's header names the source and the path `setup/harnesses.json` gives.
  - **Grok Build:** `~/.grok/rules/harness-instructions.md` for the CLI and `~/.cursor/rules/harness-instructions.mdc` for the desktop app, from one source file. A Grok Build cloud agent reads its lines from the source file through the repo `AGENTS.md` cloud section, as `grok-build/cloud.md` > 'Instructions' describes.
  - **Claude Code:** `~/.claude/rules/harness-instructions.md` on every environment. A Claude Code cloud session reads its lines through the repo `CLAUDE.md` cloud section, as `claude-code/cloud.md` > 'Instructions' describes.
  - **Codex, opencode and Pi:** they read the shared file through a link, so they have no place for it: an `instructions` entry for one of them is a `gap` line.
  - **Grok Bot:** its lines go into its memory, as `grok-bot/desktop.md` describes.
- Never put a rule every harness needs here; it belongs in `setup/instructions.toml`.

`verify.py` checks this file in the harness's `instructions` cell: `ok` when the generated file matches its source; `FAIL` when it is missing or differs, or when a generated file outlived its source; `gap` for a harness with no place for it, or a file of the same name set-up-machine didn't write.

#### Declared config

The file a harness's `config` names. It holds the keys the owner chose for that harness, such as its default model and reasoning effort, in the format of the harness's own config file. set-up-machine merges those keys into that file:

| Harness | Declared config, for example | Merged into |
|---|---|---|
| `claude-code` | `harnesses/claude-code/environments/cli/config/settings.json` | `~/.claude/settings.json`, as `claude-code/cli.md` describes |
| `codex` | `harnesses/codex/environments/cli/config/config.toml` | `config.toml` in the Codex config home, as `codex/index.md` describes |
| `grok-build` | `harnesses/grok-build/environments/cli/config/config.toml` | `~/.grok/config.toml`, leaf key by leaf key, as `grok-build/cli.md` describes |
| `opencode` | `harnesses/opencode/environments/cli/config/opencode.json` | `opencode.jsonc` or `opencode.json` in `~/.config/opencode`, as `opencode/cli.md` describes |
| `pi` | `harnesses/pi/environments/cli/config/settings.json` | `settings.json` in Pi's agent folder, as `pi/cli.md` describes |

- **Each key is optional.** An omitted key declares no preference. Removing a declaration leaves its persisted value in place for the user to remove.
- **A key's value is the whole value.** A nested object is written and compared as a whole. Keys the declared file doesn't name are never written or compared. Grok Build is the exception: its config groups unrelated keys in tables such as `[ui]`, so each leaf key is written and compared on its own.
- **Declare only preferences.** Leave out credentials, trust decisions, runtime state the harness writes itself, and anything another part of set-up-machine owns: permissions, hooks, memory and plugins.
- **A default model is a default.** The keys that only pick the model and its reasoning effort, `DEFAULT_KEYS` in `scripts/setupmachine/checks.py`, are applied once per declared value, so the user can try another model on a machine without a report or a question.
  - Each applied default is recorded in `~/.config/agents/machine.json` > `defaults`, as `{"<harness>": {"<key>": "<hash>"}}`. The hash is of the declared value, so the record holds no personal value. `verify.py --defaults-record` prints the record for every declared default of the environments on this machine, and fails when two environments declare one differently. Merge into `defaults` only the keys setup applied or found already held, and keep the rest of `machine.json`.
  - **When the record holds the declared value's hash:** the default is settled, and the machine's own value stays, whatever it is. Mark the key `present, personal`, and propose nothing.
  - **When the declared value changed, or no record exists yet:** write the declared value and record it, as any other declared key. A machine that holds a different value then loses it once, since setup can't tell a trial from a default it never applied.
  - **When the machine already holds the declared value but no record does:** record it. Writing a record never needs an approval, since it changes no harness.
- **Writing it:** mark each other declared key `present, personal` when the value matches and `updated, personal` when it differs, showing the current and the declared value. Back up the file, write through a symlink at its target, keep every other key, and stop on a file that isn't valid JSON or TOML. Keep chosen values out of public reports, issues, pull requests and fixtures.
- **Activation:** a new session reads the change. Project config and CLI flags such as `--model` can override it: name that in the report.
- **Codex:** use only the top-level keys `model`, `model_reasoning_effort`, `sandbox_mode`, `approval_policy` and `approvals_reviewer`. Reject unknown keys, nested tables and unsupported values with a `gap`. `verify.py` checks the three sandbox and approval keys in Codex's `sandbox` cell and the others in its `config` cell. Read `codex/index.md` for version support and override checks.
- **Pi:** top-level keys from Pi's settings reference, such as `defaultProvider`, `defaultModel` and `defaultThinkingLevel`. Pi extensions go in `plugins` in `setup/installs.json`; a `packages` key here is a `gap`. Read `pi/cli.md` for the merge.

`verify.py` checks each declared key in the harness's `config` column, `n/a` with no `config` entry, and never prints the values. A default key fails only when its declared value isn't recorded as applied.

### `setup/releasing.md`

Shared release rules, which `/set-up-project` starts each project's `docs/agents/releasing.md` from.
The last source in the list that has one gives the rules.
No script reads it.

## Source purpose

Each source's purpose is defined by its owner.
The owner usually writes it as instructions that some source provides, such as an instruction topic that says which kind of line goes in which source, so every agent reads it in the shared file.
The agent follows those rules when it decides where a line goes, or what to take from a source.
When no rule says, the agent asks the user, and offers to record the answer as a rule.

Nothing checks a purpose.
A line that doesn't fit its source's purpose is a note in the report, never an error.

## Examples

### Example: sources in the default pattern

A machine with two sources, `shared`, which the owner keeps public, and `private`:

```toml
version = 1

[[source]]
name = "shared"
repository = "<owner>/<shared-repo>"
clone = "~/code/<shared-repo>"

[[source]]
name = "private"
repository = "<owner>/<private-repo>"
clone = "~/code/<private-repo>"
```

`shared`'s `setup/instructions.toml` holds the roles and the tool glossary, and the owner's rule for what goes where:

```toml
version = 1

[roles]
session-host = "<session-host>"
worktree-tool = "<worktree-tool>"

[[topic]]
id = "where-a-change-goes"
section = "workflow"
title = "Setup sources"
text = """
- A line that holds on any machine with the same tools goes in `<shared-repo>`.
- A line about me, my accounts or my team goes in `<private-repo>`.
"""

[[topic]]
id = "<session-host>-glossary"
section = "tool-glossary"
title = "<Session host> glossary"
text = """
- **pane**: a split in a tab; a session runs in a pane.
"""
```

`shared`'s `setup/installs.json` lists the public skills:

```json
{ "skills": [{ "source": "<owner>/<skills-repo>" }] }
```

`private` holds `setup/instructions.toml`, `setup/permissions.json` and `setup/harnesses.json`, and other folders it uses for itself:

```text
<private-repo>/
├── setup/
│   ├── instructions.toml      # used: roles and topics
│   ├── permissions.json       # used: personal permissions
│   └── harnesses.json         # used, and the files it names
├── harnesses/grok-build/instructions.md   # used: harnesses.json names it
├── notes/journal/             # ignored
├── docs/decisions/            # ignored
└── brainstorming.md           # ignored
```

```toml
version = 1

[roles]
skills-repo = "<owner>/<skills-repo>"

[[topic]]
id = "git-commits"
section = "workflow"
title = "Git commits"
text = """
- Use lowercase multi-line commit messages.
"""
```

```json
{
  "version": 1,
  "rules": [
    {
      "id": "<tool>-allowed",
      "level": "allow",
      "summary": "<tool> runs without a prompt",
      "reason": "<why>",
      "instruction": "Run <tool> as needed.",
      "match": { "program": "<tool>" },
      "samples": { "covers": ["<tool> status"], "leaves": ["ls"] }
    }
  ]
}
```

The shared file then has `shared-repo`, `path-to-shared-repo`, `private-repo` and `path-to-private-repo` rows, the topics of `shared` before those of `private`, and the agent never reads the journal, the decisions or the brainstorming page.

### Example: a source not in the default pattern

A third source, `team`, is a repository with only `home/AGENTS.md` and `home/.claude/settings.json`, and no `setup/` folder.
The scripts report one note for it, never an error.
The agent reads both files, and proposes a machine record in the diff:

- `~/.config/agents/sources/team/setup/instructions.toml`: each line of `home/AGENTS.md` that fits the shared file, as topics, such as a `team-review` workflow topic.
- `~/.config/agents/sources/team/setup/permissions.json`: each permission in `home/.claude/settings.json` that names a tool, as a row in the rule table's format.
- Nothing for the settings keys another part of set-up-machine owns, such as hooks; the report names each one it left out.

On approval, the record is read in `team`'s list position, and the next run proposes only what changed in the source.

### Example: a source with instructions

The same `team` source, used differently on one machine:

```toml
[[source]]
name = "team"
repository = "<org>/<team-repo>"
clone = "~/code/<team-repo>"
instructions = "Take only the review rules from home/AGENTS.md. Skip its installs on this machine."
```

The agent takes only the review lines into the record's `instructions.toml`.
When the team adds a `setup/installs.json` later, the agent records an empty `installs.json`, `{}`, in the record, which replaces the source's file, so `compose.py installs` leaves the team's installs out.

## Error codes

The scripts, `compose.py` and `verify.py` through `scripts/setupmachine/sources.py` and `instructions.py`, report an error for a default-pattern file that exists but breaks its format or a combine rule.
Each error has the code, the source, the file, the place in the file, the detail, the expected value, the fix and the contract section.
`compose.py` prints them on stderr and exits 1; `compose.py --json` prints the same fields as JSON; `verify.py` fails its `setup` line with each one.

| Code | Meaning | Contract section | Fix |
|---|---|---|---|
| `missing-source-list` | No `~/.config/agents/sources.toml`. | 'Source list' | Ask the user for the sources, or none, and write the list. |
| `old-source-md` | The old pointer exists and the source list doesn't. | 'Source list' | Write the source list the fix gives, and remove the old pointer. |
| `missing-clone` | A source isn't cloned at its `clone`, or `--source` names no folder. | 'Source list' | Clone the repository there, or fix `clone`. |
| `duplicate-source` | Two sources have the same `name` or `repository`. | 'Source list' | Rename or remove one. |
| `name-clash` | A source's rows would have the name of a defined role. | 'Source list' | Rename the source. |
| `no-source` | `compose.py` ran with a source list that names no source. | 'Source list' | Add a source, or keep the shared file as its own source. |
| `bad-toml` | A TOML file isn't valid TOML. | 'Source list', or the file's section of 'Default pattern' | Correct the syntax at the line named. |
| `bad-json` | A JSON file isn't valid JSON, or isn't an object. | The file's section of 'Default pattern' | Correct the syntax at the line and column named. |
| `bad-version` | `version` is missing or isn't `1`. | The file's section | Set `version` to `1`. |
| `unknown-key` | A key the format doesn't take. | The file's section | Remove it, or move what it says into a key the format takes. |
| `bad-field` | A key has the wrong type, or a required key is missing. | The file's section | Give the key the expected value. |
| `unknown-role` | A role `global-instructions.toml` doesn't define. | 'Default pattern' > `setup/instructions.toml` | Rename it to a defined role, or remove it. |
| `source-role` | A source sets a `<name>-repo` or `path-to-<name>-repo` row. | 'Default pattern' > `setup/instructions.toml` | Remove it; the source list fills it. |
| `duplicate-role` | Two sources or records set the same role. | 'Default pattern' > `setup/instructions.toml` | Keep it in the source whose purpose fits it. |
| `duplicate-topic` | Two topics, in one file or in two sources, have the same `id`. | 'Default pattern' > `setup/instructions.toml` | Keep it in one source, or rename one. |
| `old-instructions-md` | A source still has `setup/instructions.md`. | 'Default pattern' > `setup/instructions.toml` | Move its parts into topics, and delete it. |
| `no-instructions` | No source or record has `setup/instructions.toml`. | 'Source reading' | Read the sources and the shared file, and record `instructions.toml` in a machine record. |
| `bad-permission` | A permission row breaks the rule table's format. | 'Default pattern' > `setup/permissions.json` | Correct the row the error names. |
| `duplicate-permission` | A permission id is used twice, or is a rule-table id. | 'Default pattern' > `setup/permissions.json` | Keep the row in one source, or rename it. |
| `unknown-harness` | A harness id or environment set-up-machine doesn't know. | 'Default pattern' > `setup/installs.json` or `setup/harnesses.json` | Use an id from `SKILL.md` > 'Harnesses'. |
| `duplicate-install` | A group, a command name, or a plugin name for one harness is defined twice. | 'Default pattern' > `setup/installs.json` | Remove one entry. |
| `unknown-group` | An entry names a group no `groups` list defines. | 'Default pattern' > `setup/installs.json` | Define the group, or fix the name. |
| `ignored-install` | An `ignore` name is a skill an entry installs. | 'Default pattern' > `setup/installs.json` | Remove it from one of the two. |
| `unknown-placeholder` | A `<role>` placeholder in `setup/installs.json` names no role with a value. | 'Default pattern' > `setup/installs.json` | Fix the name, set the role in a source's `setup/instructions.toml`, or write the value. |
| `path-outside-repo` | A `setup/harnesses.json` path leads out of its source. | 'Default pattern' > `setup/harnesses.json` | Move the file into the source. |
| `missing-file` | A `setup/harnesses.json` path names no file. | 'Default pattern' > `setup/harnesses.json` | Create the file, or fix the path. |
| `old-python` | Python is older than 3.11, so TOML can't be read. | 'Source list' | Run the script with a newer `python3`. |
| `bad-skill-file` | set-up-machine's own `global-instructions.toml` is malformed. | 'Default pattern' | Reinstall the skill; this is no source's error. |

**When a script reports an error:** fix the file in the source with the error's fix and contract section, and run the script again.
Ask the user only for a judgement, such as which source owns a role or a topic.
For a source the user doesn't own, put the fix in its machine record instead.
