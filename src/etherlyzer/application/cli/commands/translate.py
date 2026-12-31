from __future__ import annotations

import argparse
import sys
from enum import StrEnum
from pathlib import Path
from textwrap import dedent

from etherlyzer.application.cli.commands.stdin_resolver import resolve_input
from etherlyzer.application.cli.fmt_helper import CLIHelpFormatter
from etherlyzer.core.interpretation.mac import translation
from etherlyzer.core.interpretation.mac.normalization import MACFilterNormalizer
from etherlyzer.core.interpretation.mac.translation import get_arrlen_chwidth
from etherlyzer.exceptions import NormalizationError


class Status(StrEnum):
    OK = "OK"
    INVALID = "ERR"


REPRESENTATIONS = (
    "canonical",
    "bit_reversed",
    "hex",
    "decimal",
    "decimal_octets",
    "binary",
    "binary_raw",
    "hex_bytes",
    "bytes",
    "latin1",
    "all",
)

mac_filter_normalizer = MACFilterNormalizer(require_full_address=True)


def translate_to_all_representations(mac: str) -> tuple[dict[str, str], Status]:
    try:
        normalized = mac_filter_normalizer(mac).upper()
    except NormalizationError:
        return {}, Status.INVALID

    return (
        {
            "canonical": translation.to_canonical(normalized),
            "bit_reversed": translation.to_bit_reversed(normalized),
            "decimal": translation.to_decimal(normalized),
            "decimal_octets": translation.to_decimal_octets(normalized, padding=True),
            "binary": translation.to_binary(normalized),
            "binary_raw": translation.to_binary_raw(normalized),
            "hex": translation.to_hex(normalized),
            "hex_bytes": translation.to_hex_bytes(normalized),
            "bytes": translation.to_bytes(normalized),
            "latin1": translation.to_latin1(normalized),
        },
        Status.OK,
    )


def run(args: argparse.Namespace) -> int:
    if args.linenumbers and not args.bulk:
        print("error: --linenumbers requires --bulk", file=sys.stderr)
        return 2
    macs = resolve_input(args)

    padding = get_arrlen_chwidth(macs) + 1
    invalid_lines: list[int] = []
    for linenumber, mac in enumerate(macs, start=1):
        prefix = f"{linenumber}.".ljust(padding) if args.linenumbers else ""

        representations, status = translate_to_all_representations(mac)

        if args.to == "all" and status is not Status.INVALID:
            print(f"Line {linenumber}")
            print(f"  Input          : {mac}")
            for name, value in representations.items():
                label = name.replace("_", " ").title()
                print(f"  {label:<14} : {value}")

            if linenumber < len(macs):
                print()
        else:
            if status == Status.INVALID:
                invalid_lines.append(linenumber)
            else:
                print(f"{prefix} {representations[args.to]}")

    print()
    print(
        f"{len(invalid_lines)} invalid lines{':' if len(invalid_lines) > 0 else '!'} {', '.join([str(linum) for linum in invalid_lines])}"
    )

    return 0


def register(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    parser = subparsers.add_parser(
        "translate",
        help="Translate MAC addresses into different representations.",
        description=(
            "Translate MAC addresses into canonical, bit-reversed, "
            "hexadecimal, decimal, binary, or byte "
            "representations. Supports individual and bulk input."
        ),
        epilog=dedent(r"""
        ---
        ### Examples
        ```text
        etherlyzer translate 40:06:AF:F1:08:08
        etherlyzer translate 40:06:AF:F1:08:08 -t decimal_octets
        etherlyzer translate 40:06:AF:F1:08:08 -t binary
        etherlyzer translate 40:06:AF:F1:08:08 -t bit_reversed
        etherlyzer translate 40:06:AF:F1:08:08 -t hex_bytes
        etherlyzer translate -b
        etherlyzer translate -bl -t decimal
        etherlyzer translate -bl -t all
        ```
"""),
        formatter_class=CLIHelpFormatter,
    )

    input_group = parser.add_argument_group(
        "Input Sources",
        "Select how MAC addresses are supplied to the command.",
    )

    format_group = parser.add_argument_group(
        "Formatting",
        "Control the structure and representation of MAC addresses.",
    )

    correction_group = parser.add_argument_group(
        "Correction and Filtering",
        "Control how malformed and incomplete addresses are handled.",
    )

    output_group = parser.add_argument_group(
        "Output",
        "Control how results are rendered.",
    )
    ############################################################################

    input_group.add_argument(
        "mac",
        nargs="?",
        help="MAC address to translate.",
    )

    input_group.add_argument(
        "-b",
        "--bulk",
        action="store_true",
        help="Read multiple MAC addresses interactively.",
    )
    input_group.add_argument(
        "-f",
        "--file",
        type=Path,
        help="Read MAC addresses from a specified file.",
    )

    output_group.add_argument(
        "-l",
        "--linenumbers",
        action="store_true",
        help="Prefix output with the original input line number.",
    )
    correction_group.add_argument(
        "--parse-invalid-macs",
        action="store_true",
        help="Allow parsing of invalid MAC addresses (using semi-strict normalization).",
    )

    format_group.add_argument(
        "-t",
        "--to",
        choices=REPRESENTATIONS,
        default="all",
        metavar="FORMAT",
        help=("Target representation: " + ", ".join(REPRESENTATIONS) + " (default: all)."),
    )

    parser.set_defaults(func=run)
