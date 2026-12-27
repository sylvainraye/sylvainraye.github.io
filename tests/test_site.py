#!/usr/bin/env python3
"""Checks the built site (_site): translations, SEO tags and local files.

Usage: make test
"""
import json
import os
import re
import shutil
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(os.environ.get("SITE_DIR", Path(__file__).resolve().parent.parent / "_site"))
BASE = "https://sylvainraye.ch"
PAGES = {"en": "/", "de": "/de/", "fr": "/fr/"}
ALTERNATES = {**{lang: BASE + path for lang, path in PAGES.items()}, "x-default": BASE + "/"}


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.tags, self.text, self.json_ld, self._in = [], [], [], None
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag in ("script", "style", "title"):
            self._in = "json" if attrs.get("type") == "application/ld+json" else tag

    def handle_endtag(self, tag):
        if tag in ("script", "style", "title"):
            self._in = None

    def handle_data(self, data):
        if self._in == "json":
            self.json_ld.append(data)
        elif self._in is None and data.strip():
            self.text.append(data.strip())

    def all(self, tag, **match):
        return [a for t, a in self.tags if t == tag and all(a.get(k) == v for k, v in match.items())]


def load(lang):
    return (SITE / PAGES[lang].strip("/") / "index.html").read_text(encoding="utf-8")


