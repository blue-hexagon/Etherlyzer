# Presentation

## Design

:::{note} A section's `items` can contain items, tables, and nested sections. This means a section can contain `items`
that consists of other sections. The recursive section relationship is omitted from the diagram for clarity.
:::

```{mermaid}
classDiagram
    direction TB

    class Report {
        +sections: list[Section] = []
        +previous_section: Section
        +render(selected: ReportRenderer) str
    }

    class ReportRenderer {
        <<Protocol>>
        +render(report: Report) str
    }

    class Section {
        +title: str | None = None
        +items: list[Item | Section | Table] = []
        +layout: Literal["default", "grid"] = "default"
        +legend: str | None = None
        +append(item: Item | Section | Table) None
    }

    class Item {
        +key: str
        +value: ReportValue
    }

    class Table {
        +columns: tuple[str, ...]
        +rows: list[tuple[ReportValue, ...]] = []
        +append(*values: ReportValue) None
    }

    Report ..> ReportRenderer : delegates to
    Report --> "0..*" Section : sections
    Section --> "0..*" Item
    Section --> "0..*" Table
    note for Item "ReportValue = str | int | float | bool | None."
```

`previous_section` is a read-only property. List fields receive a separate empty list for each instance through
`default_factory=list`.

## Library Reference

```{eval-rst}
.. autofunction:: etherlyzer.presentation.get_renderer
.. autoclass:: etherlyzer.presentation.reporting.model.ReportRenderer
   :members:
.. autotype:: etherlyzer.presentation.reporting.model.ReportValue
```

```{eval-rst}
.. autoclass:: etherlyzer.presentation.Report
   :undoc-members:
   :class-doc-from: both
   :members:
   :exclude-members: sections
```

```{eval-rst}
.. autoclass:: etherlyzer.presentation.Section
   :undoc-members:
   :class-doc-from: both
   :members:
   :exclude-members: title, items, layout, legend
```

```{eval-rst}
.. autoclass:: etherlyzer.presentation.Table
   :undoc-members:
   :class-doc-from: both
   :members:
   :exclude-members: key, value
```

```{eval-rst}
.. autoclass:: etherlyzer.presentation.Item
   :undoc-members:
   :class-doc-from: both
   :members:
   :exclude-members: key, value
```
