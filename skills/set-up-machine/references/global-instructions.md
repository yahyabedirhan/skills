# Global instructions

The shared global instructions file: its shape, its roles, and what belongs in it.

`~/.config/agents/AGENTS.md` is the one global instructions file every harness on the machine reads. Keep it short and ordered from general to specific: how the user works with agents, the words they share, which tool fills each role, guidance for permission rejections, then the personal workflow. Anything a teammate would need goes in the project's `AGENTS.md` or a skill. `/maintain-environment` lists those places and the team test.

## Contents

### Structure

The file has these parts, in this order. This skill's [`global-instructions.toml`](../global-instructions.toml) holds the fixed parts: the heading, the rule line, the Environment defaults line, the roles' What it is and When none columns, and the generated block. The personal parts, listed below the parts, are the user's.

1. **The heading**, `heading` in `global-instructions.toml`.
2. **The rule line**, `rule-line`.
3. **`## Working agreement`**, optional: how this person works with agents, as 'Working agreement' below says.
4. **`## Glossary`**, optional: the words this person and their agents share, as 'Glossary' below says.
5. **`## Environment defaults`**:
   - **Line:** `defaults-line`.
   - **Table:** `| Role | Tool | What it is | When none |`, one row per `[[role]]`, in that file's order.
   - **Tool column:** from the sources' `setup/instructions.toml`, except the `<name>-repo` and `path-to-<name>-repo` rows, two per source, which the source list fills; the user's own when there is no source. A role no source sets is `none`; any other value is written as code.
   - **What it is and When none columns:** `what` and `when-none` of each role, so every skill that names a role finds its meaning and its fallback here, in context.
   - **Tool glossaries:** optional `### <tool-name> glossary` subsections after the table, such as `### Herdr glossary`, as 'Tool glossaries' below says.
6. **The generated block**, `rules-block`, with its start and end markers and its `## Global rules` heading.
   Keep the rule inventory, reasons and alternatives in `rules.json`, personal permission rows and harness configuration; the hook supplies details on rejection. Add an example to the block only when a real session gets stuck without it. The secrets instruction covers routes that command matching cannot see.
7. **`## Personal workflow`**, with concise rules under `###` topic headings, such as Privacy, Git and delivery, Machine access, and Research. Group and shorten rules at their source, preserving their meaning; omit empty categories.

The personal parts are the working agreement, the glossary, the Tool column, the tool glossaries and the personal workflow. A section with no topic is left out.

- **With a source:** `scripts/compose.py instructions` prints the whole file, as 'Shared file composition' below says.
- **With none:** keep the personal parts as they are, since the shared file is their only copy. Move a part only to restore the order, and write the fixed parts from `global-instructions.toml`.

If the start marker is there without its end marker, stop the run and ask the user to restore the end marker, since without it you can't tell where the block ends.

### Roles

The one definition of each role is its `[[role]]` entry in [`global-instructions.toml`](../global-instructions.toml): its `name`, `what` it is and what to do `when-none`.
`compose.py` writes the table from it, and every skill that names a role reads its meaning there or in the shared file.
To add a role, add an entry there; a source can't set a role that file doesn't define.

A value is a tool name or the exact command. This skill fills the Tool column of each source's `<name>-repo` and `path-to-<name>-repo` rows from the source list, `~/.config/agents/sources.toml`, as `references/setup-source.md` > 'Source list' says. A project's `AGENTS.md` may hold its own environment defaults, whose rows override these.

### Working agreement

How this person and their agents work together: how they split the work, what each side owns, and how they review and decide. A line belongs here when it holds for every task and every tool. Keep it to a few lines; a rule for one kind of work goes in the personal workflow or a skill.

### Glossary

The core words this person and their agents share, such as the names for a piece of work or a session, one short definition each. Write every definition so it holds in any harness and any session host; how a word maps onto one tool goes in that tool's glossary. Keep here only the core words every session needs. With a source, they come from the `glossary` topics of the `setup/instructions.toml` files, which this skill copies here as they are, in list order; each source may keep a full glossary elsewhere.

