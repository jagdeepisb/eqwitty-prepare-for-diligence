"""Verify explicit preview opt-in, stable discovery and offline fallback."""
import html
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ReleaseSelection(unittest.TestCase):
    def test_stable_or_explicit(self):
        for name in ("website", "master"):
            with self.subTest(prompt=name):
                text = (ROOT / f"prompts/{name}.md").read_text(encoding="utf-8")
                self.assertNotRegex(text, r"[#*]|v[0-9]+[.][0-9]+[.][0-9]+-preview")
                for rule in ("Honour an explicit revision first", "latest published non-draft, non-prerelease",
                             "Never choose a preview automatically", "verify publication and label it as a preview",
                             "Never substitute another revision", "label it as a candidate",
                             "If you cannot confirm publication, use standalone mode",
                             "Never truncate silently", "validation/website.json", "full commit SHA",
                             "independent later-period counts and receipts"):
                    self.assertIn(rule, text)
                self.assertNotIn("only if I supplied an exact revision", text)

    def test_same_decision_rule(self):
        for source in ("methodology.md", "templates/decision-record.md"):
            self.assertIn("independent later-period counts and receipts", (ROOT / source).read_text(encoding="utf-8"))

    def test_release_scope(self):
        text = (ROOT / ".github/workflows/preview.yml").read_text()
        for rule in ("needs: verify", "github.ref == 'refs/heads/main'", "--verify-tag", "--latest",
                     "github.event.head_commit.message ==", "inputs.release_sha == github.sha",
                     "releases/latest", "permissions:", "contents: read"):
            self.assertIn(rule, text)
        self.assertNotIn("--prerelease", text)

    def test_offline_prompt(self):
        reader = (ROOT / "reading/index.html").read_text(encoding="utf-8")
        master = (ROOT / "prompts/master.md").read_text(encoding="utf-8")
        fields = re.findall(r"<textarea[^>]*>(.*?)</textarea>", reader, re.S)
        self.assertTrue(any(html.unescape(field).strip() == master.strip() for field in fields))

    def test_delivery_scope(self):
        for path in ['prompts/master.md', 'prompts/website.md', 'methodology.md', 'templates/decision-record.md']:
            with self.subTest(path=path):
                text = (ROOT / path).read_text(encoding="utf-8")
                self.assertIn("print every tab directly", text)
                self.assertIn("row identifier", text)
                self.assertIn("repeated keys", text)
                self.assertIn("print the saved fix", text)
