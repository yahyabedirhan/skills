---
name: maintain-environment
description: Change what agents run with - a permission rule, a global or project instruction, or a skill, to create, install, update, move, fork, publish, remove or audit it with `npx skills` - and carry the change to every harness, machine and install. Use when the user wants a rule or instruction added or changed, asks where one belongs, wants a skill created or changed, asks which skills they use or which name a default tool, or wants a new setup source, such as a repo for their personal setup.
---

# Maintain the environment

The environment is what agents run with: permissions, global instructions, project instructions and skills. This skill is the starting point for a change to it. Choose the source the change belongs in, then follow that source's own guide. To set up a machine or a project, use `/set-up-machine` or `/set-up-project` instead.

- **Write each change once, at its source,** so changing it later is a one-place edit.
- **Keep each fact with its owner.** A skill or instruction holds only what its own job needs. What another source owns, such as a term a glossary defines, a convention the global instructions set, or a tool's commands in that tool's own skill, it uses by name and never restates, so the copy can't drift from its owner.
- **Keep personal detail out of public files.** The skills repo and most projects are public. Names, accounts, paths on the user's machine and other projects go only in a private setup source the user's rules choose, or in the shared global instructions file on a machine without one. In a skill or a public `AGENTS.md`, generalise the detail or make it a parameter.
- **Keep harness memory features off.** A memory is invisible to every other harness and lives outside any repository. Write what it would hold into a source instead.

## Parameters

- `<skills-repo>`: the user's own skills repo on GitHub, as `owner/repo`.
- `<path-to-skills-repo>`: where that repo is cloned.
- `<name>-repo` and `path-to-<name>-repo`: each setup source's repository and clone, from the source list, `~/.config/agents/sources.toml`.

## Where a change goes

Two questions choose the source. Who needs it: only this user, anyone on one project, or any agent doing a task? Must it be enforced, or is it guidance? The table runs from enforced to guidance. Go down it and use the first row that fits.

| Change | Source | Guide |
|---|---|---|
| A rule for anybody: deny, ask or allow-and-report | `/set-up-machine`'s `rules.json`, in `<skills-repo>` | `<path-to-skills-repo>/docs/design/set-up-machine.md`, also for any other change to `/set-up-machine` |
| Anything about this user's setup: a role's tool, a tool glossary, a harness config, an install, a preference, a working-agreement or workflow line, a personal permission | the setup source the user's own rules choose, in its clone at `<path-to-<name>-repo>` | [references/setup-sources.md](references/setup-sources.md) > 'Where a change belongs', then that source's own documents |
| What a teammate needs on one project | the project's `AGENTS.md`, with `CLAUDE.md` holding `@AGENTS.md`; a project may only add allows | the project's `AGENTS.md` |
| How to do a task, for any team's tools | a skill in `<skills-repo>`, or a local skill in one project | `<path-to-skills-repo>/docs/design/<skill>.md` when it exists, and [references/skill-operations.md](references/skill-operations.md) |

- **When the detail is only for some runs of a skill:** put it in a reference beside the `SKILL.md`. The body says when to read it, and a closing `## References` line says what it covers.
- **When no rule of the user's says which source a change goes in:** ask them, as [references/setup-sources.md](references/setup-sources.md) > 'Where a change belongs' says.
- **When the user has no setup source, or none fits:** write a personal instruction in the shared file itself, and offer [references/setup-sources.md](references/setup-sources.md) > 'Source creation'. A personal permission has no home in the shared file.
- **When this machine has no source list** (`~/.config/agents/sources.toml`): run `/set-up-machine` first, which writes it.
- **When the user asks to improve their workflow:** read the `AGENTS.md` of the source that holds their workflow, and the documents it names, such as their principles. Name each principle the change conflicts with before you make it.

**The team test.** Picture a teammate with another harness, another session host, and a machine set up with `/set-up-machine` but none of the user's personal workflow. After the change, they must still work on any of the user's projects with only the project's instructions, the skills and the roles `/set-up-machine` writes. So nothing a teammate needs sits in the global instructions, and no skill depends on the user's default tool. A value that differs between setups becomes a `<kebab-case>` parameter in the skill, and a new role goes in `/set-up-machine`'s roles, in its `global-instructions.toml`, first. Move each part that fails to the row that fits.

## Steps

1. Choose the row, and check the change against the team test.
2. Make the change at its source, following its guide. Write every instruction and skill with `/writing-for-agents`. Change an installed skill in its source repo, never in an installed copy, since the next `npx skills update` overwrites it.
   - **After creating or changing a skill:** have a fresh agent review the changed files with `/writing-for-agents` and, where the harness has it, `/claude-api prompt-audit`. A fresh agent judges the text without the author's reasoning, so it catches what the author reads past. Check each fix it returns before you apply it, since a reviewer can put back text that was cut on purpose.
3. When the change touches the global instructions, show the user the whole shared file as it will read, with each changed line marked. With a setup source, the change is a topic or a role in one source's `setup/instructions.toml`: run `/set-up-machine`'s `scripts/compose.py instructions --source <name>=<clone with the change>` and diff its output with `~/.config/agents/AGENTS.md`, rather than writing the shared file by hand. Wait for their approval before it is committed or shipped, since these lines shape every agent.
4. After a skill change, run the team-test audit. Grep the skills for each tool in the user's environment defaults, and for "environment defaults". Skip each tool's own skill, the two set-up skills and this one.
   - **When a skill picks the tool itself:** make it a parameter, and move the tool's commands into the tool's own skill.
   - **When it is an example or data:** keep it.
   - **When it names the environment defaults:** remove the mention.
   - **When it restates what another source owns,** such as a glossary term's definition, a convention from the global instructions or another tool's commands: remove the copy, and use the term or the tool by name.
5. Ship a skills-repo change on a branch, through a pull request opened with `/to-pr`, and stop. The user merges it or asks you to.
6. Carry the change everywhere, as the table below says. `npx skills` installs from the default branch, so installs and updates run after the merge.
7. Report each step this session can't carry, and whether it runs on this machine, on each other machine or in each project.

| Change | How it reaches everywhere |
|---|---|
| A rule for anybody, or a set-up skill | After the merge, `npx skills update`, then rerun `/set-up-machine` on each machine, or `/set-up-project` in each project. |
| A change to a setup source | The user commits and pushes it. Each machine that names the source in its source list pulls it and reruns `/set-up-machine`. |
| A global instruction with no setup source | Rerun `/set-up-machine` on each machine. |
| A project instruction or permission | Commit it in the project. For a standard every project shares, change `/set-up-project` and rerun it in each project. |
| A skill in a source repo | After the merge, `npx skills update <name>` in every scope that installs it, on every machine. A machine whose setup sources list it also gets it from `/set-up-machine`. |
| A local skill | Commit it with the project. |

When the user asks what a skill costs to run, follow [references/efficiency-analysis.md](references/efficiency-analysis.md).

## References

- [references/skill-operations.md](references/skill-operations.md): the kinds of skill, and creating, installing, updating, moving, removing, forking, shipping, auditing and publishing them.
- [references/efficiency-analysis.md](references/efficiency-analysis.md): measuring what one run of a skill costs, and making the next run cheaper.
- [references/setup-sources.md](references/setup-sources.md): where a change belongs among the user's setup sources, by their own rules, and source creation for any kind of source.

## Scripts

- [scripts/session-usage.py](scripts/session-usage.py): token and time use of a session transcript, split at given moments, for the efficiency analysis.
