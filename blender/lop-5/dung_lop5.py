"""Dựng bài lớp 5 – Trống đồng Đông Sơn thu nhỏ. Chạy lại ra cùng kết quả và GHI ĐÈ lop5.blend.

blender blender/mau/mau.blend --background --python blender/lop-5/dung_lop5.py

Dáng trống và ngôi sao 12 cánh theo anh-minh-hoa/lop-5. Hoa văn do lay_hoa_van.py tạo.
Hoa văn đã đơn giản hóa, không phải bản sao của một chiếc trống cụ thể.
"""
import json
from math import cos, pi, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector, noise

THU_MUC = Path(__file__).resolve().parent
DAI = json.loads((THU_MUC / "anh" / "dai.json").read_text("utf-8"))
SANG_UV = (0.289, 0.590)    # một điểm sáng và phẳng trên ảnh hoa_van_mat, để ngôi sao sáng trơn
DOAN = 144                 # số cạnh quanh trống, chia hết cho 12 cánh sao
SO_CANH = 12
MAT_Z = 2.80               # mặt trống, chỗ các vành nằm lên
DAY_VANH = 0.05
TRUC_CAO, AN = 1.95, 0.001   # trục giữa khi vươn hết, và tỉ lệ lúc ẩn
GI_XANH = (0.17, 0.42, 0.33)   # màu gỉ đồng, giá trị tuyến tính
KHUNG_DAU, NANG, GIU, HA, HET = 1, 13, 85, 145, 229


# ---------- Vật liệu ----------
def vat_lieu(tam):
    """Màu cuối = ảnh hoa văn x màu từng đỉnh (đồng hoặc gỉ xanh)."""
    vl = bpy.data.materials.new("dong_" + tam)
    vl.use_nodes = True
    cay = vl.node_tree
    n = next(n for n in cay.nodes if n.type == "BSDF_PRINCIPLED")

    def anh(duoi, du_lieu):
        a = cay.nodes.new("ShaderNodeTexImage")
        a.image = bpy.data.images.load(str(THU_MUC / "anh" / f"{tam}_{duoi}.jpg"))
        if du_lieu:
            a.image.colorspace_settings.name = "Non-Color"
        return a.outputs["Color"]

    dinh = cay.nodes.new("ShaderNodeVertexColor")
    dinh.layer_name = "mau"
    tron = cay.nodes.new("ShaderNodeMix")
    tron.data_type, tron.blend_type = "RGBA", "MULTIPLY"
    tron.inputs["Factor"].default_value = 1
    mau_vao = [i for i in tron.inputs if i.type == "RGBA"]
    cay.links.new(anh("mau", False), mau_vao[0])
    cay.links.new(dinh.outputs["Color"], mau_vao[1])
    cay.links.new(next(o for o in tron.outputs if o.type == "RGBA"), n.inputs["Base Color"])
    pt = cay.nodes.new("ShaderNodeNormalMap")
    cay.links.new(anh("phap_tuyen", True), pt.inputs["Color"])
    cay.links.new(pt.outputs["Normal"], n.inputs["Normal"])
    n.inputs["Metallic"].default_value = 0.65
    n.inputs["Roughness"].default_value = 0.4
    return vl


