"""Dựng cảnh lớp 5: Trống đồng Đông Sơn thu nhỏ, theo ảnh trong anh-minh-hoa/lop-5/.

blender --background --factory-startup --python blender/lop-5/dung_lop5.py -- --ghi-de

Script dựng cả hình lẫn hoạt ảnh. Không chạy lại nếu đã chỉnh tay lop5.blend.
Trống đặt giữa mặt bàn (Z = 0), trục trống trùng trục Z. Hoa văn vẽ đơn giản hóa, không chép một chiếc trống cụ thể.
Chim và người đi ngược chiều kim đồng hồ khi nhìn từ trên xuống.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

THU_MUC = Path(__file__).resolve().parent
sys.path[:0] = [str(THU_MUC.parent / t) for t in ("lop-1", "lop-2", "lop-4")]
from dung_lop1 import PI, Khoi  # noqa: E402
from dung_lop4 import mat_ban  # noqa: E402
from lua_khoi import _anh, _dai, _them_kenh, _vat_lieu  # noqa: E402

Z_CHAN, Z_LUNG, Z_MAT = 0.78, 1.72, 2.95          # hết chân, hết lưng, mặt trống
R_MAT = 2.02
DAY = 0.055                                        # bề dày ngôi sao và các vành
VANH = {"ngoi_sao": (0, 0.6), "vanh_1": (0.62, 1.06), "vanh_2": (1.08, 1.42), "vanh_3": (1.44, 1.84)}
NHAC = {"ngoi_sao": 2.0, "vanh_1": 1.55, "vanh_2": 1.1, "vanh_3": 0.65}   # độ cao nhấc lên khi tách


def r_trong(z):
    """Bán kính vỏ trống ở cao độ z: chân loe, lưng hình trụ, tang phình."""
    if z < Z_CHAN:
        return 1.47 + 0.48 * (1 - z / Z_CHAN) ** 1.6
    if z < Z_LUNG:
        return 1.42 + 0.05 * abs((z - 1.25) / 0.47) ** 3
    if z < 2.34:
        return 1.47 + 0.63 * math.sin(PI / 2 * (z - Z_LUNG) / 0.62) ** 1.15
    return 2.10 - 0.15 * ((z - 2.34) / 0.61) ** 2


# Chiều dài đo dọc theo vỏ trống, để ảnh đồng cũ không bị kéo sọc ở chỗ loe
DOC_Z = np.linspace(0, Z_MAT, 200)
DOC_S = np.concatenate([[0], np.cumsum(np.hypot(np.diff(DOC_Z), np.diff([r_trong(z) for z in DOC_Z])))])


# ---------- Hoa văn nổi ----------
def noi(k, diem, ham, cao=0.022, mau="dong_sang"):
    """Đùn nổi một hình phẳng. ham(u, v, h) đưa hình lên bề mặt; không dựng mặt đáy vì bị che."""
    bm = bmesh.new()
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(diem, diem[1:] + diem[:1])) < 0:
        diem = diem[::-1]
    tren = [bm.verts.new(ham(u, v, cao)) for u, v in diem]
    duoi = [bm.verts.new(ham(u, v, -0.008)) for u, v in diem]
    bm.faces.new(tren)
    for i in range(len(diem)):
        j = (i + 1) % len(diem)
        bm.faces.new((duoi[i], duoi[j], tren[j], tren[i]))
    bm.normal_update()                               # hình lật gương thì mặt bị ngược, xoay lại ra ngoài
    if bm.faces[:][0].normal.dot(ham(*diem[0], 1) - ham(*diem[0], 0)) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    _gop(k, bm, mau)


def _gop(k, bm, mau):
    """Như Khoi.them nhưng giữ nguyên hướng mặt, vì hình hở đáy dễ bị tính ngược."""
    if mau not in k.mau:
        k.mau.append(mau)
    for f in bm.faces:
        f.material_index = k.mau.index(mau)
    me = bpy.data.meshes.new("tam")
    bm.to_mesh(me)
    bm.free()
    k.bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def tren_mat(goc, r0):
    """u dọc theo cung tròn (ngược chiều kim đồng hồ), v hướng ra mép, trên mặt phẳng Z = DAY."""
    def ham(u, v, h):
        a, r = goc - u / r0, r0 + v
        return Vector((r * math.cos(a), r * math.sin(a), DAY + h))
    return ham


def tren_vo(goc, z0):
    """u dọc theo vòng quanh trống, v hướng lên, trên vỏ trống."""
    R = r_trong(z0)

    def ham(u, v, h):
        a, r = goc + u / R, r_trong(z0 + v) + h
        return Vector((r * math.cos(a), r * math.sin(a), z0 + v))
    return ham


def doi(ham, tl=1.0, du=0.0, dv=0.0, lat=1):
    return lambda u, v, h: ham(lat * u * tl + du, v * tl + dv, h)


def tron(r, n=10, u=0.0, v=0.0):
    return [(u + r * math.cos(2 * PI * i / n), v + r * math.sin(2 * PI * i / n)) for i in range(n)]


def vong_cham(k, ham, r):
    """Vòng tròn có chấm giữa."""
    n = 14
    bm = bmesh.new()
    v = [[bm.verts.new(ham(q * math.cos(2 * PI * i / n), q * math.sin(2 * PI * i / n), h)) for i in range(n)]
         for q, h in ((r, -0.004), (r * 0.94, 0.02), (r * 0.68, 0.0))]
    for a, b in zip(v, v[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    _gop(k, bm, "dong_sang")
    noi(k, tron(r * 0.36, 8), ham)


def rang_cua(k, dat, n, rong, v1, v2):
    """Hàng tam giác. dat(i) trả về hàm đặt của răng thứ i."""
    for i in range(n):
        noi(k, [(-rong / 2, v1), (rong / 2, v1), (0, v2)], dat(i), 0.018)


def vach(k, dat, n, rong, v1, v2):
    for i in range(n):
        noi(k, [(-rong / 2, v1), (rong / 2, v1), (rong / 2, v2), (-rong / 2, v2)], dat(i), 0.016)


CHIM = [
    ([(-.18, -.03), (-.05, -.06), (.12, -.055), (.25, -.012), (.25, .03), (.12, .05), (-.05, .05), (-.18, .025)], .024),   # thân
    ([(.2, -.008), (.33, .0), (.365, .02), (.345, .056), (.3, .062), (.2, .035)], .028),                                # đầu
    ([(.34, .004), (.6, .022), (.345, .046)], .021),                                                                     # mỏ dài
    ([(.335, .05), (.29, .055), (.13, .12), (.17, .135)], .021),                                                         # mào
    ([(.11, .035), (-.03, .035), (-.2, .25), (-.13, .265), (-.05, .25)], .019),                                          # cánh
    ([(.11, -.04), (-.03, -.045), (-.2, -.25), (-.13, -.265), (-.05, -.25)], .019),
    ([(-.15, -.022), (-.15, .022), (-.43, .1), (-.47, .04), (-.42, 0), (-.47, -.04), (-.43, -.1)], .021),                # đuôi xòe
]
NGUOI = [
    ([(-.09, .3), (.09, .3), (.05, .5), (.1, .62), (-.1, .62), (-.05, .5)], .024),
    ([(-.09, 0), (-.01, 0), (.0, .32), (-.08, .32)], .02), ([(.07, 0), (.15, 0), (.08, .32), (.0, .32)], .02),
    ([(-.08, .36), (-.22, .12), (-.14, .09), (-.01, .3)], .018),                                                         # vạt áo
    (tron(.06, 10, .015, .685), .028),
    ([(-.03, .72), (.04, .74), (.13, 1.0), (.03, .92), (-.03, 1.04), (-.08, .92), (-.19, .97), (-.12, .8)], .02),        # mũ lông chim
    ([(.08, .61), (.24, .7), (.255, .65), (.09, .54)], .022), ([(-.08, .61), (-.2, .5), (-.17, .45), (-.06, .54)], .022),
]
RIU = [([(.235, .3), (.265, .3), (.265, .98), (.235, .98)], .026), ([(.265, .84), (.36, .92), (.36, .74), (.265, .78)], .022)]


def hinh(k, cac_manh, ham):
    for diem, cao in cac_manh:
        noi(k, diem, ham, cao)


def thuyen(k, goc, z0):
    """Thuyền cong mũi đầu chim, có người chèo."""
    ham = tren_vo(goc, z0)
    L, N = 0.8, 18

    def giua(t):
        return 0.045 + 0.24 * abs(t) ** 3

    def day(t):
        return 0.055 * (1 - 0.6 * abs(t))
    bm = bmesh.new()
    cot = []
    for i in range(N + 1):
        t = 2 * i / N - 1
        d, tr = giua(t) - day(t), giua(t) + day(t)
        cot.append([bm.verts.new(ham(L * t, v, h)) for v, h in ((d, -0.008), (d, 0.022), (tr, 0.022), (tr, -0.008))])
    for a, b in zip(cot, cot[1:]):
        for j in range(3):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    bm.faces.new(cot[0])
    bm.faces.new(cot[-1][::-1])
    _gop(k, bm, "dong_sang")
    dau = doi(ham, 1, L, giua(1))
    noi(k, [(-.03, -.02), (.05, -.01), (.085, .03), (.06, .075), (.0, .07), (-.03, .03)], dau, .026)
    noi(k, [(.07, .015), (.2, .055), (.065, .06)], dau, .02)
    noi(k, [(-L - .02, giua(1) - .03), (-L + .04, giua(1) - .02), (-L - .03, giua(1) + .15), (-L - .08, giua(1) + .17), (-L - .12, giua(1) + .1)], ham, .022)
    for u in (-0.46, -0.16, 0.14, 0.44):
        hinh(k, NGUOI, doi(ham, 0.33, u, giua(u / L) + 0.03))
        noi(k, [(u + .075, .28), (u + .09, .285), (u + .16, -.02), (u + .125, -.03)], ham, .03)         # mái chèo


# ---------- Vật liệu ----------
def vat_lieu_dong(ten, gi, hat):
    """Đồng cũ: loang sậm nhạt, có gỉ xanh. gi: mức gỉ 0..1. Ảnh lặp liền mép."""
    N = 512
    rd = np.random.default_rng(hat)
    f = np.hypot(np.fft.fftfreq(N)[:, None], np.fft.fftfreq(N)[None]) * N

    def nhieu(mu, thap):
        pho = np.fft.fft2(rd.normal(size=(N, N))) / np.maximum(f, thap) ** mu * (f > 0)
        a = np.real(np.fft.ifft2(pho))
        return (a - a.mean()) / a.std()
    n1, n2, n3 = nhieu(1.7, 3), nhieu(1.5, 5), nhieu(0.6, 20)
    dong = _dai(0.5 + 0.2 * n1 + 0.05 * n3, [(0, "5A3718"), (0.35, "7E5023"), (0.65, "9A6630"), (1, "BE8743")])
    xanh = _dai(0.5 + 0.22 * n3 + 0.1 * n1, [(0, "3C5445"), (0.5, "5E8069"), (1, "8FAA8E")])
    a = np.clip((n2 + 0.25 * n3 - (2.2 - 2.4 * gi)) / 0.9, 0, 0.9)[..., None]
    vl = _vat_lieu(ten, _anh(ten, _them_kenh(dong * (1 - a) + xanh * a)))
    for n in vl.node_tree.nodes:
        if n.type == "TEX_IMAGE":
            n.extension = "REPEAT"
        elif n.type == "BSDF_PRINCIPLED":
            n.inputs["Metallic"].default_value = 0.6
            n.inputs["Roughness"].default_value = 0.48
    return vl


def gan_anh(o, vl, kieu):
    """Thay vật liệu tạm mau_dong bằng ảnh đồng cũ và trải UV: 'mat' chiếu từ trên, 'vo' quấn quanh trục."""
    me = o.data
    me.materials[[m.name for m in me.materials].index("mau_dong")] = vl
    lop = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        goc = [math.atan2(me.vertices[v].co.y, me.vertices[v].co.x) for v in p.vertices]
        for li, v, g in zip(p.loop_indices, p.vertices, goc):
            co = me.vertices[v].co
            if kieu == "mat" and abs(p.normal.z) > 0.5:
                lop.uv[li].vector = (co.x / 4.2 + 0.5, co.y / 4.2 + 0.5)
            else:
                g += 2 * PI if g < max(goc) - PI else 0
                lop.uv[li].vector = (g / (2 * PI) * 3, float(np.interp(co.z, DOC_Z, DOC_S)) / 4.2)


def gon_noi(k, tam, r, z):
    """Gờ tròn nổi ở bán kính tam trên mặt phẳng; hở đáy vì bị che."""
    ho = bmesh.new()
    n = 96
    v = [[ho.verts.new(((tam + r * e) * math.cos(2 * PI * i / n), (tam + r * e) * math.sin(2 * PI * i / n), z + r * h)) for i in range(n)]
         for e, h in ((1, -0.3), (0.6, 0.85), (-0.6, 0.85), (-1, -0.3))]
    for a, b in zip(v, v[1:]):
        for i in range(n):
            m = (i + 1) % n
            ho.faces.new((a[i], a[m], b[m], b[i]))
    _gop(k, ho, "dong_sang")


def go_vo(k, z, r=0.013):
    """Gờ tròn nổi quanh vỏ trống ở cao độ z."""
    ho = bmesh.new()
    n = 96
    v = [[ho.verts.new(((r_trong(z + r * h) + r * e) * math.cos(2 * PI * i / n), (r_trong(z + r * h) + r * e) * math.sin(2 * PI * i / n), z + r * h)) for i in range(n)]
         for h, e in ((-1, -0.3), (-0.6, 0.85), (0.6, 0.85), (1, -0.3))]
    for a, b in zip(v, v[1:]):
        for i in range(n):
            m = (i + 1) % n
            ho.faces.new((a[i], a[m], b[m], b[i]))
    _gop(k, ho, "dong_sang")


# ---------- Mặt trống, ngôi sao, các vành ----------
def mat_va_vanh(vl):
    k = Khoi("mat_trong")
    k.tien("dong", [(0, -0.07), (R_MAT - 0.03, -0.07), (R_MAT, -0.05), (R_MAT, DAY), (R_MAT - 0.015, DAY + 0.012), (1.87, DAY + 0.012), (1.86, 0), (0, 0)], canh=112)
    for r in (0.08, 0.3, 0.61, 0.84, 1.07, 1.25, 1.43, 1.64):   # vạch đồng tâm, lộ ra khi các vành nhấc lên
        gon_noi(k, r, 0.011, 0.0)
    k.tien("dong_sang", [(0, -0.01), (0.03, -0.01), (0.03, 0.014), (0, 0.018)], canh=20)
    vach(k, lambda i: tren_mat(2 * PI * i / 150, 1.945), 150, 0.034, -0.035, 0.035)
    o = k.xong((0, 0, Z_MAT))
    for v in o.data.vertices:                      # vạch trên viền nằm cao hơn mặt vành một chút
        if v.co.z > DAY + 0.013:
            v.co.z = DAY + 0.022
    gan_anh(o, vl, "mat")
    vat = {}

    def phoi(ten):
        r1, r2 = VANH[ten]
        k = Khoi(ten)
        b = 0.008
        bien = [(r1, 0.004), (r2 - b, 0.004), (r2, 0.012), (r2, DAY - b), (r2 - b, DAY), (r1 + b, DAY), (r1, DAY - b), (r1, 0.004)]
        k.tien("dong", bien if r1 else [(0, 0.004), *bien[1:5], (0, DAY)], canh=112)
        for r in ((r1 + 0.03,) if r1 else ()) + (r2 - 0.03,):
            gon_noi(k, r, 0.013, DAY)
        return k

    def ket(ten, k):
        o = k.xong((0, 0, Z_MAT))
        gan_anh(o, vl, "mat")
        vat[ten] = o

    # Ngôi sao 12 cánh, giữa các cánh là hoa văn lông công
    k = phoi("ngoi_sao")
    n = 12
    bm = bmesh.new()
    giua = bm.verts.new((0, 0, DAY + 0.05))
    vien, chan = [], []
    for i in range(2 * n):
        r, h = (0.43, 0.012) if i % 2 == 0 else (0.155, 0.02)
        a = PI / 2 + PI * i / n
        vien.append(bm.verts.new((r * math.cos(a), r * math.sin(a), DAY + h)))
        chan.append(bm.verts.new((r * math.cos(a), r * math.sin(a), DAY - 0.008)))
    for i in range(2 * n):
        j = (i + 1) % (2 * n)
        bm.faces.new((giua, vien[i], vien[j]))
        bm.faces.new((chan[i], chan[j], vien[j], vien[i]))
    _gop(k, bm, "dong_sang")
    for i in range(n):
        h = tren_mat(PI / 2 + 2 * PI * (i + 0.5) / n, 0.34)
        vong_cham(k, doi(h, 1, 0, 0.035), 0.042)
        noi(k, [(-0.05, 0.1), (0, 0.02 - 0.09), (0.05, 0.1), (0.035, 0.1), (0, -0.03), (-0.035, 0.1)], h, 0.014)
    gon_noi(k, 0.46, 0.011, DAY)
    vach(k, lambda i: tren_mat(2 * PI * i / 72, 0.515), 72, 0.022, -0.032, 0.032)
    ket("ngoi_sao", k)

    # Vành 1: chim lạc bay
    k = phoi("vanh_1")
    for i in range(8):
        hinh(k, CHIM, doi(tren_mat(2 * PI * i / 8, 0.84), 0.56, -0.02, 0, -1))
    ket("vanh_1", k)

    # Vành 2: hai hàng răng cưa kẹp dãy vòng tròn
    k = phoi("vanh_2")
    m = 72
    rang_cua(k, lambda i: tren_mat(2 * PI * i / m, 1.25), m, 0.088, -0.13, -0.055)
    rang_cua(k, lambda i: tren_mat(2 * PI * i / m, 1.25), m, 0.1, 0.13, 0.055)
    for i in range(48):
        vong_cham(k, tren_mat(2 * PI * i / 48, 1.25), 0.04)
    ket("vanh_2", k)

    # Vành 3: vòng tròn nối nhau bằng tiếp tuyến, hai bên là vạch bậc thang
    k = phoi("vanh_3")
    for v1, v2 in ((-0.155, -0.095), (0.095, 0.155)):
        vach(k, lambda i: tren_mat(2 * PI * i / 120, 1.64), 120, 0.032, v1, v2)
    for r in (1.56, 1.72):
        gon_noi(k, r, 0.009, DAY)
    m = 36
    for i in range(m):
        h = tren_mat(2 * PI * i / m, 1.64)
        vong_cham(k, h, 0.054)
        b = 2 * PI * 1.64 / m
        noi(k, [(0.012, 0.04), (0.012, 0.062), (b - 0.012, -0.04), (b - 0.012, -0.062)], h, 0.015)
    ket("vanh_3", k)
    return vat


# ---------- Vỏ trống ----------
def vo_trong(vl):
    k = Khoi("chan_trong")
    cao = [Z_CHAN * i / 14 for i in range(1, 15)]
    k.tien("dong", [(0, 0), (1.9, 0), (1.95, 0.012), (1.955, 0.07)] + [(r_trong(z), z) for z in cao[1:]] + [(1.3, Z_CHAN), (0, Z_CHAN)], canh=112)
    for z in (0.1, 0.66, 0.73):
        go_vo(k, z)
    gan_anh(k.xong(), vl, "vo")

    k = Khoi("than_trong")
    cao = [Z_CHAN + (Z_MAT - 0.07 - Z_CHAN) * i / 34 for i in range(35)]
    k.tien("dong", [(1.3, Z_CHAN)] + [(r_trong(z), z) for z in cao] + [(1.6, cao[-1])], canh=112)
    # Tang: băng răng cưa và vòng tròn, dưới là đoàn thuyền
    for z in (2.80, 2.735, 2.60, 2.02):
        go_vo(k, z)
    vach(k, lambda i: tren_vo(2 * PI * i / 140, 2.767), 140, 0.03, -0.018, 0.018)
    for i in range(80):
        vong_cham(k, tren_vo(2 * PI * i / 80, 2.667), 0.043)
    for i in range(6):
        thuyen(k, -PI / 2 + 2 * PI * i / 6, 2.11)
    # Lưng: các ô dọc, trong ô là người cầm rìu; dưới cùng là băng răng cưa
    for z in (1.66, 1.10, 0.86):
        go_vo(k, z)
    rang_cua(k, lambda i: tren_vo(2 * PI * i / 84, 0.98), 84, 0.1, -0.1, -0.01)
    rang_cua(k, lambda i: tren_vo(2 * PI * (i + 0.5) / 84, 0.98), 84, 0.1, 0.1, 0.01)
    m = 12
    for i in range(m):
        h = tren_vo(-PI / 2 + 2 * PI * i / m, 1.13)
        hinh(k, NGUOI + RIU, doi(h, 0.46, -0.02, 0.01))
        h = tren_vo(-PI / 2 + 2 * PI * (i + 0.5) / m, 1.13)
        for u in (-0.075, 0.075):
            noi(k, [(u - 0.009, 0), (u + 0.009, 0), (u + 0.009, 0.5), (u - 0.009, 0.5)], h, 0.018)
        for q in range(10):
            v = 0.03 + q * 0.049
            noi(k, [(-0.05, v - 0.01), (0.05, v + 0.012), (0.05, v + 0.03), (-0.05, v + 0.008)], h, 0.014)
    gan_anh(k.xong(), vl, "vo")

    # Quai: hai cặp, bện ba sợi
    k = Khoi("quai_trong")
    moc = [Vector((x, 0, z)) for x, z in ((2.04, 2.36), (2.28, 2.41), (2.47, 2.2), (2.42, 1.93), (2.12, 1.74), (1.42, 1.66))]

    def duong(t):                                  # Catmull-Rom qua các mốc
        x = t * (len(moc) - 1)
        i = min(int(x), len(moc) - 2)
        u = x - i
        p = [moc[max(0, min(len(moc) - 1, j))] for j in (i - 1, i, i + 1, i + 2)]
        return 0.5 * (2 * p[1] + (p[2] - p[0]) * u + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * u * u + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * u ** 3)
    N, C = 40, 8
    for goc in (0.15, -0.15, PI + 0.15, PI - 0.15):
        co, si = math.cos(goc), math.sin(goc)
        for soi in range(3):
            bm, vong = bmesh.new(), []
            for i in range(N + 1):
                t = i / N
                p = duong(t)
                d = (duong(min(1, t + 0.01)) - duong(max(0, t - 0.01))).normalized()
                n = Vector((d.z, 0, -d.x))
                pha = 2 * PI * (t * 4 + soi / 3)
                p = p + Vector((0, 0.085 * math.sin(pha), 0)) + n * 0.034 * math.sin(2 * pha)
                hang = []
                for j in range(C):
                    a = 2 * PI * j / C
                    q = p + n * 0.047 * math.cos(a) + Vector((0, 0.056 * math.sin(a), 0))
                    hang.append(bm.verts.new((q.x * co - q.y * si, q.x * si + q.y * co, q.z)))
                vong.append(hang)
            for a, b in zip(vong, vong[1:]):
                for j in range(C):
                    m2 = (j + 1) % C
                    bm.faces.new((a[j], a[m2], b[m2], b[j]))
            bm.faces.new(vong[0])
            bm.faces.new(vong[-1][::-1])
            k.them(bm, "dong")
    gan_anh(k.xong(muot=60), vl, "vo")


def truc_giua():
    """Trục giữa: ẩn khi chưa tách, dài ra theo ngôi sao."""
    k = Khoi("truc_giua")
    k.tien("den_vang_sang", [(0, 0), (0.014, 0), (0.014, 1), (0, 1)], canh=12)
    return k.xong((0, 0, Z_MAT + 0.012))


# ---------- Hoạt ảnh tach_vanh ----------
TEN, DAI = "tach_vanh", 168


def muot(u):
    u = max(0.0, min(1.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def len_xuong(i, f):
    """Độ tách 0..1 của tấm thứ i (0 là ngôi sao): sao lên trước, hạ xuống sau cùng."""
    return muot((f - 6 - 9 * i) / 38) * (1 - muot((f - 98 - 9 * (3 - i)) / 38))


def hoat_anh(vat, truc):
    def ghi(o, duong, gia_tri):
        ad = o.animation_data_create()
        for f in range(DAI + 1):
            setattr(o, duong, gia_tri(f))
            o.keyframe_insert(duong, frame=1 + f)
        ac = ad.action
        ac.name = f"{TEN}_{o.name}"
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
        setattr(o, duong, gia_tri(0))
    for i, (ten, o) in enumerate(vat.items()):
        ghi(o, "location", lambda f: (0, 0, Z_MAT + NHAC[ten] * len_xuong(i, f)))
    ghi(truc, "scale", lambda f: (1, 1, max(0.001, (NHAC["ngoi_sao"] + 0.4) * len_xuong(0, f))))
    canh = bpy.context.scene
    canh.frame_start, canh.frame_end = 1, DAI + 1
    canh.frame_set(1)
    print(f"  {TEN}: {DAI / 24:.1f} giây")


def dung():
    mat_ban()
    vo_trong(vat_lieu_dong("dong_vo", 0.62, 5))
    hoat_anh(mat_va_vanh(vat_lieu_dong("dong_mat", 0.3, 9)), truc_giua())


if __name__ == "__main__":
    dich = THU_MUC / "lop5.blend"
    if dich.exists() and "--ghi-de" not in sys.argv:
        sys.exit("Đã có lop5.blend. Thêm -- --ghi-de nếu chắc chắn muốn dựng lại từ đầu.")
    bpy.ops.wm.open_mainfile(filepath=str(THU_MUC.parent / "mau" / "mau.blend"))
    dung()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(dich), compress=True)
    print("Đã dựng:", dich)
