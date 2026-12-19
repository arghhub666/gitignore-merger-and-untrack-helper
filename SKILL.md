---
name: gitignore-generator
description: Build a correct .gitignore for a project by combining stack templates (Node, Python, Rust, Go, Unity, Android, macOS, Windows, Linux, VS Code, JetBrains, Vim) without duplicate patterns, explain each section, and untrack files that were already committed. Use when a user starts a repo, sees build output or .DS_Store in git status, or asks why .gitignore is not ignoring a file.
---

# Gitignore Generator

A good .gitignore keeps generated files, dependencies, caches, and
secrets out of the repo, and nothing else. This skill assembles one
from stack templates, removes duplicates when stacks overlap, and
explains every section so the user can delete lines their project
actually needs tracked.

## When to use this

- Starting a new repository and choosing what to ignore.
- `git status` shows `node_modules/`, `__pycache__/`, `.DS_Store`,
  `target/`, or build output.
- A file is in .gitignore but Git still tracks it. That is the
  already-tracked problem, covered in step 4.
- Merging templates for a mixed project, for example Node plus macOS
  plus VS Code, without duplicate lines.

## What you need from the user

- The stack: language or framework, operating systems the team uses,
  and editors. Ask only for what you cannot infer from the project.
- Whether anything unusual must stay tracked, for example a committed
  `dist/` for a GitHub Pages site or a shared `.vscode/tasks.json`.
- Whether secrets or large files were already committed. That changes
  the advice: untracking is not enough for a leaked secret.

## Step 1: Pick the stacks

Built-in templates: `node`, `python`, `rust`, `go`, `unity`,
`android`, `macos`, `windows`, `linux`, `vscode`, `jetbrains`, `vim`.
Common aliases work too: `nodejs`, `py`, `golang`, `osx`, `code`.

Pick one language template, the operating systems in use, and the
editors in use. Do not add templates "just in case" for stacks nobody
on the project uses; every line is something a future reader has to
understand.

## Step 2: Assemble without duplicates

Use the included script so merging is exact:

```bash
python3 scripts/gitignore.py --list
python3 scripts/gitignore.py --stacks node,macos,vscode
python3 scripts/gitignore.py --stacks python,linux --output .gitignore
python3 scripts/gitignore.py --check .gitignore
```

Overlapping patterns keep their first home and the script reports
what it dropped, for example `build/` appears in Node, Python, and
Android templates but is written once. `--check` scans an existing
.gitignore and reports duplicate pattern lines with line numbers.

If you cannot run the script, merge by hand with the same rule: each
pattern once, grouped under a comment that says why it is ignored.

## Step 3: Explain and trim

Walk through the sections in plain words:

- Dependencies and build output are ignored because they are
  recreated by install and build commands.
- Caches and logs are ignored because they change on every run and
  mean nothing to another machine.
- `.env` and keystores are ignored because they hold secrets. An
  example file such as `.env.example` with placeholder values can
  stay tracked.
- Operating system and editor files are ignored because they are
  personal to one machine.

Then trim for this project. Common judgment calls:

- `Cargo.lock`: commit it for applications, ignore it for libraries.
- `vendor/` in Go: ignore only if the project does not vendor.
- `.vscode/tasks.json` and `launch.json`: share them only if the
  team agreed; the template keeps those two and ignores the rest.
- `dist/` or `build/`: keep tracked only when a deploy step reads
  the committed folder, and say so in a comment.

## Step 4: Files Git already tracks

Adding a pattern does not untrack a file that is already committed.
Git keeps following it, and changes keep showing in `git status`.
This is the most common .gitignore surprise, so check for it:

```bash
git ls-files | grep -E '(^|/)(\.env|node_modules/|\.DS_Store)'
```

To stop tracking while keeping the local file:

```bash
git rm --cached .env
git rm -r --cached node_modules
git commit -m "Stop tracking files covered by .gitignore"
```

`--cached` removes the file from the index only; the copy on disk
stays. Verify with `git check-ignore -v <path>`, which prints the
.gitignore line that matches, or nothing when no pattern matches.

If a real secret was committed, untracking does not remove it from
history. Tell the user to rotate the secret first, then consider a
history rewrite. Never present `git rm --cached` as a fix for a
leaked credential.

## Example

Input: "Node API, I work on a Mac, team uses VS Code. .env is already
in the repo."

Run:

```bash
python3 scripts/gitignore.py --stacks node,macos,vscode --output .gitignore
```

Output (29 patterns, 0 duplicates): sections for Node dependencies,
build output, logs, `.env` files and caches; macOS Finder files such
as `.DS_Store`; VS Code personal settings with `tasks.json` and
`launch.json` kept shareable.

Then the tracked-file fix:

```bash
git rm --cached .env
git add .gitignore
git commit -m "Add .gitignore and stop tracking .env"
```

And the warning: if that `.env` held real keys, rotate them, because
they remain in earlier commits.

## Troubleshooting

- **Pattern matches nothing.** Check spelling and whether the pattern
  needs a trailing slash for a directory. `git check-ignore -v path`
  tells you if any line matches.
- **File still tracked.** It was committed before the pattern existed.
  Use step 4.
- **Negation does not work.** A `!file` line cannot re-include a file
  when its parent directory is excluded. Ignore `dir/*` instead of
  `dir/`, then negate the file inside.
- **Pattern works for me, not a teammate.** Global gitignore settings
  (`core.excludesFile`) differ per machine. Project rules belong in
  the repo .gitignore.
- **Everything in a folder is ignored unexpectedly.** A broad pattern
  such as `build/` matches a folder named build at any depth. Anchor
  it with a leading slash, `/build/`, for the root only.

## Honest limits

- Templates are conservative starting points, not a copy of any
  template site and not a substitute for reading your framework docs.
  A new tool version can add generated files the template misses.
- The script merges and deduplicates; it does not decide project
  policy such as lockfiles, vendoring, or committed build output.
  Those choices are flagged, not made for you.
- Ignoring a file never removes it from history and never protects a
  secret that was already pushed.
