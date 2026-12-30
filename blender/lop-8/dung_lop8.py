"""Dựng bài lớp 8 – Chế tạo cần cẩu đá Trebuchet, theo anh-minh-hoa/lop-8. Chạy lại ra cùng kết quả và GHI ĐÈ lop8.blend.

blender blender/mau/mau.blend --background --python blender/lop-8/dung_lop8.py

Bắn về phía +X. Chuyển động lấy từ mo_phong.py (mô phỏng vật lí, chiếu chậm lại), không có mô phỏng nào trong file .blend.
Đích là bia. Số trên thước, đường bay, cờ đánh dấu các lần bắn để web làm.
"""
import math
import random
import sys
from math import cos, pi, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

THU_MUC = Path(__file__).resolve().parent
sys.path[:0] = [str(THU_MUC), str(THU_MUC.parent / "lop-1")]
import mo_phong as mp  # noqa: E402
from dung_lop1 import DAT, Khoi, la_cay, luoi_cay  # noqa: E402

KHUNG_DAU, CHO, HET, CHAM = 1, 15, 241, 2.4      # khung chờ trước khi bắn; chiếu chậm 2,4 lần
Y_COT = 0.62                                     # hai bên khung
R_DAN = 0.13
HUONG_BIA = Vector((-0.74, -0.62, 0.26)).normalized()
MAY = Vector((mp.TRUC[0], 0, mp.TRUC[1]))


def xz(p, y=0.0):
    return Vector((p[0], y, p[1]))


def theo(a, b):
    """Ma trận đặt trục X dọc từ a tới b, gốc ở giữa."""
    d = (b - a).normalized()
    ngang = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))
    z = d.cross(ngang).normalized()
    y = z.cross(d)
    return DAT((a + b) / 2) @ Matrix((d, y, z)).transposed().to_4x4()


def thanh(k, a, b, rong, day, mau="go", bo=0.012):
    """Thanh gỗ từ a tới b, có mặt cắt sáng màu ở hai đầu."""
    a, b = Vector(a), Vector(b)
    M, dai = theo(a, b), (b - a).length
    k.hop(mau, (dai, rong, day), (0, 0, 0), bo, M)
    for s in (-1, 1):
        k.hop("go_sang", (0.006, rong - 0.035, day - 0.035), (s * dai / 2, 0, 0), 0, M)


def truc_y(k, mau, r, y1, y2, x, z, canh=24):
    """Hình trụ nằm ngang theo trục Y, bo mép."""
    b, h = min(0.012, r * 0.3), y2 - y1
    k.tien(mau, [(0, 0), (r - b, 0), (r, b), (r, h - b), (r - b, h), (0, h)], canh=canh,
           M=DAT((x, y1, z)) @ Matrix.Rotation(-pi / 2, 4, "X"))


# ---------- Máy bắn đá ----------
def khung_do():
    k = Khoi("khung_do")
    x0, z0 = MAY.x, MAY.z
    for y in (-Y_COT, Y_COT):
        s = 1 if y > 0 else -1
        thanh(k, (x0 - 2.25, y, 0.09), (x0 + 1.3, y, 0.09), 0.17, 0.18)
        thanh(k, (x0, y, 0.18), (x0, y, z0 + 0.24), 0.17, 0.17)
        for d in (-1, 1):                         # chống xiên dọc và chống xiên ngang
            thanh(k, (x0 + d * 0.98, y, 0.16), (x0 + d * 0.07, y, z0 - 0.42), 0.12, 0.12, "go")
        thanh(k, (x0, s * (Y_COT + 0.62), 0.24), (x0, s * (Y_COT + 0.07), z0 - 0.75), 0.11, 0.11)
        thanh(k, (x0 - 0.62, y, 0.95), (x0 + 0.62, y, 0.95), 0.09, 0.1, "go_sang")
        # Ổ đỡ trục quay bằng kim loại
        truc_y(k, "kim_loai", 0.115, y - 0.1, y + 0.1, x0, z0, 28)
        k.hop("xam", (0.19, 0.19, 0.05), (x0, y, z0 - 0.2), 0.008)
        k.hop("xam", (0.19, 0.19, 0.05), (x0, y, z0 + 0.17), 0.008)
    for x in (-2.02, 1.08):
        thanh(k, (x0 + x, -Y_COT - 0.24, 0.09), (x0 + x, Y_COT + 0.24, 0.09), 0.17, 0.15)
    thanh(k, (x0, -Y_COT - 0.75, 0.09), (x0, Y_COT + 0.75, 0.09), 0.17, 0.16)
    truc_y(k, "kim_loai", 0.055, -Y_COT - 0.17, Y_COT + 0.17, x0, z0)
    # Máng cho viên đạn trượt lúc đầu
    x1, x2, zm = x0 - 2.2, x0 + 0.15, mp.Z_DAN - R_DAN - 0.02
    k.hop("go_sang", (x2 - x1, 0.34, 0.03), ((x1 + x2) / 2, 0, zm - 0.015), 0.006)
    for y in (-0.19, 0.19):
        k.hop("go", (x2 - x1, 0.04, 0.1), ((x1 + x2) / 2, y, zm + 0.005), 0.008)
    return k.xong()


