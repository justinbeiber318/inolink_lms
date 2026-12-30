"""Render ảnh mẫu phong cách docs/phong_cach.png. Chỉ để tham khảo, không phải bài học.

blender blender/mau/mau.blend --background --python blender/mau/anh_phong_cach.py
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

THU_MUC = Path(__file__).resolve().parent
sys.path.insert(0, str(THU_MUC))
from vat_lieu import tao_vat_lieu  # noqa: E402

VL = tao_vat_lieu()
PI = math.pi


# ---------- Hàm dựng khối ----------
def vat(ten, bm, mau, vt=(0, 0, 0), bo=0.012, muot=35):
    """Tạo vật thể từ bmesh. bo: bề rộng vát cạnh; muot: góc làm mượt, 0 là để mặt phẳng."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(VL[mau])
    if muot:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(muot))
    o = bpy.data.objects.new(ten, me)
    o.location = vt
    bpy.context.scene.collection.objects.link(o)
    if bo:
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width, m.segments, m.limit_method = bo, 2, "ANGLE"
        m.harden_normals = True
    return o


def hop(ten, mau, kt, vt, bo=0.012):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=kt, verts=bm.verts)
    return vat(ten, bm, mau, vt, bo)


def dun(ten, mau, diem, day, vt, bo=0.012):
    """Đùn hình vẽ trên mặt XZ theo trục Y, dày `day`, tâm ở vt."""
    bm = bmesh.new()
    truoc = [bm.verts.new((x, -day / 2, z)) for x, z in diem]
    sau = [bm.verts.new((x, day / 2, z)) for x, z in diem]
    bm.faces.new(truoc)
    bm.faces.new(sau[::-1])
    for i in range(len(diem)):
        j = (i + 1) % len(diem)
        bm.faces.new((truoc[i], truoc[j], sau[j], sau[i]))
    return vat(ten, bm, mau, vt, bo)


def tien(ten, mau, diem, vt, nam=False, canh=48):
    """Xoay biên dạng (bán kính, cao) quanh trục. nam=True thì trục nằm theo Y."""
    bm = bmesh.new()
    vong = []
    for r, z in diem:
        if r < 1e-6:
            vong.append([bm.verts.new((0, 0, z))])
        else:
            vong.append([bm.verts.new((r * math.cos(2 * PI * i / canh),
                                       r * math.sin(2 * PI * i / canh), z)) for i in range(canh)])
    for a, b in zip(vong, vong[1:]):
        for i in range(canh):
            j = (i + 1) % canh
            mat = [a[0]] if len(a) == 1 else [a[i], a[j]]
            mat += [b[0]] if len(b) == 1 else [b[j], b[i]]
            if len(mat) > 2:
                bm.faces.new(mat)
    if nam:
        for v in bm.verts:
            v.co = Vector((v.co.x, -v.co.z, v.co.y))
    return vat(ten, bm, mau, vt, 0, 30)


def thanh(ten, mau, a, b, r):
    """Thanh tròn nối hai điểm."""
    a, b = Vector(a), Vector(b)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=r, radius2=r, depth=(b - a).length)
    bmesh.ops.rotate(bm, matrix=(b - a).to_track_quat("Z", "Y").to_matrix(), verts=bm.verts)
    return vat(ten, bm, mau, (a + b) / 2, 0)


def tan_la(ten, mau, r, vt, rd):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    for v in bm.verts:
        v.co *= rd.uniform(0.86, 1.12)
        v.co.z *= 0.85
    return vat(ten, bm, mau, vt, 0, 0)


# ---------- Các vật mẫu ----------
def nen():
    hop("dat_nen", "dat", (9, 6.4, 0.3), (0, 0.4, -0.27))
    hop("co", "co", (9, 6.4, 0.12), (0, 0.4, -0.06), 0.02)
    hop("duong", "nhua_duong", (9, 1.9, 0.03), (0, -1.05, 0.005), 0)
    for i in range(8):
        hop(f"vach_{i}", "trang", (0.6, 0.07, 0.012), (-3.95 + i * 1.13, -1.05, 0.022), 0)
    for k, y in (("sau", 0.02), ("truoc", -2.12)):
        for i in range(9):
            hop(f"via_{k}_{i}", "xam_nhat", (0.985, 0.24, 0.14), (-4 + i, y, 0.05), 0.015)


