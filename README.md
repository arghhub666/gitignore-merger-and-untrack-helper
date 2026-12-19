# Gitignore Merger and Untrack Helper

Free AI-agent skill: build a clean .gitignore for your stack, merged
without duplicates, with each section explained and a fix for files
Git already tracks.

Get it on Agensi: https://agensi.io/skills/gitignore-merger-and-untrack-helper

## What it does

- Merges templates for Node, Python, Rust, Go, Unity, and Android
- Adds macOS, Windows, Linux, and editor rules (VS Code, JetBrains, Vim)
- Removes duplicate patterns and reports what it dropped
- Explains why each section is ignored, in plain words
- Untracks files committed before the pattern existed
  (`git rm --cached`, local copy stays)
- Checks an existing .gitignore for duplicate lines

Includes a small Python script (standard library only) so merging is
exact. Tested with a Node + macOS + VS Code merge (29 patterns, 0
duplicates), a five-stack merge that removed 6 duplicates, and a real
Git repository where a tracked `.env` kept showing as modified until
it was untracked.

Templates are conservative starting points. Ignoring a file never
removes it from history, and a pushed secret must be rotated.
