import tempfile
import unittest
from pathlib import Path

from lib import policy_ids


class PolicyIdsTests(unittest.TestCase):
    def _make_repo(self, root: Path) -> None:
        (root / "policy").mkdir(parents=True)
        (root / "prompts").mkdir(parents=True)
        (root / "policy" / "sample.md").write_text(
            "# Sample\n\n"
            "## First rule\n"
            "`[policy:work.first-rule]`\n\n"
            "See `[policy:work.first-rule]`.\n"
            "```markdown\n"
            "`[policy:work.fenced-ignored]`\n"
            "```\n",
            encoding="utf-8",
        )
        (root / "policy" / "retired-ids.tsv").write_text(
            "id\tretired_date\treplacement\treason\n"
            "work.old-rule\t2026-01-01\twork.first-rule\treplaced\n",
            encoding="utf-8",
        )
        (root / "prompts" / "shared-core.md").write_text(
            "<!-- shared-core-covers: work.first-rule -->\n"
            "- core\n",
            encoding="utf-8",
        )

    def test_valid_corpus_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_repo(root)
            decls, errors = policy_ids.check_root(root)
            self.assertEqual(errors, [])
            self.assertIn("work.first-rule", decls)
            self.assertNotIn("work.fenced-ignored", decls)

    def test_detects_unknown_reference(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_repo(root)
            (root / "DECISIONS.md").write_text(
                "## 2026-01-02 — Test (`dec:test`)\n"
                "- **Context:** Broken `[policy:work.does-not-exist]`.\n",
                encoding="utf-8",
            )
            _, errors = policy_ids.check_root(root)
            self.assertTrue(any("work.does-not-exist" in e for e in errors))

    def test_detects_duplicate_and_active_retired_collision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_repo(root)
            (root / "policy" / "dup.md").write_text(
                "## Dup\n`[policy:work.first-rule]`\n\n"
                "## Collide\n`[policy:work.old-rule]`\n",
                encoding="utf-8",
            )
            _, errors = policy_ids.check_root(root)
            self.assertTrue(any("duplicate active policy ID" in e for e in errors))
            self.assertTrue(any("both retired and active" in e for e in errors))

    def test_detects_unknown_shared_core_cover(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_repo(root)
            (root / "prompts" / "shared-core.md").write_text(
                "<!-- shared-core-covers: work.missing-id -->\n- core\n",
                encoding="utf-8",
            )
            _, errors = policy_ids.check_root(root)
            self.assertTrue(any("work.missing-id" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
