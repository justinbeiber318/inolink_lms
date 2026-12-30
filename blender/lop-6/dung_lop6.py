"""Dựng bài lớp 6 – Mô hình tế bào thực vật. Chạy lại ra cùng kết quả và GHI ĐÈ lop6.blend.

blender blender/mau/mau.blend --background --python blender/lop-6/dung_lop6.py

Theo anh-minh-hoa/lop-6: tế bào mở nắp, đủ 6 thành phần, mỗi thành phần một vật thể.
Vài bào quan khác (màu cam, vàng) chỉ để tế bào chất sinh động, gộp luôn trong te_bao_chat.
"""
from math import atan2, cos, exp, pi, radians, sin, sqrt
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector, noise

THU_MUC = Path(__file__).resolve().parent
N = 240                                 # số cạnh quanh tế bào
CAO, MAT = 1.5, 1.18                    # mép thành tế bào, mặt tế bào chất
KHUNG_DAU, HET = 1, 229

# Vị trí các thành phần trong tế bào
NHAN = (Vector((-0.85, 0.62, 1.2)), 0.86)
KHONG_BAO = Vector((1.12, 0.42, 1.2))
LUC_LAP = [(-1.95, -0.62, 75), (-1.02, -1.52, -28), (0.42, -1.72, 8), (1.72, -1.28, 42), (0.12, 1.98, 4)]
LL = Vector((0.62, 0.37, 0.27))         # bán trục của một lục lạp


# ---------- Công cụ ----------
class Khoi:
    """Gom nhiều mảnh, nhiều vật liệu thành một vật thể."""

    def __init__(self, *mau):
        self.bm, self.mau = bmesh.new(), list(mau)

    def luoi(self, vong, mau=0, kin_u=True, kin_v=False):
        """Nối các vòng điểm thành mặt lưới. vong: danh sách các vòng, cùng số điểm."""
        v = [[self.bm.verts.new(p) for p in w] for w in vong]
        m = len(v[0])
        cap = list(zip(v, v[1:])) + ([(v[-1], v[0])] if kin_v else [])
        for a, b in cap:
            for i in range(m if kin_u else m - 1):
                j = (i + 1) % m
                self.bm.faces.new((a[i], a[j], b[j], b[i])).material_index = mau
        return v

    def mat(self, diem, mau=0):
        self.bm.faces.new([d if isinstance(d, bmesh.types.BMVert) else self.bm.verts.new(d) for d in diem]).material_index = mau

    def cau(self, tam, ban, mau=0, u=16, v=10, xoay=0.0):
        """Khối bầu dục. ban: bán trục (x, y, z)."""
        m = Matrix.Translation(tam) @ Matrix.Rotation(xoay, 4, "Z") @ Matrix.Diagonal((*ban, 1))
        r = bmesh.ops.create_uvsphere(self.bm, u_segments=u, v_segments=v, radius=1, matrix=m)
        for f in {f for w in r["verts"] for f in w.link_faces}:
            f.material_index = mau

    def dia(self, m, r, day, mau=0, canh=16):
        """Đồng xu bo mép, đặt theo ma trận m, gốc ở mặt đáy."""
        b = min(day, r) * 0.3
        v = self.luoi([[m @ Vector((q * cos(2 * pi * i / canh), q * sin(2 * pi * i / canh), z)) for i in range(canh)]
                       for q, z in ((r, 0), (r, day - b), (r - b, day))], mau)
        self.mat(v[-1], mau)

    def xong(self, ten, goc=(0, 0, 0), sac=35):
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        goc = Vector(goc)
        for v in self.bm.verts:
            v.co -= goc
        me = bpy.data.meshes.new(ten)
        self.bm.to_mesh(me)
        self.bm.free()
        me.shade_smooth()
        me.set_sharp_from_angle(angle=radians(sac))
        for m in self.mau:
            me.materials.append(bpy.data.materials["mau_" + m])
        o = bpy.data.objects.new(ten, me)
        o.location = goc
        bpy.context.scene.collection.objects.link(o)
        return o


