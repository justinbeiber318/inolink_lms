"""Dựng cảnh lớp 9: Vườn rau IoT, theo mục Lớp 9 trong docs/02_DAC_TA_9_BAI.md (chưa có ảnh minh họa).

blender --background --factory-startup --python blender/lop-9/dung_lop9.py -- --ghi-de

Script dựng cả hình lẫn hoạt ảnh. Không chạy lại nếu đã chỉnh tay lop9.blend.
Mặt sân ở Z = 0. Bể nước bên trái, luống rau ở giữa, bảng số liệu bên phải.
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
from dung_lop1 import DAT, PI, Khoi  # noqa: E402
from dung_lop2 import xoay_x  # noqa: E402
from lua_khoi import _anh, _dai, _them_kenh, _vat_lieu  # noqa: E402

LUONG = Vector((0.45, -0.25, 0))                     # tâm luống
DX, DY = 2.4, 1.4                                    # nửa dài, nửa rộng phần đất
HANG = 0.74                                          # hai hàng rau ở y = ±HANG
Z_DAT = 0.5
BE = Vector((-3.45, 0.35, 0))
BE_DAY, BE_R, BE_CAO = 0.95, 0.72, 1.75
Z_VOI = 1.22                                         # độ cao đầu phun
VOI_X = (-1.4, 0.0, 1.4)


def ong(k, mau, a, b, r, canh=16):
    a, b = Vector(a), Vector(b)
    k.tien(mau, [(0, -r * 0.6), (r * 0.7, -r * 0.5), (r, 0), (r, (b - a).length), (r * 0.7, (b - a).length + r * 0.5), (0, (b - a).length + r * 0.6)],
           canh=canh, M=DAT(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4())


def vanh(k, mau, R, r, z, canh=48):
    k.tien(mau, [(R + r * math.cos(PI * i / 4), z + r * math.sin(PI * i / 4)) for i in range(9)], canh=canh)


def cao_dat(x, y):
    """Mặt đất trong luống: hai vồng theo hàng rau, gồ ghề nhẹ."""
    return Z_DAT + 0.07 * math.exp(-((abs(y) - HANG) / 0.34) ** 2) + 0.03 * noise.noise(Vector((x * 2.3, y * 2.3, 1))) + 0.012 * noise.noise(Vector((x * 8, y * 8, 5)))


# ---------- Sân vườn ----------
def san_vuon():
    rd = random.Random(3)
    k = Khoi("san_vuon")
    k.hop("co", (9.4, 6.6, 0.1), (0, 0, -0.05), 0.03, doan=2)
    k.hop("dat", (9.4, 6.6, 0.22), (0, 0, -0.21), 0.03)
    for i in range(9):                               # lối đi lát đá phía trước
        k.tien("xam", [(0, 0), (0.42, 0), (0.42, 0.02), (0.38, 0.035), (0, 0.035)], canh=9,
               M=DAT((-4.0 + i, -2.5 + 0.12 * math.sin(i * 1.7), 0)) @ Matrix.Rotation(rd.uniform(0, 6), 4, "Z") @ Matrix.Diagonal((1, rd.uniform(0.72, 0.9), 1, 1)))
    n = 24                                           # hàng rào gỗ trắng phía sau
    for i in range(n):
        x = -4.45 + 8.9 * i / (n - 1)
        k.dun("trang", [(x - 0.09, 0.05), (x + 0.09, 0.05), (x + 0.09, 0.92), (x, 1.04), (x - 0.09, 0.92)], 0.04, DAT((0, 2.95, 0)))
    for z in (0.32, 0.74):
        k.hop("trang", (9.1, 0.045, 0.09), (0, 2.99, z), 0.008)

    def trong():
        while True:
            x, y = rd.uniform(-4.5, 4.5), rd.uniform(-3.1, 2.75)
            if abs(x - LUONG.x) > DX + 0.3 or abs(y - LUONG.y) > DY + 0.3:
                if (x - BE.x) ** 2 + (y - BE.y) ** 2 > 1.2 and abs(y + 2.5) > 0.5 and not (x < -1.8 and abs(y - BE.y) < 0.7):
                    return x, y
    for i in range(70):                              # khóm cỏ
        x, y = trong()
        for j in range(5):
            a, c = rd.uniform(0, 6.3), rd.uniform(0.09, 0.19)
            M = DAT((x + 0.03 * math.cos(a), y + 0.03 * math.sin(a), 0)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(rd.uniform(0.15, 0.5), 4, "Y")
            k.tien("la_sang" if j % 2 else "la_dam", [(0.013, 0), (0.01, c * 0.6), (0, c)], canh=4, M=M)
    for i in range(26):                              # hoa nhỏ sát hàng rào
        x, y = rd.uniform(-4.4, 4.4), rd.uniform(2.3, 2.8)
        c = rd.uniform(0.16, 0.3)
        k.tien("la_dam", [(0.01, 0), (0.008, c)], (x, y, 0), 5)
        M = DAT((x, y, c)) @ xoay_x(0.5)
        for j in range(6):
            a = j * PI / 3
            k.tien(("hong", "vang", "trang", "tim")[i % 4], [(0, -0.008), (0.03, 0), (0, 0.01)], canh=8, M=M @ DAT((0.038 * math.cos(a), 0.038 * math.sin(a), 0)))
        k.tien("cam", [(0.024, 0), (0.018, 0.02), (0, 0.025)], canh=10, M=M)
    k.xong()


# ---------- Luống đất ----------
def anh_dat(ten, moc, nut):
    """Ảnh mặt đất. nut > 0 thì có vết nứt chân chim."""
    H, W = 320, 512
    rd = np.random.default_rng(9)
    y, x = np.mgrid[0:H, 0:W]
    hat = rd.normal(0, 1, (H, W))
    tho = np.kron(rd.normal(0, 1, (H // 8, W // 8)), np.ones((8, 8)))
    for _ in range(6):
        tho = (tho + np.roll(tho, 2, 0) + np.roll(tho, -2, 0) + np.roll(tho, 2, 1) + np.roll(tho, -2, 1)) / 5
    v = 0.5 + 0.10 * hat + 0.45 * tho
    if nut:
        o = 30
        P = np.array([((j + rd.uniform(0.1, 0.9)) * o, (i + rd.uniform(0.1, 0.9)) * o) for i in range(-1, H // o + 2) for j in range(-1, W // o + 2)])
        meo = 3 * np.sin(y / 9) + 2 * np.sin(x / 5), 3 * np.sin(x / 8) + 2 * np.sin(y / 4)
        d = np.sort(np.stack([np.hypot(x + meo[0] - a, y + meo[1] - b) for a, b in P]), 0)[:2]
        v -= nut * np.clip(1 - (d[1] - d[0]) / 3.2, 0, 1)
    return _vat_lieu(ten, _anh(ten, _them_kenh(_dai(v, moc))))


def mat_dat(ten, vl, day):
    """Tấm mặt đất nhấp nhô. day(x, y) là phần nhô thêm."""
    nx, ny = 76, 44
    xs, ys = np.linspace(-DX, DX, nx), np.linspace(-DY, DY, ny)
    me = bpy.data.meshes.new(ten)
    me.from_pydata([(x, y, cao_dat(x, y) + day(x, y) - Z_DAT) for y in ys for x in xs], [],
                   [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)])
    me.materials.append(vl)
    me.shade_smooth()
    lop = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        c = me.vertices[lp.vertex_index].co
        lop.uv[lp.index].vector = ((c.x + DX) / (2 * DX), (c.y + DY) / (2 * DY))
    o = bpy.data.objects.new(ten, me)
    o.location = LUONG + Vector((0, 0, Z_DAT))
    bpy.context.scene.collection.objects.link(o)
    return o


def luong():
    k = Khoi("luong_dat")
    k.hop("nau", (2 * DX, 2 * DY, 0.28), (0, 0, 0.14), 0)
    for i in range(3):                               # ván thành luống
        z = 0.1 + i * 0.195
        for b in (-1, 1):
            k.hop("go", (2 * DX + 0.18, 0.09, 0.185), (0, b * (DY + 0.045), z), 0.012)
            k.hop("go", (0.09, 2 * DY, 0.185), (b * (DX + 0.045), 0, z), 0.012)
    for x in (-1, 1):
        for y in (-1, 1):
            k.hop("go_sang", (0.17, 0.17, 0.68), (x * (DX + 0.06), y * (DY + 0.06), 0.34), 0.018, doan=2)
    for x in (-0.8, 0.8):
        for y in (-1, 1):
            k.hop("go_sang", (0.12, 0.05, 0.58), (x, y * (DY + 0.11), 0.29), 0.01)
    k.xong(LUONG)

    kho = anh_dat("dat_kho", [(-0.3, "5A3F28"), (0.1, "84633F"), (0.5, "A27E55"), (0.95, "BA966A")], 0.75)
    uot = anh_dat("dat_uot", [(0, "24150C"), (0.5, "3D2616"), (1, "553722")], 0)
    next(n for n in uot.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = 0.55
    mat_dat("dat_kho", kho, lambda x, y: 0)

    # Đất ướt nằm chìm dưới đất khô rồi trồi lên dần: gần vòi thấm trước, lan rộng ra
    NHO = 0.009
    o = mat_dat("dat_uot", uot, lambda x, y: NHO)
    o.shape_key_add(name="goc")
    kb = o.shape_key_add(name="kho")
    for d, v in zip(kb.data, o.data.vertices):
        x, y = v.co.x, v.co.y
        xa = min(math.hypot(x - a, y) for a in VOI_X) / 1.65
        c = max(0.06, min(0.95, 1 - 0.95 * xa + 0.22 * noise.noise(Vector((x * 2.7, y * 2.7, 8)))))
        d.co = (x, y, v.co.z - NHO - NHO * (1 - c) / c - 0.001)
    kb.value = 1
    return o


# ---------- Rau ----------
def vat_lieu_la():
    """Ba dải lá trong một ảnh: xà lách xanh, xà lách tím, cải thìa. Dọc ảnh là từ gốc tới ngọn lá."""
    v, u = np.mgrid[0:128, 0:64] / np.array([127, 63]).reshape(2, 1, 1)
    e = abs(2 * u - 1)
    gan = np.clip(1 - e / (0.13 * (1.15 - v)), 0, 1) + 0.45 * np.clip(1 - abs(((v * 7 - e * 1.6) % 1) - 0.5) / 0.1, 0, 1) * (1 - e) * (v > 0.12)
    dai = []
    for moc, sang in (([(0, "E9F2C4"), (0.25, "A9D45C"), (0.6, "63B02F"), (1, "4C9A26")], "D8EFA0"),
                      ([(0, "DDE8B0"), (0.25, "97B352"), (0.55, "7E3A5C"), (1, "5F1F48")], "C98FA6"),
                      ([(0, "FAFBF2"), (0.4, "EFF5DE"), (0.5, "5FA53A"), (1, "2F7D2C")], "CFE8B4")):
        nen = _dai(v + 0.10 * e * (v > 0.2), moc)
        g = np.array([int(sang[i:i + 2], 16) / 255 for i in (0, 2, 4)])
        dai.append(nen + (g - nen) * np.clip(0.5 * gan, 0, 0.7)[..., None])
    vl = _vat_lieu("la_rau", _anh("la_rau", _them_kenh(np.concatenate(dai, 1))))
    next(n for n in vl.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = 0.5
    vl.use_backface_culling = False
    return vl


DOC, NGANG = 9, 5                                    # số hàng đỉnh dọc, ngang mỗi lá


def la(c, heo):
    """Đỉnh của một lá; heo: 0 tươi, 1 rũ."""
    a0, cong = c["ngieng"], c["cong"]
    r, z, diem = 0.015, 0.0, []
    for i in range(DOC):
        u = i / (DOC - 1)
        tuoi = a0 + cong * u
        ru = min(2.75, a0 + 0.35 + 2.6 * u ** 0.8 + c["lech"])
        g = tuoi + (ru - tuoi) * heo
        if i:
            r += math.sin(g) * c["dai"] / (DOC - 1)
            z += math.cos(g) * c["dai"] / (DOC - 1)
        if c["cai"]:
            w = 0.34 + 0.66 * max(0, min(1, (u - 0.36) / 0.2))
            w *= math.sqrt(max(0.0, 1 - max(0, (u - 0.62) / 0.38) ** 2.4)) * 0.97 + 0.03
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
            p.z = max(0.018 + 0.02 * c["lech"], p.z) + cao_dat(p.x, p.y) - Z_DAT
            diem.append(p)
    return diem


def rau():
    rd = random.Random(21)
    cac_la, loai_la = [], []
    for hang in range(2):
        for cot in range(5):
            loai = ((0, 2, 1, 0, 2), (1, 0, 2, 1, 0))[hang][cot]
            x, y, to = -1.9 + cot * 0.95, (hang * 2 - 1) * HANG, rd.uniform(1.12, 1.3)
            if loai == 2:
                vong = [(8, 0.62, 0.40, 0.56, 0.24), (6, 0.36, 0.25, 0.52, 0.21), (4, 0.16, 0.12, 0.42, 0.16)]
            else:
                vong = [(8, 1.12, 0.42, 0.43, 0.36), (7, 0.78, 0.36, 0.40, 0.33), (6, 0.45, 0.25, 0.34, 0.28), (4, 0.18, 0.1, 0.27, 0.22)]
            for v, (n, ngieng, cong, dai, rong) in enumerate(vong):
                for i in range(n):
                    cac_la.append(dict(x=x, y=y, cai=loai == 2, huong=2 * PI * (i + 0.5 * v) / n + rd.uniform(-0.12, 0.12) + x,
                                       ngieng=ngieng + rd.uniform(-0.07, 0.07), cong=cong, dai=dai * to * rd.uniform(0.92, 1.06),
                                       rong=rong * to, long=0.22 if loai == 2 else 0.3, nhan=0.005 if loai == 2 else 0.021,
                                       pha=rd.uniform(0, 6), lech=rd.uniform(0, 0.3), tre=rd.uniform(0, 0.3)))
                    loai_la.append(loai)
    me = bpy.data.meshes.new("cay_rau")
    b = DOC * NGANG
    me.from_pydata([p for c in cac_la for p in la(c, 0)], [],
                   [(q * b + i * NGANG + j, q * b + i * NGANG + j + 1, q * b + (i + 1) * NGANG + j + 1, q * b + (i + 1) * NGANG + j)
                    for q in range(len(cac_la)) for i in range(DOC - 1) for j in range(NGANG - 1)])
    me.materials.append(vat_lieu_la())
    me.shade_smooth()
    lop = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        q, d = divmod(lp.vertex_index, b)
        i, j = divmod(d, NGANG)
        lop.uv[lp.index].vector = ((loai_la[q] + 0.03 + 0.94 * j / (NGANG - 1)) / 3, i / (DOC - 1))
    o = bpy.data.objects.new("cay_rau", me)
    o.location = LUONG + Vector((0, 0, Z_DAT))
    bpy.context.scene.collection.objects.link(o)
    # Các dáng từ rũ (0) tới gần tươi; mỗi lá vươn lên sớm muộn khác nhau
    o.shape_key_add(name="goc")
    for t in (0, 0.2, 0.4, 0.6, 0.8):
        kb = o.shape_key_add(name=f"ru_{int(t * 10)}")
        dinh = []
        for c in cac_la:
            u = max(0, min(1, (t - c["tre"]) / 0.7))
            dinh += la(c, 1 - u * u * (3 - 2 * u))
        kb.data.foreach_set("co", [s for p in dinh for s in p])
        kb.value = 1 if t == 0 else 0
    return o


# ---------- Bể nước, ống, vòi, khối điều khiển ----------
def be_nuoc():
    k = Khoi("be_nuoc")
    for x in (-1, 1):                                # chân bể
        for y in (-1, 1):
            k.hop("xam", (0.1, 0.1, BE_DAY - 0.1), (x * 0.52, y * 0.52, (BE_DAY - 0.1) / 2), 0.012)
            k.hop("den", (0.16, 0.16, 0.04), (x * 0.52, y * 0.52, 0.02), 0.008)
        k.hop("xam", (0.05, 1.04, 0.07), (x * 0.52, 0, 0.38), 0.008)
        k.hop("xam", (1.04, 0.05, 0.07), (0, x * 0.52, 0.38), 0.008)
    k.hop("xam", (1.3, 1.3, 0.09), (0, 0, BE_DAY - 0.055), 0.015)
    z, D = BE_DAY, 0.03
    R = BE_R
    k.tien("nhua_trong", [(0, z), (R + D, z), (R + D, z + BE_CAO), (R, z + BE_CAO), (R, z + 0.03), (0, z + 0.03)], canh=56)
    for h in (0.03, BE_CAO * 0.5, BE_CAO):
        vanh(k, "vien_kinh", R + D, 0.022, z + h, 56)
    k.tien("xanh_duong", [(R + 0.07, z + BE_CAO), (R + 0.07, z + BE_CAO + 0.07), (R - 0.1, z + BE_CAO + 0.15), (0.22, z + BE_CAO + 0.2),
                          (0.22, z + BE_CAO + 0.27), (0.19, z + BE_CAO + 0.29), (0, z + BE_CAO + 0.29)], canh=56)
    k.tien("xanh_duong", [(0, z + BE_CAO - 0.005), (R + 0.07, z + BE_CAO)], canh=56)
    for i in range(9):                               # vạch mức nước, số để web ghi
        a0, dai = -1.28, 0.26 if i % 2 == 0 else 0.15
        h = z + 0.12 + i * (BE_CAO - 0.24) / 8
        for j in range(3):
            a = a0 + dai * (j + 0.5) / 3 / (R + D)
            k.hop("trang", (dai / 3 + 0.004, 0.012, 0.022), (0, 0, 0), 0,
                  DAT(((R + D + 0.004) * math.cos(a), (R + D + 0.004) * math.sin(a), h)) @ Matrix.Rotation(a + PI / 2, 4, "Z"))
    k.xong(BE)
    n = Khoi("nuoc_trong_be")
    n.tien("nuoc_trong", [(0, 0), (R - 0.012, 0), (R - 0.012, 1), (0, 1)], canh=56)
    n.bm.verts.ensure_lookup_table()
    for v in n.bm.verts:
        v.co.z *= BE_CAO * 0.9
    return n.xong(BE + Vector((0, 0, BE_DAY + 0.034)))


HOP = Vector((-2.42, -0.25, 0))                      # khối điều khiển, đứng trên đường ống


def voi_tuoi():
    k = Khoi("voi_tuoi")
    yb = LUONG.y
    z = 0.62                                         # ống đi trên mặt đất giữa hai hàng rau
    r = 0.045
    duong = [(BE.x + 0.3, yb, BE_DAY - 0.1), (BE.x + 0.3, yb, 0.3), (HOP.x, yb, 0.3)]
    ong(k, "xanh_nhat", (BE.x + 0.3, BE.y - 0.3, BE_DAY - 0.14), (BE.x + 0.3, yb, BE_DAY - 0.14), r)
    ong(k, "xanh_nhat", (BE.x + 0.3, BE.y - 0.3, BE_DAY + 0.02), (BE.x + 0.3, BE.y - 0.3, BE_DAY - 0.14), r)
    ong(k, "xanh_nhat", (BE.x + 0.3, yb, BE_DAY - 0.14), duong[1], r)
    ong(k, "xanh_nhat", duong[1], duong[2], r)
    x1 = LUONG.x - DX - 0.17
    ong(k, "xanh_nhat", (HOP.x, yb, z + 0.1), (LUONG.x + VOI_X[-1], yb, z + 0.1), r)
    for x in (BE.x + 0.3,):
        for p in ((x, yb, BE_DAY - 0.14), (x, yb, 0.3)):
            k.tien("xanh_duong", [(0, -0.07), (0.066, -0.06), (0.066, 0.06), (0, 0.07)], p, 20)
    k.tien("xanh_duong", [(0.068, -0.05), (0.068, 0.05), (0.045, 0.05), (0.045, -0.05), (0.068, -0.05)], canh=20,
           M=DAT((x1 - 0.02, yb, z + 0.1)) @ Matrix.Rotation(PI / 2, 4, "Y"))
    for x in VOI_X:
        x += LUONG.x
        k.tien("xanh_duong", [(0, -0.075), (0.068, -0.06), (0.068, 0.06), (0.05, 0.075), (0, 0.075)], (x, yb, z + 0.1), 20)
        ong(k, "xanh_nhat", (x, yb, z + 0.1), (x, yb, Z_VOI - 0.1), 0.032)
        k.tien("den", [(0.034, -0.12), (0.055, -0.1), (0.055, -0.03), (0.085, 0), (0.085, 0.03), (0.05, 0.06), (0, 0.07)], (x, yb, Z_VOI), 24)
        k.tien("cam", [(0.088, 0.004), (0.092, 0.015), (0.088, 0.026)], (x, yb, Z_VOI), 24)
    for x in (-2.05, -0.7, 0.7):                     # cọc đỡ ống
        k.hop("go_sang", (0.06, 0.13, 0.32), (LUONG.x + x, yb, 0.58), 0.01)
    k.xong()

    h = Khoi("khoi_dieu_khien")
    h.hop("xam", (0.5, 0.5, 0.08), (0, 0, 0.04), 0.012)
    h.hop("trang", (0.42, 0.42, 0.86), (0, 0, 0.51), 0.05, doan=3)
    h.hop("xanh_la", (0.43, 0.43, 0.07), (0, 0, 0.8), 0.02, doan=2)
    M = DAT((0, -0.21, 0)) @ xoay_x(PI / 2)
    h.tien("xam", [(0.085, 0), (0.085, 0.012), (0.066, 0.016), (0.066, 0)], canh=28, M=DAT((0, 0, 0.6)) @ M)
    h.tien("den_xanh_sang", [(0.064, 0), (0.06, 0.014), (0.03, 0.024), (0, 0.026)], canh=28, M=DAT((0, 0, 0.6)) @ M)
    for i in range(4):                               # khe thoáng
        h.hop("xam", (0.22, 0.01, 0.018), (0, -0.21, 0.2 + i * 0.05), 0)
    h.xong(HOP)


def tia_nuoc():
    """Mỗi đầu phun một vật, gốc ở đầu phun. Tia uốn xoắn nên khi xoay trông như nước văng ra và rơi xuống."""
    ds = []
    for so, xv in enumerate(VOI_X, 1):
        rd = random.Random(so)
        k = Khoi(f"tia_nuoc_{so}")

        def quy_dao(s, a0, xa):
            r = 0.09 + xa * s
            a = a0 - (1.15 if so % 2 else -1.15) * s
            return Vector((r * math.cos(a), r * math.sin(a), 0.015 + 0.75 * s - (0.75 + Z_VOI - 0.56) * s * s))
        for t in range(16):
            a0, xa = 2 * PI * t / 16, (0.86, 0.66, 0.92, 0.5)[t % 4] * rd.uniform(0.96, 1.04)
            n = 9
            for g in range(n):
                s1 = (g + (t % 3) / 3) / n
                s2 = min(1, s1 + 0.085)
                bm, vong = bmesh.new(), []
                to = 0.013 + 0.007 * s1
                for i, w in enumerate((0.15, 0.85, 1, 0.2)):
                    s = s1 + (s2 - s1) * i / 3
                    p, h = quy_dao(s, a0, xa), (quy_dao(s + 0.01, a0, xa) - quy_dao(s, a0, xa)).normalized()
                    b1 = h.orthogonal().normalized() if i == 0 else (b1 - h * b1.dot(h)).normalized()
                    b2 = h.cross(b1)
                    vong.append([bm.verts.new(p + (b1 * math.cos(q * PI / 2.5) + b2 * math.sin(q * PI / 2.5)) * to * w) for q in range(5)])
                for u, v in zip(vong, vong[1:]):
                    for q in range(5):
                        bm.faces.new((u[q], u[(q + 1) % 5], v[(q + 1) % 5], v[q]))
                bm.faces.new(vong[0][::-1])
                bm.faces.new(vong[-1])
                k.them(bm, "nuoc_trong")
        ds.append(k.xong(LUONG + Vector((xv, 0, Z_VOI))))
    return ds


# ---------- Bảng số liệu, Mặt Trời ----------
def bang_so_lieu():
    k = Khoi("bang_so_lieu")
    for x in (-0.42, 0.42):
        k.hop("xam", (0.08, 0.08, 1.3), (x, 0.03, 0.65), 0.012)
        k.hop("xam", (0.2, 0.26, 0.05), (x, 0.03, 0.025), 0.012)
    M = DAT((0, 0, 1.62)) @ xoay_x(-0.16)
    k.hop("trang", (1.36, 0.13, 1.06), (0, 0, 0), 0.05, M, 3)
    k.hop("kinh", (1.2, 0.02, 0.9), (0, -0.062, 0), 0.008, M)
    for i, z in enumerate((0.28, 0, -0.28)):         # ba dòng: độ ẩm, nắng, bể nước; số liệu để web ghi
        T = M @ DAT((-0.44, -0.078, z))
        if i == 0:
            k.dun("xanh_nhat", [(0.085 * math.sin(a) * (math.sin(a / 2) ** 1.3), 0.1 * math.cos(a)) for a in np.linspace(0, 2 * PI, 25)[:-1]], 0.014, T)
        elif i == 1:
            k.dun("vang", [(0.052 * math.cos(a), 0.052 * math.sin(a)) for a in np.linspace(0, 2 * PI, 25)[:-1]], 0.014, T)
            for j in range(8):
                k.hop("vang", (0.036, 0.014, 0.016), (0.086, 0, 0), 0, T @ Matrix.Rotation(j * PI / 4, 4, "Y"))
        else:
            for kt, vt in (((0.014, 0.014, 0.16), (-0.07, 0, 0)), ((0.014, 0.014, 0.16), (0.07, 0, 0)), ((0.154, 0.014, 0.014), (0, 0, -0.08))):
                k.hop("trang", kt, vt, 0, T)
            k.hop("den_xanh_duong", (0.118, 0.012, 0.08), (0, 0, -0.03), 0, T)
        k.hop("xam_than", (0.76, 0.012, 0.17), (0.15, -0.074, z), 0.004, M)
    k.hop("xanh_la", (1.36, 0.15, 0.06), (0, 0, 0.55), 0.015, M, 2)
    bmesh.ops.transform(k.bm, matrix=Matrix.Rotation(-0.28, 4, "Z"), verts=k.bm.verts)
    k.xong((3.85, 0.1, 0))


def mat_troi():
    k = Khoi("mat_troi")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=20, radius=0.5)
    k.them(bm, "phat_sang")
    for i in range(12):                              # tia nắng xếp vòng, mặt quay về phía trước
        M = Matrix.Rotation(i * PI / 6, 4, "Y") @ DAT((0, 0, 0.6))
        k.tien("vang", [(0, 0), (0.085, 0.01), (0.06, 0.1), (0, 0.3 if i % 2 else 0.2)], canh=14, M=M)
    k.xong((3.1, 2.3, 4.3))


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
    for ten in ("nhua_trong", "vien_kinh", "nuoc_trong", "nuoc_loc"):
        bpy.data.materials["mau_" + ten].use_backface_culling = True
    san_vuon()
    uot = luong()
    cay = rau()
    nuoc = be_nuoc()
    voi_tuoi()
    tia = tia_nuoc()
    bang_so_lieu()
    mat_troi()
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
