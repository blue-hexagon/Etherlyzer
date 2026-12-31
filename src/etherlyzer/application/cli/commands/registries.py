from __future__ import annotations

import argparse
from textwrap import dedent

from etherlyzer.application.cli.fmt_helper import CLIHelpFormatter
from etherlyzer.application.services.registry import get_registry_entries
from etherlyzer.presentation.reporting.model import Report
from etherlyzer.presentation.reporting.renders import get_renderer


def run(args: argparse.Namespace) -> int:  # noqa; keep standard params.
    report = Report(sections=[get_registry_entries()])
    print(report.render(get_renderer("text")))
    return 0


def register(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "registries",
        help="Show local IEEE registry metadata and synchronization status.",
        description=(
            "Display metadata for the locally configured IEEE registries, "
            "including category, source, prefix size, retrieval time, and "
            "update interval."
        ),
        epilog=dedent(r"""
        ---
        ### Examples
        ```text
        etherlyzer registries
        ```
        """),
        formatter_class=CLIHelpFormatter,
    )

    parser.set_defaults(func=run)
