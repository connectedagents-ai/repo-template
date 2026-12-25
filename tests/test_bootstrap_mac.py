import shutil, stat, subprocess
from tests.helpers import OPS, TempDirTest

SCRIPT = OPS / "cowork/bootstrap_mac.sh"
READY = ["git", "gh", "node", "python3", "claude", "brew", "op"]  # pnpm, uv, jq, rclone left missing


class BootstrapMacTest(TempDirTest):
    def setUp(self):
        super().setUp()
        self.bin, self.home = self.tmp / "bin", self.tmp / "home"
        self.bin.mkdir()
        self.home.mkdir()
        for name in ("bash", "cmp", "cp", "date", "dirname", "hostname", "mkdir", "tee"):
            (self.bin / name).symlink_to(shutil.which(name))
        for name in READY:
            body = '#!/bin/bash\necho "$0 $@" >> "$HOME/calls.log"\n'
            if name == "gh":
                body += '[ "$1 $2" = "auth status" ] && exit 1\n'
            p = self.bin / name
            p.write_text(body + "exit 0\n")
            p.chmod(p.stat().st_mode | stat.S_IEXEC)

    def run_script(self, *args, check=True):
        env = {"HOME": str(self.home), "PATH": str(self.bin), "SSD": str(self.tmp / "no-ssd")}
        return subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True, env=env, check=check)

    def test_preview_lists_missing_and_owner_steps_and_changes_nothing(self):
        out = self.run_script().stdout
        self.assertIn("READY     git", out)
        self.assertIn("MISSING   pnpm  (fix: brew install pnpm)", out)
        self.assertIn("NEEDS YOU gh login", out)
        self.assertIn("NEEDS YOU plug in the SSD", out)
        self.assertIn("Preview only: nothing changed", out)
        self.assertFalse((self.home / ".claude/CLAUDE.md").exists())
        self.assertNotIn("brew install", (self.home / "calls.log").read_text())

    def test_apply_installs_missing_and_rules_keeping_a_backup(self):
        (self.home / ".claude").mkdir()
        (self.home / ".claude/CLAUDE.md").write_text("old rules\n")
        out = self.run_script("--apply").stdout
        calls = (self.home / "calls.log").read_text()
        self.assertIn("brew install pnpm", calls)
        self.assertIn("brew install uv", calls)
        self.assertIn("INSTALLED", out)
        self.assertIn("Global instructions", (self.home / ".claude/CLAUDE.md").read_text())
        backups = list((self.home / ".claude").glob("CLAUDE.md.bak-*"))
        self.assertEqual([b.read_text() for b in backups], ["old rules\n"])
        codex = (self.home / ".codex/AGENTS.md").read_text()
        self.assertIn("Repository instructions", codex)
        self.assertNotIn("LEGAL MATTERS", codex)
        self.assertEqual(codex, (self.home / ".gemini/GEMINI.md").read_text())

    def test_apply_reports_package_failure_and_still_installs_rules(self):
        (self.bin / "brew").write_text('#!/bin/bash\n[ "$2" != pnpm ]\n')
        result = self.run_script("--apply", check=False)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("FAILED    pnpm", result.stdout)
        self.assertIn("Apply incomplete", result.stdout)
        self.assertTrue((self.home / ".gemini/GEMINI.md").is_file())

    def test_apply_reports_when_missing_packages_cannot_be_installed_without_brew(self):
        (self.bin / "brew").unlink()
        result = self.run_script("--apply", check=False)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("NEEDS YOU brew", result.stdout)
        self.assertIn("Apply incomplete", result.stdout)
        self.assertTrue((self.home / ".gemini/GEMINI.md").is_file())

    def test_apply_reports_rule_copy_failure_and_still_installs_other_rules(self):
        cp = self.bin / "cp"
        cp.unlink()
        cp.write_text('#!/bin/bash\n[ "$2" = "$HOME/.codex/AGENTS.md" ] && exit 1\nexec /bin/cp "$@"\n')
        cp.chmod(0o755)
        result = self.run_script("--apply", check=False)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn(f"FAILED    {self.home / '.codex/AGENTS.md'}", result.stdout)
        self.assertIn("Apply incomplete", result.stdout)
        self.assertTrue((self.home / ".gemini/GEMINI.md").is_file())
