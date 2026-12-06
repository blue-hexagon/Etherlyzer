from __future__ import annotations

import argparse
from asyncio import sleep

from etherlyzer.application.cli.multiline_stdin import read_multiline
from etherlyzer.core.interpretation.mac import formatting
from etherlyzer.core.interpretation.mac.formatting import RecognizedMacFormat
from etherlyzer.core.interpretation.mac.validation import fix_typos_and_mark_invalid


def run(args: argparse.Namespace) -> int:
    fmt = None
    if args.linenumbers and not args.bulk:
        raise argparse.ArgumentError(None, "--linenumbers requires --bulk")
    if args.fmt:
        fmt: formatting.MacFormatRule = RecognizedMacFormat[
            RecognizedMacFormat.to_shout_case(args.fmt)
        ].value
    linenumber = 0

    macs = (
        read_multiline(linetype="MAC addresses", skip_empty_lines=False)
        if args.bulk
        else [args.mac]
    )
    padding = (
        len(
            str(len(macs)),
        )
        + 2
    )  # Decimal count + spacing

    for mac in macs:
        if args.linenumbers:
            linenumber += 1
            print(f"{linenumber}.".ljust(padding, " "), end="")
        if args.fix_typos:
            fix_typos_and_mark_invalid(mac)
        if fmt is not None:
            print(
                formatting.custom_format(
                    mac=mac,
                    separator=fmt.separator,
                    block_size=fmt.mac_block_size,
                    case=fmt.mac_case,
                )
            )
        else:
            print(
                formatting.custom_format(
                    mac=mac,
                    separator=args.separator,
                    block_size=args.block_size,
                    case=args.casing,
                )
            )

    return 0


def register(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    formats_help = "\n".join(
        f"          - {name}"
        for name in [
            RecognizedMacFormat.to_kebab_case(key) for key in RecognizedMacFormat.get_options()
        ]
    )

    parser = subparsers.add_parser(
        "format",
        help="Correct and normalize MAC address formatting.",
        description=(
            "Format MAC addresses using a selected separator, block size, and casing. "
            "Optional typo correction can repair supported character substitutions. "
            "This command formats input without performing MAC address validation."
        ),
        epilog=f"""\
        Available formats:\n{formats_help}

        Examples:
          etherlyzer format 001122334455
          etherlyzer format 001122334455 --fmt dotted-triplets-upper
          etherlyzer format 001122334455 -p . -s 4
          etherlyzer format O0:1i:22:33:44:s5 --fix-typos
          etherlyzer format -b --fmt hyphenated-triplets-lower
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument(
        "mac",
        nargs="?",
        help="MAC address to format.",
    )

    source.add_argument(
        "-b",
        "--bulk",
        action="store_true",
        help="Read multiple MAC addresses interactively.",
    )
    enum_formatter = parser.add_mutually_exclusive_group(required=False)
    enum_formatter.add_argument(
        "-m",
        "--fmt",
        help="Use a preconfigured format-configuration",
        metavar="FORMAT",
        choices=[
            RecognizedMacFormat.to_kebab_case(key) for key in RecognizedMacFormat.get_options()
        ],
    )
    parser.add_argument(
        "-l",
        "--linenumbers",
        action="store_true",
        help="Prefix output lines with their corresponding input line number.",
    )

    parser.add_argument(
        "-p",
        "--separator",
        type=str,
        default=":",
        help="Output separator: ':', '-', '.', or empty (default: ':').",
    )

    parser.add_argument(
        "-s",
        "--block-size",
        type=int,
        default=2,
        help="Number of hexadecimal characters per block (default: 2).",
    )

    parser.add_argument(
        "-c",
        "--casing",
        type=str,
        choices=["lower", "upper"],
        default="lower",
        help="Output hexadecimal casing (default: lower).",
    )

    parser.add_argument(
        "-f",
        "--fix-typos",
        action="store_true",
        help="Correct supported typo-like character substitutions before formatting.",
    )

    parser.set_defaults(func=run)
