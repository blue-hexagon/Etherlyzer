from __future__ import annotations

import argparse
from pathlib import Path
from textwrap import dedent

from etherlyzer.application.cli.commands.stdin_resolver import do_render, resolve_input
from etherlyzer.application.cli.fmt_helper import CLIHelpFormatter
from etherlyzer.core.interpretation.mac import formatting
from etherlyzer.core.interpretation.mac.formatting import RecognizedMacFormat
from etherlyzer.core.interpretation.mac.normalization import filter_hex
from etherlyzer.core.interpretation.mac.validation import (
    MACValidator,
    fix_typos_and_mark_invalid,
    mark_invalid,
)
from etherlyzer.presentation import Report, Section, Table
from etherlyzer.presentation.reporting.renders import get_render_choices


def run(args: argparse.Namespace) -> int:
    macs = resolve_input(args)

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
            if len(filter_hex(running_mac)) == 12 and "~" in marked_mac:
                is_complete = True
                status = "OK (corrected)"
        elif len(filter_hex(running_mac)) == 12:
            is_complete = True
            status = "OK"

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
    do_render(report, args, ("Output",))
    return 0


def register(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    formats_help = "\n".join(
        f"- {name}"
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
        epilog=dedent(rf"""
        **Available formats:**
        {formats_help}

        **Examples:**
        ```text
          etherlyzer format 001122334455
          etherlyzer format 001122334455 --fmt dotted-triplets-upper
          etherlyzer format 001122334455 -p . -s 4
          etherlyzer format O0:1i:22:33:44:s5 --fix-typos
          etherlyzer format -b --fmt hyphenated-triplets-lower
          etherlyzer format -b --fmt normalized-lower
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
        help="MAC address to format.",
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
    format_group.add_argument(
        "--fmt",
        help="Use a preconfigured format-configuration",
        metavar="FORMAT",
        choices=[
            RecognizedMacFormat.to_kebab_case(key) for key in RecognizedMacFormat.get_options()
        ],
    )
    format_group.add_argument(
        "-o",
        "--out-format",
        type=str,
        help="Select a format for the output",
        choices=get_render_choices(),
    )
    format_group.add_argument(
        "-S",
        "--skip-incomplete",
        action="store_true",
        default=False,
        help="Include incomplete MAC adresses whose length != 12",
    )

    output_group.add_argument(
        "-p",
        "--separator",
        type=str,
        help="Output separator: ':', '-', '.', or empty (default: ':').",
    )

    output_group.add_argument(
        "-s",
        "--block-size",
        type=int,
        help="Number of hexadecimal characters per block (default: 2).",
    )

    output_group.add_argument(
        "-c",
        "--casing",
        type=str,
        choices=["lower", "upper"],
        help="Output hexadecimal casing (default: lower).",
    )

    correction_group.add_argument(
        "--fix-typos",
        action="store_true",
        help="Correct supported typo-like character substitutions before formatting.",
    )

    parser.set_defaults(func=run)
