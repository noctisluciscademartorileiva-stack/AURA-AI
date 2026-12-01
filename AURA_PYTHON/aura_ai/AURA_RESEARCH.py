"""Explicit-source research ingestion; no silent crawling or hidden training."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse\nimport ipaddress, socket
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
    if parsed.scheme!="https" or not parsed.hostname: raise ValueError("Only explicit HTTPS URLs are accepted.")\n    try:\n        addresses=socket.getaddrinfo(parsed.hostname,443,type=socket.SOCK_STREAM)\n        if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global for item in addresses):\n            raise ValueError("Research URLs must resolve only to public IP addresses.")\n    except OSError as exc:\n        raise ValueError("Could not validate the research host.") from exc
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
