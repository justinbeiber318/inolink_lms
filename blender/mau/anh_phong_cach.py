"""Render ảnh mẫu phong cách docs/phong_cach.png. Chỉ để tham khảo, không phải bài học.

blender blender/mau/mau.blend --background --python blender/mau/anh_phong_cach.py
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

THU_MUC = Path(__file__).resolve().parent
sys.path.insert(0, str(THU_MUC))
from vat_lieu import tao_vat_lieu  # noqa: E402

VL = tao_vat_lieu()


def xong(ten, mau, bo=0.04):
    o = bpy.context.object
    o.name = ten
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.materials.append(VL[mau])
    if bo:
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width, m.segments, m.limit_method = bo, 3, "ANGLE"
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    return o


def hop(ten, mau, kt, vt, bo=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=vt)
    bpy.context.object.scale = kt
    return xong(ten, mau, bo)


def tru(ten, mau, r, cao, vt, xoay=(0, 0, 0), bo=0.03, r2=None, canh=32):
    bpy.ops.mesh.primitive_cone_add(vertices=canh, radius1=r, radius2=r if r2 is None else r2,
                                    depth=cao, location=vt, rotation=xoay)
    return xong(ten, mau, bo)


def cau(ten, mau, r, vt):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r, location=vt)
    return xong(ten, mau, 0)


def dung_canh():
    hop("nen", "xanh_la", (9, 5.4, 0.3), (0, 0.6, -0.15), 0.1)
    # Nhà: hai màu chính, chi tiết lớn
    hop("nha", "trang", (1.9, 1.6, 1.5), (-2.9, 1.6, 0.75))
    tru("mai", "do", 1.65, 1.0, (-2.9, 1.6, 2.0), (0, 0, math.pi / 4), r2=0.12, canh=4, bo=0.06)
    hop("cua", "go", (0.45, 0.1, 0.85), (-3.2, 0.8, 0.43), 0.02)
    hop("cua_so", "xanh_nhat", (0.5, 0.1, 0.45), (-2.4, 0.8, 0.9), 0.02)
    # Cây
    for i, (x, y, k) in enumerate(((-1.1, 2.3, 1.0), (3.7, 2.4, 1.15))):
        tru(f"than_{i}", "nau", 0.13 * k, 0.8 * k, (x, y, 0.4 * k))
        cau(f"la_{i}", "xanh_la_dam", 0.6 * k, (x, y, 1.2 * k))
        cau(f"la_nho_{i}", "xanh_la_dam", 0.4 * k, (x + 0.35 * k, y - 0.2, 0.95 * k))
    # Xe
    hop("xe_than", "xanh_duong", (1.9, 0.95, 0.5), (0.5, 0.6, 0.5), 0.12)
    hop("xe_cabin", "xanh_nhat", (1.0, 0.8, 0.45), (0.4, 0.6, 0.95), 0.12)
    for i, (x, y) in enumerate(((-0.1, 0.12), (1.1, 0.12), (-0.1, 1.08), (1.1, 1.08))):
        tru(f"banh_{i}", "den", 0.27, 0.2, (x, y, 0.27), (math.pi / 2, 0, 0))
        tru(f"mam_{i}", "xam_nhat", 0.13, 0.24, (x, y, 0.27), (math.pi / 2, 0, 0), 0.01)
    # Vật liệu đặc biệt: trong suốt, kim loại, phát sáng
    for i, (x, nuoc) in enumerate(((2.35, "nuoc_duc"), (3.25, "nuoc_trong"))):
        tru(f"nuoc_{i}", nuoc, 0.31, 0.55, (x, 0.1, 0.33), bo=0)
        tru(f"coc_{i}", "nhua_trong", 0.37, 0.95, (x, 0.1, 0.48))
    tru("trong_dong", "dong", 0.5, 0.6, (2.3, 1.7, 0.3), r2=0.4)
    cau("den_sang", "phat_sang", 0.32, (0.9, 2.6, 2.4))
    # Dải màu phía trước
    for i, ten in enumerate(VL):
        hop("o_" + ten, ten, (0.36, 0.36, 0.36), (-4.0 + i * 0.4, -1.55, 0.18), 0.05)


def dat_may_anh():
    canh = bpy.context.scene
    tam = Vector((0, 0.45, 0.55))
    cam = bpy.data.objects.new("may_anh", bpy.data.cameras.new("may_anh"))
    cam.location = (0.0, -12.5, 7.2)
    cam.rotation_euler = (tam - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 48
    den = bpy.data.objects.new("nang", bpy.data.lights.new("nang", "SUN"))
    den.rotation_euler = (math.radians(42), math.radians(-18), math.radians(-25))
    den.data.energy, den.data.angle = 2.2, math.radians(8)
    for o in (cam, den):
        canh.collection.objects.link(o)
    canh.camera = cam
    the_gioi = bpy.data.worlds.new("nen_troi")
    the_gioi.use_nodes = True
    n = next(n for n in the_gioi.node_tree.nodes if n.type == "BACKGROUND")
    n.inputs["Color"].default_value = (0.86, 0.92, 1, 1)
    n.inputs["Strength"].default_value = 0.6
    canh.world = the_gioi


def render():
    canh = bpy.context.scene
    r = canh.render
    r.engine = "CYCLES"
    canh.cycles.samples = 64
    canh.cycles.use_denoising = True
    canh.cycles.seed = 0
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1600, 900, 100
    canh.view_settings.view_transform = "Standard"  # màu gần với web nhất
    r.image_settings.file_format = "PNG"
    r.filepath = str(THU_MUC.parents[1] / "docs" / "phong_cach.png")
    bpy.ops.render.render(write_still=True)


dung_canh()
dat_may_anh()
render()
