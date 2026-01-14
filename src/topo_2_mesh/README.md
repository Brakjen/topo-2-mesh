# topo-blender

Small CLI utilities to prepare DEM/DTM GeoTIFFs for Blender workflows:
- inspect rasters (bounds, CRS, resolution)
- downsample/aggregate and exaggerate heights
- export heightmaps and/or meshes

## Quickstart
```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e ".[dev]"
topo --help
```
