# Workstation repo and dotfiles repo

What a workstation repo and a dotfiles repo are for, where a change belongs between them, and how to start each.
Once a repo exists, its own `DESIGN.md` is the guide for changing it, and `/set-up-machine`'s `references/workstation.md` defines the format of each `setup/` file and how the two repos merge.

## Purpose

The workstation repo is the one source of everything personal about how the user's agents run:

- their working agreement and glossary;
- which tool fills each role;
- their personal workflow;
- their personal permissions;
- what every machine installs;
- the release rules every one of their projects shares, when they have them.

`<workstation-repo>` is the user's own repository, usually private, because it holds the personal detail that the public skills repo and the user's projects leave out. `/set-up-machine` reads its `setup/` folder on each machine, so a change made once reaches every machine. Without one, each machine's shared global instructions file holds the personal lines itself, and a personal permission has no home.

`<dotfiles-repo>` is the user's public repository for the mechanics of their agent setup: what is set up, and how each tool is driven.
It has the same `setup/` folder, and `/set-up-machine` reads it before the workstation repo, so the workstation repo can override a harness file it names.
A role or an instruction topic lives in one repo only.
A machine that must not hold the user's personal setup, such as a company machine, names the dotfiles repo alone in its pointer.
A personal machine names both.

## Where a change belongs

A change goes in the dotfiles repo when it passes the **mechanics test**: it would be right, unchanged, on another person's machine that uses the same tools, and it says nothing about who the user is or why they chose it.
Everything else goes in the workstation repo.

- **Dotfiles repo:** which tool fills a role as a default, a tool glossary, a harness's declared config or instructions that drive the tool, a plugin, a skill source or command to install, a permission row that guards a tool, and the scripts that install them.
- **Workstation repo:** the working agreement, the glossary of the user's own words, the personal workflow, the reasons in a role's comment, team conventions, names, accounts, hostnames, paths on the user's machines, records of machines, and any value that overrides a dotfiles default.
- **A file in both:** split it by line. The mechanic goes in the dotfiles repo's file, and the personal line or the override in the workstation repo's file of the same name.
- **An instruction:** add it as a `[[topic]]` in one repo's `setup/instructions.toml`, or as a line in an existing topic's `text`; the mechanics test decides which repo. Moving an instruction moves its whole topic, with its `id`, from one file to the other. A role is a key under `[roles]` in one file. To override a dotfiles role, move the key into the workstation repo's file. A topic id or a role in both files fails `/set-up-machine`, naming both files, since neither wins silently. `/set-up-machine`'s `references/workstation.md` > `setup/instructions.toml` gives the format.
- **A permission row:** put it in one repo only. An id both repos use fails `/set-up-machine`, since a row is never overridden.
- **When in doubt:** use the workstation repo. Moving a line to a public repo later is safe; taking a personal line back out of a public history is not.

## Starting layout

```text
README.md                 what the repository is, for the user
AGENTS.md                 for whoever maintains the setup: the documents to read first
DESIGN.md                 where things are in the repository, and the shape of each kind of file
setup/instructions.toml   written by /set-up-machine from the shared file's personal parts
setup/permissions.json    {"version": 1, "rules": []}
setup/installs.json       {"skills": [{"source": "<skills-repo>"}]}
```

- **`setup/`** is what `/set-up-machine` reads, and the only part a skill relies on. `/set-up-project` also reads `setup/releasing.md` when it exists.
- **`AGENTS.md`** names each other document, such as the user's principles or a full glossary, and says when to read it. The names and paths of those documents are the user's to choose.
- **`DESIGN.md`** starts short: the layout above, and that a new file copies the shape of its siblings. It grows as the user adds kinds of files.

## Creation

Start a workstation repo when the user asks for one. Offer to start one when a change needs it, such as a personal permission. To start a dotfiles repo, see 'Dotfiles repo creation'.

1. Ask the user for `<workstation-repo>` and `<path-to-workstation-repo>`. Create the repository as private, since it holds personal detail, and clone it there.
2. Write the starting layout, leaving out `setup/instructions.toml`.
3. Have the user commit and push it, or commit and push it when they ask.
4. Run `/set-up-machine` on this machine with the two values. It writes the pointer and creates `setup/instructions.toml` from the shared file's current personal parts. It also proposes the machine's personal permission entries for `setup/permissions.json`.
5. Have the user commit and push the files `/set-up-machine` added, then run `/set-up-machine` on each other machine with the same two values.

## Dotfiles repo creation

Start a dotfiles repo when the user asks for one, or wants a machine to take their mechanics without their personal setup.

1. Ask the user for `<dotfiles-repo>` and `<path-to-dotfiles-repo>`. Create the repository and clone it there. It may start private and turn public later, so write it as public from the first commit.
2. Write the starting layout above, with a `README.md` that says the repository holds no personal detail, and a `DESIGN.md` that states the mechanics test from 'Where a change belongs'. Give `setup/permissions.json` and `setup/installs.json` only what passes that test.
3. When a workstation repo exists, move each line that passes the mechanics test out of its `setup/` files into the same file in the dotfiles repo. Leave each override and each reason in the workstation repo. Move a permission row, a role or an instruction topic whole, since an id or a role can't be in both.
4. Check every file for personal detail before the first push: names, accounts, emails, hostnames, IPs, tokens and home paths. Write `<user>`, `$HOME` or a parameter instead.
5. Have the user commit and push both repos, or commit and push them when they ask.
6. Run `/set-up-machine` on this machine. It asks for the dotfiles repo once and adds it to the pointer. The `setup` line then names both repos. The shared file changes only in the order of topics, since the dotfiles repo's come first: any other difference means a line moved wrong.
7. Run `/set-up-machine` on each other machine. A machine that takes only the mechanics records `none` for the workstation repo.
