"""Run from codex/ with python3 -B -m unittest test_install."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import install


class InstallerTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.home = Path(work.name)
        self.dest = self.home / "skills"
        self.groups = install.verify()

    def cli(self, *args, status=0):
        result = subprocess.run(
            [sys.executable, "-B", install.ROOT / "install.py", *args],
            env={**os.environ, "CODEX_HOME": str(self.home)},
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, status, result.stderr)
        return result.stdout

    def test_upstream_scope(self):
        manifest = install.ROOT.parent / ".claude-plugin/plugin.json"
        exported = json.loads(manifest.read_text(encoding="utf-8"))["skills"]
        self.assertEqual({Path(p).name for p in exported}, set(self.groups) - {".mattpocock"})

    def test_check_writes_nothing_and_install_is_repeatable(self):
        self.cli("--check")
        self.assertFalse(self.dest.exists())
        self.dest.mkdir()
        (self.dest / "other").write_text("keep")
        self.cli()
        for name, expected in self.groups.items():
            self.assertEqual(install.inventory(self.dest / name), expected)
        self.assertIn("added: (none)", self.cli())
        self.assertEqual((self.dest / "other").read_text(), "keep")

    def test_last_conflict_prevents_all_writes(self):
        local = self.dest / "writing-for-agents"
        local.mkdir(parents=True)
        (local / "notes").write_text("private")
        before = install.inventory(self.dest)
        self.cli(status=1)
        self.assertEqual(install.inventory(self.dest), before)

    def test_no_link_traversal(self):
        outside = self.home / "other"
        outside.mkdir()
        self.dest.symlink_to(outside)
        self.cli(status=1)
        self.dest.unlink()
        self.dest.mkdir()
        (self.dest / "ask-matt").symlink_to(outside)
        self.cli("--dest", self.dest, status=1)
        self.assertEqual(list(outside.iterdir()), [])
        self.assertEqual(list(self.dest.iterdir()), [self.dest / "ask-matt"])

    def test_tampering_does_not_install(self):
        with patch.object(install, "SOURCE", self.home / "bad"):
            install.SOURCE.mkdir()
            (install.SOURCE / "extra").write_text("unexpected")
            with self.assertRaisesRegex(ValueError, "MANIFEST"):
                install.verify()
            (install.SOURCE / "link").symlink_to("missing")
            with self.assertRaisesRegex(ValueError, "symbolic"):
                install.verify()

    def test_failed_move_undoes_only_new_directories(self):
        self.dest.mkdir()
        keep = self.dest / "other"
        keep.write_text("keep")
        rename = Path.rename

        def move(source, target):
            if target == self.dest / "code-review":
                raise OSError("fixture")
            return rename(source, target)

        with patch.object(Path, "rename", move), self.assertRaisesRegex(OSError, "fixture"):
            install.install(self.dest, self.groups, list(self.groups))
        self.assertEqual(list(self.dest.iterdir()), [keep])
        self.assertEqual(keep.read_text(), "keep")
