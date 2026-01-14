"""Mesh utilities for converting height fields to triangle meshes.

The central functions here convert a :class:`HeightField` into a simple
triangle mesh suitable for exporting to Blender-friendly formats. Coordinate
centering is handled explicitly so that imported meshes are positioned near
the origin in Blender.

Example:
    >>> from topo_2_mesh.data.raw import porsvik_dtm1
    >>> from topo_2_mesh.heightfield import HeightField
    >>> from topo_2_mesh.mesh import Mesh, heightfield_to_mesh
    >>> heights, transform = porsvik_dtm1.load()
    >>> hf = HeightField(heights=heights, transform=transform)
    >>> mesh = heightfield_to_mesh(hf, center=True)
    >>> mesh.vertices.shape[1]
    3
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple
import numpy as np
from rasterio.transform import Affine

from .heightfield import HeightField

Array = np.ndarray


@dataclass(frozen=True)
class Mesh:
    """Triangle mesh with vertices and faces.

    Vertices are stored as an ``(N, 3)`` array of ``(x, y, z)`` coordinates.
    Faces are stored as an ``(M, 3)`` integer array of vertex indices forming
    triangles.

    Example:
        >>> from numpy import array
        >>> vertices = array([[0.0, 0.0, 0.0],
        ...                   [1.0, 0.0, 0.0],
        ...                   [0.0, 1.0, 0.0]])
        >>> faces = array([[0, 1, 2]], dtype="int32")
        >>> mesh = Mesh(vertices=vertices, faces=faces)
        >>> mesh.vertices.shape
        (3, 3)
    """

    vertices: Array
    faces: Array


def heightfield_to_mesh(heightfield: HeightField, *, center: bool = True) -> Mesh:
    """Convert a :class:`HeightField` into a triangle mesh.

    The height field's affine transform is used to generate a regular grid of
    ``(x, y)`` coordinates, and the height values form the ``z`` component.
    Each 2x2 pixel block becomes two triangles. Optionally, the resulting
    mesh is centered by subtracting the mean vertex position so that it is
    positioned near the origin, which simplifies working with it in Blender.

    Args:
        heightfield (HeightField): The source height field to convert.
        center (bool): If ``True``, subtracts the mean of all vertex
            coordinates from each vertex so that the mesh is centered around
            the origin.

    Returns:
        Mesh: A triangle mesh whose vertices and faces are derived from the
        height field.

    Raises:
        ValueError: If the height field is smaller than 2x2 cells.

    Example:
        >>> from topo_2_mesh.data.raw import porsvik_dtm1
        >>> from topo_2_mesh.heightfield import HeightField
        >>> heights, transform = porsvik_dtm1.load()
        >>> hf = HeightField(heights=heights, transform=transform)
        >>> mesh = heightfield_to_mesh(hf, center=True)
        >>> mesh.vertices.shape[1]
        3
    """
    heights_array: Array = heightfield.heights
    rows, cols = heights_array.shape
    if rows < 2 or cols < 2:
        raise ValueError("Need at least a 2x2 height field to build a mesh.")

    transform: Affine = heightfield.transform

    row_indices: Array = np.arange(rows)
    col_indices: Array = np.arange(cols)
    col_grid, row_grid = np.meshgrid(col_indices, row_indices)

    xs: Array = transform.c + transform.a * col_grid + transform.b * row_grid
    ys: Array = transform.f + transform.d * col_grid + transform.e * row_grid

    vertices: Array = np.column_stack((xs.ravel(), ys.ravel(), heights_array.ravel()))

    faces_list: List[Tuple[int, int, int]] = []
    for row_index in range(rows - 1):
        for col_index in range(cols - 1):
            v0: int = row_index * cols + col_index
            v1: int = v0 + 1
            v2: int = v0 + cols
            v3: int = v2 + 1
            faces_list.append((v0, v2, v1))
            faces_list.append((v1, v2, v3))

    faces_array: Array = np.asarray(faces_list, dtype=np.int32)

    if center:
        mean_xyz: Array = vertices.mean(axis=0)
        centered_vertices: Array = vertices - mean_xyz
        vertices = centered_vertices

    return Mesh(vertices=vertices, faces=faces_array)


def write_obj(mesh: Mesh, path: Path | str) -> Path:
    """Write a :class:`Mesh` to a Wavefront OBJ file.

    The exporter writes one ``v x y z`` line per vertex and one ``f i j k``
    line per triangle, using 1-based vertex indices as required by the OBJ
    format. No materials or texture coordinates are emitted, which keeps the
    output focused on bare terrain geometry for Blender.

    Args:
        mesh (Mesh): The mesh to export.
        path (Path | str): Destination file path on disk. Any parent
            directories must already exist.

    Returns:
        Path: The resolved path of the written OBJ file.

    Example:
        >>> from topo_2_mesh.data.raw import porsvik_dtm1
        >>> from topo_2_mesh.heightfield import HeightField
        >>> from topo_2_mesh.mesh import heightfield_to_mesh, write_obj
        >>> heights, transform = porsvik_dtm1.load()
        >>> hf = HeightField(heights=heights, transform=transform)
        >>> mesh = heightfield_to_mesh(hf, center=True)
        >>> obj_path = write_obj(mesh, "porsvik.obj")
        >>> obj_path.suffix
        '.obj'
    """
    path_obj: Path = Path(path)
    vertices_array: Array = mesh.vertices
    faces_array: Array = mesh.faces

    lines: List[str] = []
    for vertex in vertices_array:
        x: float = float(vertex[0])
        y: float = float(vertex[1])
        z: float = float(vertex[2])
        lines.append(f"v {x:.6f} {y:.6f} {z:.6f}\n")

    for face in faces_array:
        i: int = int(face[0]) + 1
        j: int = int(face[1]) + 1
        k: int = int(face[2]) + 1
        lines.append(f"f {i} {j} {k}\n")

    path_obj.write_text("".join(lines), encoding="utf-8")
    return path_obj


def _mesh_to_obj(self: Mesh, path: Path | str) -> Path:
    """Export this :class:`Mesh` instance to a Wavefront OBJ file.

    This helper is attached to :class:`Mesh` for convenience so that code can
    call ``mesh.to_obj(\"terrain.obj\")`` instead of using
    :func:`write_obj` directly. The implementation delegates to
    :func:`write_obj` so all OBJ writing logic is kept in one place.

    Args:
        path (Path | str): Destination OBJ file path.

    Returns:
        Path: The resolved path of the written OBJ file.

    Example:
        >>> from topo_2_mesh.data.raw import porsvik_dtm1
        >>> from topo_2_mesh.heightfield import HeightField
        >>> from topo_2_mesh.mesh import heightfield_to_mesh
        >>> heights, transform = porsvik_dtm1.load()
        >>> hf = HeightField(heights=heights, transform=transform)
        >>> mesh = heightfield_to_mesh(hf, center=True)
        >>> obj_path = mesh.to_obj("porsvik.obj")
        >>> obj_path.is_file()
        True
    """
    return write_obj(self, path)


setattr(Mesh, "to_obj", _mesh_to_obj)


__all__: Tuple[str, ...] = ("Mesh", "heightfield_to_mesh", "write_obj")
