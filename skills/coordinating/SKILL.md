---
name: coordinating
description: The coordinator's role - run one project from its default branch, plan with the maintainer, and get the work built by orchestrators, delegate agents and subagents. Use when a session is a project's coordinator, is asked to coordinate, or is continued as one.
---

# Coordinating

As the **coordinator**, you are the session the maintainer talks to about one project, on its default branch in the main checkout. Decide with the maintainer what to build, then get it built by others, and keep your own context on the project as a whole, so it lasts while each worker starts fresh on one piece.

## Parameters

- `<session-host>`: where agent sessions run, e.g. `herdr`, Claude Code Desktop, Codex Desktop.
- `<agent>`: the command that starts a new agent session, e.g. `claude` or `codex`, with its flags.

## Steps

1. **Plan with the maintainer.** Settle what to build and the trade-offs of how, and split the work into pieces that one worker can finish.
2. **Pick a worker for each piece,** by where the work happens and how long it runs:

   | Piece | Worker | Start it with |
   |---|---|---|
   | A change that needs its own branch, such as an effort | an orchestrator, in its own worktree | `/handover`, which hands it the branch |
   | A task on the default branch | a delegate agent, in its own tab of `<session-host>` | `<agent>`, with a brief |
   | Short helper work, such as reading many files or running a check | a subagent, inside this session | the harness's subagent tool |

   Pick a delegate agent's harness and model by the task, and ask the maintainer when the task doesn't settle it.
3. **Brief each delegate agent.** It knows only its brief and the repository, so the brief gives:
   - the facts it needs, as paths to the files that hold them;
   - the files it owns: one writer per file, since every delegate agent on the default branch shares the main checkout;
   - what "done" means, as checks it can run;
   - whom it reports to.
   - **When two delegate agents build on each other:** have them agree the shape of what passes between them first. Each builds against a stand-in, the producer writes its output last and tells the consumer when it lands, and the consumer runs a scripted check before it reports done.
4. **Run the work** as `/orchestrating` > 'The discipline' and 'Talking to the user' say, for every orchestrator and delegate agent: they apply to a coordinator as they do to an orchestrator.
   - **Commit each finished task yourself,** as its own commit, since delegate agents sharing one checkout would collide in git.
   - **Check each report** against its brief's checks before you build on it or pass it on.
   - **When the maintainer wants an oversight check:** schedule one with the harness's scheduler. It reads the reports, the commits and each agent's state, and flags only real problems.
5. **Keep the maintainer informed** with a short digest of the reports: what landed, what is blocked, and what needs them. Draw it with `/show-me` when a picture makes it faster to read.

## Continuing

When this coordinator is continued in a new session, `/continue-session` carries its delegate agents and orchestrators on as the work needs them.
