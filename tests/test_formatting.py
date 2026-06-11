"""Tests for df_to_grid_args (formatting.py)."""

import json

import numpy as np
import pandas as pd
import pytest

from pyaggrid.formatting import df_to_grid_args


def _parse_data(data_json: str) -> list:  # type: ignore[type-arg]
    return json.loads(data_json)


# ---------------------------------------------------------------------------
# Index handling
# ---------------------------------------------------------------------------


def test_trivial_range_index_not_shown() -> None:
    df = pd.DataFrame({"a": [1, 2]})
    data_json, col_defs = df_to_grid_args(df)
    assert len(col_defs) == 1
    assert col_defs[0]["field"] == "c0"
    assert col_defs[0]["headerName"] == "a"


def test_named_index_shown() -> None:
    df = pd.DataFrame({"a": [1, 2]}, index=pd.Index([10, 20], name="idx"))
    _, col_defs = df_to_grid_args(df)
    assert len(col_defs) == 2
    assert col_defs[0]["headerName"] == "idx"
    assert col_defs[1]["headerName"] == "a"


def test_unnamed_non_range_index_shown() -> None:
    df = pd.DataFrame({"a": [1, 2]}, index=pd.Index([10, 20]))
    _, col_defs = df_to_grid_args(df)
    assert len(col_defs) == 2
    assert col_defs[0]["headerName"] == "index"


def test_multiindex_rows_shown() -> None:
    df = pd.DataFrame(
        {"v": [1, 2]},
        index=pd.MultiIndex.from_tuples([("A", 1), ("B", 2)], names=["L1", "L2"]),
    )
    _, col_defs = df_to_grid_args(df)
    assert len(col_defs) == 3
    assert col_defs[0]["headerName"] == "L1"
    assert col_defs[1]["headerName"] == "L2"
    assert col_defs[2]["headerName"] == "v"


# ---------------------------------------------------------------------------
# Column name handling
# ---------------------------------------------------------------------------


def test_duplicate_column_names_get_distinct_fields() -> None:
    df = pd.DataFrame([[1, 2], [3, 4]], columns=["x", "x"])
    _, col_defs = df_to_grid_args(df)
    assert col_defs[0]["field"] == "c0"
    assert col_defs[1]["field"] == "c1"
    assert col_defs[0]["headerName"] == "x"
    assert col_defs[1]["headerName"] == "x"


def test_multiindex_columns_flattened() -> None:
    df = pd.DataFrame(
        [[1, 2]],
        columns=pd.MultiIndex.from_tuples([("A", "x"), ("B", "y")]),
    )
    _, col_defs = df_to_grid_args(df)
    assert col_defs[0]["headerName"] == "A / x"
    assert col_defs[1]["headerName"] == "B / y"


# ---------------------------------------------------------------------------
# Value serialization
# ---------------------------------------------------------------------------


def test_nan_encoded_as_sentinel() -> None:
    df = pd.DataFrame({"v": [1.0, float("nan"), 3.0]})
    data_json, _ = df_to_grid_args(df)
    rows = _parse_data(data_json)
    assert rows[1][0] == "___NaN___"
    assert rows[0][0] == 1.0
    assert rows[2][0] == 3.0


def test_inf_encoded_as_sentinel() -> None:
    df = pd.DataFrame({"v": [float("inf"), float("-inf")]})
    data_json, _ = df_to_grid_args(df)
    rows = _parse_data(data_json)
    assert rows[0][0] == "___Infinity___"
    assert rows[1][0] == "___-Infinity___"


def test_numpy_integers_serialize() -> None:
    df = pd.DataFrame({"v": np.array([1, 2, 3], dtype=np.int32)})
    data_json, _ = df_to_grid_args(df)
    rows = _parse_data(data_json)
    assert rows[0][0] == 1


def test_datetime_serialized() -> None:
    df = pd.DataFrame({"d": pd.to_datetime(["2024-01-01", "2024-06-15"])})
    data_json, _ = df_to_grid_args(df)
    rows = _parse_data(data_json)
    assert isinstance(rows[0][0], str)
    assert "2024" in rows[0][0]


def test_nat_serialized_as_none_or_string() -> None:
    df = pd.DataFrame({"d": pd.to_datetime([None, "2024-01-01"])})
    data_json, _ = df_to_grid_args(df)
    rows = _parse_data(data_json)
    # NaT should not cause a JSON error; null or a string are both acceptable
    assert rows[0][0] is None or isinstance(rows[0][0], str)


# ---------------------------------------------------------------------------
# columnDef types
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "dtype",
    [
        "int64",
        "float64",
        "uint32",
    ],
)
def test_numeric_dtype_gets_number_filter(dtype: str) -> None:
    df = pd.DataFrame({"v": pd.array([1, 2], dtype=dtype)})
    _, col_defs = df_to_grid_args(df)
    assert col_defs[0].get("filter") == "agNumberColumnFilter"
    assert col_defs[0].get("type") == "rightAligned"


def test_string_dtype_has_no_number_filter() -> None:
    df = pd.DataFrame({"v": ["a", "b"]})
    _, col_defs = df_to_grid_args(df)
    assert col_defs[0].get("filter") != "agNumberColumnFilter"
    assert col_defs[0].get("type") != "rightAligned"
