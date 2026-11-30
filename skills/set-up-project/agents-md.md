# AGENTS.md template

The project-level instructions: the project's one rules file. Every harness reads it. Claude Code reads it through `CLAUDE.md`, which is either the line `@AGENTS.md` or a symlink to this file. It holds everything a teammate or contributor needs to work on the project, and nothing personal: this person's own workflow stays in their global-level instructions. Keep only the sections that apply.

```markdown
# Agent instructions

[What a teammate needs here: the project's commands, conventions, and where things live.]

## Environment defaults

This project's tools for the roles skills name; each row overrides the global one.

| Role | Default |
|---|---|
| worktree-tool | [the tool, and where the project documents it] |

## Agent skills

### Merges

[The branches whose merges wait for the maintainer's approval, such as "Merging into `main` waits for the maintainer's approval." with the project's default branch, or "No branch waits for the maintainer's approval."]

### Issue tracker

[one-line summary of where issues are tracked]. See `docs/agents/issue-tracker.md`.

### Triage labels

[one-line summary of the label vocabulary]. See `docs/agents/triage-labels.md`.

### Domain docs

[one-line summary of layout: "single-context" or "multi-context"]. See `docs/agents/domain.md`.

### Releases

[one-line summary: where the version lives and where it publishes]. Before a release, and after merging a version bump, follow `docs/agents/releasing.md`.
```

## Environment defaults

Optional, and only for a role every contributor uses the same way, such as a worktree tool the project's scripts assume. A tool one person prefers belongs in their own global environment defaults. `/set-up-machine`'s `global-instructions.toml` lists the roles, as its `references/global-instructions.md` > 'Roles' says.
