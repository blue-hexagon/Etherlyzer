from __future__ import annotations

import argparse
import sys
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from textwrap import dedent

from etherlyzer.application.cli.commands.helper import CLIHelpFormatter
from etherlyzer.application.cli.commands.stdin_resolver import resolve_input, do_render
from etherlyzer.application.cli.multiline_stdin import read_multiline
from etherlyzer.application.services.mac import build_mac_registration
from etherlyzer.bootstrap import EtherlyzerContext, initialize_etherlyzer
from etherlyzer.core.interpretation.mac.classifier import get_mac_structure
from etherlyzer.core.interpretation.mac.inspection import (
    MacForm,
    MacIdentity,
    MacResolution,
    inspect,
)
from etherlyzer.core.interpretation.mac.normalization import normalize
from etherlyzer.domain.entry.mac import MACAllocationEntry
from etherlyzer.presentation.reporting.model import Item, Report, Section, Table
from etherlyzer.presentation.reporting.renders import get_render_choices, get_renderer


@dataclass(frozen=True, slots=True)
class MACTerminalLookupResult:
    line_number: int
    mac: str
    form: MacForm
    identity: MacIdentity
    resolution: MacResolution
    entry: MACAllocationEntry | None = None


def identify_bulk_lookups(
    context: EtherlyzerContext,
    values: Iterable[str],
    include_unsuccessful: bool = False,
) -> list[MACTerminalLookupResult]:
    results = []

    for line_number, mac in enumerate(values, start=1):
        mac = mac.strip()
        reason = inspect(get_mac_structure(mac), context)
        normalized = normalize(mac)
        entry = context.indexes.mac.lookup_inclusive_cid_and_group_allocation(mac)
        if entry is None:
            entry = context.indexes.identifier.lookup_with_ig_bit_cleared(normalized[:6])
        result = MACTerminalLookupResult(
            entry=entry,
            line_number=line_number,
            mac=mac,
            form=reason.form,
            resolution=reason.resolution,
            identity=reason.identity,
        )
        if result.entry is not None or include_unsuccessful:
            results.append(result)

    return results


def run(args: argparse.Namespace) -> int:
    context = initialize_etherlyzer()
    macs = resolve_input(args)
    report = Report()
    results = identify_bulk_lookups(
        context=context,
        values=macs,
        include_unsuccessful=True,
    )

    if not results:
        report.sections.append(
            Section(
                title="IEEE Assignment",
                items=[
                    Item(key="Results", value="No matches found."),
                ],
            )
        )
        return 0
    table = Table(
        columns=(
            "Line",
            "Input",
            "Registry",
            "Assignment",
            "Organization",
            "Form",
            "Identity",
            "Resolution",
        )
    )
    for result in results:
        if result.entry is None and args.preserve_bad_entries:
            table.append(
                result.line_number,
                result.mac,
                "-",
                "-",
                "-",
                result.form,
                result.identity,
                result.resolution,
            )

        elif result.entry is not None:
            table.append(
                result.line_number,
                result.mac,
                result.entry.registry,
                result.entry.assignment,
                result.entry.organization_name,
                result.form,
                result.identity,
                result.resolution,
            )

    report.sections.append(
        Section(
            items=[table],
        )
    )

    do_render(report, args, ("Organization",))
    return 0


def register(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "identify",
        help="Identify IEEE vendors and organizations for MAC addresses.",
        description=("Identify IEEE vendors and organizations for one or more MAC addresses."),
        epilog=dedent(r"""
            **Examples:**

            ```text
            etherlyzer identify 00:11:22:33:44:55   Look up a single MAC address
            etherlyzer identify -b                  Enter MAC addresses interactively
            etherlyzer identify -f .\macs.txt       Look up MAC addresses from a file
            etherlyzer identify -bp                 Include unsuccessful lookups
            ```
        """).strip(),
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

    output_group.add_argument(
        "-o",
        "--out-format",
        type=str,
        help="Select a format for the output",
        choices=get_render_choices(),
    )
    output_group.add_argument(
        "-p",
        "--preserve-bad-entries",
        action="store_true",
        help=".",
    )
    input_group.add_argument(
        "mac",
        nargs="?",
        help="MAC address to identify",
    )

    input_group.add_argument(
        "-f",
        "--file",
        type=Path,
        help="Read multiple MAC addresses from a file",
    )

    input_group.add_argument(
        "-b",
        "--bulk",
        action="store_true",
        help="Read multiple MAC addresses interactively",
    )

    parser.set_defaults(func=run)
