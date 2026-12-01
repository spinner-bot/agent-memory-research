"""Check offline references, fragments and article coverage without a web server."""
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.urls = []
        self.h1 = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "h1":
            self.h1 += 1
        if "id" in attrs:
            if attrs["id"] in self.ids:
                raise ValueError(f'Duplicate id {attrs["id"]!r}')
            self.ids.add(attrs["id"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.urls.append(attrs[key])


def main():
    pages = {}
    for path in sorted((ROOT / "guide").glob("*.html")):
        parsed = References()
        parsed.feed(path.read_text())
        assert parsed.h1 == 1, path
        pages[path] = parsed
    for row in json.loads((ROOT / "catalog/papers.json").read_text()):
        assert ROOT / "guide" / (row["slug"] + ".html") in pages
    checked = 0
    for path, parsed in pages.items():
        for url in parsed.urls:
            parts = urlsplit(url)
            if parts.scheme or parts.netloc:
                continue
            dest = (path.parent / unquote(parts.path)).resolve() if parts.path else path
            assert dest.is_file(), (path.name, url)
            if parts.fragment and dest in pages:
                assert unquote(parts.fragment) in pages[dest].ids, (path.name, url)
            checked += 1
    print(f"{len(pages)} pages, {checked} local references checked")


if __name__ == "__main__":
    main()
