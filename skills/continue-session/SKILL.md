---
name: continue-session
description: Continue another session's work by reading its transcript, without sending it input. Use when the user asks to continue, pick up or take over from another session, named by its session id or by where it sits in the session host, and when a continued coordinator or orchestrator has cold delegate agents to carry on.
argument-hint: "<session id> or its place, such as \"top pane\", \"right tab\" or \"another workspace\""
---

# Continue session

Continue another session's work by reading its transcript, then do the work in this session.
Send the other session no input and leave it unresumed, so it stays asleep: it is usually a **cold session**, idle longer than its harness's prompt cache lasts, and waking it rebuilds its whole history at full price.
A session inside that time is **warm**.

## Parameters

- `<session-host>`: where agent sessions run, e.g. `herdr`, Claude Code Desktop, Codex Desktop.
- `<harness>`: the program the other session runs in, e.g. Claude Code, Codex, Grok Build.

What differs per session host and per harness, such as its commands, where it keeps transcripts and how long its prompt cache lasts, is in `references/<name>.md`, such as [references/herdr.md](references/herdr.md) and [references/claude-code.md](references/claude-code.md).
A harness with no reference file counts as cold after 5 minutes.

## 1. Find the session

- **When the user gives a session id:** use it.
- **When the user gives a place,** such as "top pane" or "left tab": start from this session's own place, find the target with `<session-host>`'s read-only commands from its reference file, and read the session id of the agent there.
  - **When the place is a scope,** such as "another workspace": list the agent sessions in it, leave out this session and the shell panes, and pick by title, working directory and status. Ask the user only when more than one still fits.
  - **When the host reports no session id:** take the newest transcript of that pane's harness whose working directory matches the pane's.

## 2. Read the transcript

Find the transcript on disk where `<harness>`'s reference file says it is kept. Without one, search the harness's folder in the home directory for a file named after the session id.

Start with the last couple of messages, since they usually say where the session left off. Then search the rest rather than reading it whole: the user's requests, the latest tool results and any open decision. Then check the working directory's branch, uncommitted changes and pull requests.

Read on until you can state the goal, what is done, what was in progress when it stopped, and the next step.

## 3. Continue

Give the user that recap in a few lines, then continue the work here, in the session's working directory.

- **When the other session is still working:** tell the user and wait for their word, since two sessions editing one worktree overwrite each other.
- **When the continued session is a coordinator or an orchestrator:** its delegate agents are often cold too. Read [references/delegates.md](references/delegates.md) before the work first needs one of them.
