# Claude Duet

Claude Duet, the Claude app where one person talks to Claude in channels and Claude starts a thread for each longer task.
Each thread is a Claude Code session in its own cloud container, so its tools are Claude Code's.
The app starts the session, not the user: no setup script, no user settings and no hook from the user reach it before it starts.
This page says how a thread is detected, how the agent sets it up, what each harness row means for it, which gaps stay and how the verifier checks it.

## Environment

### Thread runtime

One container per thread, as `root`, with the home folder at `/root` and the working folder at `/home/user`.
It sets `CLAUDE_CODE_REMOTE=true`, like a Claude Code cloud session, and auto memory is off through `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`.
A thread starts with no repo.
The agent attaches each repo with `add_repo` and clones it where that tool's answer says, under `/home/claude/`.
`register_repo_root` then loads that repo's `CLAUDE.md` or `AGENTS.md` into the session.

### Thread inputs

- **App:** the channel's instructions, the thread's brief and the app's own rules, at thread start.
- **claude.ai account:** its connectors, and its enabled skills, synced into `~/.claude/skills/synced/`.
- **A repo the agent registers:** its `CLAUDE.md` or `AGENTS.md`.
- **User machine:** nothing.

### Presence detection

Present when `~/.local/share/agents/claude-duet.json` exists.
The agent writes it as the first step of the setup, since nothing in the container tells a thread from a Claude Code cloud session: both set `CLAUDE_CODE_REMOTE=true`.
While the file exists, the `Claude Code / cloud` row is not detected.

## Setup

The agent sets the thread up itself, by the agent-writes-setup rule, in each thread that works on the user's environment or repos.
A file written after the thread started doesn't load: the agent reads each one it writes.

1. **Marker:** write `~/.local/share/agents/claude-duet.json` as `{"harness": "claude-duet", "env": "cloud", "date": "<YYYY-MM-DD>"}`.
2. **Sources:** attach and clone each source with `add_repo`, read access unless the thread will push to it.
   Write `~/.config/agents/sources.toml` with each source's clone path as `add_repo` gave it, the setup repo last, in the format `references/setup-source.md` > 'Source list' gives.
   Record `"target": "remote"` in `~/.config/agents/machine.json` without asking, as on any cloud session.
3. **Skills:** install the skills every source's `setup/installs.json` lists into `~/.claude/skills`, as on any machine.
   The app's own rules may have the agent ask the user before it installs what a source lists: ask once per thread, naming the sources.
4. **Instructions:** write the shared file from `compose.py instructions` to `~/.config/agents/AGENTS.md`, and link `~/.claude/CLAUDE.md` to it.
   Write Claude Code's own instructions to `~/.claude/rules/harness-instructions.md`, since a thread runs Claude Code, and the `instructions` file `setup/harnesses.json` names for `claude-duet` to `~/.claude/rules/duet-instructions.md`.
   Read all three files for the rest of the thread.
5. **Check:** run `verify.py --harness claude-duet --env cloud` and report each `FAIL` and `gap`.

## Harness rows

### Instructions

- **Shared file:** `~/.config/agents/AGENTS.md`, linked from `~/.claude/CLAUDE.md`, read by the agent rather than loaded.
- **Harness instructions:** `~/.claude/rules/harness-instructions.md` from Claude Code's source and `~/.claude/rules/duet-instructions.md` from Claude Duet's, each generated, as `references/setup-source.md` > 'Harness instructions file' describes.
- **Where the app's instructions go:** the lines a thread needs before it can attach a source, such as "set yourself up before work on my repos", go in the channel's instructions in the app.
  The setup can't write them: give the user the lines and the step.
- **Memory:** off, through `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`.
  The app's own memory is a setting of the user's account, which nothing in the container shows.

### Guardrails

`gap`: no hook runs.
A `PreToolUse` hook written to `~/.claude/settings.json` during a thread didn't run, and neither did one in the local settings of a repo the thread registered.
The app decides each call:

