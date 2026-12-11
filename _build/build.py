#!/usr/bin/env python3
"""Builds the static pages from _content/<lang>.html.

Each content file holds every page for one language, separated by marker lines:

    <!-- page: privacy | title: Privacy Policy | description: ... -->

English is written to the site root (privacy.html), the other languages to a folder of
their own (tr/privacy.html). URLs therefore never change when a language is added.

Run from anywhere:  python3 _build/build.py
"""

from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "_content"
BASE_URL = "https://lorem-software.github.io/moondoodle-legal/"
LANGS = ["en", "tr", "es", "de"]
PAGES = ["index", "privacy", "terms", "support", "account-deletion"]
UPDATED_ISO = "2026-11-26"
# Pages changed since then carry their own date.
UPDATED_ISO_BY_PAGE = {"privacy": "2026-12-11", "terms": "2026-12-11"}

UI = {
    "en": {
        "name": "English",
        "skip": "Skip to content",
        "nav": {"privacy": "Privacy", "terms": "Terms", "support": "Support", "account-deletion": "Delete account"},
        "pages_label": "Pages",
        "langs_label": "Language",
        "footer": "Moondoodle is made by Lorem Software.",
        "not_found_title": "Page not found",
        "not_found_body": "This page doesn't exist. Try the home page instead.",
        "home": "Home",
    },
    "tr": {
        "name": "Türkçe",
        "skip": "İçeriğe geç",
        "nav": {"privacy": "Gizlilik", "terms": "Koşullar", "support": "Destek", "account-deletion": "Hesabı sil"},
        "pages_label": "Sayfalar",
        "langs_label": "Dil",
        "footer": "Moondoodle, Lorem Software tarafından geliştirilir.",
        "not_found_title": "Sayfa bulunamadı",
        "not_found_body": "Bu sayfa yok. Ana sayfaya dönebilirsiniz.",
        "home": "Ana sayfa",
    },
    "es": {
        "name": "Español",
        "skip": "Ir al contenido",
        "nav": {"privacy": "Privacidad", "terms": "Términos", "support": "Ayuda", "account-deletion": "Eliminar cuenta"},
        "pages_label": "Páginas",
        "langs_label": "Idioma",
        "footer": "Moondoodle es una app de Lorem Software.",
        "not_found_title": "Página no encontrada",
        "not_found_body": "Esta página no existe. Vuelve a la página de inicio.",
        "home": "Inicio",
    },
    "de": {
        "name": "Deutsch",
        "skip": "Zum Inhalt",
        "nav": {"privacy": "Datenschutz", "terms": "Nutzungsbedingungen", "support": "Hilfe", "account-deletion": "Konto löschen"},
        "pages_label": "Seiten",
        "langs_label": "Sprache",
        "footer": "Moondoodle wird von Lorem Software entwickelt.",
        "not_found_title": "Seite nicht gefunden",
        "not_found_body": "Diese Seite gibt es nicht. Zur Startseite.",
        "home": "Startseite",
    },
}

MOON = (
    '<svg class="moon" viewBox="0 0 32 32" aria-hidden="true" focusable="false">'
    '<path d="M21.5 4.2A12 12 0 1 0 27.8 21 10 10 0 0 1 21.5 4.2Z" fill="currentColor"/>'
    "</svg>"
)

MARKER = re.compile(r"^<!-- (?P<meta>page: .+?) -->\s*$", re.M)


def parse(lang: str) -> dict[str, dict[str, str]]:
    text = (CONTENT / f"{lang}.html").read_text(encoding="utf-8")
    parts = MARKER.split(text)
    pages: dict[str, dict[str, str]] = {}
    # parts = [preamble, meta1, body1, meta2, body2, ...]
    for meta, body in zip(parts[1::2], parts[2::2]):
        fields = dict(
            (key.strip(), value.strip())
            for key, value in (item.split(":", 1) for item in meta.split(" | "))
        )
        pages[fields["page"]] = {"title": fields["title"], "description": fields["description"], "body": body.strip()}
    missing = set(PAGES) - set(pages)
    if missing:
        raise SystemExit(f"{lang}: missing pages {sorted(missing)}")
    return pages


