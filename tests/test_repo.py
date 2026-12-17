"""Checks on the committed README files and the workflow definition."""

import re
import subprocess
import unittest

from tests.helpers import ROOT

import check
from profile_kit.validate import parity_problems, readme_facts

WORKFLOW = ROOT / ".github" / "workflows" / "profile-data.yml"


class ReadmeTest(unittest.TestCase):
    def test_offline_checks_pass(self):
        self.assertEqual(check.offline(), [])

    def test_parity_detects_drift(self):
        en = (ROOT / "README.md").read_text(encoding="utf-8")
        pt = (ROOT / "README.pt-BR.md").read_text(encoding="utf-8")
        self.assertEqual(parity_problems(en, pt), [])
        self.assertTrue(parity_problems(en + "\n[x](https://example.com)\n", pt))
        self.assertTrue(parity_problems(en + "\n## Extra\n", pt))

    def test_no_personal_or_remote_extras(self):
        for name in ("README.md", "README.pt-BR.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            facts = readme_facts(text)
            with self.subTest(name=name):
                self.assertNotRegex(text, r"[\w.+-]+@[\w-]+\.[\w.]+")   # no e-mail address
                for banned in ("instagram", "twitch", "jtvnw", "shields.io", "Banco Safra", "beacons.ai"):
                    self.assertNotIn(banned.lower(), text.lower())
                self.assertFalse([u for u in facts["images"] if u.startswith("http")])
                self.assertIn("<!-- activity:start -->", text)


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        self.text = WORKFLOW.read_text(encoding="utf-8")

    def test_actions_pinned_to_full_sha(self):
        texts = [p.read_text(encoding="utf-8") for p in (ROOT / ".github" / "workflows").glob("*.yml")]
        uses = [u for t in texts for u in re.findall(r"uses:\s*([^\s#]+)", t)]
        self.assertTrue(uses)
        for u in uses:
            with self.subTest(uses=u):
                self.assertRegex(u, r"^actions/[\w-]+@[0-9a-f]{40}$")

    def test_triggers_and_limits(self):
        self.assertIn("workflow_dispatch:", self.text)
        cron = re.search(r'cron:\s*"(\S+) (\S+)', self.text)
        self.assertIsNotNone(cron)
        self.assertNotIn(cron.group(1), {"0", "*"})
        self.assertNotRegex(self.text, r"(?m)^\s*(push|pull_request|pull_request_target):")
        self.assertIn("concurrency:", self.text)
        self.assertEqual(self.text.count("timeout-minutes:"), 2)

    def test_permissions_are_minimal(self):
        self.assertRegex(self.text, r"(?m)^permissions: \{\}$")
        self.assertEqual(re.findall(r"contents: (\w+)", self.text), ["read", "write"])
        self.assertNotIn("secrets.", self.text)
        self.assertIn("persist-credentials: false", self.text)
        self.assertIn("if: github.ref == format('refs/heads/{0}', github.event.repository.default_branch)",
                      self.text)

    def test_git_usage_is_safe(self):
        self.assertNotRegex(self.text, r"git add (\.|-A|--all)")
        self.assertNotIn("--force", self.text)
        self.assertNotRegex(self.text, r"push\s+-f")
        self.assertIn("--print-allowlist", self.text)
        self.assertIn("git diff --cached --quiet", self.text)

    def test_no_expressions_inside_run_blocks(self):
        blocks = re.findall(r"run: \|\n((?:\s{10,}.*\n)+)", self.text)
        blocks += re.findall(r"run: (.+)", self.text)
        for block in blocks:
            self.assertNotIn("${{", block)


class HygieneTest(unittest.TestCase):
    def test_tracked_files_have_no_secrets_or_local_paths(self):
        try:
            files = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT,
                                   capture_output=True, text=True, check=True).stdout.split()
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git not available")
        patterns = [r"gh[pousr]_[A-Za-z0-9]{20,}", r"github_pat_", r"C:\\\\Users", r"/c/Users/",
                    r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY"]
        for rel in files:
            path = ROOT / rel
            if path.suffix in {".png", ".jpg"} or not path.is_file():
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for pat in patterns:
                with self.subTest(file=rel, pattern=pat):
                    if rel == "tests/test_repo.py":
                        continue
                    self.assertIsNone(re.search(pat, text))


if __name__ == "__main__":
    unittest.main()
