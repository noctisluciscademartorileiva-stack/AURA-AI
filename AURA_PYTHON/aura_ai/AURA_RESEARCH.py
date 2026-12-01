"""Explicit-source research ingestion; no silent crawling or hidden training."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from .AURA_MEMORY import MEMORY

def ingest_text(text, source="user-provided text", domain="general"):
    return {"memory_id":MEMORY.add(text,source,domain),"characters":len(text)}
def ingest_file(path, domain="general"):
    p=Path(path).expanduser().resolve()
    if not p.is_file() or p.stat().st_size>20_000_000: raise ValueError("File missing or larger than 20 MB.")
    text=p.read_text(encoding="utf-8")
    return ingest_text(text,str(p),domain)
def fetch_url(url, domain="general", timeout=15):
    parsed=urlparse(str(url))
    if parsed.scheme!="https" or not parsed.netloc: raise ValueError("Only explicit HTTPS URLs are accepted.")
    req=Request(url,headers={"User-Agent":"AURA-AI-Research/1.0"})
    with urlopen(req,timeout=max(3,min(int(timeout),30))) as response:
        if response.status!=200: raise ValueError(f"HTTP status {response.status}")
        data=response.read(5_000_001)
    if len(data)>5_000_000: raise ValueError("Page exceeds 5 MB.")
    content=data.decode("utf-8",errors="replace")
    import re, html
    content=html.unescape(re.sub(r"<script[\\s\\S]*?</script>|<style[\\s\\S]*?</style>|<[^>]+>"," ",content,flags=re.I))
    content=re.sub(r"\\s+"," ",content).strip()
    return ingest_text(content,url,domain)
