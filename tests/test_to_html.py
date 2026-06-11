"""Smoke tests for to_html_aggrid (aggrid.py)."""

import json
import re
import numpy as np
import pandas as pd
from pyaggrid.aggrid import AG_GRID_CDN_URL, to_html_aggrid


def test_output_contains_cdn_url() -> None:
    df = pd.DataFrame({"a": [1, 2]})
    html = to_html_aggrid(df)
    assert AG_GRID_CDN_URL in html


def test_output_contains_create_grid() -> None:
    df = pd.DataFrame({"a": [1]})
    html = to_html_aggrid(df)
    assert "createGrid" in html


def test_unique_id_appears_twice() -> None:
    df = pd.DataFrame({"a": [1]})
    html = to_html_aggrid(df)
    ids = re.findall(r"pyaggrid_[0-9a-f]+", html)
    assert len(ids) == 2
    assert ids[0] == ids[1]


def test_two_calls_produce_distinct_ids() -> None:
    df = pd.DataFrame({"a": [1]})
    html1 = to_html_aggrid(df)
    html2 = to_html_aggrid(df)
    id1 = re.findall(r"pyaggrid_[0-9a-f]+", html1)[0]
    id2 = re.findall(r"pyaggrid_[0-9a-f]+", html2)[0]
    assert id1 != id2


def test_user_kwarg_overrides_default() -> None:
    df = pd.DataFrame({"a": [1]})
    html = to_html_aggrid(df, pagination=False)
    # Extract the gridOptions JSON
    match = re.search(r"let gridOptions = (\{.*?\});", html, re.DOTALL)
    assert match is not None
    opts = json.loads(match.group(1))
    assert opts["pagination"] is False


def test_default_pagination_present() -> None:
    df = pd.DataFrame({"a": [1]})
    html = to_html_aggrid(df)
    match = re.search(r"let gridOptions = (\{.*?\});", html, re.DOTALL)
    assert match is not None
    opts = json.loads(match.group(1))
    assert opts["pagination"] is True


def test_script_tag_not_broken_by_script_in_cell_value() -> None:
    df = pd.DataFrame({"a": ["</script><script>alert(1)</script>"]})
    html = to_html_aggrid(df)
    # The literal string </script> must not appear unescaped inside the script block
    script_block = html.split("<script")[1]
    assert "</script>" not in script_block.split("</script>")[0]


def test_no_downsampling_warning_for_small_df() -> None:
    df = pd.DataFrame({"a": range(5)})
    html = to_html_aggrid(df)
    assert "pyaggrid-downsampling-warning" not in html


def test_downsampling_caps_rows_and_shows_warning() -> None:
    df = pd.DataFrame({"v": np.random.rand(200)})
    html = to_html_aggrid(df, max_rows=50)

    # itables downsample() returns a warning string embedded in the HTML
    assert "pyaggrid-downsampling-warning" in html
    assert "downsampled" in html.lower()
    # Fewer rows in data
    match = re.search(r"let data = (\[.*?\]);", html, re.DOTALL)
    assert match is not None
    rows = json.loads(match.group(1))
    assert len(rows) <= 50


def test_data_present_in_output() -> None:
    df = pd.DataFrame({"x": [42]})
    html = to_html_aggrid(df)
    assert "42" in html


def test_numpy_scalars_in_grid_options_serialize() -> None:
    df = pd.DataFrame({"a": [1]})
    # paginationPageSize as a numpy int should not raise
    html = to_html_aggrid(df, paginationPageSize=np.int64(10))
    assert "10" in html
