# Distiller (Vivor-style pot still) - Blender design

A parametric 3D model of a copper pot-still distiller, inspired by a Vivor-type design.

## Components

| Part | Description |
|------|-------------|
| Boiler pot | Large copper bulb that holds the wash/mash |
| Neck / swan neck | Narrowing column that guides vapour up and over |
| Lyne arm | Angled pipe carrying vapour to the condenser |
| Condenser | Cylindrical shell (worm/coil housing) cooled by water |
| Collecting vessel | Receives the distillate |
| Base / burner stand | Supports the pot |

## How to build the .blend file

1. Install [Blender](https://www.blender.org/download/) (3.x or 4.x).
2. Open Blender and switch to the **Scripting** workspace.
3. Click **Open** and select `distiller_blender.py`, then press **Run Script** (Alt+P).
4. The distiller is generated in the scene. Adjust the parameters at the top of the script and re-run to tweak dimensions.
5. Save with **File > Save As** as `distiller/distiller.blend`.

You can also run it headless:

```bash
blender --background --python distiller/distiller_blender.py --save-as distiller/distiller.blend
```

(If your Blender version doesn't support `--save-as`, the script saves `distiller.blend` next to itself automatically when run in background mode.)

## Notes

- Dimensions are in metres and are easy to change via the parameters block.
- This is a simplified visual/design model, not an engineering or fabrication drawing. Distilling alcohol is regulated in many places; check your local laws.
