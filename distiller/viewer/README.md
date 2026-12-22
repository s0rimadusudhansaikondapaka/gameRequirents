# Distiller Prototype Viewer — Stage 01

This folder is the viewer-side starting point for the VEVOR-inspired still concept. Stage 01 is limited to the stand/base visualization; later stages will add the boiler and other components cumulatively.

## Current deliverable

The Blender generator at `../build_distiller_stages.py` writes `step01_base.blend` (stand frame, feet, and equipment shelves) when run with Blender. This repository stores the generator, not a prebuilt binary `.blend` file. Generate the scene with:

```sh
blender --background --python ../build_distiller_stages.py -- .
```

The `.blend` is saved into this folder. Open it in Blender to inspect the base. The generator currently also creates the subsequent cumulative stages in the output folder.

## Scope and safety

Schematic visual prototype only: no fabrication, pressure-vessel, structural-load, or operating design. Do not heat, seal, pressurize, or use the concept to produce alcohol. Dimensions are illustrative and not vendor specifications. Check applicable laws.
