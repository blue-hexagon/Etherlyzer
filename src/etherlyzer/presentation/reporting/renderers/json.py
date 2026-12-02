import json
from dataclasses import dataclass

from etherlyzer.presentation.reporting.model import Item, Report, Section, Table

type JSONValue = str | int | float | bool | list[JSONValue] | dict[str, JSONValue] | None


@dataclass(slots=True)
class JSONRenderer:
    indentation: int = 2

    def render(self, report: Report) -> str:
        def serialize(node: Section | Item | Table) -> dict[str, JSONValue]:
            if isinstance(node, Item):
                return {
                    "implementation": "item",
                    "key": node.key,
                    "value": node.value,
                }

            if isinstance(node, Table):
                return {
                    "implementation": "table",
                    "columns": list(node.columns),
                    "rows": [list(row) for row in node.rows],
                }

            if isinstance(node, Section):
                return {
                    "implementation": "section",
                    "title": node.title,
                    "items": [serialize(child) for child in node.items],
                }

            raise TypeError(f"Unsupported report element: {type(node).__name__}")

        data = {"sections": [serialize(section) for section in report.sections]}

        return json.dumps(
            data,
            indent=self.indentation,
            ensure_ascii=False,
        )