def to_mau(me, goc, do_gi, sang=1.0):
    """Tô đồng và gỉ xanh loang lổ. do_gi: hàm (r, z) trả về mức gỉ 0..1."""
    lop = me.color_attributes.new("mau", "FLOAT_COLOR", "POINT")
    dong = bpy.data.materials["mau_dong"].node_tree.nodes
    dong = next(n for n in dong if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value
    for v, m in zip(me.vertices, lop.data):
        p = v.co + goc
        loang = noise.fractal(p * 2.2, 0.8, 2.0, 4) * 0.55 + noise.noise(p * 7) * 0.25
        g = max(0.0, min(0.85, do_gi(Vector(p.xy).length, p.z) * (0.75 + 1.6 * loang)))
        s = 1.55 * sang * (1 + 0.16 * noise.noise(p * 1.3))
        m.color = (*(min(1.0, (dong[i] * s) * (1 - g) + GI_XANH[i] * g) for i in range(3)), 1)


# ---------- Hình tròn xoay ----------
class TronXoay:
    """Quay một đường cong quanh trục đứng. Mỗi đoạn dùng một dải hoa văn."""

    def __init__(self, tam):
        self.tam, self.bm = tam, bmesh.new()
        self.uv = self.bm.loops.layers.uv.verify()

    def doan(self, diem, dai="tron", lap=1, nguoc=False):
        """diem: [(r, z)...]. Hoa văn lặp `lap` lần quanh vòng, mép dưới của dải ở điểm đầu."""
        v0, v1 = DAI[self.tam][dai]
        if nguoc:
            v0, v1 = v1, v0
        dai_cong = [0.0]
        for a, b in zip(diem, diem[1:]):
            dai_cong.append(dai_cong[-1] + (Vector(b) - Vector(a)).length)
        v = [v0 + (v1 - v0) * d / dai_cong[-1] for d in dai_cong]
        vong = [[self.bm.verts.new((r * cos(2 * pi * i / DOAN), r * sin(2 * pi * i / DOAN), z))
                 for i in range(DOAN)] if r > 1e-6 else [self.bm.verts.new((0, 0, z))] for r, z in diem]
        for k in range(len(diem) - 1):
            a, b = vong[k], vong[k + 1]
            for i in range(DOAN):
                j = (i + 1) % DOAN
                goc = [(a[i % len(a)], i, k), (a[j % len(a)], i + 1, k),
                       (b[j % len(b)], i + 1, k + 1), (b[i % len(b)], i, k + 1)]
                if len(a) == 1:
                    goc.pop(1)
                elif len(b) == 1:
                    goc.pop(2)
                f = self.bm.faces.new([g[0] for g in goc])
                for l, (_, u, h) in zip(f.loops, goc):
                    l[self.uv].uv = (u / DOAN * lap, v[h])
        return self

    def xong(self, ten, z0, vat_lieu, do_gi, sang=1.0, goc_sac=0.6):
        """Tạo vật thể có gốc toạ độ ở (0, 0, z0)."""
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        for v in self.bm.verts:
            v.co.z -= z0
        me = bpy.data.meshes.new(ten)
        self.bm.to_mesh(me)
        self.bm.free()
        me.shade_smooth()
        me.set_sharp_from_angle(angle=goc_sac)
        me.materials.append(vat_lieu)
        goc = Vector((0, 0, z0))
        to_mau(me, goc, do_gi, sang)
        o = bpy.data.objects.new(ten, me)
        o.location = goc
        bpy.context.scene.collection.objects.link(o)
        return o


def cong(diem, chia=5):
    """Đường cong mượt đi qua các điểm (Catmull-Rom)."""
    p = [Vector(d) for d in diem]
    p = [2 * p[0] - p[1], *p, 2 * p[-1] - p[-2]]
    ra = [tuple(p[1])]
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for k in range(1, chia + 1):
            t = k / chia
            ra.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                   + (3 * b - a - 3 * c + d) * t ** 3)))
    return ra


def cat(duong, z1, z2):
    """Phần đường cong nằm giữa hai độ cao."""
    def tai(z):
        for (r1, a), (r2, b) in zip(duong, duong[1:]):
            if a - 1e-4 <= z <= b + 1e-4:
                return (r1 + (r2 - r1) * (z - a) / (b - a), z)
        raise ValueError(z)
    return [tai(z1), *[p for p in duong if z1 + 0.015 < p[1] < z2 - 0.015], tai(z2)]


def go(duong, z, cao=0.035, nho=0.022):
    """Gờ tròn chạy quanh trống tại độ cao z, dày `cao`."""
    a, b = cat(duong, z, z + cao)[0], cat(duong, z, z + cao)[-1]
    return [a, (a[0] + nho * .8, z + cao * .2), ((a[0] + b[0]) / 2 + nho, z + cao / 2),
            (b[0] + nho * .8, z + cao * .8), b]


# ---------- Các bộ phận ----------
def chan_trong(vl):
    d = cong([(1.88, 0.0), (1.87, 0.10), (1.78, 0.30), (1.64, 0.50), (1.58, 0.62)])
    t = TronXoay("hoa_van_than")
    t.doan(cat(d, 0, 0.09)).doan(go(d, 0.09)).doan(cat(d, 0.125, 0.46))
    t.doan(go(d, 0.46)).doan(cat(d, 0.495, 0.62))
    t.doan([(1.58, 0.62), (1.50, 0.62), (1.56, 0.48), (1.70, 0.28), (1.79, 0.10), (1.80, 0), (1.88, 0)])
    return t.xong("chan_trong", 0, vl, lambda r, z: 0.55 - 0.35 * z)


