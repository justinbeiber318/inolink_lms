"""Dựng cảnh lớp 4: Bình lọc nước cho bể cá, theo ảnh trong anh-minh-hoa/lop-4/.

blender --background --factory-startup --python blender/lop-4/dung_lop4.py -- --ghi-de

Script dựng cả hình lẫn hoạt ảnh. Không chạy lại nếu đã chỉnh tay lop4.blend.
Mặt bàn ở Z = 0. Chai lọc úp ngược, tâm ở (X0, 0).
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
from dung_lop2 import lay_dau, xoay_x  # noqa: E402
from lua_khoi import _anh, _dai, _them_kenh, _vat_lieu  # noqa: E402

X0 = -1.4
MIENG, CO, VAI, DINH = 1.1, 1.5, 2.15, 4.05      # cao độ miệng chai, hết cổ, hết vai, đỉnh hở
R_CO, R_CHAI = 0.2, 0.92                           # bán kính trong
Z_BONG, Z_THAN, Z_CAT, Z_SOI = 2.16, 2.66, 3.12, 3.55   # mặt trên của từng lớp


def r_trong(z):
    """Bán kính lòng chai ở cao độ z."""
    u = max(0, min(1, (z - CO) / (VAI - CO)))
    return R_CO + (R_CHAI - R_CO) * math.sin(u * PI / 2) ** 0.8 if u else R_CO


def vong_xoay(k, mau, ham, n, canh, M=None):
    """Lưới tròn xoay tổng quát. ham(i, góc) trả về (bán kính, cao)."""
    bm, vong = bmesh.new(), []
    for i in range(n):
        diem = [ham(i, 2 * PI * j / canh) for j in range(canh)]
        vong.append([bm.verts.new((r * math.cos(2 * PI * j / canh), r * math.sin(2 * PI * j / canh), z)) for j, (r, z) in enumerate(diem)])
    for a, b in zip(vong, vong[1:]):
        for j in range(canh):
            m = (j + 1) % canh
            bm.faces.new((a[j], a[m], b[m], b[j]))
    bm.faces.new(vong[0][::-1])
    bm.faces.new(vong[-1])
    k.them(bm, mau, M)


def ong(k, mau, a, b, r1, r2, canh=16):
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    k.tien(mau, [(0, -r1 * 0.7), (r1 * 0.7, -r1 * 0.5), (r1, 0), (r2, L), (r2 * 0.7, L + r2 * 0.5), (0, L + r2 * 0.7)], canh=canh,
           M=Matrix.Translation(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4())


def vong_tron(k, mau, R, r, z, canh=48, M=None):
    k.tien(mau, [(R + r * math.cos(2 * PI * i / 10), z + r * math.sin(2 * PI * i / 10)) for i in range(11)], canh=canh, M=M)


def vet_bong(k, goc, rong, z1, z2, ban_kinh):
    """Vệt sáng dọc thành chai, cốc, thuôn hai đầu."""
    bm, n, luoi = bmesh.new(), 14, []
    for i in range(n + 1):
        z = z1 + (z2 - z1) * i / n
        w = rong * (0.08 + 0.92 * math.sin(PI * i / n) ** 0.45)
        luoi.append([bm.verts.new((ban_kinh(z) * math.cos(goc + w * e), ban_kinh(z) * math.sin(goc + w * e), z)) for e in (-0.5, 0, 0.5)])
    for a, b in zip(luoi, luoi[1:]):
        for e in (0, 1):
            bm.faces.new((a[e], a[e + 1], b[e + 1], b[e]))
    k.them(bm, "vien_kinh")
    if (lambda f: f.normal.dot(Vector((f.calc_center_median().x, f.calc_center_median().y, 0))) < 0)(k.bm.faces[:][-1]):
        bmesh.ops.reverse_faces(k.bm, faces=k.bm.faces[:][-2 * n:])


# ---------- Bàn ----------
def mat_ban():
    k = Khoi("mat_ban")
    for i in range(6):
        k.hop("go_sang", (8.4, 0.885, 0.16), (0, -2.25 + i * 0.9, -0.08), 0.012)
    k.hop("go", (8.2, 5.2, 0.12), (0, 0, -0.2), 0)
    for y in (-2.62, 2.62):
        k.hop("go", (8.4, 0.16, 0.34), (0, y - math.copysign(0.02, y), -0.19), 0.015)
    k.xong()


# ---------- Bình lọc ----------
def chai_nhua():
    k = Khoi("chai_nhua")
    D = 0.022
    cao = [MIENG, MIENG + 0.2, CO] + [CO + (VAI - CO) * i / 14 for i in range(1, 15)] + [DINH]
    k.tien("nhua_trong", [(r_trong(z) + D, z) for z in cao] + [(r_trong(z), z) for z in reversed(cao)] + [(R_CO + D, MIENG)], canh=64)
    vong_tron(k, "vien_kinh", R_CHAI + D / 2, 0.02, DINH, 64)
    vong_tron(k, "vien_kinh", R_CO + D / 2, 0.016, MIENG, 32)
    for z in (1.18, 1.25):                           # ren cổ chai
        vong_tron(k, "vien_kinh", R_CO + D, 0.012, z, 32)
    k.tien("xanh_duong", [(R_CO + D, 1.31), (R_CO + 0.075, 1.32), (R_CO + 0.075, 1.41), (R_CO + D, 1.42), (R_CO + D, 1.31)], canh=40)
    for goc, rong, z1, z2 in ((-2.05, 0.10, 2.3, 3.9), (-1.88, 0.03, 2.5, 3.7), (-0.75, 0.045, 2.3, 3.9)):
        vet_bong(k, goc, rong, z1, z2, lambda z: R_CHAI + D + 0.004)
    k.xong((X0, 0, 0))

    g = Khoi("gia_do")
    z = 1.98
    R = r_trong(z) + D
    g.tien("xam", [(R + 0.005, z - 0.05), (R + 0.17, z - 0.05), (R + 0.17, z + 0.04), (R + 0.03, z + 0.04), (R + 0.005, z - 0.05)], canh=56)
    for i in range(4):
        a = PI / 4 + i * PI / 2
        d = Vector((math.cos(a), math.sin(a), 0))
        ong(g, "xam", d * (R + 0.1) + Vector((0, 0, z - 0.06)), d * 1.32 + Vector((0, 0, 0.12)), 0.05, 0.05)
        ong(g, "den", d * 1.315 + Vector((0, 0, 0.17)), d * 1.33 + Vector((0, 0, 0.055)), 0.072, 0.078)
    g.xong((X0, 0, 0))


def gon(z, a):
    """Ranh giới gợn nhẹ giữa hai lớp."""
    return z + 0.022 * math.sin(3 * a + z * 9) + 0.014 * math.sin(7 * a + z * 5)


def vat_lieu_cat():
    rd = np.random.default_rng(4)
    hat = rd.normal(0, 1, (256, 256))
    hat = (hat + np.roll(hat, 1, 0) + np.roll(hat, 1, 1) + np.roll(hat, (1, 1), (0, 1))) / 2
    vl = _vat_lieu("cat_hat", _anh("cat_hat", _them_kenh(_dai(hat, [(-2.6, "8C6A3C"), (-1.2, "CFA762"), (0.3, "E3C483"), (2.2, "F5E2B4")]))))
    next(n for n in vl.node_tree.nodes if n.type == "TEX_IMAGE").extension = "REPEAT"
    return vl


def cac_lop():
    """Mỗi lớp là một vật, gốc ở tâm đáy lớp để web đổi chỗ được."""
    rd = random.Random(7)

    # Bông: khối trắng xốp, nút kín cổ chai
    k = Khoi("lop_bong")
    n = 26

    def bong(i, a):
        z = 1.3 + (Z_BONG - 1.3) * min(1, i / (n - 4))
        r = r_trong(z) - 0.012
        if i > n - 4:                                # vuốt vào giữa ở mặt trên
            r *= 1 - 0.33 * (i - (n - 4))
        p = Vector((r * math.cos(a), r * math.sin(a), z))
        lom = min(0.5, noise.voronoi(p * (5.5 if z > CO else 9))[0][0])
        return max(0.01, r - lom * (0.17 if z > CO else 0.05)), gon(z, a) if i >= n - 5 else z
    vong_xoay(k, "trang", bong, n, 72)
    o = k.xong((X0, 0, 1.3), 80)
    o.data.transform(DAT((0, 0, -1.3)))

    # Than hoạt tính: nhiều hạt nhỏ có cạnh, quanh một lõi đen
    k = Khoi("lop_than")
    z1, z2 = Z_BONG, Z_THAN
    vong_xoay(k, "den", lambda i, a: (r_trong(gon(z1, a)) - 0.05, gon((z1 + 0.01, z2 - 0.02)[i], a)), 2, 48)
    for i in range(760):
        a = rd.uniform(0, 2 * PI)
        z = gon(z1, a) + (gon(z2, a) - gon(z1, a)) * rd.uniform(0.02, 0.98)
        c = rd.uniform(0.026, 0.046)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=c)
        for v in bm.verts:
            v.co *= rd.uniform(0.75, 1.15)
        r = r_trong(z) - 0.014 - c * 1.15
        k.them(bm, "den" if i % 5 else "xam_than", DAT((r * math.cos(a), r * math.sin(a), z)) @ Matrix.Rotation(rd.uniform(0, 6), 4, "Z"))
    o = k.xong((X0, 0, z1), 12)
    o.data.transform(DAT((0, 0, -z1)))

    # Cát: khối mịn có hạt li ti
    k = Khoi("lop_cat")
    z1, z2 = Z_THAN, Z_CAT
    vong_xoay(k, "cat", lambda i, a: ((r_trong(z1) - 0.014) * (1, 1, 1, 0.5, 0.02)[i], gon((z1, (z1 + z2) / 2, z2, z2 + 0.02, z2 + 0.03)[i], a)), 5, 72)
    o = k.xong((X0, 0, z1))
    o.data.transform(DAT((0, 0, -z1)))
    o.data.materials[0] = vat_lieu_cat()
    lop = o.data.uv_layers.new(name="UVMap")
    for p in o.data.polygons:
        gocs = [math.atan2(o.data.vertices[v].co.y, o.data.vertices[v].co.x) for v in p.vertices]
        for li, v, g in zip(p.loop_indices, p.vertices, gocs):
            co = o.data.vertices[v].co
            if abs(p.normal.z) > 0.7:
                lop.uv[li].vector = (co.x * 1.6, co.y * 1.6)
            else:
                g += 2 * PI if g < max(gocs) - PI else 0
                lop.uv[li].vector = (g / (2 * PI) * 9, co.z * 1.6)

    # Sỏi: đá cuội nhiều màu, xếp sát thành chai và phủ mặt trên
    k = Khoi("lop_soi")
    z1, z2 = Z_CAT, Z_SOI
    vong_xoay(k, "nau", lambda i, a: (r_trong(z1) - 0.13, gon(z1 - 0.01, a) if i == 0 else z2 - 0.13), 2, 40)
    mau_da = ["xam", "gach_he", "da_nau", "xam_nhat", "cat", "da_nau", "xam"]

    def vien(x, y, z, c, huong):
        dang = [(0, -1)] + [(math.cos(t), math.sin(t)) for t in (-1.05, -0.5, 0, 0.5, 1.05)] + [(0, 1)]
        kt = (c * rd.uniform(1.05, 1.4), c * rd.uniform(0.62, 0.75), c * rd.uniform(0.75, 0.95))
        M = DAT((x, y, z)) @ Matrix.Rotation(huong, 4, "Z") @ Matrix.Rotation(rd.uniform(-0.6, 0.6), 4, "Y") @ Matrix.Diagonal((*kt, 1))
        k.tien(rd.choice(mau_da), [(abs(r) if abs(r) > 1e-6 else 0, h) for r, h in dang], canh=11, M=M)
    for hang in range(4):
        for i in range(27):
            a = 2 * PI * (i + 0.5 * (hang % 2)) / 27 + rd.uniform(-0.03, 0.03)
            c = rd.uniform(0.088, 0.112)
            r = R_CHAI - 0.02 - c * 0.78
            vien(r * math.cos(a), r * math.sin(a), gon(z1, a) + 0.075 + hang * 0.108 + rd.uniform(-0.015, 0.015), c, a + PI / 2)
    for R, n in ((0.66, 20), (0.45, 14), (0.24, 7), (0, 1)):
        for i in range(n):
            a = 2 * PI * i / n + R * 5
            vien(R * math.cos(a), R * math.sin(a), z2 - 0.05 + rd.uniform(-0.02, 0.04) + 0.05 * (1 - R), rd.uniform(0.1, 0.125), rd.uniform(0, 6))
    o = k.xong((X0, 0, z1), 60)
    o.data.transform(DAT((0, 0, -z1)))


# ---------- Cốc ----------
def coc_thuy_tinh(ten, r1, r2, cao, vt, day=0.03, mieng_rot=False):
    k = Khoi(ten)
    k.tien("nhua_trong", [(0, 0), (r1 + day, 0), (r2 + day, cao), (r2, cao), (r1, 0.05), (0, 0.05)], canh=56)
    vong_tron(k, "vien_kinh", r2 + day / 2, 0.021, cao, 56)
    vong_tron(k, "vien_kinh", r1 + day * 0.7, 0.02, 0.022, 56)
    for goc, rong in ((-2.1, 0.12), (-1.87, 0.035)):
        vet_bong(k, goc, rong, cao * 0.12, cao * 0.9, lambda z: r1 + (r2 - r1) * z / cao + day + 0.004)
    return k.xong(vt)


HUNG = (0.56, 0.7, 1.2)                             # cốc hứng: bán kính đáy, miệng, cao
DUC_R, DUC_CAO, DUC_NUOC = 0.43, 1.1, 0.72          # cốc nước đục, thành thẳng đứng
CHO_COC = Vector((0.45, -1.35, 0))
MEP = Vector((X0 + 0.36, 0, 4.86))                  # chỗ mép cốc khi rót


def luoi_nuoc(ten, mau, cot, cac_dang, vt):
    """Khối nước có nhiều dáng. cac_dang: danh sách dáng, mỗi dáng là danh sách đỉnh; dáng đầu là lưới gốc."""
    dinh, mat = cac_dang[0], cot
    me = bpy.data.meshes.new(ten)
    me.from_pydata(dinh, [], mat)
    me.materials.append(bpy.data.materials["mau_" + mau] if isinstance(mau, str) else mau)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=0.7)
    o = bpy.data.objects.new(ten, me)
    o.location = vt
    bpy.context.scene.collection.objects.link(o)
    if len(cac_dang) > 1:
        o.shape_key_add(name="goc")
        for i, d in enumerate(cac_dang[1:], 1):
            kb = o.shape_key_add(name=f"dang_{i}")
            kb.data.foreach_set("co", [c for v in d for c in v])
            kb.value = 0
    return o


def tron_dac(vong_day, ham_day, ham_mat, canh=40, vong=8):
    """Khối đứng: đáy, thành và mặt trên chia vòng. Trả về (đỉnh, mặt). ham(x tỉ lệ, y tỉ lệ) → toạ độ."""
    dinh, mat = [], []
    huong = [(math.cos(2 * PI * j / canh), math.sin(2 * PI * j / canh)) for j in range(canh)]
    dinh += [ham_day(x, y) for x, y in huong]
    mat.append(tuple(reversed(range(canh))))
    for i in range(vong, 0, -1):
        goc = len(dinh)
        dinh += [ham_mat(x * i / vong, y * i / vong) for x, y in huong]
        truoc = goc - canh
        mat += [(truoc + j, truoc + (j + 1) % canh, goc + (j + 1) % canh, goc + j) for j in range(canh)]
    dinh.append(ham_mat(0, 0))
    goc = len(dinh) - 1 - canh
    mat += [(goc + j, goc + (j + 1) % canh, len(dinh) - 1) for j in range(canh)]
    return dinh, mat


def nuoc_nghieng(goc, tich):
    """Dáng nước trong cốc nghiêng `goc` về -X, mặt nước luôn nằm ngang. tich: thể tích / diện tích đáy."""
    t = math.tan(goc)
    R, H, day = DUC_R - 0.006, DUC_CAO - 0.02, 0.056
    luoi = [(R * r * math.cos(a), r) for r in np.linspace(0.05, 0.95, 10) for a in np.linspace(0, 2 * PI, 25)[:-1]]
    x = np.array([p[0] for p in luoi])
    w = np.array([p[1] for p in luoi])

    def the_tich(c):
        return float((np.clip(c - x * t, 0, H - day) * w).sum() / w.sum())
    tran = (H - day) - R * t                         # mặt nước vừa chạm mép
    if the_tich(tran) <= tich:
        c = tran
    else:
        a, b = -5 * (1 + t), H
        for _ in range(50):
            c = (a + b) / 2
            a, b = (c, b) if the_tich(c) < tich else (a, c)
    con = min(tich, the_tich(c))

    def mat_tren(px, py):
        return Vector((R * px, R * py, day + max(0.003, min(H - day, c - R * px * t))))
    dinh, mat = tron_dac(None, lambda px, py: Vector((R * px, R * py, day)), mat_tren)
    return dinh, mat, con


def ong_nuoc(duong, ban_kinh, canh=14):
    """Lưới ống theo đường; duong, ban_kinh nhận tham số 0..1."""
    N = 22

    def dung(s_dau, s_cuoi):
        dinh = []
        for i in range(N):
            s = s_dau + (s_cuoi - s_dau) * i / (N - 1)
            r = ban_kinh(s) * (min(1, (s_cuoi - s_dau) * 6))
            dinh += [duong(s) + Vector((r * math.cos(2 * PI * j / canh), r * math.sin(2 * PI * j / canh), 0)) for j in range(canh)]
        return dinh
    mat = [(i * canh + j, i * canh + (j + 1) % canh, (i + 1) * canh + (j + 1) % canh, (i + 1) * canh + j)
           for i in range(N - 1) for j in range(canh)]
    mat = [f[::-1] for f in mat]                     # ống đi từ trên xuống
    return dung, mat


def an(dinh):
    """Dáng thu về một điểm để ẩn. Không ẩn bằng scale, vì vật vừa có scale vừa có shape key sẽ mất một thứ khi xuất."""
    return [Vector((0, 0, 0.002)) + v * 0.0005 for v in dinh]


def nuoc_va_coc():
    """Trả về các vật cần cho hoạt ảnh."""
    v = {}
    coc_thuy_tinh("coc_hung", HUNG[0], HUNG[1], HUNG[2], (X0, 0, 0))
    v["coc"] = coc_thuy_tinh("coc_nuoc_duc", DUC_R, DUC_R, DUC_CAO, CHO_COC)

    # Nước đục: các dáng ứng với góc nghiêng tăng dần, rồi dựng cốc lại
    dang, goc_dang, tich = [], [], DUC_NUOC - 0.056
    for g in (0, 15, 30, 40, 50, 60, 68, 75, 81, 85):
        d, mat, tich = nuoc_nghieng(math.radians(g), tich)
        dang.append(d)
        goc_dang.append(math.radians(g))
    for g in (60, 0):
        dang.append(nuoc_nghieng(math.radians(g), tich)[0])
    v["nuoc_duc"] = luoi_nuoc("nuoc_duc", "nuoc_duc", mat, dang, (0, 0, 0))
    v["nuoc_duc"].parent = v["coc"]
    v["goc_dang"] = goc_dang

    # Dòng nước đục từ mép cốc xuống mặt sỏi
    dich = Vector((X0 + 0.02, 0, Z_SOI + 0.03))

    def roi(s):
        p = MEP.lerp(dich, s)
        p.x = MEP.x + (dich.x - MEP.x) * (1 - (1 - s) ** 2.2)
        p.z = MEP.z + (dich.z - MEP.z) * (0.25 * s + 0.75 * s * s) + 0.0
        return p - MEP
    dung, mat = ong_nuoc(roi, lambda s: 0.085 - 0.035 * s + 0.008 * math.sin(s * 17))
    v["dong_nuoc"] = luoi_nuoc("dong_nuoc", "nuoc_duc", mat, [dung(0, 1), dung(0, 0), dung(0, 0.5), dung(0.5, 1), dung(1, 1)], MEP)

    # Nước đục đọng trên mặt sỏi, dâng rồi rút
    R = R_CHAI - 0.008

    def dong(z):
        return tron_dac(None, lambda x, y: Vector((R * x, R * y, 0)), lambda x, y: Vector((R * x, R * y, z)), 56, 6)
    v["nuoc_tren_soi"] = luoi_nuoc("nuoc_tren_soi", "nuoc_duc_loang", dong(0.004)[1], [dong(0.47)[0], dong(0.004)[0], an(dong(0.004)[0])], (X0, 0, Z_CAT + 0.01))

    # Vệt nước thấm qua các lớp, sát thành chai: nâu ở sỏi, trong dần tới cổ chai
    rd = random.Random(12)
    vet = [(2 * PI * (i + rd.uniform(-0.25, 0.25)) / 15, rd.uniform(0.045, 0.095), rd.uniform(0, 6)) for i in range(15)]
    Z1, Z2, N = Z_SOI - 0.02, MIENG + 0.02, 40

    def tham(dau, cuoi):
        dinh = []
        for a0, w, pha in vet:
            for i in range(N):
                goc_s = i / (N - 1)
                s = max(dau, min(cuoi, goc_s))           # chỗ nước chưa tới thì dồn về đầu vệt, màu giữ theo độ cao
                z = Z1 + (Z2 - Z1) * s
                r = r_trong(z) - 0.005
                a = a0 + 0.07 * math.sin(s * 13 + pha) + 0.04 * math.sin(s * 29 + pha)
                rong = w * (0.75 + 0.35 * math.sin(s * 21 + pha * 2)) * max(0, min(1, (cuoi - goc_s) * 9 + 0.04, (goc_s - dau) * 9 + 0.04))
                rong *= min(1, 0.35 + r)
                dinh += [Vector((r * math.cos(a + e * rong / r), r * math.sin(a + e * rong / r), z)) for e in (-0.5, 0, 0.5)]
        return dinh
    mat = [(b + i * 3 + e, b + (i + 1) * 3 + e, b + (i + 1) * 3 + e + 1, b + i * 3 + e + 1)
           for q in range(len(vet)) for b in [q * N * 3] for i in range(N - 1) for e in (0, 1)]
    mau = _dai(np.repeat(np.linspace(0, 1, 128)[:, None], 8, 1),
               [(0, "9CD8F8"), (0.35, "A9D6EA"), (0.5, "B9B79A"), (0.72, "A98A58"), (0.85, "7A5220"), (1, "6E4510")])
    vl = _vat_lieu("nuoc_tham", _anh("nuoc_tham", _them_kenh(mau, 0.85)), trong=True)
    next(n for n in vl.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = 0.1
    moc = [(0, 0), (0, 0.25), (0, 0.5), (0, 0.75), (0.35, 1), (0.7, 1), (1, 1)]
    o = v["nuoc_tham"] = luoi_nuoc("nuoc_tham", vl, mat, [tham(0, 1)] + [tham(*m) for m in moc], (X0, 0, 0))
    lop = o.data.uv_layers.new(name="UVMap")
    for lp in o.data.loops:
        lop.uv[lp.index].vector = (0.5, (o.data.vertices[lp.vertex_index].co.z - Z2) / (Z1 - Z2))

    # Dòng nước đã lọc chảy xuống cốc hứng
    dai = MIENG + 0.06 - 0.07
    dung, mat = ong_nuoc(lambda s: Vector((0.012 * math.sin(s * 9), 0, -dai * s)), lambda s: 0.075 - 0.03 * min(1, s * 2.5) + 0.005 * math.sin(s * 23))
    v["dong_nuoc_sach"] = luoi_nuoc("dong_nuoc_sach", "nuoc_loc", mat, [dung(0, 1), dung(0, 0), dung(0, 0.5), dung(0.5, 1), dung(1, 1)], (X0, 0, MIENG + 0.06))

    # Nước trong cốc hứng: thành cốc loe nên miệng nước rộng dần khi dâng
    def hung(h):
        def r(z):
            return HUNG[0] + (HUNG[1] - HUNG[0]) * (z - 0.05) / (HUNG[2] - 0.05) - 0.008

        def mat_nuoc(x, y):
            d = math.hypot(x, y)
            return Vector((r(h) * x, r(h) * y, h - 0.055 + (0.012 * math.cos(d * 22) * (1 - d) if h > 0.2 else 0)))
        return tron_dac(None, lambda x, y: Vector((r(0.05) * x, r(0.05) * y, 0)), mat_nuoc, 56, 14)
    v["nuoc_trong_coc"] = luoi_nuoc("nuoc_trong_coc", "nuoc_loc", hung(0.8)[1], [hung(0.8)[0], hung(0.06)[0], an(hung(0.06)[0])], (X0, 0, 0.055))
    return v


# ---------- Bạn nhỏ ----------
def ban_nho():
    dau = lay_dau()
    k = Khoi("ban_nho")
    det = Matrix.Diagonal((1, 0.78, 1, 1))
    for s in (-1, 1):
        ong(k, "da_nguoi", (s * 0.085, 0, 0.12), (s * 0.085, 0, 0.3), 0.05, 0.055)
        k.tien("trang", [(0.054, 0.08), (0.056, 0.15), (0.05, 0.155)], (s * 0.085, 0, 0), 18)
        k.hop("den", (0.112, 0.2, 0.08), (s * 0.088, -0.03, 0.058), 0.026, doan=3)
        k.hop("den", (0.112, 0.2, 0.024), (s * 0.088, -0.03, 0.012), 0.006)
        k.tien("xanh_dam", [(0, 0.24), (0.095, 0.24), (0.09, 0.42), (0, 0.42)], (s * 0.082, 0, 0), 20)
    k.tien("xanh_dam", [(0, 0.36), (0.172, 0.36), (0.17, 0.44), (0, 0.44)], canh=28, M=det)
    k.tien("den", [(0.174, 0.425), (0.175, 0.455)], canh=28, M=det)
    k.tien("trang", [(0, 0.44), (0.172, 0.44), (0.17, 0.52), (0.162, 0.64), (0.138, 0.73), (0.07, 0.79), (0, 0.79)], canh=28, M=det)
    k.tien("trang", [(0.06, 0.765), (0.094, 0.762), (0.088, 0.822), (0.072, 0.83), (0.06, 0.79)], canh=28)
    for s in (-1, 1):                                # ve áo, túi áo
        k.dun("trang", [(0, 0.775), (s * 0.075, 0.79), (s * 0.06, 0.715)], 0.014, DAT((0, -0.106, 0)) @ xoay_x(-0.12))
    k.hop("xam_nhat", (0.006, 0.008, 0.27), (0, -0.133, 0.58), 0)
    for z in (0.5, 0.58, 0.66):
        k.tien("xam", [(0.008, 0), (0.008, 0.007), (0, 0.009)], canh=8, M=DAT((0.0, -0.135 + (z - 0.5) * 0.06, z)) @ xoay_x(PI / 2))
    k.hop("xanh_son", (0.055, 0.01, 0.06), (0.075, -0.123, 0.63), 0.006)

    def ban_tay(co, d, ngon_tro=False):
        ong(k, "da_nguoi", co + d * 0.02, co + d * 0.06, 0.036, 0.04)
        n0 = d.cross(Vector((0, 1, 0))).normalized()
        for i in range(4):
            n = n0 * (i - 1.5) * 0.02
            dai = 0.055 if (not ngon_tro or i == 0) else 0.008
            ong(k, "da_nguoi", co + d * 0.08 + n, co + d * (0.08 + dai) + n * 1.1, 0.013, 0.011, 10)
        ong(k, "da_nguoi", co + d * 0.04 + Vector((0, -0.02, 0.03)), co + d * 0.075 + Vector((0, -0.03, 0.05)), 0.014, 0.011, 10)
    # Tay phải (-X) chỉ vào bình lọc, tay trái cầm cốc nhỏ
    for vai, khuyu, co, tro in (((-0.13, 0, 0.7), (-0.25, -0.03, 0.66), (-0.36, -0.06, 0.76), True),
                                ((0.13, 0, 0.7), (0.21, -0.04, 0.56), (0.15, -0.16, 0.53), False)):
        vai, khuyu, co = Vector(vai), Vector(khuyu), Vector(co)
        giua = vai.lerp(khuyu, 0.75)
        ong(k, "trang", vai, giua, 0.058, 0.062)
        ong(k, "da_nguoi", giua, khuyu, 0.04, 0.038)
        ong(k, "da_nguoi", khuyu, co, 0.038, 0.034)
        if tro:
            ban_tay(co, (co - khuyu).normalized(), True)
    C = DAT((0.1, -0.215, 0.49))
    ong(k, "da_nguoi", (0.14, -0.18, 0.53), (0.12, -0.19, 0.53), 0.036, 0.036)
    for i in range(4):                               # ngón tay ôm cốc
        ong(k, "da_nguoi", (0.158, -0.205, 0.565 - i * 0.021), (0.125, -0.272, 0.562 - i * 0.021), 0.012, 0.011, 10)
    k.tien("vien_kinh", [(0, 0), (0.05, 0), (0.056, 0.15), (0.052, 0.15), (0.047, 0.01), (0, 0.01)], canh=24, M=C)
    k.tien("nuoc_duc", [(0, 0.012), (0.046, 0.012), (0.05, 0.1), (0, 0.1)], canh=24, M=C)

    n = len(k.bm.faces)
    if not k.bm.loops.layers.uv.get(dau.uv_layers[0].name):
        k.bm.loops.layers.uv.new(dau.uv_layers[0].name)
    k.bm.from_mesh(dau)
    k.bm.faces.ensure_lookup_table()
    for f in k.bm.faces[n:]:
        f.material_index = len(k.mau)
    bmesh.ops.transform(k.bm, matrix=Matrix.Rotation(-0.35, 4, "Z") @ Matrix.Scale(2.05, 4), verts=k.bm.verts)
    o = k.xong((1.75, 0.55, 0), 40)
    o.data.materials.append(dau.materials[0])
    bpy.data.meshes.remove(dau)


# ---------- Bếp và nồi ----------
def bep_dun():
    k = Khoi("bep_dun")
    k.hop("trang", (1.5, 1.35, 0.26), (0, 0, 0.21), 0.05, doan=3)
    k.hop("xam_nhat", (1.42, 1.27, 0.03), (0, 0, 0.345), 0.012)
    for x in (-0.6, 0.6):
        for y in (-0.52, 0.52):
            k.tru("den", 0.07, 0.09, (x, y, 0), 16)
    M = DAT((0, -0.675, 0.21)) @ xoay_x(PI / 2)
    k.tien("den", [(0.085, 0), (0.08, 0.05), (0.065, 0.06), (0, 0.06)], canh=28, M=DAT((0.12, 0, 0)) @ M)
    k.hop("trang", (0.016, 0.01, 0.055), (0.12, -0.738, 0.24), 0)
    k.hop("do", (0.2, 0.03, 0.09), (-0.45, -0.68, 0.21), 0.012, doan=2)
    k.tien("den_xanh_sang", [(0.024, 0), (0.024, 0.012), (0, 0.018)], canh=14, M=DAT((0.36, 0, 0)) @ M)
    k.tien("xam", [(0.56, 0.36), (0.56, 0.385), (0.5, 0.39), (0, 0.39)], canh=48)
    for R in (0.14, 0.25, 0.36, 0.47):               # dây đốt đỏ rực
        vong_tron(k, "cam" if R < 0.4 else "den_do_sang", R, 0.03, 0.405, 44)
    # Dây điện chạy ra sau
    diem = [Vector((0.74 + 0.5 * math.sin(t * 2.2) * 0.45, 0.35 + t * 1.15, 0.2 - 0.17 * min(1, t * 3))) for t in np.linspace(0, 1, 14)]
    for a, b in zip(diem, diem[1:]):
        ong(k, "den", a, b, 0.026, 0.026, 8)
    # Nồi
    z = 0.44
    k.tien("kim_loai", [(0, z), (0.46, z), (0.5, z + 0.05), (0.5, z + 0.6), (0.535, z + 0.615), (0.535, z + 0.64), (0.48, z + 0.64), (0.47, z + 0.5), (0, z + 0.5)], canh=56)
    for dz in (0.14, 0.52):
        vong_tron(k, "xam_nhat", 0.5, 0.008, z + dz, 56)
    k.tien("vien_kinh", [(0.5, z + 0.645), (0.42, z + 0.71), (0.25, z + 0.77), (0, z + 0.79)], canh=48)
    vong_tron(k, "kim_loai", 0.5, 0.02, z + 0.65, 56)
    k.tien("den", [(0.05, z + 0.785), (0.045, z + 0.83), (0.095, z + 0.86), (0.09, z + 0.9), (0, z + 0.915)], canh=24)
    k.hop("kim_loai", (0.16, 0.1, 0.05), (0.57, 0, z + 0.5), 0.012, doan=2)
    ong(k, "den", (0.66, 0, z + 0.51), (1.12, 0, z + 0.58), 0.05, 0.062)
    bmesh.ops.transform(k.bm, matrix=Matrix.Rotation(-0.25, 4, "Z"), verts=k.bm.verts)
    k.xong((2.85, -1.2, 0))


# ---------- Hoạt ảnh do_nuoc ----------
TEN, DAI = "do_nuoc", 234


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


def dong_dang(o, moc):
    """moc: [(khung, số dáng)] theo thứ tự; giữa hai mốc thì trộn đều. Dáng 0 là lưới gốc."""
    khoa = o.data.shape_keys
    ad = khoa.animation_data_create()
    for i in range(1, len(khoa.key_blocks)):
        k = khoa.key_blocks[i]
        for f, d in [(0, moc[0][1])] + moc + [(DAI, moc[-1][1])]:
            k.value = 1.0 if d == i else 0.0
            k.keyframe_insert("value", frame=1 + f)
    gan_track(ad, o.name)
    for f in khoa.key_blocks[1:]:
        f.value = 1.0 if khoa.key_blocks.find(f.name) == moc[0][1] else 0.0


def muot(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def hoat_anh(v):
    goc = v["goc_dang"]
    # Lúc rót, góc nghiêng ở khung f; các mốc trùng với dáng nước
    ROT = [(44, 0), (49, 1), (54, 2), (58, 3), (72, 4), (88, 5), (104, 6), (118, 7), (130, 8), (138, 9)]
    khung = [m[0] for m in ROT]
    CHO = Vector((X0 + 1.9, 0, 4.35))

    def goc_tai(f):
        if f <= 138:
            return float(np.interp(f, khung, goc))
        return goc[9] * (1 - muot((f - 144) / 24))

    def vi_tri(f):
        """Vị trí gốc cốc: nhấc lên, sang ngang, rót với mép cốc đứng yên, rồi trả về chỗ cũ."""
        g = goc_tai(f)
        mep = Vector((-DUC_R * math.cos(g) - DUC_CAO * math.sin(g), 0, DUC_CAO * math.cos(g) - DUC_R * math.sin(g)))
        rot = MEP + Vector((0.03, 0, 0.035)) - mep

        def di(u):                                   # 0: trên bàn, 1: chờ rót
            return Vector((CHO_COC.x + (CHO.x - CHO_COC.x) * muot((u - 0.35) / 0.65), CHO_COC.y * (1 - muot((u - 0.35) / 0.65)), CHO.z * muot(u / 0.85)))
        if f < 44:
            return di((f - 4) / 40)
        if f < 58:
            return CHO.lerp(rot, muot((f - 44) / 14))
        if f <= 144:
            return rot
        if f < 168:
            return rot.lerp(CHO, muot((f - 144) / 18))
        return di(1 - (f - 168) / 40)
    o = v["coc"]
    ad = o.animation_data_create()
    for f in range(DAI + 1):
        o.location = vi_tri(f)
        o.rotation_euler = (0, -goc_tai(f), 0)
        o.keyframe_insert("location", frame=1 + f)
        o.keyframe_insert("rotation_euler", frame=1 + f)
    gan_track(ad, o.name)
    dong_dang(v["nuoc_duc"], ROT + [(144, 9), (153, 10), (168, 11)])
    # Dáng ống nước: 1 chưa chảy, 2 nửa trên, 0 chảy đủ, 3 nửa dưới, 4 đã hết
    dong_dang(v["dong_nuoc"], [(57, 1), (61, 2), (65, 0), (136, 0), (140, 3), (144, 4)])
    dong_dang(v["nuoc_tren_soi"], [(63, 2), (64, 1), (112, 0), (134, 0), (184, 1), (185, 2)])
    dong_dang(v["nuoc_tham"], [(66, 1), (76, 2), (86, 3), (96, 4), (108, 0), (178, 0), (190, 5), (200, 6), (208, 7)])
    dong_dang(v["dong_nuoc_sach"], [(106, 1), (110, 2), (114, 0), (204, 0), (209, 3), (214, 4)])
    dong_dang(v["nuoc_trong_coc"], [(113, 2), (114, 1), (212, 0)])
    canh = bpy.context.scene
    canh.frame_start, canh.frame_end = 1, DAI + 1
    canh.frame_set(1)
    print(f"  {TEN}: {DAI / 24:.1f} giây")


def dung():
    # Vật trong suốt chỉ vẽ mặt ngoài, nếu không thành chai chồng 4 lớp làm mờ vật liệu bên trong
    for ten in ("nhua_trong", "vien_kinh", "nuoc_duc", "nuoc_duc_loang", "nuoc_loc"):
        bpy.data.materials["mau_" + ten].use_backface_culling = True
    mat_ban()
    chai_nhua()
    cac_lop()
    v = nuoc_va_coc()
    ban_nho()
    bep_dun()
    hoat_anh(v)


if __name__ == "__main__":
    dich = THU_MUC / "lop4.blend"
    if dich.exists() and "--ghi-de" not in sys.argv:
        sys.exit("Đã có lop4.blend. Thêm -- --ghi-de nếu chắc chắn muốn dựng lại từ đầu.")
    bpy.ops.wm.open_mainfile(filepath=str(THU_MUC.parent / "mau" / "mau.blend"))
    dung()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(dich), compress=True)
    print("Đã dựng:", dich)
