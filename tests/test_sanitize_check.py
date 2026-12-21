import tempfile
import unittest
from pathlib import Path

from lib import sanitize_check


class SanitizeCheckTests(unittest.TestCase):
    def test_catches_generic_leaks_and_allows_placeholders(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "clean.md").write_text(
                "Contact user@example.com or 12345+dev@users.noreply.github.com.\n"
                "Default install path: ~/.ai-behavior-policy/policy/index.md\n",
                encoding="utf-8",
            )
            self.assertEqual(sanitize_check.scan_root(root, skip_self=False), [])

            # Construct synthetic leak patterns dynamically so raw markers aren't literals.
            fake_ip = ".".join(["192", "168", "50", "10"])
            fake_home = "/" + "home" + "/alice/secret.txt"
            fake_home_bare = "/" + "home" + "/bob"
            fake_users_bare = "/" + "Users" + "/carol"
            fake_sftp = "sftp://host" + "/" + "home" + "/dave/file"
            fake_srv = "/" + "srv" + "/internal-app/config.yaml"
            fake_tok = "ghp_" + "A" * 24
            fake_mail = "alice@" + "corp-internal.io"

            (root / "leaky.md").write_text(
                f"host={fake_ip}\n"
                f"path={fake_home}\n"
                f'HOME_DIR="{fake_home_bare}"\n'
                f"inline=`{fake_users_bare}`\n"
                f"url={fake_sftp}\n"
                f"root={fake_srv}\n"
                f"token={fake_tok}\n"
                f"email={fake_mail}\n",
                encoding="utf-8",
            )
            findings = sanitize_check.scan_root(root, skip_self=False)
            joined = "\n".join(findings)
            self.assertIn("private-ipv4", joined)
            self.assertEqual(joined.count("hardcoded-home-path"), 4)
            self.assertIn("internal-srv-path", joined)
            self.assertIn("credential-token", joined)
            self.assertIn("[REDACTED]", joined)
            self.assertNotIn(fake_tok, joined)
            self.assertIn("email-address", joined)

    def test_custom_deny_file_still_scans_self_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            (repo / "lib").mkdir(parents=True)
            (repo / "lib" / "sanitize_check.py").write_text(
                "# accidentally contains ForbiddenProjectName\n",
                encoding="utf-8",
            )
            deny = base / "deny.txt"
            deny.write_text("# local private deny list\nForbiddenProjectName\n", encoding="utf-8")
            extra = sanitize_check.load_deny_patterns(deny)
            # Even with default skip_self=True, --deny-file MUST still scan lib/sanitize_check.py!
            findings = sanitize_check.scan_root(repo, extra_patterns=extra, skip_self=True)
            self.assertEqual(len(findings), 1)
            self.assertIn("lib/sanitize_check.py:1", findings[0])
            self.assertIn("ForbiddenProjectName", findings[0])


if __name__ == "__main__":
    unittest.main()
