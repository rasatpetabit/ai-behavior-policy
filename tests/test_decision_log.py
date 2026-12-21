import tempfile
import unittest
from pathlib import Path

from lib import decision_log


class DecisionLogTests(unittest.TestCase):
    def _make_policy_root(self, root: Path) -> Path:
        policy_root = root / "policy-repo"
        (policy_root / "policy").mkdir(parents=True)
        (policy_root / "policy" / "sample.md").write_text(
            "## Rule\n`[policy:source.harness-first]`\n\n"
            "## Pref\n`[policy:auq.operator-preference-pending]`\n",
            encoding="utf-8",
        )
        (policy_root / "policy" / "operator-preferences.md").write_text(
            "# Operator preferences\n",
            encoding="utf-8",
        )
        return policy_root

    def test_add_check_list_and_dedupe(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            policy_root = self._make_policy_root(base)
            repo = base / "app"
            repo.mkdir()

            msg1 = decision_log.add_decision(
                repo,
                "Use SQLite WAL mode",
                "Need simple local concurrency",
                "Use SQLite WAL instead of a custom daemon",
                "Local disk only; revisit if multi-host needed",
                entry_date="2026-06-01",
                policy_refs=["source.harness-first"],
                policy_root=policy_root,
            )
            self.assertEqual(msg1, "recorded: dec:use-sqlite-wal-mode")

            msg2 = decision_log.add_decision(
                repo,
                "Use SQLite WAL mode",
                "Duplicate",
                "Duplicate",
                "Duplicate",
                entry_date="2026-06-01",
                policy_root=policy_root,
            )
            self.assertEqual(msg2, "already recorded: dec:use-sqlite-wal-mode")

            errors = decision_log.check_decisions_file(repo, policy_root=policy_root)
            self.assertEqual(errors, [])

    def test_rejects_unknown_policy_id_and_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            policy_root = self._make_policy_root(base)
            repo = base / "app"
            repo.mkdir()

            with self.assertRaises(ValueError):
                decision_log.add_decision(
                    repo,
                    "Bad ref",
                    "Cites [policy:work.nope]",
                    "D",
                    "R",
                    policy_root=policy_root,
                )

            real_file = base / "real.md"
            real_file.write_text("# Decisions\n", encoding="utf-8")
            (repo / "DECISIONS.md").symlink_to(real_file)
            with self.assertRaises(ValueError):
                decision_log.add_decision(
                    repo, "Symlink", "C", "D", "R", policy_root=policy_root
                )
            errors = decision_log.check_decisions_file(repo, policy_root=policy_root)
            self.assertTrue(any("symlink" in e for e in errors))

    def test_pending_preferences_sweep(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            policy_root = self._make_policy_root(base)
            ws = base / "workspace"
            repo = ws / "proj-a"
            repo.mkdir(parents=True)

            decision_log.add_decision(
                repo,
                "Prefer JSON output",
                "User delegated CLI output format",
                "Emit JSON by default",
                "Revisit if humans read output directly",
                entry_date="2026-06-02",
                policy_refs=["auq.operator-preference-pending"],
                policy_root=policy_root,
            )

            prefs = policy_root / "policy" / "operator-preferences.md"
            rows = decision_log.find_pending_preferences([ws], prefs_path=prefs)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][2], "dec:prefer-json-output")

            prefs.write_text("# Prefs\n- Adopted (`dec:prefer-json-output`).\n", encoding="utf-8")
            rows_after = decision_log.find_pending_preferences([ws], prefs_path=prefs)
            self.assertEqual(rows_after, [])


if __name__ == "__main__":
    unittest.main()
