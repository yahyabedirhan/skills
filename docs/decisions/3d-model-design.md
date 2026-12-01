# Decisions: 3d-model-design

This page records the decisions behind the [`3d-model-design`](../../skills/3d-model-design/SKILL.md) skill.
It is for maintaining the skill and is never installed.
Entries follow the shape in [index.md](index.md).

## Maintaining

`SKILL.md` holds the delivery framework, the session purposes and the lessons, because every run needs them.
`references/` holds what only some stages or flows need, one topic per file.
Add a lesson to `SKILL.md` > 'Lessons' only when a real build found it, with the reason that makes it hold beyond that build.
After each model built with the skill, compare its journal with the skill and fold the new lessons back in.

## 2026-11-24: a delivery framework like the other design skills

- **Status:** accepted
- **Context:** The maintainer asked for a reusable, reproducible way to build 3D models, shaped like `/low-level-design`, `/cli-design` and `/system-design`.
- **Options:** A recipe per subject, such as cars or buildings: it would not reach new subjects.
- **Choice and why:** One framework, Brief → References → Scorecard → Plan → Blockout → Passes → Delivery → Journal, kept in `SKILL.md`, with concept references beside it. The stages are the same for every subject and every mode, so the method stays visible whether the run is interactive or all in.
- **Consequences:** The four starting inputs (images, a reference model, a low-detail model, another model) live in `flows.md` and change only References and Blockout.

## 2026-11-24: cumulative construction, measured at every pass

- **Status:** accepted
- **Context:** The maintainer wants models built bit by bit toward a goal, with measured progress, not generated and retried.
- **Options:** Generate and regenerate whole models: nothing learned survives between attempts.
- **Choice and why:** Each pass names one cause, changes only what it needs and is scored on every view. A plateau, under 1 point across three passes, stops the run for diagnosis.
- **Consequences:** Runs are long. Checkpoints after every pass keep them followable without extra reporting.

## 2026-11-24: score against solved cameras, with check views

- **Status:** accepted
- **Context:** The station wagon reached overall 79.8 against orthographic captures, but its perspective views still showed ripples and a stray mirror block that no score view saw.
- **Options:** Score only fixed orthographic views: it overfits them. Score with a semantic similarity alone: it rewards looking similar in kind, not being right.
- **Choice and why:** Solve every reference's camera, score shape, materials and lines from score views, and keep check views the score never tunes on. Add a craft checklist against a quality benchmark, because closeness and detail are different questions.
- **Consequences:** Every reference needs a camera solve before it can count.

## 2026-11-24: free tools by default

- **Status:** accepted
- **Context:** The maintainer allows free tools, such as Blender, `blender-mcp`, fSpy and OpenCV, and public references captured with their browser, but no paid APIs by default.
- **Options:** Paid image-to-3D services: they cost money and lose the scale and repetition that architecture needs.
- **Choice and why:** `toolkit.md` lists only free tools, and asks before any paid one.
- **Consequences:** Generated meshes come only from local models and serve only as blockouts.

## 2026-11-30: part trees, part rulers and components

- **Status:** accepted
- **Context:** In a world of many buildings, each object was improved and scored as one piece, so a detailed region, such as a gate's pavilions, could not show its own progress. Each object also rebuilt its own windows and cornices, so no improvement was shared.
- **Options:** Score the whole model only: a small part's gain disappears in the whole's noise. Copy modules per model: a fix reaches one model only.
- **Choice and why:** A part splits into named child parts when it plateaus and covers enough pixels to measure. Each part has a part ruler, and the whole model's score guards every part pass. A module used in two or more places becomes a versioned component that each user pins, and a new version lands only where the user's score holds.
- **Consequences:** A new reference, `parts-and-components.md`, holds the split rule, the part ruler, the part keep rule, promotion to an object and components. The project layout gains `parts.md` and `components/`. A promoted part becomes a model of its own, and its parent becomes an assembly.

