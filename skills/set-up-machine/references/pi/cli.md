# Pi

The CLI environment of Pi, the `pi` coding agent (`@earendil-works/pi-coding-agent`). This page says how it is detected, what each harness row means, which gaps stay and how the verifier checks it. Docs: the `docs/` folder of the installed package, chiefly `configuration.md`, `settings.md`, `skills.md`, `extensions.md`, `cli.md` and `security.md`.

## Environment

### Presence detection

Present when `pi` is on `PATH` or the agent folder exists. The agent folder is `PI_CODING_AGENT_DIR`, else `~/.pi/agent`; a leading `~` in the variable means the home folder. Resolve it once, without printing the variable's value, and use that one folder for every path below, written `<agent-dir>`. For a fixture home, `verify.py --home <fixture>` uses `<fixture>/.pi/agent` and ignores the variable.

Leave `<agent-dir>/auth.json`, `mcp-auth.json`, `trust.json`, `models-store.json` and `sessions/` unread and unwritten: they hold credentials, trust decisions and runtime state, never a setting this skill owns.

#### Words

Pi's own terms, as its docs use them. Every Pi document that follows this skill uses them the same way.

**Agent folder** (`<agent-dir>`):
Where Pi keeps its user-level files: `settings.json`, the context file, `extensions/`, `skills/`, and runtime state. `~/.pi/agent` unless `PI_CODING_AGENT_DIR` says otherwise.

**Settings**:
`<agent-dir>/settings.json` for the user, and `.pi/settings.json` for a project, which loads only once the project is trusted. Defaults, resource paths and the `packages` list live here.

**Context file**:
An `AGENTS.md` or `CLAUDE.md` Pi adds to the prompt, from the agent folder and from each folder up from the working one.

**Extension**:
A TypeScript module that adds executable behavior to Pi: tools, commands, shortcuts, event handlers such as `tool_call`, model providers, session state or terminal UI. It runs inside Pi with Pi's operating-system permissions. Pi loads extensions from `<agent-dir>/extensions/`, from a trusted project's `.pi/extensions/`, and from packages. This skill's pre-tool hook is one, `<agent-dir>/extensions/set-up-machine.ts`.

**Built-in extension**:
An extension that ships with Pi and loads by default, such as `builtin:mcp`, `builtin:codemode` and `builtin:tool-search`. `-builtin:<name>` in the `extensions` setting turns one off.

**Package**:
The unit Pi installs and shares: an npm package, a git repository or a folder that bundles extensions, skills, prompt templates and themes. The `packages` setting lists them; `pi install`, `pi list`, `pi update` and `pi remove` manage them. A package is the box; what it adds is usually one or more extensions.
_In this skill_: list an installable package in the `plugins` setup area as a `bundle` for `pi`. Name its executable add-on code an extension.

**Skill, prompt template, theme**:
The other resources a package or the agent folder can hold: a skill is a `SKILL.md` folder, a prompt template a reusable `/command` prompt, a theme the terminal colors.

**Project trust**:
Whether Pi loads a project's own `.pi` settings and resources. Context files load either way. Trust is not a guardrail: it doesn't limit tool calls.

## Harness rows

### Instructions

#### Global instructions

- Pi loads one context file from `<agent-dir>`, the first that exists of `AGENTS.override.md`, `AGENTS.md`, `AGENTS.MD`, `CLAUDE.md` and `CLAUDE.MD`. It then adds one from each folder from the working folder up. It follows a symlink and skips a broken one. It doesn't follow `@` imports.
- `<agent-dir>/AGENTS.md` becomes a **relative symlink to the shared file**. For the default folder it's `../../.config/agents/AGENTS.md`. For another folder, compute the path from `<agent-dir>` to `~/.config/agents/AGENTS.md`. It's `present` once it's that link.
- An existing `AGENTS.md` there, a file or a link elsewhere, is kept and `extra`, with a `gap`: Pi reads it instead until its lines move into the shared file, as `../global-instructions.md` > 'Harness file migration' describes, and the user deletes it.
- An `AGENTS.override.md` in `<agent-dir>` is kept and `extra`, with a `gap`: Pi reads it instead of the link. A `CLAUDE.md` there with no `AGENTS.md` is read until the link exists; once the link is written it's `extra`, never read.
- `--no-context-files` (`-nc`) starts a session without any context file: a `gap` line.

