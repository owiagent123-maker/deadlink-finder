"""Extract URLs from markdown and HTML files."""
import re
from pathlib import Path
from bs4 import BeautifulSoup

MD_LINK = re.compile(r'\[([^\]]*)\]\(([^)]+)\)')
MD_URL = re.compile(r'https?://[^\s\)>\]"]+')

def extract_markdown(content: str) -> list[tuple[str, str]]:
    urls = []
    for match in MD_LINK.finditer(content):
        text, url = match.group(1), match.group(2)
        if url.startswith('http'):
            urls.append((text, url))
    for match in MD_URL.finditer(content):
        url = match.group(0).rstrip('.,;')
        if url not in [u for _, u in urls]:
            urls.append(('', url))
    return urls

def extract_html(content: str) -> list[tuple[str, str]]:
    soup = BeautifulSoup(content, 'html.parser')
    urls = []
    for tag in soup.find_all(['a', 'img', 'script', 'link']):
        url = tag.get('href') or tag.get('src')
        if url and url.startswith('http'):
            urls.append((tag.get_text(strip=True)[:50], url))
    return urls

def extract_urls(filepath: Path) -> list[tuple[str, str]]:
    content = filepath.read_text(errors='ignore')
    ext = filepath.suffix.lower()
    if ext in ('.html', '.htm'):
        return extract_html(content)
    return extract_markdown(content)
