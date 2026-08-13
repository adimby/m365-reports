"""Command-line entry point for m365-reports."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .collectors import collect
from .report import write_reports


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="m365-reports",
        description="Audit and report on a Microsoft 365 tenant.",
    )
    parser.add_argument(
        "--source",
        choices=["sample", "live"],
        default="sample",
        help="Data source: 'sample' (bundled synthetic data, offline) or "
        "'live' (Microsoft Graph via M365_TENANT_ID/M365_CLIENT_ID/M365_CLIENT_SECRET).",
    )
    parser.add_argument(
        "--output",
        "-o",
        default="reports",
        help="Directory where the report deliverables are written (default: ./reports).",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    print(f"m365-reports v{__version__}: collecting tenant data (source={args.source})...")
    try:
        data = collect(args.source)
    except Exception as exc:  # noqa: BLE001 - surface a clean CLI error
        print(f"error: {exc}", file=sys.stderr)
        return 2

    paths = write_reports(data, args.output, source=args.source)

    org = data.get("organization", {}).get("displayName", "unknown tenant")
    print(f"Report generated for: {org}")
    for name, path in paths.items():
        print(f"  {name:>10}: {Path(path).resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
