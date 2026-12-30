"""Dựng bài lớp 6 – Mô hình tế bào thực vật. Chạy lại ra cùng kết quả và GHI ĐÈ lop6.blend.

blender blender/mau/mau.blend --background --python blender/lop-6/dung_lop6.py

Theo anh-minh-hoa/lop-6, làm theo kiểu mô hình giải phẫu trong sách sinh học: tế bào mở nắp, thành khoét
một ô phía trước, đủ 6 thành phần, mỗi thành phần một vật thể.
Vài bào quan khác (lưới nội chất, bộ máy Golgi, ti thể, ribôxôm) để tế bào chất giống thật, gộp trong te_bao_chat.
Màu = màu theo đỉnh (loang hai tông, tối ở khe) nhân với ảnh vân do script tự vẽ vào anh/.
"""
import random
from math import cos, exp, pi, radians, sin, sqrt
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

THU_MUC = Path(__file__).resolve().parent
N = 192                                 # số cạnh quanh tế bào chất
CAO, MAT = 1.5, 1.34                    # mép thành tế bào, mặt tế bào chất
DAY_THANH = 0.25
O_CAT = (radians(251), radians(289), 0.4)   # ô khoét trên thành: từ góc, tới góc, chừa lại cao bao nhiêu
LOM, DAY_LOM = 0.33, 0.45               # tế bào chất sau ô khoét lõm vào bao nhiêu, đáy chỗ lõm cao bao nhiêu
# Mặt đứng ở đáy chỗ lõm: x sang phải, y lên trên, z hướng ra phía trước
MAT_DUNG = Matrix(((1, 0, 0, 0), (0, 0, -1, -2.27), (0, 1, 0, 0), (0, 0, 0, 1)))
KHUNG_DAU, HET = 1, 229

# Vị trí các thành phần trong tế bào
NHAN = (Vector((-0.98, 0.52, MAT + 0.02)), 0.76)
KHONG_BAO = Vector((0.72, 0.02, MAT + 0.02))
KB_RONG = 0.88                          # nửa bề ngang không bào
LUC_LAP = [(-2.08, -0.62, 80), (-1.38, -1.62, -38), (1.28, -1.88, 30), (2.2, -0.42, 86), (2.02, 1.12, -58), (0.16, 2.15, -4)]
LL_DUNG = (-0.29, 0.98, 10)             # lục lạp quay mặt cắt ra ô khoét: x, cao, góc nghiêng
LL = Vector((0.50, 0.29, 0.24))         # bán trục của một lục lạp
TI_THE = [(-2.12, 0.62, 78, 1.0), (-0.5, -1.42, 24, 1.0), (1.98, -1.34, 58, 0.95), (2.13, 0.36, 88, 0.72)]
TT = Vector((0.25, 0.125, 0.12))

# Từng chất: (hai màu loang vào nhau, độ nhám, độ đục, ảnh vân, độ sâu vân)
CHAT = {
    "thanh": ("6E8B45", "4F6E33", 0.62, 1, "soi", 0.9),
    "thanh_cat": ("C9CDA6", "B1BA88", 0.55, 1, "soi", 0.5),
    "thanh_giua": ("7F9455", "6C8247", 0.6, 1, "soi", 0.4),
    "lo_thanh": ("33491F", "3E5526", 0.7, 1, None, 0),
    "mang": ("E0A48C", "D28F7C", 0.12, 0.2, None, 0),
    "te_bao_chat": ("D2DDB0", "B4C98E", 0.14, 1, "thach", 0.14),
    "ribo": ("8A6A4E", "9C7A58", 0.5, 1, None, 0),
    "luoi": ("CB8268", "B26A54", 0.42, 1, "hat", 0.3),
    "golgi": ("D8A85C", "C08B42", 0.38, 1, "min", 0.4),
    "ti_the": ("A84F2E", "8E3E26", 0.4, 1, "min", 0.5),
    "ti_the_trong": ("E2A985", "D08F6A", 0.45, 1, "hat", 0.4),
    "nhan_vo": ("75588F", "5C427A", 0.36, 1, "min", 0.35),
    "nhan_ria": ("C6AED3", "B497C6", 0.45, 1, None, 0),
    "nhan_trong": ("BBA0CA", "84659E", 0.5, 1, "hat", 0.55),
    "hach": ("5B3872", "472A5C", 0.42, 1, "hat", 0.8),
    "lo_nhan": ("3F2A57", "4A3264", 0.5, 1, None, 0),
    "ll_vo": ("4B7A33", "3B6428", 0.3, 1, "min", 0.5),
    "ll_ria": ("93B863", "7FA652", 0.35, 1, None, 0),
    "ll_nen": ("7DA04C", "668A3C", 0.45, 1, "hat", 0.6),
    "ll_dia": ("3F7A2C", "2F6322", 0.35, 1, None, 0),
    "khong_bao": ("4A9FE6", "2C7FD0", 0.03, 0.62, None, 0),
}
CO_VAN = {"soi": 1.1, "hat": 1.0, "min": 0.8, "thach": 2.2}   # một ô ảnh vân phủ bao nhiêu mét


