"""
Access to bundled raw DTM/DEM files.

This is intentionally tiny and geared towards notebooks, so you can do:

    import topo_2_mesh as t2m
    dtm = t2m.data.raw.porsvik_dtm1
    heights, transform = dtm.load()
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import rasterio
from rasterio.transform import Affine

from ...heightfield import HeightField

Array = np.ndarray


@dataclass(frozen=True)
class RawDTM:
    """Metadata and helpers for a raw DTM file bundled with the package.

    A ``RawDTM`` represents a single elevation raster on disk and exposes
    convenience methods for loading it into memory, inspecting its horizontal
    resolution, and quickly previewing a small central crop of the data.

    Example:
        >>> from topo_2_mesh.data.raw import porsvik_dtm1
        >>> dtm = porsvik_dtm1
        >>> heights, transform = dtm.load()
        >>> x_res, y_res = dtm.get_resolution()
        >>> preview = dtm.preview(size=64)
    """

    name: str
    path: Path
    description: str | None = None
    # Optional pixel resolution in horizontal units (e.g. meters).
    # If a single float is given, it is interpreted as (x_res, y_res).
    resolution: float | Tuple[float, float] | None = None

    def load(self) -> Tuple[Array, Affine]:
        """Load the DTM as a numpy array plus affine transform.

        The underlying GeoTIFF is opened with Rasterio, the single band is
        read as a masked array, then converted to a ``float64`` NumPy array
        with masked (nodata) values replaced by ``NaN``. The corresponding
        affine transform is returned alongside the data so you can map pixel
        indices to projected coordinates.

        Returns:
            Tuple[Array, Affine]: A tuple containing the 2D elevation array
            and the affine transform describing pixel-to-world mapping.

        Example:
            >>> from topo_2_mesh.data.raw import porsvik_dtm1
            >>> heights, transform = porsvik_dtm1.load()
            >>> heights.dtype
            dtype('float64')
        """
        with rasterio.open(self.path) as dataset:
            data: Array = dataset.read(1, masked=True).filled(np.nan)
            return data.astype("float64"), dataset.transform

    def to_heightfield(self) -> HeightField:
        """Convert this DTM into a :class:`HeightField` instance.

        This helper loads the underlying raster once and wraps the resulting
        height array and affine transform in a :class:`HeightField`, which
        exposes higher-level processing operations such as vertical
        exaggeration and block-averaging downsampling.

        Returns:
            HeightField: A height field representing this DTM.

        Example:
            >>> from topo_2_mesh.data.raw import porsvik_dtm1
            >>> hf = porsvik_dtm1.to_heightfield()
            >>> hf.heights.shape == porsvik_dtm1.load()[0].shape
            True
        """
        heights, transform = self.load()
        heights_array: Array = heights
        return HeightField(heights=heights_array, transform=transform)

    def get_resolution(self) -> Tuple[float, float]:
        """Return pixel resolution ``(x_res, y_res)`` in dataset units.

        The method first prefers an explicit ``resolution`` value defined on
        the instance. If that is not set, it inspects the GeoTIFF affine
        transform where ``a`` encodes pixel width and ``e`` (often negative
        for north-up images) encodes pixel height, and returns their absolute
        values.

        Returns:
            Tuple[float, float]: The horizontal resolution along the x and y
            axes, typically in meters for projected datasets.

        Example:
            >>> from topo_2_mesh.data.raw import porsvik_dtm1
            >>> porsvik_dtm1.get_resolution()
            (1.0, 1.0)
        """
        if isinstance(self.resolution, (int, float)):
            val: float = float(self.resolution)
            return val, val
        if isinstance(self.resolution, tuple):
            x, y = self.resolution
            return float(x), float(y)

        with rasterio.open(self.path) as dataset:
            t: Affine = dataset.transform
            # Typical affine: a = pixel width, e = pixel height (negative for north-up)
            return float(t.a), float(abs(t.e))

    def preview(self, size: int = 64) -> Array:
        """Return a small central crop of the height data.

        The full raster is loaded once via :meth:`load`, then a square crop
        of at most ``size x size`` pixels centered in the raster is computed.
        This is useful for quickly visualizing or inspecting a representative
        portion of the DEM in interactive environments such as notebooks.

        Args:
            size (int): The desired edge length of the square crop in pixels.
                The value is clipped to the raster dimensions and must be at
                least 1.

        Returns:
            Array: A 2D NumPy array representing the cropped height values.

        Example:
            >>> from topo_2_mesh.data.raw import porsvik_dtm1
            >>> preview = porsvik_dtm1.preview(size=64)
            >>> preview.shape
            (64, 64)
        """
        heights, _ = self.load()
        heights_array: Array = heights
        rows, cols = heights_array.shape

        cropped_size: int = max(1, size)
        cropped_size = min(cropped_size, rows, cols)

        row_center: int = rows // 2
        col_center: int = cols // 2

        half: int = cropped_size // 2
        r0: int = max(0, row_center - half)
        c0: int = max(0, col_center - half)
        r1: int = min(rows, r0 + cropped_size)
        c1: int = min(cols, c0 + cropped_size)

        return heights_array[r0:r1, c0:c1]


_THIS_DIR = Path(__file__).resolve().parent

# Concrete datasets ---------------------------------------------------------

porsvik_dtm1 = RawDTM(
    name="porsvik_dtm1",
    path=_THIS_DIR / "porsvik_dtm1.tif",
    description="Example DTM around Porsvik.",
    resolution=1.0,  # meters
)

# Lookup table so you can enumerate / pick by name if you want
ALL: Dict[str, RawDTM] = {
    "porsvik_dtm1": porsvik_dtm1,
}

__all__ = ["RawDTM", "porsvik_dtm1", "ALL"]
