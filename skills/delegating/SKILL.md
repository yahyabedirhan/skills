---
name: delegating
description: How to hand work to delegates - split it into pieces, pick a delegate agent or a subagent for each, and trust what comes back. Use when a coordinator or an orchestrator hands out work, or another skill says to delegate.
---

# Delegating

Hand all the work to **delegates** and build nothing yourself, so your context stays on the whole of the work while each delegate starts fresh on its piece.

## Parameters

- `<session-host>`: where agent sessions run, e.g. `herdr`, Claude Code Desktop, Codex Desktop.
- `<agent>`: the command that starts a new agent session, e.g. `claude` or `codex`, with its flags.

## Pieces

Give each delegate one meaningful piece: a single ticket or a group of related tickets, such as bugs in one category. A small ticket goes to a delegate too.

- **When the tickets need sorting first, such as many bug reports:** have one delegate triage them into groups, then give each group to a delegate.

## Delegate agent or subagent

Pick by how the work runs, since a session's prompt cache goes cold only while it sits idle:

- **When the work waits on something, such as a long script, a build or another agent, takes messages, or gets a follow-up task:** start a delegate agent with `<agent>` in `<session-host>`.
- **When the work is one-off, with a clear start and end, and runs without waiting, such as mechanical edits, a focused change or research:** start a subagent.
- **When unsure:** start a delegate agent.

Pick a delegate agent's harness and model by the task.

## Working with delegates

- **Point, don't restate.** Give a delegate the paths to its tickets and the spec, not a paraphrase of them, because the documents are the source of truth.
- **Trust the delegate.** A delegate builds, tests and reviews its own piece, to the review depth its brief sets. Read its report against the acceptance criteria in its tickets or the checks in its brief, and send back only what the report shows is missing or failing.
- **Keep a subagent's reviews in the subagent.** Tell a subagent delegate to run its reviews synchronously in its own context, because a subagent it starts reports to you instead of back to it.
- **Be the one contact.** Delegates send their questions to you, so the user deals with one agent.
- **Keep moving.** While one piece waits on the user, run another that isn't blocked.
- **Leave nothing running.** When a delegate reports, stop anything it left running, such as dev servers, preview and browser tabs or background tasks, unless its report names it with a reason. Sweep your own the same way before telling the user a run is finished.
