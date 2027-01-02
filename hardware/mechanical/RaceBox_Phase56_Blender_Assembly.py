"""
RaceBox DIY Phase 5.6 (MyChron 6 Compact — perimeter vias, 132x68 mm, R=8 mm)
Blender Assembly & Exploded-View Animation Generator (15 s @ 30 fps = 450 frames)

Pembaruan Phase 5.6:
- Referensi export: hardware/output/pcb1-phase5.6-perimeter-20270102/ (top.png; fallback ke audit)
- Mendukung import .glb, .gltf, DAN .stl dari SolidCraft maupun OpenSCAD
- LED1-LED5 seragam di X=62/69/76/83/90 mm (pusat 76.0 mm, lebar slot 34.0 mm)
- Termasuk Thermal_Pads_U2_U6 (Sim #3B) & cutout antena U1 (X=24.5..44.5, Y=62.3..68.0)

Cara pakai:
1. Export part dari OpenSCAD (.stl) atau SolidCraft (.glb/.gltf) ke `CAD_DIR`
   dengan nama file sesuai `PART_CONFIG`. Jika kosong, otomatis memakai dummy 1:1 akurat!
2. Jalankan di Blender (Scripting -> Run Script) atau headless:
     blender --background --python hardware/mechanical/RaceBox_Phase56_Blender_Assembly.py
"""

from pathlib import Path
import bpy
from mathutils import Vector

# --- KONFIGURASI PATH ---
CAD_DIR = Path.home() / "RaceBox_CAD"
_REPO_ROOT = Path(__file__).resolve().parents[2]
_CANDIDATE_DIRS = [
    _REPO_ROOT / "hardware" / "output" / "pcb1-phase5.6-perimeter-20270102",
    _REPO_ROOT / "hardware" / "output" / "pcb1-phase5.6-hasl-20270102",
    _REPO_ROOT / "hardware" / "output" / "pcb1-phase5.6-audit-20270102",
    Path.home() / "repos" / "racebox-diy" / "hardware" / "output" / "pcb1-phase5.6-perimeter-20270102",
    Path.home() / "repos" / "racebox-diy" / "hardware" / "output" / "pcb1-phase5.6-hasl-20270102",
    Path.home() / "repos" / "racebox-diy" / "hardware" / "output" / "pcb1-phase5.6-audit-20270102",
]
REPO_EXPORT_DIR = next((p for p in _CANDIDATE_DIRS if p.exists()), _CANDIDATE_DIRS[0])
OUT_BLEND = CAD_DIR / "RaceBox_Phase56_Assembly.blend"

FPS = 30
FRAME_END = 450  # 15 detik
MM = 0.001       # mm -> meter Blender

# (nama_collection, z_explode_mm, material_preset)
PART_CONFIG = [
    ("Front_Bezel_Insert",  +98.0, "casing_matte"),
    ("LED_Diffuser",        +84.0, "diffuser_clear"),
    ("Button_Caps",         +70.0, "tpu_accent"),
    ("Front_Shell",         +52.0, "casing_matte"),
    ("MSP3520",             +28.0, "lcd_module"),
    ("Thermal_Pads_U2_U6",  +14.0, "thermal_pad"),
    ("PCB_Main",              0.0, "pcb_black"),
    ("Cells_21700_BR1220",  -32.0, "cell_21700"),
    ("Gasket_And_Flaps",    -52.0, "tpu_dark"),
    ("Rear_Shell",          -76.0, "casing_matte"),
    ("Battery_Door",       -106.0, "casing_matte"),
    ("Fasteners_M3_M8",    -128.0, "steel"),
]

# Placeholder dummy sizes (dx, dy, dz, center_x, center_y, center_z) dalam mm (Phase 5.6!)
DUMMY_BOXES = {
    "Front_Bezel_Insert": (136.0, 72.0,  1.0,  66.0, 34.00,  21.0),
    "LED_Diffuser":       ( 33.6,  4.2,  2.4,  76.0, 63.27,  19.6),
    "Button_Caps":        (120.0, 31.0,  3.2,  66.0, 34.00,  19.0),
    "Front_Shell":        (140.0, 76.0, 20.6,  66.0, 34.00,  10.3),
    "MSP3520":            ( 98.0, 56.34, 5.8,  66.0, 30.37,  15.5),
    "Thermal_Pads_U2_U6": ( 30.0, 10.0,  1.8,  56.5, 11.00,   3.0),
    "PCB_Main":           (132.0, 68.0,  1.6,  66.0, 34.00,   0.8),
    "Cells_21700_BR1220": ( 70.5, 21.4, 21.4,  70.0, 26.37, -11.5),
    "Gasket_And_Flaps":   (136.0, 72.0,  1.8,  66.0, 34.00,  -1.0),
    "Rear_Shell":         (140.0, 76.0, 23.0,  66.0, 34.00, -11.5),
    "Battery_Door":       (107.0, 38.0,  2.2,  69.0, 26.50, -24.1),
    "Fasteners_M3_M8":    ( 95.0, 52.0,  4.0,  66.0, 30.37, -26.5),
}


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_scene():
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "MILLIMETERS"
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = FRAME_END
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True

    vt_items = [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items]
    scene.view_settings.view_transform = "AgX" if "AgX" in vt_items else "Filmic"

    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.025, 0.028, 0.035, 1.0)
        bg.inputs["Strength"].default_value = 0.6


