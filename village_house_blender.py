"""
Blender Python (bpy) generator for the Village House 3D Model.
Matches layout.pdf + photos (2026 Present Day):
  - Connected ground-floor roof for R + H + H + R + K (A + B)
  - 1st-floor room above Kitchen (K) & R4
  - Stairs roof (mumty), 2 tilted solar panel arrays & water tank on 1st-floor roof
  - Main Gate perpendicular to entry road, Shiv Mandir, SH1, Back Road, Neighbours, Well & Farm

Usage:
  blender --background --python village_house_blender.py
  (Or open in Blender -> Scripting -> Run Script; saves village_house.blend)
"""

import math
import os
import bpy


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def make_mat(name, rgba, roughness=0.78, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat


def add_box(col, name, w, d, h, x, y, z_bottom, mat, rot_x=0.0, rot_z=0.0):
    """Blender coordinate mapping: X=right, Y=-Z_threejs (north/back), Z=up."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x, y, z_bottom + h / 2.0))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (w, d, h)
    obj.rotation_euler = (rot_x, 0.0, rot_z)
    obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def add_cyl(col, name, radius, height, x, y, z_bottom, mat, segs=16):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=segs, radius=radius, depth=height, location=(x, y, z_bottom + height / 2.0)
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def add_cone(col, name, radius, height, x, y, z_bottom, mat, segs=8):
    bpy.ops.mesh.primitive_cone_add(
        vertices=segs, radius1=radius, depth=height, location=(x, y, z_bottom + height / 2.0)
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def add_ico(col, name, radius, x, y, z_center, mat):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=radius, location=(x, y, z_center))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (1.0, 1.0, 0.75)
    obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def build():
    clear_scene()
    col_house = get_or_create_collection("House")
    col_roof_equip = get_or_create_collection("FirstFloor_Roof_Equipment")
    col_walls = get_or_create_collection("Walls_Gate_Neighbours")
    col_roads = get_or_create_collection("Roads_Mandir_Ground")
    col_trees = get_or_create_collection("Trees_Plants")

    # Materials (Nov 2026 Slate-Navy & Grey)
    m_main = make_mat("MainPaint_SlateNavy", (0.247, 0.345, 0.459, 1.0), 0.78)
    m_wing = make_mat("WingPaint_GreyBlue", (0.502, 0.545, 0.616, 1.0), 0.78)
    m_plinth = make_mat("Plinth_Terracotta", (0.659, 0.392, 0.392, 1.0), 0.85)
    m_trim = make_mat("Trim_OffWhite", (0.933, 0.914, 0.863, 1.0), 0.70)
    m_roof = make_mat("Roof_Concrete", (0.761, 0.737, 0.690, 1.0), 0.88)
    m_dark = make_mat("Dark_Metal", (0.165, 0.200, 0.231, 1.0), 0.50, 0.40)
    m_silver = make_mat("Silver_Metal", (0.788, 0.812, 0.831, 1.0), 0.35, 0.65)
    m_solar = make_mat("Solar_PV", (0.094, 0.169, 0.302, 1.0), 0.25, 0.45)
    m_tank = make_mat("WaterTank_Black", (0.133, 0.157, 0.180, 1.0), 0.45)
    m_wall = make_mat("Boundary_Wall", (0.784, 0.765, 0.714, 1.0), 0.88)
    m_nwall = make_mat("Neighbour_WhiteWall", (0.910, 0.902, 0.878, 1.0), 0.88)
    m_dirt = make_mat("Ground_Earth", (0.749, 0.635, 0.490, 1.0), 0.95)
    m_paver = make_mat("Courtyard_Pavers", (0.690, 0.482, 0.427, 1.0), 0.88)
    m_road = make_mat("Road_Asphalt", (0.294, 0.318, 0.341, 1.0), 0.90)
    m_lane = make_mat("Lane_Gravel", (0.761, 0.698, 0.600, 1.0), 0.92)
    m_field = make_mat("Farm_Fields", (0.459, 0.569, 0.294, 1.0), 0.95)
    m_wood = make_mat("Wood_Trunk", (0.451, 0.294, 0.220, 1.0), 0.85)
    m_leaf = make_mat("Foliage_Green", (0.255, 0.467, 0.235, 1.0), 0.82)
    m_mandir = make_mat("Mandir_Cream", (0.957, 0.890, 0.784, 1.0), 0.80)
    m_saffron = make_mat("Mandir_Dome", (0.851, 0.451, 0.212, 1.0), 0.60)

    # Note: In Blender Y = -Z_threejs (so Back Road is Y=+17.5, Front/Well is Y=-16)
    # 1. Ground & Roads (0.75 Bigha = 44m x 48m, large open space in front of platform)
    add_box(col_roads, "Farm_Fields", 160, 160, 0.2, 0, 0, -0.25, m_field)
    add_box(col_roads, "Plot_Earth", 44.0, 48.0, 0.4, -0.5, -9.0, -0.4, m_dirt)
    add_box(col_roads, "Courtyard_Pavers", 28.5, 17.2, 0.03, 0.2, -3.5, 0.0, m_paver)
    add_box(col_roads, "Back_Road", 62.0, 4.2, 0.06, 2.0, 17.5, -0.04, m_lane)
    add_box(col_roads, "SH1_Highway", 6.0, 170.0, 0.08, 32.0, -5.0, -0.04, m_road)
    add_box(col_roads, "Entry_Road", 14.5, 3.4, 0.06, 22.25, -6.7, -0.03, m_lane)

    # 2. Leftmost Corner Car Parking & Storage Tin Shed + R1 + Baramda, R2, R3
    add_box(col_house, "CarParking_TinShed_Roof", 5.6, 5.5, 0.06, -19.6, 12.25, 3.08, m_silver, rot_x=-0.12)
    add_box(col_house, "Storage_Crates", 2.8, 0.9, 0.85, -20.6, 14.3, 0.0, m_wood)
    add_box(col_house, "R1_Body", 4.2, 5.2, 3.33, -15.6, 12.2, 0.0, m_wing)
    add_box(col_house, "R1_Baramda", 3.8, 2.0, 0.42, -15.4, 8.6, 0.0, m_plinth)
    add_box(col_house, "R1_Baramda_Roof", 3.8, 2.1, 0.14, -15.4, 8.6, 3.25, m_trim)
    add_box(col_house, "R2_R3_Plinth", 7.0, 5.2, 0.38, -10.0, 12.2, 0.0, m_plinth)
    add_box(col_house, "R2_R3_Body", 7.0, 5.2, 3.05, -10.0, 12.2, 0.38, m_wing)
    # Traditional horizontal overlapping stone-slab roof plates (1.52m along X x 0.45m along Y), 3ft gap before pakka R4/K
    m_stone = make_mat("Stone_Slab_Roof", (0.557, 0.514, 0.463, 1.0), 0.92)
    idx_s = 0
    for cx in [-12.7, -11.22, -9.74, -8.26, -6.78]:
        for iy in range(11):
            ry = 14.55 - iy * 0.47
            add_box(col_house, f"StoneSlab_{idx_s}", 1.52, 0.45, 0.06, cx, ry, 3.50 + (idx_s % 2) * 0.025, m_stone)
            idx_s += 1

    # 3. Connected Ground Floor (R4 + K + H + H + Right R)
    add_box(col_house, "Main_GF_Plinth", 14.8, 5.3, 0.38, 4.8, 12.15, 0.0, m_plinth)
    add_box(col_house, "Main_GF_Body", 14.8, 5.3, 3.15, 4.8, 12.15, 0.38, m_main)
    add_box(col_house, "Kitchen_K_Plinth", 3.0, 3.3, 0.38, -4.1, 7.85, 0.0, m_plinth)
    add_box(col_house, "Kitchen_K_Body", 3.0, 3.3, 3.15, -4.1, 7.85, 0.38, m_main)
    add_box(col_house, "Baramda_Covered", 9.9, 3.0, 0.44, 3.85, 8.0, 0.0, m_plinth)
    add_box(col_house, "Open_Platform_NoRoof", 12.7, 1.4, 0.44, 2.45, 5.8, 0.0, m_plinth)
    add_box(col_house, "Baramda_Roof", 10.1, 3.25, 0.18, 3.85, 8.0, 3.32, m_trim)
    # Sequence toward Main Gate (flush to x=+15.0 boundary & back road, zero gap)
    add_box(col_house, "SideRoom_AataChakki_Flush", 6.2, 9.0, 3.55, 11.9, 10.5, 0.0, m_main)
    add_box(col_house, "Tin_Shed_Roof", 6.2, 3.9, 0.06, 11.9, 4.1, 3.05, m_silver, rot_x=-0.14)
    add_box(col_house, "Plants_Bed_Gate", 4.2, 6.4, 0.4, 12.9, -1.2, 0.0, m_plinth)

    # ONE Connected Ground-Floor Roof Slab across R4 + K + H + H + R
    add_box(col_house, "GF_Connected_Roof_Back", 20.8, 5.5, 0.26, 4.7, 12.15, 3.53, m_roof)
    add_box(col_house, "GF_Connected_Roof_Front", 14.5, 3.5, 0.26, 1.55, 7.75, 3.53, m_roof)

    # Continue the shared terrace parapet around the side-room slab to the mill wall.
    add_box(col_house, "SideRoom_Roof_Slab", 6.32, 4.05, 0.20, 11.9, 7.5, 3.53, m_trim)
    add_box(col_house, "Terrace_Parapet_Back", 12.95, 0.18, 0.95, 8.5, 14.88, 3.74, m_main)
    add_box(col_house, "Terrace_Parapet_East", 0.18, 9.29, 0.95, 14.91, 10.235, 3.73, m_main)
    add_box(col_house, "SideRoom_Parapet_Front", 6.2, 0.18, 0.95, 11.9, 5.59, 3.73, m_main)
    add_box(col_house, "SideRoom_Parapet_Return", 0.18, 0.83, 0.95, 8.89, 6.005, 3.73, m_main)

    # 4. First Floor (2nd Story) Room ABOVE Kitchen (K) & R4
    tx, ty, tw, td = -3.35, 10.5, 4.5, 8.6
    add_box(col_house, "FF_Room_Main", 2.9, td, 3.1, tx - 0.8, ty, 3.69, m_main)
    add_box(col_house, "FF_Room_BalconyWing", 1.6, td - 2.2, 3.1, tx + 1.45, ty + 1.1, 3.69, m_main)
    add_box(col_house, "FF_WhiteBand_L", 0.28, 0.1, 6.45, tx - tw / 2 + 0.16, ty - td / 2, 0.4, m_trim)
    add_box(col_house, "FF_WhiteBand_R", 0.28, 0.1, 6.45, tx + 0.45, ty - td / 2, 0.4, m_trim)
    add_box(col_house, "FF_Roof_Slab", tw + 0.25, td + 0.25, 0.28, tx, ty, 6.79, m_roof)
    add_box(col_house, "FF_Parapet_Back", tw + 0.16, 0.18, 0.62, tx, ty + td / 2, 7.07, m_main)

    # 5. ON 1st-Floor Roof: Stairs Roof (Mumty), Solar Cells & Water Tank
    add_box(col_roof_equip, "Stairs_Roof_Mumty", 1.8, 2.6, 1.85, -1.9, 13.1, 7.07, m_main)
    add_box(col_roof_equip, "Stairs_Roof_Slab", 2.0, 2.8, 0.14, -1.9, 13.1, 8.92, m_trim)

    add_box(col_roof_equip, "WaterTank_Stand", 1.3, 1.3, 0.35, -4.4, 13.3, 7.07, m_trim)
    add_cyl(col_roof_equip, "WaterTank_Body", 0.55, 1.25, -4.4, 13.3, 7.42, m_tank, 20)

    for idx, sx in enumerate([tx - 0.95, tx + 0.95], start=1):
        add_box(col_roof_equip, f"Solar_Panel_{idx}", 1.75, 1.85, 0.06, sx, 8.3, 7.72, m_solar, rot_x=-0.25)

    # 6. Walls, Perpendicular Main Gate, Shiv Mandir (75% inside / 25% outside) & Neighbours
    add_box(col_walls, "Wall_Left_Farm", 0.26, 48.2, 1.35, -22.5, -9.0, 0.0, m_wall)
    add_box(col_walls, "Wall_Bottom", 26.5, 0.26, 1.35, -9.25, -33.0, 0.0, m_wall)
    add_box(col_walls, "Wall_Right_AboveGate", 0.26, 20.0, 1.35, 15.0, 5.0, 0.0, m_wall)
    add_box(col_walls, "MainGate_Pillar_N", 0.55, 0.55, 2.05, 15.0, -5.0, 0.0, m_main)
    add_box(col_walls, "MainGate_Pillar_S", 0.55, 0.55, 2.05, 15.0, -8.4, 0.0, m_main)
    add_box(col_walls, "MainGate_Panel", 0.08, 3.4, 1.75, 15.0, -6.7, 0.12, m_dark)

    add_box(col_roads, "Shiv_Mandir_Base", 2.5, 2.5, 2.6, 14.25, -10.9, 0.0, m_mandir)
    add_cone(col_roads, "Shiv_Mandir_Dome", 1.5, 1.7, 14.25, -10.9, 2.6, m_saffron, 8)

    add_box(col_walls, "Building_of_Neighbour", 10.8, 20.3, 6.0, 9.5, -22.75, 0.0, m_nwall)
    add_box(col_walls, "Neighbour_Building_NE", 10.0, 18.1, 3.8, 21.9, 5.35, 0.0, m_wall)

    # 7. Well, Way to Well, Electric Pole at (-6.7, 12.4) & Pond
    add_cyl(col_walls, "Electric_Pole", 0.08, 7.6, -6.7, -12.4, 0.0, m_wood, 8)
    add_cyl(col_roads, "Well_Rim", 1.35, 0.9, -19.2, -30.2, 0.0, m_wall, 20)
    add_box(col_roads, "Way_to_Well", 2.6, 26.0, 0.02, -10.5, -20.0, 0.01, m_lane, rot_z=0.58)
    for i in range(8):
        t = i / 7.0
        cx, cy = -6.7 + (-16.5 + 6.7) * t, -12.4 + (-27.5 + 12.4) * t
        for side in (-1, 1):
            add_ico(col_trees, f"WayPlant_{i}_{side}", 0.45, cx + side * 1.85, cy + side * 1.2, 0.45, m_leaf)
    m_pond = make_mat("Pond_Water", (0.537, 0.702, 0.678, 1.0), 0.16, 0.12)
    add_box(col_roads, "Village_Pond", 36.0, 18.0, 0.04, -2.5, -45.0, -0.01, m_pond)

    # 8. Trees, Guava, Papaya, Banana, Lemon Plants & Perimeter Orchard
    for i, (txp, typ, h, r) in enumerate([
        (1.6, 3.4, 5.2, 1.65), (7.4, 0.5, 4.9, 1.8), (5.2, -2.2, 4.4, 1.55),
        (8.8, -2.8, 4.0, 1.1), (11.6, -10.2, 3.5, 1.2), (13.2, -12.2, 3.4, 1.3),
        (-21.0, 2.0, 2.6, 0.95), (-21.0, -2.0, 2.6, 0.95),
        (-21.0, -6.0, 2.6, 0.95), (-21.0, -10.0, 2.6, 0.95),
        (-20.8, -20.0, 3.2, 1.15), (-13.5, -31.2, 6.0, 2.1), (-7.5, -31.4, 5.8, 2.0)
    ]):
        add_cyl(col_trees, f"Trunk_{i}", 0.14, h * 0.55, txp, typ, 0.0, m_wood, 8)
        add_ico(col_trees, f"Canopy_{i}", r, txp, typ, h * 0.72, m_leaf)

    # Sun & Camera
    bpy.ops.object.light_add(type="SUN", location=(24, -22, 38))
    sun = bpy.context.active_object
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(38), 0.0, math.radians(32))

    bpy.ops.object.camera_add(location=(22, -28, 24))
    cam = bpy.context.active_object
    cam.rotation_euler = (math.radians(55), 0.0, math.radians(38))
    bpy.context.scene.camera = cam

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "village_house.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_path)
    print(f"Saved Blender file to: {out_path}")


if __name__ == "__main__":
    build()
