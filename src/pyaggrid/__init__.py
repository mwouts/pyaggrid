from importlib.metadata import version

from .aggrid import show, to_html_aggrid

__version__ = version("pyaggrid")

__all__ = [
    "__version__",
    "show",
    "to_html_aggrid",
]
