"""Convert pandas DataFrames to the data and column definitions expected by AG Grid."""

from typing import Any

import pandas as pd
from itables.datatables_format import datatables_rows  # pyright: ignore[reportMissingTypeStubs,reportUnknownVariableType]
from itables.javascript import safe_reset_index  # pyright: ignore[reportMissingTypeStubs,reportUnknownVariableType]

__all__ = ["df_to_grid_args"]


def _show_index(df: pd.DataFrame) -> bool:
    """Show the index, unless it is a trivial RangeIndex without a name."""
    if isinstance(df.index, pd.MultiIndex):
        return True
    return df.index.name is not None or not isinstance(df.index, pd.RangeIndex)


def _header_name(col: object) -> str:
    """Flatten MultiIndex column names (grouped column headers might come later)."""
    if isinstance(col, tuple):
        parts: "list[str]" = [str(level) for level in col if str(level) != ""]  # pyright: ignore[reportUnknownVariableType,reportUnknownArgumentType]
        return " / ".join(parts)
    return str(col)


def df_to_grid_args(df: pd.DataFrame) -> "tuple[str, list[dict[str, Any]]]":
    """Return ``(data_json, column_defs)`` for the given DataFrame.

    ``data_json`` is a JSON array of row arrays (one value per column,
    in the same order as ``column_defs``), as produced by
    :func:`itables.datatables_format.datatables_rows`. Non-finite floats
    are encoded with the itables sentinels (``"___NaN___"`` etc.), which
    the HTML template translates back on the JavaScript side.

    ``column_defs`` uses positional field names ``c0``, ``c1``, ... so that
    duplicated, non-string, or dotted column names cannot confuse AG Grid;
    the actual column name is in ``headerName``.
    """
    if _show_index(df):
        df = safe_reset_index(df)  # pyright: ignore[reportUnknownVariableType]
    else:
        df = df.reset_index(drop=True)

    # No HTML escaping: AG Grid renders cell values as text, not HTML
    data_json: str = datatables_rows(df, escape_html=False)  # pyright: ignore[reportUnknownVariableType]

    column_defs: "list[dict[str, Any]]" = []
    for i, col in enumerate(df.columns):
        col_def: "dict[str, Any]" = {"field": f"c{i}", "headerName": _header_name(col)}
        if df.dtypes.iloc[i].kind in "iuf":
            col_def["type"] = "rightAligned"
            col_def["filter"] = "agNumberColumnFilter"
        column_defs.append(col_def)

    return data_json, column_defs
