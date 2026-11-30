# Setup sources

Where a change belongs among the user's setup sources, and how to create a new source.
A setup source is any repository `/set-up-machine` reads to set up a machine, as `/set-up-machine`'s `references/setup-source.md` defines it.
Once a source exists, its own documents, such as a `DESIGN.md`, are the guide for changing it.

## Where a change belongs

The user defines what each source is for, usually as instructions that some source provides, so the rules are in the shared global instructions file.
Follow those rules to choose the source for a change, as `/set-up-machine`'s `references/setup-source.md` > 'Source purpose' says.

- **When no rule says which source a change goes in:** ask the user, and offer to record the answer as a rule in the source that holds their other setup rules.
- **When a line fits no source the user has:** offer 'Source creation'.
- **When the user has no source:** write a personal instruction in the shared file itself. A personal permission has no home there, so offer 'Source creation'.
- **Keep personal detail out of a public source:** names, accounts, emails, hostnames, IPs, tokens and home paths. When the user's rules don't say whether a source is public, ask.
- **An instruction:** add it as a `[[topic]]` in one source's `setup/instructions.toml`, or as a line in an existing topic's `text`. Moving an instruction moves its whole topic, with its `id`, from one file to the other. A role is a key under `[roles]` in one file. A topic id or a role in two sources fails `/set-up-machine` with `duplicate-topic` or `duplicate-role`, since neither wins silently.
- **A permission row:** put it in one source only. An id two sources use fails with `duplicate-permission`, since a row is never overridden.
- **A file in two sources:** split it by line, as the user's rules say, and put each line in the same file name in its source.
- **A source the user doesn't own:** never edit it. Record what this machine takes from it in its machine record, through `/set-up-machine`.

## Source creation

One procedure for any kind of source.
Create a source when the user asks for one, or offer one when a change needs it, such as a personal permission with no source to hold it.

1. Ask the user for the source's `name`, a short lowercase label, its `repository`, as `<owner>/<repo>`, and its `clone`, the path on this machine. Ask whether it is public or private, unless the user's rules say.
2. Read `/set-up-machine`'s `references/setup-source.md` > 'Default pattern', 'Source purpose' and 'Examples'.
3. Create the repository, and clone it there. A source that may turn public later is written as public from the first commit.
4. Create only the `setup/` files the source needs now, in the default pattern. A file the source doesn't need yet stays out. Add a `README.md` that says what the source is for, as the user's rules define it.
5. When another source holds lines that belong in the new one by the user's rules, move each one whole: a topic with its `id`, a role key, or a permission row.
6. Check every file of a public source for personal detail before the first push. Write `<user>`, `$HOME` or a parameter instead.
7. Add the source to `~/.config/agents/sources.toml`, in the position the user chooses, as `/set-up-machine`'s `references/setup-source.md` > 'Source list' says. Give it `instructions` when the user wants it used differently on this machine.
8. Have the user commit and push the source, or commit and push it when they ask.
9. Run `/set-up-machine` on this machine. The `setup` line then names the new source. When lines moved between sources, the shared file changes only in the order of topics; any other difference means a line moved wrong.
10. Run `/set-up-machine` on each other machine that should read the source, after adding it to that machine's source list.
