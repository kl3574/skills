#!/usr/bin/env python3
"""Enumerate review inputs without checking out files or printing their contents."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path


def git(*args, check=True):
    cmd = ["git", "--no-optional-locks", "--no-lazy-fetch", "-c", "core.fsmonitor=false", *args]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if check and p.returncode:
        raise ValueError(f"git {args[0]} failed ({p.returncode}). Check the repository and references.")
    return p


def resolve(ref):
    if not ref or ref.startswith("-"):
        raise ValueError("Expected a revision, not an option.")
    out = git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").stdout
    return out.strip().decode("ascii")


def split(data):
    return list(map(os.fsdecode, data.rstrip(b"\0").split(b"\0"))) if data else []


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--scope", choices=("worktree", "committed", "staged", "unstaged"), default="worktree")
    cli.add_argument("--base", help="Revision whose merge base with the reviewed tip starts the diff")
    cli.add_argument("--head", help="Reviewed commit for --scope committed (default HEAD)")
    args = cli.parse_args()
    if args.head == "" or args.base == "":
        cli.error("Revisions must not be empty.")
    if args.scope == "committed" and not args.base:
        cli.error("--scope committed requires --base")
    if args.head and args.scope != "committed":
        cli.error("--head requires --scope committed")
    if args.base and args.scope in ("staged", "unstaged"):
        cli.error("--base is incompatible with index-only comparisons")
    if any(os.environ.get(k) for k in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE")):
        cli.error("Run in the intended checkout without Git directory or index overrides.")
    root = os.fsdecode(git("rev-parse", "--show-toplevel").stdout.removesuffix(b"\n"))
    os.chdir(root)
    unborn = (not args.head and not args.base
              and git("symbolic-ref", "-q", "HEAD", check=False).returncode == 0
              and git("rev-parse", "--verify", "-q", "HEAD", check=False).returncode == 1)
    tip = None if unborn else resolve(args.head or "HEAD")
    base = resolve(args.base) if args.base else tip
    start = tip
    if base != tip:
        bases = git("merge-base", "--all", base, tip).stdout.decode().split()
        if len(bases) != 1:
            raise ValueError("Need a unique merge base. Clarify which comparison to use.")
        start = bases[0]
    groups, drift = {}, hashlib.sha256()

    def diff(key, *revs):
        data = git("diff", "--raw", "-z", "--no-abbrev", "--no-renames", "--no-ext-diff",
                   "--no-textconv", "--ignore-submodules=none", *revs, "--").stdout
        drift.update(key.encode() + b"\0" + data)
        groups[key] = split(data)[1::2]  # --no-renames gives exactly one path per raw header

    if args.scope == "committed":
        diff("committed", start, tip)
    else:
        if args.scope in ("worktree", "staged"):
            diff("staged", "--cached", *([tip] if tip else []))
        if args.scope in ("worktree", "unstaged"):
            diff("unstaged")
        if args.scope == "worktree":
            if start:
                diff("combined_tracked", start)
            groups["untracked"] = split(git("ls-files", "-z", "--others", "--exclude-standard").stdout)
        if args.scope != "staged":
            for path in sorted({p for paths in groups.values() for p in paths}):
                drift.update(os.fsencode(path) + b"\0")
                try:
                    s = Path(path).lstat()
                    drift.update(str((s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_ino)).encode())
                except (FileNotFoundError, NotADirectoryError):
                    drift.update(b"missing")
        groups["unmerged"] = sorted({row.split("\t", 1)[1] for row in split(git("ls-files", "-u", "-z").stdout)})
    print(json.dumps(dict(root=root, scope=args.scope, head=tip, base=base, merge_base=start,
                          groups=groups, empty=not any(groups.values()), drift_hint=drift.hexdigest()),
                     ensure_ascii=True, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(str(error))
