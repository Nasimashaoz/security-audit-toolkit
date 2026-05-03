#!/usr/bin/env python3
"""
Security Audit Toolkit (SAT)
A CLI tool for running structured security audit checklists.
Frameworks: OWASP Top 10, NIST SP 800-53, ISO 27001
"""

import json
import csv
import sys
from pathlib import Path
from datetime import datetime

try:
    import click
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich import print as rprint
except ImportError:  # pragma: no cover
    print("Missing dependencies. Run: pip install -r requirements.txt")
    sys.exit(1)

console = Console()
FRAMEWORKS_DIR = Path(__file__).parent / "frameworks"
VERSION = "1.0.0"


def load_framework(name: str) -> dict:
    """Load a framework checklist from JSON."""
    path = FRAMEWORKS_DIR / f"{name}.json"
    if not path.exists():
        console.print(f"[red]Framework '{name}' not found.[/red]")
        console.print(f"Available: {', '.join(list_frameworks())}")
        sys.exit(1)
    with open(path) as f:
        return json.load(f)


def list_frameworks() -> list:
    """Return list of available framework names."""
    return [p.stem for p in FRAMEWORKS_DIR.glob("*.json")]


@click.group()
@click.version_option(VERSION)
def cli():
    """\U0001f512 Security Audit Toolkit \u2014 Run structured security audit checklists."""
    pass


@cli.command()
def list():
    """List all available audit frameworks."""
    console.print(Panel("[bold]Available Audit Frameworks[/bold]", style="cyan"))
    frameworks = list_frameworks()
    if not frameworks:
        console.print("[yellow]No frameworks found in ./frameworks/ directory.[/yellow]")
        return
    for fw in frameworks:
        data = load_framework(fw)
        console.print(f"  [green]✓[/green] [bold]{fw}[/bold] \u2014 {data.get('framework', fw)} (v{data.get('version', 'N/A')})")


@cli.command()
@click.option("--framework", "-f", required=True, help="Framework to audit (e.g. owasp, nist, iso27001)")
@click.option("--export", "-e", type=click.Choice(["json", "csv", "html"]), help="Export format")
@click.option("--output", "-o", default=None, help="Output file path")
def audit(framework, export, output):
    """Run an interactive audit checklist for a given framework."""
    data = load_framework(framework)
    items = data.get("items", [])
    fw_name = data.get("framework", framework.upper())

    console.print(Panel(f"[bold cyan]\U0001f512 Security Audit Toolkit v{VERSION}[/bold cyan]"))
    console.print(f"[bold] Framework :[/bold] {fw_name}")
    console.print(f"[bold] Items     :[/bold] {len(items)}")
    console.print("")

    results = []
    passed = 0
    failed = 0
    skipped = 0

    risk_colors = {"CRITICAL": "red", "HIGH": "orange3", "MEDIUM": "yellow", "LOW": "green"}

    for i, item in enumerate(items, 1):
        risk = item.get("risk", "MEDIUM")
        color = risk_colors.get(risk, "white")
        console.print(f"[bold][{i}] {item['id']} - {item['title']}[/bold]")
        console.print(f"    Risk: [{color}]{risk}[/{color}]")
        console.print(f"    [dim]{item.get('description', '')}[/dim]")

        answer = click.prompt("    Pass/Fail/Skip? (p/f/s)", default="s").strip().lower()
        notes = ""
        if answer == "f":
            notes = click.prompt("    Notes (optional)", default="", show_default=False)
            failed += 1
            status = "FAIL"
        elif answer == "p":
            passed += 1
            status = "PASS"
        else:
            skipped += 1
            status = "SKIP"

        results.append({
            "id": item["id"],
            "title": item["title"],
            "risk": risk,
            "status": status,
            "notes": notes
        })
        console.print("")

    # Summary
    console.print(Panel("[bold]Audit Summary[/bold]", style="cyan"))
    console.print(f"  [green]Passed :[/green] {passed}")
    console.print(f"  [red]Failed :[/red] {failed}")
    console.print(f"  [yellow]Skipped:[/yellow] {skipped}")
    score = round((passed / len(items)) * 100, 1) if items else 0
    console.print(f"  [bold]Score  : {score}%[/bold]")

    # Export
    if export:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_file = output or f"audit_{framework}_{timestamp}.{export}"
        if export == "json":
            with open(out_file, "w") as f:
                json.dump({"framework": fw_name, "score": score, "results": results}, f, indent=2)
        elif export == "csv":
            with open(out_file, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=["id", "title", "risk", "status", "notes"])
                writer.writeheader()
                writer.writerows(results)
        elif export == "html":
            rows = "".join(
                f"<tr><td>{r['id']}</td><td>{r['title']}</td><td>{r['risk']}</td>"
                f"<td style='color:{'green' if r['status']=='PASS' else 'red' if r['status']=='FAIL' else 'gray'}'>{r['status']}</td>"
                f"<td>{r['notes']}</td></tr>"
                for r in results
            )
            html = f"""<!DOCTYPE html><html><head><title>Audit Report - {fw_name}</title>
<style>body{{font-family:sans-serif;margin:40px}}table{{width:100%;border-collapse:collapse}}
th,td{{border:1px solid #ddd;padding:8px;text-align:left}}th{{background:#f2f2f2}}</style></head>
<body><h1>\U0001f512 Security Audit Report</h1><h2>{fw_name}</h2>
<p>Score: <strong>{score}%</strong> | Passed: {passed} | Failed: {failed} | Skipped: {skipped}</p>
<table><tr><th>ID</th><th>Title</th><th>Risk</th><th>Status</th><th>Notes</th></tr>{rows}</table></body></html>"""
            with open(out_file, "w") as f:
                f.write(html)
        console.print(f"\n[green]\u2713 Report exported to {out_file}[/green]")


if __name__ == "__main__":  # pragma: no cover
    cli()