def path_for(lang: str, page: str) -> str:
    """Site-relative path, e.g. 'privacy.html' or 'tr/privacy.html'."""
    file = f"{page}.html"
    return file if lang == "en" else f"{lang}/{file}"


def rel(from_lang: str, target: str) -> str:
    """Relative link from a page in from_lang's folder to a site-relative path."""
    return target if from_lang == "en" else f"../{target}"


def render(lang: str, page: str, content: dict[str, str]) -> str:
    ui = UI[lang]
    title = content["title"] if page == "index" else f'{content["title"]} · Moondoodle'
    alternates = "\n".join(
        f'  <link rel="alternate" hreflang="{other}" href="{BASE_URL}{path_for(other, page)}">' for other in LANGS
    )
    alternates += f'\n  <link rel="alternate" hreflang="x-default" href="{BASE_URL}{path_for("en", page)}">'

    lang_links = []
    for other in LANGS:
        current = ' aria-current="true"' if other == lang else ""
        lang_links.append(
            f'<a href="{rel(lang, path_for(other, page))}" hreflang="{other}" lang="{other}"{current}>{other.upper()}</a>'
        )

    nav_links = []
    for target in ["privacy", "terms", "support", "account-deletion"]:
        current = ' aria-current="page"' if target == page else ""
        nav_links.append(f'<a href="{rel(lang, path_for(lang, target))}"{current}>{ui["nav"][target]}</a>')

    body = content["body"].replace("{{updated}}", f'<time datetime="{UPDATED_ISO_BY_PAGE.get(page, UPDATED_ISO)}">').replace("{{/updated}}", "</time>")
    # Links inside content are written as {{link:privacy}} so they work from every folder.
    body = re.sub(r"\{\{link:([a-z-]+)\}\}", lambda m: rel(lang, path_for(lang, m.group(1))), body)

    return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(content["description"])}">
  <meta name="theme-color" content="#131A33">
  <meta name="color-scheme" content="dark">
  <link rel="canonical" href="{BASE_URL}{path_for(lang, page)}">
{alternates}
  <link rel="icon" href="{rel(lang, "moon.svg")}" type="image/svg+xml">
  <link rel="stylesheet" href="{rel(lang, "style.css")}">
</head>
<body>
  <a class="skip" href="#main">{ui["skip"]}</a>
  <header class="site">
    <div class="bar">
      <a class="brand" href="{rel(lang, path_for(lang, "index"))}">{MOON}<span>Moondoodle</span></a>
      <nav class="langs" aria-label="{ui["langs_label"]}">{"".join(lang_links)}</nav>
    </div>
    <nav class="pages" aria-label="{ui["pages_label"]}">{"".join(nav_links)}</nav>
  </header>
  <main id="main" class="{page}">
{body}
  </main>
  <footer class="site">
    <p>{ui["footer"]} <a href="mailto:info@loremsoftware.com">info@loremsoftware.com</a></p>
    <p>© 2026 Lorem Software</p>
  </footer>
</body>
</html>
"""


def render_404() -> str:
    blocks = []
    for lang in LANGS:
        ui = UI[lang]
        blocks.append(
            f'<section lang="{lang}"><h2>{ui["not_found_title"]}</h2>'
            f'<p>{ui["not_found_body"]} <a href="/moondoodle-legal/{path_for(lang, "index")}">{ui["home"]}</a></p></section>'
        )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Page not found · Moondoodle</title>
  <meta name="theme-color" content="#131A33">
  <meta name="color-scheme" content="dark">
  <link rel="icon" href="/moondoodle-legal/moon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/moondoodle-legal/style.css">
</head>
<body>
  <header class="site">
    <div class="bar"><a class="brand" href="/moondoodle-legal/">{MOON}<span>Moondoodle</span></a></div>
  </header>
  <main id="main" class="not-found">
{"".join(blocks)}
  </main>
</body>
</html>
"""


def main() -> None:
    written = []
    for lang in LANGS:
        for page, content in parse(lang).items():
            out = ROOT / path_for(lang, page)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(render(lang, page, content), encoding="utf-8")
            written.append(out.relative_to(ROOT))
    (ROOT / "404.html").write_text(render_404(), encoding="utf-8")
    print(f"wrote {len(written)} pages and 404.html")


if __name__ == "__main__":
    main()
