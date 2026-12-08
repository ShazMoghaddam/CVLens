"""
cli.py
------
Command-line interface: ``cvlens my_cv.pdf``.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence

from . import __version__
from .analyser import CVReport, analyse_cv
from .parser import SUPPORTED_EXTENSIONS, CVLensError

_SEVERITY_LABEL = {"high": "HIGH", "medium": "MED ", "low": "LOW "}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cvlens",
        description="Analyse CVs and get clear, actionable feedback.",
        epilog=f"Supported files: {', '.join(SUPPORTED_EXTENSIONS)}",
    )
    parser.add_argument("files", nargs="+", metavar="FILE", help="one or more CV files")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def format_report(report: CVReport) -> str:
    """Formats a report as readable plain text."""
    lines = [
        f"CVLens report: {report.file}",
        f"Words: {report.word_count}",
        f"Sections found: {', '.join(report.sections) or 'none'}",
        "",
        "Skills",
    ]
    for category, skills in report.skills.items():
        lines.append(f"  {category.title():<10} {', '.join(skills) or '-'}")

    lines += ["", f"Feedback ({len(report.feedback)})"]
    if not report.feedback:
        lines.append("  No issues found. Nice work.")
    for item in report.feedback:
        lines.append(f"  [{_SEVERITY_LABEL[item['severity']]}] {item['message']}")
        lines.append(f"         {item['advice']}")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    """
    Runs the CLI.

    Returns:
        0 if every file was analysed, 1 if any file failed.
    """
    args = build_parser().parse_args(argv)
    reports: list[CVReport] = []
    failed = False

    for file in args.files:
        try:
            reports.append(analyse_cv(file))
        except (CVLensError, FileNotFoundError) as exc:
            print(f"cvlens: error: {exc}", file=sys.stderr)
            failed = True

    if not reports:
        return 1
    if args.json:
        # One file gives one JSON object; several files give a list.
        payload = [r.to_dict() for r in reports]
        print(json.dumps(payload[0] if len(args.files) == 1 else payload, indent=2))
    else:
        print("\n\n".join(format_report(r) for r in reports))

    return 1 if failed else 0
