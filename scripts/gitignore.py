#!/usr/bin/env python3
"""Assemble a .gitignore from built-in stack templates.

Standard library only. Templates are conservative starting points based on
the files each tool generates; they are not copied from any template site.

Examples:
    python3 gitignore.py --list
    python3 gitignore.py --stacks node,macos,vscode
    python3 gitignore.py --stacks python,linux --output .gitignore
    python3 gitignore.py --check .gitignore
"""

import argparse
import sys

# Each template: title, one-line reason, list of (comment, [patterns]) groups.
TEMPLATES = {
    "node": ("Node", "dependencies, build output, logs, and local env files", [
        ("Dependencies (reinstall with npm install)", ["node_modules/"]),
        ("Build output", ["dist/", "build/", ".next/", "out/", "coverage/"]),
        ("Logs", ["*.log", "npm-debug.log*", "yarn-error.log*", "pnpm-debug.log*"]),
        ("Local environment and secrets", [".env", ".env.local", ".env.*.local"]),
        ("Caches and misc", [".cache/", ".parcel-cache/", ".eslintcache", "*.tsbuildinfo"]),
    ]),
    "python": ("Python", "bytecode, virtual environments, test and tool caches", [
        ("Bytecode", ["__pycache__/", "*.py[cod]", "*$py.class"]),
        ("Virtual environments", [".venv/", "venv/", "env/"]),
        ("Distribution and packaging", ["dist/", "build/", "*.egg-info/", ".eggs/"]),
        ("Test and tool caches", [".pytest_cache/", ".mypy_cache/", ".ruff_cache/", ".coverage", "htmlcov/"]),
        ("Local environment", [".env"]),
        ("Notebooks checkpoints", [".ipynb_checkpoints/"]),
    ]),
    "rust": ("Rust", "Cargo build output and backup files", [
        ("Cargo build output", ["/target/", "target/"]),
        ("Backup files from rustfmt and editors", ["**/*.rs.bk"]),
        ("Profiling data", ["*.profraw", "perf.data*"]),
        ("Note: Cargo.lock is usually committed for apps, ignored for libraries", []),
    ]),
    "go": ("Go", "binaries, test output, and local tooling files", [
        ("Binaries and test binaries", ["*.exe", "*.dll", "*.so", "*.dylib", "*.test"]),
        ("Coverage and profiles", ["*.out", "coverage.txt", "*.prof"]),
        ("Local workspace file", ["go.work", "go.work.sum"]),
        ("Vendor directory is a project choice; uncomment if you do not vendor", ["# vendor/"]),
    ]),
    "unity": ("Unity", "generated Library, Temp, and build folders", [
        ("Generated folders (Unity recreates these)", ["[Ll]ibrary/", "[Tt]emp/", "[Oo]bj/", "[Bb]uild/", "[Bb]uilds/", "[Ll]ogs/"]),
        ("User settings", ["[Uu]ser[Ss]ettings/"]),
        ("Memory captures and recordings", ["[Mm]emoryCaptures/", "[Rr]ecordings/"]),
        ("Asset store and crash files", ["Assets/AssetStoreTools*", "sysinfo.txt", "*.stackdump"]),
        ("Note: keep Assets/, Packages/, ProjectSettings/ and their .meta files", []),
    ]),
    "android": ("Android", "Gradle and Android Studio build output", [
        ("Gradle", [".gradle/", "build/", "app/build/"]),
        ("Local config (contains your SDK path)", ["local.properties"]),
        ("IDE and captures", [".idea/", "captures/", ".externalNativeBuild/", ".cxx/"]),
        ("Signing and release output: never commit keystores", ["*.jks", "*.keystore", "*.apk", "*.aab"]),
        ("Logs", ["*.log"]),
    ]),
    "macos": ("macOS", "Finder and Spotlight metadata files", [
        ("Finder metadata", [".DS_Store", "._*", ".Spotlight-V100", ".Trashes"]),
        ("Volume and temporary files", [".fseventsd", ".TemporaryItems", ".apdisk"]),
    ]),
    "windows": ("Windows", "Explorer thumbnail and desktop files", [
        ("Explorer metadata", ["Thumbs.db", "ehthumbs.db", "Desktop.ini", "$RECYCLE.BIN/"]),
        ("Installer and shortcut leftovers", ["*.lnk"]),
    ]),
    "linux": ("Linux", "trash, backup, and thumbnail files", [
        ("Trash and backups", [".Trash-*", "*~", ".directory"]),
        ("Thumbnail cache", [".thumbnails/"]),
        ("NFS temporary files", [".nfs*"]),
    ]),
    "vscode": ("VS Code", "personal editor settings", [
        ("Personal settings (share tasks/launch only if the team agrees)", [".vscode/*", "!.vscode/tasks.json", "!.vscode/launch.json"]),
        ("History and workspace storage", [".history/", "*.code-workspace"]),
    ]),
    "jetbrains": ("JetBrains IDEs", "IntelliJ, PyCharm, WebStorm project files", [
        ("IDE project files", [".idea/", "*.iml", "*.iws"]),
        ("Local caches", ["out/", ".idea_modules/"]),
    ]),
    "vim": ("Vim", "swap, backup, and session files", [
        ("Swap and backup", ["*.swp", "*.swo", "*~", ".netrwhist"]),
        ("Sessions and undo", ["Session.vim", "*.un~"]),
    ]),
}

