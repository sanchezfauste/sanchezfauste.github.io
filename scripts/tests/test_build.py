"""The checks of scripts/build.py."""

import importlib.util
import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "build.py"
SPEC = importlib.util.spec_from_file_location("build", PATH)
site = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(site)


class Links(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.found, self.ids = [], set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == "id":
                self.ids.add(value)
            elif name in ("href", "src"):
                self.found.append(value)


class Built(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.out = Path(folder.name) / "site"
        site.build(cls.out)
        cls.pages = {path: path.read_text("utf-8") for path in cls.out.rglob("*.html")}

    def test_there_is_a_page_for_each_language(self):
        for lang in site.load():
            self.assertIn(f'<html lang="{lang}">', self.pages[self.out / site.folder(lang) / "index.html"])

    def test_nothing_is_left_to_fill_in(self):
        for path, page in self.pages.items():
            self.assertNotIn("{{", page, path)

    def test_the_links_inside_the_site_lead_somewhere(self):
        projects = tuple(f"/{path}/" for _, path, _, _ in site.PROJECTS)
        for path, page in self.pages.items():
            links = Links(page)
            for link in links.found:
                if link.startswith(("https://", *projects)):
                    continue
                target, _, anchor = link.partition("#")
                target = target.split("?")[0]
                place = self.out / target[1:] if target.startswith("/") else path.parent / target
                if place.is_dir():
                    place = place / "index.html"
                if target:
                    self.assertTrue(place.is_file(), f"{path}: {link}")
                if anchor:
                    self.assertIn(anchor, links.ids, f"{path}: {link}")

    def test_a_translation_says_that_it_is_one(self):
        for path, page in self.pages.items():
            if path.name == "index.html":
                self.assertEqual('class="ai-notice"' in page, path.parent != self.out, path)

    def test_a_project_without_the_language_opens_in_english(self):
        german = self.pages[self.out / "de/index.html"]
        self.assertIn('href="/fauste-player/de/"', german)
        self.assertIn('href="/fauste-live/"', german)
        self.assertNotIn("/fauste-live/de/", german)

    def test_nothing_comes_from_another_site(self):
        for path, page in self.pages.items():
            self.assertEqual(re.findall(r'src="(?:https?:)?//[^"]*"', page), [], path)

    def test_a_folder_with_something_is_not_replaced(self):
        with self.assertRaises(site.SiteError):
            site.build(self.out)


if __name__ == "__main__":
    unittest.main()
