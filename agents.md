## Developer

### Project Description
This project is a small, code-first toolkit for turning official topographic 
elevation exports (primarily Norwegian/Swedish DTM GeoTIFFs) into clean, 
stylized 3D landscapes for photo books. The goal is to automate the boring 
parts—reading and validating rasters, clipping/resampling/aggregating, applying 
consistent vertical exaggeration and smoothing, and exporting Blender-friendly 
assets (heightmaps and/or meshes)—so each location can be rendered in a 
coherent visual style. The landscapes should stay “pure” (bare terrain), while 
points of interest and landmarks are added manually in Blender as oversized, 
story-driven elements that support written narratives, poems, maps, and chapter 
structure.

### Code Documentaiton
Here are important guidelines on how to document code:
- We ALWAYS document code
- For docstrings we use Google style. Always write type and return type annotations.
- Always add an Example section to the docstring to show how we use it
- Always add description of logic to docstring
- Always use type hints in normal variable statements when the type is not a builtin. `myvar: CustomClass = func(...)`