def than_trong(vl):
    d = cong([(1.58, 0.62), (1.51, 0.90), (1.475, 1.25), (1.50, 1.55), (1.60, 1.74),
              (1.83, 1.95), (1.98, 2.20), (2.01, 2.42), (1.97, 2.60), (1.90, 2.72)])
    t = TronXoay("hoa_van_than")
    t.doan(go(d, 0.62)).doan(cat(d, 0.655, 0.77), "vong_tron", 8).doan(go(d, 0.77))
    t.doan(cat(d, 0.805, 0.93), "tam_giac", 5).doan(go(d, 0.93))
    t.doan(cat(d, 0.965, 1.46), "nguoi", 4).doan(go(d, 1.46))
    t.doan(cat(d, 1.495, 1.62), "tam_giac", 5).doan(go(d, 1.62))
    t.doan(cat(d, 1.655, 1.84)).doan(go(d, 1.84))
    t.doan(cat(d, 1.875, 2.40), "thuyen", 8).doan(go(d, 2.40))
    t.doan(cat(d, 2.435, 2.56), "vong_tron", 10).doan(go(d, 2.56)).doan(cat(d, 2.595, 2.72))
    t.doan([(1.90, 2.72), (1.82, 2.70), (1.92, 2.42), (1.89, 2.20), (1.74, 1.98), (1.51, 1.76),
            (1.41, 1.55), (1.39, 1.25), (1.42, 0.90), (1.50, 0.62), (1.58, 0.62)])
    return t.xong("than_trong", 0.62, vl,
                  lambda r, z: 0.75 * max(0, 1 - abs(z - 1.25) / 0.75) + 0.22)


def mat_trong(vl):
    """Mặt trống có vành gờ ngoài và các đường tròn đồng tâm, thấy rõ khi các vành nhấc lên."""
    t, z = TronXoay("hoa_van_mat"), MAT_Z
    t.doan([(0, z), (0.10, z), (0.30, z)])

    def duong_tron(r):
        t.doan([(r - .02, z), (r - .012, z + .012), (r + .012, z + .012), (r + .02, z)])

    def mang(r1, r2, dai="tron", lap=1):
        t.doan([(r1 + (r2 - r1) * k / 3, z) for k in range(4)], dai, lap)

    duong_tron(0.32)
    mang(0.34, 0.62)
    duong_tron(0.64)
    mang(0.66, 0.84)
    mang(0.84, 1.00, "huou", 4)
    mang(1.00, 1.16)
    duong_tron(1.18)
    mang(1.20, 1.30)
    mang(1.30, 1.42, "vong_tron", 7)
    mang(1.42, 1.52)
    duong_tron(1.54)
    mang(1.56, 1.92)
    t.doan([(1.92, z), (1.93, z + .045), (1.95, z + .06), (2.03, z + .06), (2.055, z + .045),
            (2.06, z + .01), (2.05, z - .05), (2.02, z - .08), (1.90, z - .08), (0, z - .08)])
    return t.xong("mat_trong", 2.72, vl, lambda r, z: 0.18 + 0.12 * (r > 1.9))


def vanh(ten, vl, r1, r2, cac_dai):
    """Vành dẹt có mép vát. cac_dai: [(r đầu, r cuối, dải, số lần lặp, đảo chiều)]."""
    t, d, b = TronXoay("hoa_van_mat"), MAT_Z + DAY_VANH, 0.012
    d1 = MAT_Z + 0.001
    t.doan([(r1, d1), (r1, d - b), (r1 + b, d)])
    r = r1 + b
    for a, c, dai, lap, nguoc in cac_dai:
        if a > r + 1e-4:
            gan_net(t, r, a, d)
        t.doan([(a + (c - a) * k / 4, d) for k in range(5)], dai, lap, nguoc)
        r = c
    gan_net(t, r, r2 - b, d)
    t.doan([(r2 - b, d), (r2, d - b), (r2, d1), (r1, d1)])
    return t.xong(ten, d1, vl, lambda r, z: 0.05, sang=1.25, goc_sac=0.9)