def set_bsdf_input(bsdf, names, value):
    for n in names:
        if n in bsdf.inputs:
            bsdf.inputs[n].default_value = value
            return


def make_materials():
    mats = {}

    def new_pbr(name, color, metallic=0.0, rough=0.5, bump=0.0, trans=0.0, emit=None, emit_str=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = rough
        if trans > 0:
            set_bsdf_input(bsdf, ["Transmission Weight", "Transmission"], trans)
        if emit is not None:
            set_bsdf_input(bsdf, ["Emission Color", "Emission"], (*emit, 1.0))
            set_bsdf_input(bsdf, ["Emission Strength"], emit_str)
        if bump > 0:
            noise = nt.nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = 750.0
            noise.inputs["Detail"].default_value = 6.0
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump
            bmp.inputs["Distance"].default_value = 0.0002
            nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    mats["casing_matte"] = new_pbr("Mat_Casing_ASA", (0.055, 0.06, 0.07), rough=0.52, bump=0.05)
    mats["tpu_dark"] = new_pbr("Mat_TPU_95A", (0.14, 0.15, 0.17), rough=0.72, bump=0.03)
    mats["tpu_accent"] = new_pbr("Mat_TPU_Red", (0.68, 0.09, 0.09), rough=0.65, bump=0.03)
    mats["diffuser_clear"] = new_pbr(
        "Mat_LED_Diffuser", (0.88, 0.92, 0.98), rough=0.16, trans=0.85,
        emit=(0.1, 0.9, 0.25), emit_str=0.0
    )
    mats["lcd_module"] = new_pbr(
        "Mat_MSP3520", (0.04, 0.08, 0.14), rough=0.12,
        emit=(0.08, 0.72, 0.95), emit_str=1.0
    )
    mats["thermal_pad"] = new_pbr("Mat_Thermal_Pad", (0.20, 0.55, 0.85), rough=0.65)
    mats["cell_21700"] = new_pbr("Mat_21700_Cell", (0.10, 0.35, 0.75), metallic=0.2, rough=0.28)
    mats["steel"] = new_pbr("Mat_SS304", (0.76, 0.78, 0.80), metallic=1.0, rough=0.26)
    mats["pcb_black"] = new_pbr("Mat_PCB_Phase56", (0.03, 0.08, 0.05), rough=0.42)

    # Pasang tekstur Phase 5.6 top.png bila tersedia di repo lokal
    top_png = REPO_EXPORT_DIR / "top.png"
    if top_png.exists():
        nt = mats["pcb_black"].node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(top_png), check_existing=True)
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    return mats


def create_dummy_part(name, col):
    dx, dy, dz, cx, cy, cz = DUMMY_BOXES[name]
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx * MM, cy * MM, cz * MM))
    obj = bpy.context.active_object
    obj.name = f"{name}_DUMMY"
    obj.scale = (dx * MM, dy * MM, dz * MM)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return [obj]


def import_part(name, col, mat):
    objs = []
    candidates = [
        CAD_DIR / "gltf" / f"{name}.glb",
        CAD_DIR / "gltf" / f"{name}.gltf",
        CAD_DIR / "stl" / f"{name}.stl",
        CAD_DIR / f"{name}.glb",
        CAD_DIR / f"{name}.stl",
    ]
    for p in candidates:
        if p.exists():
            before = set(bpy.data.objects)
            if p.suffix.lower() in (".glb", ".gltf"):
                bpy.ops.import_scene.gltf(filepath=str(p))
            elif p.suffix.lower() == ".stl":
                if hasattr(bpy.ops.wm, "stl_import"):
                    bpy.ops.wm.stl_import(filepath=str(p), global_scale=MM)
                else:
                    bpy.ops.import_mesh.stl(filepath=str(p), global_scale=MM)
            objs = [o for o in bpy.data.objects if o not in before]
            for o in objs:
                for c in list(o.users_collection):
                    c.objects.unlink(o)
                col.objects.link(o)
            break

    if not objs:
        objs = create_dummy_part(name, col)

    for o in objs:
        if o.type == "MESH" and len(o.data.materials) == 0:
            o.data.materials.append(mat)
    return objs


