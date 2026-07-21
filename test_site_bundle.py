#!/usr/bin/env python3

import re
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent


class ControllerSiteBundleTest(unittest.TestCase):
    def test_theme_contract_and_self_contained_bundle(self):
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        pid = (ROOT / "pid_explorer.html").read_text(encoding="utf-8")

        for html in (index, pid):
            self.assertIn('data-theme="day"', html)
            self.assertIn("controllersTheme", html)
            self.assertIn("notionnext-theme", html)

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "controllers-site.html"
            result = subprocess.run(
                [
                    "python3",
                    str(ROOT / "build_site_bundle.py"),
                    "--output",
                    str(output),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            bundled = output.read_text(encoding="utf-8")

        self.assertIn('"index.html"', bundled)
        self.assertIn('"pid_explorer.html"', bundled)
        self.assertIn('"servo_qp_mpc.html"', bundled)
        expected_pages = len(list(ROOT.glob("*.html")))
        self.assertEqual(len(re.findall(r'"[^"\\]+\.html":', bundled)), expected_pages)
        self.assertNotRegex(bundled, r'<(?:script|img|video|source)[^>]+(?:src|href)="(?!https?://|data:)')


if __name__ == "__main__":
    unittest.main()