def tay_don(dau, chot):
    """Tay đòn thuôn dần về đầu dài. Gốc toạ độ ở trục quay."""
    k = Khoi("tay_don")
    a, b = xz(chot) - MAY, xz(dau) - MAY
    M, dai = theo(a, b), (b - a).length
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        d = v.co.x > 0
        v.co = Vector((v.co.x * (dai + 0.24), v.co.y * (0.10 if d else 0.15), v.co.z * (0.10 if d else 0.19)))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.013, segments=1, affect="EDGES")
    k.them(bm, "go", M)
    t = -(dai / 2) + mp.NGAN                      # vị trí trục quay dọc theo tay đòn
    k.hop("xam", (0.26, 0.176, 0.205), (t, 0, 0), 0.012, M)
    truc_y(k, "kim_loai", 0.105, -0.17, 0.17, 0, 0, 28)
    k.hop("xam", (0.06, 0.168, 0.205), (-dai / 2 + 0.16, 0, 0), 0.008, M)
    truc_y(k, "kim_loai", 0.035, -0.31, 0.31, a.x, a.z, 16)
    # Dây quấn ở đầu dài
    for i in range(5):
        k.hop("cat", (0.03, 0.125, 0.125), (dai / 2 - 0.09 + 0.034 * i, 0, 0), 0.012, M)
    truc_y(k, "kim_loai", 0.018, -0.12, 0.12, b.x, b.z, 12)
    return k.xong(MAY)


def hop_doi_trong(chot):
    """Thùng gỗ treo vào đầu ngắn, bên trong có các quả cân. Gốc toạ độ ở chốt treo."""
    k = Khoi("hop_doi_trong")
    r, s, tren, day = 0.27, 0.23, -0.43, -0.93     # nửa dài, nửa rộng, mép trên, đáy
    for y in (-s - 0.035, s + 0.035):
        k.hop("kim_loai", (0.075, 0.022, 0.66), (0, y, -0.3), 0.008)
        truc_y(k, "xam", 0.06, y - 0.018, y + 0.018, 0, 0, 20)
        truc_y(k, "xam", 0.045, y - 0.018, y + 0.018, 0, -0.56, 16)
    k.hop("nau", (2 * r - 0.02, 2 * s - 0.02, 0.05), (0, 0, day + 0.025), 0)
    cao = (tren - day) / 3
    for i in range(3):
        z = day + cao * (i + 0.5)
        mau = ("go", "go_sang", "go")[i]
        for d in (-1, 1):
            k.hop(mau, (2 * r, 0.035, cao - 0.008), (0, d * (s - 0.018), z), 0.007)
            k.hop(mau, (0.035, 2 * s - 0.07, cao - 0.008), (d * (r - 0.018), 0, z), 0.007)
    for dx in (-1, 1):                              # nẹp góc
        for dy in (-1, 1):
            k.hop("xam", (0.07, 0.012, tren - day + 0.01), (dx * (r - 0.03), dy * (s + 0.004), (tren + day) / 2), 0.003)
            k.hop("xam", (0.012, 0.07, tren - day + 0.01), (dx * (r + 0.004), dy * (s - 0.03), (tren + day) / 2), 0.003)
    for x, y, q in ((-0.13, -0.09, 0.085), (0.1, -0.1, 0.095), (-0.02, 0.1, 0.095), (0.16, 0.09, 0.07), (-0.17, 0.1, 0.065)):
        h = q * 2.2
        z = tren - 0.13
        k.tien("xam", [(0, z - 0.2), (q, z - 0.2), (q, z + h * 0.5), (q * 0.8, z + h * 0.62), (q * 0.35, z + h * 0.66),
                       (q * 0.3, z + h * 0.78), (q * 0.5, z + h * 0.84), (q * 0.5, z + h * 0.98), (0, z + h)], (x, y, 0), 20)
    return k.xong(xz(chot))


