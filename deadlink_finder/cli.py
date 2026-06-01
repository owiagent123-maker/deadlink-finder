"""CLI for deadlink-finder."""
import asyncio
import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich import box
from .scanner import scan_file, scan_directory

console = Console()

@click.command()
@click.version_option(version='1.0.0', prog_name='deadlink-finder')
@click.argument('path', default='.')
@click.option('--format', '-f', 'fmt', type=click.Choice(['table', 'json']), default='table')
@click.option('--concurrency', '-c', default=20, help='Max concurrent requests')
@click.option('--strict', '-s', is_flag=True, help='Exit 1 if broken links found')
def main(path, fmt, concurrency, strict):
    """🔍 Scan markdown/HTML for broken links."""
    target = Path(path)
    if target.is_file():
        results = asyncio.run(scan_file(target, concurrency))
        result_obj = type('R', (), {'total': len(results), 'broken': sum(1 for r in results if not r.ok), 'results': results})()
    elif target.is_dir():
        result_obj = asyncio.run(scan_directory(target, concurrency=concurrency))
    else:
        console.print(f"[red]Not found: {path}[/]"); raise SystemExit(1)

    if fmt == 'json':
        import json
        out = [{'url': r.url, 'file': r.file, 'status': r.status, 'ok': r.ok, 'error': r.error} for r in result_obj.results if not r.ok]
        console.print(json.dumps(out, indent=2))
    else:
        table = Table(title="Broken Links", box=box.ROUNDED)
        table.add_column("URL", style="red", max_width=60)
        table.add_column("File", style="cyan")
        table.add_column("Status", justify="right")
        table.add_column("Error")
        for r in result_obj.results:
            if not r.ok:
                table.add_row(r.url[:60], r.file, str(r.status) or 'ERR', r.error)
        if result_obj.broken:
            console.print(table)
        console.print(f"\nScanned: {result_obj.total} links | Broken: [red]{result_obj.broken}[/]")

    if strict and result_obj.broken:
        raise SystemExit(1)

if __name__ == '__main__':
    main()