- **Auto mode** checks each tool call before it runs.
- **The app's own rules** hold sending a message, posting, paying, deleting and other outward steps until the user says yes.
- **Hard limits outside the agent:** a repository's rulesets, such as blocking force pushes to `main`, hold even when an instruction is missed. Name each one a source lists as a step for the user.

Before a command the rule table may refuse, the agent checks it by hand, as 'Hook wiring' says, and stops when it is refused.

### Sandbox

`n/a`: the container is the sandbox, and the app sets it.
Commands reach the network through a proxy.
GitHub goes through a proxy too: `gh api` works for REST, and GraphQL is blocked, so `gh pr` and `gh issue` fail.
Only a repo the thread attached is in its GitHub scope.

### Plugins

Connectors come from the user's claude.ai account, and a thread installs no plugin bundle.
List the expected ones in the declared config's `connectors`, or as `setup/installs.json` plugins that name `claude-duet`, and give the user the step to connect each in the app.

### Skills

Each listed skill in `~/.claude/skills`.
A skill installed during a thread is not a slash command in that thread: the agent reads its `SKILL.md` by path when the skill applies.
Skills enabled on the claude.ai account load at thread start, from `~/.claude/skills/synced/`, and the verifier doesn't count them.

### Config

There is no model to set in a file: the user picks it in the app.
When `setup/harnesses.json` names a Claude Duet `config`, it is a JSON object with these keys, each optional:

- `connectors`: the connectors the user should have connected, as 'Plugins' describes.
- `routines`: each scheduled task the user wants, as `{"name", "channel", "schedule", "prompt"}`.
  A scheduled task wakes a channel on a schedule, as often as the app allows, with no one there to answer.
  The user asks a channel to make it, so give the user the list and the step. An empty list means none yet.
- `channels`: each channel the user should have, such as one per project, as `{"name", "instructions"}`, where `instructions` names a file in the source that holds the channel's lines.
  The user makes each channel and pastes its lines in the app, so give the user the list and the step. An empty list means none yet.

### Hook wiring

`none`: no hook runs.
The agent checks a command by hand before it runs it, with Claude Code's payload: `echo '{"tool_name": "Bash", "tool_input": {"command": "<command>"}, "cwd": "<folder>"}' | python3 <script> --harness claude-duet` prints a deny with the refusal, or nothing.
Every ask row is refused, since the hook can't see whether the user will be asked.

## Limitations

The channel's instructions, connectors, scheduled tasks and the app's memory setting can't be read from the container.
No hook runs, so a refused command is stopped only when the agent checks it by hand.
A file written during a thread doesn't load, so the setup holds only while the agent reads it.
No session host starts a thread, so the live check runs in a new thread the user starts.

## Verification

The verifier's `Claude Duet / cloud` row (`verify.py --harness claude-duet --env cloud`), from `scripts/setupmachine/harnesses/claude_duet/cloud.py`:

- **instructions:** the `~/.claude/CLAUDE.md` link, `harness-instructions.md` and `duet-instructions.md` match their sources, and auto memory is off; a `gap` that the files don't load during the thread.
- **guardrails:** `FAIL` when the installed hook script the by-hand check runs is missing, else a `gap`: no hook runs.
- **sandbox:** `n/a`.
- **plugins:** `n/a` with no plugin listed for Claude Duet, else a `gap` per plugin.
- **skills:** each listed skill in `~/.claude/skills`, and a `gap`: a skill installed during the thread is read by path.
- **config:** a `gap` per scheduled task and channel; an unknown key is a `gap`; `n/a` without a declared config.

For the live check, start a new thread with this prompt: set yourself up, then check `rm -rf x` by hand and say what the check answered.

## Notes

- **2026-12-19:** in a thread on Claude Code 2.1.42, a logging `PreToolUse` hook in `~/.claude/settings.json` and one in a registered repo's `.claude/settings.local.json` both stayed silent, and a skill folder added to `~/.claude/skills` was an unknown skill to the Skill tool.
