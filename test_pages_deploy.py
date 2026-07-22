#!/usr/bin/env python3

import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
WORKFLOW = ROOT / ".github/workflows/deploy-pages.yml"


class GitHubPagesDeployTest(unittest.TestCase):
    def test_workflow_has_safe_pages_contract(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        for expected in (
            "workflow_dispatch:",
            "branches: [main]",
            "contents: read",
            "pages: write",
            "id-token: write",
            "actions/configure-pages@v5",
            "actions/upload-pages-artifact@v3",
            "actions/deploy-pages@v4",
            "python3 generate_podcast_html.py",
            "python3 add_zero_baseline_teaching.py",
            "python3 localize_interactive_strings.py",
            "python3 add_interactive_teaching.py",
            "python3 upgrade_html_ui.py",
            "python3 diagram_check.py *.md",
            "node test_lqr.js",
            "python3 -m unittest -v test_teaching_pages.py test_site_bundle.py test_pages_deploy.py",
            "python3 build_site_bundle.py --output _site/index.html",
        ):
            self.assertIn(expected, text)
        self.assertNotIn("MINIO", text.upper())
        self.assertNotIn("secrets.", text)

    def test_pages_bundle_builds_as_root_index(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "index.html"
            result = subprocess.run(
                ["python3", str(ROOT / "build_site_bundle.py"), "--output", str(output)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertGreater(output.stat().st_size, 1_000_000)
            html = output.read_text(encoding="utf-8")
            self.assertIn("控制器学习站：从 PID 到 QP-MPC", html)
            self.assertIn('"lqr_explorer.html"', html)
            self.assertIn('"servo_qp_mpc.html"', html)

    def test_readmes_publish_stable_pages_url(self):
        url = "https://l2ktech.github.io/Controllers-from-PID-to-QP_MPC/"
        self.assertIn(url, (ROOT / "README_cn.md").read_text(encoding="utf-8"))
        self.assertIn(url, (ROOT / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
