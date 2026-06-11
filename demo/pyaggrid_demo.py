# %% [markdown]
# # pyaggrid demo
#
# Run with: `pixi run jupyter lab` (requires a network connection for the AG Grid CDN).

# %%
import numpy as np
import pandas as pd

import pyaggrid

# %% [markdown]
# ## Basic table

# %%
df = pd.DataFrame(
    {
        "name": ["Alice", "Bob", "Charlie"],
        "score": [92.5, 87.0, 95.3],
        "passed": [True, True, True],
    }
)
pyaggrid.show(df)

# %% [markdown]
# ## Named index (shown as a leading column)

# %%
df_idx = pd.DataFrame(
    {"value": [10, 20, 30]},
    index=pd.Index(["x", "y", "z"], name="label"),
)
pyaggrid.show(df_idx)

# %% [markdown]
# ## Large table (pagination + downsampling at 64KB)

# %%
rng = np.random.default_rng(42)
df_large = pd.DataFrame(
    {
        "a": rng.standard_normal(1000),
        "b": rng.integers(0, 100, 1000),
        "c": [f"item_{i}" for i in range(1000)],
    }
)
pyaggrid.show(df_large)

# %% [markdown]
# ## Downsampling with explicit max_rows

# %%
pyaggrid.show(df_large, max_rows=50)

# %% [markdown]
# ## MultiIndex rows and columns

# %%
midx = pd.MultiIndex.from_product([["A", "B"], [1, 2]], names=["group", "id"])
mcols = pd.MultiIndex.from_tuples([("metrics", "mean"), ("metrics", "std")])
df_multi = pd.DataFrame(
    rng.standard_normal((4, 2)), index=midx, columns=mcols
)
pyaggrid.show(df_multi)

# %% [markdown]
# ## NaN, Inf, datetime mix

# %%
df_special = pd.DataFrame(
    {
        "float_with_nan": [1.5, float("nan"), 3.0, float("inf"), float("-inf")],
        "date": pd.to_datetime(["2024-01-01", None, "2024-06-15", "2024-12-31", None]),
        "text": ["hello", None, "<b>world</b>", "foo", "bar"],
    }
)
pyaggrid.show(df_special)

# %% [markdown]
# ## Fixed-height viewport

# %%
pyaggrid.show(df_large, domLayout="normal", div_style="height:400px;width:100%;")

# %% [markdown]
# ## Two grids in one cell (double-init guard test)

# %%
pyaggrid.show(df)
pyaggrid.show(df_idx)

# %% [markdown]
# ## Re-execute a cell (double-init guard)
#
# Run the cell below twice — the grid should render identically both times.

# %%
pyaggrid.show(df)

# %%
