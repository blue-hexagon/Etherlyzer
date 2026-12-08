from dataclasses import dataclass
from io import StringIO

from etherlyzer.presentation.reporting.model import (
    Item,
    Report,
    ReportValue,
    Section,
    Table,
)


@dataclass(slots=True)
class RawRenderer:
    columns: tuple[str, ...] = ()
    keys: tuple[str, ...] = ()
    separator: str = "\t"
    section: str | None = None

    def render(self, report: Report) -> str:
        output = StringIO(newline="")

        for section in report.sections:
            self._render_section(section, output)

        return output.getvalue()

    def _render_section(
        self,
        section: Section,
        output: StringIO,
    ) -> None:
        matches = self.section is None or section.title == self.section

        for item in section.items:
            if isinstance(item, Section):
                self._render_section(item, output)

            elif matches and isinstance(item, Table):
                self._render_table(item, output)

            elif matches and isinstance(item, Item):
                self._render_item(item, output)

    def _render_table(
        self,
        table: Table,
        output: StringIO,
    ) -> None:
        if not self.columns:
            return

        if not all(column in table.columns for column in self.columns):
            return

        indices = [table.columns.index(col) for col in self.columns]

        for row in table.rows:
            output.write(
                self.separator.join(
                    str(row[idx]) if row[idx] is not None else ""
                    for idx in indices
                )
                + "\n"
            )

    def _render_item(
        self,
        item: Item,
        output: StringIO,
    ) -> None:
        if item.key in self.keys:
            self._write(item.value, output)

    def _write(
        self,
        value: ReportValue,
        output: StringIO,
    ) -> None:
        if value is not None:
            output.write(f"{value}\n")
