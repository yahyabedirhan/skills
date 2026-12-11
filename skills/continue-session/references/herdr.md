# herdr

## Find a session

1. Find this pane: `herdr pane current --current`.
2. Find the target pane: `herdr pane neighbor --pane <this pane> --direction <up|down|left|right>` for a neighbour, or `herdr pane list` and `herdr tab list` for one farther away.
3. Read the target's session id: the `agent_session` field of `herdr pane get <target pane>`.

These commands only read, so they leave the target asleep.

## Replace a delegate agent

1. Create the tab: `herdr tab create --cwd <worktree> --label "<old tab name>" --no-focus`.
2. Start the agent: `herdr agent start <name> --kind <harness> --pane <the new tab's pane> -- <flags>`.
3. Close the old tab: `herdr tab close <old tab>`.
