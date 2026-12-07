import csv
from dataclasses import dataclass
from io import StringIO

from etherlyzer.config.knobs import etherlyzer_knobs, EtherlyzerKnobs
from etherlyzer.presentation.reporting.model import (
    Item,
    Report,
    ReportValue,
    Section,
    Table,
)


@dataclass(slots=True)
class CSVRenderer:
    delimiter: str = etherlyzer_knobs.field_separator
    pivot: bool = etherlyzer_knobs.expand_csv_output  # Toggles pivoting on key-value pairs (expands columns)

    def render(self, report: Report) -> str:
        output = StringIO(newline="")
        writer = csv.writer(
            output,
            delimiter=self.delimiter,
            lineterminator="\n",
        )

        metadata_columns = ("section_path", "table_index", "row_index")
        value_columns: dict[str, None] = {}
        wide_rows: list[dict[str, ReportValue]] = []

        if not self.pivot:
            writer.writerow((*metadata_columns, "column_index", "key", "value"))

        def emit(
            section_path: str,
            table_index: int | str,
            row_index: int | str,
            columns: tuple[str, ...],
            values: tuple[ReportValue, ...],
        ) -> None:
            pairs = tuple(zip(columns, values, strict=True))

            if not self.pivot:
                for column_index, (key, value) in enumerate(pairs, start=1):
                    writer.writerow(
                        (
                            section_path,
                            table_index,
                            row_index,
                            column_index if table_index != "" else "",
                            key,
                            value,
                        )
                    )
                return

            record: dict[str, ReportValue] = {
                "section_path": section_path,
                "table_index": table_index,
                "row_index": row_index,
            }

            for key, value in pairs:
                if key in record:
                    raise ValueError(
                        f"Cannot pivot column {key!r} in section "
                        f"{section_path!r}: duplicate column name "
                        "or conflict with a metadata column"
                    )

                record[key] = value
                value_columns.setdefault(key, None)

            wide_rows.append(record)

        def recurse(section: Section, path: tuple[str, ...]) -> None:
            current_path = path if section.title is None else (*path, section.title)
            section_path = " / ".join(current_path)
            table_index = 0

            # In pivot mode, direct Items form one record per section.
            items = (
                [child for child in section.items if isinstance(child, Item)] if self.pivot else []
            )
            items_emitted = False

            for child in section.items:
                if isinstance(child, Section):
                    recurse(child, current_path)

                elif isinstance(child, Item):
                    if self.pivot:
                        if items_emitted:
                            continue

                        emit(
                            section_path,
                            "",
                            "",
                            tuple(item.key for item in items),
                            tuple(item.value for item in items),
                        )
                        items_emitted = True
                    else:
                        emit(
                            section_path,
                            "",
                            "",
                            (child.key,),
                            (child.value,),
                        )

                elif isinstance(child, Table):
                    table_index += 1

                    for row_index, row in enumerate(child.rows, start=1):
                        emit(
                            section_path,
                            table_index,
                            row_index,
                            child.columns,
                            row,
                        )

                else:
                    raise TypeError(f"Unsupported report element: {type(child).__name__}")

        for section in report.sections:
            recurse(section, ())

        if self.pivot:
            headers = (*metadata_columns, *value_columns)
            writer.writerow(headers)
            writer.writerows(
                tuple(record.get(column, "") for column in headers) for record in wide_rows
            )

        return output.getvalue()
