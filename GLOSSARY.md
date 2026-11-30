# Skills repo glossary

This page defines the words this repo uses for its own skills and for maintaining them.
Read it before you add, fork or change a skill here, so a row, a decision record or a pull request uses each word the same way.
It holds only the words that belong to this repo.

## Language

### Skills and families

**Skill family**:
A group of skills that work together and name each other, such as the effort workflow or agent setup.
The README lists each family's skills in one table and explains the family in one section.

**Companion skill**:
A skill from another repo that a family here relies on, so you install it together with the family.

**Original skill**:
A skill written in this repo rather than copied from another one.
Its Origin cell shows the [`yahyabedirhan`](https://www.skills.sh/?q=yahyabedirhan) link.
_Avoid_: own skill, native skill

**Credited source**:
Someone else's work that an original skill draws on without copying its text or code.
The README names it in the skill's row, and [FORKS.md](FORKS.md#credited-sources) names its license.

### Forks

**Fork**:
A skill here that started as a copy of another repo's skill, with this repo's changes on top.
[FORKS.md](FORKS.md) lists every fork and everything it changes.
_Avoid_: port, clone

**Upstream**:
The repo and skill a fork was copied from.

**Origin column**:
The README column that says where each skill comes from: the `yahyabedirhan` link for an original skill, or the upstream and the origin commit for a fork.

**Origin commit**:
The upstream commit a fork was copied from, pinned in its README row and its FORKS.md entry.
Upgrading a fork diffs upstream from this commit.

**License file**:
The upstream license kept beside a fork's `SKILL.md`, named `LICENSE.<upstream>`, such as `LICENSE.mattpocock`.

**Replaced upstream skill**:
An upstream skill that a fork or an original skill here takes the place of, so you leave it out when you install the family.

### Setup and publishing

**Seed template**:
A file beside a skill's `SKILL.md` that the skill copies into a project and fills in, such as [set-up-project](skills/set-up-project/SKILL.md)'s `issue-tracker-github.md`.

**Lock file**:
The `skills-lock.json` file that the `skills` CLI writes for an install, naming where each installed skill came from.

**Setup source**:
Anything [set-up-machine](skills/set-up-machine/SKILL.md) reads to set up a machine, such as the user's own repo, a team's repo or an open-source repo.
There is one kind of source; `skills/set-up-machine/references/setup-source.md` is its contract.
_Avoid_: pointer, structured source

**Source list**:
The machine-local file `~/.config/agents/sources.toml`, which names each setup source a machine reads, in order, with its name, repository, clone and optional instructions.
A machine may read any number of sources, or none.

**Default pattern**:
The `setup/` files a setup source may hold, each optional, which set-up-machine's scripts read and combine in source list order.

**Source reading**:
How set-up-machine reads every setup source: a source with a `setup/` folder speaks for itself, and the agent reads a source without one as a whole and records what it takes in the source's machine record.

**Machine record**:
The default-pattern files the agent records for one source on one machine, in `~/.config/agents/sources/<name>/setup/`, written only on approval.

**Source purpose**:
What a setup source is for, which its owner defines, usually in instructions some source provides.
The skills here never define a purpose; a line that doesn't fit one is a note, never an error.

**Marketplace**:
This repo's Claude Code plugin list, in `.claude-plugin/marketplace.json`, from which some skills install as plugins.
