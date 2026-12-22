"""Generate seven cumulative Blender concept scenes inspired by the VEVOR 5GAL/20L
still listing (Amazon.in ASIN B0DNQPMRSF). No vendor dimensions are inferred.

Run: blender --background --python build_distiller_stages.py [-- OUTPUT_DIR]
Outputs: step01_base.blend through step07_final_assembly.blend.

Visual design only; not a fabrication drawing or operating guide. Alcohol
production may be illegal. Never treat this model as pressure-rated equipment.
"""
import bpy
import math
import os
import sys


def output_dir():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if args and args[0].strip():
        return os.path.abspath(os.path.expanduser(args[0]))
    # Blender's Text Editor may report C:\\ as __file__. Prefer a writable
    # user Documents folder in that case, and never silently target a drive root.
    script_dir = os.path.dirname(os.path.abspath(__file__))
    drive, tail = os.path.splitdrive(os.path.abspath(script_dir))
    if tail in ('', os.sep):
        documents = os.path.join(os.path.expanduser('~'), 'Documents', 'distiller_output')
        return documents
    return os.path.join(script_dir, 'distiller_output')


OUT = output_dir()
os.makedirs(OUT, exist_ok=True)


def material(name, color, metallic=0.0, rough=0.35):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (*color, 1.0)
        bsdf.inputs['Metallic'].default_value = metallic
        bsdf.inputs['Roughness'].default_value = rough
    return m


STEEL = material('Stainless steel', (0.63, 0.69, 0.72), 0.78, 0.25)
COOKER_ALUMINUM = material('Cooker silver aluminum appearance', (0.72, 0.75, 0.77), 0.72, 0.24)
COPPER = material('Copper', (0.72, 0.34, 0.16), 0.78, 0.24)
GLASS = material('Glass', (0.38, 0.70, 0.82), 0.08, 0.12)
SILICONE = material('Silicone hose', (0.10, 0.22, 0.55), 0.0, 0.43)
GASKET = material('Gasket visual concept', (0.16, 0.17, 0.18), 0.0, 0.55)
BASE = material('Coated steel stand', (0.16, 0.20, 0.23), 0.62, 0.31)
DARK = material('Dark details', (0.05, 0.07, 0.08), 0.25, 0.4)


