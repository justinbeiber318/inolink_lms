"""Dựng cảnh lớp 9: Vườn rau IoT, theo ảnh trong anh-minh-hoa/lop-9/.

blender --background --factory-startup --python blender/lop-9/dung_lop9.py -- --ghi-de

Script dựng cả hình lẫn hoạt ảnh. Không chạy lại nếu đã chỉnh tay lop9.blend.
Mặt sân ở Z = 0. Bốn luống xếp chéo 45 độ quanh tâm C, ống tưới chạy giữa.
Trong khu luống dùng toạ độ (a, b): a dọc theo ống, về phía sau bên phải; b vuông góc, về phía sau bên trái.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

THU_MUC = Path(__file__).resolve().parent
sys.path[:0] = [str(THU_MUC.parent / "lop-1"), str(THU_MUC.parent / "lop-2")]
from dung_lop1 import DAT, PI, Khoi, la_cay, luoi_cay  # noqa: E402
from dung_lop2 import xoay_x  # noqa: E402
from lua_khoi import _anh, _dai, _them_kenh, _vat_lieu  # noqa: E402

C = Vector((0.3, -0.75, 0))
XOAY = Matrix.Rotation(PI / 4, 4, "Z")
G = DAT(C) @ XOAY
LA, LB = 1.13, 0.74                                  # nửa dài, nửa rộng phần đất mỗi luống
LUONG = {"xa_lach": (-1.33, 1.13), "ca_rot": (1.33, 1.13), "bap_cai": (-1.33, -1.13), "cai": (1.33, -1.13)}
Z_DAT = 0.42
Z_ONG = 0.2
VOI = [(-1.6, 1.0), (-0.55, 1.45), (0.55, 1.45), (1.6, 1.0)]   # vị trí dọc ống, tầm phun
Z_VOI = 1.0
BE = Vector((-3.25, 2.3, 0))
BE_R, BE_DAY, BE_CAO = 0.86, 0.2, 1.75
BOM = Vector((-1.55, 2.25, 0))


def ong(k, mau, a, b, r, canh=16):
    a, b = Vector(a), Vector(b)
    k.tien(mau, [(0, -r * 0.6), (r * 0.7, -r * 0.5), (r, 0), (r, (b - a).length), (r * 0.7, (b - a).length + r * 0.5), (0, (b - a).length + r * 0.6)],
           canh=canh, M=DAT(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4())


def ong_gap(k, mau, diem, r, canh=16):
    """Ống gấp khúc, mỗi góc bo tròn."""
    P = [Vector(p) for p in diem]
    ds = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        bo = min(0.16, (b - a).length * 0.45, (c - b).length * 0.45)
        p, q = b + (a - b).normalized() * bo, b + (c - b).normalized() * bo
        ds += [p * (1 - t) ** 2 + b * 2 * t * (1 - t) + q * t * t for t in np.linspace(0, 1, 7)]
    ds.append(P[-1])
    bm, vong = bmesh.new(), []
    b1 = (ds[1] - ds[0]).orthogonal().normalized()
    for i, p in enumerate(ds):
        h = (ds[min(i + 1, len(ds) - 1)] - ds[max(i - 1, 0)]).normalized()
        b1 = (b1 - h * b1.dot(h)).normalized()
        b2 = h.cross(b1)
        vong.append([bm.verts.new(p + (b1 * math.cos(2 * PI * j / canh) + b2 * math.sin(2 * PI * j / canh)) * r) for j in range(canh)])
    for u, v in zip(vong, vong[1:]):
        for j in range(canh):
            bm.faces.new((u[j], u[(j + 1) % canh], v[(j + 1) % canh], v[j]))
    bm.faces.new(vong[0][::-1])
    bm.faces.new(vong[-1])
    k.them(bm, mau)


def vanh(k, mau, R, r, z, canh=48, M=None):
    k.tien(mau, [(R + r * math.cos(PI * i / 4), z + r * math.sin(PI * i / 4)) for i in range(9)], canh=canh, M=M)


def cao_dat(a, b):
    """Độ gồ ghề của mặt đất trong luống."""
    return 0.035 * noise.noise(Vector((a * 2.3, b * 2.3, 1))) + 0.014 * noise.noise(Vector((a * 8, b * 8, 5)))


# ---------- Sân vườn ----------
LOI_DI = [(-5.1, -3.9), (-4.2, -3.5), (-3.55, -2.7), (-3.35, -1.6), (-3.3, -0.5), (-2.9, 0.4), (-2.3, 1.0)]


def san_vuon():
    rd = random.Random(3)
    k = Khoi("san_vuon")
    k.hop("co", (9.9, 9.4, 0.1), (0, 0, -0.05), 0.03, doan=2)
    k.hop("dat", (9.9, 9.4, 0.22), (0, 0, -0.21), 0.03)
    # Lối đi đất, mép uốn nhẹ
    P = [Vector((*p, 0)) for p in LOI_DI]
    ds = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for t in np.linspace(0, 1, 8, endpoint=False):
            ds.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    bm, hai = bmesh.new(), []
    for i, p in enumerate(ds):
        h = (ds[min(i + 1, len(ds) - 1)] - ds[max(i - 1, 0)]).normalized()
        n = Vector((-h.y, h.x, 0))
        w = 0.42 * min(1, (len(ds) - i) / 8) + 0.05 * math.sin(i * 1.3)
        hai.append([bm.verts.new((max(-4.94, q.x), q.y, 0.012)) for q in (p + n * w, p - n * (w + 0.03 * math.sin(i * 2.1)))])
    for a, b in zip(hai, hai[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    k.them(bm, "go_nhat")
    k.bm.faces.ensure_lookup_table()
    bmesh.ops.reverse_faces(k.bm, faces=[f for f in k.bm.faces[-len(ds) + 1:] if f.normal.z < 0])
    for i in range(22):                              # sỏi trên lối đi
        p, c = rd.choice(ds[4:-4]), rd.uniform(0.02, 0.045)
        k.tien("gach_he", [(0, 0), (c, 0), (c * 0.7, c * 0.45), (0, c * 0.5)], (p.x + rd.uniform(-0.3, 0.3), p.y + rd.uniform(-0.3, 0.3), 0.012), 7)

    def trong():
        while True:
            x, y = rd.uniform(-4.7, 4.7), rd.uniform(-4.5, 3.9)
            q = G.inverted() @ Vector((x, y, 0))
            if abs(q.x) > 2.65 or abs(q.y) > 2.1:
                if min((Vector((x, y, 0)) - p).length for p in ds) > 0.55 and (Vector((x, y, 0)) - BE).length > 1.35 and not (abs(x - BOM.x) < 0.9 and 0.6 < y < 2.8):
                    return x, y
    for i in range(80):                              # khóm cỏ
        x, y = trong()
        for j in range(5):
            a, c = rd.uniform(0, 6.3), rd.uniform(0.09, 0.19)
            M = DAT((x + 0.03 * math.cos(a), y + 0.03 * math.sin(a), 0)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(rd.uniform(0.15, 0.5), 4, "Y")
            k.tien("la_sang" if j % 2 else "la_dam", [(0.013, 0), (0.01, c * 0.6), (0, c)], canh=4, M=M)
    for i in range(16):                              # hoa dại
        x, y = trong()
        hoa(k, (x, y, 0), rd.uniform(0.14, 0.22), ("trang", "vang")[i % 2], 0.036, rd)
    k.xong()

    k = Khoi("hang_rao")

    def doan_rao(p, q, dau=True):
        p, q = Vector((*p, 0)), Vector((*q, 0))
        L, goc = (q - p).length, math.atan2((q - p).y, (q - p).x)
        M = DAT(p) @ Matrix.Rotation(goc, 4, "Z")
        n = max(2, round(L / 0.33))
        for i in range(n + 1):
            x, h = L * i / n, rd.uniform(0.74, 0.86)
            cot = i in (0, n) and dau
            w = 0.085 if cot else 0.07
            h += 0.14 if cot else 0
            nghieng = M @ DAT((x, 0, 0)) @ Matrix.Rotation(rd.uniform(-0.03, 0.03), 4, "Y")
            k.dun("go" if cot or i % 3 else "go_sang", [(-w, 0), (w, 0), (w, h), (0, h + 0.09), (-w, h)], 0.1 if cot else 0.045, nghieng)
        for z in (0.26, 0.6):
            k.hop("go", (L, 0.05, 0.085), (L / 2, 0.045, z), 0.008, M)
    doan_rao((-4.75, 4.45), (4.75, 4.45))
    doan_rao((-4.75, -1.2), (-4.75, 4.45))
    doan_rao((4.75, 4.45), (4.75, -3.0))
    doan_rao((-3.3, -4.5), (-1.9, -4.5))
    doan_rao((1.9, -4.5), (3.5, -4.5))
    k.xong()

    luoi = luoi_cay(random.Random(11)).xong(muot=25)
    me = luoi.data
    bpy.data.objects.remove(luoi)
    for i, (x, y, tl, goc) in enumerate(((-4.15, 3.75, 1.15, 0), (1.95, 3.75, 1.3, 2.2)), 1):
        o = bpy.data.objects.new(f"cay_{i}", me.copy())
        o.data.name = o.name
        o.data.transform(Matrix.Rotation(goc, 4, "Z") @ Matrix.Scale(tl, 4))
        o.location = (x, y, 0)
        bpy.context.scene.collection.objects.link(o)
    bpy.data.meshes.remove(me)

    k = Khoi("bon_hoa")
    for x, y, w, d, loai in ((0.55, 4.0, 1.5, 0.5, 0), (4.1, 0.95, 0.75, 1.7, 1), (4.0, -2.35, 0.9, 1.0, 1)):
        for b in (-1, 1):                            # viền gạch
            for L, t in ((w, 0), (d, 1)):
                n = round(L / 0.2)
                for i in range(n):
                    u = -L / 2 + L * (i + 0.5) / n
                    vt = (x + u, y + b * d / 2, 0.06) if not t else (x + b * w / 2, y + u, 0.06)
                    k.hop("ngoi", (L / n - 0.012, 0.1, 0.12) if not t else (0.1, L / n - 0.012, 0.12), vt, 0.012)
        k.hop("nau", (w - 0.06, d - 0.06, 0.09), (x, y, 0.045), 0)
        if not loai:
            la_cay(k, [((x - w / 2 + 0.17 + i * 0.23, y + 0.05 * (-1) ** i, 0.2), 0.14) for i in range(6)], rd, 150, 0.06)
            for i in range(16):
                hoa(k, (x + rd.uniform(-w / 2 + 0.1, w / 2 - 0.1), y + rd.uniform(-d / 2 + 0.05, 0.1), 0.12), rd.uniform(0.16, 0.26), ("cam", "hong", "vang", "do")[i % 4], 0.05, rd)
        else:
            nh = [(-0.2, 0.55), (0.18, 0.2), (-0.15, -0.2), (0.17, -0.58)] if d > 1.2 else [(-0.22, 0.22), (0.2, 0.05), (-0.12, -0.28)]
            for i, (dx, dy) in enumerate(nh):
                huong_duong(k, (x + dx, y + dy, 0.08), rd.uniform(0.85, 1.2), rd)
            for i in range(9):
                hoa(k, (x + rd.uniform(-w / 2 + 0.08, w / 2 - 0.08), y + rd.uniform(-d / 2 + 0.08, d / 2 - 0.08), 0.08), rd.uniform(0.12, 0.2), ("vang", "cam")[i % 2], 0.04, rd)
    k.xong()


def canh_la(k, mau, M, dai, rong, cong=0.25):
    """Lá mỏng hai mặt, gốc ở gốc toạ độ, vươn theo +X."""
    bm, vong = bmesh.new(), []
    for i in range(4):
        u = i / 3
        w = rong * math.sin(PI * (0.08 + 0.92 * u) ** 0.8) / 2
        z = cong * dai * (u - 1.3 * u * u)
        vong.append([bm.verts.new((u * dai, e * w, z - abs(e) * 0.15 * w + t)) for e, t in ((-1, 0), (0, 0.004), (1, 0), (0, -0.004))])
    for a, b in zip(vong, vong[1:]):
        for j in range(4):
            bm.faces.new((a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]))
    k.them(bm, mau, M)


def hoa(k, vt, cao, mau, r, rd):
    k.tien("la_dam", [(0.009, 0), (0.007, cao)], vt, 5)
    M = DAT(Vector(vt) + Vector((0, 0, cao))) @ xoay_x(rd.uniform(0.3, 0.7))
    for j in range(6):
        k.tien(mau, [(0, -0.007), (r * 0.8, 0), (0, 0.009)], canh=5, M=M @ DAT((r * math.cos(j * PI / 3), r * math.sin(j * PI / 3), 0)))
    k.tien("cam" if mau != "cam" else "nau", [(r * 0.6, 0), (r * 0.45, 0.016), (0, 0.02)], canh=9, M=M)


def huong_duong(k, vt, cao, rd):
    vt = Vector(vt)
    k.tien("la_dam", [(0.024, 0), (0.018, cao)], vt, 8)
    for i in range(5):
        M = DAT(vt + Vector((0, 0, cao * (0.2 + 0.13 * i)))) @ Matrix.Rotation(i * 2.4 + rd.uniform(0, 1), 4, "Z") @ Matrix.Rotation(-0.35, 4, "Y")
        canh_la(k, "la_sang" if i % 2 else "la_dam", M, 0.27, 0.17)
    M = DAT(vt + Vector((0, -0.02, cao))) @ Matrix.Rotation(rd.uniform(-0.5, 0.2), 4, "Z") @ xoay_x(1.15)
    for v in (0, 1):
        for j in range(14):
            canh_la(k, "vang", M @ Matrix.Rotation(2 * PI * (j + v / 2) / 14, 4, "Z") @ DAT((0.085, 0, 0.008 * v)) @ Matrix.Rotation(-0.15 - 0.15 * v, 4, "Y"), 0.13, 0.06, 0.1)
    k.tien("nau", [(0, -0.01), (0.1, 0), (0.105, 0.02), (0.085, 0.04), (0, 0.045)], canh=22, M=M)
    k.tien("cam", [(0.1, 0.022), (0.106, 0.03), (0.092, 0.04)], canh=22, M=M)


# ---------- Luống đất ----------
def anh_dat(ten, moc, nut, tl=1):
    """Ảnh mặt đất. nut > 0 thì có vết nứt chân chim."""
    H, W = 240 // tl, 384 // tl
    rd = np.random.default_rng(9)
    y, x = np.mgrid[0:H, 0:W]
    hat = rd.normal(0, 1, (H, W))
    tho = np.kron(rd.normal(0, 1, (H // 8, W // 8)), np.ones((8, 8)))
    for _ in range(6):
        tho = (tho + np.roll(tho, 2, 0) + np.roll(tho, -2, 0) + np.roll(tho, 2, 1) + np.roll(tho, -2, 1)) / 5
    v = 0.5 + 0.10 * hat + 0.45 * tho
    if nut:
        o = 22
        P = np.array([((j + rd.uniform(0.1, 0.9)) * o, (i + rd.uniform(0.1, 0.9)) * o) for i in range(-1, H // o + 2) for j in range(-1, W // o + 2)])
        meo = 3 * np.sin(y / 9) + 2 * np.sin(x / 5), 3 * np.sin(x / 8) + 2 * np.sin(y / 4)
        d = np.sort(np.stack([np.hypot(x + meo[0] - a, y + meo[1] - b) for a, b in P]), 0)[:2]
        v -= nut * np.clip(1 - (d[1] - d[0]) / 3.2, 0, 1)
    return _vat_lieu(ten, _anh(ten, _them_kenh(_dai(v, moc))))


def mat_dat(ten, vl, day):
    """Mặt đất của cả bốn luống trong một vật. day(a, b) là phần nhô thêm."""
    nx, ny, dinh, mat, uv = 35, 24, [], [], []
    for ca, cb in LUONG.values():
        goc = len(dinh)
        for b in np.linspace(cb - LB, cb + LB, ny):
            for a in np.linspace(ca - LA, ca + LA, nx):
                p = XOAY @ Vector((a, b, cao_dat(a, b) + day(a, b)))
                dinh.append(p)
                uv.append(((a + 2.6) / 5.2, (b + 2.6) / 5.2 * 1.6))
        mat += [(goc + j * nx + i, goc + j * nx + i + 1, goc + (j + 1) * nx + i + 1, goc + (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    me = bpy.data.meshes.new(ten)
    me.from_pydata(dinh, [], mat)
    next(n for n in vl.node_tree.nodes if n.type == "TEX_IMAGE").extension = "REPEAT"
    me.materials.append(vl)
    me.shade_smooth()
    lop = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        lop.uv[lp.index].vector = uv[lp.vertex_index]
    o = bpy.data.objects.new(ten, me)
    o.location = C + Vector((0, 0, Z_DAT))
    bpy.context.scene.collection.objects.link(o)
    return o


def luong():
    k = Khoi("luong_dat")
    for ca, cb in LUONG.values():
        M = XOAY @ DAT((ca, cb, 0))
        k.hop("nau", (2 * LA, 2 * LB, 0.24), (0, 0, 0.12), 0, M)
        for i in range(3):                           # ván thành luống
            z = 0.085 + i * 0.163
            for b in (-1, 1):
                k.hop("go", (2 * LA + 0.13, 0.065, 0.155), (0, b * (LB + 0.032), z), 0.01, M)
                k.hop("go", (0.065, 2 * LB, 0.155), (b * (LA + 0.032), 0, z), 0.01, M)
        for x in (-1, 1):
            for y in (-1, 1):
                k.hop("go_sang", (0.12, 0.12, 0.53), (x * (LA + 0.04), y * (LB + 0.04), 0.265), 0.014, M, 2)
    k.xong(C)

    kho = anh_dat("dat_kho", [(-0.3, "4A3320"), (0.1, "84633F"), (0.5, "A27E55"), (0.95, "BA966A")], 0.75)
    uot = anh_dat("dat_uot", [(0, "24150C"), (0.5, "3D2616"), (1, "553722")], 0, 2)
    next(n for n in uot.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = 0.55
    mat_dat("dat_kho", kho, lambda a, b: 0)

    # Đất ướt nằm chìm dưới đất khô rồi trồi lên dần: gần vòi thấm trước, lan rộng ra
    NHO = 0.009
    o = mat_dat("dat_uot", uot, lambda a, b: NHO)
    o.shape_key_add(name="goc")
    kb = o.shape_key_add(name="kho")
    nguoc = XOAY.inverted()
    for d, v in zip(kb.data, o.data.vertices):
        q = nguoc @ v.co
        xa = min(math.hypot(q.x - a, q.y) for a, _ in VOI) / 2.0
        c = max(0.06, min(0.95, 1.1 - 1.05 * xa + 0.22 * noise.noise(Vector((q.x * 2.7, q.y * 2.7, 8)))))
        d.co = (v.co.x, v.co.y, v.co.z - NHO - NHO * (1 - c) / c - 0.001)
    kb.value = 1
    return o


# ---------- Rau ----------
def vat_lieu_la():
    """Bốn dải lá trong một ảnh: xà lách, bắp cải, cải, lá non. Dọc ảnh là từ gốc tới ngọn lá."""
    v, u = np.mgrid[0:128, 0:64] / np.array([127, 63]).reshape(2, 1, 1)
    e = abs(2 * u - 1)
    gan = np.clip(1 - e / (0.13 * (1.15 - v)), 0, 1) + 0.45 * np.clip(1 - abs(((v * 7 - e * 1.6) % 1) - 0.5) / 0.1, 0, 1) * (1 - e) * (v > 0.12)
    dai = []
    for moc, sang in (([(0, "F0F7C0"), (0.25, "B4E04E"), (0.6, "6CC526"), (1, "4DAE1E")], "D8EFA0"),
                      ([(0, "EEF6D2"), (0.3, "BEE87E"), (0.65, "88D048"), (1, "5CB52F")], "E6F5C4"),
                      ([(0, "D9EDB4"), (0.28, "8ED04E"), (0.42, "3BA02C"), (1, "268A26")], "A5D27A"),
                      ([(0, "9AD545"), (0.5, "5FBE2C"), (1, "46AB22")], "A9D777")):
        nen = _dai(v + 0.10 * e * (v > 0.2), moc)
        g = np.array([int(sang[i:i + 2], 16) / 255 for i in (0, 2, 4)])
        dai.append(nen + (g - nen) * np.clip(0.5 * gan, 0, 0.7)[..., None])
    vl = _vat_lieu("la_rau", _anh("la_rau", _them_kenh(np.concatenate(dai, 1))))
    next(n for n in vl.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = 0.5
    vl.use_backface_culling = False
    return vl


DOC, NGANG = 8, 5                                    # số hàng đỉnh dọc, ngang mỗi lá
# Mỗi loại: dải màu, bề rộng gợn mép, độ lõm lòng lá, các vòng lá (số lá, nghiêng, cong, dài, rộng, độ rũ tối đa)
LOAI = {
    "xa_lach": (0, 0.021, 0.3, [(8, 1.05, 0.42, 0.33, 0.28, 1), (7, 0.72, 0.36, 0.32, 0.26, 1), (6, 0.42, 0.25, 0.27, 0.22, 1), (4, 0.18, 0.1, 0.21, 0.17, 0.9)]),
    "bap_cai": (1, 0.009, 0.3, [(7, 1.2, 0.3, 0.36, 0.36, 1), (6, 1.0, -0.6, 0.33, 0.34, 0.8), (6, 1.05, -1.7, 0.36, 0.33, 0.58), (5, 0.85, -2.2, 0.35, 0.32, 0.4)]),
    "cai": (2, 0.005, 0.22, [(5, 0.55, 0.32, 0.5, 0.2, 1), (4, 0.24, 0.22, 0.52, 0.19, 1)]),
    "non": (3, 0.003, 0.2, [(4, 0.75, 0.4, 0.17, 0.07, 1), (3, 0.3, 0.2, 0.2, 0.065, 1)]),
    "ca_rot": (3, 0.0, 0.1, [(6, 0.6, 0.5, 0.42, 0.17, 1), (5, 0.22, 0.35, 0.46, 0.16, 1)]),
}


def la(c, heo):
    """Đỉnh của một lá trong toạ độ (a, b, z); heo: 0 tươi, 1 rũ."""
    heo *= c["ru"]
    r, z, diem = c["tam"], c["day"], []
    for i in range(DOC):
        u = i / (DOC - 1)
        tuoi = c["ngieng"] + c["cong"] * u
        ru = min(2.75, c["ngieng"] + 0.35 + 2.6 * u ** 0.8 + c["lech"])
        g = tuoi + (ru - tuoi) * heo
        if i:
            r += math.sin(g) * c["dai"] / (DOC - 1)
            z += math.cos(g) * c["dai"] / (DOC - 1)
        if c["loai"] == "cai":
            w = 0.16 + 0.84 * max(0, min(1, (u - 0.24) / 0.25))
            w *= math.sqrt(max(0.0, 1 - max(0, (u - 0.55) / 0.45) ** 2.2)) * 0.97 + 0.03
        elif c["loai"] == "ca_rot":                  # lá cà rốt xẻ răng
            w = 0.1 if u < 0.25 else (1.25 - 0.95 * u) * (1 if i % 2 else 0.35)
        else:
            w = (0.22 + 0.78 * math.sin(min(1, u * 1.25) * PI / 2)) * math.sqrt(max(0.0, 1 - max(0, (u - 0.6) / 0.4) ** 2.6)) * 0.97 + 0.03
        w *= c["rong"] * (1 - 0.35 * heo)
        t, n = Vector((math.sin(g), 0, math.cos(g))), Vector((-math.cos(g), 0, math.sin(g)))
        for j in range(NGANG):
            e = 2 * j / (NGANG - 1) - 1
            day = c["long"] * w * e * e * (1 + 0.8 * heo) + c["nhan"] * abs(e) * math.sin(u * 17 + e * 2 + c["pha"]) * min(1, u * 2.5)
            p = Vector((r, e * w / 2, z)) + n * day + t * (c["nhan"] * 0.5 * abs(e) * math.cos(u * 13 + c["pha"]))
            p = Matrix.Rotation(c["huong"], 3, "Z") @ p
            p.x, p.y = p.x + c["x"], p.y + c["y"]
            p.z = max(0.018 + 0.02 * c["lech"], p.z) + cao_dat(p.x, p.y)
            diem.append(p)
    return diem


def cho_trong():
    """(loại, a, b) của từng cây."""
    ds = []
    (a, b) = LUONG["xa_lach"]
    ds += [("xa_lach", a + x, b + 0.33) for x in (-0.72, 0, 0.72)]
    ds += [("non", a + x, b - 0.34 + 0.05 * (-1) ** i) for i, x in enumerate((-0.35, 0.03, 0.42, 0.8))]
    (a, b) = LUONG["ca_rot"]
    ds += [("ca_rot", a + x, b + 0.36) for x in (-0.78, -0.26, 0.26, 0.78)]
    ds += [("non", a + x, b - 0.34 + 0.05 * (-1) ** i) for i, x in enumerate((-0.8, -0.4, 0, 0.4, 0.8))]
    (a, b) = LUONG["bap_cai"]
    ds += [("bap_cai", a + x, b + y) for y in (-0.36, 0.36) for x in (-0.74, 0, 0.74)]
    (a, b) = LUONG["cai"]
    ds += [("cai", a + x, b + y) for y in (-0.38, 0.38) for x in (-0.84, -0.42, 0, 0.42, 0.84)]
    return ds


def rau():
    rd = random.Random(21)
    cac_la = []
    for loai, x, y in cho_trong():
        _, nhan, long, vong = LOAI[loai]
        to = rd.uniform(0.95, 1.12)
        tre, quay = rd.uniform(0, 0.15), rd.uniform(0, 6)
        for v, (n, ngieng, cong, dai, rong, ru) in enumerate(vong):
            for i in range(n):
                cac_la.append(dict(loai=loai, x=x, y=y, huong=2 * PI * (i + 0.5 * v) / n + rd.uniform(-0.12, 0.12) + quay,
                                   ngieng=ngieng + rd.uniform(-0.07, 0.07), cong=cong, dai=dai * to * rd.uniform(0.92, 1.06), rong=rong * to,
                                   long=long, nhan=nhan, ru=ru, tam=0.035 if loai == "ca_rot" else 0.015, day=0.07 if loai == "ca_rot" else 0,
                                   pha=rd.uniform(0, 6), lech=rd.uniform(0, 0.3), tre=tre + rd.uniform(0, 0.15)))
    b = DOC * NGANG

    def luoi(t):
        d = []
        for c in cac_la:
            u = 1 if t is None else max(0, min(1, (t - c["tre"]) / 0.7))
            d += la(c, 1 - u * u * (3 - 2 * u))
        return [XOAY @ p for p in d]
    dinh = luoi(None)
    mat = [(q * b + i * NGANG + j, q * b + i * NGANG + j + 1, q * b + (i + 1) * NGANG + j + 1, q * b + (i + 1) * NGANG + j)
           for q in range(len(cac_la)) for i in range(DOC - 1) for j in range(NGANG - 1)]
    n_la, them = len(mat), []                        # củ cà rốt nhô khỏi mặt đất, không đổi dáng
    for loai, x, y in cho_trong():
        if loai != "ca_rot":
            continue
        goc = len(dinh) + len(them)
        for r, z in ((0.07, -0.04), (0.078, 0.02), (0.066, 0.065), (0.03, 0.085)):
            them += [XOAY @ Vector((x + r * math.cos(2 * PI * j / 14), y + r * math.sin(2 * PI * j / 14), z + cao_dat(x, y))) for j in range(14)]
        mat += [(goc + i * 14 + j, goc + i * 14 + (j + 1) % 14, goc + (i + 1) * 14 + (j + 1) % 14, goc + (i + 1) * 14 + j) for i in range(3) for j in range(14)]
        mat.append(tuple(goc + 42 + j for j in range(14)))
    me = bpy.data.meshes.new("cay_rau")
    me.from_pydata(dinh + them, [], mat)
    me.materials.append(vat_lieu_la())
    me.materials.append(bpy.data.materials["mau_cam"])
    me.shade_smooth()
    lop = me.uv_layers.new(name="UVMap")
    for i, p in enumerate(me.polygons):
        p.material_index = int(i >= n_la)
        if i < n_la:
            for li, vi in zip(p.loop_indices, p.vertices):
                q, d = divmod(vi, b)
                i2, j = divmod(d, NGANG)
                lop.uv[li].vector = ((LOAI[cac_la[q]["loai"]][0] + 0.03 + 0.94 * j / (NGANG - 1)) / 4, i2 / (DOC - 1))
    o = bpy.data.objects.new("cay_rau", me)
    o.location = C + Vector((0, 0, Z_DAT))
    bpy.context.scene.collection.objects.link(o)
    # Các dáng từ rũ (0) tới gần tươi; mỗi lá vươn lên sớm muộn khác nhau
    o.shape_key_add(name="goc")
    for t in (0, 0.2, 0.4, 0.6, 0.8):
        kb = o.shape_key_add(name=f"ru_{int(t * 10)}")
        kb.data.foreach_set("co", [s for p in luoi(t) + them for s in p])
        kb.value = 1 if t == 0 else 0
    return o


# ---------- Bể nước, máy bơm, ống, vòi ----------
def be_nuoc():
    k = Khoi("be_nuoc")
    k.hop("gach_he", (2.15, 2.05, BE_DAY - 0.06), (0, 0, (BE_DAY - 0.06) / 2), 0.03, doan=2)
    k.hop("xam_nhat", (1.95, 1.85, 0.08), (0, 0, BE_DAY - 0.04), 0.02, doan=2)
    z, R, H = BE_DAY, BE_R, BE_CAO
    k.tien("nhua_xanh", [(0, z), (R - 0.04, z), (R, z + 0.05), (R, z + H), (R - 0.05, z + H + 0.13), (R - 0.2, z + H + 0.24), (0.34, z + H + 0.31)], canh=56)
    for h in (0.06, 0.55, 1.1, H - 0.02):            # gân thân bồn
        vanh(k, "nhua_xanh", R + 0.004, 0.022, z + h, 56)
    k.tien("xanh_duong", [(0.36, z + H + 0.29), (0.36, z + H + 0.37), (0.4, z + H + 0.38), (0.4, z + H + 0.47), (0.36, z + H + 0.5), (0, z + H + 0.51)], canh=40)
    # Thước đo mức nước trước thân bồn, số để web ghi
    goc = 0.42
    T = Matrix.Rotation(goc, 4, "Z") @ DAT((0, -R - 0.045, 0))
    h1, h2 = z + 0.14, z + 1.6
    k.hop("trang", (0.2, 0.05, h2 - h1 + 0.12), (0, 0, (h1 + h2) / 2), 0.022, T, 3)
    k.hop("xanh_nhat", (0.07, 0.02, h2 - h1), (-0.035, -0.025, (h1 + h2) / 2), 0.008, T, 2)
    for i in range(11):
        k.hop("xam", (0.07 if i % 5 == 0 else 0.045, 0.008, 0.012), (0.052, -0.026, h1 + (h2 - h1) * i / 10), 0, T)
    ong_gap(k, "xam", [(-R + 0.12, 0.05, z + H + 0.14), (-R + 0.12, 0.05, z + H + 0.32), (-R - 0.16, 0.05, z + H + 0.32), (-R - 0.16, 0.05, 0.08), (-1.35, 0.05, 0.08)], 0.045)
    k.xong(BE)
    n = Khoi("nuoc_trong_be")
    r = R - 0.025
    n.tien("nuoc_trong", [(0, 0), (r, 0), (r, 1.5), (0, 1.5)], canh=56)
    return n.xong(BE + Vector((0, 0, BE_DAY + 0.03)))


def may_bom():
    k = Khoi("may_bom")
    k.hop("gach_he", (1.15, 0.6, 0.1), (0, 0, 0.05), 0.02, doan=2)
    k.hop("xam", (0.85, 0.34, 0.05), (0, 0, 0.125), 0.01)
    X = DAT((-0.38, 0, 0.36)) @ Matrix.Rotation(PI / 2, 4, "Y")
    k.tien("xanh_duong", [(0, 0), (0.15, 0), (0.185, 0.03), (0.185, 0.42), (0.16, 0.44), (0, 0.44)], canh=36, M=X)
    for i in range(14):                              # gân tản nhiệt
        a = 2 * PI * i / 14
        k.hop("xanh_duong", (0.035, 0.014, 0.34), (0.19, 0, 0.225), 0.003, X @ Matrix.Rotation(a, 4, "Z"))
    for x in (-0.28, -0.05):
        k.hop("xam", (0.06, 0.26, 0.1), (x, 0, 0.18), 0.008)
    k.hop("xam_than", (0.22, 0.18, 0.12), (-0.16, 0, 0.58), 0.02, doan=2)
    k.tien("xam_nhat", [(0, 0.44), (0.12, 0.44), (0.2, 0.5), (0.2, 0.64), (0.14, 0.7), (0.085, 0.7), (0.085, 0.84), (0, 0.84)], canh=36, M=X)
    k.tien("xam_nhat", [(0.08, 0.5), (0.08, 0.66), (0.1, 0.66), (0.1, 0.71), (0, 0.71)], (0.19, 0, 0), 24)
    k.hop("xam_nhat", (0.14, 0.22, 0.1), (0.19, 0, 0.18), 0.01)
    k.xong(BOM)


def voi_tuoi():
    """Ống chính nằm giữa bốn luống, nối từ máy bơm qua khe giữa hai luống sau."""
    k = Khoi("voi_tuoi")

    def g(a, b, z=Z_ONG):
        return G @ Vector((a, b, z))
    r = 0.05
    ong(k, "xam", g(-2.85, 0), g(2.6, 0), r)
    for a in (-2.88, 2.62):
        k.tien("den", [(0, -0.07), (0.066, -0.06), (0.066, 0.06), (0, 0.07)], canh=20, M=G @ DAT((a, 0, Z_ONG)) @ Matrix.Rotation(PI / 2, 4, "Y"))
    p = BOM
    ong_gap(k, "xam", [p + Vector((0.19, 0, 0.7)), p + Vector((0.19, 0, 0.86)), p + Vector((0.72, 0, 0.86)), p + Vector((0.72, 0, 0.09)),
                       (*g(0, 2.35, 0).xy, 0.09), (*g(0, 0.4, 0).xy, 0.09), g(0, 0.16, 0.09), g(0, 0)], r)
    ong_gap(k, "xam", [BE + Vector((BE_R - 0.05, -0.05, 0.42)), (BE.x + BE_R + 0.2, p.y, 0.42), (p.x - 0.35, p.y, 0.36)], 0.06)
    k.tien("den", [(0, -0.08), (0.09, -0.07), (0.09, 0.07), (0, 0.08)], canh=20, M=DAT(BE + Vector((BE_R + 0.03, -0.05, 0.42))) @ Matrix.Rotation(PI / 2, 4, "Y"))
    for a, _ in VOI:
        x, y, _ = g(a, 0)
        k.tien("xam_than", [(0, -0.075), (0.075, -0.06), (0.075, 0.06), (0.05, 0.08), (0, 0.08)], (x, y, Z_ONG), 20)
        ong(k, "xam", (x, y, Z_ONG), (x, y, Z_VOI - 0.1), 0.034)
        k.tien("xam_than", [(0.05, 0.42), (0.056, 0.43), (0.056, 0.5), (0.05, 0.51)], (x, y, 0), 18)
        k.tien("xam_than", [(0.036, -0.2), (0.058, -0.17), (0.058, -0.05), (0.095, -0.01), (0.095, 0.025), (0.06, 0.035), (0.05, 0.06), (0, 0.065)], (x, y, Z_VOI), 24)
        k.tien("xam_nhat", [(0.097, -0.004), (0.101, 0.007), (0.097, 0.018)], (x, y, Z_VOI), 24)
    for a in (-2.4, -1.05, 1.05, 2.2):               # đế kê ống
        k.hop("gach_he", (0.1, 0.18, 0.15), (a, 0, 0.075), 0.012, G)
    k.xong()


def tia_nuoc():
    """Mỗi đầu phun một vật, gốc ở đầu phun. Tia uốn xoắn nên khi xoay trông như nước văng ra và rơi xuống."""
    ds = []
    for so, (a_voi, tam) in enumerate(VOI, 1):
        rd = random.Random(so)
        k = Khoi(f"tia_nuoc_{so}")
        chieu = 1 if so % 2 else -1

        def quy_dao(s, a0, xa):
            r = 0.1 + (xa - 0.1) * s
            a = a0 - 0.9 * chieu * s
            return Vector((r * math.cos(a), r * math.sin(a), 0.01 + 0.95 * s - (0.95 + Z_VOI - Z_DAT - 0.03) * s * s))
        n_tia = 20 if tam > 1.2 else 15
        for t in range(n_tia):
            a0, xa = 2 * PI * t / n_tia, tam * (1, 0.74, 0.9, 0.58)[t % 4] * rd.uniform(0.96, 1)
            n = 7
            for g in range(n):
                s1 = (g + (t % 3) / 3) / n
                s2 = min(1, s1 + 0.115)
                bm, vong = bmesh.new(), []
                to = 0.011 + 0.006 * s1
                for i, w in enumerate((0.15, 0.9, 0.9, 0.15)):
                    s = s1 + (s2 - s1) * i / 3
                    p, h = quy_dao(s, a0, xa), (quy_dao(s + 0.01, a0, xa) - quy_dao(s, a0, xa)).normalized()
                    b1 = h.orthogonal().normalized() if i == 0 else (b1 - h * b1.dot(h)).normalized()
                    b2 = h.cross(b1)
                    vong.append([bm.verts.new(p + (b1 * math.cos(q * PI / 2) + b2 * math.sin(q * PI / 2)) * to * w) for q in range(4)])
                for u, v in zip(vong, vong[1:]):
                    for q in range(4):
                        bm.faces.new((u[q], u[(q + 1) % 4], v[(q + 1) % 4], v[q]))
                bm.faces.new(vong[0][::-1])
                bm.faces.new(vong[-1])
                k.them(bm, "tia_nuoc")
        ds.append(k.xong(G @ Vector((a_voi, 0, Z_VOI)), 80))
    return ds


# ---------- Hộp điều khiển, đầu đo, bảng số liệu, Mặt Trời ----------
def khoi_dieu_khien():
    k = Khoi("khoi_dieu_khien")
    k.hop("go", (0.17, 0.15, 2.0), (0, 0, 1.0), 0.015, doan=2)
    k.dun("go", [(-0.085, 2.0), (0.085, 2.0), (0, 2.08)], 0.15)
    z = 1.5
    k.hop("trang", (0.56, 0.24, 0.72), (0, -0.19, z), 0.045, doan=3)
    k.hop("xam_nhat", (0.03, 0.26, 0.5), (-0.285, -0.19, z), 0.01)
    k.hop("xanh_la", (0.4, 0.02, 0.5), (0, -0.312, z + 0.03), 0.008)
    k.hop("kinh", (0.27, 0.014, 0.15), (0, -0.325, z + 0.16), 0.005)
    k.hop("den_xanh_sang", (0.22, 0.006, 0.02), (0, -0.334, z + 0.16), 0)
    M = xoay_x(PI / 2)
    for i, mau in enumerate(("den_xanh_sang", "den_vang_sang", "den_do_tat")):
        k.tien(mau, [(0.024, 0), (0.02, 0.012), (0, 0.016)], canh=16, M=DAT((-0.09 + i * 0.09, -0.32, z - 0.02)) @ M)
    for i in range(3):
        k.hop("trang", (0.24, 0.008, 0.016), (0, -0.324, z - 0.1 - i * 0.04), 0)
    k.tru("den", 0.03, 0.08, (0.2, -0.19, z + 0.35), 14)
    k.tien("den", [(0.013, 0), (0.01, 0.42), (0.016, 0.43), (0.016, 0.46), (0, 0.47)], (0.2, -0.19, z + 0.42), 10)
    for dz in (-0.26, 0.26):
        k.hop("xam", (0.3, 0.05, 0.05), (0, -0.075, z + dz), 0.006)
    k.xong((0.35, 3.0, 0))

    k = Khoi("dau_do_do_am")                         # đầu đo độ ẩm: khối kín cắm xuống đất, không có dây
    for x in (-0.035, 0.035):
        k.hop("kim_loai", (0.022, 0.012, 0.26), (x, 0, 0.03), 0.003)
    k.hop("xam_than", (0.15, 0.07, 0.24), (0, 0, 0.27), 0.022, doan=3)
    k.hop("den_xanh_sang", (0.07, 0.008, 0.035), (0, -0.036, 0.33), 0.002)
    k.hop("xam_nhat", (0.09, 0.006, 0.012), (0, -0.036, 0.25), 0)
    a, b = LUONG["xa_lach"]
    k.xong(G @ Vector((a - 0.72, b - 0.3, Z_DAT)))


def bang_so_lieu():
    k = Khoi("bang_so_lieu")
    k.tien("xam", [(0, 0), (0.34, 0), (0.34, 0.05), (0.3, 0.08), (0.14, 0.1), (0.11, 0.14), (0.11, 1.2), (0, 1.2)], canh=32)
    M = DAT((0, 0, 1.85)) @ xoay_x(-0.1)
    k.hop("xam_nhat", (2.2, 0.2, 1.35), (0, 0, 0), 0.06, M, 3)
    k.hop("xam", (2.04, 0.02, 1.19), (0, -0.095, 0), 0.01, M)
    k.hop("kinh", (1.96, 0.02, 1.11), (0, -0.103, 0), 0.01, M)
    for i in range(3):                               # biển gỗ phía trên, tên bảng để web ghi
        k.hop("go_sang", (2.3, 0.14, 0.115), (0, -0.02, 0.76 + i * 0.12), 0.012, M)
    for b in (-1, 1):
        k.hop("go", (0.1, 0.17, 0.42), (b * 1.12, -0.02, 0.87), 0.015, M, 2)
    for i, z in enumerate((0.35, 0, -0.35)):         # ba dòng: độ ẩm đất, mức nước bể, trạng thái; số liệu để web ghi
        T = M @ DAT((-0.78, -0.12, z))
        if i == 0:
            for dx, dz, c in ((-0.03, -0.01, 1.0), (0.1, 0.06, 0.6)):
                k.dun("xanh_nhat", [(dx + c * 0.1 * math.sin(a) * abs(math.sin(a / 2)) ** 1.3, dz + c * 0.12 * math.cos(a)) for a in np.linspace(0, 2 * PI, 25)[:-1]], 0.014, T)
        elif i == 1:
            for kt, vt in (((0.018, 0.014, 0.2), (-0.09, 0, 0)), ((0.018, 0.014, 0.2), (0.09, 0, 0)), ((0.198, 0.014, 0.018), (0, 0, -0.1))):
                k.hop("xanh_nhat", kt, vt, 0, T)
            k.hop("den_xanh_duong", (0.156, 0.012, 0.1), (0, 0, -0.038), 0, T)
        else:
            for R in (0.07, 0.125, 0.18):            # biểu tượng sóng
                g = [PI / 4 + PI / 2 * j / 10 for j in range(11)]
                k.dun("xanh_nhat", [(R * math.cos(a), R * math.sin(a) - 0.09) for a in g] + [((R - 0.024) * math.cos(a), (R - 0.024) * math.sin(a) - 0.09) for a in g[::-1]], 0.014, T)
            k.dun("xanh_nhat", [(0.022 * math.cos(a), 0.022 * math.sin(a) - 0.08) for a in np.linspace(0, 2 * PI, 13)[:-1]], 0.014, T)
        k.hop("xam_than", (1.42, 0.01, 0.22), (0.2, -0.115, z), 0.004, M)
        if i:
            k.hop("xam", (1.8, 0.008, 0.01), (0, -0.115, z + 0.175), 0, M)
    bmesh.ops.transform(k.bm, matrix=Matrix.Rotation(-0.18, 4, "Z"), verts=k.bm.verts)
    k.xong((3.35, 2.75, 0))


def tu_sang(ten, mang, mau_solid):
    """Vật liệu tự sáng lấy màu từ ảnh, không phụ thuộc đèn."""
    vl = _vat_lieu(ten, sang=_anh(ten, _them_kenh(mang)))
    next(n for n in vl.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Specular IOR Level"].default_value = 0
    vl.diffuse_color = mau_solid
    return vl


MAT_TROI = Vector((-0.75, 3.3, 3.95))


def mat_troi():
    """Mặt Trời cười: thân tròn dẹt, tia bo tròn hai lớp to nhỏ xen kẽ."""
    R = 0.66
    k = Khoi("mat_troi")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=20, radius=R)
    k.them(bm, "phat_sang")
    n_than = len(k.bm.faces)
    for i in range(16):
        dai, rong = (0.36, 0.15) if i % 2 == 0 else (0.23, 0.115)
        M = Matrix.Rotation(i * PI / 8, 4, "Y") @ DAT((0, 0.03, R * 0.93)) @ Matrix.Diagonal((1, 0.55, 1, 1))
        bien = [(rong * math.cos(t) ** 0.75 if t < PI / 2 else 0, dai * math.sin(t) ** 1.25) for t in np.linspace(0, PI / 2, 6)]
        k.tien("cam" if i % 2 else "vang", [(0, -0.02)] + bien, canh=8, M=M)
    n_tia = len(k.bm.faces)

    def tren_mat(x, z, nho=0.0):
        return Vector((x, -math.sqrt(R * R - x * x - z * z) - nho, z))

    def net(mau, diem, r):
        for p, q in zip(diem, diem[1:]):
            ong(k, mau, tren_mat(*p), tren_mat(*q), r, 8)
    for b in (-1, 1):                                # mắt cười, má hồng
        net("nau", [(b * 0.21 + 0.095 * math.cos(a), 0.09 + 0.1 * math.sin(a)) for a in np.linspace(0.1, PI - 0.1, 8)], 0.021)
        p = tren_mat(b * 0.37, -0.07, -0.006)
        k.tien("hong", [(0.085, 0), (0.07, 0.01), (0, 0.014)], canh=20, M=DAT(p) @ p.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 0.75, 1, 1)))

    def mang(mau, rong, tren, duoi, nho, n=14, m=4):
        """Mảng cong bám mặt cầu; tren(x), duoi(x) là mép trên, mép dưới, x từ -1 đến 1."""
        bm, luoi = bmesh.new(), []
        for i in range(n + 1):
            x = -1 + 2 * i / n
            a, b = tren(x), duoi(x)
            luoi.append([bm.verts.new(tren_mat(x * rong, a + (b - a) * j / m - 0.0003 * j, nho)) for j in range(m + 1)])
        for a, b in zip(luoi, luoi[1:]):
            for j in range(m):
                bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
        k.them(bm, mau)
        k.bm.faces.ensure_lookup_table()
        k.bm.normal_update()
        bmesh.ops.reverse_faces(k.bm, faces=[f for f in k.bm.faces[-n * m:] if f.normal.y > 0])

    def cung(x):
        return math.sqrt(max(0, 1 - x * x))
    mang("nau", 0.2, lambda x: -0.075 + 0.025 * x * x, lambda x: -0.076 + 0.025 * x * x - 0.19 * cung(x), 0.007)
    mang("do", 0.115, lambda x: -0.215 + 0.045 * cung(x), lambda x: -0.216 - 0.042 * cung(x), 0.013, 10, 2)
    bmesh.ops.scale(k.bm, vec=(1, 0.7, 1), verts=k.bm.verts)
    o = k.xong(MAT_TROI)

    # Thân và tia dùng chung một ảnh: nửa trái là thân sáng ở giữa, nửa phải là tia vàng, cam
    y, x = np.mgrid[0:64, 0:64] / 63 * 2 - 1
    than = _dai(np.hypot(x + 0.22, y - 0.28), [(0, "FFF08A"), (0.45, "FFDC45"), (0.9, "FFC425"), (1.25, "FFAE1A")])
    tia = _dai((y + 1) / 2, [(0, "FFB11F"), (0.6, "FFC93A"), (1, "FFDF6B")])
    vl = tu_sang("mat_troi", np.concatenate([than, tia], 1), (1, 0.55, 0.04, 1))
    me = o.data
    chi_so = len(me.materials)
    me.materials.append(vl)
    lop = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        if p.index >= n_tia:
            continue
        p.material_index = chi_so
        for li, vi in zip(p.loop_indices, p.vertices):
            c = me.vertices[vi].co
            if p.index < n_than:
                lop.uv[li].vector = (0.25 + 0.24 * c.x / R, 0.5 + 0.48 * c.z / R)
            else:
                lop.uv[li].vector = (0.75, max(0.02, min(0.98, (math.hypot(c.x, c.z) - 0.9 * R) / 0.4)))
    for m in ("hong", "do", "nau"):                  # mặt Trời tự sáng nên nét mặt cũng không để tối đen
        i = me.materials.find("mau_" + m)
        vl2 = me.materials[i].copy()
        vl2.name = "mat_troi_" + m
        n = next(n for n in vl2.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        n.inputs["Emission Color"].default_value = n.inputs["Base Color"].default_value
        n.inputs["Emission Strength"].default_value = 0.45
        me.materials[i] = vl2


def bau_troi():
    """Phông trời cong sau vườn. Chỉ thấy từ phía trong, nhìn từ sau hoặc bên hông thì không che cảnh."""
    X, Y, B, CAO = 4.94, 4.68, 2.2, 5.6
    duong = [(-X, 0.2), (-X, 1.3)] + [(-X + B - B * math.cos(a), Y - B + B * math.sin(a)) for a in np.linspace(0, PI / 2, 12)]
    duong += [(x, Y) for x in np.linspace(-X + B, 0, 6)[1:]]
    duong += [(-x, y) for x, y in duong[-2::-1]]
    dai = [0.0]
    for p, q in zip(duong, duong[1:]):
        dai.append(dai[-1] + math.dist(p, q))
    H, W = 256, 640
    v, u = np.mgrid[0:H, 0:W] / np.array([H - 1, W - 1]).reshape(2, 1, 1)
    anh = _dai(v, [(0, "D9F3FF"), (0.25, "BFE9FD"), (0.6, "84D0F7"), (1, "4FB4EF")])
    xm, zm = u * dai[-1], v * CAO                    # toạ độ thật trên phông, mét
    s_mt = dai[-1] / 2 + MAT_TROI.x                  # quầng sáng sau Mặt Trời
    sang = np.exp(-((np.hypot(xm - s_mt, zm - MAT_TROI.z - 0.15) / 1.25) ** 2))[..., None]
    anh = anh + (np.array([1, 0.97, 0.74]) - anh) * 0.85 * sang
    rd = random.Random(5)
    for cx, cz, to in ((2.0, 3.5, 0.8), (5.0, 4.6, 0.7), (s_mt + 2.9, 4.75, 0.85), (s_mt + 5.0, 3.6, 0.75), (dai[-1] - 1.0, 4.3, 0.7), (s_mt - 2.4, 3.2, 0.5)):
        d = np.full((H, W), 9.0)
        for i in range(7):                           # mây gồm nhiều cụm tròn, đáy phẳng
            t = -1 + i / 3
            r = to * (0.5 - 0.26 * abs(t) + rd.uniform(-0.05, 0.05))
            d = np.minimum(d, np.hypot(xm - cx - t * to * 1.05, zm - cz - r * 0.55) - r)
        a = np.clip(-d / 0.05, 0, 1) * np.clip((zm - cz + 0.12) / 0.1, 0, 1)
        bong = np.clip((zm - cz) / (0.75 * to), 0, 1)[..., None]
        anh = anh + (np.array([0.86, 0.94, 0.99]) * (1 - bong) + bong - anh) * (a * 0.95)[..., None]
    for goc, bien, pha, mau in ((1.35, 0.32, 0.4, "A9DDA0"), (0.95, 0.26, 2.2, "86CB72")):   # hai lớp đồi xa
        doi = goc + bien * np.sin(xm * 0.75 + pha) + 0.1 * np.sin(xm * 1.9 + pha * 3)
        c = np.array([int(mau[i:i + 2], 16) / 255 for i in (0, 2, 4)])
        anh = anh + (c * (0.93 + 0.1 * np.clip(zm / 1.6, 0, 1))[..., None] - anh) * np.clip((doi - zm) / 0.03, 0, 1)[..., None]
    vl = tu_sang("bau_troi", np.round(np.clip(anh, 0, 1) * 127) / 127, (0.25, 0.6, 0.9, 1))
    vl.use_backface_culling = True
    n = len(duong)
    cao = [CAO - 1.9 * max(0, (2.4 - y) / 2.2) ** 1.5 for _, y in duong]
    me = bpy.data.meshes.new("bau_troi")
    me.from_pydata([(x, y, 0) for x, y in duong] + [(x, y, h) for (x, y), h in zip(duong, cao)], [],
                   [(i + 1, i, n + i, n + i + 1) for i in range(n - 1)])
    if me.polygons[n // 2].normal.y > 0:
        me.flip_normals()
    me.materials.append(vl)
    me.shade_smooth()
    lop = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        i = lp.vertex_index
        lop.uv[lp.index].vector = (dai[i % n] / dai[-1], (cao[i - n] if i >= n else 0) / CAO)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("bau_troi", me))


# ---------- Hoạt ảnh tuoi_nuoc ----------
TEN, DAI = "tuoi_nuoc", 222
MO, TAT = 14, 166                                    # khung bắt đầu phun, bắt đầu tắt


def gan_track(ad, ten_vat):
    ac = ad.action
    ac.name = f"{TEN}_{ten_vat}"
    for lop in ac.layers:
        for dai in lop.strips:
            for tui in dai.channelbags:
                for fc in tui.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"
    khe = ad.action_slot
    track = ad.nla_tracks.new()
    track.name = TEN
    track.strips.new(TEN, 1, ac).action_slot = khe
    ad.action = None


def muot(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def hoat_anh(uot, cay, nuoc, tia):
    khung = sorted({0, DAI, *range(0, DAI + 1, 3)})
    kb = uot.data.shape_keys.key_blocks["kho"]
    ad = uot.data.shape_keys.animation_data_create()
    for f in khung:
        kb.value = 1 - max(0, min(1, (f - MO - 12) / 118))
        kb.keyframe_insert("value", frame=1 + f)
    gan_track(ad, uot.name)
    kb.value = 1

    khoa = cay.data.shape_keys                       # rau vươn dần, trễ hơn đất ướt
    ad = khoa.animation_data_create()
    moc = [0, 60, 84, 108, 132, 156, 184]            # khung đạt từng dáng: rũ, rũ, rồi tươi dần
    so = [1, 1, 2, 3, 4, 5, 0]
    for i in range(1, 6):
        b = khoa.key_blocks[i]
        for f, d in [*zip(moc, so), (DAI, 0)]:
            b.value = 1.0 if d == i else 0.0
            b.keyframe_insert("value", frame=1 + f)
    gan_track(ad, cay.name)
    for i in range(1, 6):
        khoa.key_blocks[i].value = 1.0 if i == 1 else 0.0

    ad = nuoc.animation_data_create()
    for f in khung:
        nuoc.scale = (1, 1, 1 - 0.52 * muot((f - MO) / (TAT - MO + 4)))
        nuoc.keyframe_insert("scale", frame=1 + f)
    gan_track(ad, nuoc.name)
    nuoc.scale = (1, 1, 1)

    for i, o in enumerate(tia):
        o.rotation_mode = "XYZ"
        ad = o.animation_data_create()
        for f in range(DAI + 1):
            k = max(0.001, muot((f - MO - i * 2) / 12) * (1 - muot((f - TAT) / 12)))
            o.scale = (k, k, k)
            o.rotation_euler = (0, 0, math.radians(7.5) * f * (-1 if i % 2 else 1))
            o.keyframe_insert("scale", frame=1 + f)
            o.keyframe_insert("rotation_euler", frame=1 + f)
        gan_track(ad, o.name)
        o.scale, o.rotation_euler = (0.001,) * 3, (0, 0, 0)
    canh = bpy.context.scene
    canh.render.fps = 24
    canh.frame_start, canh.frame_end = 1, DAI + 1
    canh.frame_set(1)
    print(f"Đã làm {TEN}: {DAI / 24:.1f} giây")


def dung():
    for ten in ("nhua_xanh", "nuoc_trong", "tia_nuoc"):
        bpy.data.materials["mau_" + ten].use_backface_culling = True
    san_vuon()
    uot = luong()
    cay = rau()
    nuoc = be_nuoc()
    may_bom()
    voi_tuoi()
    tia = tia_nuoc()
    khoi_dieu_khien()
    bang_so_lieu()
    mat_troi()
    bau_troi()
    for ten, mau in (("la_rau", (0.13, 0.42, 0.04, 1)), ("dat_kho", (0.36, 0.2, 0.09, 1)), ("dat_uot", (0.05, 0.02, 0.01, 1))):
        bpy.data.materials[ten].diffuse_color = mau
    hoat_anh(uot, cay, nuoc, tia)


if __name__ == "__main__":
    dich = THU_MUC / "lop9.blend"
    if dich.exists() and "--ghi-de" not in sys.argv:
        sys.exit("Đã có lop9.blend. Thêm -- --ghi-de nếu chắc chắn muốn dựng lại từ đầu.")
    bpy.ops.wm.open_mainfile(filepath=str(THU_MUC.parent / "mau" / "mau.blend"))
    dung()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(dich), compress=True)
    print("Đã dựng:", dich)