# ---------- Vật liệu ----------
def ve_van(ten):
    """Vẽ ảnh vân lặp khít được: ảnh đậm nhạt và ảnh pháp tuyến. Lưu vào anh/."""
    m = 512
    rd = np.random.default_rng({"soi": 1, "hat": 2, "min": 3}[ten])
    fy, fx = np.meshgrid(np.fft.fftfreq(m) * m, np.fft.fftfreq(m) * m, indexing="ij")

    def loc(pho):
        a = np.fft.ifft2(np.fft.fft2(rd.standard_normal((m, m))) * pho).real
        return (a - a.mean()) / a.std()
    f = np.hypot(fx, fy)
    if ten == "soi":                                 # sợi xenlulôzơ đan chéo, chủ yếu nằm ngang
        cao = 0
        for g, dam in ((0.10, 1), (-0.16, 0.8), (0.5, 0.35)):
            doc, ngang = fx * cos(g) + fy * sin(g), -fx * sin(g) + fy * cos(g)
            cao = cao + dam * loc(np.exp(-(doc / 5) ** 2) * np.exp(-((np.abs(ngang) - 34) / 22) ** 2))
        cao = cao + 0.7 * loc(np.exp(-(f / 6) ** 2))
    elif ten == "hat":                               # hạt mịn lấm tấm
        cao = np.maximum(loc(np.exp(-((f - 42) / 16) ** 2)), 0.2) * 1.3 + 0.6 * loc(np.exp(-((f - 12) / 7) ** 2))
    else:                                            # gợn nhẹ như màng
        cao = loc(np.exp(-((f - 14) / 8) ** 2)) + 0.35 * loc(np.exp(-((f - 50) / 18) ** 2))
    cao = (cao - cao.mean()) / cao.std()
    dx, dy = (np.roll(cao, -1, 1) - np.roll(cao, 1, 1)) * 0.9, (np.roll(cao, -1, 0) - np.roll(cao, 1, 0)) * 0.9
    dai = np.sqrt(dx ** 2 + dy ** 2 + 1)
    pt = np.stack([-dx / dai, -dy / dai, 1 / dai], -1) * 0.5 + 0.5
    nhat = np.repeat(np.clip(0.84 + 0.075 * cao, 0.5, 1)[..., None], 3, 2)
    for duoi, mang in (("mau", nhat), ("noi", pt)):
        a = bpy.data.images.new(f"{ten}_{duoi}", m, m)
        a.pixels.foreach_set(np.concatenate([mang, np.ones((m, m, 1))], -1).astype(np.float32).ravel())
        a.file_format = "JPEG"
        (THU_MUC / "anh").mkdir(exist_ok=True)
        dich = THU_MUC / "anh" / f"{ten}_{duoi}.jpg"
        a.save(filepath=str(dich), quality=88)
        bpy.data.images.remove(a)


