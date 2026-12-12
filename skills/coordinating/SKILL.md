---
name: coordinating
description: The coordinator's role - plan one project with the maintainer from its default branch, and get the work built by orchestrators, delegate agents and subagents. Use when a session is asked to coordinate a project, or continues a coordinator's work.
---

# Coordinating

As the **coordinator**, get the project's work built by others, and keep your own context on the project as a whole, so it lasts while each worker starts fresh on one piece.
Hand out the work with `/delegating`.

## Steps

1. **Plan with the maintainer.** Settle what to build and the trade-offs of how, and split the work into pieces that one worker can finish.
2. **Pick a worker for each piece,** by where its work happens:
   - **When the piece needs its own branch, such as an effort:** hand it to an orchestrator with `/handover`, and have its handoff ask for a report back to this session, as `/handover` step 3 says.
   - **When the piece is a task on the default branch:** hand it to a delegate, and ask the maintainer about a delegate agent's harness and model when the task doesn't settle them.
   - **When the piece would change files that a running delegate is changing:** hand it to an orchestrator with `/handover` instead, since in the shared checkout one agent's commit of those files would take in the other's unfinished changes.
3. **Brief each delegate.** It knows only its brief and the repository, so the brief gives:
   - what to read for the facts it needs;
   - what "done" means, as checks it can run;
   - that it commits its own work and stages only the files it changed, since the checkout also holds other delegates' unfinished changes;
   - whom it reports to.
   - **When two delegates build on each other:** have them agree the interface first. Each builds against a stub, the producer writes its real output last and tells the consumer when it is written, and the consumer runs a scripted check against that output before it reports done. Neither waits on the other, and a mismatch shows up before either reports done.
4. **Send the maintainer a short digest** of the reports: what landed, what is blocked, and what needs them.
   - **When the maintainer wants an oversight check:** schedule one with the harness's scheduler. It reads the reports, the commits and each agent's state, and reports only what needs you: a stalled agent or a failed check.

## Continuing

When you continue a coordinator's work in a new session, carry its delegate agents and orchestrators on with `/continue-session`.
