from pathlib import Path
import tempfile
import unittest

import ai_pow


def make_repo(root, commits):
    ai_pow.git(root, "init", "-q")
    ai_pow.git(root, "config", "user.name", "Test")
    ai_pow.git(root, "config", "user.email", "test@example.invalid")
    for name, lines in commits:
        (root / name).write_text("x\n" * lines)
        ai_pow.git(root, "add", name)
        ai_pow.git(root, "commit", "-qm", "add " + name)
    return root


class DashboardTests(unittest.TestCase):
    def test_git_progress_aggregates(self):
        with tempfile.TemporaryDirectory(prefix="aipow-dash-") as tmp:
            root = make_repo(Path(tmp), [("a.py", 10), ("b.py", 5)])
            progress = ai_pow.git_progress(root)
            self.assertEqual(progress["commits"], 2)
            self.assertEqual(progress["insertions"], 15)
            self.assertEqual(progress["deletions"], 0)
            self.assertEqual(progress["net"], 15)
            self.assertEqual(progress["churn"], 15)
            self.assertEqual(progress["rows"][-1]["cum_net"], 15)
            self.assertEqual(progress["active_days"], 1)
            self.assertTrue(progress["weeks"])
            self.assertEqual(progress["top_files"][0]["churn"], 10)

    def test_dashboard_marks_unrecorded_repo(self):
        with tempfile.TemporaryDirectory(prefix="aipow-dash-") as tmp:
            root = make_repo(Path(tmp), [("a.py", 3)])
            data = ai_pow.dashboard_data([root])
            self.assertEqual(data["kind"], "dashboard")
            (project,) = data["projects"]
            self.assertFalse(project["recorded"])
            self.assertIsNone(project["lifetime"])
            self.assertEqual(project["git"]["commits"], 1)

    def test_dashboard_html_writes_single_file(self):
        with tempfile.TemporaryDirectory(prefix="aipow-dash-") as tmp:
            root = make_repo(Path(tmp), [("a.py", 3)])
            out = Path(tmp) / "dash.html"
            ai_pow.dashboard_html([root], out)
            html = out.read_text(encoding="utf-8")
            self.assertIn("aipow-portfolio-v2", html)
            self.assertNotIn("a.py", html)  # Zero file path leakage into public HTML.


if __name__ == "__main__":
    unittest.main()
