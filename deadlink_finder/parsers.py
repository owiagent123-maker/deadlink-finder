"""Parse markdown and HTML files for links."""
import re
from pathlib import Path

MD_LINK = re.compile(r'\[([^\]]*)\]\(([^)]+)\)')
MD_REF_LINK = re.compile(r'\[([^\]]*)\]\[([^\]]+)\]')
MD_URL = re.compile(r'https?://[^\s\)>\]"\']+')

def extract_links_md(content: str) -> list[str]:
    """Extract URLs from markdown content."""
    links = []
    links.extend(MD_LINK.findall(content))  # Returns [(text, url), ...]
    urls = [u for _, u in links if u.startswith('http')]
    urls.extend(MD_URL.findall(content))
    return list(set(urls))

def extract_links_html(content: str) -> list[str]:
    """Extract URLs from HTML content."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(content, 'html.parser')
    urls = []
    for tag in soup.find_all(['a', 'img', 'script', 'link'], href=True):
        href = tag.get('href') or tag.get('src')
        if href and href.startswith('http'):
            urls.append(href)
    return list(set(urls))

def scan_file(path: Path) -> list[str]:
    """Scan a file for links based on extension."""
    content = path.read_text(errors='ignore')
    ext = path.suffix.lower()
    if ext in ('.md', '.markdown', '.txt'):
        return extract_links_md(content)
    elif ext in ('.html', '.htm'):
        return extract_links_html(content)
    return extract_links_md(content)
