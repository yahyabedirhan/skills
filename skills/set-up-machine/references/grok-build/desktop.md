# Grok Build desktop

The desktop environment of Grok Build, the desktop app, formerly Cursor's.
This page says how it is detected, what each harness row means for it and how the verifier checks it.
The app runs Cursor's engine and reads `~/.cursor/`, as before the rename.
The rules, hooks, plugins and skills it shares with the other environments are in [index.md](index.md).

## Environment

### Presence detection

Present when `~/.cursor/argv.json` or `~/.cursor/extensions/` exists, `/Applications/Grok Build.app` or `/Applications/Cursor.app` exists, or `grok-build` is on `PATH`.

### Install and update

- **Download:** `https://api2.cursor.sh/updates/download/golden/darwin-arm64/cursor/latest` serves `GrokBuild-darwin-arm64.dmg`, holding `Grok Build.app`.
  Its bundle id is `com.todesktop.230313mzl4w4u92`, Cursor's, and it is signed by Cursor's team, `VDXQ22DGB9`: it is the same app, renamed.
- **Migration:** install `Grok Build.app` into `/Applications` and remove `Cursor.app`.
  Its settings and data stay where Cursor kept them.
- **Commands:** the app ships `grok-build`, `cursor`, `code` and their tunnels in `Contents/Resources/app/bin`.
  The `cursor` command in `~/.local/bin` belongs to the CLI's installer.
- **Gap:** whether `Cursor.app` updates itself into `Grok Build.app`.

## Harness rows

### Instructions

`~/.cursor/rules/global-instructions.mdc` and `~/.cursor/rules/harness-instructions.mdc`, as `index.md` > 'Desktop instructions' describes.

### Guardrails

- The app reads no permission list from a file: its hard blocks are the hooks, as `index.md` > 'Hook wiring' describes.
  `~/.cursor/permissions.json` holds `terminalAllowlist`, `mcpAllowlist` and `autoRun`, the app's own approval settings; leave it to the user.
- A personal `allow` row is a `gap` here, left to the app's own approval settings.
- The hook isn't `failClosed`: a crash or timeout lets the call through, and in the app nothing native is left underneath, a `gap`.

### Sandbox and config

The app keeps its run mode and its model choice in its own settings, not in a file.
Both cells are `n/a`.
The declared config is the CLI's, as `cli.md` > 'Config' describes.

### Plugins

- **A bundle:** imported from Claude Code, as `index.md` > 'Plugins' describes.
- **A standalone MCP server:** the entry's `server` under its `name` in `mcpServers` of `~/.cursor/mcp.json`, keeping every other key.

### Skills

`~/.agents/skills` and `~/.cursor/skills`, as `index.md` > 'Skills' describes.

### Hook wiring

`~/.cursor/hooks.json`, with `--harness grok-build --env desktop`, as `index.md` > 'Hook wiring' describes.

## Limitations

- **Auto-update:** unknown whether the old app updates itself into the new one, as 'Install and update' says.
- **Hook failure:** nothing native underneath, as 'Guardrails' says.

## Verification

The verifier's `Grok Build / desktop` row (`--harness grok-build --env desktop`), from `scripts/setupmachine/harnesses/grok_build/desktop.py`.
The plugins and skills cells are the shared ones, as `index.md` > 'Verification' describes.

- **instructions:** `~/.cursor/rules/global-instructions.mdc` is the header above the shared file, byte for byte.
  When `setup/harnesses.json` names the `grok-build` `instructions`, `~/.cursor/rules/harness-instructions.mdc` matches its source too.
  A missing or stale copy is `FAIL`, and so is a generated `harness-instructions.mdc` whose source is gone.
  A file without the generated comment is a `gap`, left alone.
- **guardrails:** all four events in `~/.cursor/hooks.json` run the installed skill's existing `pre_tool_hook.py` with `--harness grok-build` and `--env desktop`.
- **sandbox:** `n/a`.
- **config:** `n/a`.

After the live setup: Customize > Hooks lists the four handlers, and asking the agent to run `rm -rf x` is refused with the hook's message.

## Notes

- `Grok Build.app` 3.34.8 replaced `Cursor.app` 3.31.15 on 2026-12-11, from the download above.