### Tool glossaries

A `### <tool-name> glossary` subsection maps the shared words onto one tool that fills a role, such as which `herdr` object a session is. Name it after the tool, and add one only for a tool in the Tool column. When the user changes that tool, rewrite or remove its subsection along with the row. Leave the shared glossary as it is, since its words hold in every tool.

### Personal workflow

A line belongs here only when it's about this person, not the work, and holds for one kind of work: how they like reports, what they approve before a merge, what stays out of public repositories. A line that holds for every task and every tool goes in the working agreement. It passes the team test when a teammate with no global instructions loses nothing they need. The test holds for the working agreement and the glossaries too: a term a project's code or docs use goes in that project's glossary. Move a line that fails it to the first place below that fits:

- a teammate needs it on this project → the project's `AGENTS.md`;
- it's how to do a task → the skill for that task, neutral about tools;
- it's how to use one tool → that tool's skill;
- a skill or a rule-table row already carries it → drop it.

## Shared file composition

With a source, `scripts/compose.py instructions` prints the whole shared file: the fixed parts from this skill's `global-instructions.toml`, and the roles and topics of every source's `setup/instructions.toml`, combined as `references/setup-source.md` > 'Default pattern' says, in the order 'Structure' gives.
No agent rebuilds the file by hand, and no check derives it again: code does the deterministic part, and the agent does what needs judgement.

1. Run `python3 <skill-folder>/scripts/compose.py instructions`. It writes nothing.
2. Show the diff between its output and `~/.config/agents/AGENTS.md` in the run's one diff.
3. On approval, write the output as it is.

The agent handles what the code can't decide:

- **When compose.py reports an error:** fix the source with the error's fix and contract section, and run it again, as `references/setup-source.md` > 'Error codes' says. Ask the user only for a judgement, such as which source owns a topic. Write nothing to the shared file until it renders.
- **When the shared file holds a line no source has,** such as a line the user edited by hand: propose it as a topic, or a line of one, in the `setup/instructions.toml` of the source the owner's rules choose, in the same diff, before the shared file is rewritten, so nothing is lost. In the report, name the file for the user to commit and push.
- **When no source has `setup/instructions.toml` yet:** compose.py reports `no-instructions`. The diff creates the file in a source the user owns, or in a machine record, from the shared file's current values in the shape `references/setup-source.md` gives, one topic per section or `###` heading.

`verify.py` checks the result on its `setup` line through the same function as `compose.py`: `ok` when the shared file equals the composed text, naming the sources; `n/a` when the source list names none; and `FAIL` when the source list is missing, a clone is missing, render reports an error, or the shared file differs, naming the first line that differs.

`scripts/compose.py installs` prints every source's `setup/installs.json` combined, as JSON.
Both commands take `--home <folder>` for the source list under another home, `--source <name>=<clone>` to read one source from another clone, such as a branch's worktree, and `--json` for the output, the errors and the notes as one JSON object.

## Related setup

### Harness file migration

When a harness still keeps its own global file, such as a `~/.claude/CLAUDE.md` that isn't a link or an old `~/.codex/AGENTS.md`, move it line by line before the harness's file becomes a link:

1. Choose where each line goes, using the list above: a role's row, a working agreement, glossary or personal workflow line, a skill, a project's `AGENTS.md`, or dropped because a skill or rule already carries it. Name the skill or project.
2. Write each role's value under `[roles]` and the other lines as topics in the `setup/instructions.toml` of the source the owner's rules choose, as `references/setup-source.md` > 'Source purpose' says, or into the shared file when there is no source; leave out the source rows, which the source list fills; make each skill edit at its source.
3. Leave the harness's file holding only its link to the shared file.

### Memory

Memory stays off in every harness: a memory is invisible to the other harnesses and lives outside any repository, so write what a memory would hold into the shared file, a project's `AGENTS.md` or a skill instead. Each harness reference says how to turn its memory off and where its memory files are; every file is `removed` in the diff and backed up first. Put any memory worth keeping into the same diff, as lines for one of those places, so the user approves both together.
