"""Explicit-source research ingestion; no silent crawling or hidden training."""
from pathlib import Path
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.parse import urlparse
import ipaddress
import socket
import re
import html
from .AURA_MEMORY import MEMORY

def ingest_text(text, source="user-provided text", domain="general"):
    return {"memory_id": MEMORY.add(text, source, domain), "characters": len(text)}

def ingest_file(path, domain="general"):
    p=Path(path).expanduser().resolve()
    if not p.is_file() or p.stat().st_size>20_000_000:
        raise ValueError("File missing or larger than 20 MB.")
    suffix=p.suffix.lower()
    if suffix in (".txt",".md",".csv",".json",".xml",".html",".htm"):
        text=p.read_text(encoding="utf-8")
        if suffix in (".html",".htm"):
            text=html.unescape(re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>|<[^>]+>"," ",text,flags=re.I))
    elif suffix==".pdf":
        try: from pypdf import PdfReader
        except ImportError as exc: raise RuntimeError("Install the documents extra to read PDFs.") from exc
        text="\n".join(page.extract_text() or "" for page in PdfReader(str(p)).pages)
    elif suffix==".docx":
        try: from docx import Document
        except ImportError as exc: raise RuntimeError("Install the documents extra to read DOCX files.") from exc
        text="\n".join(paragraph.text for paragraph in Document(str(p)).paragraphs)
    else:
        raise ValueError("Supported documents: TXT, Markdown, CSV, JSON, XML, HTML, PDF and DOCX.")
    return ingest_text(text,str(p),domain)

class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        raise ValueError("Redirects are disabled for safe research ingestion.")

def fetch_url(url,domain="general",timeout=15):
    parsed=urlparse(str(url))
    if parsed.scheme!="https" or not parsed.hostname:
        raise ValueError("Only explicit HTTPS URLs are accepted.")
    try:
        addresses=socket.getaddrinfo(parsed.hostname,443,type=socket.SOCK_STREAM)
        if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global for item in addresses):
            raise ValueError("Research URLs must resolve only to public IP addresses.")
    except OSError as exc:
        raise ValueError("Could not validate the research host.") from exc
    request=Request(url,headers={"User-Agent":"AURA-AI-Research/1.0"})
    with build_opener(_NoRedirect).open(request,timeout=max(3,min(int(timeout),30))) as response:
        if response.status!=200: raise ValueError(f"HTTP status {response.status}")
        data=response.read(5_000_001)
    if len(data)>5_000_000: raise ValueError("Page exceeds 5 MB.")
    content=html.unescape(re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>|<[^>]+>"," ",data.decode("utf-8",errors="replace"),flags=re.I))
    content=re.sub(r"\s+"," ",content).strip()
    return ingest_text(content,url,domain)


def research_query(query,pages=1,per_page=10,domain="general"):
    """Search using AURA's configured provider and store the returned sourced snippets."""
    from .search import search
    result=search(query,pages,per_page)
    stored=[]
    for item in result.get("results",[]):
        text="Title: "+item.get("title","")+"\nURL: "+item.get("url","")+"\nSnippet: "+item.get("snippet","")
        stored.append(MEMORY.add(text,item.get("url","search-result"),domain,
            {"provider":item.get("provider"),"page":item.get("page"),"query":query}))
    return {"query":query,"results_found":len(stored),"memory_ids":stored,"errors":result.get("errors",[])}