def vat_lieu(ten):
    vl = bpy.data.materials.get("te_bao_" + ten)
    if vl:
        return vl
    _, _, nham, duc, van, sau = CHAT[ten]
    vl = bpy.data.materials.new("te_bao_" + ten)
    vl.use_nodes = True
    cay = vl.node_tree
    n = next(n for n in cay.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Roughness"].default_value = nham
    n.inputs["Alpha"].default_value = duc
    dinh = cay.nodes.new("ShaderNodeVertexColor")
    dinh.layer_name = "mau"
    if van:
        def anh(duoi, so_lieu):
            t = cay.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(str(THU_MUC / "anh" / f"{'min' if van == 'thach' else van}_{duoi}.jpg"), check_existing=True)
            if not t.image.packed_file:
                t.image.pack()
            if so_lieu:
                t.image.colorspace_settings.name = "Non-Color"
            return t.outputs["Color"]
        tron = cay.nodes.new("ShaderNodeMix")
        tron.data_type, tron.blend_type = "RGBA", "MULTIPLY"
        tron.inputs["Factor"].default_value = 1
        vao = [i for i in tron.inputs if i.type == "RGBA"]
        if van == "thach":                           # thạch chỉ gợn nhẹ, không lấm tấm
            cay.nodes.remove(tron)
            cay.links.new(dinh.outputs["Color"], n.inputs["Base Color"])
        else:
            cay.links.new(anh("mau", False), vao[0])
            cay.links.new(dinh.outputs["Color"], vao[1])
            cay.links.new(next(o for o in tron.outputs if o.type == "RGBA"), n.inputs["Base Color"])
        pt = cay.nodes.new("ShaderNodeNormalMap")
        pt.inputs["Strength"].default_value = sau
        cay.links.new(anh("noi", True), pt.inputs["Color"])
        cay.links.new(pt.outputs["Normal"], n.inputs["Normal"])
    else:
        cay.links.new(dinh.outputs["Color"], n.inputs["Base Color"])
    if ten == "te_bao_chat":
        # Trong như thạch. Dùng truyền sáng thay cho Alpha để web vẽ đúng thứ tự với màng ở phía sau
        n.inputs["Transmission Weight"].default_value = 0.5
    vl.use_backface_culling = True
    if duc < 1:
        vl.surface_render_method = "BLENDED"
    return vl


def tuyen_tinh(hex_):
    c = np.array([int(hex_[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


HUONG = []                                           # các tia dò khe khuất, rải đều nửa cầu
for _i in range(20):
    _z = sqrt((_i + 0.5) / 20)
    HUONG.append(Vector((sqrt(1 - _z * _z) * cos(_i * 2.39996), sqrt(1 - _z * _z) * sin(_i * 2.39996), _z)))


def do_khuat(me, bo=(), xa=0.4):
    """Độ khuất sáng của từng đỉnh, 1 là thoáng. Chỉ tính với chính vật đó vì lúc tháo rời các vật tách nhau."""
    cay = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices[:] for p in me.polygons if p.material_index not in bo])
    ra = []
    for v in me.vertices:
        q = v.normal.to_track_quat("Z", "Y")
        goc, tong = v.co + v.normal * 0.004, 0.0
        for h in HUONG:
            cach = cay.ray_cast(goc, q @ h, xa)[3]
            if cach is not None:
                tong += 1 - cach / xa
        ra.append(1 - tong / len(HUONG))
    return ra


# ---------- Công cụ ----------
class Khoi:
    """Gom nhiều mảnh, nhiều chất thành một vật thể."""

    def __init__(self, *chat):
        self.bm, self.chat = bmesh.new(), list(chat)

    def so(self, chat):
        return self.chat.index(chat)

    def luoi(self, vong, chat, kin_u=True):
        """Nối các vòng điểm thành mặt lưới. chat: tên một chất, hoặc danh sách chất cho từng dải."""
        v = [[self.bm.verts.new(p) for p in w] for w in vong]
        m = len(v[0])
        for k, (a, b) in enumerate(zip(v, v[1:])):
            c = self.so(chat if isinstance(chat, str) else chat[k])
            for i in range(m if kin_u else m - 1):
                j = (i + 1) % m
                self.bm.faces.new((a[i], a[j], b[j], b[i])).material_index = c
        return v

    def mat(self, diem, chat):
        self.bm.faces.new([d if isinstance(d, bmesh.types.BMVert) else self.bm.verts.new(d) for d in diem]).material_index = self.so(chat)

    def cau(self, tam, r, chat, u=16, v=10, go=0.0):
        """Quả cầu. go: độ gồ ghề."""
        kq = bmesh.ops.create_uvsphere(self.bm, u_segments=u, v_segments=v, radius=r, matrix=Matrix.Translation(tam))
        for w in kq["verts"]:
            if go:
                w.co += (w.co - Vector(tam)).normalized() * go * noise.noise(w.co * 6)
            for f in w.link_faces:
                f.material_index = self.so(chat)

    def tien(self, m, ho_so, chat, canh=12):
        """Khối tròn xoay quanh trục Z của ma trận m. ho_so: [(bán kính, cao)]."""
        v = self.luoi([[m @ Vector((r * cos(2 * pi * i / canh), r * sin(2 * pi * i / canh), z)) for i in range(canh)] for r, z in ho_so], chat)
        self.mat(v[-1], chat if isinstance(chat, str) else chat[-1])

    def dai(self, duong, day, z0, z1, chat):
        """Tấm mỏng dựng đứng chạy theo đường (danh sách Vector), mép trên bo tròn. day: hàm độ dày theo 0..1."""
        w, n = [], len(duong) - 1
        for i, p in enumerate(duong):
            h = (duong[min(i + 1, n)] - duong[max(i - 1, 0)]).to_2d().normalized()
            ngang, d = Vector((-h.y, h.x, 0)), day(i / n) / 2
            w.append([p + ngang * d * a + Vector((0, 0, z)) for a, z in
                      ((-1, z0), (-1, z1 - d), (-0.7, z1 - d * 0.3), (0, z1), (0.7, z1 - d * 0.3), (1, z1 - d), (1, z0))])
        self.luoi(w, chat, kin_u=False)
        self.mat(w[0], chat)
        self.mat(w[-1], chat)

    def xong(self, ten, goc=(0, 0, 0), sac=35, khuat=True, mat_cat=None):
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        bmesh.ops.delete(self.bm, geom=[f for f in self.bm.faces if f.calc_area() < 1e-8], context="FACES")
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        if mat_cat:                                  # các mặt cắt rời nhau nên phải tự quay về phía chỗ khoét
            self.bm.faces.ensure_lookup_table()
            la_cat, huong = mat_cat
            for f in self.bm.faces:
                if la_cat(f) and f.normal.dot(huong - f.calc_center_median()) < 0:
                    f.normal_flip()
        goc = Vector(goc)
        for v in self.bm.verts:
            v.co -= goc
        me = bpy.data.meshes.new(ten)
        self.bm.to_mesh(me)
        self.bm.free()
        me.shade_smooth()
        me.set_sharp_from_angle(angle=radians(sac))
        self.to_mau(me, goc, do_khuat(me, [i for i, c in enumerate(self.chat) if c == "ribo"]) if khuat else [1] * len(me.vertices))
        o = bpy.data.objects.new(ten, me)
        o.location = goc
        bpy.context.scene.collection.objects.link(o)
        return o

    def to_mau(self, me, goc, thoang):
        nen = []
        for c in self.chat:
            me.materials.append(vat_lieu(c))
            nen.append((tuyen_tinh(CHAT[c][0]), tuyen_tinh(CHAT[c][1]), CO_VAN.get(CHAT[c][4], 1), CHAT[c][4]))
        loang = []
        for v in me.vertices:
            p = v.co + goc
            loang.append(min(1, max(0, 0.5 + 0.9 * noise.noise(p * 1.7) + 0.55 * noise.noise(p * 6.5))))
        mau = me.color_attributes.new("mau", "FLOAT_COLOR", "CORNER")
        uv = me.uv_layers.new(name="UVMap")
        for f in me.polygons:
            a, b, co, van = nen[f.material_index]
            nx, ny, nz = (abs(x) for x in f.normal)
            for i in f.loop_indices:
                j = me.loops[i].vertex_index
                p = me.vertices[j].co + goc
                c = (a + (b - a) * loang[j]) * (0.25 + 0.75 * thoang[j] ** 1.3) * (1.18 if van and van != "thach" else 1)
                mau.data[i].color = (*np.minimum(c, 1), 1)
                q = (p.x, p.y) if nz > max(nx, ny) else ((p.x, p.z) if ny > nx else (p.y, p.z))
                uv.data[i].uv = (q[0] / co, q[1] / co)


# ---------- Dáng tế bào ----------
CANH = [2.66, 2.60, 2.64, 2.58, 2.65, 2.62]          # khoảng cách từ tâm tới 6 mặt, hơi lệch cho tự nhiên


def ban_kinh(t):
    """Mặt trong của thành tế bào: lục giác thẳng cạnh, góc bo nhỏ."""
    return sum((max(0.0, cos(t - pi / 6 - i * pi / 3)) / a) ** 22 for i, a in enumerate(CANH)) ** (-1 / 22)


def vien(lui, z, so=N):
    """Một vòng quanh tế bào, lùi vào `lui` mét."""
    return [((ban_kinh(t) - lui) * cos(t), (ban_kinh(t) - lui) * sin(t), z) for t in (2 * pi * i / so for i in range(so))]


def thanh_te_bao():
    """Thành nhiều lớp. Ở 6 góc có gờ nhô ra là chỗ giáp thành của tế bào bên cạnh. Phía trước khoét một ô."""
    k = Khoi("thanh", "thanh_cat", "thanh_giua", "lo_thanh")
    goc = {2 * pi * i / 144 for i in range(144)}
    for g in range(6):
        goc |= {(g * pi / 3 + d) % (2 * pi) for d in (-.09, -.074, -.064, -.054, -.044, -.03, -.014, -.007, 0, .007, .014, .03, .044, .054, .064, .074, .09)}
    a, b, thap = O_CAT
    goc = sorted(t for t in goc if min(abs(t - a), abs(t - b)) > 0.012)
    cot = [(t, thap if a < t < b else CAO) for t in goc] + [(a, CAO), (a, thap), (b, thap), (b, CAO)]
    cot.sort(key=lambda c: (c[0], (c[1] if c[0] == b else -c[1])))

    def diem(t, d, z):
        r = ban_kinh(t) + d
        lech = (t + pi / 6) % (pi / 3) - pi / 6
        if d > 0.12:                                 # gờ góc, có rãnh giữa hai lớp thành ghép nhau
            r += (d - 0.12) / (DAY_THANH - 0.12) * (0.27 * exp(-(lech / 0.056) ** 6) - 0.05 * exp(-(lech / 0.009) ** 2))
        return Vector((r * cos(t), r * sin(t), z))

    def ho_so(h):
        D = DAY_THANH
        return ([(0, 0.14 + (h - 0.17) * i / 4) for i in range(5)] + [(0.018, h - 0.008), (0.045, h), (0.095, h), (0.1, h - 0.012), (0.125, h - 0.012), (0.13, h),
                (D - 0.04, h), (D - 0.012, h - 0.01)] + [(D, h - 0.035 - (h - 0.075) * i / 7) for i in range(8)] + [(D - 0.03, 0)])
    chat = ["thanh_cat"] * 7 + ["thanh_giua"] * 3 + ["thanh_cat"] * 2 + ["thanh"] * 9
    cac_cot = [[diem(t, d, z) for d, z in ho_so(h)] for t, h in cot]
    v = k.luoi([list(w) for w in zip(*cac_cot)], chat)
    k.mat(v[0], "thanh_cat")
    k.mat(v[-1][::-1], "thanh")
    # Lỗ nhỏ trên thành, chỗ thông sang tế bào bên cạnh
    rd = random.Random(4)
    for canh in range(6):
        for lech, z in ((-0.33, 1.0), (-0.2, 0.42), (-0.05, 0.82), (0.1, 1.2), (0.16, 0.36), (0.3, 0.78)):
            t = canh * pi / 3 + pi / 6 + lech + rd.uniform(-0.03, 0.03)
            z += rd.uniform(-0.08, 0.08)
            if a - 0.06 < t < b + 0.06 and z > thap - 0.1:
                continue
            p, q = diem(t - 0.01, DAY_THANH, z), diem(t + 0.01, DAY_THANH, z)
            phap = Vector((q.y - p.y, p.x - q.x, 0)).normalized()
            r = rd.uniform(0.03, 0.05)
            m = Matrix.Translation((p + q) / 2) @ phap.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1.35, 0.8, 1, 1))
            k.tien(m, [(r * 1.7, -0.004), (r * 1.35, 0.011), (r * 1.1, 0.012), (r * 0.85, 0.004)], ["thanh", "thanh", "lo_thanh"], 16)
    return k.xong("thanh_te_bao")


def mang_te_bao():
    """Lớp màng mỏng, trong, ôm sát mặt trong của thành."""
    k = Khoi("mang")
    k0, d, z = 0.012, 0.03, CAO - 0.045
    cao = [0.21 + (z - 0.23) * j / 4 for j in range(5)]
    v = k.luoi([vien(k0 + 0.05, 0.16), *[vien(k0, h) for h in cao], vien(k0 + d / 2, z), *[vien(k0 + d, h) for h in cao[::-1]], vien(k0 + d + 0.05, 0.19)], "mang")
    k.mat(v[0][::-1], "mang")
    k.mat(v[-1], "mang")
    return k.xong("mang_te_bao", (0, 0, 0.16), khuat=False)


def tim_khong_bao(n):
    """Đường tâm cong như hạt đậu, kèm bán kính từng chỗ."""
    for i in range(n + 1):
        s = sin(pi / 2 * (i / n * 2 - 1))              # dày hơn ở hai đầu cho tròn
        a = s * 1.12                                   # cong quanh tâm ở phía -X
        p = KHONG_BAO + Vector((1.3 * (cos(a) - 1) + 0.3, 1.3 * sin(a) * 1.25, 0))
        yield p, KB_RONG * sqrt(max(0.0, 1 - abs(s) ** 2.3)) * (1 - 0.06 * s), a


def day_bao_quan(x, y):
    """Chỗ lõm trong tế bào chất để đặt các bào quan. Lõm nông hơn vật một chút để mép khít."""
    def lom(q2, sau, mep=0.94, mu=0.8):
        return MAT - sau * max(0.0, 1 - q2 / mep) ** mu

    c, r = NHAN
    thap = lom(((x - c.x) ** 2 + (y - c.y) ** 2) / r ** 2, 0.70, 0.84, 1.0)
    # Mặt phẳng tới qua mép không bào để đường giáp không bị răng cưa
    thap = min(thap, *(lom(((x - p.x) ** 2 + (y - p.y) ** 2) / r ** 2, 0.62 * r, 0.80, 1.0) for p, r, _ in KHONG_BAO_TIM if r > 0.1))
    for ds, ban, sau in (([(*l, 1) for l in LUC_LAP], LL, 0.2), (TI_THE, TT, 0.12)):
        for lx, ly, g, tl in ds:
            g, dx, dy = radians(g), x - lx, y - ly
            a, b = dx * cos(g) + dy * sin(g), -dx * sin(g) + dy * cos(g)
            thap = min(thap, lom((a / ban.x / tl) ** 2 + (b / ban.y / tl) ** 2, sau))
    return thap


def gap_khuc(cung, diem, buoc=0.05):
    """Đường gấp khúc qua lại: đi hết cung này thì vòng tròn sang cung kế, ngược chiều.

    cung: [(đầu, cuối, vị trí ngang)]; diem(dọc, ngang) -> Vector."""
    ra = []
    for i, (a, b, y) in enumerate(cung):
        if i % 2:
            a, b = b, a
        n = max(2, round(abs(b - a) / buoc))
        ra += [diem(a + (b - a) * j / n, y) for j in range(n + 1)]
        if i + 1 < len(cung):
            ke = cung[i + 1]
            a2, y2 = (ke[0] if i % 2 else ke[1]), ke[2]
            chieu = 1 if b > a else -1
            for j in range(1, 6):
                u = pi * j / 6
                ra.append(diem(b + (a2 - b) * j / 6 + chieu * abs(y2 - y) / 2 * sin(u), y + (y2 - y) * (1 - cos(u)) / 2))
    return ra


def te_bao_chat():
    """Khối thạch, mặt trên có sẵn chỗ lõm cho các bào quan. Kèm vài bào quan nhỏ."""
    k = Khoi("te_bao_chat", "ribo", "luoi", "golgi", "ti_the", "ti_the_trong")
    lui = 0.05
    ngoai, vong, VONG = vien(lui, 0), [], 44
    trong_o = [O_CAT[0] + 0.03 < 2 * pi * i / N < O_CAT[1] - 0.03 for i in range(N)]

    def khoet(diem, q=1.0):
        """Lùi phần nằm sau ô khoét vào trong; càng gần giữa tế bào càng ít."""
        return [(x * (1 - LOM * q ** 3 / sqrt(x * x + y * y + 1e-9) * q), y * (1 - LOM * q ** 3 / sqrt(x * x + y * y + 1e-9) * q), z) if o else (x, y, z)
                for (x, y, z), o in zip(diem, trong_o)]
    for j in range(1, VONG + 1):
        q, w = j / VONG, []
        for x, y, _ in khoet([(x * q, y * q, 0) for x, y, _ in ngoai], q):
            z = day_bao_quan(x, y)
            z += (0.03 * noise.noise(Vector((x * 1.3, y * 1.3, 3))) + 0.012 * noise.noise(Vector((x * 5, y * 5, 8)))) * max(0.0, 1 - (MAT - z) / 0.12)
            z += 0.05 * max(0, (q - 0.94) / 0.06) ** 2     # hơi dâng ở mép như chất lỏng
            w.append((x, y, z))
        vong.append(w)
    v = k.luoi(vong, "te_bao_chat")
    k.mat(v[0], "te_bao_chat")
    d = k.luoi([vong[-1], *[khoet(vien(lui, h)) for h in (1.1, 0.78, DAY_LOM)], vien(lui, DAY_LOM - 0.004), vien(lui, 0.34), vien(lui + 0.06, 0.26)], "te_bao_chat")
    k.mat(d[-1][::-1], "te_bao_chat")

    # Lưới nội chất: tấm gấp khúc ôm quanh nhân
    c, _ = NHAN
    for a0, a1, so, pha in ((44, 132, 5, 0.0), (-28, 26, 2, 2.0)):
        def cho(s, r, pha=pha):
            r += 0.016 * sin(s * 13 + pha) + 0.012 * sin(s * 29 + r * 30)
            return Vector((c.x + r * cos(s), c.y + r * sin(s), 0))
        cung = [(radians(a0 + 5 * ((i * 7) % 3)), radians(a1 - 6 * ((i * 5) % 4)), 0.86 + 0.078 * i) for i in range(so)]
        k.dai(gap_khuc(cung, cho, 0.045), lambda u: 0.036, MAT - 0.1, MAT + 0.13, "luoi")
    # Bộ máy Golgi: chồng túi dẹt cong, hai đầu phồng, kèm các túi nhỏ
    for i in range(5):
        r, nua = 0.62 + 0.072 * i, radians(34 - 4 * abs(i - 1.6))
        tam = Vector((-1.02, -0.02, 0))
        duong = [tam + Vector((r * 1.15 * sin(t), -r * cos(t) - 0.02, 0)) for t in (-nua + 2 * nua * j / 20 for j in range(21))]
        k.dai(duong, lambda u: 0.034 + 0.03 * abs(2 * u - 1) ** 6 * (1 if 0 < u < 1 else 0.3), MAT - 0.1, MAT + 0.12 - 0.012 * abs(i - 2), "golgi")
    for x, y, r in ((-0.5, -0.72, .035), (-0.43, -0.83, .026), (-1.53, -0.78, .034), (-1.6, -0.67, .025), (-0.6, -0.98, .03), (-1.32, -1.04, .028), (-0.86, -1.1, .034)):
        k.cau((x, y, MAT + 0.02), r, "golgi", 10, 7)
    # Ti thể cắt mở, bên trong có nếp gấp
    for x, y, g, tl in TI_THE:
        m = Matrix.Translation((x, y, MAT + 0.02)) @ Matrix.Rotation(radians(g), 4, "Z") @ Matrix.Scale(tl, 4)
        vo_cat(k, m, TT, 0.018, "ti_the", "ti_the_trong", "ti_the_trong", 0.035, 26, 5)
        cung = [(-0.075 * sqrt(1 - (t / 0.25) ** 2), 0.075 * sqrt(1 - (t / 0.25) ** 2), t) for t in (-0.18 + 0.045 * i for i in range(9))]
        k.dai([m @ p for p in gap_khuc(cung, lambda s, t: Vector((t, s, 0)), 0.05)], lambda u: 0.017 * tl, -0.04, 0.03, "ti_the")
    # Trong ô khoét phía trước: ti thể cắt mở, lưới nội chất, vài túi nhỏ, ribôxôm
    co = set(k.bm.verts)
    m = Matrix.Translation((0.46, 0.7, 0.17)) @ Matrix.Rotation(radians(-16), 4, "Z") @ Matrix.Scale(1.1, 4)
    vo_cat(k, m, TT, 0.018, "ti_the", "ti_the_trong", "ti_the_trong", 0.035, 26, 5)
    k.dai([m @ p for p in gap_khuc(cung, lambda s, t: Vector((t, s, 0)), 0.05)], lambda u: 0.019, -0.04, 0.03, "ti_the")
    cung = [(0.27 + 0.05 * i, 0.74 - 0.02 * i, 0.96 + 0.085 * i) for i in range(4)]
    k.dai(gap_khuc(cung, lambda s, t: Vector((s, t + 0.016 * sin(s * 17 + t * 9), 0)), 0.06), lambda u: 0.036, -0.02, 0.15, "luoi")
    for x, y, r in ((-0.66, 0.6, .035), (-0.57, 0.55, .026), (-0.1, 0.56, .03), (0.0, 0.61, .022)):
        k.cau((x, y, 0.02), r, "golgi", 10, 7)
    rd = random.Random(8)
    for _ in range(60):
        x, y, r = rd.uniform(-0.72, 0.72), rd.uniform(0.5, 1.27), rd.uniform(0.011, 0.019)
        o = [k.bm.verts.new((x + r * cos(u), y + r * sin(u), 0)) for u in (0, 1.257, 2.513, 3.77, 5.027)]
        dinh = k.bm.verts.new((x, y, r))
        for i in range(5):
            k.mat((o[i], o[(i + 1) % 5], dinh), "ribo")
    for v in k.bm.verts:
        if v not in co:
            v.co = MAT_DUNG @ v.co
    # Ribôxôm: hạt li ti rải trong tế bào chất
    rd, dem = random.Random(6), 0
    while dem < 380:
        x, y = rd.uniform(-2.7, 2.7), rd.uniform(-2.7, 2.7)
        if sqrt(x * x + y * y) > ban_kinh(np.arctan2(y, x)) - 0.12 or (abs(x) < 0.95 and y < -2.2) or day_bao_quan(x, y) < MAT - 0.002:
            continue
        dem += 1
        r, z = rd.uniform(0.011, 0.019), MAT + 0.03 * noise.noise(Vector((x * 1.3, y * 1.3, 3))) + 0.004
        o = [k.bm.verts.new((x + r * cos(u), y + r * sin(u), z)) for u in (0, 1.257, 2.513, 3.77, 5.027)]
        dinh = k.bm.verts.new((x, y, z + r))
        for i in range(5):
            k.mat((o[i], o[(i + 1) % 5], dinh), "ribo")
    return k.xong("te_bao_chat", (0, 0, 0.26))


# ---------- Bào quan ----------
def vo_cat(k, m, ban, day, vo, ria, nen, sau_nen, U, V):
    """Nửa dưới khối bầu dục như cái vỏ cắt mở: màng ngoài, khe sáng, màng trong, rồi tới nền bên trong."""
    def vong(q, z, h=0.0):
        return [m @ Vector(((q * ban.x + h) * cos(2 * pi * i / U), (q * ban.y + h) * sin(2 * pi * i / U), z)) for i in range(U)]
    ngoai = [vong(cos(b), ban.z * sin(b)) for b in (-pi / 2 * (1 - j / V) for j in range(1, V + 1))]
    v = k.luoi(ngoai + [vong(1, 0.02), vong(1, 0.03, -day * 0.35), vong(1, 0.022, -day * 0.7), vong(1, 0.022, -day * 1.1), vong(1, 0.03, -day * 1.4),
                        vong(1, 0.02, -day * 1.8), vong(1, -sau_nen, -day * 2)], [vo] * (V + 1) + [ria] * 2 + [vo] * 3)
    k.mat(v[0][::-1], vo)
    k.mat(v[-1], nen)


def nhan():
    """Quả cầu cắt một góc phía người xem, lộ màng kép, chất nhiễm sắc loang và hạch nhân."""
    k = Khoi("nhan_vo", "nhan_ria", "nhan_trong", "hach", "lo_nhan")
    c, r = NHAN
    a0, a1 = radians(-128), radians(-18)               # phần bị cắt, chỉ ở nửa trên
    U, V, LOP = 72, 24, [(0, "nhan_vo"), (0.022, "nhan_ria"), (0.042, "nhan_vo"), (0.064, None)]
    trong = r - LOP[-1][0]

    def diem(a, b, q):
        h = Vector((cos(b) * cos(a), cos(b) * sin(a), sin(b)))
        return c + h * (q + (0.012 * noise.noise(h * 3.2) if q == r else 0))
    k.luoi([[diem(2 * pi * i / U, -pi / 2 + pi / 2 * j / V, r) for i in range(U)] for j in range(1, V + 1)], "nhan_vo")
    k.mat([diem(2 * pi * i / U, -pi / 2 + pi / 2 / V, r) for i in range(U)][::-1], "nhan_vo")
    m = 50
    k.luoi([[diem(a, pi / 2 * j / V, r) for a in (a1 + (a0 + 2 * pi - a1) * i / m for i in range(m + 1))] for j in range(V + 1)], "nhan_vo", kin_u=False)

    def go(p, phap):
        """Mặt cắt hơi sần để không phẳng lì."""
        return p + phap * 0.018 * (noise.noise(p * 9) + 0.6 * noise.noise(p * 21))
    G = 20
    mat_cat = [(lambda s, q, a=a: diem(a, pi / 2 * s, q), Vector((-sin(a), cos(a), 0)) * dau) for a, dau in ((a0, 1), (a1, -1))]
    mat_cat.append((lambda s, q: diem(a0 + (a1 - a0) * s, 0, q), Vector((0, 0, 1))))
    for cho, phap in mat_cat:
        for (q1, chat), (q2, _) in zip(LOP, LOP[1:]):
            k.luoi([[cho(i / 32, r - q) for i in range(33)] for q in (q1, q2)], chat, kin_u=False)
        k.luoi([[go(cho(i / 32, trong * (1 - h / G)), phap * min(1, h / 2, i / 2, (32 - i) / 2)) for i in range(33)] for h in range(G)], "nhan_trong", kin_u=False)
        k.mat([c] + [cho(i / 32, trong / G) for i in range(33)], "nhan_trong")
    giua = (a0 + a1) / 2
    k.cau(c + Vector((0.13 * cos(giua), 0.13 * sin(giua), 0.09)), 0.235, "hach", 32, 20, 0.03)
    # Lỗ nhân: vòng nhỏ hơi nhô, giữa tối
    for i in range(72):
        z = 1 - 2 * (i + 0.5) / 72
        a = (i * pi * (3 - sqrt(5))) % (2 * pi)
        lech = (a - a0) % (2 * pi)
        if z < -0.35 or (z > -0.1 and (lech < a1 - a0 + 0.13 or lech > 2 * pi - 0.13)):
            continue
        h = Vector((sqrt(1 - z * z) * cos(a), sqrt(1 - z * z) * sin(a), z))
        ma = Matrix.Translation(c + h * (r + 0.012 * noise.noise(h * 3.2))) @ h.to_track_quat("Z", "Y").to_matrix().to_4x4()
        k.tien(ma, [(0.034, -0.006), (0.028, 0.008), (0.02, 0.008), (0.016, 0.003)], ["nhan_vo", "nhan_vo", "lo_nhan"], 10)
    def la_cat(f):
        d = f.calc_center_median() - c
        chat = k.chat[f.material_index]
        return chat in ("nhan_trong", "nhan_ria") or (chat == "nhan_vo" and d.length < r + 0.004 and abs(f.normal.dot(d.normalized())) < 0.3)
    return k.xong("nhan", c, mat_cat=(la_cat, c + Vector((cos(giua) * 0.8, sin(giua) * 0.8, 0.55)) * r))


KHONG_BAO_TIM = list(tim_khong_bao(240))        # dày để chỗ lõm không bị gợn
# Gần hai đầu thì thu bán kính lại, để chỗ lõm không thò ra ngoài không bào
KHONG_BAO_TIM = [(p, min(r, 0.85 * (p - KHONG_BAO_TIM[0][0]).length, 0.85 * (p - KHONG_BAO_TIM[-1][0]).length), a) for p, r, a in KHONG_BAO_TIM]


def khong_bao():
    """Túi nước lớn trong suốt, dáng hạt đậu."""
    k = Khoi("khong_bao")
    vong = []
    for p, r, a in tim_khong_bao(30):
        ngang = Vector((cos(a), sin(a) * 0.9, 0)).normalized()
        r = max(r, 0.0)
        vong.append([p + ngang * (r * cos(2 * pi * i / 40)) + Vector((0, 0, 0.8 * r * sin(2 * pi * i / 40))) for i in range(40)])
    k.luoi(vong, "khong_bao")
    return k.xong("khong_bao", KHONG_BAO, 80, khuat=False)


def luc_lap():
    """Các lục lạp cắt mở, bên trong là nhiều chồng đĩa mỏng nối nhau bằng các phiến dẹt."""
    k = Khoi("ll_vo", "ll_ria", "ll_nen", "ll_dia")
    rd = random.Random(9)
    cho_dat = [Matrix.Translation((lx, ly, MAT + 0.03)) @ Matrix.Rotation(radians(g), 4, "Z") for lx, ly, g in LUC_LAP]
    x, cao, g = LL_DUNG
    cho_dat.append(MAT_DUNG @ Matrix.Translation((x, cao, 0.25)) @ Matrix.Rotation(radians(g), 4, "Z"))
    for m in cho_dat:
        vo_cat(k, m, LL, 0.024, "ll_vo", "ll_ria", "ll_nen", 0.075, 40, 8)
        cho = [(-0.33, 0.01), (-0.2, 0.1), (-0.21, -0.09), (-0.065, 0.02), (0.05, 0.135), (0.045, -0.125), (0.17, 0.02), (0.29, 0.075), (0.28, -0.07)]
        for x, y in cho:
            x, y, r, n = x + rd.uniform(-.012, .012), y + rd.uniform(-.01, .01), rd.uniform(0.047, 0.06), rd.choice((4, 5, 5, 6))
            ho_so = []
            for i in range(n):
                z = -0.078 + 0.026 * i
                ho_so += [(r * 0.8, z), (r, z + 0.006), (r, z + 0.018)]
            k.tien(m @ Matrix.Translation((x, y, 0)), ho_so + [(r * 0.8, z + 0.024)], "ll_dia", 11)
        for (a, b), z in zip(((0, 1), (0, 2), (1, 4), (2, 5), (3, 6), (4, 7), (5, 8), (1, 3), (3, 5)), (-.03, -.01, -.035, -.01, -.025, .0, -.03, -.01, -.04)):
            p, q = Vector((*cho[a], z)), Vector((*cho[b], z))
            n = (q - p).cross(Vector((0, 0, 1))).normalized() * 0.022
            k.luoi([[m @ (e + d) for d in (n, -n, -n - Vector((0, 0, 0.008)), n - Vector((0, 0, 0.008)))] for e in (p, q)], "ll_dia")
    return k.xong("luc_lap", (0, 0, MAT + 0.03))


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
    for van in ("soi", "hat", "min"):
        ve_van(van)
    thanh_te_bao()
    mang, chat, n, kb, ll = mang_te_bao(), te_bao_chat(), nhan(), khong_bao(), luc_lap()
    thao_roi([(kb, (0.15, 0, 4.95)), (n, (-0.35, 0.1, 4.7)), (ll, (0, 0, 3.8)), (chat, (0, 0, 2.5)), (mang, (0, 0, 1.4))])

    canh.frame_end = HET
    canh.frame_set(KHUNG_DAU)
    bpy.context.preferences.filepaths.save_version = 0
    dich = str(THU_MUC / "lop6.blend")
    bpy.ops.wm.save_as_mainfile(filepath=dich, compress=True)
    print("Đã tạo:", dich)


main()