def gan_net(t, a, b, z):
    """Khoảng trống giữa hai dải hoa văn: một đường gờ tròn ở giữa."""
    g, n = (a + b) / 2, min(0.012, (b - a) * 0.3)
    t.doan([(a, z), (g - n, z), (g - n * .5, z + .011), (g + n * .5, z + .011), (g + n, z), (b, z)])


def ngoi_sao(vl):
    """Đĩa giữa mặt trống, ngôi sao 12 cánh nổi có sống giữa mỗi cánh."""
    t, d, b, r2 = TronXoay("hoa_van_mat"), MAT_Z + DAY_VANH, 0.012, 0.62
    d1 = MAT_Z + 0.001
    t.doan([(0, d), (0.1, d), (0.2, d)])
    t.doan([(0.2 + 0.325 * k / 10, d) for k in range(11)], "canh_sao", SO_CANH / 2)
    gan_net(t, 0.525, 0.565, d)
    gan_net(t, 0.565, r2 - b, d)
    t.doan([(r2 - b, d), (r2, d - b), (r2, d1), (0, d1)])
    # Ngôi sao: tâm cao nhất, thấp dần ra đầu cánh
    tam = t.bm.verts.new((0, 0, d + 0.05))
    mui, khe = [], []
    for k in range(SO_CANH):
        a, c = 2 * pi * k / SO_CANH, 2 * pi * (k + .5) / SO_CANH
        mui.append([t.bm.verts.new((0.505 * cos(a), 0.505 * sin(a), h)) for h in (d + .016, d - .002)])
        khe.append([t.bm.verts.new((0.205 * cos(c), 0.205 * sin(c), h)) for h in (d + .016, d - .002)])
    for k in range(SO_CANH):
        for a, c in ((mui[k], khe[k]), (khe[k - 1], mui[k])):
            for dinh in ((tam, a[0], c[0]), (a[0], a[1], c[1], c[0])):
                f = t.bm.faces.new(dinh)
                for l in f.loops:
                    l[t.uv].uv = (SANG_UV[0] + l.vert.co.x * .008, SANG_UV[1] + l.vert.co.y * .008)
    return t.xong("ngoi_sao", d1, vl, lambda r, z: 0.02, sang=1.4, goc_sac=0.12)