def day_nem(dau, dan):
    """Hai sợi dây và túi da ôm viên đạn. Gốc toạ độ ở đầu tay đòn."""
    k = Khoi("day_nem")
    d = xz(dan) - xz(dau)
    w = d.normalized()
    ngang = Vector((0, 1, 0))
    tren = w.cross(ngang)
    H = Matrix((tren, ngang, w)).transposed().to_4x4()
    tui = DAT(d) @ H
    # Túi: nửa chỏm cầu ôm phía sau viên đạn, có bề dày
    q1, q2 = R_DAN + 0.006, R_DAN + 0.02
    goc = [math.radians(a) for a in range(0, 91, 10)]
    bien = [(q2 * sin(a), q2 * cos(a)) for a in goc] + [(q1 * sin(a), q1 * cos(a)) for a in goc[::-1]]
    k.tien("nau", bien, canh=28, M=tui)
    for y in (-1, 1):
        a = Vector((0, y * 0.1, 0))
        b = d + ngang * y * (R_DAN + 0.013)
        k.tien("cat", [(0, 0), (0.013, 0), (0.013, (b - a).length), (0, (b - a).length)], canh=8,
               M=DAT(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4())
        k.tien("cat", [(0, -0.03), (0.028, -0.012), (0.028, 0.012), (0, 0.03)], tuple(a), 12)
        k.tien("cat", [(0, -0.03), (0.026, -0.012), (0.026, 0.012), (0, 0.03)], tuple(b), 12)
    return k.xong(xz(dau))


def vien_dan(vt):
    """Đạn xốp vàng, hai đường chỉ cam để thấy bóng lăn."""
    k = Khoi("vien_dan")
    n = 20
    k.tien("vang", [(R_DAN * sin(pi * i / n), -R_DAN * cos(pi * i / n)) for i in range(n + 1)], canh=36)
    for M in (Matrix(), Matrix.Rotation(pi / 2, 4, "X")):
        q = R_DAN + 0.002
        k.tien("cam", [(q * cos(a), q * sin(a)) for a in (-0.09, -0.03, 0.03, 0.09)], canh=36, M=M)
    return k.xong(vt)


# ---------- Bia, thước, sân ----------
def bia(tam):
    k = Khoi("bia")
    M = DAT(tam) @ HUONG_BIA.to_track_quat("Z", "Y").to_matrix().to_4x4()
    vong = (("vang", 0.13), ("do", 0.27), ("xanh_nhat", 0.40), ("trang", 0.52), ("xanh_duong", 0.64), ("trang", 0.75))
    trong = 0.0
    for mau, r in vong:
        k.tien(mau, [(trong, 0), (r, 0)], canh=56, M=M)
        trong = r
    k.tien("go", [(0.75, -0.02), (0.75, 0.035), (0.77, 0.05), (0.83, 0.05), (0.85, 0.035), (0.85, -0.1), (0.83, -0.115), (0, -0.115)],
           canh=56, M=M)
    ngang = Vector((0, 0, 1)).cross(HUONG_BIA).normalized()
    lui = -Vector((HUONG_BIA.x, HUONG_BIA.y, 0)).normalized()
    for s in (-1, 1):
        a = tam + ngang * s * 0.42 + lui * 0.16 + Vector((0, 0, 0.35))
        b = tam + ngang * s * 0.66 - lui * 0.16
        thanh(k, a, (b.x, b.y, 0.02), 0.09, 0.09)
    a, b = tam + lui * 0.2 + Vector((0, 0, 0.4)), tam + lui * 0.95
    thanh(k, a, (b.x, b.y, 0.02), 0.09, 0.09)
    a = tam + lui * 0.14 + Vector((0, 0, -0.45))
    thanh(k, a - ngang * 0.62, a + ngang * 0.62, 0.07, 0.08, "go_sang")
    return k.xong()


def vach_do(x0, x_bia):
    """Thước gỗ dưới đất: 22 vạch, vạch dài mỗi 5. Vạch số 20 thẳng hàng với bia.

    Dài hơn nữa thì đầu thước thò ra ngoài lối cát."""
    k = Khoi("vach_do")
    o = (x_bia - x0) / 20
    so = 22
    dai, y, r = o * so + 0.16, -1.9, 0.5
    k.hop("go_sang", (dai, r, 0.07), (x0 + o * so / 2, y, 0.035), 0.012)
    for i in range(so + 1):
        lon = i % 5 == 0
        h = 0.26 if lon else 0.13
        k.hop("den", (0.03 if lon else 0.016, h, 0.006), (x0 + o * i, y + r / 2 - 0.03 - h / 2, 0.0725), 0)
    k.hop("do", (0.036, r - 0.04, 0.007), (x0 + o * 20, y, 0.073), 0)
    return k.xong()


def san_ban():
    """Bãi cỏ có lối cát, cây và bụi ở phía sau, vài hòn sỏi."""
    rd = random.Random(8)
    k = Khoi("san_ban")

    def mang(mau, a, b, tam, z1, z2, lech, mu, n=96):
        d = []
        for i in range(n):
            t = 2 * pi * i / n
            c, s = cos(t), sin(t)
            q = (abs(c) ** mu + abs(s) ** mu) ** (-1 / mu) * (1 + lech * (sin(3 * t + 1) + 0.6 * sin(5 * t + 2) + 0.35 * sin(9 * t)))
            d.append((tam[0] + a * q * c, tam[1] + b * q * s))
        bm = bmesh.new()
        co = 0.03
        vs = [[bm.verts.new((tam[0] + (x - tam[0]) * f, tam[1] + (y - tam[1]) * f, z)) for x, y in d]
              for f, z in ((1, z1), (1, z2 - co * 0.5), (1 - co * 0.12, z2))]
        for p, q in zip(vs, vs[1:]):
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((p[i], p[j], q[j], q[i]))
        bm.faces.new(vs[-1])
        bm.faces.new(vs[0][::-1])
        k.them(bm, mau)
    mang("dat", 4.92, 3.72, (0, 0.4), -0.3, -0.12, 0.006, 7)
    mang("co", 4.97, 3.77, (0, 0.4), -0.12, -0.012, 0.006, 7)
    mang("cat", 4.7, 2.1, (0.05, -0.75), -0.03, 0.0, 0.02, 4.5)
    # Bụi và cây
    for x, y, r in ((-3.3, 3.2, 0.42), (-1.2, 3.5, 0.36), (1.3, 3.45, 0.4), (3.6, 2.75, 0.34)):
        bui = [((x + rd.uniform(-r, r), y + rd.uniform(-0.2, 0.2), r * 0.45), r * rd.uniform(0.6, 0.85)) for _ in range(4)]
        la_cay(k, bui, rd, 95, 0.085)
    # Khóm cỏ
    for _ in range(80):
        x = rd.uniform(-4.4, 4.4)
        y = rd.uniform(1.6, 3.85) if rd.random() < 0.75 else rd.uniform(-3.15, -3.0)
        bm = bmesh.new()
        for _ in range(7):
            g, ng, h = rd.uniform(0, 2 * pi), rd.uniform(0.02, 0.08), rd.uniform(0.1, 0.2)
            c = Vector((x + rd.uniform(-0.04, 0.04), y + rd.uniform(-0.04, 0.04), -0.015))
            t = Vector((-sin(g), cos(g), 0)) * 0.014
            bm.faces.new([bm.verts.new(p) for p in (c - t, c + t, c + Vector((cos(g) * ng, sin(g) * ng, h)))])
        k.them(bm, rd.choice(("la_sang", "la_dam")))
    for _ in range(26):
        x, y = rd.uniform(-4.4, 4.4), rd.choice((rd.uniform(-2.65, -2.35), rd.uniform(0.95, 1.2)))
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rd.uniform(0.035, 0.08))
        for v in bm.verts:
            v.co = Vector((v.co.x * 1.3, v.co.y, v.co.z * 0.6)) * rd.uniform(0.88, 1.1)
        k.them(bm, rd.choice(("xam_nhat", "xam", "da_nau")), DAT((x, y, 0.01)))
    goc = luoi_cay(random.Random(7)).xong(muot=25)
    for x, y, tl, g in ((-4.05, 2.55, 1.15, 0.4), (0.15, 3.35, 1.0, 2.2), (4.0, 3.45, 1.1, 4.0)):
        me = goc.data.copy()
        me.transform(DAT((x, y, -0.02)) @ Matrix.Rotation(g, 4, "Z") @ Matrix.Scale(tl, 4))
        for m in goc.data.materials:
            ten = m.name.removeprefix("mau_")
            if ten not in k.mau:
                k.mau.append(ten)
        for f in me.polygons:
            f.material_index = k.mau.index(goc.data.materials[f.material_index].name.removeprefix("mau_"))
        k.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    luoi = goc.data
    bpy.data.objects.remove(goc)
    bpy.data.meshes.remove(luoi)
    return k.xong(muot=30)