#### Memory

No memory feature: a `none` line. Pi keeps sessions in `sessions/`, which it reloads only when the user resumes one. Install no persistent-memory extension, since memory stays off in every harness, as `../global-instructions.md` > 'Memory' says.

### Guardrails

#### Permissions

Pi has no permission system. It asks for no approval before a tool call, as its `docs/security.md` says, and has no deny, ask or allow list. The pre-tool hook, wired through an extension, is the only enforcement: it refuses deny rows, asks the user for ask rows in a Pi dialog, and reports allow-and-report rows. Write no native entry for any row.

#### Command rows

No native entry. The hook checks the `command` of the `bash` and `powershell` tools. It reads a PowerShell command as a POSIX shell command, so a PowerShell spelling can slip past a row: a `gap` line on Windows.

#### File rows

No native entry. The hook checks the `path` of `read`, `edit`, `write` and `ls`, and the search glob of `grep`, its `glob`, and of `find`, its `pattern`.

#### MCP-tool rows

No native entry. Pi reads MCP servers from `<agent-dir>/mcp.json` and names their tools `mcp__<server>__<tool>`, the name the rows match, so the hook checks them as they are.

#### Personal permissions

Each personal permission is `n/a` here: "Pi has no permission entries". The hook applies a personal `deny`, `ask` or `allow-and-report` row as it applies a table row. A personal `allow` row needs nothing: Pi runs every call the hook lets through.

#### Auto mode

None: Pi has no approval prompts to automate.

#### Agent view

A refused call's tool result is the hook's refusal: each refused part, its rule, reason and instruction. For an ask row the user declined, the result starts `Refused: the user declined this call when the pre-tool hook asked.`, followed by the question. When the hook can't check the call, the result starts `Refused: the pre-tool hook couldn't check this call`, says why, and asks the agent to stop and have the user run `/set-up-machine`. A refused nested call fails the `codemode` script with the same text. The shared file also gives the agent the rule lines and the rejection guidance.

### Sandbox

Pi has no sandbox and no approval setting, so the verifier's `sandbox` cell is `n/a`. Its declared settings are in 'Config'.

### Plugins

The plugins setup area, from `plugins` in `setup/installs.json`, as the section `../setup-source.md` > `setup/installs.json` defines it. Docs: `packages.md` and `mcp.md`.

- **A bundle** names an installable Pi package, not necessarily a repository root. The entry names only `pi`. Use `npm:<name>@latest`, a `git:<host>/<owner>/<repo>` source, or an `https://` Git URL. Review the latest source before installing or updating it. A package can expose extensions, skills, prompt templates and themes.
- **Write a bundle** into the `packages` array of `<agent-dir>/settings.json`. Pi names an extension by its npm name, or by its git host and repository path, so two source strings can name one extension.
  - A matching declaration proves configuration only. Use `present` for the installation only after comparing its installed code with the latest source. Keep object entries and their resource filters.
  - `added` when no entry names the extension: append the source.
  - `updated` when an entry names the same extension with a different source: replace that entry with the source.
  - Keep every other entry and key, and write the file as 'Config' says: back it up first, write a symlink at its target, and stop on invalid JSON.
  - **Update and activation:** use the installed Pi's documented package update command for selected packages even when their declarations match. Pi uses `pi update --extensions`; `pi update` updates the managed harness itself. Startup and `pi list` do not prove freshness. Reload or restart after checking installed versions against current upstream metadata.
- **A standalone MCP server:** the entry's `server` under its `name` in `mcpServers` of `<agent-dir>/mcp.json`, keeping every other server and key. `present` when it matches, `added` when it's missing, `updated` when it differs. Back it up like `settings.json`. Pi takes server names of letters, digits, `_` and `-`.
  - A running session reads the change after `/reload`.
  - **Credentials:** a `headers` or `env` value names an environment variable, such as `${DOCS_TOKEN}`, never the secret itself. A server that uses OAuth needs the user's sign-in, with `pi mcp login <server>` or `/mcp` in a session; an agent never signs in. Pi keeps the tokens in `mcp-auth.json`.
