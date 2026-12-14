#!/usr/bin/env python3
"""Install the Codex edition without replacing a local skill."""

import argparse
import hashlib
import os
import re
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "skills"


def inventory(root):
    """Read regular files only, rejecting links, devices and empty subtrees."""
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"expected a regular directory: {root}")
    files = {}
    for entry in sorted(root.iterdir()):
        if entry.is_symlink():
            raise ValueError(f"symbolic link: {entry}")
        if entry.is_dir():
            for path, digest in inventory(entry).items():
                files[entry.name + "/" + path] = digest
        elif entry.is_file():
            files[entry.name] = hashlib.sha256(entry.read_bytes()).hexdigest()
        else:
            raise ValueError(f"unexpected file type: {entry}")
    if not files:
        raise ValueError(f"empty directory: {root}")
    return files


def verify():
    files = inventory(SOURCE)
    manifest = ROOT / "MANIFEST.sha256"
    expected = "".join(f"{files[p]}  {p}\n" for p in sorted(files))
    if manifest.is_symlink() or manifest.read_text(encoding="utf-8") != expected:
        raise ValueError("skills/ does not match MANIFEST.sha256")
    names = {p.split("/", 1)[0] for p in files} - {".mattpocock"}
    if len(names) != 27 or not {".mattpocock/codex.md", ".mattpocock/LICENSE"} <= files.keys():
        raise ValueError("expected 27 skills, shared instructions and license")
    for name in names:
        if not re.fullmatch("[a-z][a-z0-9-]*", name):
            raise ValueError(f"invalid skill name: {name}")
        for suffix in ("SKILL.md", "agents/openai.yaml"):
            if f"{name}/{suffix}" not in files:
                raise ValueError(f"missing {name}/{suffix}")
    return {
        name: {p.split("/", 1)[1]: value for p, value in files.items() if p.startswith(name + "/")}
        for name in sorted(names | {".mattpocock"})
    }


def plan(dest, groups):
    if ".." in dest.parts or any(p.is_symlink() for p in (dest, *dest.parents)):
        raise ValueError("choose a destination without symbolic links or parent traversal")
    if dest == ROOT or ROOT in dest.parents or dest in ROOT.parents:
        raise ValueError("destination overlaps the package")
    if dest.exists() and not dest.is_dir():
        raise ValueError(f"expected a directory: {dest}")

    pending, conflicts = [], []
    for name, expected in groups.items():
        target = dest / name
        if not os.path.lexists(target):
            pending.append(name)
            continue
        try:
            if inventory(target) == expected:
                continue
        except (OSError, ValueError):
            pass
        conflicts.append(name)
    if conflicts:
        raise ValueError("review existing directories first: " + ", ".join(conflicts))
    return pending


def install(dest, groups, pending):
    if not pending:
        return
    dest.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest, prefix=".matt-stage-") as scratch:
        stage = Path(scratch)
        for name in pending:
            shutil.copytree(SOURCE / name, stage / name, symlinks=True)
            if inventory(stage / name) != groups[name]:
                raise ValueError(f"staged files changed: {name}")

        added = []
        try:
            for name in pending:
                if os.path.lexists(dest / name):
                    raise FileExistsError(dest / name)
                (stage / name).rename(dest / name)
                added.append(name)
        except (OSError, KeyboardInterrupt):
            for name in reversed(added):
                target = dest / name
                if inventory(target) == groups[name]:
                    target.rename(stage / name)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify and preview without writing")
    parser.add_argument("--dest", type=Path, help="flat Codex skills directory")
    args = parser.parse_args()
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    dest = (args.dest or home / "skills").expanduser().absolute()
    try:
        groups = verify()
        pending = plan(dest, groups)
        if not args.check:
            install(dest, groups, pending)
        print(f"verified 27 skills and .mattpocock for {dest}")
        print("would add:" if args.check else "added:", ", ".join(pending) or "(none)")
    except (OSError, ValueError) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
