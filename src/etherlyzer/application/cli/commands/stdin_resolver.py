import argparse
import sys
from pathlib import Path

from etherlyzer.application.cli.multiline_stdin import read_multiline
from etherlyzer.presentation import Report, get_renderer
from etherlyzer.presentation.reporting.model import ReportRenderer
from etherlyzer.presentation.reporting.renderers.raw import RawRenderer


def resolve_input(args: argparse.Namespace, linetype: str = "MAC addresses") -> list[str]:
    # bulk
    if args.bulk:
        return read_multiline(
            linetype=linetype,
            skip_empty_lines=False,
        )
    # file
    if args.file is not None:
        path: Path = args.file
        return path.read_text(encoding="utf-8").splitlines()
    # ?
    if args.mac is not None:
        return [args.mac]
    # raw
    if not sys.stdin.isatty():
        return sys.stdin.read().splitlines()

    raise ValueError("No input source specified.")


def do_render(
    report: Report,
    args: argparse.Namespace,
    cols: tuple[str, ...] = (),
    keys: tuple[str, ...] = (),
    separator: str = "\t",
    section: str | None = None,
) -> None:
    """
    # format
    do_render(report, args, cols=("Output",))

    # identify
    do_render(report, args, cols=("Organization",))

    # Multiple columns
    do_render(
        report,
        args,
        cols=("Assignment", "Organization"),
        separator="\t",
    )

    # Specific section and columns
    do_render(
        report,
        args,
        cols=("Output",),
        section="formatting",
    )

    # Item-based projection
    do_render(
        report,
        args,
        keys=("Normalized", "Canonical"),
    )
    """
    output_format = args.out_format
    renderer: ReportRenderer
    if output_format is None:
        output_format = "text" if sys.stdout.isatty() else "raw"

    if output_format == "raw":
        renderer = RawRenderer(
            columns=cols,
            keys=keys,
            separator=separator,
            section=section,
        )
    else:
        renderer = get_renderer(output_format)

    print(
        report.render(renderer),
        end="" if output_format == "raw" else "\n",
    )
