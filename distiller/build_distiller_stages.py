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
    return os.path.abspath(args[0]) if args else os.path.dirname(os.path.abspath(__file__))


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
COPPER = material('Copper', (0.72, 0.34, 0.16), 0.78, 0.24)
GLASS = material('Glass', (0.38, 0.70, 0.82), 0.08, 0.12)
SILICONE = material('Silicone hose', (0.10, 0.22, 0.55), 0.0, 0.43)
GASKET = material('Food-contact gasket concept', (0.16, 0.17, 0.18), 0.0, 0.55)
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


def vessel(name, x, zbase, radius, height):
    # Generic stockpot visual, deliberately not dimensioned from vendor drawings.
    cylinder(name + ' body', (x, 0, zbase + height * 0.48), radius, height * 0.88, STEEL, bevel=0.035)
    cylinder(name + ' base band', (x, 0, zbase + 0.045), radius * 1.015, 0.09, STEEL, bevel=0.014)
    cylinder(name + ' lid', (x, 0, zbase + height * 0.94), radius * 1.035, 0.10, STEEL, bevel=0.022)
    # Handles and lid clamps are visual details, not pressure locks.
    for side in (-1, 1):
        cube(name + (' left handle' if side < 0 else ' right handle'),
             (x + side * (radius + 0.16), 0, zbase + height * 0.65), (0.30, 0.14, 0.10), BASE, 0.025)
    cylinder(name + ' open port collar', (x + radius * 0.40, 0, zbase + height), 0.085, 0.09, GASKET)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.055, minor_radius=0.012,
        location=(x + radius * 0.40, 0, zbase + height + 0.05))
    assign(bpy.context.object, COPPER, name + ' open port rim')
    return zbase + height + 0.05, x + radius * 0.40