def assign(obj, mat, name):
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def cube(name, loc, scale, mat, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new('Soft edges', 'BEVEL')
        mod.width = bevel
        mod.segments = 3
    return assign(o, mat, name)


def cylinder(name, loc, radius, depth, mat, vertices=48, bevel=0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o = bpy.context.object
    if bevel:
        mod = o.modifiers.new('Rounded rim', 'BEVEL')
        mod.width = bevel
        mod.segments = 3
    return assign(o, mat, name)


def sphere(name, loc, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=loc)
    o = bpy.context.object
    o.scale = scale
    return assign(o, mat, name)


def tube(name, points, radius, mat):
    curve = bpy.data.curves.new(name + ' path', 'CURVE')
    curve.dimensions = '3D'
    curve.resolution_u = 16
    curve.bevel_depth = radius
    curve.bevel_resolution = 4
    spline = curve.splines.new('POLY')
    spline.points.add(len(points) - 1)
    for p, co in zip(spline.points, points):
        p.co = (*co, 1.0)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    return assign(obj, mat, name)


def label(body, name, loc, size=0.13):
    data = bpy.data.curves.new(name, 'FONT')
    data.body = body
    data.size = size
    data.extrude = 0.001
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.data.materials.append(DARK)
    return obj


def cooker_boiler(name, x, zbase, radius, height):
    """Rounded cooker-like appearance only; no functional pressure hardware."""
    # Layered ellipsoids provide a rounded domestic cooker silhouette.
    sphere(name + ' rounded body', (x, 0, zbase + height * 0.45),
           (radius, radius * 0.92, height * 0.43), COOKER_ALUMINUM)
    # A shallow shoulder and clearly separate lid suggest a fitted cooker lid.
    cylinder(name + ' upper shoulder', (x, 0, zbase + height * 0.78), radius * 0.96, 0.16, COOKER_ALUMINUM, bevel=0.055)
    cylinder(name + ' fitted lid visual', (x, 0, zbase + height * 0.86), radius * 1.04, 0.11, COOKER_ALUMINUM, bevel=0.035)
    # Dark handle forms are visual resemblance only, not a locking mechanism.
    cube(name + ' long dark handle', (x - radius - 0.31, 0, zbase + height * 0.76), (0.76, 0.20, 0.13), DARK, 0.055)
    cube(name + ' short dark side handle', (x + radius + 0.17, 0, zbase + height * 0.61), (0.34, 0.18, 0.12), DARK, 0.05)
    # Small top fitting is deliberately a solid decorative shape, not a valve or vent.
    cylinder(name + ' decorative top stem', (x, 0, zbase + height * 0.96), 0.055, 0.14, DARK, bevel=0.018)
    sphere(name + ' decorative top cap', (x, 0, zbase + height * 1.02), (0.09, 0.09, 0.045), DARK)
    # Decorative seam line emphasizes lid boundary; it does not seal or lock.
    bpy.ops.mesh.primitive_torus_add(major_radius=radius * 0.98, minor_radius=0.018,
        location=(x, 0, zbase + height * 0.81))
    assign(bpy.context.object, STEEL, name + ' decorative lid seam')
    return zbase + height * 1.02, x


def setup_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.render.resolution_x = 1200
    bpy.context.scene.render.resolution_y = 850
    bpy.context.scene.render.resolution_percentage = 100

    # Keep render helpers available, but hide their viewport overlays so they
    # don't look like stray geometry around the model in the saved project.
    bpy.ops.object.light_add(type='AREA', location=(2.0, -5.5, 6.0))
    light = bpy.context.object
    light.name = 'Studio area light'
    light.data.energy = 950
    light.data.shape = 'DISK'
    light.data.size = 5
    light.hide_viewport = True
    light.hide_set(True)

    bpy.ops.object.camera_add(location=(4.4, -9.3, 5.5))
    cam = bpy.context.object
    cam.name = 'Concept assembly camera'
    from mathutils import Vector
    cam.rotation_euler = (Vector((0.10, 0, 1.2)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = cam
    cam.hide_viewport = True
    cam.hide_set(True)

    world = bpy.context.scene.world
    if world:
        world.color = (0.13, 0.13, 0.13)


def save_stage(filename, stage):
    bpy.context.scene['Stage'] = stage
    bpy.context.scene['Design reference'] = 'VEVOR-inspired schematic with cooker-inspired visual; not an exact replica.'
    bpy.context.scene['Safety note'] = 'Visual concept only; not a functional cooker or pressure-rated design. Never seal, pressurize, heat, or operate.'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, filename), check_existing=False)
    print('SAVED', os.path.join(OUT, filename), 'objects=', len(bpy.context.scene.objects),
          'materials=', ', '.join(sorted(m.name for m in bpy.data.materials)))


def main():
    setup_scene()
    # Shared raised stand / equipment footprint.
    cube('Stand lower rectangular frame', (0.1, 0, 0.12), (5.7, 1.75, 0.18), BASE, 0.04)
    for x in (-2.45, -0.85, 0.85, 2.25):
        cube('Stand foot %.2f' % x, (x, 0, -0.03), (0.16, 1.25, 0.12), BASE, 0.025)
    cube('Raised boiler shelf', (-1.75, 0, 0.36), (1.60, 1.40, 0.12), BASE, 0.025)
    cube('Raised thumper shelf', (-0.05, 0, 0.36), (1.10, 1.20, 0.12), BASE, 0.025)
    cube('Raised cooler shelf', (1.55, 0, 0.36), (1.25, 1.30, 0.12), BASE, 0.025)
    label('CONCEPT STAND', 'Stand label', (-2.65, -0.94, 0.22), 0.12)
    save_stage('step01_base.blend', '01 / stand and equipment footprint')

    # Stage 02 replaces the generic stockpot with a rounded cooker-inspired visual.
    boiler_top, boiler_port = cooker_boiler('Cooker-inspired boiler concept', -1.80, 0.46, 0.62, 1.42)
    # Analog thermometer remains a purely illustrative visual detail.
    cylinder('Thermometer mounting boss visual', (-1.48, -0.02, boiler_top + 0.02), 0.075, 0.10, GASKET)
    cylinder('Built-in thermometer dial bezel', (-1.48, -0.02, boiler_top + 0.24), 0.14, 0.06, STEEL)
    sphere('Thermometer glass face', (-1.48, -0.055, boiler_top + 0.24), (0.112, 0.025, 0.112), GLASS)
    tube('Thermometer pointer', [(-1.48, -0.083, boiler_top + 0.24), (-1.42, -0.09, boiler_top + 0.28)], 0.009, COPPER)
    label('COOKER-INSPIRED BOILER — VISUAL ONLY', 'Boiler label', (-2.65, -0.78, 2.10), 0.095)
    save_stage('step02_boiler.blend', '02 / rounded cooker-inspired boiler and visual thermometer')

    # Remaining stages are cumulative; they retain the stage-two cooker silhouette.
    th_top, th_port = cooker_boiler('Thumper keg concept', -0.12, 0.46, 0.43, 1.05)
    label('THUMPER KEG', 'Thumper label', (-0.57, -0.58, 1.73), 0.12)
    save_stage('step03_thumper.blend', '03 / secondary vessel concept')

    # Schematic copper-colored paths are visual components, not process instructions.
    tube('Copper tube: boiler to thumper visual', [(boiler_port, 0, boiler_top + 0.08), (-1.15, 0, 2.48), (-0.45, 0, 2.30), (th_port, 0, th_top + 0.06)], 0.043, COPPER)
    tube('Copper tube: thumper to condenser visual', [(-0.30, 0, th_top - 0.03), (0.52, 0, 2.04), (0.80, 0, 1.86)], 0.043, COPPER)
    label('COPPER CONNECTIONS — SCHEMATIC', 'Copper route label', (-1.15, -0.36, 2.58), 0.10)
    save_stage('step04_copper_tubing.blend', '04 / schematic copper-colored tubing')

    # Cooling barrel / tank with stylized coil visual.
    tank_x = 1.30
    cylinder('Cooling barrel tank', (tank_x, 0, 1.05), 0.53, 1.42, STEEL, bevel=0.035)
    cylinder('Cooling barrel rim', (tank_x, 0, 1.77), 0.55, 0.07, STEEL, bevel=0.018)
    water = material('Cooling water visual', (0.20, 0.48, 0.75), 0.0, 0.18)
    water.diffuse_color = (0.20, 0.48, 0.75, 0.38)
    cylinder('Cooling water visual only', (tank_x, 0, 1.06), 0.47, 1.25, water)
    coil_points = []
    for i in range(240):
        t = i / 239.0
        a = 2 * math.pi * 5.0 * t
        coil_points.append((tank_x + 0.27 * math.cos(a), -0.06 + 0.27 * math.sin(a), 0.61 + 0.95 * t))
    tube('Copper worm condenser coil visual', coil_points, 0.035, COPPER)
    tube('Copper coil inlet visual', [(0.80, 0, 1.86), (0.98, 0, 1.79), (1.03, -0.06, 1.54)], 0.04, COPPER)
    tube('Copper coil outlet visual', [(1.57, -0.06, 1.56), (1.85, -0.10, 1.28), (2.16, -0.14, 1.05)], 0.04, COPPER)
    label('COOLING BARREL + COIL — SCHEMATIC', 'Condenser label', (0.76, -0.60, 1.97), 0.095)
    save_stage('step05_condenser.blend', '05 / cooling barrel and coil visual')

    # Separate blue utility-loop visual; not connected to the copper-colored path.
    cube('Water pump body visual', (2.12, 0.02, 0.55), (0.42, 0.35, 0.34), BASE, 0.055)
    cylinder('Pump motor cap visual', (2.12, 0.02, 0.75), 0.13, 0.13, STEEL)
    sphere('Pump outlet fitting visual', (1.94, 0.02, 0.68), (0.08, 0.08, 0.08), STEEL)
    tube('Blue utility hose visual A', [(1.94, 0.02, 0.68), (1.82, 0.04, 0.92), (1.78, 0.04, 1.55), (1.75, 0.04, 1.63)], 0.035, SILICONE)
    tube('Blue utility hose visual B', [(0.85, 0.05, 1.36), (0.72, 0.05, 1.12), (0.92, 0.03, 0.58), (1.91, 0.03, 0.52)], 0.035, SILICONE)
    label('PUMP + UTILITY HOSES — SCHEMATIC', 'Pump label', (1.78, -0.48, 0.37), 0.085)
    save_stage('step06_water_pump.blend', '06 / pump and separate utility-hose visual')

    # Open receiver and warning plaque are final display elements.
    cylinder('Glass collection vessel visual', (2.65, 0, 0.66), 0.25, 0.78, GLASS, bevel=0.02)
    cylinder('Glass receiver base', (2.65, 0, 0.27), 0.27, 0.08, GLASS, bevel=0.012)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.23, minor_radius=0.018, location=(2.65, 0, 1.06))
    assign(bpy.context.object, GLASS, 'Open glass receiver rim')
    cube('Receiver support platform', (2.65, 0, 0.39), (0.80, 0.72, 0.10), BASE, 0.02)
    label('OPEN GLASS RECEIVER — VISUAL', 'Receiver label', (2.30, -0.40, 1.20), 0.095)
    label('CONCEPT ONLY — NOT PRESSURE RATED', 'Final warning label', (-2.65, -1.10, 0.04), 0.095)
    save_stage('step07_final_assembly.blend', '07 / full schematic concept assembly')


if __name__ == '__main__':
    main()
