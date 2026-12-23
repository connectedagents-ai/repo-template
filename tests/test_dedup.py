import csv, subprocess
from pathlib import Path
from tests.helpers import OPS, TempDirTest

SCAN, MERGE = (OPS / "dedup" / n for n in ("dedup_scan.py", "dedup_merge.py"))


class PlanMixin:
    def plan(self, files):
        """Write files under tmp/home, run scan + merge, return the run dir."""
        home, run = self.tmp / "home", self.tmp / "run"
        for rel, body in files.items():
            (home / rel).parent.mkdir(parents=True, exist_ok=True)
            (home / rel).write_text(body)
        self.run_py(SCAN, "--surface", "mac-local", "--root", home, "--out", run)
        self.run_py(MERGE, "--in", run, "--prefer", "mac-local")
        return home, run

    def rows(self, run):
        with open(run / "duplicates.csv", newline="") as f:
            return list(csv.DictReader(f))


class DedupPipelineTest(PlanMixin, TempDirTest):

    def test_legal_paths_are_never_planned_for_archive(self):
        _, run = self.plan({"a/court-filing.pdf": "x" * 50, "b/court-filing copy.pdf": "x" * 50})
        self.assertNotIn("archive", {r["action"] for r in self.rows(run)})

    def scanned(self, files, *flags):
        home, run = self.tmp / "home", self.tmp / "run"
        for rel in files:
            (home / rel).parent.mkdir(parents=True, exist_ok=True)
            (home / rel).write_text("x" * 20)
        self.run_py(SCAN, "--surface", "s", "--root", home, "--out", run, *flags)
        with open(run / "inventory-s.csv", newline="") as f:
            return {str(Path(r["path"]).relative_to(home)) for r in csv.DictReader(f)}

    def test_ext_allowlist_keeps_only_listed_types(self):
        got = self.scanned(["a/ledger.PDF", "a/sheet.xlsx", "a/app.js", "a/.memo.pdf.icloud"], "--ext", "pdf", "--ext", ".xlsx")
        self.assertEqual(got, {"a/ledger.PDF", "a/sheet.xlsx", "a/.memo.pdf.icloud"})

    def test_skip_repos_skips_whole_repos_and_skip_dirs_always_apply(self):
        files = ["docs/a.pdf", "proj/.git/HEAD", "proj/src/main.py", "other/node_modules/pkg/index.js"]
        self.assertEqual(self.scanned(files, "--skip-repos"), {"docs/a.pdf"})
        self.assertIn("proj/src/main.py", self.scanned(files))

    def test_skip_repos_still_scans_a_folder_a_parent_repo_does_not_track(self):
        home, run = self.tmp / "home", self.tmp / "run"
        (home / "Desktop").mkdir(parents=True)
        (home / ".zshrc").write_text("x")
        (home / "Desktop/memo.pdf").write_text("x" * 20)
        git = ["git", "-C", str(home), "-c", "user.name=t", "-c", "user.email=t@t"]
        subprocess.run(git[:3] + ["init", "-q"], check=True)
        subprocess.run(git + ["add", ".zshrc"], check=True)
        subprocess.run(git + ["commit", "-qm", "dotfiles"], check=True)
        self.run_py(SCAN, "--surface", "s", "--root", home / "Desktop", "--out", run, "--skip-repos")
        with open(run / "inventory-s.csv", newline="") as f:
            self.assertEqual([Path(r["path"]).name for r in csv.DictReader(f)], ["memo.pdf"])

    def test_skip_repos_skips_a_root_that_is_inside_a_repo(self):
        repo, run = self.tmp / "repo", self.tmp / "run"
        (repo / ".git").mkdir(parents=True)
        (repo / "docs").mkdir()
        (repo / "docs/tracked.pdf").write_text("x" * 20)
        r = self.run_py(SCAN, "--surface", "s", "--root", repo / "docs", "--out", run, "--skip-repos")
        self.assertIn("inside a git repo", r.stderr)
        with open(run / "inventory-s.csv", newline="") as f:
            self.assertEqual(list(csv.DictReader(f)), [])

    def test_private_legal_pattern_adds_to_public_default(self):
        root, run = self.tmp / "sources", self.tmp / "run"
        root.mkdir()
        (root / "synthetic-marker.txt").write_text("fixture")
        (root / "court-record.txt").write_text("fixture")
        self.run_py(SCAN, "--surface", "test", "--root", root, "--out", run,
                    env={"DEDUP_LEGAL_PATTERN": "synthetic-marker"})
        with open(run / "inventory-test.csv", newline="") as f:
            self.assertEqual({row["legal"] for row in csv.DictReader(f)}, {"1"})

    def test_inventory_excludes_current_and_previous_reports(self):
        root = self.tmp / "ssd"
        output = root / "dedup-report.current"
        previous = root / "dedup-report.previous"
        output.mkdir(parents=True)
        previous.mkdir()
        (previous / "inventory-ssd.csv").write_text("previous report")
        (root / "source.txt").write_text("source file")
        self.run_py(SCAN, "--surface", "ssd", "--root", root, "--out", output)
        with open(output / "inventory-ssd.csv", newline="") as f:
            self.assertEqual([Path(row["path"]).name for row in csv.DictReader(f)], ["source.txt"])

    def test_report_preserves_originals(self):
        home, run = self.plan({"a/report.txt": "same" * 20, "b/report copy.txt": "same" * 20})
        self.assertEqual(len(self.rows(run)), 2)
        self.assertEqual((home / "a/report.txt").read_text(), "same" * 20)
        self.assertEqual((home / "b/report copy.txt").read_text(), "same" * 20)
        self.assertFalse((run / "restore.sh").exists())

    def test_the_clean_name_is_kept_and_numbered_copies_are_archived(self):
        _, run = self.plan({"deep/folder/Report.pdf": "x" * 50, "Report (1).pdf": "x" * 50,
                            "Report 2.pdf": "x" * 50, "Report-copy-3.pdf": "x" * 50})
        actions = {r["path"].rsplit("/", 1)[-1]: r["action"] for r in self.rows(run)}
        self.assertEqual(actions, {"Report.pdf": "keep", "Report (1).pdf": "archive",
                                   "Report 2.pdf": "archive", "Report-copy-3.pdf": "archive"})

    def test_numbered_copies_with_different_content_go_to_review_not_archive(self):
        _, run = self.plan({"Notes.txt": "first draft", "Notes (1).txt": "a later, different draft"})
        self.assertEqual(self.rows(run), [])
        with open(run / "near-duplicates.csv", newline="") as f:
            self.assertEqual(len(list(csv.DictReader(f))), 2)
