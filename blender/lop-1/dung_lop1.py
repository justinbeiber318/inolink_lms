"""Dựng cảnh lớp 1: Con đường đến trường an toàn, theo anh-minh-hoa/lop-1/lop1.png.

blender --background --factory-startup --python blender/lop-1/dung_lop1.py -- --ghi-de

Bạn nhỏ và ô tô lấy từ tai_ve.blend (nguồn ghi trong docs/NGUON_TAI_NGUYEN.md).
Không chạy lại nếu đã chỉnh tay lop1.blend, vì sẽ mất phần chỉnh tay.

Trục: ô tô chạy theo +X, bạn nhỏ qua đường theo +Y, trường ở phía +Y. Mặt đường Z = 0.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

THU_MUC = Path(__file__).resolve().parent
PI = math.pi
HE = 0.12                    # cao độ mặt vỉa hè
DUONG = (-2.9, 1.1)          # mép đường phía trước, phía sau
TIM_DUONG = -0.9
VACH_X = 1.3                 # tâm vạch qua đường và cổng trường
DAT = Matrix.Translation


class Khoi:
    """Gom nhiều mảnh, nhiều màu thành một vật thể."""

    def __init__(self, ten):
        self.ten, self.bm, self.mau = ten, bmesh.new(), []

    def them(self, bm, mau, M=None):
        if mau not in self.mau:
            self.mau.append(mau)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if M is not None:
            bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        for f in bm.faces:
            f.material_index = self.mau.index(mau)
        me = bpy.data.meshes.new("tam")
        bm.to_mesh(me)
        bm.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        return self

    def hop(self, mau, kt, vt, bo=0.01, M=None, doan=1):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=kt, verts=bm.verts)
        if bo:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bo, min(kt) * 0.4), segments=doan, affect="EDGES")
        return self.them(bm, mau, (M or Matrix()) @ DAT(vt))

    def dun(self, mau, diem, day, M=None):
        """Đùn hình trên mặt XZ theo trục Y, dày `day` quanh Y = 0."""
        bm = bmesh.new()
        a = [bm.verts.new((x, -day / 2, z)) for x, z in diem]
        b = [bm.verts.new((x, day / 2, z)) for x, z in diem]
        bm.faces.new(a)
        bm.faces.new(b[::-1])
        for i in range(len(diem)):
            j = (i + 1) % len(diem)
            bm.faces.new((a[i], a[j], b[j], b[i]))
        return self.them(bm, mau, M)

    def tien(self, mau, diem, vt=(0, 0, 0), canh=20, M=None):
        """Xoay biên dạng (bán kính, cao) quanh trục Z."""
        bm, vong = bmesh.new(), []
        for r, z in diem:
            vong.append([bm.verts.new((0, 0, z))] if r < 1e-6 else
                        [bm.verts.new((r * math.cos(2 * PI * i / canh), r * math.sin(2 * PI * i / canh), z))
                         for i in range(canh)])
        for a, b in zip(vong, vong[1:]):
            for i in range(canh):
                j = (i + 1) % canh
                mat = ([a[0]] if len(a) == 1 else [a[i], a[j]]) + ([b[0]] if len(b) == 1 else [b[j], b[i]])
                if len(mat) > 2:
                    bm.faces.new(mat)
        return self.them(bm, mau, (M or Matrix()) @ DAT(vt))

    def tru(self, mau, r, cao, vt, canh=12, M=None):
        return self.tien(mau, [(0, 0), (r, 0), (r, cao), (0, cao)], vt, canh, M)

    def xong(self, vt=(0, 0, 0), muot=35):
        """Mảnh dựng theo toạ độ riêng của vật; vt là vị trí đặt vật."""
        me = bpy.data.meshes.new(self.ten)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mau:
            me.materials.append(bpy.data.materials["mau_" + m])
        if muot:
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(muot))
        o = bpy.data.objects.new(self.ten, me)
        o.location = vt
        bpy.context.scene.collection.objects.link(o)
        return o


# ---------- Đường và vỉa hè ----------
def duong_va_he():
    k = Khoi("mat_duong")
    giua = sum(DUONG) / 2
    k.hop("nhua_duong", (10, DUONG[1] - DUONG[0], 0.1), (0, giua, -0.05), 0)
    k.hop("dat", (10, 9.7, 0.25), (0, 0.15, -0.225), 0.02)
    for i in range(12):                              # vạch tim đường, chừa chỗ vạch qua đường
        x = -4.6 + i * 0.84
        if abs(x - VACH_X) > 1.5:
            k.hop("trang", (0.5, 0.07, 0.008), (x, TIM_DUONG, 0.004), 0)
    for y in (DUONG[0] + 0.2, DUONG[1] - 0.2):       # vạch mép đường
        for x1, x2 in ((-5, VACH_X - 1.05), (VACH_X + 1.05, 5)):
            k.hop("trang", (x2 - x1, 0.05, 0.008), ((x1 + x2) / 2, y, 0.004), 0)
    k.hop("trang", (0.13, 1.75, 0.008), (VACH_X - 1.1, -1.82, 0.004), 0)   # vạch dừng cho ô tô
    k.hop("trang", (0.13, 1.75, 0.008), (VACH_X + 1.1, 0.02, 0.004), 0)
    k.xong()

    v = Khoi("vach_qua_duong")
    for i in range(8):
        v.hop("trang", (1.5, 0.27, 0.012), (0, -1.75 + i * 0.5, 0.006), 0)
    v.xong((VACH_X, giua, 0))

    h = Khoi("via_he")
    for y1, y2, mep in ((-4.7, DUONG[0], DUONG[0] - 0.09), (DUONG[1], 2.45, DUONG[1] + 0.09)):
        h.hop("xam", (10, y2 - y1, HE - 0.015), (0, (y1 + y2) / 2, (HE - 0.015) / 2), 0)
        for i in range(10):                          # bó vỉa; chỗ vạch qua đường có dốc thấp
            h.hop("gach_he", (0.985, 0.18, HE + 0.01), (-4.5 + i, mep, (HE + 0.01) / 2), 0.02)
        a, b = (y1, y2 - 0.18) if y1 < 0 else (y1 + 0.18, y2)
        hang = round((b - a) / 0.5)
        ry = (b - a) / hang
        for r in range(hang):
            for c in range(20):
                x, y = -4.75 + c * 0.5, a + ry * (r + 0.5)
                vang = abs(x - VACH_X) < 0.75 and r == (hang - 1 if y1 < 0 else 0)
                h.hop("vang" if vang else "gach_he", (0.485, ry - 0.015, 0.03), (x, y, HE - 0.015), 0.005)
                if vang:                             # gạch nổi dẫn hướng
                    for d in range(4):
                        h.hop("vang", (0.05, ry * 0.8, 0.014), (x - 0.165 + d * 0.11, y, HE + 0.004), 0.004)
    h.xong()

    s = Khoi("san_truong")
    s.hop("cat", (10, 2.55, HE), (0, 3.725, HE / 2), 0.01)
    s.hop("gach_he", (1.3, 1.35, 0.02), (VACH_X, 3.1, HE + 0.005), 0.005)
    for x, w in ((-3.35, 3.0), (4.45, 0.9)):
        s.hop("co", (w, 0.6, 0.04), (x, 2.95, HE + 0.015), 0.01)
    s.xong()


# ---------- Đèn và biển báo ----------
def huong(x, y):
    """Ma trận xoay để mặt trước (-Y) quay về hướng (x, y)."""
    return Matrix.Rotation(math.atan2(x, -y), 4, "Z")


def den_giao_thong():
    goc, H = Vector((-0.05, 1.5, HE)), huong(-0.2, -0.98)
    k = Khoi("cot_den")
    k.tien("xam", [(0, 0), (0.17, 0), (0.17, 0.05), (0.1, 0.09), (0.085, 0.45), (0.05, 0.5), (0.05, 1.75), (0, 1.75)])
    k.hop("den", (0.4, 0.24, 1.08), (0, 0, 2.2), 0.05, H, 3)
    k.hop("den", (0.5, 0.03, 1.18), (0, 0.06, 2.2), 0.012, H)
    k.hop("vang", (0.52, 0.02, 1.2), (0, 0.075, 2.2), 0.008, H)
    k.tien("den", [(0, 0), (0.17, 0), (0.05, 0.08), (0, 0.08)], (0, 0, 2.73))
    cao = {"do": 2.54, "vang": 2.2, "xanh": 1.86}
    truoc = Matrix.Rotation(PI / 2, 4, "X")          # trục Z của khối tròn quay ra trước
    for z in cao.values():
        M = H @ DAT((0, -0.115, z)) @ truoc
        k.tien("xam", [(0.115, 0), (0.135, 0), (0.135, 0.02), (0.115, 0.02), (0.115, 0)], canh=28, M=M)
        bm, n = bmesh.new(), 14                      # vành che nắng, hở phía dưới
        hang = [[bm.verts.new((r * math.cos(a), r * math.sin(a), d)) for a in
                 (math.radians(-15 + 210 * i / n) for i in range(n + 1))]
                for r, d in ((0.13, 0), (0.14, 0.17), (0.125, 0.17), (0.115, 0))]
        for p, q in zip(hang, hang[1:]):
            for i in range(n):
                bm.faces.new((p[i], p[i + 1], q[i + 1], q[i]))
        k.them(bm, "den", M)
    k.xong(goc)
    # Kính tắt nằm sẵn ở mặt đèn. Kính sáng thụt vào trong hộp, khi bật thì đẩy ra 9 cm.
    kinh = [(0, 0), (0.112, 0), (0.108, 0.012), (0.08, 0.026), (0.04, 0.034), (0, 0.036)]
    for ten, z in cao.items():
        for duoi, lui in (("", -0.118), ("_sang", -0.118 + (-0.008 if ten == "xanh" else 0.082))):
            o = Khoi(f"den_{ten}{duoi}").tien(f"den_{ten}_{'sang' if duoi else 'tat'}", kinh, canh=28, M=H @ truoc)
            o.xong(goc + H @ Vector((0, lui, z)))


# Hình người trong đèn đi bộ: đầu (x, z, r) và các đoạn thân, tay, chân (x1, z1, x2, z2, nửa bề rộng)
NGUOI = {"do": ((0, 0.098, 0.027), ((0, 0.045, 0, -0.01, 0.03), (-0.042, 0.05, -0.046, -0.02, 0.011), (0.042, 0.05, 0.046, -0.02, 0.011),
                                    (-0.016, -0.02, -0.018, -0.115, 0.014), (0.016, -0.02, 0.018, -0.115, 0.014))),
         "xanh": ((0.008, 0.098, 0.027), ((0.004, 0.045, -0.002, -0.01, 0.025), (0.0, 0.052, -0.055, 0.0, 0.011), (0.006, 0.052, 0.06, 0.008, 0.011),
                                          (-0.004, -0.018, -0.058, -0.112, 0.014), (0.002, -0.018, 0.03, -0.062, 0.014), (0.03, -0.062, 0.058, -0.112, 0.013)))}


def hinh_nguoi(k, mau, kieu, M):
    """Hình người phẳng nổi 1,2 cm, mặt trước là -Y."""
    (x, z, r), doan = NGUOI[kieu]
    truoc = Matrix.Rotation(PI / 2, 4, "X")
    k.tien(mau, [(0, 0), (r, 0), (r, 0.012), (0, 0.012)], canh=16, M=M @ DAT((x, 0, z)) @ truoc)
    for i, (x1, z1, x2, z2, w) in enumerate(doan):
        d = Vector((x2 - x1, z2 - z1)).normalized()
        a = math.atan2(d.y, d.x)
        vien = [(x2 + w * math.cos(a + t), z2 + w * math.sin(a + t)) for t in (-PI / 2, -PI / 4, 0, PI / 4, PI / 2)] + \
               [(x1 + w * math.cos(a + t), z1 + w * math.sin(a + t)) for t in (PI / 2, 3 * PI / 4, PI, 5 * PI / 4, 3 * PI / 2)]
        k.dun(mau, vien, 0.012 + 0.001 * i, M @ DAT((0, -0.006, 0)))   # dày lệch nhau chút để không trùng mặt


def den_di_bo():
    """Đèn cho người đi bộ, gắn vào cột đèn, quay về phía bạn nhỏ đứng chờ. Hình sáng thụt vào hộp khi tắt."""
    goc, H = Vector((0.34, 1.42, HE + 1.2)), huong(0.2, -0.98)
    k = Khoi("den_di_bo")
    for z in (-0.2, 0.2):                            # hai tay đỡ ôm vào cột
        k.hop("xam", (0.42, 0.05, 0.05), (-0.2, 0.06, z), 0.008)
        k.tru("xam", 0.07, 0.07, (-0.39, 0.08, z - 0.035), 16)
    k.hop("den", (0.38, 0.2, 0.74), (0, 0, 0), 0.04, H, 3)
    k.hop("vang", (0.42, 0.02, 0.78), (0, 0.06, 0), 0.008, H)
    for ten, z in (("do", 0.17), ("xanh", -0.17)):
        k.hop("den", (0.36, 0.13, 0.02), (0, -0.15, z + 0.165), 0.005, H)   # mái che nắng
        for s in (-1, 1):
            k.hop("den", (0.02, 0.09, 0.3), (s * 0.17, -0.13, z + 0.01), 0.005, H)
        hinh_nguoi(k, f"den_{ten}_tat", ten, H @ DAT((0, -0.1, z)))
        o = Khoi(f"den_di_bo_{ten}_sang")
        hinh_nguoi(o, f"den_{ten}_sang", ten, H)
        o.xong(goc + H @ Vector((0, -0.106 if ten == "do" else -0.03, z)))
    k.xong(goc)


def bien_bao():
    """Biển chỉ dẫn vị trí người đi bộ sang ngang: nền xanh, tam giác trắng, hình người đen."""
    k, M = Khoi("bien_bao"), huong(0.45, -0.89)
    k.tien("xam", [(0, 0), (0.12, 0), (0.12, 0.03), (0.035, 0.05), (0.035, 2.1), (0, 2.1)], canh=14)
    z = 1.78
    k.hop("trang", (0.74, 0.03, 0.74), (0, -0.05, z), 0.012, M)
    k.hop("xanh_duong", (0.69, 0.03, 0.69), (0, -0.056, z), 0.01, M)

    def dan(mau, diem, lop):
        k.dun(mau, diem, 0.008, M @ DAT((0, -0.072 - 0.004 * lop, z)))
    dan("trang", [(-0.29, -0.25), (0.29, -0.25), (0, 0.27)], 0)
    for i in range(4):                               # vạch dưới chân
        x = -0.18 + i * 0.105
        dan("den", [(x, -0.235), (x + 0.055, -0.235), (x + 0.045, -0.19), (x + 0.002, -0.19)], 1)
    dan("den", [(0.0 + 0.032 * math.cos(2 * PI * i / 16), 0.135 + 0.032 * math.sin(2 * PI * i / 16)) for i in range(16)], 1)
    for net in ([(-0.03, 0.09), (0.028, 0.09), (0.035, -0.03), (-0.03, -0.03)],
                [(-0.03, -0.02), (0.005, -0.02), (-0.045, -0.1), (-0.075, -0.175), (-0.11, -0.165), (-0.075, -0.085)],
                [(0.0, -0.02), (0.035, -0.02), (0.062, -0.09), (0.085, -0.17), (0.05, -0.178), (0.025, -0.1)],
                [(-0.028, 0.088), (-0.03, 0.05), (-0.07, 0.01), (-0.09, -0.03), (-0.107, -0.018), (-0.088, 0.03)],
                [(0.026, 0.088), (0.03, 0.05), (0.062, 0.02), (0.098, 0.0), (0.09, -0.02), (0.045, 0.0), (0.02, 0.04)]):
        dan("den", net, 1)
    k.xong((2.65, 1.5, HE))


# ---------- Hàng rào và cổng ----------
RAO_Y = 2.5


def hang_rao():
    k = Khoi("hang_rao")
    for x1, x2, n in ((-4.85, VACH_X - 0.95, 4), (VACH_X + 0.95, 4.85, 2)):
        b = (x2 - x1) / n
        for i in range(n + 1):
            if (x1 < 0 and i == n) or (x1 > 0 and i == 0):
                continue                             # chỗ này là trụ cổng
            x = x1 + i * b
            k.hop("tuong", (0.2, 0.2, 1.0), (x, 0, 0.5), 0.012)
            k.hop("trang", (0.27, 0.27, 0.07), (x, 0, 1.03), 0.015)
        k.hop("tuong", (x2 - x1, 0.13, 0.32), ((x1 + x2) / 2, 0, 0.16), 0.01)
        k.hop("trang", (x2 - x1, 0.17, 0.04), ((x1 + x2) / 2, 0, 0.34), 0.01)
        for z in (0.45, 0.85):
            k.hop("xanh_son", (x2 - x1, 0.03, 0.035), ((x1 + x2) / 2, 0, z), 0)
        m = round((x2 - x1) / 0.13)
        for i in range(1, m):
            x = x1 + (x2 - x1) * i / m
            k.tien("xanh_son", [(0.014, 0.35), (0.014, 0.93), (0, 0.99)], (x, 0, 0), 6)
    k.xong((0, RAO_Y, HE))


def cong_truong():
    k = Khoi("cong_truong")
    for s in (-1, 1):
        x = s * 0.95
        k.hop("xam", (0.4, 0.4, 0.12), (x, 0, 0.06), 0.015)
        k.hop("ngoi", (0.3, 0.3, 1.55), (x, 0, 0.85), 0.012)
        for z in (0.45, 0.85, 1.25):
            k.hop("tuong", (0.315, 0.315, 0.025), (x, 0, z), 0.004)
        k.hop("trang", (0.4, 0.4, 0.09), (x, 0, 1.66), 0.02)
        k.hop("trang", (0.28, 0.28, 0.06), (x, 0, 1.73), 0.02)
        # Cánh cổng mở vào trong sân
        M = DAT((s * 0.8, 0.05, 0)) @ Matrix.Rotation(PI / 2 + s * 0.3, 4, "Z")
        for z in (0.12, 0.6, 1.12):
            k.hop("xanh_son", (0.66, 0.035, 0.045), (0.34, 0, z), 0.006, M)
        k.hop("xanh_son", (0.6, 0.015, 0.45), (0.34, 0, 0.36), 0.004, M)
        for i in range(8):
            k.tru("xanh_son", 0.013 if 0 < i < 7 else 0.024, 1.1 + 0.1 * math.sin(PI * i / 7), (0.02 + i * 0.092, 0, 0.08), 8, M)
    # Biển vòm trên cổng, để trống chữ cho web làm
    def vom(r1, r2, n=20):
        g = [math.radians(55 + 70 * i / n) for i in range(n + 1)]
        return ([(r1 * math.cos(a), r1 * math.sin(a) - 1.35) for a in g]
                + [(r2 * math.cos(a), r2 * math.sin(a) - 1.35) for a in reversed(g)])
    k.dun("vang", vom(1.62, 2.03), 0.07, DAT((0, 0, 1.78)))
    k.dun("xanh_son", vom(1.66, 1.99), 0.1, DAT((0, 0, 1.78)))
    k.xong((VACH_X, RAO_Y, HE))


# ---------- Trường ----------
def mai_ngoi(k, rong, cao, dai, vt, hang=8, M=None):
    """Mái hai dốc, nóc chạy theo Y. rong: nửa bề ngang tính cả phần chìa."""
    G = (M or Matrix()) @ DAT(vt)
    L = math.hypot(rong, cao)
    d, n = Vector((rong / L, -cao / L)), Vector((cao / L, rong / L))
    for s in (-1, 1):
        def p(t, h):
            q = d * t + n * h
            return (s * q.x, cao + q.y)
        for i in range(hang):
            a, b = L * i / hang, L * (i + 1) / hang
            k.dun("ngoi", [p(a, 0), p(b, 0), p(b, 0.055), p(a, 0.022)], dai, G)
        so = round(dai / 0.16)
        for j in range(so + 1):                      # sống ngói chạy theo chiều dốc
            y = -dai / 2 + 0.02 + (dai - 0.04) * j / so
            k.dun("ngoi", [p(0, 0.03), p(L, 0.03), p(L, 0.072), p(0, 0.05)], 0.035, G @ DAT((0, y, 0)))
    k.hop("ngoi", (0.12, dai + 0.04, 0.09), (0, 0, cao + 0.04), 0.03, G, 2)


def cua_so(k, x, y, z, w, h, cot=2, hang=2, M=None):
    k.hop("trang", (w + 0.09, 0.05, h + 0.09), (x, y, z), 0.008, M)
    k.hop("trang", (w + 0.16, 0.11, 0.035), (x, y - 0.02, z - h / 2 - 0.05), 0.006, M)
    for i in range(cot):
        for j in range(hang):
            k.hop("xanh_nhat", (w / cot - 0.025, 0.012, h / hang - 0.025),
                  (x + w * ((i + 0.5) / cot - 0.5), y - 0.026, z + h * ((j + 0.5) / hang - 0.5)), 0, M)


def cua_di(k, x, y, z, w, h):
    k.hop("trang", (w + 0.08, 0.05, h + 0.04), (x, y, z + h / 2 + 0.02), 0.008)
    for s in (-1, 1):
        k.hop("xanh_son", (w / 2 - 0.012, 0.03, h), (x + s * w / 4, y - 0.022, z + h / 2), 0.005)
        k.hop("xanh_nhat", (w / 2 - 0.07, 0.01, h * 0.36), (x + s * w / 4, y - 0.04, z + h * 0.72), 0)


def truong_hoc():
    k = Khoi("truong_hoc")
    T, R, SAU = 1.12, 2.75, 1.0                      # cao một tầng, nửa bề ngang, bề sâu
    k.hop("xam", (2 * R + 0.2, SAU + 0.75, 0.1), (0, 0.22, 0.05), 0.015)
    k.hop("tuong_vang", (2 * R, SAU, 2 * T), (0, SAU / 2, 0.1 + T), 0.01)
    for s in (-1, 1):
        xa, xb = s * 0.78, s * R
        tam, rong = (xa + xb) / 2, abs(xb - xa)
        for z in (T + 0.1, 2 * T + 0.1):             # sàn hành lang và ô văng
            k.hop("trang", (rong + 0.06, 0.42, 0.09), (tam, -0.18, z), 0.012)
        for i in range(4):                           # cột hành lang
            x = xa + (xb - xa) * i / 3
            for t in range(2):
                z = 0.1 + t * T
                k.hop("tuong", (0.1, 0.1, T - 0.08), (x, -0.32, z + T / 2), 0.01)
                k.hop("trang", (0.15, 0.15, 0.05), (x, -0.32, z + T - 0.09), 0.01)
        k.hop("trang", (rong, 0.07, 0.045), (tam, -0.32, T + 0.5), 0.01)
        so = round(rong / 0.1)
        for i in range(1, so):                       # con tiện lan can
            k.tien("trang", [(0.016, 0), (0.028, 0.08), (0.014, 0.16), (0.022, 0.33)],
                   (xa + (xb - xa) * i / so, -0.32, T + 0.145), 6)
        for i in range(3):
            x = xa + (xb - xa) * (i + 0.5) / 3
            for t in range(2):
                z = 0.1 + t * T + (0.045 if t else 0)
                if i == 1:
                    cua_di(k, x, -0.01, z, 0.4, 0.78)
                else:
                    cua_so(k, x, -0.01, z + 0.52, 0.36, 0.42)
    sau = DAT((0, SAU, 0)) @ Matrix.Rotation(PI, 4, "Z")
    for i in range(7):                               # cửa sổ mặt sau
        for t in range(2):
            cua_so(k, -2.25 + i * 0.75, -0.01, 0.1 + t * T + 0.56, 0.4, 0.46, M=sau)
    # Mái chính, nóc chạy theo X
    mai_ngoi(k, 0.88, 0.62, 2 * R + 0.35, (0, 0, 0), 7,
             DAT((0, 0.36, 2 * T + 0.13)) @ Matrix.Rotation(PI / 2, 4, "Z"))
    for s in (-1, 1):
        k.dun("tuong_vang", [(-0.62, 0), (0.62, 0), (0, 0.44)], 0.05,
              DAT((s * (R - 0.03), 0.36, 2 * T + 0.12)) @ Matrix.Rotation(PI / 2, 4, "Z"))
    # Khối giữa nhô ra, mặt hồi có đồng hồ
    c = 2 * T + 0.32
    k.dun("tuong_vang", [(-0.76, 0), (0.76, 0), (0.76, c), (0, c + 0.6), (-0.76, c)], 1.1, DAT((0, 0.08, 0.1)))
    mai_ngoi(k, 0.92, 0.72, 1.5, (0, 0.18, c + 0.0), 7)
    F = -0.475                                       # mặt trước khối giữa
    for x in (-0.76, 0.76):
        k.hop("trang", (0.09, 0.09, c), (x, F, 0.1 + c / 2), 0.012)
    k.hop("trang", (1.6, 0.08, 0.07), (0, F - 0.02, c + 0.06), 0.012)
    cua_so(k, 0, F, 1.72, 0.86, 0.62, 4, 3)
    ngang = DAT((0, F, c + 0.27)) @ Matrix.Rotation(PI / 2, 4, "X")
    k.tien("trang", [(0, 0), (0.17, 0), (0.17, 0.05), (0.145, 0.05), (0.145, 0.035), (0, 0.035)], canh=32, M=ngang)
    k.tien("xam", [(0.165, 0), (0.185, 0), (0.185, 0.055), (0.165, 0.055), (0.165, 0)], canh=32, M=ngang)
    for goc, dai, day in ((math.radians(60), 0.075, 0.02), (0, 0.115, 0.014)):
        k.hop("den", (day, 0.01, dai), (0, -0.045, dai / 2), 0, DAT((0, F, c + 0.27)) @ Matrix.Rotation(goc, 4, "Y"))
    for i in range(12):
        k.hop("den", (0.01, 0.008, 0.022), (0, -0.04, 0.125), 0,
              DAT((0, F, c + 0.27)) @ Matrix.Rotation(i * PI / 6, 4, "Y"))
    # Sảnh
    cua_di(k, 0, F, 0.12, 0.62, 0.86)
    for s in (-1, 1):
        k.tien("trang", [(0.085, 0), (0.085, 0.05), (0.055, 0.08), (0.05, 0.92), (0.08, 0.97), (0.08, 1.0), (0, 1.0)],
               (s * 0.52, F - 0.42, 0.1), 16)
    k.hop("trang", (1.26, 0.56, 0.08), (0, F - 0.24, 1.14), 0.012)
    k.dun("tuong", [(-0.56, 0), (0.56, 0), (0, 0.3)], 0.5, DAT((0, F - 0.22, 1.18)))
    mai_ngoi(k, 0.7, 0.37, 0.64, (0, F - 0.24, 1.17), 4)
    for i in range(3):
        k.hop("gach_he", (1.25 + 0.14 * (2 - i), 0.62 + 0.13 * (2 - i), 0.045), (0, F - 0.24, 0.022 + i * 0.04), 0.008)
    k.xong((VACH_X, 3.95, HE))


def nha_nho():
    k = Khoi("nha_bao_ve")
    k.hop("xam", (1.75, 1.3, 0.08), (0, 0, 0.04), 0.01)
    k.dun("tuong_vang", [(-0.5, 0), (0.5, 0), (0.5, 1.05), (0, 1.38), (-0.5, 1.05)], 1.5,
          DAT((0, 0, 0.08)) @ Matrix.Rotation(PI / 2, 4, "Z"))
    mai_ngoi(k, 0.72, 0.5, 1.75, (0, 0, 0), 6, DAT((0, 0, 0.98)) @ Matrix.Rotation(PI / 2, 4, "Z"))
    cua_di(k, 0.35, -0.51, 0.08, 0.38, 0.78)
    cua_so(k, -0.3, -0.51, 0.62, 0.5, 0.42)
    k.xong((-3.1, 4.1, HE))


def cot_co():
    k = Khoi("cot_co")
    k.tien("xam", [(0, 0), (0.3, 0), (0.3, 0.08), (0.2, 0.08), (0.2, 0.16), (0.1, 0.16), (0.1, 0.22), (0, 0.22)], canh=28)
    k.tru("kim_loai", 0.022, 2.75, (0, 0, 0.2), 12)
    k.tien("vang", [(0, 0), (0.04, 0.03), (0.04, 0.05), (0, 0.08)], (0, 0, 2.94), 12)
    # Cờ tỉ lệ 2:3, sao vàng năm cánh có đường tròn ngoại tiếp bằng 3/5 chiều cao cờ
    w, h = 0.78, 0.52
    M = DAT((0.03 + w / 2, 0, 2.62)) @ Matrix()
    k.hop("do", (w, 0.012, h), (0, 0, 0), 0, M)
    sao = []
    for i in range(10):
        r = h * 0.3 * (1 if i % 2 == 0 else 0.382)
        sao.append((r * math.sin(i * PI / 5), r * math.cos(i * PI / 5)))
    k.dun("vang", sao, 0.02, M)
    k.xong((2.75, 3.15, HE))


# ---------- Cây, bồn hoa ----------
def luoi_cay(rd):
    """Một cây: thân cong nhẹ, tán gồm nhiều cụm lá nhỏ."""
    k = Khoi("cay")
    k.tien("nau", [(0.13, 0), (0.085, 0.12), (0.065, 0.45), (0.06, 0.95), (0, 0.98)], canh=10)
    for g, z in ((0.4, 0.62), (2.5, 0.7), (4.4, 0.66)):
        M = DAT((0, 0, z)) @ Matrix.Rotation(g, 4, "Z") @ Matrix.Rotation(0.8, 4, "Y")
        k.tien("nau", [(0.04, 0), (0.022, 0.5), (0, 0.52)], canh=7, M=M)
    tan = [((0, 0, 1.32), 0.47), ((0.32, 0.06, 1.12), 0.32), ((-0.31, 0.05, 1.14), 0.33), ((0.02, -0.3, 1.1), 0.32),
           ((0.0, 0.3, 1.14), 0.32), ((0.05, 0, 1.68), 0.31)]
    la_cay(k, tan, rd, 150)
    return k


def la_cay(k, tan, rd, mat_do, co_la=0.1):
    for vt, r in tan:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * 0.93)
        k.them(bm, "la_dam", DAT(vt))
    for mau, le in (("la_dam", 0), ("la_sang", 1)):
        bm = bmesh.new()
        for vt, r in tan:
            n = int(mat_do * (r / 0.4) ** 2)
            for i in range(n):
                z = 1 - 2 * (i + 0.5) / n             # rải đều trên mặt cầu
                a = i * 2.39996 + rd.uniform(-0.15, 0.15)
                q = math.sqrt(1 - z * z)
                h = Vector((q * math.cos(a), q * math.sin(a), z))
                if (z + rd.uniform(-0.55, 0.55) > 0.05) != bool(le):
                    continue
                p = Vector(vt) + h * r * rd.uniform(0.94, 1.03)
                if any((p - Vector(v2)).length < r2 * 0.85 for v2, r2 in tan):
                    continue
                # Lá hình thoi gập nhẹ, chìa ra ngoài và rủ xuống
                xuoi = (h * 0.55 + Vector((rd.uniform(-.5, .5), rd.uniform(-.5, .5), -0.55))).normalized()
                ngang = xuoi.cross(h).normalized()
                s = co_la * rd.uniform(0.8, 1.25)
                v = [bm.verts.new(c) for c in (p - xuoi * s * 0.6, p + ngang * s * 0.55 + h * 0.012,
                                               p + xuoi * s, p - ngang * s * 0.55 + h * 0.012, p + h * s * 0.32)]
                for x, y in ((0, 1), (1, 2), (2, 3), (3, 0)):
                    bm.faces.new((v[x], v[y], v[4]))
        k.them(bm, mau)


def cay_va_hoa():
    rd = random.Random(7)
    mau = luoi_cay(rd).xong(muot=25)
    luoi = mau.data
    bpy.data.objects.remove(mau)
    cho = [(-3.9, 1.85, 1.05, 0), (-1.75, 1.85, 0.95, 1.9), (4.2, 1.85, 1.0, 3.7), (4.25, -3.85, 0.9, 1.1),
           (-4.3, 3.2, 1.0, 5.0), (-1.75, 3.15, 0.95, 2.8), (4.4, 3.1, 0.95, 4.3)]
    for i, (x, y, tl, goc) in enumerate(cho, 1):
        o = bpy.data.objects.new(f"cay_{i}", luoi)
        o.location = (x, y, HE)
        bpy.context.scene.collection.objects.link(o)
        # Cỡ và góc khác nhau nên mỗi cây cần lưới riêng để giữ scale 1, xoay 0
        o.data = luoi.copy()
        o.data.name = o.name
        o.data.transform(Matrix.Rotation(goc, 4, "Z") @ Matrix.Scale(tl, 4))
    bpy.data.meshes.remove(luoi)

    k = Khoi("bon_cay")                              # ô đất vuông quanh gốc cây trên vỉa hè
    for x, y, _, _ in cho[:4]:
        for dx, dy, a, b in ((0, 0.31, 0.7, 0.08), (0, -0.31, 0.7, 0.08), (0.31, 0, 0.08, 0.54), (-0.31, 0, 0.08, 0.54)):
            k.hop("gach_he", (a, b, 0.09), (x + dx, y + dy, 0.045), 0.012)
        k.hop("co", (0.54, 0.54, 0.05), (x, y, 0.025), 0.005)
    k.xong((0, 0, HE))

    b = Khoi("bon_hoa")
    for x, y, w, d in ((-0.95, 2.28, 1.0, 0.24), (3.35, 2.28, 0.95, 0.24), (-3.9, -4.05, 1.7, 0.95)):
        b.hop("ngoi", (w, d, 0.15), (x, y, 0.075), 0.015)
        b.hop("nau", (w - 0.09, d - 0.09, 0.02), (x, y, 0.15), 0)
        lon = d > 0.5
        so = 11 if lon else 6
        bui = []
        for i in range(so):
            r = rd.uniform(0.13, 0.19) if lon else rd.uniform(0.075, 0.1)
            bui.append(((x + rd.uniform(-1, 1) * (w / 2 - r), y + rd.uniform(-1, 1) * max(0, d / 2 - r - 0.02),
                         0.15 + r * 0.45), r))
        la_cay(b, bui, rd, 170 if lon else 260, 0.055)
        for i in range(30 if lon else 14):           # hoa năm cánh
            vt, r = rd.choice(bui)
            a, z = rd.uniform(0, 2 * PI), rd.uniform(0.45, 1)
            h = Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
            if (Vector(vt) + h * r).z < 0.17:
                continue
            M = DAT(Vector(vt) + h * r * 1.12) @ h.to_track_quat("Z", "Y").to_matrix().to_4x4()
            s = 0.045
            bm = bmesh.new()
            tam = bm.verts.new((0, 0, 0))
            vien = [bm.verts.new((s * (1 if j % 2 else 0.55) * math.cos(j * PI / 5),
                                  s * (1 if j % 2 else 0.55) * math.sin(j * PI / 5), 0.012)) for j in range(10)]
            for j in range(10):
                bm.faces.new((tam, vien[j], vien[(j + 1) % 10]))
            b.them(bm, rd.choice(("hong", "trang", "do")), M)
            b.tien("vang", [(0.014, 0), (0.012, 0.014), (0, 0.018)], canh=6, M=M)
    b.xong((0, 0, HE))


# ---------- Model tải về ----------
def model_tai_ve():
    with bpy.data.libraries.load(str(THU_MUC / "tai_ve.blend")) as (nguon, dich):
        dich.objects = [t for t in nguon.objects if t.startswith(("o_to", "ban_nho"))]
    for o in dich.objects:
        bpy.context.scene.collection.objects.link(o)
        for khe in o.material_slots:                 # dùng lại vật liệu chung, không nhân đôi
            goc = khe.material.name.split(".")[0]
            if goc.startswith("mau_") and goc in bpy.data.materials:
                khe.material = bpy.data.materials[goc]
    bpy.data.objects["o_to"].location = (-3.45, -1.9, 0)
    be = bpy.data.objects["ban_nho"]
    be.data.transform(Matrix.Rotation(PI, 4, "Z"))   # quay mặt về phía trường
    be.location = (VACH_X, -3.35, HE)


def dung():
    duong_va_he()
    den_giao_thong()
    den_di_bo()
    bien_bao()
    hang_rao()
    cong_truong()
    truong_hoc()
    nha_nho()
    cot_co()
    cay_va_hoa()
    model_tai_ve()


if __name__ == "__main__":
    dich = THU_MUC / "lop1.blend"
    if dich.exists() and "--ghi-de" not in sys.argv:
        sys.exit("Đã có lop1.blend. Thêm -- --ghi-de nếu chắc chắn muốn dựng lại từ đầu.")
    bpy.ops.wm.open_mainfile(filepath=str(THU_MUC.parent / "mau" / "mau.blend"))
    dung()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(dich), compress=True)
    print("Đã dựng:", dich)
