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

## Review depth

Set each piece's review depth in its brief, by what a mistake in it would cost, since every review loop slows the work:

- **When a mistake would be costly or hard to undo, such as in security or infrastructure:** give the piece its own review loop: a separate, fresh agent reviews it, and the findings go back to the delegate, which improves its work in its own loop.
- **When a mistake would be cheap to catch and undo, such as in a fast prototype or an easily reverted change:** give the piece no review of its own. Once the delegates finish, start one review over their combined work.

## Working with delegates

- **Point, don't restate.** Give a delegate the paths to its tickets and the spec, not a paraphrase of them, because the documents are the source of truth.
- **Trust the delegate.** Every delegate, agent or subagent, builds and tests its own piece and has it reviewed at the depth its brief sets, so only its final report comes to you. Read that report against the acceptance criteria in its tickets or the checks in its brief, and send back only what the report shows is missing or failing.
- **Be the one contact.** Delegates send their questions to you, so the user deals with one agent.
- **Keep moving.** While one piece waits on the user, run another that isn't blocked.
- **Leave nothing running.** When a delegate reports, stop anything it left running, such as dev servers, preview and browser tabs or background tasks, unless its report names it with a reason. Sweep your own the same way before telling the user a run is finished.
