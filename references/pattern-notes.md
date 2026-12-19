# .gitignore pattern notes

Quick reference for the rules the templates rely on.

## Pattern syntax

- `name/` matches a directory named `name` at any depth.
- `/name/` matches only at the repository root.
- `*.log` matches files ending in `.log` at any depth.
- `**/*.rs.bk` matches at any depth, including the root.
- `!file` re-includes a file, but only when no parent directory is
  excluded. Prefer `dir/*` plus `!dir/keep.txt` over `dir/` plus a
  negation that Git will silently ignore.
- `[Ll]ibrary/` matches `Library/` and `library/`, useful for Unity
  folders whose casing varies by platform.
- A `#` line is a comment. A pattern that starts with `#` needs a
  backslash escape, `\#file`, to match a real file.
- Trailing spaces are ignored unless escaped with a backslash.

## Where ignore rules can live

1. `.gitignore` in the repo: shared project rules. This skill writes
   this file.
2. `.git/info/exclude`: personal rules for one clone, not shared.
3. Global excludes file (`core.excludesFile`): personal rules for
   every repo on one machine, good for editor and OS files.

When a pattern works on one machine and not another, check levels 2
and 3 before editing the repo file.

## Already tracked files

.gitignore only affects untracked files. For a tracked file:

```bash
git rm --cached path/to/file
git rm -r --cached path/to/dir
```

The working copy stays on disk. Commit the removal together with the
.gitignore change so the next clone is clean.

## Checking a path

```bash
git check-ignore -v path/to/file
```

Prints the file, line number, and pattern that matches. No output
means nothing ignores that path.

## Secrets

Ignoring `.env` prevents future accidents. It does not clean history.
A pushed secret must be rotated; history rewriting is a separate,
coordinated operation that changes commit hashes for everyone.
