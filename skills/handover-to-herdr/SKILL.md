---
name: handover-to-herdr
description: Start a new agent session in its own `herdr` tab, send it its starting prompt or brief and confirm it's working. Use when a handover, a new agent session or a session's settle runs through `herdr`.
argument-hint: "Worktree path, branch, role or task, model, and the starting prompt"
---

# Handover To Herdr

Open a new agent session in a `herdr` tab and send it its starting prompt. The caller decides what the new session does: `/handover` with a handoff, or any session that starts an agent with a brief. It hands over these inputs:

- **Worktree:** the path the new session works in.
- **Branch:** the worktree's branch, when the work has a branch of its own.
- **Role or task:** the role for an orchestrator or a coordinator; otherwise the new session's task, in a few words, such as `reliability` or `#28: typescript foundation`.
- **Model:** the model or harness the new session runs, in short form, such as `opus`, `sonnet`, `codex` or `grok`.
- **Starting prompt:** the one-line prompt, or a brief, which step 5 sends as a file.

Name the tab in lowercase from these inputs: the role alone, such as `orchestrator`, or `<model> · <task>`, such as `opus · reliability`. A short lowercase name stays readable in the tab bar and in `herdr pane list`.

Run this skill from inside a `herdr` pane or from outside one, such as a desktop-app session. Keep the user's focus unchanged with `--no-focus` wherever supported. Use explicit live IDs for mutations; use caller-aware inspection to discover them.

## Parameters

- `<worktree-tool>`: the tool that makes and frees worktrees, e.g. `treehouse`, or plain git worktrees.
- `<agent>`: the command that starts a new agent session, e.g. `claude` or `codex`, with its flags.

## Steps

When `/settle-session` calls this skill, read `settle-commands.md` instead of these steps.

1. Check that `herdr status` reaches a server and inspect the installed commands' help. Check whether caller context exists with `test -n "$HERDR_PANE_ID"`; when it does, resolve it with `herdr pane current --current` and read the returned pane, terminal, tab and workspace IDs. Inherited IDs can survive a pane move while its live IDs change. From outside a pane, skip caller resolution: without caller context that command can resolve another client's focus.
   - **If no server answers:** say so and hand back to the calling skill, which then works as if there were no session host.
2. Open a tab in the workspace whose checkout is the worktree, or open the worktree as a new workspace from the repository's own workspace. Check each target before and after you change it:
   - **Workspace inventory:** `herdr workspace list` shows each workspace's `worktree`, with its `checkout_path`, `repo_root` and `is_linked_worktree`. Verify the worktree's canonical path and repository with Git.
   - **Pre-mutation check:** immediately before each mutation, refresh the caller when present, inspect the target workspace, tab and pane hierarchy, and compare it with the intended repository and path.
   - **Existing pane:** inspect `herdr pane get <pane_id>` and `herdr pane process-info --pane <pane_id>` for the actual foreground location and occupants; workspace checkout metadata and pane `cwd` alone do not establish process location.
   - **Mismatch or unknown target:** preserve and report it instead of guessing.
   - **Worktree creation:** make the worktree with `<worktree-tool>`, never with `herdr worktree create`.
   - **Post-creation check:** read each creation result for the new IDs, and recheck the new pane's hierarchy, actual location and shell occupancy before starting the agent.
   - **Interrupted or uncertain result:** inspect live state before retrying, so a retry does not create duplicate topology.
   - **Pane move:** after any authorized pane move, use the returned current IDs and inspect them again.

   Then open the tab:
   - **When a workspace's `checkout_path` is the worktree:** add a tab to it with `herdr tab create --workspace <workspace_id> --cwd <worktree> --label "<tab name>" --no-focus`. It returns the tab and its root pane.
   - **Otherwise:** open the worktree as a sub-workspace of the repository's own workspace, the one whose `repo_root` is the repository and whose `is_linked_worktree` is false. Label it with the branch, or with the task when the worktree has no branch of its own, so each sub-workspace shows which branch it holds:

     ```bash
     herdr worktree open --workspace <repo workspace_id> --path <worktree> --label <branch> --no-focus
     ```

     It returns the workspace, its first tab and its root pane. Always pass `--workspace`, because without it a call from outside a pane can fail with `linked_worktree_source`. Rename its first tab to the tab name with `herdr tab rename <tab_id> "<tab name>"`.
   - **When the repository has no workspace:** create one first with `herdr workspace create --cwd <main checkout> --label <repo> --no-focus`. A plain workspace on the main checkout works as the source.
   - **When the user's instructions lay out `herdr`,** such as their own tab names or a tab for shells in each workspace: follow them where they differ from this step.
3. Name the tab's root pane the same as the tab with `herdr pane rename <pane_id> "<tab name>"`, so `herdr pane list` shows what runs where.
4. Start `<agent>` in the tab's root pane as an agent named after the tab: drop the `·` and other punctuation, and join the lowercase words with hyphens, such as `opus-reliability` or `codex-28-typescript-foundation`. When `herdr agent list` already has that name, put the branch first, such as `auth-orchestrator`:

   ```bash
   herdr agent start <name> --kind <kind> --pane <pane_id> -- <agent flags>
   ```

   - **When a startup screen blocks it,** which `agent_not_ready` reports: read the screen with `herdr agent read <name> --source visible`, show it to the maintainer and let them decide. A new worktree path usually shows the harness's "trust this folder?" prompt, which is a security decision, so ask the maintainer to accept it in the tab. Then run `herdr agent wait <name> --until idle`.
5. Resolve the new agent with `herdr agent get <name>` and confirm it still occupies the created terminal and the verified live hierarchy before sending input. Send the starting prompt exactly as the caller wrote it, and confirm the new agent is working. Send a prompt that starts a skill on one line, since `herdr agent prompt` sends it as a paste, and a multi-line paste doesn't start a skill. Send a brief of several lines the same way: write it to a file, such as in the handoff folder, and send one line, `Read your brief at <path>.` Put the prompt in single quotes, so the shell doesn't expand a Codex `$skill` reference, and write each `'` inside it as `'\''`, so an apostrophe doesn't end the string:

   ```bash
   herdr agent prompt <name> '<starting prompt>'
   herdr agent wait <name> --until working --timeout 60000
   ```

   Leave `--wait` off the prompt: it waits until the agent goes idle again, and a long run times out before that.
   - **If the wait times out:** check the agent before you resend anything. `herdr agent get <name>` shows its state, and `herdr agent read <name> --source visible` shows its screen; leave `--lines` off, because it fails while the agent works. The prompt may have arrived anyway, so resend it only when the screen shows it didn't.
6. Once this session's own work is done, read `settle-commands.md` and mark its live tab settled as `settle-commands.md` > 'Settled marker' says. Keep the caller session, its occupied worktree and all Herdr topology open.
7. Give the caller the workspace, tab and pane where the new agent runs, so it can tell the maintainer and send the agent messages.


## References

- [settle-commands.md](settle-commands.md): live caller and occupant inspection, marking the session settled, and preserving its session and topology.
