import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

DOCS = Path(__file__).resolve().parents[1] / "docs"
PAGES = {"es": "/", "en": "/en/", "pt-BR": "/pt/"}


class Page(HTMLParser):
    def __init__(self, url):
        super().__init__()
        self.tags = []
        self.feed((DOCS / url.lstrip("/") / "index.html").read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def attributes(self, tag):
        return [attrs for name, attrs in self.tags if name == tag]


class LanguagesTest(unittest.TestCase):
    def test_language_navigation(self):
        for language, url in PAGES.items():
            with self.subTest(language=language):
                page = Page(url)
                self.assertEqual(page.attributes("html")[0]["lang"], language)
                links = [a for a in page.attributes("a") if "hreflang" in a]
                self.assertEqual(
                    {a["hreflang"]: urljoin(url, a["href"]) for a in links}, PAGES
                )
                self.assertEqual([a["hreflang"] for a in links if
                                  a.get("aria-current") == "page"], [language])

    def test_language_selector_is_a_main_content_control(self):
        for language, url in PAGES.items():
            with self.subTest(language=language):
                page = Page(url)
                selectors = [attrs for tag, attrs in page.tags
                             if tag == "nav" and attrs.get("class") == "language-nav"]
                self.assertEqual(len(selectors), 1)
                main_position = next(i for i, (tag, attrs) in enumerate(page.tags)
                                     if tag == "main" and attrs.get("id") == "contenido")
                selector_position = next(i for i, (tag, attrs) in enumerate(page.tags)
                                         if tag == "nav" and attrs.get("class") == "language-nav")
                self.assertGreater(selector_position, main_position)

    def test_current_training_statement_is_consistent_in_every_locale(self):
        statements = {
            "/": "Actualmente me encuentro en formación continua en orquestación de agentes para el desarrollo de software y automatización de procesos con n8n.",
            "/en/": "I am currently pursuing continuing education in agent orchestration for software development and process automation with n8n.",
            "/pt/": "Atualmente, estou em formação contínua em orquestração de agentes para desenvolvimento de software e automação de processos com n8n.",
        }
        for url, statement in statements.items():
            with self.subTest(url=url):
                self.assertIn(statement, (DOCS / url.lstrip("/") / "index.html").read_text(encoding="utf-8"))

    def test_existing_cv_dates_sections_and_assets(self):
        dates = ["2022-06", "2026-11", "2021-10", "2022-05", "2019-01",
                 "2021-09", "2014-09", "2019-01", "2015"]
        for language, url in PAGES.items():
            with self.subTest(language=language):
                page = Page(url)
                self.assertEqual([a["datetime"] for a in page.attributes("time")], dates)
                ids = {a["id"] for _, a in page.tags if "id" in a}
                for fragment in ("contenido", "experiencia", "perfil", "habilidades", "formacion"):
                    self.assertIn(fragment, ids)
                    self.assertIn("#" + fragment, [a["href"] for a in page.attributes("a")])
                for tag, attr, name in (("link", "href", "cv.css"),
                                        ("img", "src", "profile-photo-public.jpg"),
                                        ("script", "src", "cv.js")):
                    asset = "/assets/" + name
                    self.assertIn(asset, [urljoin(url, a[attr]) for a in page.attributes(tag) if attr in a])
                    self.assertTrue((DOCS / asset.lstrip("/")).is_file())
