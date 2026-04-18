"""
Export audit results to JSON, CSV, or HTML.
"""

import json
import csv
from datetime import datetime


def export_json(results: list, framework: str, score: float, output: str):
    """Export results to a JSON file."""
    with open(output, "w") as f:
        json.dump({"framework": framework, "score": score, "results": results,
                   "timestamp": datetime.now().isoformat()}, f, indent=2)


def export_csv(results: list, output: str):
    """Export results to a CSV file."""
    with open(output, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "title", "risk", "status", "notes"])
        writer.writeheader()
        writer.writerows(results)


def export_html(results: list, framework: str, score: float,
                passed: int, failed: int, skipped: int, output: str):
    """Export results to an HTML file."""
    rows = "".join(
        f"<tr><td>{r['id']}</td><td>{r['title']}</td><td>{r['risk']}</td>"
        f"<td style='color:{'green' if r['status']=='PASS' else 'red' if r['status']=='FAIL' else 'gray'}'>"
        f"{r['status']}</td><td>{r['notes']}</td></tr>"
        for r in results
    )
    html = f"""<!DOCTYPE html><html><head><title>Audit Report</title>
    <style>body{{font-family:sans-serif;margin:40px}}table{{width:100%;border-collapse:collapse}}
    th,td{{border:1px solid #ddd;padding:8px}}th{{background:#f2f2f2}}</style></head>
    <body><h1>🔒 Security Audit Report</h1><h2>{framework}</h2>
    <p>Score: <strong>{score}%</strong> | P:{passed} F:{failed} S:{skipped}</p>
    <table><tr><th>ID</th><th>Title</th><th>Risk</th><th>Status</th><th>Notes</th></tr>{rows}</table>
    </body></html>"""
    with open(output, "w") as f:
        f.write(html)
