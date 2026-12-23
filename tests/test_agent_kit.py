#!/usr/bin/env python3
"""Tests for Agent Kit catalog integrity and pinned distribution."""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

REPO = Path(__file__).resolve().parents[1]
TOOLS = REPO / "tools"
CATALOG_PATH = REPO / "skills" / "catalog.json"
FRONTMATTER_NAME = re.compile(r"""^name:\s*["']?([^"'\s]+)""", re.MULTILINE)


def run_python(script, *args, cwd=None):
    return subprocess.run(
        [sys.executable, "-B", str(script), *map(str, args)],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


def assert_success(test, process):
    test.assertEqual(
        process.returncode,
        0,
        f"stdout:\n{process.stdout}\nstderr:\n{process.stderr}",
    )


class CatalogIntegrityTests(unittest.TestCase):
    def test_catalog_paths_frontmatter_and_directories_agree(self):
        catalog = json.loads(CATALOG_PATH.read_text())
        self.assertEqual(catalog["schema_version"], 1)
        self.assertEqual(list(catalog["providers"]), ["agent-kit"])
        provider = catalog["providers"]["agent-kit"]
        paths = provider["skill_paths"]
        rows = catalog["skills"]
        names = [row["skill"] for row in rows]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(set(names), set(paths))

        for row in rows:
            self.assertEqual(row["provider"], "agent-kit")
            directory = REPO / paths[row["skill"]]
            skill_file = directory / "SKILL.md"
            self.assertTrue(skill_file.is_file(), row["skill"])
            match = FRONTMATTER_NAME.search(skill_file.read_text())
            self.assertIsNotNone(match, row["skill"])
            self.assertEqual(match.group(1), row["skill"])

        directories = {
            path.name
            for path in (REPO / ".agents" / "skills").iterdir()
            if path.is_dir()
        }
        self.assertEqual(directories, set(paths))
        for notice in provider.get("notices", {}).values():
            self.assertTrue((REPO / notice["source_path"]).is_file(), notice)

    def test_ea_is_canonical_and_legacy_name_is_gone(self):
        catalog = json.loads(CATALOG_PATH.read_text())
        provider = catalog["providers"]["agent-kit"]
        self.assertEqual(provider["skill_paths"]["ea"], ".agents/skills/ea")
        self.assertNotIn("chief-of-staff", CATALOG_PATH.read_text())
        self.assertTrue((REPO / ".agents" / "skills" / "ea" / "SKILL.md").is_file())
        self.assertFalse((REPO / ".agents" / "skills" / "chief-of-staff").exists())

    def test_upstream_snapshot_is_pristine(self):
        code = (
            "import pathlib, sys; sys.path.insert(0, sys.argv[1]); "
            "import upstream; "
            "print(*upstream.check_pristine(pathlib.Path(sys.argv[2]).resolve()), sep='\\n')"
        )
        process = subprocess.run(
            [sys.executable, "-B", "-c", code, str(TOOLS), str(REPO)],
            capture_output=True,
            text=True,
        )
        assert_success(self, process)
        self.assertEqual(process.stdout.strip(), "")


class PinnedDistributionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="agent-kit-tests-")
        cls.root = Path(cls.temporary.name)
        cls.kit = cls.root / "kit"
        cls.kit.mkdir()
        for item in (
            ".agents",
            "skills",
            "tools",
            "templates",
            "provenance",
            "docs",
            "NOTICE",
            "AGENTS.md",
        ):
            source = REPO / item
            destination = cls.kit / item
            if source.is_dir():
                shutil.copytree(
                    source,
                    destination,
                    symlinks=True,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
                )
            else:
                shutil.copy2(source, destination)

        subprocess.run(["git", "init", "-q"], cwd=cls.kit, check=True)
        subprocess.run(["git", "add", "-A"], cwd=cls.kit, check=True)
        subprocess.run(
            [
                "git",
                "-c",
                "user.name=Agent Kit Tests",
                "-c",
                "user.email=agent-kit-tests@example.invalid",
                "-c",
                "commit.gpgsign=false",
                "commit",
                "-q",
                "-m",
                "test snapshot",
            ],
            cwd=cls.kit,
            check=True,
        )
        cls.ref = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=cls.kit,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        if not re.fullmatch(r"[0-9a-f]{40}", cls.ref):
            raise RuntimeError(f"unexpected test commit SHA: {cls.ref!r}")

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def run_skills(self, *args):
        return run_python(self.kit / "tools" / "skills.py", *args, cwd=self.kit)

    def test_list_select_install_check_and_local_edit_refusal(self):
        listed = self.run_skills("list", "--ref", self.ref)
        assert_success(self, listed)
        self.assertIn("engineering/ea [agent-kit]", listed.stdout)
        self.assertNotIn("chief-of-staff", listed.stdout)
        catalog = json.loads(CATALOG_PATH.read_text())
        released = [
            line
            for line in listed.stdout.splitlines()
            if line.endswith(" [agent-kit]")
        ]
        self.assertEqual(len(released), len(catalog["skills"]))

        project = self.root / "consumer"
        project.mkdir()
        selected = self.run_skills(
            "select",
            "--project",
            project,
            "--ref",
            self.ref,
            "--skill",
            "ea",
            "--client",
            "both",
            "--apply",
        )
        assert_success(self, selected)
        manifest = json.loads((project / ".agents" / "skills-manifest.json").read_text())
        self.assertEqual([entry["skill"] for entry in manifest["skills"]], ["ea"])
        self.assertEqual(manifest["skills"][0]["destination"], ".agents/skills/ea")
        self.assertEqual(manifest["clients"], ["codex", "claude"])

        previewed = self.run_skills("preview", "--project", project)
        assert_success(self, previewed)
        self.assertIn(".agents/skills/ea:", previewed.stdout)

        installed = self.run_skills("install", "--project", project)
        assert_success(self, installed)
        installed_skill = project / ".agents" / "skills" / "ea" / "SKILL.md"
        self.assertEqual(
            installed_skill.read_bytes(),
            (self.kit / ".agents" / "skills" / "ea" / "SKILL.md").read_bytes(),
        )
        self.assertTrue(
            (project / ".agents" / "skills" / "ea" / "PROVIDER-NOTICES" / "NOTICE").is_file()
        )
        lock = json.loads((project / ".agents" / "skills-lock.json").read_text())
        self.assertRegex(
            lock["skills"][".agents/skills/ea"]["sha256"], r"^[0-9a-f]{64}$"
        )
        link = project / ".claude" / "skills"
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.resolve(), (project / ".agents" / "skills").resolve())

        checked = self.run_skills("check", "--project", project)
        assert_success(self, checked)
        self.assertIn("match", checked.stdout)

        installed_skill.write_text(installed_skill.read_text() + "\nlocal edit\n")
        checked_after_edit = self.run_skills("check", "--project", project)
        self.assertEqual(checked_after_edit.returncode, 1)
        self.assertIn("Not installed at selected revision", checked_after_edit.stderr)
        install_after_edit = self.run_skills("install", "--project", project)
        self.assertEqual(install_after_edit.returncode, 1)
        self.assertIn("Refusing locally edited copy", install_after_edit.stderr)

    def test_setup_apply_installs_starter_skills_and_client_link(self):
        project = self.root / "setup-consumer"
        project.mkdir()
        applied = run_python(
            self.kit / "tools" / "setup.py",
            "--project",
            project,
            "--ref",
            self.ref,
            "--client",
            "both",
            "--apply",
            cwd=self.kit,
        )
        assert_success(self, applied)
        self.assertIn("Applied complete setup", applied.stdout)
        self.assertTrue((project / ".agents" / "skills" / "ea" / "SKILL.md").is_file())
        self.assertTrue((project / ".agents" / "setup-lock.json").is_file())
        link = project / ".claude" / "skills"
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.resolve(), (project / ".agents" / "skills").resolve())
        checked = self.run_skills("check", "--project", project)
        assert_success(self, checked)


if __name__ == "__main__":
    unittest.main()
