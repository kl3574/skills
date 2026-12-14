#!/usr/bin/env python3
"""Read-only check of repository guidance paths. Does not infer a document's purpose."""
import argparse
import json
import os
import stat
from pathlib import Path

RULES = ("AGENTS.md", "CLAUDE.md")
DOMAIN = ("CONTEXT.md", "CONTEXT-MAP.md", "GLOSSARY.md", "GLOSSARY-MAP.md")
DOCS = ("docs/agents/issue-tracker.md", "docs/agents/triage-labels.md", "docs/agents/domain.md")


def inspect(root, name):
    path = root / name
    try:
        # Reject broken ancestor links as well as broken leaf links.
        prefix = root
        for segment in Path(name).parts:
            prefix = prefix / segment
            if prefix.is_symlink():
                prefix.resolve(strict=True).relative_to(root)
            if prefix != path and prefix.exists() and not prefix.is_dir():
                return {"state": "invalid_parent"}
        target = path.resolve(strict=False)
        rel = str(target.relative_to(root))
        if any(part.casefold() == ".git" for part in Path(rel).parts):
            return {"state": "git_metadata"}
        if not target.exists():
            return {"state": "missing", "target": rel}
        s = target.stat()
        state = "file" if stat.S_ISREG(s.st_mode) else "special"
        if state == "file" and s.st_nlink > 1:
            state = "hardlinked"
        return {"state": state, "target": rel, "symlink": path.is_symlink()}
    except ValueError:
        return {"state": "outside"}
    except FileNotFoundError:
        return {"state": "dangling"}
    except (RuntimeError, OSError) as e:
        return {"state": "unresolved", "error": type(e).__name__}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Intended repository root")
    try:
        root = parser.parse_args().root.resolve(strict=True)
    except (RuntimeError, OSError):
        parser.error("root must resolve to a readable directory")
    if not root.is_dir():
        parser.error("root must be a directory")
    entries = {p: inspect(root, p) for p in (*RULES, *DOMAIN, *DOCS)}
    for name, entry in entries.items():
        if "target" in entry:
            same = [p for p in entries if p != name and entries[p].get("target") == entry["target"]]
            if same:
                entry["same_target"] = same
    print(json.dumps({"root": os.fspath(root), "entries": entries}, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