# ---------- Dáng tế bào ----------
def ban_kinh(t):
    """Mặt trong của thành tế bào: lục giác bo góc, hơi lệch cho tự nhiên."""
    k = (t % (pi / 3)) - pi / 6
    luc_giac = 2.62 / cos(k)
    tron = 2.86
    return (luc_giac * 0.72 + tron * 0.28) * (1 + 0.025 * sin(t * 2 + 0.6) + 0.015 * sin(t * 3 + 2))


def vien(lui, z, goc=0.0):
    """Một vòng quanh tế bào, lùi vào `lui` mét. goc: độ nhô ra của gân ở 6 góc."""
    ra = []
    for i in range(N):
        t = 2 * pi * i / N
        k = (t + pi / 6) % (pi / 3) - pi / 6          # 0 tại góc lục giác
        r = ban_kinh(t) - lui + goc * exp(-(k / 0.105) ** 4)
        ra.append((r * cos(t), r * sin(t), z))
    return ra


def thanh_te_bao():
    """Thành dày, có gân ở 6 góc (chỗ giáp tế bào bên cạnh) và các lỗ nhỏ."""
    k = Khoi("vo_te_bao", "vo_te_bao_sang", "la_dam")
    g = 0.42
    v = k.luoi([vien(-0.24, 0, g), vien(-0.28, 0.05, g), vien(-0.28, CAO - 0.06, g), vien(-0.23, CAO, g)])
    w = k.luoi([vien(-0.23, CAO, g), vien(-0.05, CAO, g * 0.35), vien(0, CAO - 0.05)], 1)
    u = k.luoi([vien(0, CAO - 0.05), vien(0, 0.14)], 1)
    k.mat(u[-1], 1)
    k.mat(v[0][::-1])
    # Lỗ nhỏ trên thành: đĩa sẫm màu, viền nổi
    for canh in range(6):
        for lech, z, r in ((-0.27, 0.95, 0.1), (0.05, 0.52, 0.13), (0.3, 1.02, 0.085), (-0.17, 0.36, 0.07)):
            t = canh * pi / 3 + pi / 6 + lech * (1 if canh % 2 else -1)
            r0 = ban_kinh(t) + 0.28
            d = 0.01
            phap = Vector((ban_kinh(t + d) * sin(t + d) - ban_kinh(t - d) * sin(t - d),
                           -(ban_kinh(t + d) * cos(t + d) - ban_kinh(t - d) * cos(t - d)), 0)).normalized()
            m = Matrix.Translation(Vector((r0 * cos(t), r0 * sin(t), z)) - phap * 0.03) @ phap.to_track_quat("Z", "Y").to_matrix().to_4x4()
            k.dia(m, r * 1.3, 0.048, 0, 20)
            k.dia(m, r, 0.054, 2, 20)
    return k.xong("thanh_te_bao")


def mang_te_bao():
    """Lớp màng mỏng như cái khay, nằm sát trong thành, mép hơi cao hơn để nhìn thấy."""
    k = Khoi("hong")
    k0, d = 0.02, 0.1
    z = CAO + 0.05
    v = k.luoi([vien(k0 + 0.05, 0.16), vien(k0, 0.21), vien(k0, z - 0.04), vien(k0 + 0.03, z), vien(k0 + d - 0.03, z),
                vien(k0 + d, z - 0.04), vien(k0 + d, 0.3), vien(k0 + d + 0.06, 0.24)])
    k.mat(v[0][::-1])
    k.mat(v[-1])
    return k.xong("mang_te_bao", (0, 0, 0.16))


def tim_khong_bao(n):
    """Đường tâm cong như hạt đậu, kèm bán kính từng chỗ."""
    for i in range(n + 1):
        s = i / n * 2 - 1
        a = s * 1.12                                   # cong quanh tâm ở phía -X
        p = KHONG_BAO + Vector((1.0 * (cos(a) - 1) + 0.16, 1.02 * sin(a) * 1.15, 0))
        yield p, 0.75 * sqrt(max(0.0, 1 - abs(s) ** 2.6)) * (1 + 0.10 * s), a