class SiteTest(unittest.TestCase):
    def setUp(self):
        self.html = {lang: load(lang) for lang in PAGES}
        self.pages = {lang: Page(source) for lang, source in self.html.items()}

    def test_language_and_head_tags(self):
        titles, descriptions = set(), set()
        for lang, page in self.pages.items():
            with self.subTest(lang=lang):
                self.assertTrue(page.all("html")[0]["lang"].startswith(lang))
                self.assertEqual(page.all("link", rel="canonical")[0]["href"], ALTERNATES[lang])
                links = {a["hreflang"]: a["href"] for a in page.all("link", rel="alternate")}
                self.assertEqual(links, ALTERNATES)
                description = page.all("meta", name="description")[0]["content"]
                self.assertTrue(70 <= len(description) <= 165, len(description))
                descriptions.add(description)
                titles.add(re.search("<title>(.+?)</title>", self.html[lang])[1])
                self.assertEqual(len(page.all("h1")), 1)
                self.assertEqual(page.all("meta", property="og:url")[0]["content"], ALTERNATES[lang])
        self.assertEqual((len(titles), len(descriptions)), (3, 3))

    def test_structured_data(self):
        for lang, page in self.pages.items():
            with self.subTest(lang=lang):
                graph = json.loads(page.json_ld[0])["@graph"]
                self.assertEqual([n["@type"] for n in graph], ["WebSite", "ProfilePage", "Person"])
                person = graph[2]
                self.assertEqual(person["knowsLanguage"], ["en", "de", "fr"])
                self.assertTrue(person["makesOffer"]["itemOffered"]["name"])
                self.assertEqual([a["name"] for a in person["makesOffer"]["areaServed"]], ["Switzerland", "Europe"])

    def test_translations_are_complete(self):
        tags = {lang: [t for t, _ in page.tags] for lang, page in self.pages.items()}
        structure = {lang: names[names.index("body"):] for lang, names in tags.items()}
        for lang in ("de", "fr"):
            with self.subTest(lang=lang):
                self.assertEqual(structure[lang], structure["en"], "markup differs from English")
                self.assertEqual(len(self.pages[lang].text), len(self.pages["en"].text), "empty translation")
                # Whole sentences must not be left in English
                same = {s for s in self.pages[lang].text if len(s) > 45} & set(self.pages["en"].text)
                same = {s for s in same if not s.startswith(("École", "Magento 2 Backend"))}
                self.assertEqual(same, set())
        for source in self.html.values():
            self.assertNotIn("{{", source)

    def test_local_files_and_anchors_exist(self):
        for lang, page in self.pages.items():
            ids = {a["id"] for _, a in page.tags if "id" in a}
            for _, attrs in page.tags:
                if attrs.get("name") == "theme-color":
                    continue
                for url in filter(None, (attrs.get("href"), attrs.get("src"), attrs.get("content"))):
                    url = url.replace(BASE, "", 1)
                    if url.startswith("#"):
                        self.assertIn(url[1:], ids, lang)
                    elif url.startswith("/"):
                        path = SITE / url.lstrip("/")
                        self.assertTrue((path / "index.html").exists() if url.endswith("/") else path.is_file(), url)

    def test_language_detection_only_on_entry_page(self):
        self.assertIn("navigator.languages", self.html["en"])
        for lang in ("de", "fr"):
            self.assertNotIn("navigator.languages", self.html[lang])

    @unittest.skipUnless(shutil.which("node"), "node is required")
    def test_language_detection(self):
        script = re.search(r"<script>(.*?navigator\.languages.*?)</script>", self.html["en"], re.S)[1]
        stay = None
        cases = [  # browser languages, saved choice, referrer, expected redirect
            (["fr-CH", "de"], None, "", "/fr/?a=1#work"),
            (["de-CH"], None, "https://www.google.com/", "/de/?a=1#work"),
            (["en-US", "en"], None, "", stay),
            (["it-IT", "fr"], None, "", "/fr/?a=1#work"),
            (["it-IT"], None, "", "/de/?a=1#work"),
            (["fr"], "en", "", stay),
            (["en"], "de", "", "/de/?a=1#work"),
            (["fr"], "xx", "", "/fr/?a=1#work"),
            (["fr"], None, BASE + "/fr/", stay),
            ([], None, "", stay),
        ]
        for languages, saved, referrer, expected in cases:
            with self.subTest(languages=languages, saved=saved, referrer=referrer):
                context = {"languages": languages, "saved": saved, "referrer": referrer}
                run = subprocess.run(["node", "-e", f"""
                    const c = {json.dumps(context)}; let to = null;
                    new Function('navigator', 'document', 'location', 'localStorage', {json.dumps(script)})(
                      {{ languages: c.languages, language: c.languages[0] }}, {{ referrer: c.referrer }},
                      {{ origin: '{BASE}', search: '?a=1', hash: '#work', replace: (u) => {{ to = u; }} }},
                      {{ getItem: () => c.saved }});
                    console.log(JSON.stringify(to));"""], capture_output=True, text=True, check=True)
                self.assertEqual(json.loads(run.stdout), expected)

    def test_accent_colours_are_readable(self):
        css = (SITE / "css/styles.css").read_text(encoding="utf-8")
        colour = dict(re.findall(r"--([\w-]+):\s*(#[0-9a-fA-F]{6})\s*;", css))

        def luminance(value):
            channels = [int(value[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
            return 0.2126 * r + 0.7152 * g + 0.0722 * b

        pairs = [("white", "green"), ("green", "paper"), ("green", "paper-deep"),
                 ("green-deep", "paper-deep"), ("green-light", "navy"), ("green-light", "navy-2")]
        for pair in pairs:
            with self.subTest(pair=pair):
                low, high = sorted(luminance(colour[name]) for name in pair)
                self.assertGreaterEqual((high + 0.05) / (low + 0.05), 4.5)  # WCAG AA

    def test_sitemap_and_robots(self):
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        root = ET.parse(SITE / "sitemap.xml").getroot()
        self.assertEqual([e.text for e in root.findall("s:url/s:loc", ns)], [BASE + p for p in PAGES.values()])
        self.assertIn(f"Sitemap: {BASE}/sitemap.xml", (SITE / "robots.txt").read_text())

    def test_internal_files_are_not_published(self):
        for name in ("README.md", "makefile", "AGENTS.md", "CLAUDE.md", "tests"):
            self.assertFalse((SITE / name).exists(), name)


if __name__ == "__main__":
    if not SITE.is_dir():
        sys.exit(f"{SITE} is missing: run 'make test'")
    unittest.main()
