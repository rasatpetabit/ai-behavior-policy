import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
INSTALL_SH = REPO_ROOT / "install.sh"


class InstallScriptE2ETests(unittest.TestCase):
    def _run(self, args: list[str], home: Path, extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
        env = os.environ.copy()
        env["HOME"] = str(home)
        env.pop("PI_CODING_AGENT_DIR", None)
        env.pop("CLAUDE_CONFIG_DIR", None)
        env.pop("CODEX_HOME", None)
        if extra_env:
            env.update(extra_env)
        return subprocess.run(
            ["bash", str(INSTALL_SH), *args],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def _clone_checkout(self, dest: Path) -> Path:
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy2(INSTALL_SH, dest / "install.sh")
        shutil.copytree(REPO_ROOT / "policy", dest / "policy")
        shutil.copytree(REPO_ROOT / "prompts", dest / "prompts")
        return dest

    def test_pi_install_check_idempotent_and_uninstall(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            checkout = self._clone_checkout(home / ".ai-behavior-policy")

            r_dry = self._run(["--dir", str(checkout), "--harness", "pi", "--dry-run"], home)
            self.assertEqual(r_dry.returncode, 0, r_dry.stderr)
            self.assertFalse((home / "AGENTS.md").exists())
            self.assertFalse((home / ".pi" / "agent" / "AGENTS.md").exists())

            r_inst = self._run(["--dir", str(checkout), "--harness", "pi"], home)
            self.assertEqual(r_inst.returncode, 0, r_inst.stderr)
            self.assertTrue((home / "AGENTS.md").is_file())
            self.assertTrue((home / ".pi" / "agent" / "APPEND_SYSTEM.md").is_symlink())
            self.assertEqual(
                os.readlink(home / ".pi" / "agent" / "APPEND_SYSTEM.md"),
                str(home / "AGENTS.md"),
            )
            self.assertTrue((home / ".pi" / "agent" / "AGENTS.md").is_file())

            r_chk = self._run(["--dir", str(checkout), "--harness", "pi", "--check"], home)
            self.assertEqual(r_chk.returncode, 0, r_chk.stderr)

            # Idempotent re-run reports unchanged.
            r_again = self._run(["--dir", str(checkout), "--harness", "pi"], home)
            self.assertEqual(r_again.returncode, 0, r_again.stderr)
            self.assertIn("unchanged:", r_again.stdout)

            # Uninstall removes managed files cleanly.
            r_un = self._run(["--dir", str(checkout), "--harness", "pi", "--uninstall"], home)
            self.assertEqual(r_un.returncode, 0, r_un.stderr)
            self.assertFalse((home / "AGENTS.md").exists())
            self.assertFalse((home / ".pi" / "agent" / "APPEND_SYSTEM.md").exists())
            self.assertFalse((home / ".pi" / "agent" / "AGENTS.md").exists())

    def test_claude_and_codex_embedded_and_pointer(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            checkout = self._clone_checkout(home / ".ai-behavior-policy")

            # Claude Code install: line 1 must be @~/AGENTS.md
            r_claude = self._run(["--dir", str(checkout), "--harness", "claude"], home)
            self.assertEqual(r_claude.returncode, 0, r_claude.stderr)
            claude_lines = (home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8").splitlines()
            self.assertEqual(claude_lines[0], "@~/AGENTS.md")
            r_chk_c = self._run(["--dir", str(checkout), "--harness", "claude", "--check"], home)
            self.assertEqual(r_chk_c.returncode, 0, r_chk_c.stderr)

            # Negative check: breaking line 1 must make --check fail.
            (home / ".claude" / "CLAUDE.md").write_text("# Broken\n", encoding="utf-8")
            r_chk_fail = self._run(["--dir", str(checkout), "--harness", "claude", "--check"], home)
            self.assertNotEqual(r_chk_fail.returncode, 0)

            # Codex embedded mode (default)
            r_codex = self._run(["--dir", str(checkout), "--harness", "codex"], home)
            self.assertEqual(r_codex.returncode, 0, r_codex.stderr)
            codex_text = (home / ".codex" / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("<!-- BEGIN SHARED CORE", codex_text)
            r_chk_x = self._run(["--dir", str(checkout), "--harness", "codex", "--check"], home)
            self.assertEqual(r_chk_x.returncode, 0, r_chk_x.stderr)

            # Codex pointer mode update (managed file updates without --backup)
            r_ptr = self._run(
                ["--dir", str(checkout), "--harness", "codex", "--codex-mode", "pointer"], home
            )
            self.assertEqual(r_ptr.returncode, 0, r_ptr.stderr)
            ptr_text = (home / ".codex" / "AGENTS.md").read_text(encoding="utf-8")
            self.assertNotIn("<!-- BEGIN SHARED CORE", ptr_text)
            r_chk_ptr = self._run(
                ["--dir", str(checkout), "--harness", "codex", "--codex-mode", "pointer", "--check"],
                home,
            )
            self.assertEqual(r_chk_ptr.returncode, 0, r_chk_ptr.stderr)

    def test_conflict_refuses_without_backup_and_backups_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            checkout = self._clone_checkout(home / ".ai-behavior-policy")

            # Pre-existing unmanaged file must cause atomic abort with zero writes.
            (home / "AGENTS.md").write_text("# My personal rules\n", encoding="utf-8")
            r_conflict = self._run(["--dir", str(checkout), "--harness", "pi"], home)
            self.assertNotEqual(r_conflict.returncode, 0)
            self.assertIn("conflict:", r_conflict.stderr)
            self.assertEqual((home / "AGENTS.md").read_text(encoding="utf-8"), "# My personal rules\n")
            self.assertFalse((home / ".pi" / "agent" / "AGENTS.md").exists())

            # With --backup, archives under <dir>/.backups/<ts>/ with zero *.bak sidecars beside original.
            r_backup = self._run(["--dir", str(checkout), "--harness", "pi", "--backup"], home)
            self.assertEqual(r_backup.returncode, 0, r_backup.stderr)
            self.assertEqual(list(home.glob("AGENTS.md*")), [home / "AGENTS.md"])
            backups = list((checkout / ".backups").glob("*/AGENTS.md"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(backups[0].read_text(encoding="utf-8"), "# My personal rules\n")

    def test_custom_dir_with_spaces_and_partial_uninstall(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            checkout = self._clone_checkout(home / "custom dir" / "my policy")

            r_all = self._run(["--dir", str(checkout), "--harness", "all"], home)
            self.assertEqual(r_all.returncode, 0, r_all.stderr)
            self.assertIn(str(checkout), (home / "AGENTS.md").read_text(encoding="utf-8"))

            r_chk = self._run(["--dir", str(checkout), "--harness", "all", "--check"], home)
            self.assertEqual(r_chk.returncode, 0, r_chk.stderr)

            # Uninstalling only pi keeps shared ~/AGENTS.md because claude & codex remain.
            r_un_pi = self._run(["--dir", str(checkout), "--harness", "pi", "--uninstall"], home)
            self.assertEqual(r_un_pi.returncode, 0, r_un_pi.stderr)
            self.assertTrue((home / "AGENTS.md").exists())
            self.assertFalse((home / ".pi" / "agent" / "AGENTS.md").exists())

            # Uninstalling remaining harnesses removes ~/AGENTS.md too.
            r_un_rest = self._run(["--dir", str(checkout), "--harness", "claude,codex", "--uninstall"], home)
            self.assertEqual(r_un_rest.returncode, 0, r_un_rest.stderr)
            self.assertFalse((home / "AGENTS.md").exists())

    def test_check_fails_on_policy_root_skew_or_stale_unmanaged_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            checkout_a = self._clone_checkout(home / ".ai-behavior-policy")
            checkout_b = self._clone_checkout(home / "other-checkout")

            # Install from checkout A.
            r_inst = self._run(["--dir", str(checkout_a), "--harness", "pi"], home)
            self.assertEqual(r_inst.returncode, 0, r_inst.stderr)

            # Checking against checkout B must FAIL (not pass vacuously with 0 matched refs).
            r_skew = self._run(["--dir", str(checkout_b), "--harness", "pi", "--check"], home)
            self.assertNotEqual(r_skew.returncode, 0)
            self.assertIn("check fail:", r_skew.stderr)

            # Stripping managed marker or modifying installed file must FAIL --check.
            (home / "AGENTS.md").write_text("# Tampered unmanaged file\n", encoding="utf-8")
            r_tamper = self._run(["--dir", str(checkout_a), "--harness", "pi", "--check"], home)
            self.assertNotEqual(r_tamper.returncode, 0)
            self.assertIn("check fail:", r_tamper.stderr)

    def test_locally_edited_managed_file_is_never_overwritten_or_deleted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            checkout = self._clone_checkout(home / ".ai-behavior-policy")

            r_inst = self._run(["--dir", str(checkout), "--harness", "claude"], home)
            self.assertEqual(r_inst.returncode, 0, r_inst.stderr)

            # User adds custom note while keeping the managed-by marker intact.
            claude_md = home / ".claude" / "CLAUDE.md"
            original = claude_md.read_text(encoding="utf-8")
            customized = original.replace(
                "<!-- managed-by:",
                "\n- My personal Claude note.\n\n<!-- managed-by:",
            )
            claude_md.write_text(customized, encoding="utf-8")

            # Re-install without --backup must abort and preserve user's edit.
            r_reinstall = self._run(["--dir", str(checkout), "--harness", "claude"], home)
            self.assertNotEqual(r_reinstall.returncode, 0)
            self.assertIn("local edits", r_reinstall.stderr)
            self.assertEqual(claude_md.read_text(encoding="utf-8"), customized)

            # --uninstall must NOT delete the locally customized file.
            r_un = self._run(["--dir", str(checkout), "--harness", "claude", "--uninstall"], home)
            self.assertEqual(r_un.returncode, 0, r_un.stderr)
            self.assertTrue(claude_md.exists())
            self.assertEqual(claude_md.read_text(encoding="utf-8"), customized)

            # Re-install WITH --backup archives the customized file safely before replacing.
            r_bak = self._run(["--dir", str(checkout), "--harness", "claude", "--backup"], home)
            self.assertEqual(r_bak.returncode, 0, r_bak.stderr)
            backups = list((checkout / ".backups").glob("*/.claude/CLAUDE.md"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(backups[0].read_text(encoding="utf-8"), customized)


if __name__ == "__main__":
    unittest.main()
