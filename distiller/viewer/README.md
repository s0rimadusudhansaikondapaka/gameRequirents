# Distiller Prototype Viewer — Stages 01–02

This folder is the viewer-side starting point for the VEVOR-inspired still concept. Stage 01 establishes the stand/base; Stage 02 adds the cooker-inspired boiler with a Hawkins Classic-style rounded silhouette, fitted-lid appearance, long dark handle, short side handle, stylized top fitting and thermometer. The image is a visual reference only: this is not a functional pressure cooker or a pressure-rated design.

## Generate the Blender scenes

The generator at `../build_distiller_stages.py` writes cumulative scenes including `step01_base.blend` and `step02_boiler.blend`. Later stages add the remaining schematic components. Run:

```sh
blender --background --python ../build_distiller_stages.py -- .
```

The `.blend` files are saved into this folder. Open them in Blender to inspect the scenes. This repository stores the generator, not prebuilt `.blend` binaries.

## Scope and safety

Schematic visualization only—not fabrication, pressure-vessel, structural-load, or operating design. The cooker-like lid and top fitting are appearance-only; do not treat them as functional safety components. Do not seal, pressurize, heat, or operate this concept, or use it to produce alcohol. Dimensions are illustrative and not vendor specifications. Check applicable laws.