# ---------- Hoạt ảnh ----------
def nay(p, v, giay):
    """Viên đạn xốp bật khỏi bia, rơi xuống, nảy vài cái rồi dừng."""
    n = HUONG_BIA
    vao = v.dot(n)                                  # xốp mềm: bật ra chậm, trượt dọc mặt bia cũng chậm lại
    v = (v - n * vao) * 0.2 - n * vao * 0.16
    ra, dt, xoay = [], mp.BUOC, 0.0
    for _ in range(int(giay / dt) + 2):
        v.z -= mp.G * dt
        p = p + v * dt
        if p.z < R_DAN:
            p.z = R_DAN
            v.z = -v.z * 0.45 if v.z < -0.5 else 0.0
            v.x *= 0.6 if v.z else 1 - 3.5 * dt
            v.y *= 0.6 if v.z else 1 - 3.5 * dt
        xoay += v.x * dt / R_DAN
        ra.append((p.copy(), xoay))
    return ra


def quy_dao():
    """Danh sách theo khung hình: (góc ba khớp, vị trí đạn, góc lăn của đạn)."""
    r = mp.nem()
    het = (HET - CHO) / 24 / CHAM
    sau = mp.sau_khi_nem(r["q"], r["v"], het - r["toi"])
    v = Vector((r["u"][0], 0, r["u"][1] - mp.G * r["bay"]))
    cham = xz(mp.BIA)
    roi = nay(cham.copy(), v, het - r["toi"] - r["bay"])
    ra = []
    for f in range(KHUNG_DAU, HET + 1):
        t = max(0.0, (f - CHO) / 24 / CHAM)
        i = round(t / mp.BUOC)
        n = len(r["goc"]) - 1
        q = r["goc"][i] if i <= n else sau[min(i - n - 1, len(sau) - 1)]
        s = t - r["toi"]
        if i <= n:
            p, g = xz(mp.vi_tri(q)[1]), 0.0
        elif s < r["bay"]:
            p, g = xz(r["p"] + r["u"] * s) - Vector((0, 0, mp.G * s * s / 2)), 3.0 * s
        else:
            p, g = roi[min(round((s - r["bay"]) / mp.BUOC), len(roi) - 1)]
            g += 3.0 * r["bay"]
        ra.append((q, p, g))
    print(f"Rời dây ở khung {CHO + r['toi'] * CHAM * 24:.0f}, trúng bia ở khung {CHO + (r['toi'] + r['bay']) * CHAM * 24:.0f}")
    return ra


