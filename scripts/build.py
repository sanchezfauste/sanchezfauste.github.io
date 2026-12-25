#!/usr/bin/env python3
"""Builds the website: one page, in English at the root and in every other
language of site/locales under <language>/.

    build.py OUT       the site, in a new or empty folder
    build.py --live    whether every address that the site links answers

The icon and the picture of each application are those of its own website, on
this same domain, so they are always the current ones.

Needs Python 3.11 or later.
"""

import html
import re
import shutil
import sys
import tomllib
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
DOMAIN = "https://sanchezfauste.com"
FILES = ("404.html", "favicon.svg", "landing-language.js", "site-language.js", "style.css")
EVERY = ("ca", "de", "es", "eu", "fr", "gl", "it", "nl", "pl", "pt")
# Each application with a website: the key of its text, its folder on this
# domain, its name and the languages of its website besides English.
PROJECTS = (
    ("player", "fauste-player", "Fauste Player", EVERY),
    ("keys", "fauste-keys", "Fauste Keys", ("es",)),
    ("live", "fauste-live", "Fauste Live", ("es",)),
    ("inspector", "fauste-audio-inspector", "Fauste Audio Inspector", EVERY),
)
# Empty in English, which is not a translation.
ONLY_TRANSLATIONS = ("notice", "english-link")
PLACEHOLDER = re.compile(r"\{\{ (attr:)?([a-z-]+) \}\}")
GLOBE = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="1.1em" height="1.1em" '
    'fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="10"/>'
    '<path d="M2 12h20"/><path d="M12 2a15 15 0 0 1 0 20a15 15 0 0 1 0-20z"/></svg>'
)


class SiteError(Exception):
    """The site cannot be published as it is."""


def load():
    """The texts of every language, English first, all with the same keys."""
    found = {path.stem: tomllib.loads(path.read_text("utf-8")) for path in sorted((SITE / "locales").glob("*.toml"))}
    english = found.pop("en")
    for lang, texts in found.items():
        if odd := set(texts) ^ set(english):
            raise SiteError(f"{lang}: keys that differ from English: {', '.join(sorted(odd))}")
        if texts["language"] != lang:
            raise SiteError(f"{lang}: its language is {texts['language']}")
    for lang, texts in {"en": english, **found}.items():
        for key, value in texts.items():
            if not value.strip() and not (lang == "en" and key in ONLY_TRANSLATIONS):
                raise SiteError(f"{lang}: {key} is empty")
    return {"en": english, **found}


def folder(lang):
    return "" if lang == "en" else f"{lang}/"


def card(project, lang, texts):
    key, path, name, languages = project
    own = folder(lang) if lang in languages else ""
    return f"""      <li>
        <img class="shot" src="/{path}/images/main-screen.png" alt="" loading="lazy">
        <div class="text">
          <h3><a href="/{path}/{own}"><img src="/{path}/favicon.svg" alt="" width="28" height="28"> {name}</a></h3>
          <p>{texts[key]}</p>
          <p class="links"><a href="/{path}/{own}" aria-label="{texts['website']}: {name}">{texts['website']}</a>
          <a href="/{path}/guide/{own}" aria-label="{texts['guide']}: {name}">{texts['guide']}</a>
          <a href="https://github.com/sanchezfauste/{path}" aria-label="{texts['source']}: {name}">{texts['source']}</a></p>
        </div>
      </li>"""


def page(template, lang, every):
    texts = every[lang]
    root = "" if lang == "en" else "../"
    items = "".join(
        f'<li><a href="{root + folder(code) or "./"}{"?lang=en" if code == "en" else ""}" lang="{code}" '
        f'hreflang="{code}"{" aria-current=" + chr(34) + "true" + chr(34) if code == lang else ""}>{other["name"]}</a></li>'
        for code, other in every.items()
    )
    label = html.escape(texts["label"])
    alternates = [f'<link rel="alternate" hreflang="{code}" href="{DOMAIN}/{folder(code)}">' for code in every]
    values = texts | {
        "root": root,
        "menu": f'<details class="language-menu"><summary title="{label}" aria-label="{label}">{GLOBE}</summary>'
        f"<ul>{items}</ul></details>",
        "alternates": "\n".join([*alternates, f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}/">']),
        "ai-notice": "" if lang == "en" else f'<div class="ai-notice" role="note">{texts["notice"]} '
        f'<a href="../?lang=en" hreflang="en">{texts["english-link"]}</a></div>',
        "projects": "\n".join(card(project, lang, texts) for project in PROJECTS),
    }

    def fill(match):
        if match[2] not in values:
            raise SiteError(f"unknown text in the page: {match[2]}")
        return html.escape(values[match[2]]) if match[1] else values[match[2]]

    return PLACEHOLDER.sub(fill, template)


def build(out):
    if out.exists() and any(out.iterdir()):
        raise SiteError(f"{out} is not empty")
    every = load()
    template = (SITE / "index.html").read_text("utf-8")
    pages = {lang: page(template, lang, every) for lang in every}
    out.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        shutil.copy(SITE / name, out)
    for lang, text in pages.items():
        place = out / folder(lang)
        place.mkdir(exist_ok=True)
        (place / "index.html").write_text(text, "utf-8")


def addresses():
    """Every address outside this site that it links, once."""
    every = load()
    template = (SITE / "index.html").read_text("utf-8")
    found = set()
    for lang in every:
        for link in re.findall(r'(?:href|src)="([^"]+)"', page(template, lang, every)):
            if link.startswith("/"):
                found.add(DOMAIN + link)
            elif link.startswith("https://github.com/"):
                found.add(link)
    return sorted(found)


def problem(address):
    """Why an address does not answer, or nothing."""
    request = urllib.request.Request(address, headers={"User-Agent": "link-check"})
    try:
        urllib.request.urlopen(request, timeout=20).close()
    except (urllib.error.URLError, TimeoutError) as error:
        return f"{address}: {error}"
    return None


def live():
    with ThreadPoolExecutor(max_workers=8) as pool:
        dead = [found for found in pool.map(problem, addresses()) if found]
    if dead:
        raise SiteError("addresses that do not answer:\n" + "\n".join(dead))


def main(arguments):
    if len(arguments) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        live() if arguments[0] == "--live" else build(Path(arguments[0]))
    except SiteError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
