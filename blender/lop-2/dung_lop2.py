"""Dựng cảnh lớp 2: Xe cứu hỏa và xe cứu thương, theo ảnh trong anh-minh-hoa/lop-2/.

blender --background --factory-startup --python blender/lop-2/dung_lop2.py -- --ghi-de

Script dựng cả hình lẫn hoạt ảnh. Không chạy lại nếu đã chỉnh tay lop2.blend.

Trục riêng của mỗi xe: đầu xe hướng +X, gốc ở mặt đất, giữa khung gầm. Khung gầm là vật cha,
các khối khác là con, nên cho khung chạy thì cả xe chạy theo.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

THU_MUC = Path(__file__).resolve().parent
sys.path.insert(0, str(THU_MUC.parent / "lop-1"))
from dung_lop1 import DAT, PI, Khoi, cua_di, cua_so, la_cay, luoi_cay, mai_ngoi  # noqa: E402

sys.path.insert(0, str(THU_MUC))
from lua_khoi import hoi_nuoc, tam_am_khoi, tao_lua_khoi, tia_nuoc, vat_lieu_am_khoi  # noqa: E402

R_BANH, BANH_Y = 0.27, 0.47
BANH_X = {"cuu_hoa": (-0.8, 0.82), "cuu_thuong": (-0.8, 0.82)}
BAT_DAU = {"cuu_hoa": (-3.2, -2.1), "cuu_thuong": (-0.35, -3.65)}
# Đường chạy: thẳng tới x tâm cua, cua nửa vòng tròn, thẳng về đích, vừa đi vừa tấp vào lề.
# Góc xe văng ra ngoài tâm đường chạy khoảng 0,93 m lúc cua, đổi số thì kiểm tra lại va chạm
DUONG_CHAY = {"cuu_hoa": (2.0, 1.975, 1.7, 0), "cuu_thuong": (1.7, 1.95, -1.9, 0.35)}  # x tâm cua, bán kính, x đích, tấp lề
# Vị trí khối khi chưa ghép: lệch so với chỗ đã ghép
TACH = {
    "cuu_hoa": {"than": (0, 0, 0.8), "cabin": (0.32, 0, 0.8), "thang": (0, 0, 1.3), "mam_xoay": (0, 0, 1.3)},
    "cuu_thuong": {"than": (0, 0, 0.7), "cabin": (0.32, 0, 0.7), "cua_sau": (-0.45, 0, 0.7), "den": (0, 0, 1.3)},
}
TACH_BANH = 0.36


# ---------- Mảnh dùng chung cho hai xe ----------
def xoay_x(a):
    return Matrix.Rotation(a, 4, "X")


def nam_ngang(x, y, z, ben):
    """Ma trận đặt khối tròn có trục quay ra ngoài hông xe (ben = 1 là +Y)."""
    return DAT((x, y, z)) @ xoay_x(-ben * PI / 2)


def banh_xe(ten, mau_mam):
    k = Khoi(ten)
    M = xoay_x(PI / 2)
    k.tien("cao_su", [(0.15, -0.1), (0.235, -0.11), (0.262, -0.09), (0.262, 0.09), (0.235, 0.11), (0.15, 0.1), (0.15, -0.1)], canh=32, M=M)
    for i in range(20):                              # gai lốp
        for z in (-0.055, 0.055):
            k.hop("cao_su", (0.035, 0.085, 0.016), (0, z, 0.263), 0.004,
                  Matrix.Rotation(2 * PI * (i + (0.5 if z > 0 else 0)) / 20, 4, "Y"))
    for s in (-1, 1):
        k.tien(mau_mam, [(0.158, 0.07 * s), (0.15, 0.1 * s), (0.125, 0.1 * s), (0.11, 0.07 * s), (0.06, 0.075 * s),
                         (0.052, 0.11 * s), (0, 0.115 * s)], canh=28, M=M)
        for i in range(5):                           # ốc mâm, cho thấy bánh đang quay
            a = 2 * PI * i / 5
            k.tien("xam", [(0.014, 0.07 * s), (0.014, 0.09 * s), (0, 0.092 * s)],
                   (0.085 * math.cos(a), 0.085 * math.sin(a), 0), 8, M)
    return k


def nut_ghep(k, mau, x1, x2, z, nx, ny=4, rong=0.6):
    for i in range(nx):
        for j in range(ny):
            k.tien(mau, [(0.055, 0), (0.055, 0.035), (0.045, 0.045), (0, 0.045)],
                   (x1 + (x2 - x1) * (i + 0.5) / nx, rong * ((j + 0.5) / ny - 0.5), z), 14)


def hong_xe(k, mau, x1, x2, z1, z2, tam_banh, y=0.48, day=0.06):
    """Tấm hông hai bên, khoét hốc bánh."""
    r = 0.325
    hoc = [(tam_banh + r * math.cos(PI * i / 14), max(z1, R_BANH + r * math.sin(PI * i / 14))) for i in range(15)]
    for s in (-1, 1):
        k.dun(mau, [(x1, z1), (x1, z2), (x2, z2), (x2, z1)] + hoc, day, DAT((0, s * y, 0)))


def vom_banh(k, mau, x, y=0.505):
    """Viền nổi quanh hốc bánh."""
    for s in (-1, 1):
        n, r1, r2 = 14, 0.32, 0.365
        g = [PI * i / n for i in range(n + 1)]
        k.dun(mau, [(r1 * math.cos(a), r1 * math.sin(a)) for a in g] + [(r2 * math.cos(a), r2 * math.sin(a)) for a in reversed(g)],
              0.05, DAT((x, s * y, R_BANH)))


def dai_mau(k, mau, x1, x2, z1, z2, y=0.512):
    for s in (-1, 1):
        k.hop(mau, (x2 - x1, 0.012, z2 - z1), ((x1 + x2) / 2, s * y, (z1 + z2) / 2), 0)


def guong(k, mau, x, z):
    for s in (-1, 1):
        k.hop(mau, (0.03, 0.1, 0.025), (x, s * 0.55, z), 0.006)
        k.hop(mau, (0.06, 0.05, 0.17), (x, s * 0.605, z), 0.018, doan=2)


def den_quay(k, mau, x, y, z, r=0.055, cao=0.09):
    k.tien("xam", [(r + 0.015, 0), (r + 0.015, 0.02), (0, 0.02)], (x, y, z), 18)
    k.tien(mau, [(r, 0.02), (r, cao * 0.7), (r * 0.7, cao * 0.95), (0, cao)], (x, y, z), 18)


def chu_thap(k, mau, M, c=0.12, day=0.012):
    a, b = c, c / 3
    k.dun(mau, [(-b, -a), (b, -a), (b, -b), (a, -b), (a, b), (b, b), (b, a), (-b, a), (-b, b), (-a, b), (-a, -b), (-b, -b)], day, M)


def kinh_chan_gio(k, p1, p2, rong, day=0.02, mau="kinh"):
    """Tấm kính nghiêng giữa hai điểm (x, z), kèm viền."""
    a, b = Vector((p1[0], 0, p1[1])), Vector((p2[0], 0, p2[1]))
    d = b - a
    n = Vector((d.z, 0, -d.x)).normalized()
    M = Matrix.Translation((a + b) / 2) @ Matrix((d.normalized(), Vector((0, 1, 0)), n)).transposed().to_4x4()
    k.hop("den", (d.length, rong + 0.04, day), (0, 0, 0.0), 0.008, M)
    k.hop(mau, (d.length - 0.05, rong, day), (0, 0, 0.008), 0.004, M)


# ---------- Xe cứu hỏa ----------
def xe_cuu_hoa():
    x0, y0 = BAT_DAU["cuu_hoa"]
    vat = {}
    k = Khoi("cuu_hoa_khung")
    k.hop("do", (1.52, 0.7, 0.2), (-0.5, 0, 0.42), 0.02)
    k.hop("do", (0.9, 0.7, 0.24), (0.82, 0, 0.44), 0.02)
    k.hop("xam", (2.3, 0.4, 0.1), (0, 0, 0.29), 0.01)
    for x in BANH_X["cuu_hoa"]:                      # trục bánh
        k.tien("xam", [(0, -0.4), (0.04, -0.4), (0.04, 0.4), (0, 0.4)], canh=12, M=DAT((x, 0, R_BANH)) @ xoay_x(PI / 2))
    for s in (-1, 1):                                # bình nhiên liệu
        k.hop("xam_nhat", (0.42, 0.13, 0.2), (0.0, s * 0.4, 0.4), 0.04, doan=2)
    nut_ghep(k, "do", -1.2, 0.2, 0.52, 7)
    nut_ghep(k, "do", 0.42, 1.22, 0.56, 4)
    vat["khung"] = k

    k = Khoi("cuu_hoa_than")
    k.hop("do", (1.6, 1.02, 0.82), (-0.5, 0, 1.03), 0.03, doan=2)
    hong_xe(k, "do", -1.3, 0.3, 0.28, 0.66, -0.8)
    vom_banh(k, "xam_nhat", -0.8)
    dai_mau(k, "vang", -1.29, 0.29, 0.69, 0.78)
    k.hop("vang", (0.012, 0.98, 0.09), (-1.302, 0, 0.735), 0)
    k.hop("xam_nhat", (0.1, 1.04, 0.12), (-1.3, 0, 0.36), 0.02, doan=2)
    for s in (-1, 1):
        # Cửa cuốn khoang dụng cụ
        k.hop("xam", (0.44, 0.02, 0.62), (0.02, s * 0.512, 1.05), 0.008)
        for i in range(11):
            k.hop("xam_nhat", (0.39, 0.022, 0.042), (0.02, s * 0.518, 0.79 + i * 0.052), 0.008)
        k.hop("den", (0.12, 0.03, 0.025), (0.02, s * 0.53, 0.775), 0.006)
        # Cuộn vòi chữa cháy
        M = nam_ngang(-0.78, s * 0.51, 1.13, s)
        k.tien("xam", [(0, 0), (0.25, 0), (0.25, 0.015), (0, 0.015)], canh=32, M=M)
        for r in (0.07, 0.115, 0.16, 0.205):
            k.tien("cat", [(r + 0.021 * math.cos(a), 0.03 + 0.021 * math.sin(a)) for a in (2 * PI * i / 8 for i in range(9))], canh=28, M=M)
        k.tien("do", [(0.035, 0), (0.035, 0.055), (0, 0.06)], canh=14, M=M)
        k.tien("vang", [(0.022, 0), (0.03, 0.1), (0.045, 0.16), (0, 0.16)], canh=12,
               M=DAT((-0.6, s * 0.55, 1.25)) @ Matrix.Rotation(0.9, 4, "Y"))
        for i, m in enumerate(("vang", "xam_nhat")):   # đầu van
            k.tien(m, [(0.04, 0), (0.04, 0.035), (0.025, 0.05), (0, 0.05)], canh=14, M=nam_ngang(-0.4 + i * 0.12, s * 0.51, 0.87, s))
        # Tay vịn trên nóc
        for x in (-1.15, -0.5, 0.15):
            k.tru("xam_nhat", 0.018, 0.11, (x, s * 0.43, 1.43), 8)
        k.tien("xam_nhat", [(0, 0), (0.02, 0), (0.02, 1.36), (0, 1.36)], canh=8, M=DAT((-1.18, s * 0.43, 1.54)) @ Matrix.Rotation(PI / 2, 4, "Y"))
        k.hop("den_do_sang", (0.02, 0.1, 0.12), (-1.305, s * 0.4, 0.92), 0.006)
        den_quay(k, "den_vang_sang", -1.2, s * 0.33, 1.44, 0.04, 0.07)
    # Súng phun nước trên nóc, phía quay vào nhà cháy khi xe tới nơi
    k.tru("xam", 0.05, 0.1, (SUNG[0], SUNG[1], 1.46), 14)
    k.tien("vang", [(0, -0.07), (0.045, -0.07), (0.04, 0.05), (0.028, 0.16), (0.036, 0.2), (0, 0.2)], canh=14,
           M=DAT((SUNG[0], SUNG[1], SUNG[2])) @ xoay_x(PI / 2 - 0.25))
    vat["than"] = k

    k = Khoi("cuu_hoa_cabin")
    k.dun("do", [(0.36, 0.6), (1.32, 0.6), (1.32, 0.93), (1.18, 1.38), (0.36, 1.38)], 1.0)
    k.hop("do", (0.8, 1.02, 0.05), (0.76, 0, 1.39), 0.02, doan=2)
    hong_xe(k, "do", 0.36, 1.32, 0.3, 0.66, 0.82)
    vom_banh(k, "xam_nhat", 0.82)
    kinh_chan_gio(k, (1.322, 0.95), (1.192, 1.35), 0.84)
    for s in (-1, 1):
        k.dun("den", [(0.52, 0.93), (1.22, 0.93), (1.11, 1.32), (0.52, 1.32)], 0.012, DAT((0, s * 0.503, 0)))
        k.dun("kinh", [(0.55, 0.96), (1.17, 0.96), (1.08, 1.29), (0.55, 1.29)], 0.012, DAT((0, s * 0.508, 0)))
        k.hop("do", (0.035, 0.014, 0.36), (0.93, s * 0.512, 1.12), 0)
        k.hop("xam_nhat", (0.11, 0.025, 0.025), (0.56, s * 0.52, 0.86), 0.006)
        k.hop("xam_nhat", (0.03, 0.2, 0.13), (1.325, s * 0.36, 0.7), 0.01)
        k.hop("phat_sang", (0.03, 0.15, 0.09), (1.337, s * 0.36, 0.7), 0.012)
        k.hop("cam", (0.025, 0.06, 0.05), (1.335, s * 0.45, 0.83), 0.008)
    dai_mau(k, "vang", 0.365, 1.315, 0.69, 0.78, 0.506)
    k.hop("xam", (0.03, 0.44, 0.17), (1.325, 0, 0.72), 0.01)
    for i in range(4):
        k.hop("xam_nhat", (0.02, 0.4, 0.018), (1.342, 0, 0.66 + i * 0.04), 0.004)
    k.hop("vang", (0.014, 0.5, 0.05), (1.325, 0, 0.87), 0)
    k.hop("xam_nhat", (0.12, 1.06, 0.15), (1.33, 0, 0.45), 0.03, doan=2)
    guong(k, "xam", 1.2, 1.12)
    k.hop("xam", (0.17, 0.72, 0.03), (0.85, 0, 1.425), 0.008)
    k.hop("xam_nhat", (0.13, 0.22, 0.07), (0.85, 0, 1.47), 0.015)
    for y, m in ((-0.23, "den_do_sang"), (0.23, "den_xanh_duong")):
        k.hop(m, (0.14, 0.22, 0.09), (0.85, y, 1.48), 0.035, doan=3)
    vat["cabin"] = k

    # Mâm xoay và hai má đỡ thang. Gốc ở tâm mâm, thẳng dưới bản lề, để mâm và thang xoay ngang cùng một trục
    k = Khoi("mam_xoay")
    k.tien("xam", [(0.27, 0), (0.27, 0.05), (0.22, 0.06), (0, 0.06)], (0, 0, 0), 32)
    for s in (-1, 1):
        k.dun("vang", [(-0.15, 0.05), (0.15, 0.05), (0.07, 0.29), (-0.07, 0.29)], 0.05, DAT((0, s * 0.225, 0)))
        k.tien("xam_nhat", [(0.045, 0), (0.045, 0.02), (0, 0.025)], canh=16, M=nam_ngang(0, s * 0.25, 0.23, s))
    vat["mam_xoay"] = k

    # Thang: gốc ở bản lề, nằm dọc theo +X
    k = Khoi("thang")
    def doan_thang(x1, x2, rong, z, cao, n, r=0.018):
        for s in (-1, 1):
            y = s * rong / 2
            for h in (0, cao):
                k.hop("vang", (x2 - x1, r * 2, r * 2), ((x1 + x2) / 2, y, z + h), 0.006)
            b = (x2 - x1) / n
            for i in range(n):                       # giằng chéo
                a, c = Vector((x1 + i * b, y, z)), Vector((x1 + (i + 1) * b, y, z + cao))
                if i % 2:
                    a.z, c.z = c.z, a.z
                d = c - a
                k.hop("vang", (d.length, r * 1.3, r * 1.3), (0, 0, 0), 0, Matrix.Translation((a + c) / 2) @ d.to_track_quat("X", "Z").to_matrix().to_4x4())
        for i in range(n * 2):                       # bậc thang
            k.hop("vang", (0.022, rong, 0.022), (x1 + (x2 - x1) * (i + 0.5) / (n * 2), 0, z), 0)
    doan_thang(-0.12, 1.55, 0.36, -0.03, 0.15, 9)
    doan_thang(0.5, 2.15, 0.27, 0.0, 0.11, 9, 0.015)
    k.tien("xam_nhat", [(0, -0.24), (0.03, -0.24), (0.03, 0.24), (0, 0.24)], canh=14, M=xoay_x(PI / 2))
    k.hop("xam", (0.06, 0.3, 0.1), (2.17, 0, 0.05), 0.012)
    vat["thang"] = k
    return lap_xe("cuu_hoa", vat, (x0, y0), {"thang": (-0.95, 0, 1.66), "mam_xoay": (-0.95, 0, 1.43)}, "xam_nhat")


# ---------- Xe cứu thương ----------
def xe_cuu_thuong():
    vat = {}
    k = Khoi("cuu_thuong_khung")
    k.hop("xam_nhat", (2.5, 0.7, 0.14), (0, 0, 0.39), 0.02)
    k.hop("xam", (2.3, 0.4, 0.1), (0, 0, 0.29), 0.01)
    for x in BANH_X["cuu_thuong"]:
        k.tien("xam", [(0, -0.4), (0.04, -0.4), (0.04, 0.4), (0, 0.4)], canh=12, M=DAT((x, 0, R_BANH)) @ xoay_x(PI / 2))
    for s in (-1, 1):
        k.hop("xanh_duong", (0.86, 0.1, 0.12), (0.0, s * 0.39, 0.38), 0.02)
    k.hop("xanh_duong", (0.09, 0.92, 0.15), (-1.27, 0, 0.38), 0.025, doan=2)
    nut_ghep(k, "xam_nhat", -1.2, 1.2, 0.46, 11)
    vat["khung"] = k

    k = Khoi("cuu_thuong_than")
    H1, H2 = 0.56, 1.4
    for s in (-1, 1):                                # thùng rỗng, thấy được bên trong khi chưa đậy nóc
        k.hop("trang", (1.62, 0.05, H2 - H1), (-0.47, s * 0.485, (H1 + H2) / 2), 0.012)
    k.hop("trang", (0.05, 0.98, H2 - H1), (0.315, 0, (H1 + H2) / 2), 0.012)
    k.hop("xam", (1.6, 0.94, 0.04), (-0.47, 0, H1 + 0.02), 0)
    for s in (-1, 1):
        k.hop("trang", (0.05, 0.1, H2 - H1), (-1.255, s * 0.44, (H1 + H2) / 2), 0.01)
    k.hop("trang", (0.05, 0.98, 0.08), (-1.255, 0, H2 - 0.04), 0.01)
    # Cáng và tủ thuốc
    k.hop("xam_nhat", (1.0, 0.34, 0.05), (-0.6, -0.12, 0.76), 0.01)
    k.hop("xanh_nhat", (0.98, 0.32, 0.07), (-0.6, -0.12, 0.82), 0.025, doan=2)
    k.hop("trang", (0.2, 0.26, 0.06), (-0.2, -0.12, 0.88), 0.025, doan=2)
    for x in (-1.0, -0.2):
        k.hop("xam", (0.03, 0.28, 0.16), (x, -0.12, 0.67), 0)
    k.hop("xanh_son", (0.7, 0.16, 0.45), (-0.4, 0.37, 0.82), 0.012)
    hong_xe(k, "trang", -1.28, 0.34, 0.3, 0.62, -0.8)
    vom_banh(k, "xam_nhat", -0.8)
    dai_mau(k, "do", -1.275, 0.335, 0.74, 0.84)
    dai_mau(k, "xanh_duong", -0.45, 0.335, 0.3, 0.36)
    for s in (-1, 1):
        k.hop("xam_nhat", (0.44, 0.02, 0.32), (0.0, s * 0.51, 1.12), 0.012)
        k.hop("xanh_nhat", (0.38, 0.024, 0.26), (0.0, s * 0.513, 1.12), 0.01)
        chu_thap(k, "xanh_duong", DAT((-0.62, s * 0.514, 1.12)), 0.15)
    vat["than"] = k

    k = Khoi("cuu_thuong_cua_sau")                   # gốc ở giữa mặt sau thùng
    for s in (-1, 1):
        k.hop("trang", (0.04, 0.385, 0.72), (0, s * 0.196, 0), 0.012)
        k.hop("xam_nhat", (0.03, 0.27, 0.26), (-0.012, s * 0.196, 0.15), 0.008)
        k.hop("xanh_nhat", (0.03, 0.22, 0.21), (-0.016, s * 0.196, 0.15), 0.006)
        k.hop("do", (0.03, 0.38, 0.09), (-0.008, s * 0.196, -0.16), 0)
        k.hop("den", (0.03, 0.03, 0.12), (-0.022, s * 0.04, -0.02), 0.006)
        k.hop("den_do_sang", (0.03, 0.09, 0.06), (-0.014, s * 0.32, -0.29), 0.008)
    vat["cua_sau"] = k

    k = Khoi("cuu_thuong_cabin")
    k.dun("trang", [(0.38, 0.56), (1.32, 0.56), (1.32, 0.8), (1.14, 0.9), (0.86, 1.33), (0.38, 1.33)], 0.99)
    k.hop("trang", (0.48, 1.0, 0.05), (0.62, 0, 1.335), 0.02, doan=2)
    hong_xe(k, "trang", 0.38, 1.32, 0.3, 0.62, 0.82)
    vom_banh(k, "xam_nhat", 0.82)
    kinh_chan_gio(k, (1.135, 0.93), (0.885, 1.31), 0.82)
    for s in (-1, 1):
        k.dun("den", [(0.47, 0.89), (1.08, 0.89), (0.82, 1.28), (0.47, 1.28)], 0.012, DAT((0, s * 0.497, 0)))
        k.dun("xanh_nhat", [(0.5, 0.92), (1.02, 0.92), (0.8, 1.25), (0.5, 1.25)], 0.012, DAT((0, s * 0.503, 0)))
        k.hop("xam", (0.11, 0.025, 0.025), (0.52, s * 0.512, 0.81), 0.006)
        k.hop("phat_sang", (0.05, 0.19, 0.12), (1.31, s * 0.36, 0.7), 0.02, doan=2)
        k.hop("cam", (0.04, 0.05, 0.1), (1.312, s * 0.475, 0.7), 0.01)
    dai_mau(k, "do", 0.385, 1.3, 0.66, 0.74, 0.498)
    k.hop("den", (0.03, 0.42, 0.12), (1.318, 0, 0.69), 0.01)
    for i in range(3):
        k.hop("xam_nhat", (0.02, 0.38, 0.016), (1.333, 0, 0.655 + i * 0.035), 0.004)
    chu_thap(k, "xanh_duong", DAT((1.232, 0, 0.852)) @ Matrix(((0, 0.486, 0.874), (1, 0, 0), (0, 0.874, -0.486))).to_4x4(), 0.075)
    k.hop("xanh_duong", (0.12, 1.04, 0.17), (1.32, 0, 0.46), 0.03, doan=2)
    k.hop("trang", (0.02, 0.28, 0.08), (1.384, 0, 0.46), 0.006)
    guong(k, "xanh_duong", 1.05, 0.98)
    vat["cabin"] = k

    k = Khoi("cuu_thuong_den")                       # nóc xe kèm dãy đèn, gốc ở giữa đáy nóc
    k.hop("trang", (1.66, 1.02, 0.08), (0, 0, 0.04), 0.025, doan=2)
    k.hop("xam_nhat", (0.18, 0.2, 0.09), (0.62, 0, 0.12), 0.015)
    for s, m in ((-1, "den_do_sang"), (1, "den_xanh_duong")):
        k.hop(m, (0.19, 0.26, 0.11), (0.62, s * 0.235, 0.13), 0.04, doan=3)
        den_quay(k, m, -0.7, s * 0.38, 0.08, 0.045, 0.08)
    vat["den"] = k
    return lap_xe("cuu_thuong", vat, BAT_DAU["cuu_thuong"], {"cua_sau": (-1.265, 0, 0.94), "den": (-0.47, 0, 1.4)}, "xam_nhat")


def lap_xe(xe, vat, vi_tri, goc_khoi, mau_mam):
    """Trả về {tên khối: (vật thể, vị trí đã ghép, vị trí lúc tách rời)}."""
    khung = vat["khung"].xong((*vi_tri, 0))
    kq = {"khung": (khung, khung.location.copy(), khung.location.copy())}
    for ten, k in vat.items():
        if ten == "khung":
            continue
        goc = Vector(goc_khoi.get(ten, (0, 0, 0)))
        if ten in ("than", "cabin"):                 # gốc ở giữa đáy khối
            goc = Vector((-0.5 if ten == "than" else 0.84, 0, 0.6))
            bmesh.ops.translate(k.bm, vec=-goc, verts=k.bm.verts)
        o = k.xong(goc)
        o.parent = khung
        kq[ten] = (o, goc, goc + Vector(TACH[xe][ten]))
    # Bánh 1, 2 phía trước; 3, 4 phía sau; số lẻ bên trái xe
    luoi = None
    for i, (x, s) in enumerate(((1, 1), (1, -1), (0, 1), (0, -1)), 1):
        goc = Vector((BANH_X[xe][x], s * BANH_Y, R_BANH))
        if luoi is None:
            o = banh_xe(f"{xe}_banh_{i}", mau_mam).xong(goc)
            luoi = o.data
        else:
            o = bpy.data.objects.new(f"{xe}_banh_{i}", luoi)
            o.location = goc
            bpy.context.scene.collection.objects.link(o)
        o.parent = khung
        kq[f"banh_{i}"] = (o, goc, goc + Vector((0, s * TACH_BANH, 0)))
    return kq


SUNG = (-1.02, -0.36, 1.56)             # súng phun trên nóc xe, theo toạ độ riêng của xe


# ---------- Mặt đất ----------
DUONG = (-1.0, 1.3)


def mat_dat():
    k = Khoi("mat_dat")
    k.hop("dat", (10, 9.7, 0.25), (0, 0.15, -0.225), 0.02)
    k.hop("nhua_duong", (10, DUONG[1] - DUONG[0], 0.1), (0, sum(DUONG) / 2, -0.05), 0)
    k.hop("cat", (10, DUONG[0] + 4.7, 0.1), (0, (DUONG[0] - 4.7) / 2, -0.05), 0)
    k.hop("co", (10, 5 - DUONG[1], 0.1), (0, (5 + DUONG[1]) / 2, -0.05), 0)
    for i in range(12):
        k.hop("trang", (0.5, 0.07, 0.008), (-4.6 + i * 0.84, sum(DUONG) / 2, 0.004), 0)
    k.hop("trang", (10, 0.05, 0.008), (0, DUONG[1] - 0.08, 0.004), 0)
    k.hop("trang", (5.6, 0.05, 0.008), (-2.2, DUONG[0] + 0.1, 0.004), 0)
    # Sân đỗ trước nhà cháy, ngang mặt đường
    k.hop("gach_he", (4.4, 1.6, 0.1), (2.7, 2.085, -0.042), 0)
    for i in range(9):
        k.hop("xam", (0.012, 1.57, 0.003), (0.5 + i * 0.55, 2.085, 0.0095), 0)
    k.hop("xam", (4.4, 0.012, 0.003), (2.7, 2.085, 0.0095), 0)
    # Vỉa hè trước bệnh viện và đoạn bó vỉa bên sân ghép xe
    for y1, y2, x1, x2 in ((DUONG[1], 2.15, -5, 0.48), (DUONG[0] - 0.13, DUONG[0], -5, 0.5)):
        k.hop("xam", (x2 - x1, y2 - y1, 0.08), ((x1 + x2) / 2, (y1 + y2) / 2, 0.04), 0)
        n = round((x2 - x1) / 0.5)
        m = max(1, round((y2 - y1) / 0.43))
        for i in range(n):
            for j in range(m):
                k.hop("gach_he", ((x2 - x1) / n - 0.014, (y2 - y1) / m - 0.014, 0.03),
                      (x1 + (x2 - x1) * (i + 0.5) / n, y1 + (y2 - y1) * (j + 0.5) / m, 0.085), 0.006)
    k.xong()


# ---------- Bệnh viện ----------
def benh_vien():
    k = Khoi("benh_vien")

    def khoi_nha(x1, x2, y1, y2, cao):
        k.hop("trang", (x2 - x1, y2 - y1, cao), ((x1 + x2) / 2, (y1 + y2) / 2, cao / 2), 0.012)
        k.hop("xam_nhat", (x2 - x1 + 0.06, y2 - y1 + 0.06, 0.14), ((x1 + x2) / 2, (y1 + y2) / 2, 0.07), 0.01)
        for a, b, c, d in ((x1 - 0.05, x2 + 0.05, y1 - 0.05, y1 + 0.08), (x1 - 0.05, x2 + 0.05, y2 - 0.08, y2 + 0.05),
                           (x1 - 0.05, x1 + 0.08, y1 + 0.08, y2 - 0.08), (x2 - 0.08, x2 + 0.05, y1 + 0.08, y2 - 0.08)):
            k.hop("xanh_son", (b - a, d - c, 0.24), ((a + b) / 2, (c + d) / 2, cao + 0.05), 0.012)

    khoi_nha(-2.05, 2.05, 0.35, 2.1, 2.0)
    khoi_nha(-0.85, 0.85, 0.0, 1.9, 2.65)
    ben_phai = DAT((2.05, 0, 0)) @ Matrix.Rotation(PI / 2, 4, "Z")
    ben_trai = DAT((-2.05, 0, 0)) @ Matrix.Rotation(-PI / 2, 4, "Z")
    sau = DAT((0, 2.1, 0)) @ Matrix.Rotation(PI, 4, "Z")
    for z in (0.62, 1.42):
        for x in (-1.72, -1.18, 1.18, 1.72):
            cua_so(k, x, 0.34, z, 0.34, 0.46)
        for y in (0.85, 1.5):
            cua_so(k, y, -0.01, z, 0.4, 0.46, M=ben_phai)
            cua_so(k, -y, -0.01, z, 0.4, 0.46, M=ben_trai)
        for i in range(5):
            cua_so(k, -1.6 + i * 0.8, -0.01, z, 0.42, 0.46, M=sau)
    cua_so(k, 0, -0.01, 1.62, 1.2, 0.72, 5, 3)
    # Biển tròn chữ thập xanh
    M = DAT((0, -0.01, 2.62)) @ xoay_x(PI / 2)
    k.tien("xanh_son", [(0.36, 0), (0.36, 0.05), (0.33, 0.06), (0, 0.06)], canh=36, M=M)
    k.tien("trang", [(0.31, 0.05), (0.31, 0.075), (0, 0.075)], canh=36, M=M)
    chu_thap(k, "xanh_duong", DAT((0, -0.09, 2.62)), 0.2, 0.03)
    # Sảnh: mái che, cột, cửa kính, bậc thềm. Biển tên để trống chữ cho web làm
    for i in range(2):
        k.hop("gach_he", (1.7 - i * 0.16, 0.62 - i * 0.12, 0.05), (0, -0.3 + i * 0.06, 0.025 + i * 0.05), 0.01)
    k.hop("trang", (1.7, 0.66, 0.1), (0, -0.33, 1.06), 0.02)
    k.hop("xanh_son", (1.74, 0.05, 0.24), (0, -0.67, 1.1), 0.015)
    k.hop("trang", (1.5, 0.02, 0.17), (0, -0.7, 1.1), 0.006)
    for s in (-1, 1):
        k.tien("trang", [(0.055, 0), (0.045, 0.05), (0.045, 1.0), (0, 1.0)], (s * 0.72, -0.56, 0.02), 14)
        k.hop("xanh_nhat", (0.36, 0.03, 0.78), (s * 0.19, -0.02, 0.5), 0.006)
        k.hop("xam_nhat", (0.02, 0.05, 0.2), (s * 0.05, -0.05, 0.5), 0.005)
        k.hop("xanh_nhat", (0.26, 0.02, 0.6), (s * 0.6, -0.01, 0.55), 0.006)
    k.hop("xam", (0.84, 0.03, 0.88), (0, -0.005, 0.54), 0.006)
    k.xong((-2.2, 2.75, 0))


# ---------- Nhà cháy ----------
NHA = (2.75, 3.2)
LO_MAI = (0.36, 0.5, 1.83)            # tâm lỗ cháy trên mái, theo toạ độ riêng của nhà


def nha_chay():
    k = Khoi("nha_chay")
    k.hop("xam", (2.1, 1.75, 0.12), (0, 0.8, 0.06), 0.015)
    k.dun("tuong", [(-0.95, 0), (0.95, 0), (0.95, 1.1), (0, 1.93), (-0.95, 1.1)], 1.5, DAT((0, 0.8, 0.12)))
    mai_ngoi(k, 1.2, 1.06, 1.9, (0, 0.8, 1.02), 9)
    for s in (-1, 1):                                # gạch ốp góc tường
        for i in range(6):
            w = 0.2 if i % 2 else 0.13
            k.hop("ngoi", (w, 0.03, 0.13), (s * (0.955 - w / 2), 0.045, 0.24 + i * 0.18), 0.008)
    k.hop("ngoi", (0.28, 0.28, 0.85), (0.55, 1.15, 1.95), 0.012)
    k.hop("xam", (0.36, 0.36, 0.07), (0.55, 1.15, 2.4), 0.012)
    k.hop("nau", (0.52, 0.06, 0.96), (-0.38, 0.03, 0.6), 0.012)
    k.hop("go", (0.42, 0.06, 0.88), (-0.38, 0.0, 0.56), 0.01)
    for x in (-0.48, -0.38, -0.28):
        k.hop("nau", (0.012, 0.01, 0.84), (x, -0.032, 0.56), 0)
    k.tien("kim_loai", [(0.022, 0), (0.022, 0.03), (0, 0.035)], canh=12, M=DAT((-0.23, -0.03, 0.55)) @ xoay_x(PI / 2))
    mai_ngoi(k, 0.42, 0.24, 0.42, (-0.38, -0.14, 1.12), 3)
    k.hop("gach_he", (0.72, 0.3, 0.08), (-0.38, -0.15, 0.04), 0.012)
    k.hop("nau", (0.66, 0.06, 0.56), (0.42, 0.03, 0.78), 0.01)
    cua_so(k, 0.42, 0.0, 0.78, 0.54, 0.44)
    M = DAT((0, 0.045, 1.6)) @ xoay_x(PI / 2)
    k.tien("nau", [(0.23, 0), (0.23, 0.05), (0.18, 0.05), (0.18, 0.0)], canh=28, M=M)
    k.tien("xanh_nhat", [(0.18, 0.02), (0, 0.02)], canh=28, M=M)
    hong = DAT((0.95, 0.8, 0)) @ Matrix.Rotation(PI / 2, 4, "Z")
    cua_so(k, 0, -0.01, 0.78, 0.6, 0.44, M=hong)
    cua_so(k, 0, -0.01, 0.78, 0.6, 0.44, M=DAT((-0.95, 0.8, 0)) @ Matrix.Rotation(-PI / 2, 4, "Z"))
    cua_so(k, 0, -0.01, 0.85, 0.7, 0.5, M=DAT((0, 1.55, 0)) @ Matrix.Rotation(PI, 4, "Z"))
    # Lỗ cháy trên mái phải: mảng than viền nham nhở, nằm theo độ dốc mái
    rd = random.Random(5)
    doc = math.atan2(1.06, 1.2)
    for mau, to, nhac in (("nau", 1.22, -0.018), ("den", 1.0, -0.01)):
        M = DAT(LO_MAI) @ Matrix.Rotation(doc, 4, "Y") @ DAT((0, 0, nhac)) @ xoay_x(PI / 2)
        k.dun(mau, [(r * to * math.cos(a), r * to * 1.15 * math.sin(a)) for r, a in
                    ((rd.uniform(0.17, 0.27), 2 * PI * i / 30) for i in range(30))], 0.03, M)
    o = k.xong((*NHA, 0))
    tam_am_khoi(vat_lieu_am_khoi(), o, [(0.42, 0.044, 0.98, 0.74, 0.72), (0.0, 0.043, 1.68, 0.5, 0.36)])

    # Lửa, khói là một vật riêng để thu nhỏ khi dập xong
    tron = [(0.181 * math.cos(2 * PI * i / 24), 0.02, 1.6 + 0.181 * math.sin(2 * PI * i / 24)) for i in range(24)]
    chu_nhat = [(0.16, -0.036, 0.57), (0.68, -0.036, 0.57), (0.68, -0.036, 0.99), (0.16, -0.036, 0.99)]
    x, y, z = LO_MAI
    return tao_lua_khoi((*NHA, 0), {
        "lua_cua_so": ((0.42, -0.07, 0.56), [((0.42, -0.07, 0.56), 0.5, 0.62, 8, 0.5, 0.015)], chu_nhat),
        "lua_cua_tron": ((0.0, -0.03, 1.44), [((0.0, -0.03, 1.44), 0.3, 0.42, 6, 0.5, 0.01)], tron),
        "lua_mai": ((x, y, z - 0.06), [((x, y - 0.1, z - 0.06), 0.4, 0.5, 7, 0.9, 0.06),
                                       ((x, y + 0.1, z - 0.06), 0.36, 0.42, 6, 0.9, 0.06)], None),
    }, (x - 0.02, y + 0.02, z + 0.12))


# ---------- Người ----------
def lay_dau():
    """Lấy phần đầu của bạn nhỏ lớp 1 (nguồn: docs/NGUON_TAI_NGUYEN.md), giảm số mặt."""
    with bpy.data.libraries.load(str(THU_MUC.parent / "lop-1" / "tai_ve.blend")) as (_, dich):
        dich.objects = ["ban_nho"]
    be = dich.objects[0]
    bm = bmesh.new()
    bm.from_mesh(be.data)
    anh = next(n for n in be.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE").image
    (w, h), px, uv = anh.size, anh.pixels[:], bm.loops.layers.uv.active

    def ao_do(f):                                    # cổ áo đỏ của mô hình gốc, nhận theo màu trong ảnh vân
        z = f.calc_center_median().z
        if z > 0.86:
            return False
        u = sum((lp[uv].uv for lp in f.loops), Vector((0, 0))) / len(f.loops)
        i = (int(u.y % 1 * h) % h * w + int(u.x % 1 * w) % w) * 4
        return px[i + 1] < 0.45 * px[i]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != 0 or f.calc_center_median().z < 0.77 or ao_do(f)], context="FACES")
    me = bpy.data.meshes.new("dau")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(be.data.materials[0])
    bpy.data.objects.remove(be)
    o = bpy.data.objects.new("dau", me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("Giam", "DECIMATE")
    m.ratio = 0.45
    bpy.context.view_layer.update()
    gon = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    return gon


def nguoi(ten, dau, nghe, vt, quay):
    """Người mặc đồng phục, mặt hướng -Y, tay trái (+X) giơ lên vẫy."""
    hoa = nghe == "cuu_hoa"
    ao, quan, giay, tay = ("do", "do", "den", "den") if hoa else ("trang", "xanh_son", "den", "da_nguoi")
    k = Khoi(ten)
    det = Matrix.Diagonal((1, 0.78, 1, 1))
    for s in (-1, 1):
        k.tien(quan, [(0.088, 0.08), (0.085, 0.25), (0.095, 0.42), (0, 0.42)], (s * 0.088, 0, 0), 18)
        k.hop(giay, (0.135, 0.22, 0.1), (s * 0.09, -0.03, 0.05), 0.04, doan=3)
        if hoa:
            for m, z in (("vang", 0.17), ("xam_nhat", 0.195)):
                k.tien(m, [(0.092, 0), (0.092, 0.025)], (s * 0.088, 0, z), 18)
    if hoa:
        k.tien(ao, [(0, 0.36), (0.185, 0.36), (0.18, 0.5), (0.168, 0.64), (0.14, 0.73), (0.07, 0.79), (0, 0.79)], canh=28, M=det)
        k.tien("den", [(0.187, 0.47), (0.189, 0.515)], canh=28, M=det)
        k.hop("vang", (0.06, 0.02, 0.05), (0, -0.148, 0.492), 0.006)
        for m, z in (("vang", 0.395), ("xam_nhat", 0.42), ("vang", 0.6), ("xam_nhat", 0.625)):
            k.tien(m, [(0.19 if z < 0.5 else 0.18, z), (0.187 if z < 0.5 else 0.176, z + 0.025)], canh=28, M=det)
    else:
        k.tien(ao, [(0, 0.27), (0.195, 0.27), (0.18, 0.45), (0.165, 0.64), (0.14, 0.73), (0.07, 0.79), (0, 0.79)], canh=28, M=det)
        k.hop("xam_nhat", (0.008, 0.01, 0.42), (0, -0.142, 0.48), 0)
        k.dun("xanh_son", [(-0.045, 0.79), (0.045, 0.79), (0, 0.66)], 0.03, DAT((0, -0.112, 0)))
        for z in (0.36, 0.45, 0.54):
            k.tien("xam", [(0.009, 0), (0.009, 0.008), (0, 0.01)], canh=8, M=DAT((0.02, -0.143, z)) @ xoay_x(PI / 2))
        chu_thap(k, "xanh_duong", DAT((0.085, -0.127, 0.62)), 0.026, 0.012)

    k.tien(ao, [(0.062, 0.765), (0.092, 0.765), (0.088, 0.815), (0.07, 0.82), (0.062, 0.79)], canh=28)   # cổ áo

    def ong(mau, a, b, r1, r2):
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        k.tien(mau, [(0, -r1 * 0.7), (r1 * 0.7, -r1 * 0.5), (r1, 0), (r2, L), (r2 * 0.7, L + r2 * 0.5), (0, L + r2 * 0.7)], canh=16,
               M=Matrix.Translation(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4())
    # Một tay giơ vẫy, một tay buông
    for vai, khuyu, co in (((0.14, 0, 0.69), (0.27, -0.03, 0.62), (0.36, -0.07, 0.8)),
                           ((-0.14, 0, 0.69), (-0.22, -0.01, 0.55), (-0.23, -0.08, 0.42))):
        ong(ao, vai, khuyu, 0.056, 0.05)
        ong(ao, khuyu, co, 0.05, 0.048)
        co, khuyu = Vector(co), Vector(khuyu)
        d = (co - khuyu).normalized()
        if hoa:
            ong("vang", co - d * 0.035, co - d * 0.005, 0.052, 0.052)
        ong(tay, co + d * 0.03, co + d * 0.07, 0.04, 0.042)
        for i in range(4):                           # ngón tay
            n = d.cross(Vector((0, 1, 0))).normalized() * (i - 1.5) * 0.021
            ong(tay, co + d * 0.09 + n, co + d * 0.135 + n * 1.35, 0.0135, 0.011)
        ngon = Vector((-1 if co.x > 0 else 1, 0, 0.35))
        ong(tay, co + d * 0.05 + ngon * 0.025, co + d * 0.085 + ngon * 0.055, 0.015, 0.012)
    if not hoa:                                      # bảng ghi bệnh án
        M = DAT((-0.2, -0.17, 0.4)) @ xoay_x(-0.35)
        k.hop("xanh_son", (0.17, 0.014, 0.22), (0, 0, 0), 0.006, M)
        k.hop("trang", (0.145, 0.014, 0.18), (0, -0.006, -0.008), 0.003, M)
        k.hop("kim_loai", (0.06, 0.02, 0.025), (0, -0.008, 0.1), 0.004, M)
    # Mũ
    nghieng = DAT((0, 0.02, 1.075)) @ xoay_x(-0.12)
    if hoa:
        k.tien("do", [(0.2, 0.015), (0.275, -0.01), (0.285, 0.005), (0.225, 0.035), (0.218, 0.1), (0.18, 0.18), (0.1, 0.225), (0, 0.24)],
               canh=36, M=nghieng @ Matrix.Diagonal((1, 1.08, 1, 1)))
        k.hop("do", (0.035, 0.4, 0.05), (0, 0.01, 0.212), 0.018, nghieng, 3)
        k.dun("vang", [(-0.05, 0.13), (0.05, 0.13), (0.055, 0.07), (0, 0.02), (-0.055, 0.07)], 0.02, nghieng @ DAT((0, -0.25, 0.03)) @ xoay_x(-0.25))
    else:
        k.tien("trang", [(0.196, 0.03), (0.205, 0.04), (0.215, 0.15), (0.2, 0.185), (0, 0.2)], canh=36, M=nghieng @ Matrix.Diagonal((1, 1.05, 1, 1)))
        chu_thap(k, "xanh_duong", nghieng @ DAT((0, -0.222, 0.1)) @ xoay_x(0.08), 0.042, 0.012)
    k.mau.append("")
    o_mau = len(k.mau) - 1
    n = len(k.bm.faces)
    uv = k.bm.loops.layers.uv.get("UVMap") or k.bm.loops.layers.uv.new(dau.uv_layers[0].name)
    k.bm.from_mesh(dau)
    k.bm.faces.ensure_lookup_table()
    for f in k.bm.faces[n:]:
        f.material_index = o_mau
    bmesh.ops.transform(k.bm, matrix=Matrix.Rotation(quay, 4, "Z"), verts=k.bm.verts)
    k.mau.pop()
    o = k.xong((*vt, 0), 40)
    o.data.materials.append(dau.materials[0])
    return o


# ---------- Cây ----------
def cay():
    rd = random.Random(11)
    k = luoi_cay(rd).xong(muot=25)
    luoi = k.data
    bpy.data.objects.remove(k)
    cho = [(-4.36, 1.72, 0.85, 0), (0.15, 3.6, 1.0, 2), (4.34, 3.9, 0.95, 4), (0.45, 4.5, 0.8, 5)]
    i = 0
    for x, y, tl, goc in cho:
        i += 1
        o = bpy.data.objects.new(f"cay_{i}", luoi.copy())
        o.data.name = o.name
        o.data.transform(Matrix.Rotation(goc, 4, "Z") @ Matrix.Scale(tl, 4))
        o.location = (x, y, 0.09 if y < 2 else 0)
        bpy.context.scene.collection.objects.link(o)
    bpy.data.meshes.remove(luoi)
    k = Khoi("bui_cay")
    for x, y, w in ((-3.6, 2.42, 1.1), (-0.85, 2.42, 1.0), (4.2, 3.2, 0.6)):
        k.hop("ngoi", (w, 0.26, 0.14), (x, y, 0.07), 0.012)
        la_cay(k, [((x - w / 2 + 0.13 + i * 0.17, y, 0.19), rd.uniform(0.09, 0.12)) for i in range(int((w - 0.1) / 0.17))], rd, 200, 0.055)
    k.xong()


# ---------- Hoạt ảnh ----------
def muot(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def them_track(o, ten, dau, kenh):
    """kenh: {đường dẫn: {khung tính từ 0: giá trị}}. Mỗi hoạt ảnh là một NLA track, nối tiếp nhau trên trục thời gian."""
    ad = o.animation_data_create()
    ad.action = None
    for duong_dan, gia_tri in kenh.items():
        for f, gt in gia_tri.items():
            setattr(o, duong_dan, gt)
            o.keyframe_insert(duong_dan, frame=dau + f)
    ac = ad.action
    ac.name = f"{ten}_{o.name}"
    for lop in ac.layers:
        for dai in lop.strips:
            for tui in dai.channelbags:
                for fc in tui.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"
    khe = ad.action_slot
    dau_tien = not ad.nla_tracks
    track = ad.nla_tracks.new()
    track.name = ten
    dai = track.strips.new(ten, dau, ac)
    dai.action_slot = khe
    dai.extrapolation = "HOLD" if dau_tien else "HOLD_FORWARD"
    ad.action = None


def ghep(xe, khoi, ten, dau):
    """Bốn bánh vào trước từng chiếc để đếm, rồi tới các khối."""
    thu_tu = [f"banh_{i}" for i in range(1, 5)] + {"cuu_hoa": ["than", "cabin", "thang"],
                                                   "cuu_thuong": ["cabin", "than", "cua_sau", "den"]}[xe]
    dai, moc, t = 0, {}, 6
    for n in thu_tu:
        lau = 10 if n.startswith("banh") else 18
        moc[n] = (t, t + lau)
        t += lau + (1 if n.startswith("banh") else 2)
    if xe == "cuu_hoa":
        moc["mam_xoay"] = moc["thang"]               # mâm và thang vào cùng nhau
    dai = t + 8
    for n, (o, chuan, tach) in khoi.items():
        if n == "khung":
            them_track(o, ten, dau, {"location": {0: chuan, dai: chuan}, "rotation_euler": {0: (0, 0, 0), dai: (0, 0, 0)}})
            continue
        a, b = moc[n]
        vt = {0: tach}
        for f in range(a, b + 1):
            vt[f] = tach.lerp(chuan, muot((f - a) / (b - a)))
        vt[dai] = chuan
        kenh = {"location": vt, "rotation_euler": {0: (0, 0, 0), dai: (0, 0, 0)}}
        if n == "thang":
            kenh["rotation_euler"] = {0: (0, GOC_TREO, 0), **{f: (0, GOC_TREO * (1 - muot((f - a) / (b - a))), 0) for f in range(a, b + 1)}, dai: (0, 0, 0)}
        them_track(o, ten, dau, kenh)
    return dai


GOC_TREO, GOC_NANG = -math.radians(20), -math.radians(55)


def nang_thang(khoi, dau):
    dai = 72
    for n, (o, chuan, _) in khoi.items():
        xoay = {0: (0, 0, 0), dai: (0, 0, 0)}
        if n == "thang":
            xoay = {0: (0, 0, 0), **{f: (0, GOC_NANG * muot((f - 6) / 54), 0) for f in range(6, 61)}, dai: (0, GOC_NANG, 0)}
        them_track(o, "nang_thang", dau, {"location": {0: chuan, dai: chuan}, "rotation_euler": xoay})
    return dai


CHUA_CHAY = 140                                      # số khung dập lửa sau khi xe dừng


def goc_thang(i):
    """Góc thang ở khung thứ i sau khi xe dừng."""
    return 0, -math.radians(48) * muot(i / 24), -math.radians(48) * muot((i - 10) / 24)


def chua_chay(khoi, khoi_lua, ten, dau, bat_dau, dai, cho_xe):
    """Phun nước, lửa nhỏ dần kèm hơi nước, hết lửa thì khói bay lên rồi tan."""
    xe = DAT((cho_xe[0], cho_xe[1], 0)) @ Matrix.Rotation(cho_xe[2], 4, "Z")
    _, gy, gz = goc_thang(34)
    mui_thang = xe @ DAT(khoi["thang"][1]) @ Matrix.Rotation(gz, 4, "Z") @ Matrix.Rotation(gy, 4, "Y") @ Vector((2.2, 0, 0.05))
    mui_sung = xe @ (Vector(SUNG) + Vector((0, -0.2, 0.05)))
    nha = Vector((*NHA, 0))
    mo, tat = bat_dau + 32, bat_dau + 98             # lúc mở và khóa nước

    for ten_vat, tu, den, vong, day in (("tia_nuoc_1", mui_thang, nha + Vector((LO_MAI[0], LO_MAI[1], LO_MAI[2] + 0.02)), 0.32, 0.04),
                                        ("tia_nuoc_2", mui_sung, nha + Vector((0.42, -0.02, 0.8)), 0.16, 0.03)):
        o = tia_nuoc(ten_vat, tu, den, vong, day)
        co, vt = {0: [0.001] * 3, mo: [0.001] * 3}, {0: tu, tat: tu}
        for i in range(1, 9):
            co[mo + i] = [max(0.001, i / 8)] * 3
        co[tat] = (1, 1, 1)
        for i in range(1, 9):                        # khóa nước: đoạn nước cuối rơi nốt vào chỗ cháy
            co[tat + i] = [max(0.001, 1 - i / 8)] * 3
            vt[tat + i] = tu.lerp(den, i / 8)
        co[dai], vt[dai] = [0.001] * 3, den
        them_track(o, ten, dau, {"scale": co, "location": vt})
        khoa = o.data.shape_keys
        ad = khoa.animation_data_create()
        for f in [0, *range(mo, tat + 9), dai]:      # cứ 4 khung nước tiến một nhịp
            khoa.key_blocks["chay"].value = ((f - mo) % 4) / 4 if mo <= f <= tat + 8 else 0
            khoa.key_blocks["chay"].keyframe_insert("value", frame=dau + f)
        ac, khe = ad.action, ad.action_slot
        ac.name = f"{ten}_{ten_vat}_nuoc"
        track = ad.nla_tracks.new()
        track.name = ten
        dai_nla = track.strips.new(ten, dau, ac)
        dai_nla.action_slot = khe
        ad.action = None

    for ten_lua, tre, lau in (("lua_cua_so", 10, 40), ("lua_cua_tron", 16, 44), ("lua_mai", 10, 54)):
        a = mo + tre
        them_track(khoi_lua[ten_lua], ten, dau, {"scale": {0: (1, 1, 1), a: (1, 1, 1), dai: [0.001] * 3, **{
            a + i: [max(0.001, (1 - muot(i / lau)) * (1 + 0.1 * math.sin(i * 1.3)))] * 3 for i in range(1, lau + 1)}}})
    for ten_hoi, goc, rong, a, seed in (("hoi_nuoc_1", (LO_MAI[0], LO_MAI[1] - 0.05, LO_MAI[2]), 0.24, mo + 14, 1),
                                        ("hoi_nuoc_2", (0.42, -0.12, 0.72), 0.18, mo + 12, 2)):
        o, goc = hoi_nuoc(ten_hoi, nha + Vector(goc), rong, seed), nha + Vector(goc)
        co, vt = {0: [0.001] * 3, a: [0.001] * 3}, {0: goc, a: goc}
        for i in range(1, 73):                       # phồng ra, bốc lên rồi tan
            u = i / 72
            co[a + i] = [max(0.001, muot(u / 0.3) * (1 + 0.5 * u) * (1 - muot((u - 0.55) / 0.45)))] * 3
            vt[a + i] = goc + Vector((0.12 * u, -0.1 * u, 0.75 * u * u + 0.15 * u))
        co[dai], vt[dai] = [0.001] * 3, vt[a + 72]
        them_track(o, ten, dau, {"scale": co, "location": vt})
    o, a = khoi_lua["khoi_nha_chay"], mo + 30        # khói yếu dần theo lửa, hết lửa thì bay khỏi mái và tan
    goc, co = o.location.copy(), {0: (1, 1, 1), a: (1, 1, 1)}
    vt = {0: goc, a: goc}
    for i in range(1, 73):
        u = i / 72
        r = (1 - 0.2 * muot(u / 0.35)) * (1 - muot((u - 0.3) / 0.7))
        co[a + i] = (max(0.001, r * (1 + 0.5 * u)), max(0.001, r * (1 + 0.5 * u)), max(0.001, r))
        vt[a + i] = goc + Vector((0.55, 0, 1.7)) * muot((u - 0.25) / 0.75)
    co[dai], vt[dai] = [0.001] * 3, vt[a + 72]
    them_track(o, ten, dau, {"scale": co, "location": vt})


def chay(xe, khoi, ten, dau, khoi_lua=None):
    (x0, y0), (xc, r, xd, le) = BAT_DAU[xe], DUONG_CHAY[xe]
    doan1, cua = xc - x0, PI * r
    tong = doan1 + cua + (xc - xd)
    chay_het = 144 if xe == "cuu_hoa" else 180
    dai = chay_het + (CHUA_CHAY if khoi_lua else 16)

    def tai(s):
        if s < doan1:
            return x0 + s, y0, 0.0
        if s < doan1 + cua:
            a = (s - doan1) / r
            return xc + r * math.sin(a), y0 + r - r * math.cos(a), a
        x = xc - (s - doan1 - cua)
        u = max(0.0, (0.4 - x) / (0.4 - xd)) if le else 0.0
        return x, y0 + 2 * r + le * muot(u), PI - (math.atan(le * 6 * u * (1 - u) / (0.4 - xd)) if le else 0)

    def quang(f):                                    # tăng tốc 24 khung, giảm tốc 40 khung cuối
        t, g = 24, 40
        v = tong / (chay_het - t / 2 - g / 2)
        f = min(f, chay_het)
        if f < t:
            return v * f * f / (2 * t)
        if f < chay_het - g:
            return v * (f - t / 2)
        c = chay_het - f
        return tong - v * c * c / (2 * g)
    khung_hinh = [*range(chay_het + 1), dai]
    dung_yen = {0: (0, 0, 0), dai: (0, 0, 0)}
    xoay = {}
    if khoi_lua:                                     # tới nơi thì nâng thang lên rồi xoay về phía nhà
        xoay["thang"] = {0: (0, 0, 0), **{chay_het + i: goc_thang(i) for i in range(35)}, dai: goc_thang(34)}
        xoay["mam_xoay"] = {f: (0, 0, g[2]) for f, g in xoay["thang"].items()}
    for n, (o, chuan, _) in khoi.items():
        if n == "khung":
            vt = {f: tai(quang(f)) for f in khung_hinh}
            them_track(o, ten, dau, {"location": {f: (p[0], p[1], 0) for f, p in vt.items()},
                                     "rotation_euler": {f: (0, 0, p[2]) for f, p in vt.items()}})
        elif n.startswith("banh"):
            them_track(o, ten, dau, {"location": {0: chuan, dai: chuan},
                                     "rotation_euler": {f: (0, quang(f) / R_BANH, 0) for f in khung_hinh}})
        else:
            them_track(o, ten, dau, {"location": {0: chuan, dai: chuan},
                                     "rotation_euler": xoay.get(n, dung_yen)})
    if khoi_lua:
        chua_chay(khoi, khoi_lua, ten, dau, chay_het, dai, tai(tong))
    return dai


def hoat_anh(hoa, thuong, khoi_lua):
    dau = 1
    for ham in (lambda d: ghep("cuu_hoa", hoa, "ghep_cuu_hoa", d), lambda d: nang_thang(hoa, d),
                lambda d: chay("cuu_hoa", hoa, "cuu_hoa_chay", d, khoi_lua),
                lambda d: ghep("cuu_thuong", thuong, "ghep_cuu_thuong", d), lambda d: chay("cuu_thuong", thuong, "cuu_thuong_chay", d)):
        n = ham(dau)
        print(f"  khung {dau}-{dau + n} ({n / 24:.1f} giây)")
        dau += n + 4
    canh = bpy.context.scene
    canh.frame_start, canh.frame_end = 1, dau - 4
    canh.frame_set(1)


def dung():
    if "mau_den_xanh_duong" not in bpy.data.materials:
        sys.exit("Thiếu vật liệu mau_den_xanh_duong. Chạy lại blender/mau/tao_file_mau.py")
    mat_dat()
    benh_vien()
    lua = nha_chay()
    hoa, thuong = xe_cuu_hoa(), xe_cuu_thuong()
    dau = lay_dau()
    nguoi("linh_cuu_hoa", dau, "cuu_hoa", (-3.35, -3.75), 0.25)
    nguoi("nhan_vien_y_te", dau, "y_te", (3.6, -4.3), -0.35)
    bpy.data.meshes.remove(dau)
    cay()
    hoat_anh(hoa, thuong, lua)


if __name__ == "__main__":
    dich = THU_MUC / "lop2.blend"
    if dich.exists() and "--ghi-de" not in sys.argv:
        sys.exit("Đã có lop2.blend. Thêm -- --ghi-de nếu chắc chắn muốn dựng lại từ đầu.")
    bpy.ops.wm.open_mainfile(filepath=str(THU_MUC.parent / "mau" / "mau.blend"))
    dung()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(dich), compress=True)
    print("Đã dựng:", dich)