def day_bao_quan(x, y):
    """Chỗ lõm trong tế bào chất để đặt nhân, không bào, lục lạp. Lõm nông hơn vật một chút để mép khít."""
    def lom(q2, sau):
        return MAT - sau * max(0.0, 1 - q2 / 0.82) ** 0.8

    thap = MAT
    c, r = NHAN
    thap = min(thap, lom(((x - c.x) ** 2 + (y - c.y) ** 2) / r ** 2, 0.72))
    p, r, _ = min(KHONG_BAO_TIM, key=lambda t: (x - t[0].x) ** 2 + (y - t[0].y) ** 2)
    if r > 0.1:
        thap = min(thap, lom(((x - p.x) ** 2 + (y - p.y) ** 2) / r ** 2, 0.72 * r))
    for lx, ly, g in LUC_LAP:
        g = radians(g)
        dx, dy = x - lx, y - ly
        a, b = dx * cos(g) + dy * sin(g), -dx * sin(g) + dy * cos(g)
        thap = min(thap, lom((a / LL.x) ** 2 + (b / LL.y) ** 2, 0.2))
    return thap


def te_bao_chat():
    """Khối thạch, mặt trên có sẵn chỗ lõm cho nhân, không bào và lục lạp. Kèm vài bào quan nhỏ."""
    k = Khoi("te_bao_chat", "luoi_noi_chat", "vang", "cam", "tim_nhat")
    lui = 0.135
    ngoai = vien(lui, 0)
    vong = []
    VONG = 58
    for j in range(1, VONG + 1):
        q = j / VONG
        w = []
        for x, y, _ in ngoai:
            x, y = x * q, y * q
            z = day_bao_quan(x, y)
            z += 0.035 * noise.noise(Vector((x * 1.1, y * 1.1, 3))) * (1 if z > MAT - 0.01 else 0)
            z += 0.07 * max(0, (q - 0.93) / 0.07) ** 2     # hơi dâng ở mép như chất lỏng
            w.append((x, y, z))
        vong.append(w)
    v = k.luoi(vong)
    k.mat(v[0])
    d = k.luoi([vong[-1], vien(lui, 0.32), vien(lui + 0.06, 0.26)])
    k.mat(d[-1][::-1])

    # Dải uốn lượn bên cạnh nhân
    for i, r in enumerate((1.03, 1.19, 1.35)):
        a0, a1 = radians(112 + 7 * i), radians(214 - 5 * i)
        m, w = 44, []
        for s in range(m + 1):
            a = a0 + (a1 - a0) * s / m
            rr = r + 0.035 * sin(a * 16 + i)
            day = 0.045 * sqrt(max(0.02, 1 - abs(2 * s / m - 1) ** 8))
            z1 = MAT + 0.30 - 0.05 * i
            w.append([NHAN[0].xy.to_3d() + Vector(((rr + e) * cos(a), (rr + e) * sin(a), z)) for e, z in
                      ((-day, MAT - 0.1), (-day, z1 - 0.03), (-day * 0.4, z1), (day * 0.4, z1), (day, z1 - 0.03), (day, MAT - 0.1))])
        k.luoi(w, 1)
        k.mat(w[0], 1)
        k.mat(w[-1], 1)
    # Chồng túi dẹt cong
    for i in range(4):
        m, w = 22, []
        dai = 0.42 - 0.05 * abs(i - 1)
        for s in range(m + 1):
            q = 2 * s / m - 1
            p = Vector((-0.22 + dai * q, -0.62 - 0.115 * i + 0.16 * q * q, 0))
            day = 0.036 + 0.022 * abs(q) ** 4
            if s in (0, m):
                day *= 0.4
            z1 = MAT + 0.17
            w.append([p + Vector((0, e, z)) for e, z in
                      ((-day, MAT - 0.1), (-day, z1 - 0.03), (-day * 0.4, z1), (day * 0.4, z1), (day, z1 - 0.03), (day, MAT - 0.1))])
        k.luoi(w, 3)
        k.mat(w[0], 3)
        k.mat(w[-1], 3)
    # Hạt nhỏ
    for x, y, g in ((-1.42, 1.72, 30), (0.45, -1.05, -15), (2.32, -0.45, 80), (-2.25, 0.55, 95)):
        k.cau((x, y, MAT + 0.02), (0.2, 0.105, 0.1), 2, 18, 10, radians(g))
    for x, y, r in ((-0.55, -1.0, .05), (0.3, -0.68, .06), (-1.75, -1.35, .055), (1.25, 1.88, .06), (-0.75, 1.95, .05), (2.05, .95, .05),
                    (-0.15, -2.2, .05), (1.1, -1.95, .055), (-2.4, 0.1, .045), (0.12, 1.42, .05), (-1.4, -0.95, .045), (2.25, -.75, .05)):
        k.cau((x, y, MAT + 0.015), (r, r, r), 4, 12, 8)
    return k.xong("te_bao_chat", (0, 0, 0.26))