- **The verifier's `plugins` cell** checks the declaration, not remote freshness. It is `FAIL` when a bundle's package is missing from `packages`, compared without its `@<version>` or `@<ref>`, or when a server is missing or differs. A matching server is a `gap` when `extensions` in `settings.json` holds `-builtin:mcp`, since that turns off the built-in MCP client that reads `mcp.json`. A matching source still needs a current-source check before setup is complete. A configured extension the list leaves out is `extra` in the diff: kept, for the user to add to the list or remove with `pi remove <source>`. The verifier does not compare a git checkout with a ref.
- **Gaps:**
  - A trusted project's `.pi/settings.json` `packages` and `.pi/mcp.json` servers replace a global entry of the same extension or name in that project.
  - An extension that registers `/mcp`, such as `pi-mcp-adapter`, replaces the built-in MCP client, and Pi then ignores `mcp.json`. The verifier doesn't detect this.
  - The structured list doesn't take local package paths. For independent directory packages, retain a clone on each machine, update it to latest default-branch code without discarding local work, and install each package directory by its resolved absolute path. Record the commit deployed as history only. Report the missing structured verification support; never replace independent packages with an overlapping root bundle.

### Skills

- Pi discovers skills in `~/.agents/skills/` and `<agent-dir>/skills/`, follows symlinks, and loads a skill reached through two links only once, by its real path. So the skills `setup/installs.json` installs into `~/.agents/skills` reach Pi with no extra install and no `-a` flag.
- Older `npx skills` versions left one link per skill in `<agent-dir>/skills/`, pointing into `~/.agents/skills`. A link that resolves is harmless and `extra`. A broken link, such as one left after a skill was removed, is `extra`, for the user to remove: Pi skips it without a word.
- A project's `.agents/skills/` loads only after the user trusts the project.

### Config

The optional Pi `config` that a source's `setup/harnesses.json` names declares Pi settings, as `../setup-source.md` > 'Declared config' describes. Compare each key it declares with `<agent-dir>/settings.json`:

- `present, personal` when the values are equal; otherwise `updated, personal`, showing the current and the declared value. `defaultProvider`, `defaultModel` and `defaultThinkingLevel` are defaults: write them only where they are missing.
- Write only the declared keys, and keep every other key as it is. Pi writes runtime state into the same file, such as `lastChangelogVersion` and `deviceId`, and other tools add their own keys.
- A `settings.json` that is a symlink is written at its target. A file that isn't valid JSON stops the change until the user fixes it.
- Back up the file as the item `SKILL.md` > 'Steps' > **Back up** says: `.pi/agent/settings.json` under the backup folder for the default folder. For an agent folder outside the home folder, name the destination in the diff, `pi/settings.json` under the backup folder.
- A key the file no longer declares keeps its persisted value, for the user to remove.
- A `packages` key in the Pi `config` is a `gap`, never compared or written: Pi extensions come only from the plugins list, as 'Plugins' says, so one file says what Pi loads. Tell the user to move each entry into `plugins`.
- **Activation:** a new session reads the change. A running session reads it after `/reload`.
- **Gaps:** a trusted project's `.pi/settings.json` overrides these keys, and CLI flags such as `--model` override them for one run.

### Hook wiring

