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

from core.runner import get_available_frameworks, load_checklist
from core.exporter import export_json, export_csv, export_html
from core.display import print_header, print_item, print_summary

console = Console()
FRAMEWORKS_DIR = Path(__file__).parent / "frameworks"
VERSION = "1.0.0"


@click.group()
@click.version_option(VERSION)
def cli():
    """\U0001f512 Security Audit Toolkit \u2014 Run structured security audit checklists."""
    pass


@cli.command()
def list():
    """List all available audit frameworks."""
    console.print(Panel("[bold]Available Audit Frameworks[/bold]", style="cyan"))
    frameworks = get_available_frameworks(FRAMEWORKS_DIR)
    if not frameworks:
        console.print("[yellow]No frameworks found in ./frameworks/ directory.[/yellow]")
        return
    for fw in frameworks:
        try:
            data = load_checklist(FRAMEWORKS_DIR, fw)
        except FileNotFoundError:
            console.print(f"[red]Framework '{fw}' not found.[/red]")
            console.print(f"Available: {', '.join(get_available_frameworks(FRAMEWORKS_DIR))}")
            sys.exit(1)
        console.print(f"  [green]✓[/green] [bold]{fw}[/bold] \u2014 {data.get('framework', fw)} (v{data.get('version', 'N/A')})")


@cli.command()
@click.option("--framework", "-f", required=True, help="Framework to audit (e.g. owasp, nist, iso27001)")
@click.option("--export", "-e", type=click.Choice(["json", "csv", "html"]), help="Export format")
@click.option("--output", "-o", default=None, help="Output file path")
def audit(framework, export, output):
    """Run an interactive audit checklist for a given framework."""
    try:
        data = load_checklist(FRAMEWORKS_DIR, framework)
    except FileNotFoundError:
        console.print(f"[red]Framework '{framework}' not found.[/red]")
        console.print(f"Available: {', '.join(get_available_frameworks(FRAMEWORKS_DIR))}")
        sys.exit(1)

    items = data.get("items", [])
    fw_name = data.get("framework", framework.upper())

    print_header(VERSION)
    console.print(f"[bold] Framework :[/bold] {fw_name}")
    console.print(f"[bold] Items     :[/bold] {len(items)}")
    console.print("")

    results = []
    passed = 0
    failed = 0
    skipped = 0

    risk_colors = {"CRITICAL": "red", "HIGH": "orange3", "MEDIUM": "yellow", "LOW": "green"}

    for i, item in enumerate(items, 1):
        print_item(i, item)

        risk = item.get("risk", "MEDIUM")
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
    score = round((passed / len(items)) * 100, 1) if items else 0
    print_summary(passed, failed, skipped, score)

    # Export
    if export:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_file = output or f"audit_{framework}_{timestamp}.{export}"
        if export == "json":
            export_json(results, fw_name, score, out_file)
        elif export == "csv":
            export_csv(results, out_file)
        elif export == "html":
            export_html(results, fw_name, score, passed, failed, skipped, out_file)
        console.print(f"\n[green]\u2713 Report exported to {out_file}[/green]")


if __name__ == "__main__":  # pragma: no cover
    cli()
