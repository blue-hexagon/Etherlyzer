from __future__ import annotations

import argparse
from pathlib import Path
from time import sleep

from etherlyzer import normalize, normalize_strict
from etherlyzer.application.cli.multiline_stdin import read_multiline
from etherlyzer.core.interpretation.mac import formatting
from etherlyzer.core.interpretation.mac.formatting import RecognizedMacFormat
from etherlyzer.core.interpretation.mac.validation import (
    MACValidator,
    fix_typos_and_mark_invalid,
    mark_invalid,
)
from etherlyzer.presentation import Report, Section, Table
from etherlyzer.presentation.reporting.renders import get_render_choices, get_renderer


def run(args: argparse.Namespace) -> int:
    if args.bulk:
        macs = read_multiline(
            linetype="MAC addresses",
            skip_empty_lines=False,
        )
    elif args.file:
        macs = args.file.read_text(encoding="utf-8").splitlines()
    else:
        macs = [args.mac]

    has_custom_format = any(
        value is not None for value in (args.separator, args.block_size, args.casing)
    )
    if args.fmt and not has_custom_format:
        fmt: formatting.MacFormatRule = RecognizedMacFormat[
            RecognizedMacFormat.to_shout_case(args.fmt)
        ].value
    else:
        fmt = formatting.MacFormatRule(
            mac_block_size=args.block_size if args.block_size else 0,
            mac_case=args.casing if args.casing else "lower",
            separator=args.separator if args.separator else "",
        )

    table = Table(
        columns=(
            "Line",
            "Input",
            "Output",
            "Validity",
            "Validation Mask",
        )
    )

    for idx, mac in enumerate(macs, start=1):
        running_mac = mac

        is_complete = False
        status = "Invalid"
        if args.fix_typos:
            marked_mac = mark_invalid(mac)
            running_mac = fix_typos_and_mark_invalid(mac)
            if len(normalize(running_mac)) == 12 and "~" in marked_mac:
                is_complete = True
                status = "OK (corrected)"
        elif len(normalize(running_mac)) == 12:
            is_complete = "OK"

        _, valmask = MACValidator.validate(mac)
        running_mac = formatting.custom_format(
            mac=running_mac,
            separator=fmt.separator,
            block_size=fmt.mac_block_size,
            case=fmt.mac_case,
        )
        if bool(MACValidator.mask_is_valid(valmask)):
            status = "OK"
        if args.skip_incomplete and not is_complete:
            continue

        table.append(
            idx,
            mac,
            running_mac,
            status,
            valmask.replace("v", "_"),
        )
    report = Report(
        [
            Section(
                title="formatting",
                items=[table],
            ),
        ],
    )
    print(report.render(get_renderer(args.out_format if args.out_format else "text")))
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
          etherlyzer format -b --fmt normalized-lower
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
    source.add_argument(
        "-f",
        "--file",
        type=Path,
        help="Read MAC addresses from a specified file.",
    )
    parser.add_argument(
        "--fmt",
        help="Use a preconfigured format-configuration",
        metavar="FORMAT",
        choices=[
            RecognizedMacFormat.to_kebab_case(key) for key in RecognizedMacFormat.get_options()
        ],
    )
    parser.add_argument(
        "-o",
        "--out-format",
        type=str,
        help="Select a format for the output",
        choices=get_render_choices(),
    )
    parser.add_argument(
        "-S",
        "--skip-incomplete",
        action="store_true",
        default=False,
        help="Include incomplete MAC adresses whose length != 12",
    )

    parser.add_argument(
        "-p",
        "--separator",
        type=str,
        help="Output separator: ':', '-', '.', or empty (default: ':').",
    )

    parser.add_argument(
        "-s",
        "--block-size",
        type=int,
        help="Number of hexadecimal characters per block (default: 2).",
    )

    parser.add_argument(
        "-c",
        "--casing",
        type=str,
        choices=["lower", "upper"],
        help="Output hexadecimal casing (default: lower).",
    )

    parser.add_argument(
        "--fix-typos",
        action="store_true",
        help="Correct supported typo-like character substitutions before formatting.",
    )

    parser.set_defaults(func=run)