def setup_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.render.resolution_x = 1200
    bpy.context.scene.render.resolution_y = 850
    bpy.context.scene.render.resolution_percentage = 100
    bpy.ops.object.light_add(type='AREA', location=(2.0, -5.5, 6.0))
    bpy.context.object.name = 'Studio area light'
    bpy.context.object.data.energy = 950
    bpy.context.object.data.shape = 'DISK'
    bpy.context.object.data.size = 5
    bpy.ops.object.camera_add(location=(4.4, -9.3, 5.5))
    cam = bpy.context.object
    cam.name = 'Concept assembly camera'
    from mathutils import Vector
    cam.rotation_euler = (Vector((0.10, 0, 1.2)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = cam
    world = bpy.context.scene.world
    if world:
        world.color = (0.13, 0.13, 0.13)


def save_stage(filename, stage):
    bpy.context.scene['Stage'] = stage
    bpy.context.scene['Design reference'] = 'Inspired by VEVOR 5GAL/20L product listing; not an exact replica.'
    bpy.context.scene['Safety note'] = 'Concept visualization only; never seal, pressurize, or use to produce alcohol.'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, filename), check_existing=False)
    print('SAVED', filename, 'objects=', len(bpy.context.scene.objects),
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

    boiler_top, boiler_port = vessel('20 L class boiler concept', -1.80, 0.46, 0.62, 1.42)
    # Simple analog thermometer on boiler lid, stem plus dial face.
    cylinder('Thermometer mounting boss', (-1.48, -0.02, boiler_top + 0.02), 0.075, 0.10, GASKET)
    cylinder('Built-in thermometer dial bezel', (-1.48, -0.02, boiler_top + 0.24), 0.14, 0.06, STEEL)
    sphere('Thermometer glass face', (-1.48, -0.055, boiler_top + 0.24), (0.112, 0.025, 0.112), GLASS)
    tube('Thermometer sensing stem', [(-1.48, -0.02, boiler_top + 0.02), (-1.48, -0.02, boiler_top + 0.14)], 0.018, STEEL)
    tube('Thermometer pointer', [(-1.48, -0.083, boiler_top + 0.24), (-1.42, -0.09, boiler_top + 0.28)], 0.009, COPPER)
    label('BOILER + THERMOMETER', 'Boiler label', (-2.43, -0.72, 1.97), 0.12)
    save_stage('step02_boiler.blend', '02 / boiler vessel and built-in thermometer')

    th_top, th_port = vessel('Thumper keg concept', -0.12, 0.46, 0.43, 1.05)
    # Visible second opening for outlet path.
    out_x = -0.12 - 0.16
    cylinder('Thumper open outlet collar', (out_x, 0, th_top - 0.10), 0.075, 0.09, GASKET)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.05, minor_radius=0.011,
        location=(out_x, 0, th_top - 0.055))
    assign(bpy.context.object, COPPER, 'Thumper open outlet rim')
    label('THUMPER KEG', 'Thumper label', (-0.57, -0.58, 1.73), 0.12)
    save_stage('step03_thumper.blend', '03 / secondary thumper vessel')

    # Product-path visualization: copper connections are illustrative only.
    tube('Copper tube: boiler to thumper', [(boiler_port, 0, boiler_top + 0.08), (-1.15, 0, 2.48), (-0.45, 0, 2.30), (th_port, 0, th_top + 0.06)], 0.043, COPPER)
    tube('Copper tube: thumper to condenser', [(out_x, 0, th_top - 0.03), (0.52, 0, 2.04), (0.80, 0, 1.86)], 0.043, COPPER)
    label('COPPER CONNECTIONS — SCHEMATIC', 'Copper route label', (-1.15, -0.36, 2.58), 0.10)
    save_stage('step04_copper_tubing.blend', '04 / connecting copper tube')

    # Cooling barrel / tank with stylized copper worm coil in separate bath.
    tank_x = 1.30
    cylinder('Cooling barrel tank', (tank_x, 0, 1.05), 0.53, 1.42, STEEL, bevel=0.035)
    cylinder('Cooling barrel rim', (tank_x, 0, 1.77), 0.55, 0.07, STEEL, bevel=0.018)
    # Separate water represented by a translucent inner column; product coil is copper.
    water = material('Cooling water visual', (0.20, 0.48, 0.75), 0.0, 0.18)
    water.diffuse_color = (0.20, 0.48, 0.75, 0.38)
    cylinder('Cooling water visual only', (tank_x, 0, 1.06), 0.47, 1.25, water)
    coil_points = []
    for i in range(240):
        t = i / 239.0
        a = 2 * math.pi * 5.0 * t
        coil_points.append((tank_x + 0.27 * math.cos(a), -0.06 + 0.27 * math.sin(a), 0.61 + 0.95 * t))
    tube('Copper worm condenser coil', coil_points, 0.035, COPPER)
    tube('Copper coil inlet riser', [(0.80, 0, 1.86), (0.98, 0, 1.79), (1.03, -0.06, 1.54)], 0.04, COPPER)
    tube('Copper coil outlet to receiver', [(1.57, -0.06, 1.56), (1.85, -0.10, 1.28), (2.16, -0.14, 1.05)], 0.04, COPPER)
    label('COOLING BARREL + COPPER WORM', 'Condenser label', (0.76, -0.60, 1.97), 0.105)
    save_stage('step05_condenser.blend', '05 / cooling barrel and copper worm condenser')

    # Pump and blue silicone utility hoses; distinct from copper product path.
    cube('Water pump body', (2.12, 0.02, 0.55), (0.42, 0.35, 0.34), BASE, 0.055)
    cylinder('Pump motor cap', (2.12, 0.02, 0.75), 0.13, 0.13, STEEL)
    sphere('Pump outlet fitting', (1.94, 0.02, 0.68), (0.08, 0.08, 0.08), STEEL)
    tube('Silicone hose: pump to tank inlet', [(1.94, 0.02, 0.68), (1.82, 0.04, 0.92), (1.78, 0.04, 1.55), (1.75, 0.04, 1.63)], 0.035, SILICONE)
    tube('Silicone hose: tank return', [(0.85, 0.05, 1.36), (0.72, 0.05, 1.12), (0.92, 0.03, 0.58), (1.91, 0.03, 0.52)], 0.035, SILICONE)
    label('PUMP + SILICONE COOLING HOSES', 'Pump label', (1.78, -0.48, 0.37), 0.09)
    save_stage('step06_water_pump.blend', '06 / water pump and separate cooling hoses')

    # Open receiver on stand adjacent to condenser outlet.
    cylinder('Glass collection vessel', (2.65, 0, 0.66), 0.25, 0.78, GLASS, bevel=0.02)
    cylinder('Glass receiver base', (2.65, 0, 0.27), 0.27, 0.08, GLASS, bevel=0.012)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.23, minor_radius=0.018, location=(2.65, 0, 1.06))
    assign(bpy.context.object, GLASS, 'Open glass receiver rim')
    cube('Receiver support platform', (2.65, 0, 0.39), (0.80, 0.72, 0.10), BASE, 0.02)
    label('OPEN GLASS RECEIVER', 'Receiver label', (2.30, -0.40, 1.20), 0.105)
    label('INSPIRED CONCEPT — NOT A CERTIFIED DESIGN', 'Final warning label', (-2.65, -1.10, 0.04), 0.105)
    save_stage('step07_final_assembly.blend', '07 / full conceptual assembly')


if __name__ == '__main__':
    main()
