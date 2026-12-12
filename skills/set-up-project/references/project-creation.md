# Project creation

Create a new project's repo, then set it up with this skill's steps inside it.

1. **Name it.** Propose a few short kebab-case project names and confirm one with the user.
2. **Ask about the repo.** Ask which licence it takes, recommending MIT in the user's name. Ask too whether its GitHub repo is public or private.
3. **Check the name is free.** Put the project in the user's **projects folder**; when you don't know where that is, ask. Check that neither a folder nor a GitHub repo already has the project's name.
4. **Create the folder** and a git repository in it, on `main`.
5. **Write a `README.md`,** with the name as a heading and the idea in a paragraph, and the `LICENSE`.
6. **Run this skill's steps 1 to 5** in the new folder, with GitHub as its tracker and `<owner>/<name>` as the repo. Step 2 finds no remote and no releases yet, which is expected.
7. **Commit it all** as the first commit, `init: start <name>`, in its own call, so a refused command stops only itself.
8. **Create the GitHub repo** with the visibility the user chose, as `origin`, and push `main`. A worktree tool needs both the first commit and `origin` before it can make worktrees of the new repo.
9. **Run this skill's step 6,** the report.