def nha(x, y):
    hop("mong", "xam", (2.5, 2.0, 0.14), (x, y, 0.07))
    dun("tuong", "tuong", [(-1.1, 0), (1.1, 0), (1.1, 1.4), (0, 2.15), (-1.1, 1.4)], 1.7, (x, y, 0.14), 0.008)
    # Mái: hai tấm dốc, trên có các hàng ngói
    doc = Vector((1.1, 0, -0.75)).normalized()
    len_tren = Vector((0.75, 0, 1.1)).normalized()
    for ben in (-1, 1):
        def d(t, h):
            p = doc * t + len_tren * h
            return (ben * p.x, 2.17 + p.z)
        dun(f"mai_{ben + 1}", "ngoi", [d(0, 0), d(1.6, 0), d(1.6, 0.07), d(0, 0.07)], 2.06, (x, y, 0.14), 0.006)
        for i in range(8):
            a = i * 0.2
            dun(f"ngoi_{ben + 1}_{i}", "ngoi",
                [d(a, 0.07), d(a + 0.2, 0.07), d(a + 0.2, 0.115), d(a, 0.075)], 2.06, (x, y, 0.14), 0.004)
    hop("noc", "ngoi", (0.2, 2.1, 0.09), (x, y, 2.42), 0.03)
    hop("ong_khoi", "ngoi", (0.3, 0.3, 0.75), (x + 0.6, y + 0.3, 2.35))
    hop("nap_ong_khoi", "xam", (0.38, 0.38, 0.07), (x + 0.6, y + 0.3, 2.75))
    t = y - 0.85  # mặt tường trước
    hop("khung_cua", "trang", (0.66, 0.08, 1.12), (x - 0.5, t, 0.7))
    hop("canh_cua", "go", (0.52, 0.08, 1.02), (x - 0.5, t - 0.02, 0.65))
    for z in (0.42, 0.9):
        hop(f"o_cua_{int(z * 100)}", "nau", (0.36, 0.02, 0.36), (x - 0.5, t - 0.062, z), 0.008)
    tien("tay_nam", "kim_loai", [(0, 0), (0.028, 0), (0.028, 0.05), (0, 0.05)], (x - 0.29, t - 0.06, 0.65), True, 16)
    hop("bac_them", "xam_nhat", (0.9, 0.35, 0.1), (x - 0.5, y - 1.12, 0.05))
    hop("khung_cua_so", "trang", (0.78, 0.08, 0.7), (x + 0.5, t, 0.95))
    for i, (dx, dz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        hop(f"kinh_{i}", "kinh", (0.31, 0.02, 0.27), (x + 0.5 + dx * 0.17, t - 0.04, 0.95 + dz * 0.15), 0)
    hop("be_cua_so", "trang", (0.9, 0.18, 0.05), (x + 0.5, t - 0.05, 0.58))
    # Cửa sổ hông, phía máy ảnh nhìn thấy
    hop("khung_hong", "trang", (0.08, 0.8, 0.7), (x + 1.1, y, 0.95))
    for i, dy in enumerate((-0.18, 0.18)):
        hop(f"kinh_hong_{i}", "kinh", (0.02, 0.32, 0.56), (x + 1.14, y + dy, 0.95), 0)


def cay(ten, x, y, k, rd):
    tien(f"{ten}_than", "nau", [(0, 0), (0.17 * k, 0), (0.1 * k, 0.25 * k), (0.075 * k, 1.1 * k), (0, 1.1 * k)],
         (x, y, 0), canh=10)
    thanh(f"{ten}_canh", "nau", (x, y, 0.65 * k), (x + 0.3 * k, y - 0.1, 1.05 * k), 0.035 * k)
    for i, (dx, dy, z, r) in enumerate(((0, 0, 1.45, 0.5), (0.38, -0.1, 1.2, 0.36), (-0.36, 0.05, 1.22, 0.38),
                                        (0.05, -0.32, 1.15, 0.34), (0.08, 0.05, 1.85, 0.36))):
        tan_la(f"{ten}_la_{i}", "la_sang" if i % 2 else "la_dam", r * k, (x + dx * k, y + dy * k, z * k), rd)


def xe(x, y):
    def cung(tam):
        return [(tam + 0.31 * math.cos(PI * i / 14), 0.27 + 0.31 * math.sin(PI * i / 14)) for i in range(15)]
    than = [(-1.27, 0.27), (-1.3, 0.55), (-1.24, 0.76), (-1.05, 0.82), (0.55, 0.84), (0.95, 0.77), (1.22, 0.66),
            (1.29, 0.5), (1.27, 0.27)] + cung(0.8) + cung(-0.8)
    dun("xe_than", "do", than, 1.06, (x, y, 0), 0.03)
    hop("xe_gam", "den", (2.3, 0.86, 0.3), (x, y, 0.36), 0)
    # Khoang kính vát, trụ và nóc
    duoi, tren = (-0.98, 0.52, 0.5, 0.81), (-0.7, 0.12, 0.4, 1.23)
    bm = bmesh.new()
    v = [bm.verts.new((px, py, z)) for x1, x2, w, z in (duoi, tren)
         for px, py in ((x1, -w), (x2, -w), (x2, w), (x1, w))]
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([v[i] for i in f])
    vat("xe_kinh", bm, "kinh", (x, y, 0), 0)
    dun("xe_noc", "do", [(-0.76, 1.2), (0.17, 1.2), (0.08, 1.27), (-0.66, 1.27)], 0.86, (x, y, 0), 0.025)
    for ben in (-1, 1):
        for i, (a, b) in enumerate(((-0.98, -0.7), (-0.22, -0.26), (0.52, 0.12))):
            thanh(f"xe_tru_{ben + 1}_{i}", "do", (x + a, y + ben * 0.495, 0.81), (x + b, y + ben * 0.4, 1.22), 0.032)
        m = y + ben * 0.533
        for i, dx in enumerate((-0.42, 0.42)):
            hop(f"xe_khe_{ben + 1}_{i}", "den", (0.012, 0.008, 0.42), (x + dx, m, 0.57), 0)
        hop(f"xe_tay_{ben + 1}", "kim_loai", (0.15, 0.03, 0.03), (x - 0.24, m, 0.7), 0.008)
        hop(f"xe_nep_{ben + 1}", "den", (0.98, 0.03, 0.06), (x, m, 0.33), 0.008)
        hop(f"xe_guong_{ben + 1}", "do", (0.1, 0.14, 0.1), (x + 0.42, y + ben * 0.58, 0.9), 0.02)
        hop(f"xe_den_truoc_{ben + 1}", "trang", (0.06, 0.24, 0.12), (x + 1.255, y + ben * 0.36, 0.58), 0.015)
        hop(f"xe_den_sau_{ben + 1}", "cam", (0.05, 0.2, 0.12), (x - 1.28, y + ben * 0.38, 0.62), 0.015)
    hop("xe_luoi", "den", (0.05, 0.4, 0.13), (x + 1.27, y, 0.53), 0.01)
    for i, dx in enumerate((1.29, -1.29)):
        hop(f"xe_can_{i}", "xam", (0.09, 1.08, 0.13), (x + dx, y, 0.33), 0.025)
    for i, (dx, ben) in enumerate(((-0.8, -1), (0.8, -1), (-0.8, 1), (0.8, 1))):
        g = ben * -1
        vt = (x + dx, y + ben * 0.44, 0.27)
        lop = [(0.17, -0.1), (0.24, -0.11), (0.27, -0.08), (0.27, 0.08), (0.24, 0.11), (0.17, 0.1), (0.17, -0.1)]
        tien(f"lop_{i}", "cao_su", lop, vt, True)
        tien(f"long_mam_{i}", "den", [(0, 0.03 * g), (0.175, 0.03 * g)], vt, True)
        tien(f"vanh_{i}", "kim_loai", [(0.15, 0.05 * g), (0.15, 0.1 * g), (0.175, 0.105 * g), (0.175, 0.05 * g)], vt, True)
        tien(f"truc_{i}", "kim_loai", [(0.045, 0.03 * g), (0.045, 0.1 * g), (0, 0.105 * g)], vt, True, 24)
        for n in range(5):
            goc = 2 * PI * n / 5 + PI / 2
            yy = vt[1] - 0.075 * g
            thanh(f"nan_{i}_{n}", "kim_loai", (vt[0], yy, vt[2]),
                  (vt[0] + 0.16 * math.cos(goc), yy, vt[2] + 0.16 * math.sin(goc)), 0.022)


def coc(ten, nuoc, x, y, z):
    # Thành cốc có độ dày, nước nằm gọn bên trong
    tien(f"{ten}_vo", "nhua_trong", [(0, 0), (0.27, 0), (0.33, 0.8), (0.3, 0.8), (0.245, 0.05), (0, 0.05)], (x, y, z))
    tien(f"{ten}_nuoc", nuoc, [(0, 0.055), (0.24, 0.055), (0.281, 0.56), (0, 0.56)], (x, y, z))
    tien(f"{ten}_mieng", "trang", [(0.298, 0.79), (0.332, 0.79), (0.334, 0.81), (0.298, 0.81), (0.298, 0.79)], (x, y, z))


def ban_go(x, y):
    hop("mat_ban", "go", (2.5, 1.0, 0.09), (x, y, 0.62), 0.015)
    for i, (dx, dy) in enumerate(((-1.1, -0.38), (1.1, -0.38), (-1.1, 0.38), (1.1, 0.38))):
        hop(f"chan_ban_{i}", "nau", (0.11, 0.11, 0.58), (x + dx, y + dy, 0.29))
    coc("coc_duc", "nuoc_duc", x - 0.85, y, 0.665)
    coc("coc_sach", "nuoc_trong", x - 0.08, y, 0.665)
    # Trống: phình trên, thắt giữa, loe chân
    tien("trong", "dong", [(0, 0), (0.36, 0), (0.37, 0.04), (0.27, 0.22), (0.27, 0.3), (0.37, 0.4), (0.38, 0.47),
                           (0.34, 0.53), (0.41, 0.55), (0.41, 0.58), (0.38, 0.585), (0.37, 0.57), (0.28, 0.57),
                           (0.27, 0.585), (0.25, 0.57), (0.14, 0.57), (0.13, 0.585), (0, 0.585)], (x + 0.78, y, 0.665))


def dung_canh():
    rd = random.Random(4)
    nen()
    nha(-2.7, 1.75)
    cay("cay_a", -0.45, 2.7, 1.1, rd)
    cay("cay_b", 3.75, 2.75, 1.25, rd)
    xe(-0.3, -1.3)
    ban_go(2.15, 1.2)


# ---------- Ánh sáng, máy ảnh, render ----------
def dat_may_anh():
    canh = bpy.context.scene
    tam = Vector((0.1, 0.35, 0.55))
    cam = bpy.data.objects.new("may_anh", bpy.data.cameras.new("may_anh"))
    cam.location = (6.0, -11.5, 6.2)
    cam.rotation_euler = (tam - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 43
    nang = bpy.data.objects.new("nang", bpy.data.lights.new("nang", "SUN"))
    nang.rotation_euler = Vector((-0.75, 0.62, -1.0)).to_track_quat("-Z", "Y").to_euler()
    nang.data.energy, nang.data.angle = 3.6, math.radians(1.5)
    nang.data.color = (1, 0.95, 0.86)
    for o in (cam, nang):
        canh.collection.objects.link(o)
    canh.camera = cam
    # Trời chuyển sắc để kính, kim loại và sơn có thứ mà phản chiếu
    troi = bpy.data.worlds.new("troi")
    troi.use_nodes = True
    nut, noi = troi.node_tree.nodes, troi.node_tree.links
    nen_troi = next(n for n in nut if n.type == "BACKGROUND")
    toa_do, tach, dai = (nut.new(f"ShaderNode{t}") for t in ("TexCoord", "SeparateXYZ", "ValToRGB"))
    noi.new(toa_do.outputs["Generated"], tach.inputs[0])
    noi.new(tach.outputs[2], dai.inputs[0])
    noi.new(dai.outputs[0], nen_troi.inputs["Color"])
    e = dai.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.75, 0.87, 0.96, 1)
    e[1].position, e[1].color = 0.7, (0.16, 0.4, 0.8, 1)
    nen_troi.inputs["Strength"].default_value = 0.75
    canh.world = troi


def render(ti_le=100, mau=64):
    canh = bpy.context.scene
    r = canh.render
    r.engine = "CYCLES"
    canh.cycles.samples = mau
    canh.cycles.use_denoising = True
    canh.cycles.seed = 0
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1600, 900, ti_le
    canh.view_settings.view_transform = "Standard"  # màu gần với web nhất
    r.image_settings.file_format = "PNG"
    r.filepath = str(THU_MUC.parents[1] / "docs" / "phong_cach.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    dung_canh()
    dat_may_anh()
    render()