## 2026-11-30: large files live once on disk

- **Status:** accepted
- **Context:** A world built by many agents in parallel worktrees filled the disk on 30 Nov 2026, because each worktree held its own copy of every large file and every render.
- **Options:** A content-addressed store outside git with manifests in git: more machinery than Git LFS, whose store the worktrees of one repository already share.
- **Choice and why:** Renders and other rebuildable files stay out of git in `.scratch/`. Large source files stay in Git LFS, and on a copy-on-write file system each worktree's copy is a clone of the store object. Old checkpoint images retire after a set count.
- **Consequences:** `project-layout.md` gains 'Disk'. The rules came from the build that filled the disk, where they were set up first.

## 2026-12-01: an image model paints only a measured model

- **Status:** accepted
- **Context:** Two open-source projects, potemkin3D and coevolution, texture and reshape a model from views that an image model paints. The skill had no rule for such paint, and 'Geometry, not wallpaper' forbids photo pixels on a model.
- **Options:**
  - Keep painted textures out of the skill: tiling library materials read as a clean repeat in close views, and the texture measure stops rising.
  - Paint a blockout from scratch, as both projects can: nothing then says which painted detail is true, so it is a one-shot.
  - Let the image model draw inscriptions and crests: it returns shapes that look like text and say nothing.
