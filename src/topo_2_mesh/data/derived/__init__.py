"""Derived data products built from the raw DTMs.

This package is a placeholder for higher-level, processed datasets such as
filtered heightmaps, shaded-relief rasters, or precomputed meshes. Keeping
them under ``topo_2_mesh.data.derived`` makes it easy to reuse them across
notebooks and scripts.

Example:
    In a future workflow, you might load a processed raster like::

        from topo_2_mesh.data import derived
        # heights, transform = derived.some_processed_dtm.load()
"""