ALIASES = {
    "nodejs": "node", "javascript": "node", "typescript": "node",
    "py": "python", "golang": "go", "osx": "macos", "mac": "macos",
    "win": "windows", "code": "vscode", "intellij": "jetbrains",
    "pycharm": "jetbrains", "webstorm": "jetbrains",
}


def resolve(name):
    key = name.strip().lower()
    key = ALIASES.get(key, key)
    return key if key in TEMPLATES else None


def assemble(stack_names):
    """Return (text, stats). Duplicate patterns keep only their first home."""
    seen = {}
    removed = []
    lines = ["# .gitignore generated with the Gitignore Generator skill.",
             "# Review every section before committing; delete what your project needs tracked.",
             ""]
    total = 0
    for name in stack_names:
        title, reason, groups = TEMPLATES[name]
        lines.append("# ---- %s: %s ----" % (title, reason))
        for comment, patterns in groups:
            kept = []
            for pattern in patterns:
                total += 1
                if pattern in seen and not pattern.startswith("#"):
                    removed.append((pattern, seen[pattern], title))
                    continue
                seen.setdefault(pattern, title)
                kept.append(pattern)
            if kept:
                lines.append("# " + comment)
                lines.extend(kept)
            elif not patterns:
                lines.append("# " + comment)
        lines.append("")
    text = "\n".join(lines).rstrip() + "\n"
    return text, {"patterns_considered": total, "duplicates_removed": removed}


def check_file(path):
    """Report duplicate pattern lines in an existing .gitignore."""
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            raw = handle.readlines()
    except OSError as error:
        print("error: cannot read %s (%s)" % (path, error.strerror or error), file=sys.stderr)
        return 2
    seen = {}
    duplicates = []
    patterns = 0
    for number, line in enumerate(raw, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        patterns += 1
        if stripped in seen:
            duplicates.append((stripped, seen[stripped], number))
        else:
            seen[stripped] = number
    print("%s: %d pattern lines, %d duplicates" % (path, patterns, len(duplicates)))
    for pattern, first, again in duplicates:
        print("  duplicate %r on line %d (first on line %d)" % (pattern, again, first))
    return 1 if duplicates else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Assemble a .gitignore from stack templates.")
    parser.add_argument("--stacks", help="comma-separated stacks, e.g. node,macos,vscode")
    parser.add_argument("--output", help="write to this file instead of printing")
    parser.add_argument("--list", action="store_true", help="list available stacks")
    parser.add_argument("--check", metavar="FILE", help="check an existing .gitignore for duplicate patterns")
    args = parser.parse_args(argv)

    if args.list:
        for name in sorted(TEMPLATES):
            print("%-10s %s" % (name, TEMPLATES[name][1]))
        return 0
    if args.check:
        return check_file(args.check)
    if not args.stacks:
        parser.error("give --stacks, --list, or --check")

    names, unknown = [], []
    for part in args.stacks.split(","):
        if not part.strip():
            continue
        resolved = resolve(part)
        if resolved is None:
            unknown.append(part.strip())
        elif resolved not in names:
            names.append(resolved)
    if unknown:
        print("error: unknown stack(s): %s" % ", ".join(unknown), file=sys.stderr)
        print("available: %s" % ", ".join(sorted(TEMPLATES)), file=sys.stderr)
        return 2
    if not names:
        print("error: no stacks given", file=sys.stderr)
        return 2

    text, stats = assemble(names)
    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as handle:
                handle.write(text)
        except OSError as error:
            print("error: cannot write %s (%s)" % (args.output, error.strerror or error), file=sys.stderr)
            return 2
        print("wrote %s (%s)" % (args.output, ", ".join(names)), file=sys.stderr)
    else:
        sys.stdout.write(text)
    for pattern, first, again in stats["duplicates_removed"]:
        print("note: duplicate %r kept under %s, dropped from %s" % (pattern, first, again), file=sys.stderr)
    print("stacks: %s; patterns considered: %d; duplicates removed: %d"
          % (", ".join(names), stats["patterns_considered"], len(stats["duplicates_removed"])), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