# ---------- Bào quan ----------
def nhan():
    """Quả cầu cắt một góc phía người xem, lộ lớp vỏ, bên trong và hạt nhân nhỏ."""
    k = Khoi("tim", "tim_nhat", "tim")
    c, r = NHAN
    trong = r - 0.075
    a0, a1 = radians(-128), radians(-18)               # phần bị cắt, chỉ ở nửa trên
    U, V = 64, 32

    def diem(a, b, q):
        return c + Vector((q * cos(b) * cos(a), q * cos(b) * sin(a), q * sin(b)))
    # Nửa dưới đủ vòng, nửa trên thiếu một góc
    k.luoi([[diem(2 * pi * i / U, -pi / 2 + pi / 2 * j / V, r) for i in range(U)] for j in range(V + 1)][1:], 0)
    k.mat([diem(2 * pi * i / U, -pi / 2 + pi / 2 / V, r) for i in range(U)][::-1], 0)
    m = 46
    goc = [a1 + (a0 + 2 * pi - a1) * i / m for i in range(m + 1)]
    k.luoi([[diem(a, pi / 2 * j / V, r) for a in goc] for j in range(V + 1)], 0, kin_u=False)
    # Hai mặt cắt đứng và một mặt cắt nằm: viền đậm rồi tới phần nhạt
    for a in (a0, a1):
        k.luoi([[diem(a, pi / 2 * j / V, q) for j in range(V + 1)] for q in (r, trong)], 0, kin_u=False)
        k.mat([c] + [diem(a, pi / 2 * j / V, trong) for j in range(V + 1)], 1)
    cung = [a0 + (a1 - a0) * i / 24 for i in range(25)]
    k.luoi([[diem(a, 0, q) for a in cung] for q in (r, trong)], 0, kin_u=False)
    k.mat([c] + [diem(a, 0, trong) for a in cung], 1)
    k.cau(c + Vector((0.10 * cos((a0 + a1) / 2), 0.10 * sin((a0 + a1) / 2), 0.08)), (0.31, 0.31, 0.31), 2, 32, 20)
    # Lỗ nhỏ trên vỏ
    vang = pi * (3 - sqrt(5))
    for i in range(46):
        z = 1 - 2 * (i + 0.5) / 46
        a = (i * vang) % (2 * pi)
        lech = (a - a0) % (2 * pi)
        if z > -0.12 and (lech < a1 - a0 + 0.2 or lech > 2 * pi - 0.2):
            continue
        h = Vector((sqrt(1 - z * z) * cos(a), sqrt(1 - z * z) * sin(a), z))
        k.dia(Matrix.Translation(c + h * (r - 0.02)) @ h.to_track_quat("Z", "Y").to_matrix().to_4x4(), 0.05, 0.03, 1, 12)
    return k.xong("nhan", c)


KHONG_BAO_TIM = list(tim_khong_bao(240))        # dày để chỗ lõm không bị gợn


def khong_bao():
    """Túi nước lớn trong suốt, dáng hạt đậu."""
    k = Khoi("khong_bao")
    vong = []
    for p, r, a in tim_khong_bao(30):
        ngang = Vector((cos(a), sin(a) * 0.9, 0)).normalized()
        r = max(r, 0.0)
        vong.append([p + ngang * (r * cos(2 * pi * i / 40)) + Vector((0, 0, 0.8 * r * sin(2 * pi * i / 40))) for i in range(40)])
    k.luoi(vong)
    return k.xong("khong_bao", KHONG_BAO, 80)


