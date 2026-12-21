import tempfile
import unittest
from pathlib import Path

from lib import corpus_lint


class CorpusLintTests(unittest.TestCase):
    def _default_cfg(self) -> dict:
        return corpus_lint.load_config(Path(__file__).resolve().parent.parent / "lib" / "lint.toml")

    def test_simple_toml_fallback_parser(self) -> None:
        parsed = corpus_lint._parse_simple_toml(
            "# comment\n"
            "[rules.demo]\n"
            "enabled = true\n"
            "enforce = false\n"
            "[skip]\n"
            'paths = ["foo/bar", "baz"]\n'
        )
        self.assertTrue(parsed["rules"]["demo"]["enabled"])
        self.assertFalse(parsed["rules"]["demo"]["enforce"])
        self.assertEqual(parsed["skip"]["paths"], ["foo/bar", "baz"])

    def test_detects_bad_claude_shim_and_broken_links(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text(
                "# Repo\n\n## Existing Heading's Title\n\n"
                "Valid: [ok](#existing-headings-title)\n"
                "Bad file: [missing](./nope.md)\n"
                "Bad anchor: [bad](#does-not-exist)\n",
                encoding="utf-8",
            )
            (root / "CLAUDE.md").write_text("# Missing import on line 1\n", encoding="utf-8")

            findings = corpus_lint.lint_root(root, self._default_cfg())
            rules_hit = [f["rule"] for f in findings]
            self.assertIn("shim-first-line", rules_hit)
            self.assertEqual(rules_hit.count("broken-links"), 2)

    def test_valid_repo_passes_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text("# Repo\n\n## Setup\nSee [Setup](#setup).\n", encoding="utf-8")
            (root / "CLAUDE.md").write_text("@AGENTS.md\n\n# Claude\n", encoding="utf-8")
            findings = corpus_lint.lint_root(root, self._default_cfg())
            self.assertEqual(findings, [])

    def test_external_anchored_link_reports_finding_without_crashing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            sibling = base / "sibling"
            sibling.mkdir()
            (sibling / "README.md").write_text("# Sibling\n", encoding="utf-8")
            repo = base / "repo"
            repo.mkdir()
            (repo / "AGENTS.md").write_text(
                "# Repo\nSee [ext](../sibling/README.md#missing-anchor).\n",
                encoding="utf-8",
            )
            findings = corpus_lint.lint_root(repo, self._default_cfg())
            self.assertEqual(len(findings), 1)
            self.assertEqual(findings[0]["rule"], "broken-links")
            self.assertIn("#missing-anchor", findings[0]["message"])


if __name__ == "__main__":
    unittest.main()
