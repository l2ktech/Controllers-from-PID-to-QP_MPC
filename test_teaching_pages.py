import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent


class TeachingPagesTest(unittest.TestCase):
    def test_every_standalone_page_is_marked_for_chinese_teaching(self):
        pages = list(ROOT.glob("*.html"))
        self.assertEqual(len(pages), 47)
        for page in pages:
            source = page.read_text(encoding="utf-8")
            self.assertIn('data-controller-teaching="1"', source, page.name)
            self.assertIn('learningGuide', source, page.name)
            self.assertIn('lang="zh-CN"', source, page.name)


if __name__ == "__main__":
    unittest.main()