- **Choice and why:** Painted projection is a pass on a part whose shape passed the visual gate and whose ruler is frozen. Real photos anchor the paint, and the library's measured colour holds its base colour. A fidelity check rejects paint that replaces a surface. The keep rule decides on photos that the image model never saw. A real photo supplies an inscription or an emblem, or the surface stays plain. Depth residuals from painted views are proposals only, and a real photo must confirm each one.
- **Consequences:** A new reference, `painted-projection.md`, holds the method. An inscription or an emblem is the one exception to 'Copy no photo pixels'. Local image models stay the default, as [2026-11-24: free tools by default](#2026-11-24-free-tools-by-default) says, and a hosted model needs the user's approval with a spending cap. The figures in the reference are the projects' own measures, and no build of ours has repeated them yet.

### References
- [wrong-nebula/potemkin3D at 6626577](https://github.com/wrong-nebula/potemkin3D/tree/6626577): `README.md`, `ENGINE.md` and `docs/material-maps.md` support the paint pass, the fidelity check, the atlas layout, the surface response and the provider costs. Apache 2.0. It extends [Patch-gg/trompe](https://github.com/Patch-gg/trompe).
- [wrong-nebula/coevolution at 3918b0e](https://github.com/wrong-nebula/coevolution/tree/3918b0e): `README.md`, `SKILL.md`, `llms.txt` and `coevolution/pipeline.py` support registration by edges, the depth noise figures, mask lifting, the audits and the record of each pass. Apache 2.0.

## 2026-12-01: decision rules come from a method ledger

- **Status:** accepted
- **Context:** The maintainer wants the method to be repeatable and to improve over time. The skill held lessons as separate bullets, and nothing said when to stop tuning, or what to do when the score and the eye disagree.
- **Options:** More lessons in the same lists: a list does not choose the next pass. Rules without evidence: nobody can test or change such a rule.
- **Choice and why:** A long build keeps a method ledger with one row per checkpoint. A new reference, `decision-rules.md`, holds the rules that choose the next pass, each with its evidence from a ledger. It also holds the anti-patterns, each with its reason. The first ledger holds 638 checkpoints. Half of its decided passes were reverted, and its large gains were changes of technique. So the rules add the leap, and a checkpoint now records a visual verdict.
- **Consequences:** A rule in `decision-rules.md` changes only with ledger evidence. The checkpoint gains one line for the visual verdict. The first ledger's method classes come from checkpoint names, so its counts per class are rough.

## 2026-12-01: paint one material or one component, never a whole view

- **Status:** accepted
- **Context:** This narrows [2026-12-01: an image model paints only a measured model](#2026-12-01-an-image-model-paints-only-a-measured-model). The maintainer saw a painted wall image that sat misaligned on its building, and said to work material by material and component by component.
- **Options:** Project painted views over a whole part, as the first version of `painted-projection.md` said: every error of the camera and of the model shows as misplaced detail, and the image serves one wall only.
- **Choice and why:** Painted projection covers one material tile or one component unit. A tile is laid by the part's own UVs at the shared texel density. A component is painted once on its own and reused everywhere. Each part gets its own weathering.
- **Consequences:** `painted-projection.md` gains 'Scope', and its paint pass plans cameras round one unit. Camera planning from walkable ground, which both source projects use for whole scenes, is no longer part of the method.

## 2026-12-01: one cause per leap, and a ruler that can see the change

- **Status:** accepted
- **Context:** Builders applied the leap rule of [2026-12-01: decision rules come from a method ledger](#2026-12-01-decision-rules-come-from-a-method-ledger) and sent 22 reports. Leaps that bundled several changes were all reverted. Several passes were scored on a ruler that could not see their change. Builders answered in three different ways when the visual gate passed and the score did not rise.
- **Options:** One narrow rule per case, such as texture mode first, a part ruler first and a colour measure first: three rules for one cause. A rule that the gate always overrules the score: a builder would then keep a pass alone while a check view falls.
- **Choice and why:** `decision-rules.md` gains 'What the ruler can see', one check before every pass. A leap takes one cause per job, with geometry scored before colour. A flat score with a declared gate-only pass is kept by the builder. When the gate passes and a view falls, the builder reverts and reports, and the user decides. A base model passes checks of identity, quality and licence before a render job.
- **Consequences:** The count behind the one-cause rule is one batch of reports: 11 of 15 single-cause passes kept, and 7 of 7 bundled or stacked jobs reverted. A light gain measured per facing was tried for photo colours and did not hold, so it is not a rule. The painted-projection pilot has one view, so its figures stay the source projects' own.

## 2026-12-01: kinds inside one skill, not a skill per kind

- **Status:** accepted
- **Context:** A fleet of cars, landmark buildings, ordinary blocks, trees and street objects were built with this skill. Each kind needs its own order of stages and its own quality bar. The maintainer wants each repeatable, and prefers one skill that holds many kinds, as `diagram-design` holds its visual types.
- **Options:** A skill per kind, such as `3d-car-design`, which a first draft of this change built: five descriptions load in every session, and the shared method needs a cross-skill pointer from each. Kind lessons spread through the shared references: the order a car needs stays hidden.
- **Choice and why:** `SKILL.md` gains 'Kinds', a table from what the user is building to a kind and its reference. Each kind is one file, `references/kind-<name>.md`, with only what the kind adds: its stages and their checklists, its bar, its sources and base models, its scoring limits and its game readiness. The core method and the shared references stay as they are. The first kind is the car. Building, landscape and street kinds follow, each written from its build's ledger.
- **Consequences:** A kind file is an entry of about 200 lines: parameters, stages, a checklist per stage, the bar and the exits. It points to references of its own, such as `car-build.md`, for each stage's detail. A first version held the car in one file of 630 lines, which was too long to read at once. What kinds share stays shared: `game-ready.md`, and the base-model search, licence and donor rules in `construction.md`. The quality bar of a kind is a parameter, such as `<bar-car>`, so the skill names no project.

## 2026-12-01: a car starts from a real base model and is judged beside a bar car

- **Status:** accepted
- **Context:** Car bodies cut from drawings and fitted to silhouettes scored above 94 on shape and looked 3D-printed. One pass on a published model of the same car overtook ten passes on a carved one. The maintainer judged cars by eye and named one finished taxi as the bar. Real bases scored 2.7 and 4.0 points of shape below the carved solids they replaced, because the cameras had been fitted on the solids.
- **Options:** A score target as the exit: it rewards the carved body. A checklist alone: two agents read "clean paint" differently. One fix per render job: each job waits about an hour in a shared queue.
- **Choice and why:** A car starts from a published model of the exact car, checked for identity, quality and licence, with each difference from the identity card recorded as a decision. The exit is nine lines judged on fixed review shots, with one sheet that puts the car beside the bar car and the photo. A fresh agent judges first, and the user's verdict is final. One leap on the most capable model takes the car near the bar. Polish passes follow on a cheaper model, one cause per region, and a proven fix goes into the shared kit before the next car's job.
- **Consequences:** The skill bundles the start of a car kit in `scripts/car/`: ten tools with no project's names or paths, and an open typeface for plates under the SIL Open Font License. A project copies them to its `<car-kit>` and adds its proven fixes there. The scoring and rig tools are not bundled; `car-passes.md` gives their contracts. The Blender tools were checked for syntax only in this change, and the sheet and plate tools were run. A later change brought the bundled tools level with a fleet's kit and ran the place, split, look and review tools on a real base. The bundled tools follow the fleet's kit: a fix proven there comes back here, with the project's names taken out.

## 2026-12-01: a game-ready stage with a drive test

- **Status:** accepted
- **Context:** The maintainer wants to get into the cars and drive them through the city, as in an open-world game.
- **Options:** Rig requirements inside Delivery: a model for a still scene would carry them for nothing.
- **Choice and why:** `game-ready.md` is a shared reference that Delivery points to for a game engine. It fixes the node names of a vehicle, the wheel pivots, the collision pieces, the mass, the levels of detail, the driver's nodes and the lights. Its exit is a drive test in the engine.
- **Consequences:** No car has passed the drive test yet. The node names and the stand-in values are a first design, to change when the first car is driven.

## 2026-12-01: methods from an outside skill set, folded with credit

- **Status:** accepted
- **Context:** The maintainer asked to study [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) at `ab601e2`, 28 Blender agent skills under the MIT licence, and to take what it does better than this skill, or what this skill lacks. A study maps each of its skills against this skill, and 72 of its tests passed headless on Blender 5.3 with baking and rendering left out.
- **Options:** Install its skills beside this one: two skills would then give different rules for one task, such as texel density or the wear masks, and its scripts would act on our builds. Copy its references in: its text is written for a single asset, not for a measured model judged against photos.
- **Choice and why:** Take its methods, not its text, into this skill's own references, each with a credit line naming the source skill, the repository and the commit. Texel density, the bake checklist and its faults, the wear layers, decals and trim sheets go into `materials-and-textures.md`. Asset checks and engine targets go into `webgl-delivery.md`. Time of day and weather get `weather.md`, and clothing, hair cards and retargeted motion get `people.md`.
- **Consequences:** None of the folded methods has been tried on a build of ours yet; each is a rule to test, not a rule our ledger proved. A weather pass needs a weather ruler before it is built. Its scripts stay in its repository; a builder who wants one, such as its asset check, runs it from the clone.

## 2026-12-01: one object per building

- **Status:** accepted
- **Context:** Ordinary blocks were built as one neighbourhood group with one score, while each car was its own project. The maintainer decided that each detached building is its own object, as a car is, and that an attached row whose joins cannot be seen is one object.
- **Options:** One object per neighbourhood: fast, but no building has its own score, bar or history. One project per building outside the world's repository: the shared builder, captures and facts would then be copied.
- **Choice and why:** `kind-building.md` gains 'One object per building': its own folder, brief, references, checkpoints and score inside the world's repository, a bar building per track, and a building ledger. A group keeps one shared builder with a filter per object and reads each object's facts by reference, and objects share captures by reference.
- **Consequences:** The first two objects split from a group found four frictions, and each is now a rule: shared captures, Street View screenshots as references, street review shots per front, and a collection per part. The cost readings come from a world with ten landmarks and one group, so a single ordinary block has no reading yet.

