import csv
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