def quai_trong(vl):
    """Hai cặp quai hai bên, mỗi quai bện từ 3 sợi."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    v0, v1 = DAI["hoa_van_than"]["tron"]
    n, m, day = 22, 10, 0.045
    for ben in (0, pi):
        for lech in (-0.26, 0.26):
            for soi in (-1, 0, 1):
                truoc = None
                for i in range(n + 1):
                    a = pi * i / n
                    # Từ tang trống (trên) vòng ra ngoài rồi về lưng trống (dưới)
                    z = 1.68 + 0.36 * cos(a) * (1.0 if a < pi / 2 else 1.05)
                    trong = 1.86 + (1.45 - 1.86) * i / n
                    r = trong + 0.46 * sin(a) ** 0.8
                    y = lech + soi * day * 1.75
                    phinh = day * (1 + 0.07 * sin(i * 2.6 + soi * 2.1))   # gợn như dây bện
                    # Mặt cắt nằm trong mặt phẳng vuông góc hướng đi
                    a2 = min(pi, a + 0.02)
                    huong = Vector((1.45 - 1.86, 0)) / pi + Vector((0.46 * cos(a2), -0.36 * sin(a2)))
                    huong.normalize()
                    ngoai = Vector((-huong.y, huong.x))
                    if ngoai.x < 0 and 0.3 < a < pi - 0.3:
                        ngoai = -ngoai
                    vong = []
                    for j in range(m):
                        g = 2 * pi * j / m
                        x, zz = r + ngoai.x * phinh * cos(g), z + ngoai.y * phinh * cos(g)
                        yy = y + phinh * sin(g)
                        vong.append(bm.verts.new((x * cos(ben) - yy * sin(ben), x * sin(ben) + yy * cos(ben), zz)))
                    if truoc:
                        for j in range(m):
                            k = (j + 1) % m
                            f = bm.faces.new((truoc[j], truoc[k], vong[k], vong[j]))
                            for l, (p, q) in zip(f.loops, ((i - 1, j), (i - 1, j + 1), (i, j + 1), (i, j))):
                                l[uv].uv = (p / n, v0 + (v1 - v0) * (0.1 + 0.8 * q / m))
                    else:
                        bm.faces.new(vong)
                    truoc = vong
                bm.faces.new(truoc)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    goc = Vector((0, 0, 1.68))
    for v in bm.verts:
        v.co -= goc
    me = bpy.data.meshes.new("quai_trong")
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    me.materials.append(vl)
    to_mau(me, goc, lambda r, z: 0.4, 1.0)
    o = bpy.data.objects.new("quai_trong", me)
    o.location = goc
    bpy.context.scene.collection.objects.link(o)
    return o


def truc_giua():
    """Trục đi qua tâm mọi vành. Lúc nghỉ thu dẹt dưới ngôi sao, khi tách vành thì vươn lên."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.022, radius2=0.022, depth=TRUC_CAO)
    for v in bm.verts:
        v.co.z += TRUC_CAO / 2                      # gốc ở chân trục
    me = bpy.data.meshes.new("truc_giua")
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=0.9)
    me.materials.append(bpy.data.materials["mau_den_vang_sang"])
    o = bpy.data.objects.new("truc_giua", me)
    o.location = (0, 0, MAT_Z + 0.002)
    o.scale.z = AN
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------- Hoạt ảnh ----------
def muot(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def do_nhac(f, tre):
    """0 là nằm yên, 1 là nhấc hết."""
    return muot((f - NANG - tre) / (GIU - NANG - 15)) - muot((f - HA - (15 - tre)) / (HET - HA - 23))


def day_xuong_nla(o):
    ad = o.animation_data
    ac, khe = ad.action, ad.action_slot
    ac.name = "tach_vanh_" + o.name
    for lop in ac.layers:
        for dai in lop.strips:
            for tui in dai.channelbags:
                for fc in tui.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = "LINEAR"
    track = ad.nla_tracks.new()
    track.name = "tach_vanh"
    dai = track.strips.new("tach_vanh", KHUNG_DAU, ac)
    dai.action_slot = khe
    ad.action = None


def tach_vanh(cac_vat, truc):
    """Các vành nhấc lên theo trục giữa, dừng cho nhìn rồi về chỗ. Chỉ đổi độ cao nên luôn cùng tâm."""
    # Trục vươn cùng nhịp với ngôi sao
    for f in range(KHUNG_DAU, HET + 1):
        truc.scale.z = max(AN, do_nhac(f, 0))
        truc.keyframe_insert("scale", frame=f)
    truc.scale.z = AN
    day_xuong_nla(truc)
    for i, (o, cao) in enumerate(cac_vat):
        x, y, z = o.location
        tre = 5 * i                                 # vành trong lên trước, về sau cùng
        for f in range(KHUNG_DAU, HET + 1):
            o.location = (x, y, z + cao * do_nhac(f, tre))
            o.keyframe_insert("location", frame=f)
        o.location = (x, y, z)
        day_xuong_nla(o)


def main():
    canh = bpy.context.scene
    if canh.objects:
        raise SystemExit("Hãy mở blender/mau/mau.blend (file trống) rồi chạy script này")
    mat, than = vat_lieu("hoa_van_mat"), vat_lieu("hoa_van_than")
    chan_trong(than)
    than_trong(than)
    quai_trong(than)
    mat_trong(mat)
    sao = ngoi_sao(mat)
    v1 = vanh("vanh_1", mat, 0.66, 1.16, [(0.695, 0.785, "vong_tron", 5, False), (0.81, 1.09, "chim", 4, False)])
    v2 = vanh("vanh_2", mat, 1.20, 1.52, [(1.225, 1.345, "rang_cua", 6, True), (1.375, 1.495, "rang_cua", 7, False)])
    v3 = vanh("vanh_3", mat, 1.56, 1.90, [(1.59, 1.715, "vong_tron", 8, False), (1.745, 1.87, "vong_tron", 9, False)])
    tach_vanh([(sao, 1.44), (v1, 1.08), (v2, 0.72), (v3, 0.36)], truc_giua())

    canh.frame_end = HET
    canh.frame_set(KHUNG_DAU)
    bpy.context.preferences.filepaths.save_version = 0
    dich = str(THU_MUC / "lop5.blend")
    bpy.ops.wm.save_as_mainfile(filepath=dich, compress=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile(compress=True)
    print("Đã tạo:", dich)


main()
