"""CLI for deadlink-finder."""
import asyncio
import click
import json as json_mod
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich import box
from .scanner import scan_directory, check_links

console = Console()

@click.command()
@click.argument('path', default='.', type=click.Path(exists=True))
@click.option('--format', '-f', 'output_format', type=click.Choice(['table', 'json']), default='table')
@click.option('--concurrency', '-c', default=20, help='Max concurrent checks')
@click.option('--timeout', '-t', default=10, help='Request timeout in seconds')
@click.option('--ext', '-e', multiple=True, help='File extensions to scan')
@click.version_option(version='1.0.0', prog_name='deadlink')
def main(path, output_format, concurrency, timeout, ext):
    """🔗 Find broken links in documentation."""
    target = Path(path)
    extensions = list(ext) if ext else None

    console.print(f"\n[bold]Scanning[/] {target.resolve()}")
    
    file_links, file_count = scan_directory(target, extensions)
    all_urls = list(set(url for urls in file_links.values() for url in urls))
    
    console.print(f"[dim]Found {len(all_urls)} unique links in {file_count} files[/]\n")
    
    if not all_urls:
        console.print("[green]No links found to check.[/]")
        return

    results = asyncio.run(check_links(all_urls, concurrency, timeout))

    if output_format == 'json':
        output = [{"url": r.url, "status": r.status, "error": r.error, "time_ms": r.response_time_ms} for r in results]
        print(json_mod.dumps(output, indent=2))
        return

    ok = [r for r in results if 200 <= r.status < 400]
    broken = [r for r in results if r.status >= 400 or r.status == 0]

    if broken:
        table = Table(title=f"[red]Broken Links ({len(broken)})[/]", box=box.ROUNDED)
        table.add_column("Status", width=8)
        table.add_column("URL")
        table.add_column("Error")
        table.add_column("Time", width=8)
        for r in sorted(broken, key=lambda x: x.status):
            status_str = f"[red]{r.status}[/]" if r.status else "[red]ERR[/]"
            table.add_row(status_str, r.url[:80], r.error[:40], f"{r.response_time_ms}ms")
        console.print(table)
    
    console.print(f"\n[bold]Results:[/] {len(ok)} [green]OK[/] / {len(broken)} [red]broken[/] / {len(all_urls)} total")
    
    if broken:
        raise SystemExit(1)

if __name__ == '__main__':
    main()
