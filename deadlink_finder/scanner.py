"""Concurrent broken link checker."""
import asyncio
from pathlib import Path
from dataclasses import dataclass, field
import httpx

@dataclass
class LinkResult:
    url: str
    text: str
    file: str
    line: int
    status: int = 0
    ok: bool = False
    error: str = ''

@dataclass
class ScanResult:
    total: int = 0
    broken: int = 0
    results: list = field(default_factory=list)

async def check_url(client: httpx.AsyncClient, url: str, timeout: float = 10) -> tuple[int, str]:
    try:
        resp = await client.head(url, follow_redirects=True, timeout=timeout)
        return resp.status_code, ''
    except httpx.TimeoutException:
        return 0, 'Timeout'
    except httpx.ConnectError:
        return 0, 'Connection refused'
    except Exception as e:
        return 0, str(e)[:80]

async def scan_file(filepath: Path, concurrency: int = 20) -> list[LinkResult]:
    from .parsers import extract_urls
    urls = extract_urls(filepath)
    if not urls:
        return []

    results = []
    sem = asyncio.Semaphore(concurrency)
    async with httpx.AsyncClient(verify=False, follow_redirects=True) as client:
        async def check(text, url, line):
            async with sem:
                status, error = await check_url(client, url)
                results.append(LinkResult(url=url, text=text, file=str(filepath), line=line, status=status, ok=200 <= status < 400, error=error))

        tasks = [check(text, url, 0) for text, url in urls]
        await asyncio.gather(*tasks)
    return results

async def scan_directory(dirpath: Path, extensions: list[str] = None, concurrency: int = 20) -> ScanResult:
    exts = extensions or ['.md', '.markdown', '.html', '.htm', '.rst', '.txt']
    files = [f for f in dirpath.rglob('*') if f.suffix.lower() in exts and f.is_file()]
    result = ScanResult()

    for file_results in await asyncio.gather(*[scan_file(f, concurrency) for f in files]):
        for r in file_results:
            result.results.append(r)
            result.total += 1
            if not r.ok:
                result.broken += 1
    return result