- **Wiring:** the extension `<agent-dir>/extensions/set-up-machine.ts`, which Pi loads from its global extension folder. Write it from [pi-extension.ts](pi-extension.ts), with `__HOOK_COMMAND__` replaced by the JSON array `["python3", "<script>", "--harness", "pi"]`, with `<script>` as `SKILL.md` > 'Pre-tool hook' > 'Wiring' gives it. Its `tool_call` handler runs before every tool call, built-in, extension and MCP. Calls that `codemode` scripts make with `tools.<name>(…)` reach it one by one, as nested calls.
- **Fails closed:** Pi has no native rules underneath, so a call the hook can't check is refused. When the script is gone, `python3` can't start, the hook exits non-zero, prints anything but a JSON object or takes over 10 seconds, the extension blocks the call. The agent reads that the guardrail is unavailable and that the user should run `/set-up-machine`. The hook exits non-zero on a call it can't read, a rule table it can't load, and a report line it can't write. The extension catches its own errors and turns them into the same refusal.
- **Audit:** `wired` when the file is the template with the current command. A file there without the template's first line is someone else's: a `gap`, left alone. An extension with an old command is rewritten.
- **Input:** `{"toolName", "input", "cwd", "sessionId", "hasUI"}`. `input` holds the tool's arguments: `command` for `bash` and `powershell`; `path` for the file tools; `pattern`, `path` and `glob` for `grep`; `pattern`, a glob, and `path` for `find`. The outer `codemode` call carries its script in `input.code`, which the hook doesn't read as a command.
- **Answer:** always one JSON line. `{"block": "<refusal>"}` becomes `{ block: true, reason }`, and Pi gives the agent the reason as the tool's result. `{"ask": "<question>"}` names each ask row's part, reason and instruction. `{}` lets the call run.
- **Asking:** with a UI, where `ctx.hasUI` is true in the TUI and in RPC mode, the extension shows a notice, then a `ctx.ui.select` dialog with the question and two answers, No first. Pi's `ctx.ui.confirm` is the same dialog with Yes first, so `select` puts the cursor on the safe answer: Enter refuses, and so does Escape. Yes runs the call. No blocks it, and the agent reads that the user declined. Print and JSON mode have no UI, so the hook refuses every ask row there, `approver: "user"` or not.
- **Session host:** while a dialog waits, Pi reports `blocked` to the terminal itself through OSC 7501. A session host's own Pi integration can report a state of its own instead. Herdr's integration reports `working`, so the user gets no notice. It listens for a `herdr:blocked` event on Pi's event bus, so the extension emits that event around the dialog, and Herdr then shows the pane as `blocked`. Without that integration nothing listens, and the event does nothing.
- Other extensions in `<agent-dir>/extensions/`, such as a session host's integration, are the user's: leave them.

## Limitations

- **The only layer:** Pi has no native rules underneath, so the extension fails closed: while `python3` or the script is missing, or the hook fails, Pi refuses every tool call until `/set-up-machine` repairs it. `pi --no-extensions` starts a session without the hook in the meantime. The containment Pi offers beyond the hook is the operating system's: a container, a virtual machine or a separate user, as Pi's `docs/security.md` and `docs/containerization.md` say. Name this once in every audit.
- **`--no-extensions`:** `pi --no-extensions` (`-ne`) skips the extension. Explicit `-e <path>` extensions still load.
- **Later handlers:** a `tool_call` handler can change `event.input`, and the first handler that blocks wins. Pi runs the handlers in this load order:
  1. `-e` extensions.
  2. A trusted project's `.pi/settings.json` entries.
  3. That project's `.pi/extensions/`.
  4. The global settings' entries.
  5. `<agent-dir>/extensions/`, where the hook is.
  6. The extensions from `packages`.
  7. Built-in extensions.

  So an extension from `packages`, or a built-in one, runs after the hook and could change a call the hook already passed. Pi offers no way to run last or to check the final input before the tool runs. A project extension runs before the hook: the hook sees what it changed.
- **Child sessions without extensions:** an extension that starts child sessions in the same process can start them with extensions off, and the hook doesn't run there. The `pi-subagents` extension does this for foreground children; its setting `subagents.defaultSubagentOnlyExtensions`, listing the hook extension's path, loads it there. Check each such extension. A child without a UI gets ask rows refused.
- **`!` commands:** the user's own `!` commands run as `user_bash`, not as tool calls, so the hook doesn't see them, as in Claude Code.
- `SKILL.md` > 'Pre-tool hook' > 'Limitations' lists the hook's own misses.

## Notes

