from __future__ import annotations

import argparse
from textwrap import dedent

from etherlyzer import __version__
from etherlyzer.application.cli.commands import (
    extract,
    format,
    identify,
    registries,
    synchronize,
    translate,
)
from etherlyzer.application.cli.commands.inspect import registration
from etherlyzer.application.cli.fmt_helper import CLIHelpFormatter
from etherlyzer.config.knobs import etherlyzer_knobs


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="etherlyzer",
        description=(
            "EtherLyzer - Ethernet identifier lookup, validation, formatting, "
            "and IEEE registry analysis toolkit."
        ),
        epilog=dedent(r"""
        ---
        ### Examples
        ```text
          etherlyzer identify 00:11:22:33:44:55
          etherlyzer inspect 00:11:22:33:44:55
          etherlyzer format 001122334455
          etherlyzer registries
          etherlyzer sync
        ```
        Run `etherlyzer <command> --help` for command-specific options and examples.
        """),
        formatter_class=CLIHelpFormatter,
    )

    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version=f"EtherLyzer {__version__}",
        help="Show the installed EtherLyzer version and exit.",
    )

    subparsers = parser.add_subparsers(
        title="Commands",
        metavar="COMMAND",
        required=True,
    )

    identify.register(subparsers)
    format.register(subparsers)
    registration.register(subparsers)
    registries.register(subparsers)
    synchronize.register(subparsers)
    extract.register(subparsers)
    translate.register(subparsers)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        exit_code: int = int(args.func(args))
        return exit_code

    except KeyboardInterrupt:
        print("\nInterrupted.")
        return 130

    except Exception as exc:
        print(f"Error: {exc}")
        if etherlyzer_knobs.debug_etherlyzer:
            raise
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