def make_parent_pivot(name, col, center=(66.0, 34.0, 0.0)):
    empty = bpy.data.objects.new(f"PIVOT_{name}", None)
    empty.location = Vector(center) * MM
    col.objects.link(empty)
    return empty


def animate_explode(pivot, z_offset_mm):
    base = pivot.location.copy()
    exp = base + Vector((0.0, 0.0, z_offset_mm * MM))

    for frame, loc in [
        (1, base),
        (60, base),
        (180, exp),
        (270, exp),
        (390, base),
        (FRAME_END, base),
    ]:
        pivot.location = loc
        pivot.keyframe_insert(data_path="location", frame=frame)


def animate_led_sweep(mat):
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    sock = bsdf.inputs.get("Emission Strength")
    if not sock:
        return
    emit_col = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
    for f, v, col in [
        (1,   0.0, (0.05, 0.95, 0.25, 1.0)),
        (25,  4.0, (0.05, 0.95, 0.25, 1.0)),
        (55,  5.0, (0.98, 0.78, 0.05, 1.0)),
        (65,  0.0, (0.98, 0.15, 0.10, 1.0)),
        (390, 0.0, (0.05, 0.95, 0.25, 1.0)),
        (415, 5.5, (0.05, 0.95, 0.25, 1.0)),
        (432, 6.0, (0.98, 0.78, 0.05, 1.0)),
        (448, 7.0, (0.98, 0.12, 0.08, 1.0)),
    ]:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)
        if emit_col:
            emit_col.default_value = col
            emit_col.keyframe_insert("default_value", frame=f)


def setup_studio_and_camera():
    target = bpy.data.objects.new("CAM_Target", None)
    target.location = (66.0 * MM, 34.0 * MM, 0.0)
    bpy.context.scene.collection.objects.link(target)

    lights = [
        ("KeyLight",  (0.24, -0.22, 0.26), 12.0, 0.25, (1.0, 0.97, 0.94)),
        ("FillLight", (-0.20, -0.18, 0.16), 5.0, 0.30, (0.85, 0.92, 1.0)),
        ("RimLight",  (0.06,  0.26, 0.20), 10.0, 0.20, (0.95, 0.97, 1.0)),
    ]
    for name, loc, power, size, col in lights:
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = power
        ld.size = size
        ld.color = col
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        c = lo.constraints.new("TRACK_TO")
        c.target = target
        c.track_axis = "TRACK_NEGATIVE_Z"
        c.up_axis = "UP_Y"
        bpy.context.scene.collection.objects.link(lo)

    cd = bpy.data.cameras.new("MainCam")
    cd.lens = 50.0
    cam = bpy.data.objects.new("MainCam", cd)
    tc = cam.constraints.new("TRACK_TO")
    tc.target = target
    tc.track_axis = "TRACK_NEGATIVE_Z"
    tc.up_axis = "UP_Y"
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    keyframes = [
        (1,   (0.066, -0.225, 0.105)),
        (60,  (0.115, -0.205, 0.115)),
        (180, (0.285, -0.275, 0.155)),
        (240, (0.295,  0.225, 0.085)),
        (270, (0.270,  0.245, 0.095)),
        (390, (0.095, -0.215, 0.100)),
        (450, (0.066, -0.200, 0.088)),
    ]
    for f, pos in keyframes:
        cam.location = pos
        cam.keyframe_insert("location", frame=f)


def main():
    clear_scene()
    setup_scene()
    mats = make_materials()

    for idx, (name, z_exp, mat_key) in enumerate(PART_CONFIG, start=1):
        col = bpy.data.collections.new(f"{idx:02d}_{name}")
        bpy.context.scene.collection.children.link(col)
        pivot = make_parent_pivot(name, col)
        objs = import_part(name, col, mats[mat_key])
        for o in objs:
            o.parent = pivot
            o.matrix_parent_inverse = pivot.matrix_world.inverted()
        animate_explode(pivot, z_exp)

    animate_led_sweep(mats["diffuser_clear"])
    setup_studio_and_camera()

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print(f"[OK] Saved Phase 5.6 Blender assembly to: {OUT_BLEND}")


if __name__ == "__main__":
    main()
