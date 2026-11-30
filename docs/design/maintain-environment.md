# Design: maintain-environment

This page explains how [`maintain-environment`](../../skills/maintain-environment/SKILL.md) is built, for whoever changes it.
A newcomer needs two facts first:

- It is the **starting point** for any change to what agents run with.
It decides which source the change belongs in, then hands over to that source's own guide.
It repeats nothing the source already says.
- It owns only what no other place owns: the layer choice, the team test, personal against public, and operations on skills.

## Requirements

1. **Route.** For a change, name its layer and its source: a permission, a global instruction, a project instruction, a skill, or a skill reference.
2. **Guard.** Apply the team test, keep personal detail out of public files, and keep memory features off.
3. **Hand over.** After the change, say what carries it everywhere: apply `setup/` on each machine, `npx skills update`, or rerun set-up-project.
4. **Skills.** Create, install, update, move, fork, publish, remove and audit skills.
5. **Stay small.** A change to a setup source's layout or to set-up-machine needs no edit here.
6. **Out of scope:** what each setup source is for, which the user's own rules define; each source's layout, which its own documents cover; the format of `setup/` files, which set-up-machine's `references/setup-source.md` covers; how a harness is set up, which set-up-machine covers; and how a project is set up, which set-up-project covers.

## Entities and relationships

- **Layer**: permission, global instruction, project `AGENTS.md`, skill, skill reference.
- **Source**: where a layer is written: the rule table, a setup source, a project, the skills repo.
- **Guide**: the document that says how to write in a source: a setup source's own documents, a skill's design in `docs/design/`, a project's `AGENTS.md`.
- **Source purpose rule**: the user's own rule, in an instruction some setup source provides, that says which setup source a change goes in. This skill follows it and never defines one; without one, it asks.

```text
maintain-environment ──picks──▶ layer ──names──▶ source ──whose guide is──▶ DESIGN.md | docs/design/<skill>.md | AGENTS.md
maintain-environment ──says what reruns──▶ set-up-machine | npx skills update | set-up-project
```

## Class design

```text
skills/maintain-environment/
├── SKILL.md                     # layers table, team test, the routing steps, how a change reaches everywhere
├── references/
│   ├── skill-operations.md      # every operation on a skill
│   ├── efficiency-analysis.md   # what one run of a skill costs
│   └── setup-sources.md         # where a change belongs by the user's rules, and source creation for any source
└── scripts/
    └── session-usage.py         # token and time use of a transcript, for the efficiency analysis
```

## Implementation (traced)

**"Add Exa to Codex":**

```text
maintain-environment
  layer      a plugin on a harness → the setup source the user's rules choose
             (no rule → ask the user, and offer to record the answer as a rule)
  guide      read that source's own documents; copy the shape of the files they name
  write      the files DESIGN.md's Extensibility table lists for that change
  hand over  apply setup/ on each machine
```

**"Never let an agent run `git push --force`":**

```text
maintain-environment
  layer      a rule for anybody → set-up-machine's rules.json
  guide      read docs/design/set-up-machine.md in the skills repo
  write      one row with samples; ship it as a pull request
  hand over  after the merge: npx skills update, then apply setup/ on each machine
```

## Extensibility

| Change | What you touch |
|---|---|
| A new kind of file in a setup source | that source's own documents; nothing here |
| A new kind of setup source | the user's own rules and `references/setup-sources.md` > 'Source creation'; nothing else here |
| A new harness | set-up-machine; nothing here |
| A new layer | the layers table and the team test in `SKILL.md` |
| A new skill operation | `references/skill-operations.md` |
