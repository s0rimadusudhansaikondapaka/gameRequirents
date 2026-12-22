"""
Parametric pot-still distiller (Vivor-style) for Blender.

Run inside Blender (Scripting workspace) or headless:
    blender --background --python distiller_blender.py
"""
import math
import os
import bpy

# ----------------------------- Parameters (metres) -----------------------------
POT_RADIUS = 0.45
NECK_RADIUS_BOTTOM = 0.18
NECK_RADIUS_TOP = 0.09
NECK_HEIGHT = 0.55
LYNE_LENGTH = 0.9
LYNE_RADIUS = 0.045
LYNE_ANGLE_DEG = 30          # downward slope of the lyne arm
CONDENSER_RADIUS = 0.16
CONDENSER_HEIGHT = 0.9
VESSEL_RADIUS = 0.14
VESSEL_HEIGHT = 0.3
BASE_RADIUS = 0.5
BASE_HEIGHT = 0.25


# --------------------------------- Helpers ------------------------------------
def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def make_material(name, color, metallic=1.0, roughness=0.3):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def assign(obj, mat):
    obj.data.materials.append(mat)
    return obj


def smooth(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_smooth()
    obj.select_set(False)


# ---------------------------------- Build -------------------------------------
def build():
    clear_scene()
    copper = make_material("Copper", (0.72, 0.45, 0.20, 1.0))
    steel = make_material("Steel", (0.6, 0.6, 0.65, 1.0), roughness=0.4)
    glass = make_material("Glass", (0.8, 0.9, 1.0, 1.0), metallic=0.0, roughness=0.05)

    # Base / burner stand
    bpy.ops.mesh.primitive_cylinder_add(
        radius=BASE_RADIUS, depth=BASE_HEIGHT,
        location=(0, 0, BASE_HEIGHT / 2))
    base = bpy.context.active_object
    base.name = "Base"
    assign(base, steel)

    # Boiler pot (sphere, slightly flattened)
    pot_z = BASE_HEIGHT + POT_RADIUS * 0.9
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=POT_RADIUS, segments=64, ring_count=32,
        location=(0, 0, pot_z))
    pot = bpy.context.active_object
    pot.name = "BoilerPot"
    pot.scale = (1, 1, 0.9)
    assign(pot, copper)
    smooth(pot)

    # Neck (cone)
    neck_z = pot_z + POT_RADIUS * 0.9 + NECK_HEIGHT / 2 - 0.05
    bpy.ops.mesh.primitive_cone_add(
        radius1=NECK_RADIUS_BOTTOM, radius2=NECK_RADIUS_TOP,
        depth=NECK_HEIGHT, vertices=48, location=(0, 0, neck_z))
    neck = bpy.context.active_object
    neck.name = "Neck"
    assign(neck, copper)
    smooth(neck)

    # Swan-neck head (small sphere on top)
    head_z = neck_z + NECK_HEIGHT / 2
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=NECK_RADIUS_TOP * 1.3, location=(0, 0, head_z))
    head = bpy.context.active_object
    head.name = "Head"
    assign(head, copper)
    smooth(head)

    # Lyne arm (angled cylinder going +X and down)
    angle = math.radians(LYNE_ANGLE_DEG)
    lx = (LYNE_LENGTH / 2) * math.cos(angle)
    lz = head_z - (LYNE_LENGTH / 2) * math.sin(angle)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=LYNE_RADIUS, depth=LYNE_LENGTH, vertices=32,
        location=(lx, 0, lz),
        rotation=(0, math.radians(90) + angle, 0))
    lyne = bpy.context.active_object
    lyne.name = "LyneArm"
    assign(lyne, copper)
    smooth(lyne)

    # Condenser (vertical cylinder at the end of the lyne arm)
    cx = LYNE_LENGTH * math.cos(angle)
    cz = BASE_HEIGHT + CONDENSER_HEIGHT / 2
    bpy.ops.mesh.primitive_cylinder_add(
        radius=CONDENSER_RADIUS, depth=CONDENSER_HEIGHT, vertices=48,
        location=(cx, 0, cz))
    condenser = bpy.context.active_object
    condenser.name = "Condenser"
    assign(condenser, copper)
    smooth(condenser)

    # Condenser coil (torus stack to suggest a worm)
    for i in range(5):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=CONDENSER_RADIUS * 0.6, minor_radius=0.02,
            location=(cx, 0, BASE_HEIGHT + 0.15 + i * 0.16))
        coil = bpy.context.active_object
        coil.name = f"Coil_{i + 1}"
        assign(coil, steel)

    # Collecting vessel
    bpy.ops.mesh.primitive_cylinder_add(
        radius=VESSEL_RADIUS, depth=VESSEL_HEIGHT, vertices=48,
        location=(cx, 0, VESSEL_HEIGHT / 2))
    vessel = bpy.context.active_object
    vessel.name = "CollectingVessel"
    vessel.location.x = cx + CONDENSER_RADIUS + VESSEL_RADIUS + 0.1
    assign(vessel, glass)
    smooth(vessel)

    # Ground plane, light and camera
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0.5, 0, 0))
    bpy.context.active_object.name = "Ground"
    bpy.ops.object.light_add(type="AREA", location=(2, -2, 3))
    bpy.context.active_object.data.energy = 500
    bpy.ops.object.camera_add(
        location=(3.2, -3.2, 1.8),
        rotation=(math.radians(75), 0, math.radians(45)))
    bpy.context.scene.camera = bpy.context.active_object


if __name__ == "__main__":
    build()
    if bpy.app.background:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "distiller.blend")
        bpy.ops.wm.save_as_mainfile(filepath=out)
        print(f"Saved {out}")
