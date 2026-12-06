# import pandas as pd
#
#
# def process():
#     data = pd.read_csv(
#         "report.csv",
#         sep=";",
#         dtype=str,
#         keep_default_na=False,
#     )
#
#     identity = ["section_path", "table_index", "row_index"]
#
#     # Preserve the original table's column order.
#     column_order = (
#         data.assign(column_index=data["column_index"].astype(int))
#         .sort_values("column_index")["key"]
#         .drop_duplicates()
#         .tolist()
#     )
#
#     wide = (
#         data.pivot(
#             index=identity,
#             columns="key",
#             values="value",
#         )
#         .reindex(columns=column_order)
#         .rename_axis(columns=None)
#         .reset_index()
#     )
#
#     wide.to_csv("report_wide.csv", sep=";", index=False)
