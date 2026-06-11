"""Render pandas DataFrames as AG Grid tables in Jupyter notebooks."""

import json
import uuid
from pathlib import Path
from typing import Any, Union

import pandas as pd
from IPython.display import HTML, display  # pyright: ignore[reportUnknownVariableType]
from itables.datatables_format import generate_encoder
from itables.downsample import downsample
from itables.javascript import replace_value

from .formatting import df_to_grid_args

__all__ = ["AG_GRID_CDN_URL", "show", "to_html_aggrid"]

AG_GRID_CDN_URL = "https://cdn.jsdelivr.net/npm/ag-grid-community@35.3.1/+esm"

# AG Grid columns are sortable and resizable by default
DEFAULT_GRID_OPTIONS: "dict[str, Any]" = {
    "pagination": True,
    "paginationPageSize": 20,
    "domLayout": "autoHeight",
    "defaultColDef": {"filter": True},
}

_WARNING_DIV = '<div class="pyaggrid-downsampling-warning">downsampling_warning</div>'


def _read_template() -> str:
    return (Path(__file__).parent / "html" / "aggrid_template.html").read_text(
        encoding="utf-8"
    )


def _script_safe(json_str: str) -> str:
    """Make a JSON string safe for inclusion in a <script> block.

    A cell value containing e.g. "</script>" must not terminate the script;
    "<\\/" is an equivalent JSON escape for "</".
    """
    return json_str.replace("</", "<\\/")


def to_html_aggrid(
    df: pd.DataFrame,
    *,
    max_rows: int = 0,
    max_columns: int = 0,
    max_bytes: Union[int, str] = "64KB",
    div_style: str = "width:100%;",
    **grid_options: Any,
) -> str:
    """Return an HTML snippet that renders the DataFrame as an AG Grid table.

    The snippet loads AG Grid Community as an ES module from jsdelivr,
    so an internet connection is required when the table is displayed.

    Args:
        df: the DataFrame to render.
        max_rows: maximum number of rows (0 = no limit).
        max_columns: maximum number of columns (0 = no limit).
        max_bytes: maximum size of the displayed data (0 = no limit).
        div_style: CSS style of the grid container div.
        **grid_options: additional AG Grid options (JSON-serializable only),
            merged over the defaults. See https://www.ag-grid.com/javascript-data-grid/grid-options/
    """
    df, downsampling_warning = downsample(
        df, max_rows=max_rows, max_columns=max_columns, max_bytes=max_bytes
    )
    data_json, column_defs = df_to_grid_args(df)

    options: "dict[str, Any]" = dict(DEFAULT_GRID_OPTIONS)
    options["columnDefs"] = column_defs
    options.update(grid_options)
    options_json = json.dumps(options, cls=generate_encoder(False), allow_nan=False)

    table_id = f"pyaggrid_{uuid.uuid4().hex}"

    html = _read_template()
    html = replace_value(html, "table_id", table_id, expected_count=2)
    html = replace_value(html, 'style="div_style"', f'style="{div_style}"')
    html = replace_value(
        html,
        "https://cdn.jsdelivr.net/npm/ag-grid-community/+esm",
        AG_GRID_CDN_URL,
    )
    html = replace_value(
        html, "let gridOptions = {};", f"let gridOptions = {_script_safe(options_json)};"
    )
    html = replace_value(html, "let data = [];", f"let data = {_script_safe(data_json)};")
    if downsampling_warning:
        html = replace_value(html, "downsampling_warning", downsampling_warning)
    else:
        html = replace_value(html, f"{_WARNING_DIV}\n", "")
    return html


def show(
    df: pd.DataFrame,
    *,
    max_rows: int = 0,
    max_columns: int = 0,
    max_bytes: Union[int, str] = "64KB",
    div_style: str = "width:100%;",
    **grid_options: Any,
) -> None:
    """Display the DataFrame as an AG Grid table in a notebook."""
    display(
        HTML(
            to_html_aggrid(
                df,
                max_rows=max_rows,
                max_columns=max_columns,
                max_bytes=max_bytes,
                div_style=div_style,
                **grid_options,
            )
        )
    )