def ban(don, hop, day, dan):
    dau, duong = mp.GOC_DAU, quy_dao()
    for f, (q, p, g) in enumerate(duong, KHUNG_DAU):
        a = [-(q[i] - dau[i]) for i in range(3)]           # quay quanh trục Y của Blender ngược dấu
        d, _, chot = mp.vi_tri(q)
        for o, vt, goc in ((don, MAY, a[0]), (hop, xz(chot), a[2]), (day, xz(d), a[1]), (dan, p, g)):
            o.location, o.rotation_euler = vt, (0, goc, 0)
            o.keyframe_insert("rotation_euler", frame=f)
            if o is not don:
                o.keyframe_insert("location", frame=f)
    for o in (don, hop, day, dan):
        ad = o.animation_data
        ac, khe = ad.action, ad.action_slot
        ac.name = "ban_" + o.name
        for lop in ac.layers:
            for dai in lop.strips:
                for tui in dai.channelbags:
                    for fc in tui.fcurves:
                        for k in fc.keyframe_points:
                            k.interpolation = "LINEAR"
        track = ad.nla_tracks.new()
        track.name = "ban"
        dai = track.strips.new("ban", KHUNG_DAU, ac)
        dai.action_slot = khe
        ad.action = None
    q0 = duong[0]
    don.rotation_euler = hop.rotation_euler = day.rotation_euler = dan.rotation_euler = (0, 0, 0)
    d, _, chot = mp.vi_tri(q0[0])
    hop.location, day.location, dan.location = xz(chot), xz(d), q0[1]


def main():
    canh = bpy.context.scene
    if canh.objects:
        raise SystemExit("Hãy mở blender/mau/mau.blend (file trống) rồi chạy script này")
    dau, dan0, chot = mp.vi_tri(mp.GOC_DAU)
    san_ban()
    khung_do()
    bia(xz(mp.BIA) - HUONG_BIA * R_DAN)
    vach_do(-0.55, float(mp.BIA[0]))
    ban(tay_don(dau, chot), hop_doi_trong(chot), day_nem(dau, dan0), vien_dan(xz(dan0)))

    canh.frame_end = HET
    canh.frame_set(KHUNG_DAU)
    bpy.context.preferences.filepaths.save_version = 0
    dich = str(THU_MUC / "lop8.blend")
    bpy.ops.wm.save_as_mainfile(filepath=dich, compress=True)
    print("Đã tạo:", dich)


main()
