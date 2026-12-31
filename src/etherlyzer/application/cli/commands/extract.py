from __future__ import annotations

import argparse
from collections.abc import Iterator
from pathlib import Path
from textwrap import dedent

from etherlyzer.application.cli.fmt_helper import CLIHelpFormatter
from etherlyzer.application.cli.multiline_stdin import read_multiline
from etherlyzer.core.interpretation.mac import formatting
from etherlyzer.core.interpretation.mac.extraction import (
    ExtractedMacAddress,
    ExtractedMacPair,
    extract_file,
    extract_from_bytestream,
)


def run(args: argparse.Namespace) -> int:
    matches: Iterator[ExtractedMacAddress | ExtractedMacPair]

    if args.bulk:
        lines = read_multiline(
            linetype="text",
            skip_empty_lines=False,
        )
        data = "\n".join(lines).encode("utf-8")
        matches = extract_from_bytestream(data)
    else:
        matches = extract_file(args.file)

    seen: set[str] = set()
    count = 0

    for result in matches:
        addresses: tuple[str | None, ...]
        if isinstance(result, ExtractedMacPair):
            addresses = (result.src, result.dst)
            location = f"Packet {result.packet_number}"
        else:
            addresses = (result.addr,)
            location = f"Offset 0x{result.charstream_index:08X}"

        for address in addresses:
            if address is None:
                continue

            # Extraction already returns normalized addresses.
            if args.unique:
                if address in seen:
                    continue
                seen.add(address)

            formatted = formatting.custom_format(
                mac=address,
                separator=args.separator,
                block_size=args.block_size,
                case=args.casing,
            )

            if args.offsets:
                print(f"{location}  {formatted}")
            else:
                print(formatted)

            count += 1

    return 0 if count else 1


def register(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    parser = subparsers.add_parser(
        "extract",
        help="Extract MAC address candidates from text or binary files.",
        description=(
            "Extract MAC addresses from packet captures or hexadecimal "
            "representations embedded in text. Supports PCAP, PCAPNG, "
            "and arbitrary text files."
        ),
        epilog=dedent(r"""
            ---
            ### Examples

            ```text
              etherlyzer extract -f capture.txt
              etherlyzer extract -f capture.bin
              etherlyzer extract -b
              etherlyzer extract -f capture.txt -l
              etherlyzer extract -f capture.txt -u
              etherlyzer extract -f capture.txt -p . -s 4
              etherlyzer extract -f capture.txt -c upper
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

    output_group = parser.add_argument_group(
        "Output",
        "Control how results are rendered.",
    )
    ############################################################################

    input_group.add_argument(
        "-f",
        "--file",
        type=Path,
        help="Read and scan a text or binary file.",
    )

    input_group.add_argument(
        "-b",
        "--bulk",
        action="store_true",
        help="Read text interactively for MAC extraction.",
    )

    format_group.add_argument(
        "-l",
        "--offsets",
        action="store_true",
        help="Show byte offsets for text or packet numbers for packet captures.",
    )

    output_group.add_argument(
        "-u",
        "--unique",
        action="store_true",
        help="Only output the first occurrence of each MAC address.",
    )

    format_group.add_argument(
        "-p",
        "--separator",
        default=":",
        help="Output separator (default: ':').",
    )

    format_group.add_argument(
        "-s",
        "--block-size",
        type=int,
        default=2,
        help="Number of hexadecimal characters per block (default: 2).",
    )

    format_group.add_argument(
        "-c",
        "--casing",
        choices=["lower", "upper"],
        default="lower",
        help="Output casing (default: lower).",
    )

    parser.set_defaults(func=run)
