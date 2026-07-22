#!/usr/bin/env python3

import re
import subprocess
import unittest
from html.parser import HTMLParser
from pathlib import Path

from add_zero_baseline_teaching import SKIP, content_files
from add_interactive_teaching import PAGES as INTERACTIVE_PAGES


ROOT = Path(__file__).resolve().parent


class VisibleTextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hidden_depth = 0
        self.text: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "code", "pre"}:
            self.hidden_depth += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style", "code", "pre"} and self.hidden_depth:
            self.hidden_depth -= 1

    def handle_data(self, data):
        if not self.hidden_depth and data.strip():
            self.text.append(data.strip())


class ZeroBaselineTeachingTest(unittest.TestCase):
    def test_every_content_markdown_has_child_friendly_contract(self):
        self.assertEqual(len(content_files()), 33)
        for path in content_files():
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path.name):
                self.assertIn("<!-- zero-baseline-teaching:start -->", text)
                self.assertIn("小学生先记这一句话", text)
                self.assertIn("先别看公式：把它想成生活里的事情", text)
                self.assertIn("用很小的数字先试一次", text)
                self.assertIn("公式翻译器：公式其实在说什么", text)
                self.assertIn("本知识点常见面试问题与答案", text)
                self.assertGreaterEqual(len(re.findall(r"^### 问题 \d+：", text, re.M)), 5)
                self.assertIn("事实边界", text)

    def test_every_html_has_background_and_term_help(self):
        pages = [p for p in ROOT.glob("*.html") if p.name != "controllers-site-final.html"]
        self.assertGreaterEqual(len(pages), 47)
        for path in pages:
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path.name):
                self.assertIn("universal-cn-ui-style", text)
                self.assertIn("universal-cn-ui-script", text)
                self.assertIn("controllersTheme", text)
                self.assertIn("浅色背景", text)
                self.assertIn("深色背景", text)
                self.assertIn("英文缩写说明", text)

    def test_interactive_pages_have_formula_and_interview_guides(self):
        for name in INTERACTIVE_PAGES:
            text = (ROOT / name).read_text(encoding="utf-8")
            with self.subTest(path=name):
                self.assertIn("📘 本页怎么学", text)
                self.assertIn("生活类比", text)
                self.assertIn("公式怎样一字一句读", text)
                self.assertIn("面试可能会怎样问", text)
                self.assertIn("结果不对时怎样排查", text)
                self.assertIn("动手前先猜一次", text)
                self.assertIn("图上应该先看哪里", text)
                self.assertIn("离开本页前自测", text)
                self.assertIn("left:12px;right:auto", text)
                self.assertNotRegex(text, r'<details class="cn-learning"[^>]*\sopen')

    def test_universal_tools_are_in_the_left_layout(self):
        text = (ROOT / "pid_explorer.html").read_text(encoding="utf-8")
        self.assertIn("#universal-cn-toolbar{position:static", text)
        self.assertIn("sidebar.prepend(toolbar)", text)
        self.assertNotIn("#universal-cn-toolbar{position:fixed", text)
        self.assertIn(".cn-learning{position:fixed", text)

    def test_universal_ui_script_has_valid_javascript_syntax(self):
        text = (ROOT / "pid_explorer.html").read_text(encoding="utf-8")
        match = re.search(r'<script id="universal-cn-ui-script">(.*?)</script>', text, re.S)
        self.assertIsNotNone(match)
        script = "new Function(" + repr(match.group(1)) + ");"
        result = subprocess.run(
            ["node", "-e", script],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_common_visible_interface_words_are_chinese(self):
        banned = {
            "Disturbance",
            "Observer",
            "Pole Placement",
            "Sensor Bandwidth",
            "System Identification",
            "Black-Box Modeling",
            "Zero Effect",
            "2nd-Order Systems",
            "Brushed DC Motor",
            "Position Control",
            "Step Response",
            "Parameters",
            "Settings",
            "Presets",
            "Balanced",
            "Aggressive",
            "Reset",
        }
        for name in INTERACTIVE_PAGES:
            parser = VisibleTextParser()
            parser.feed((ROOT / name).read_text(encoding="utf-8"))
            visible = set(parser.text)
            with self.subTest(path=name):
                self.assertFalse(banned & visible, sorted(banned & visible))

    def test_visible_interface_has_no_unexplained_english_prose(self):
        allowed = {
            "PID", "PI", "PD", "LQR", "LQI", "MPC", "QP", "ADRC", "ESO",
            "CARE", "DARE", "ODE", "LHP", "RHP", "RK", "ARX", "RMSE", "PRBS",
            "ISE", "SISO", "TF", "CL", "OL", "SS", "BW", "PM", "Kt", "Kb",
            "Vmax", "Kp", "Ki", "Kd", "Amp", "Ref", "LEAD", "LAG", "Riccati",
            "Evans",
        }
        for name in INTERACTIVE_PAGES:
            parser = VisibleTextParser()
            parser.feed((ROOT / name).read_text(encoding="utf-8"))
            unexplained = []
            for text in parser.text:
                words = re.findall(r"[A-Za-z]{3,}", text)
                if any(word not in allowed for word in words):
                    unexplained.append(text)
            with self.subTest(path=name):
                self.assertFalse(unexplained, unexplained[:10])


if __name__ == "__main__":
    unittest.main()
