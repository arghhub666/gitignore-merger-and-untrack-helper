# Gitignore Merger and Untrack Helper

[![CI](https://github.com/arghhub666/gitignore-merger-and-untrack-helper/actions/workflows/ci.yml/badge.svg)](https://github.com/arghhub666/gitignore-merger-and-untrack-helper/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) [![Agensi](https://img.shields.io/badge/Agensi-free_skill-7c3aed)](https://agensi.io/skills/gitignore-merger-and-untrack-helper)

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

## What's inside

This repository contains the complete free skill package:

- `SKILL.md`
- `scripts/gitignore.py`
- `references/pattern-notes.md`
- `LICENSE` - MIT License
- `.github/workflows/ci.yml` - automated checks that run on every push

The same skill is also listed for free on Agensi: https://agensi.io/skills/gitignore-merger-and-untrack-helper

## License

[MIT](LICENSE). Copyright (c) 2026 ARGH.
