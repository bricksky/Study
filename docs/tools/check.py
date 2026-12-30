#!/usr/bin/env python3
"""Small structural smoke check for generated Pages content."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re

from lessons import LESSONS


ROOT = Path(__file__).resolve().parents[1]


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
        self.h1 = 0
        self.questions = 0

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "h1":
            self.h1 += 1
        if tag == "details" and values.get("class") == "qa":
            self.questions += 1
        for name in ("href", "src"):
            if name in values:
                self.urls.append(values[name])


def main():
    pages = [ROOT / "index.html", *(ROOT / "lessons" / f"{lesson['slug']}.html" for lesson in LESSONS)]
    assert len(list((ROOT / "lessons").glob("*.html"))) == len(LESSONS)
    assert (ROOT / ".nojekyll").exists()
    for page in pages:
        assert page.is_file(), page
        source = page.read_text(encoding="utf-8")
        assert 'lang="ko"' in source
        assert re.search(r"geupjido-backend [0-9a-f]{7}", source) or page.name == "index.html"
        assert "/Users/" not in source and "file://" not in source
        parser = Links()
        parser.feed(source)
        assert parser.h1 == 1, page
        if page.name != "index.html":
            assert parser.questions == 3, page
            assert 'class="code-figure"' in source, page
        for url in parser.urls:
            split = urlsplit(url)
            if split.scheme or url.startswith("//") or url.startswith("#"):
                continue
            target = (page.parent / unquote(split.path)).resolve()
            assert target.is_file(), (page, url)
    print(f"OK: {len(pages)} HTML pages, all local links/assets, code blocks and interview questions")


if __name__ == "__main__":
    main()
