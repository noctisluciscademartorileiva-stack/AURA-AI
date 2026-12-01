"""Pluggable multi-page web search. Limits are configurable; providers retain their own constraints."""
import os
import re
import urllib.parse
import urllib.request
import urllib.error
from html.parser import HTMLParser


def _limit(name, default=0):
    """0 means no AURA-imposed cap; positive values impose an explicit cap."""
    try:
        value = int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        value = default
    return max(0, value)


def _bounded(value, env_name, default=0, minimum=1):
    value = max(minimum, int(value))
    cap = _limit(env_name, default)
    return min(value, cap) if cap else value


def _read_response(response, env_name="AURA_MAX_RESPONSE_BYTES"):
    limit = _limit(env_name, 0)
    raw = response.read(limit) if limit else response.read()
    return raw.decode("utf-8", "replace")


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
    timeout = float(os.getenv("AURA_SEARCH_TIMEOUT", "30"))
    req = urllib.request.Request(url, headers={"User-Agent": os.getenv("AURA_SEARCH_USER_AGENT", "AURA-AI-Python/0.2 (+open research client)"), "Accept": "text/html"})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return _read_response(response)


def _ddg(query, page, count):
    offset = max(0, page - 1) * 30
    url = "https://html.duckduckgo.com/html/?" + urllib.parse.urlencode({"q": query, "s": offset})
    parser = _DDGParser()
    parser.feed(_request(url))
    return parser.results if count == 0 else parser.results[:count]


def _searxng(query, page, count, base):
    params = urllib.parse.urlencode({"q": query, "format": "json", "pageno": page})
    req = urllib.request.Request(base.rstrip("/") + "/search?" + params, headers={"User-Agent": os.getenv("AURA_SEARCH_USER_AGENT", "AURA-AI-Python/0.2"), "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=float(os.getenv("AURA_SEARCH_TIMEOUT", "30"))) as response:
        import json
        data = json.loads(_read_response(response))
    results = [{"title": x.get("title", ""), "url": x.get("url", ""), "snippet": x.get("content", "")}
               for x in data.get("results", []) if x.get("url", "").startswith(("http://", "https://"))]
    return results if count == 0 else results[:count]


def search(query, pages=1, per_page=20):
    query = str(query).strip()
    if not query:
        raise ValueError("Query must not be empty.")
    if len(query) > _limit("AURA_MAX_QUERY_CHARS", 0) and _limit("AURA_MAX_QUERY_CHARS", 0):
        raise ValueError("Query exceeds AURA_MAX_QUERY_CHARS.")
    pages = _bounded(pages, "AURA_MAX_SEARCH_PAGES")
    per_page = _bounded(per_page, "AURA_MAX_RESULTS_PER_PAGE")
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
            "providers": [p[0] for p in providers], "errors": errors,
            "search_mode": "unlimited" if all(_limit(k) == 0 for k in ("AURA_MAX_SEARCH_PAGES", "AURA_MAX_RESULTS_PER_PAGE", "AURA_MAX_RESPONSE_BYTES", "AURA_MAX_QUERY_CHARS")) else "custom",\n            "limits": {"max_pages": _limit("AURA_MAX_SEARCH_PAGES"),
                       "max_results_per_page": _limit("AURA_MAX_RESULTS_PER_PAGE"),
                       "max_response_bytes": _limit("AURA_MAX_RESPONSE_BYTES")}}
