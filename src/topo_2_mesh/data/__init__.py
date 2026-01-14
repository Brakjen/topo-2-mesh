"""
Helpers and bundled datasets.

Usage in a notebook, for example:

    import topo_2_mesh as t2m
    dtm = t2m.data.raw.porsvik_dtm1
    heights, transform = dtm.load()
"""

from . import raw

__all__ = ["raw"]
