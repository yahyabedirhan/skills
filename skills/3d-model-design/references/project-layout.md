# Project layout

Each model is its own project: one git repository, one folder, one 3D Studio project.
A fixed layout lets the user find any reference, checkpoint or score without asking.

## Where a project lives

Put a project at `~/Developer/3d-models/<project>/`, named for its subject in lowercase with hyphens, such as `besiktas-stadium`.
Make it a git repository with a private GitHub remote named `3d-<project>`, and track large binaries, such as `.blend`, `.glb`, video and high-resolution images, with Git LFS.
Open it in 3D Studio with `studio3d project open . --slug <project> --title "<Subject>"`, so it appears as a project of its own.

## Folders

```text
<project>/
├── AGENTS.md            # what this project builds, its rules and how to rebuild it
├── README.md            # the brief, the current score, and how to run the pipeline
├── brief.md             # the brief: subject, scope, quality level, budgets, identity rules, benchmark
├── facts.md             # dimensions, counts and materials, each with its source
├── references/          # captures and photos, and manifest.json with each one's camera
├── scorecard/           # the score views, the measure code, targets and the self-test
├── build/               # Blender and Python scripts that build each part and the assembly
├── parts.md             # the part tree, one line per part with its ruler, score and state
├── parts/               # per-part notes, when a part needs more than its script says
├── components/          # shared components, one folder per component with its versions and references
├── checkpoints/
│   └── 003-roof-ring/   # one folder per checkpoint, numbered in order
│       ├── score.json
│       ├── side-by-side/   # model beside reference at every score view and check view
│       ├── diagnosis/      # silhouette overlays, class confusion, edge maps
│       ├── turntable.gif
│       └── notes.md        # what changed, why, the score change, what is next
├── delivery/            # exported GLB files and textures
├── sections/            # 3D Studio sections, components and versions
├── lib/                 # 3D Studio library code that loads the delivered files
├── journal/
│   └── index.html       # the build story, with its images beside it
└── .scratch/            # ignored: renders, caches and intermediate files, never committed
```

Number checkpoints with three digits and a short name for the pass, such as `000-blockout`, `001-stands-rake`, so they sort in order and say what they hold.
Write `checkpoints/index.md` with one line per checkpoint: its number, its pass, its overall score and its change.

## Git

Commit after every checkpoint, with the score in the message, so the history is the build log.
Commit references only when their sources allow it, and the remote is private.

## Disk

A model project makes many large files, and every git worktree checks out its own copy of each one.
A project with ten worktrees of 8 GB each fills a laptop's disk in a night, as it did on this project's first long run.
Set these rules up when the project starts:

- **Renders stay out of Git.** Score renders, caches and intermediate files go to `.scratch/`, which `.gitignore` lists, because a script regenerates them from the build.
- **Checkpoint images live in one store outside the worktrees.** Git keeps each checkpoint's scores and notes; its images, such as side-by-side and diagnosis images, go to a store that every worktree reads, and a symlink keeps each image's old path so reports and handoffs still open it. On the first long run, 11 worktrees that each held every committed render filled the disk.
- **Ignore checkpoint images by file pattern, not by folder name,** because one folder, such as `diagnosis/`, holds notes for Git beside images for the store.
- **Large files live once on disk.** Track `.blend`, `.glb`, `.exr`, video and sealed version copies with Git LFS, whose store all worktrees of one repository share. On a copy-on-write file system, such as APFS, replace each worktree's checked-out large file with a clone of its store object, so the worktree holds no second copy.
- **Old renders retire.** Keep each object's kept checkpoint and its last three checkpoints with images; older checkpoints keep their scores and notes as text. Keep each component's last two sealed versions and every version the current world names.
- **Check the disk before a long run.** Measure the free space and the size of a new worktree, and plan the run's renders and versions within it.
- **Name delivered files by their content hash,** so a reused file is reused, not copied.
- **Keep a prebuilt input outside a folder that its own job deletes and recreates.**
- **Copy scratch data from another worktree with `cp -RL`,** and never link into another worktree, because its links vanish when that worktree is freed.
- **Screen a gallery before you download it,** and delete rejected downloads at once.