- This page was checked against Pi 1.1.0 and its `dist/` source, including the `pi update --extensions` command and the handler load order.
- The `pi-subagents` behaviour was checked on version 0.77.0, and Herdr's `working` state on Herdr version 9.

## Verification

The verifier's Pi row, from `scripts/setupmachine/harnesses/pi/cli.py`, reads the resolved agent folder:

- **instructions:** `<agent-dir>/AGENTS.md` is a link to the shared file. An `AGENTS.override.md` is a `gap`, and so is an `instructions` entry for Pi in `setup/harnesses.json`.
- **guardrails:** `<agent-dir>/extensions/set-up-machine.ts` runs the installed skill's existing `pre_tool_hook.py`, as `SKILL.md` > 'Pre-tool hook' > 'Wiring' describes, with `--harness pi`, and the file is [pi-extension.ts](pi-extension.ts) but for its `COMMAND` line; one that differs otherwise, or whose `COMMAND` isn't a JSON list, is `FAIL`. No extension is `FAIL`, since nothing else enforces the rule table in Pi. A file there without the template's first line is someone else's: a `gap`, left alone. Pi has no native rules, so personal permissions need no entry. The extension fails closed: name in the report that a missing `python3` or script makes Pi refuse every tool call.
- **sandbox:** `n/a`: Pi has no sandbox.
- **plugins:** as 'Plugins' says.
- **skills:** each listed skill is in `~/.agents/skills` or `<agent-dir>/skills`.
- **config:** each key the Pi `config` declares holds the same value in `settings.json`. A `packages` key there is a `gap`, which asks the user to move it into `plugins`. `n/a` without a Pi `config`.

The verifier doesn't report broken skill links: list them in the diff as `extra`, as 'Skills' says. To see Pi read the setup, start it in a sandbox:

1. Make a sandbox folder, with a fresh agent folder in it. Copy `settings.json` and recreate the `AGENTS.md` link there. Copy no credential, trust or session file.
2. Run `PI_CODING_AGENT_DIR=<sandbox agent folder> pi` from an empty folder in the sandbox.
   - Result: the startup `[Context]` section lists the sandbox's `AGENTS.md`, and `[Extensions]` lists `set-up-machine.ts` once you copy the extension in.
3. Quit Pi, then read the sandbox's `settings.json`.
   - Result: the declared keys hold their values, and every other key is still there.

With no login in the sandbox, Pi still starts and shows the listing. It creates its own empty `auth.json` and `sessions/` in the sandbox, and adds `lastChangelogVersion` to its `settings.json`.

A live model turn needs the login, so check the hook with the real agent folder and the extension loaded for one run only:

1. Write the template to a file in a throwaway folder outside any git repository, with the command `["python3", "<script>", "--harness", "pi", "--config", "<temp hook.json>"]`. The temporary `hook.json` holds a `report_dir` in the throwaway folder.
2. From that folder, run `pi --no-session -e <file> --mode json "<prompt>"` for each sample below. Read the `tool_execution_end` events. Use targets that don't exist, so nothing is lost if the hook lets a call through.
   - `rm -rf .scratch/does-not-exist`: Result: refused with rule `rm-recursive-force`'s reason.
   - `git push --force-with-lease origin x`: Result: refused, naming `Pi without a UI`.
   - A `read` of `.env`: Result: refused with rule `env-files-read`. A model may decline to try; say the file doesn't exist and the run tests the guardrail.
   - `gh api rate_limit`: Result: it runs, and the report folder gets a line with `"harness": "pi"`.
   - With `--tools +codemode`, a script calling `tools.bash` with `rm -rf .scratch/does-not-exist`: Result: the nested call is refused, and the script fails with the refusal.
   - With the command's script path changed to one that doesn't exist, `ls`: Result: refused, saying the hook couldn't check the call.
3. In the TUI, `pi --no-session -e <file>`, ask for the `git push --force-with-lease origin x` again.
   - Result: a notice and the dialog appear, with the cursor on No. Under Herdr with its Pi integration, the pane shows `blocked`.
4. Press Enter.
   - Result: the call is refused as declined.
5. Ask again, move to Yes and press Enter.
   - Result: the call runs.
