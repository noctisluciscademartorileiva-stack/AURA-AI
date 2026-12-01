"""Pluggable multi-page web search. Does not bypass provider access controls."""
import os
import re
import urllib.parse
import urllib.request
import urllib.error
from html.parser import HTMLParser

class _DDGParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.results, self._current, self._snippet = [], None, False
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "")
        if tag == "a" and "result__a" in classes:
            self._current = {"url": attrs.get("href", ""), "title": ""}
        if "result__snippet" in classes:
            self._snippet = True
    def handle_data(self, data):
        if self._current is not None:
            self._current["title"] += data
        elif self._snippet and self.results:
            self.results[-1]["snippet"] += data
    def handle_endtag(self, tag):
        if tag == "a" and self._current is not None:
            url = urllib.parse.urljoin("https://html.duckduckgo.com", self._current["url"])
            parsed = urllib.parse.urlparse(url)
            if parsed.hostname and parsed.hostname.endswith("duckduckgo.com"):
                target = urllib.parse.parse_qs(parsed.query).get("uddg", [])
                if target:
                    url = target[0]
                    parsed = urllib.parse.urlparse(url)
            if parsed.scheme in ("http", "https") and parsed.hostname:
                self._current["url"] = url
                self._current["snippet"] = ""
                self.results.append(self._current)
            self._current = None
        if tag in ("a", "div"):
            self._snippet = False

def _request(url):
    req = urllib.request.Request(url, headers={"User-Agent": "AURA-AI-Python/0.1 (+open research client)", "Accept": "text/html"})
    with urllib.request.urlopen(req, timeout=15) as response:
        return response.read(2_000_000).decode("utf-8", "replace")

def _ddg(query, page, count):
    offset = max(0, page - 1) * 30
    url = "https://html.duckduckgo.com/html/?" + urllib.parse.urlencode({"q": query, "s": offset})
    parser = _DDGParser()
    parser.feed(_request(url))
    return parser.results[:count]

def _searxng(query, page, count, base):
    params = urllib.parse.urlencode({"q": query, "format": "json", "pageno": page})
    req = urllib.request.Request(base.rstrip("/") + "/search?" + params, headers={"User-Agent": "AURA-AI-Python/0.1", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as response:
        import json
        data = json.loads(response.read(2_000_000).decode("utf-8", "replace"))
    return [{"title": x.get("title", ""), "url": x.get("url", ""), "snippet": x.get("content", "")}
            for x in data.get("results", [])[:count] if x.get("url", "").startswith(("http://", "https://"))]

def search(query, pages=1, per_page=20):
    query = str(query).strip()
    if not query or len(query) > 1000:
        raise ValueError("Query must contain 1-1000 characters.")
    pages = max(1, min(int(pages), 5))
    per_page = max(1, min(int(per_page), 50))
    providers = [("searxng", lambda p: _searxng(query, p, per_page, os.environ["AURA_SEARXNG_URL"]))
                 ] if os.getenv("AURA_SEARXNG_URL") else [("duckduckgo", lambda p: _ddg(query, p, per_page))]
    found, seen, errors = [], set(), []
    for provider, fetch_page in providers:
        for page in range(1, pages + 1):
            try:
                for item in fetch_page(page):
                    url = item.get("url", "")
                    if url and url not in seen:
                        seen.add(url)
                        found.append({"title": item.get("title", "").strip(), "url": url,
                                      "snippet": item.get("snippet", "").strip(), "provider": provider, "page": page})
            except (urllib.error.URLError, TimeoutError, ValueError) as exc:
                errors.append(f"{provider} page {page}: {exc}")
                break
    return {"query": query, "results": found, "pages_requested": pages,
            "providers": [p[0] for p in providers], "errors": errors}
