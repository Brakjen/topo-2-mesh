"""Height field utilities for terrain processing.

This module defines :class:`HeightField`, an in-memory representation of a
single-band elevation raster plus its affine transform. It provides methods
for vertical exaggeration and block-averaging downsampling, which are common
operations when preparing DEMs for 3D rendering workflows.

Example:
    >>> from pathlib import Path
    >>> from topo_2_mesh.data.raw import porsvik_dtm1
    >>> from topo_2_mesh.heightfield import HeightField
    >>> heights, transform = porsvik_dtm1.load()
    >>> hf = HeightField(heights=heights, transform=transform)
    >>> hf_exaggerated = hf.with_exaggeration(2.0)
    >>> hf_coarse = hf_exaggerated.downsample_average(factor=10)
"""

from __future__ import annotations

from dataclasses import dataclass

from typing import Tuple

import numpy as np
from rasterio.transform import Affine

Array = np.ndarray


@dataclass(frozen=True)
class HeightField:
    """In-memory height field and georeferencing.

    A height field couples a 2D array of elevation samples with an affine
    transform that describes how pixel indices map to world coordinates. The
    methods on this class perform purely numerical operations and keep the
    transform in sync with any resampling.

    Example:
        >>> from topo_2_mesh.data.raw import porsvik_dtm1
        >>> from topo_2_mesh.heightfield import HeightField
        >>> heights, transform = porsvik_dtm1.load()
        >>> hf = HeightField(heights=heights, transform=transform)
        >>> hf_scaled = hf.with_exaggeration(1.5)
        >>> hf_decimated = hf_scaled.downsample_average(factor=8)
    """

    heights: Array
    transform: Affine

    def with_exaggeration(self, factor: float) -> "HeightField":
        """Return a copy with vertical exaggeration applied.

        The heights are multiplied by the given factor while the affine
        transform is left unchanged. This is typically used to make otherwise
        subtle terrain features more dramatic for visualization or rendering.

        Args:
            factor (float): Multiplicative scaling factor for the vertical
                dimension. Values greater than 1 exaggerate relief; values
                between 0 and 1 compress it.

        Returns:
            HeightField: A new height field with scaled elevation values.

        Example:
            >>> hf_scaled = hf.with_exaggeration(2.0)
            >>> float(hf_scaled.heights[0, 0]) == float(hf.heights[0, 0] * 2.0)
            True
        """
        heights_scaled: Array = self.heights * factor
        return HeightField(heights=heights_scaled, transform=self.transform)

    def downsample_average(self, factor: int) -> "HeightField":
        """Return a block-averaged, downsampled copy of the height field.

        The array is downsampled by aggregating non-overlapping ``factor x
        factor`` blocks using a ``NaN``-aware mean. Any trailing pixels that
        do not form a complete block on the right or bottom edges are
        discarded. The affine transform is adjusted so that the new pixel
        size is scaled by ``factor`` in both directions while the origin is
        preserved.

        Args:
            factor (int): Integer block size to aggregate over. A value of 1
                returns the original height field. Values less than 1 raise a
                ``ValueError``.

        Returns:
            HeightField: A new, downsampled height field. If the requested
            factor is larger than the raster dimensions, the original height
            field is returned unchanged.

        Example:
            >>> hf_coarse = hf.downsample_average(factor=4)
            >>> hf_coarse.heights.shape[0] <= hf.heights.shape[0] // 4
            True
        """
        if factor < 1:
            raise ValueError("factor must be >= 1")
        if factor == 1:
            return self

        heights_array: Array = self.heights
        rows, cols = heights_array.shape

        block: int = factor
        new_rows: int = rows // block
        new_cols: int = cols // block
        if new_rows == 0 or new_cols == 0:
            return self

        trimmed: Array = heights_array[: new_rows * block, : new_cols * block]
        reshaped: Array = trimmed.reshape(new_rows, block, new_cols, block)

        with np.errstate(invalid="ignore"):
            downsampled: Array = np.nanmean(reshaped, axis=(1, 3))

        new_transform: Affine = Affine(
            self.transform.a * block,
            self.transform.b * block,
            self.transform.c,
            self.transform.d * block,
            self.transform.e * block,
            self.transform.f,
        )

        return HeightField(heights=downsampled, transform=new_transform)


__all__: Tuple[str, ...] = ("HeightField",)