def luc_lap():
    """Năm lục lạp mở nắp, bên trong là các chồng đĩa."""
    k = Khoi("la_dam", "xanh_la", "vo_te_bao_sang")
    U, V = 40, 10
    for lx, ly, g in LUC_LAP:
        m = Matrix.Translation((lx, ly, 1.22)) @ Matrix.Rotation(radians(g), 4, "Z")

        def vong(q, z, h=0.0):
            return [m @ Vector((q * LL.x * cos(2 * pi * i / U) + h * cos(2 * pi * i / U),
                                q * LL.y * sin(2 * pi * i / U) + h * sin(2 * pi * i / U), z)) for i in range(U)]
        ngoai = [vong(cos(b), LL.z * sin(b)) for b in (-pi / 2 * (1 - j / V) for j in range(1, V + 1))]
        v = k.luoi(ngoai + [vong(1, 0.09), vong(1, 0.12, -0.02)], 1)
        k.mat(v[0][::-1], 1)
        w = k.luoi([vong(1, 0.12, -0.02), vong(1, 0.12, -0.05), vong(1, 0.09, -0.07), vong(1, -0.03, -0.08)], 1)
        k.mat(w[-1], 0)
        for x, y, n in ((-0.36, 0.0, 3), (-0.15, 0.13, 4), (-0.13, -0.14, 3), (0.11, 0.12, 3), (0.12, -0.14, 4), (0.36, 0.01, 3)):
            for i in range(n):
                k.dia(m @ Matrix.Translation((x, y, -0.03 + 0.058 * i)), 0.098, 0.047, 2, 14)
    return k.xong("luc_lap", (0, 0, 1.22))


# ---------- Hoạt ảnh ----------
def muot(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def thao_roi(cac_vat):
    """Bào quan ra trước, rồi tế bào chất, rồi màng. Dừng cho nhìn rồi về chỗ theo thứ tự ngược lại."""
    for i, (o, di) in enumerate(cac_vat):
        goc, di = o.location.copy(), Vector(di)
        for f in range(KHUNG_DAU, HET + 1):
            t = muot((f - 13 - 7 * i) / 48) - muot((f - 150 - 7 * (len(cac_vat) - 1 - i)) / 44)
            o.location = goc + di * t
            o.keyframe_insert("location", frame=f)
        o.location = goc
        ad = o.animation_data
        ac, khe = ad.action, ad.action_slot
        ac.name = "thao_roi_" + o.name
        for lop in ac.layers:
            for dai in lop.strips:
                for tui in dai.channelbags:
                    for fc in tui.fcurves:
                        for p in fc.keyframe_points:
                            p.interpolation = "LINEAR"
        track = ad.nla_tracks.new()
        track.name = "thao_roi"
        dai = track.strips.new("thao_roi", KHUNG_DAU, ac)
        dai.action_slot = khe
        ad.action = None


def main():
    canh = bpy.context.scene
    if canh.objects:
        raise SystemExit("Hãy mở blender/mau/mau.blend (file trống) rồi chạy script này")
    bpy.data.materials["mau_khong_bao"].use_backface_culling = True
    thanh_te_bao()
    mang, chat, n, kb, ll = mang_te_bao(), te_bao_chat(), nhan(), khong_bao(), luc_lap()
    thao_roi([(kb, (0.9, 0.2, 4.0)), (n, (-0.8, 0.2, 4.0)), (ll, (0, 0, 3.8)), (chat, (0, 0, 2.5)), (mang, (0, 0, 1.4))])

    canh.frame_end = HET
    canh.frame_set(KHUNG_DAU)
    bpy.context.preferences.filepaths.save_version = 0
    dich = str(THU_MUC / "lop6.blend")
    bpy.ops.wm.save_as_mainfile(filepath=dich, compress=True)
    print("Đã tạo:", dich)


main()
