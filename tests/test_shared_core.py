import tempfile
import unittest
from pathlib import Path

from lib import shared_core


class SharedCoreTests(unittest.TestCase):
    def _make_repo(self, root: Path) -> None:
        (root / "prompts" / "codex").mkdir(parents=True)
        (root / "prompts" / "shared-core.md").write_text(
            "<!-- shared-core-covers: work.identify-task -->\n"
            "- **Rule one:** Always verify on the consumed surface.\n",
            encoding="utf-8",
        )
        (root / "prompts" / "dev-core.md").write_text(
            "# Global Rules\n\n"
            "Full policy: [index](~/.ai-behavior-policy/policy/index.md)\n\n"
            "<!-- SHARED_CORE_SLOT -->\n\n"
            "## Dev\n- Details.\n",
            encoding="utf-8",
        )
        (root / "prompts" / "codex" / "AGENTS.md").write_text(
            "# Codex\n\n"
            "<!-- BEGIN SHARED CORE (sha256:000000000000) -->\n"
            "old\n"
            "<!-- END SHARED CORE -->\n\n"
            "## Codex Notes\n",
            encoding="utf-8",
        )

    def test_write_and_check_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_repo(root)
            digest, stats = shared_core.write_root(root)
            self.assertEqual(len(digest), 12)
            self.assertIn("prompts/AGENTS.md", stats)
            self.assertIn("prompts/codex/AGENTS.md", stats)

            check_digest, errors = shared_core.check_root(root)
            self.assertEqual(check_digest, digest)
            self.assertEqual(errors, [])

            agents_text = (root / "prompts" / "AGENTS.md").read_text(encoding="utf-8")
            codex_text = (root / "prompts" / "codex" / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn(f"<!-- BEGIN SHARED CORE (sha256:{digest}) -->", agents_text)
            self.assertIn(f"<!-- BEGIN SHARED CORE (sha256:{digest}) -->", codex_text)

    def test_detects_drift_after_source_edit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_repo(root)
            shared_core.write_root(root)
            (root / "prompts" / "shared-core.md").write_text(
                "<!-- shared-core-covers: work.identify-task -->\n"
                "- **Rule one:** Changed text.\n",
                encoding="utf-8",
            )
            _, errors = shared_core.check_root(root)
            self.assertEqual(len(errors), 2)

    def test_custom_policy_dir_substitution(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_repo(root)
            shared_core.write_root(root, policy_dir="/opt/my-policy")
            rendered = (root / "prompts" / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("/opt/my-policy/policy/index.md", rendered)
            self.assertNotIn("~/.ai-behavior-policy", rendered)

    def test_rejects_crlf_and_missing_covers(self) -> None:
        with self.assertRaises(ValueError):
            shared_core.parse_shared_core("<!-- shared-core-covers: work.a -->\r\n- hi\r\n")
        with self.assertRaises(ValueError):
            shared_core.parse_shared_core("- missing header\n")

    def test_rejects_missing_slot(self) -> None:
        with self.assertRaises(ValueError):
            shared_core.render_agents_md("# No slot here\n", "core")


if __name__ == "__main__":
    unittest.main()
