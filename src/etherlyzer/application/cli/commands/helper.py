import argparse
import re
from textwrap import dedent


class CLIHelpFormatter(argparse.RawDescriptionHelpFormatter):
    """Render Markdown-compatible help as plain terminal text."""

    def _fill_text(
        self,
        text: str,
        width: int,
        indent: str,
    ) -> str:
        text = dedent(text).strip()

        # Remove fenced code block delimiters.
        text = re.sub(
            r"(?m)^[ \t]*```[^\n]*\n?",
            "",
            text,
        )

        # Remove Markdown emphasis.
        text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)

        return super()._fill_text(
            text.strip(),
            width,
            indent,
        )
