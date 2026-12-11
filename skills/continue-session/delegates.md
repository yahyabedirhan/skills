# Delegate agents of a continued session

A continued coordinator or orchestrator carries its delegate agents on, and a coordinator its orchestrators too, so the work keeps them without waking a cold one.

Carry one on only when the next step needs it, at the moment it does.
One the work no longer needs, such as a delegate agent on a dropped task, stays as it is: list it in the recap, so the maintainer can close it or ask for it.
Every other session stays as it is, including another coordinator's or orchestrator's delegate agents.

## Each needed delegate agent

Take a delegate agent or an orchestrator that the continued session started, or that its brief names, and judge it by its transcript's last entry:

- **Finished:** close its tab.
- **Working:** send it your sender prefix, `[<your tab name> · <your pane id>]`, so it reports to this session.
- **Warm:** message it with your sender prefix; it continues in place.
- **Cold:** replace it:
  1. Create a tab beside the old one, with the same name, in the old agent's worktree.
  2. Start an agent of the same harness and model there. Its first task is this skill on the old agent's session id, and it reports to this session.
  3. Compare its recap with the end of the old transcript: the goal, what is done, what was in progress and the next step.
  4. When they match, close the old agent's tab. Its transcript stays on disk.
  5. Send to the new agent's pane id from then on.

An orchestrator carried on this way does the same for its own delegate agents.

## Commands per session host

- **`herdr`:**
  1. Create the tab: `herdr tab create --cwd <worktree> --label "<old tab name>" --no-focus`.
  2. Start the agent: `herdr agent start <name> --kind <harness> --pane <the new tab's pane> -- <flags>`.
  3. Close the old tab: `herdr tab close <old tab>`.
