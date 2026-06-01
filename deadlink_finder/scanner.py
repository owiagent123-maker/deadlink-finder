"""Async link checker."""
import asyncio
import aiohttp
from pathlib import Path
from dataclasses import dataclass, field

@dataclass
class LinkResult:
    url: str
    status: int  # 0 = error, 200+ = HTTP status
    error: str = ''
    source_file: str = ''
    response_time_ms: int = 0

@dataclass
class ScanResult:
    total_links: int = 0
    ok: int = 0
    broken: int = 0
    skipped: int = 0
    results: list = field(default_factory=list)

async def check_link(session: aiohttp.ClientSession, url: str, timeout: int = 10) -> LinkResult:
    """Check a single URL."""
    import time
    start = time.monotonic()
    try:
        async with session.head(url, timeout=aiohttp.ClientTimeout(total=timeout), allow_redirects=True, ssl=False) as resp:
            elapsed = int((time.monotonic() - start) * 1000)
            return LinkResult(url=url, status=resp.status, response_time_ms=elapsed)
    except aiohttp.ClientError as e:
        elapsed = int((time.monotonic() - start) * 1000)
        return LinkResult(url=url, status=0, error=str(e)[:100], response_time_ms=elapsed)
    except asyncio.TimeoutError:
        return LinkResult(url=url, status=0, error='timeout')
    except Exception as e:
        return LinkResult(url=url, status=0, error=str(e)[:100])

async def check_links(urls: list[str], concurrency: int = 20, timeout: int = 10) -> list[LinkResult]:
    """Check multiple URLs concurrently."""
    sem = asyncio.Semaphore(concurrency)
    async def limited(url):
        async with sem:
            return await check_link(session, url, timeout)
    async with aiohttp.ClientSession(headers={'User-Agent': 'deadlink-finder/1.0'}) as session:
        tasks = [limited(url) for url in urls]
        return await asyncio.gather(*tasks)

def scan_directory(path: Path, extensions: list[str] = None) -> tuple[dict[str, list[str]], int]:
    """Scan directory for links. Returns {filepath: [urls]} and total file count."""
    from .parsers import scan_file
    if extensions is None:
        extensions = ['.md', '.html', '.htm', '.txt', '.rst']
    
    results = {}
    for f in path.rglob('*'):
        if f.is_file() and f.suffix.lower() in extensions:
            try:
                urls = scan_file(f)
                if urls:
                    results[str(f)] = urls
            except Exception:
                continue
    return results, len(results)
