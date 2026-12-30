"""Dựng cảnh lớp 7: Xe tự lái tránh vật cản, theo ảnh trong anh-minh-hoa/lop-7/.

blender --background --factory-startup --python blender/lop-7/dung_lop7.py -- --ghi-de

Script dựng cả hình lẫn hoạt ảnh. Không chạy lại nếu đã chỉnh tay lop7.blend.
Xe lấy từ tai_ve.blend (nguồn ghi trong docs/NGUON_TAI_NGUYEN.md).
Mặt đường ở Z = 0. Mọi vị trí trên đường tính bằng (s, l): s là quãng đường từ đầu đường, l là độ lệch, dương là bên trái xe.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

THU_MUC = Path(__file__).resolve().parent
sys.path[:0] = [str(THU_MUC.parent / "lop-1"), str(THU_MUC.parent / "lop-2")]
from dung_lop1 import DAT, PI, Khoi  # noqa: E402
from dung_lop2 import xoay_x  # noqa: E402
from lua_khoi import _anh, _dai, _them_kenh, _vat_lieu  # noqa: E402

# ---------- Tim đường: thẳng, vòng trái, thẳng, vòng phải, thẳng ----------
MEP = 4.93                                           # hai đầu đường, sát mép bàn
YA, YB, YC = -3.3, -0.1, 3.0
XP, XT = 2.0, -1.9                                   # chỗ bắt đầu vòng bên phải, bên trái
R1, R2 = (YB - YA) / 2, (YC - YB) / 2
S1 = XP + MEP
S2 = S1 + PI * R1
S3 = S2 + XP - XT
S4 = S3 + PI * R2
S5 = S4 + MEP - XT
NUA = 1.15                                           # nửa bề rộng mặt đường
MEP_SON = 1.05


def tim(s):
    """Điểm trên tim đường và hướng chạy."""
    if s < S1:
        return Vector((s - MEP, YA, 0)), 0.0
    if s < S2:
        a = (s - S1) / R1
        return Vector((XP + R1 * math.sin(a), YA + R1 * (1 - math.cos(a)), 0)), a
    if s < S3:
        return Vector((XP - (s - S2), YB, 0)), PI
    if s < S4:
        a = (s - S3) / R2
        return Vector((XT - R2 * math.sin(a), YB + R2 * (1 - math.cos(a)), 0)), PI - a
    return Vector((XT + (s - S4), YC, 0)), 0.0


def diem(s, l=0.0, z=0.0):
    p, a = tim(s)
    return p + Vector((-math.sin(a) * l, math.cos(a) * l, z))


def dai_duong(k, mau, s1, s2, l1, l2, z, buoc=0.12, day=0.0):
    """Dải phẳng chạy theo đường; day > 0 thì có thành bên."""
    n = max(1, math.ceil((s2 - s1) / buoc))
    bm = bmesh.new()
    vong = []
    for i in range(n + 1):
        s = s1 + (s2 - s1) * i / n
        vong.append([bm.verts.new(diem(s, l, h)) for l, h in (((l1, z), (l2, z), (l2, z - day), (l1, z - day)) if day else ((l1, z), (l2, z)))])
    c = len(vong[0])
    for a, b in zip(vong, vong[1:]):
        for j in range(c if day else 1):
            bm.faces.new((a[j], b[j], b[(j + 1) % c], a[(j + 1) % c]))
    if day:
        bm.faces.new(vong[0])
        bm.faces.new(vong[-1][::-1])
    k.them(bm, mau)
    if not day:                                      # dải mỏng luôn ngửa mặt lên
        k.bm.faces.ensure_lookup_table()
        xuoi = [f for f in k.bm.faces[-n:] if f.normal.z < 0]
        bmesh.ops.reverse_faces(k.bm, faces=xuoi)


# ---------- Bàn, sân chạy, hai vạch ----------
def san():
    k = Khoi("mat_ban")
    for i in range(8):
        k.hop("go_nhat", (9.96, 1.17, 0.16), (0, -4.14 + i * 1.18, -0.12), 0.01)
    k.hop("go", (9.8, 9.3, 0.1), (0, -0.01, -0.24), 0)
    for y in (-4.7, 4.68):
        k.hop("go", (9.96, 0.14, 0.32), (0, y, -0.22), 0.015)
    k.xong()

    k = Khoi("san_chay")
    dai_duong(k, "nhua_duong", 0, S5, NUA, -NUA, 0, day=0.045)
    for b in (-1, 1):
        dai_duong(k, "trang", 0, S5, b * MEP_SON + 0.03, b * MEP_SON - 0.03, 0.004)
    s = 0.25
    while s < S5 - 0.3:                              # vạch đứt giữa đường
        if not any(a - 0.42 < s < b for a, b in ((S_XP - 0.1, S_XP + 0.1), (S_DICH - 0.25, S_DICH + 0.25))):
            dai_duong(k, "trang", s, s + 0.36, 0.025, -0.025, 0.004)
        s += 0.72
    k.xong()

    k = Khoi("vach_xuat_phat")
    k.hop("trang", (0.11, 2 * MEP_SON, 0.01), (0, 0, 0.004), 0)
    k.xong(diem(S_XP))

    k = Khoi("vach_dich")
    o = 2 * MEP_SON / 14
    for i in range(3):
        for j in range(14):
            k.hop("den" if (i + j) % 2 else "trang", (o, o, 0.01), ((i - 1) * o, (j - 6.5) * o, 0.005), 0)
    C = 1.32                                         # cổng đích: hai cột, băng ca rô chừa trắng ở giữa
    for b in (-1, 1):
        y = b * C
        k.tien("xanh_duong", [(0, -0.04), (0.105, -0.04), (0.1, 0.24), (0.085, 0.27), (0, 0.27)], (0, y, 0), 24)
        k.tien("trang", [(0.05, 0.26), (0.05, 1.62), (0.04, 1.65), (0, 1.66)], (0, y, 0), 20)
        for z in (1.18, 1.52):
            k.hop("xam", (0.12, 0.05, 0.05), (0, y - b * 0.04, z), 0.008)
    n, q = 18, (2 * C - 0.12) / 18
    for i in range(n):
        for j in range(3):
            den = (i + j) % 2 and (i < 6 or i >= n - 6)
            k.hop("den" if den else "trang", (0.03, q, q), (0, (i - n / 2 + 0.5) * q, 1.35 + (j - 1) * q), 0)
    k.xong(diem(S_DICH))


# ---------- Vật cản: gốc ở mặt đất, mặt rộng nằm ngang đường ----------
def quay_ngang(k):
    bmesh.ops.transform(k.bm, matrix=Matrix.Rotation(PI / 2, 4, "Z"), verts=k.bm.verts)


def rao_chan(ten, vt):
    k = Khoi(ten)
    W, nghieng = 0.72, 0.2
    for b in (-1, 1):                                # hai khung chữ A
        M = DAT((0, 0, 0.54)) @ xoay_x(b * nghieng)
        for x in (-0.27, 0.27):
            k.hop("xam_nhat", (0.045, 0.03, 0.56), (x, 0, -0.275), 0.006, M)
            k.hop("den", (0.06, 0.05, 0.03), (x, 0, -0.545), 0.006, M)
        k.hop("xam_nhat", (0.54, 0.022, 0.035), (0, 0, -0.44), 0.005, M)
        for z, cao in ((-0.09, 0.15), (-0.29, 0.13)):
            T = M @ DAT((0, b * 0.028, z))
            k.hop("trang", (W, 0.024, cao), (0, 0, 0), 0.006, T)
            buoc, xien, h = 0.18, cao * 0.8, cao / 2 - 0.004
            for i in range(-3, 4):                   # sọc chéo cam, cắt gọn trong tấm
                x = i * buoc
                hinh = [(x - xien / 2 - 0.045, -h), (x - xien / 2 + 0.045, -h), (x + xien / 2 + 0.045, h), (x + xien / 2 - 0.045, h)]
                L = W / 2 - 0.004
                if x - xien / 2 - 0.045 < -L or x + xien / 2 + 0.045 > L:
                    hinh = cat_ngang(hinh, -L, L)
                if len(hinh) > 2:
                    k.dun("cam", hinh, 0.029, T)
    for x in (-0.27, 0.27):                          # đèn báo
        k.hop("den", (0.07, 0.05, 0.03), (x, 0, 0.555), 0.005)
        k.tien("vang", [(0.036, 0.57), (0.038, 0.6), (0.03, 0.63), (0, 0.642)], (x, 0, 0), 18)
    quay_ngang(k)
    return k.xong(vt)


def cat_ngang(hinh, a, b):
    """Cắt đa giác lồi theo khoảng x trong [a, b]."""
    for gioi, dau in ((a, 1), (b, -1)):
        ra = []
        for p, q in zip(hinh, hinh[1:] + hinh[:1]):
            tp, tq = (p[0] - gioi) * dau >= 0, (q[0] - gioi) * dau >= 0
            if tp:
                ra.append(p)
            if tp != tq:
                t = (gioi - p[0]) / (q[0] - p[0])
                ra.append((gioi, p[1] + (q[1] - p[1]) * t))
        hinh = ra
        if not hinh:
            break
    return hinh


def coc_tieu(ten, vt):
    k = Khoi(ten)
    k.hop("cam", (0.34, 0.34, 0.035), (0, 0, 0.0175), 0.012, doan=2)

    def r(z):
        return 0.125 - (z - 0.035) * 0.22
    for mau, z1, z2 in (("cam", 0.035, 0.16), ("trang", 0.16, 0.25), ("cam", 0.25, 0.33), ("trang", 0.33, 0.39), ("cam", 0.39, 0.48)):
        k.tien(mau, [(r(z1), z1), (r(z2), z2)], canh=32)
    k.tien("cam", [(r(0.48), 0.48), (0.02, 0.488), (0, 0.488)], canh=32)
    k.tien("cam", [(0.145, 0.035), (0.14, 0.05), (0.12, 0.055)], canh=32)
    return k.xong(vt)


def rao_nuoc(ten, vt):
    """Rào nhựa cam đổ nước: chân rộng, thân thu lại, hai lỗ cho xe nâng."""
    k = Khoi(ten)
    W = 0.7
    bien = [(-0.16, 0), (0.16, 0), (0.16, 0.09), (0.085, 0.2), (0.07, 0.44), (-0.07, 0.44), (-0.085, 0.2), (-0.16, 0.09)]
    M = Matrix.Rotation(PI / 2, 4, "Z")
    bm = bmesh.new()
    dau = [[bm.verts.new((x, y, z)) for y, z in bien] for x in (-W / 2, W / 2)]
    bm.faces.new(dau[0])
    bm.faces.new(dau[1][::-1])
    for i in range(8):
        j = (i + 1) % 8
        bm.faces.new((dau[0][i], dau[0][j], dau[1][j], dau[1][i]))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.014, segments=3, affect="EDGES")
    k.them(bm, "cam", M)
    for x in (-0.23, 0, 0.23):                       # gân nổi hai mặt
        k.hop("cam", (0.13, 0.2, 0.17), (x, 0, 0.31), 0.02, M, doan=2)
    for x in (-0.17, 0.17):
        k.hop("den", (0.12, 0.326, 0.05), (x, 0, 0.05), 0.004, M)
        k.tien("cam", [(0.04, 0.43), (0.04, 0.465), (0.03, 0.475), (0, 0.475)], canh=20, M=M @ DAT((x, 0, 0)))
    for x in (-W / 2, W / 2):                        # khớp nối hai đầu
        k.tru("cam", 0.035, 0.36, (x, 0, 0.05), 16, M)
    return k.xong(vt)


# ---------- Vị trí trên đường ----------
S_XP = 2.02
S_DAU, S_CUOI = 1.12, S5 - 0.95                      # tâm xe lúc xuất phát, lúc dừng
S_DICH = S4 + 4.75
# (quãng đường, bên có vật: -1 phải, 1 trái)
CHUONG = [(MEP - 0.1, -1), (S2 + XP + 0.2, 1), (S4 - XT + 0.1, -1)]
LECH = 0.6
CAM_BIEN = 2.0                                      # khoảng cách phát hiện, tính từ mũi xe
MUI = 0.75


def vat_can():
    a, b, c = (x[0] for x in CHUONG)
    rao_chan("vat_can_1", diem(a, -0.4))
    rao_nuoc("vat_can_2", diem(b, 0.42))
    coc_tieu("vat_can_3", diem(b + 0.42, 0.3))
    rao_chan("vat_can_4", diem(c, -0.4))
    coc_tieu("vat_can_5", diem(c + 0.42, -0.3))


# ---------- Xe, sóng, vệt đường ----------
def lay_xe():
    with bpy.data.libraries.load(str(THU_MUC / "tai_ve.blend")) as (co, lay):
        lay.objects = list(co.objects)
    for o in lay.objects:
        bpy.context.scene.collection.objects.link(o)
        for s in o.material_slots:                   # dùng chung vật liệu trong bảng màu
            goc = bpy.data.materials.get(s.material.name.split(".")[0])
            if goc:
                s.material = goc
    return bpy.data.objects["xe"]


def hinh_quat(ten, xe, mau_gan, mau_xa):
    """Vùng sóng siêu âm hình quạt trước mũi xe; vòng sóng và độ mờ nằm trong ảnh."""
    v, u = np.mgrid[0:256, 0:64] / np.array([255, 63]).reshape(2, 1, 1)
    vong = np.clip(1 - abs((v * 8 + 0.4) % 1 - 0.5) / 0.13, 0, 1) ** 0.8
    bien = np.clip((1 - abs(2 * u - 1)) / 0.12, 0, 1)
    a = (0.5 + 0.5 * vong) * (0.55 + 0.45 * bien) * (1 - 0.3 * v) * np.clip((1 - v) / 0.02, 0, 1)
    mau = _dai(v, [(0, mau_gan), (1, mau_xa)])
    mau = mau + (1 - mau) * (0.45 * vong)[..., None]
    anh = _anh(ten, _them_kenh(mau, a))
    vl = _vat_lieu(ten, anh, trong=True)
    vl.use_backface_culling = False
    R, G, n, m = CAM_BIEN + 0.15, math.radians(34), 28, 6
    dinh, mat, uv = [], [], []
    for i in range(m + 1):
        for j in range(n + 1):
            r, g = 0.06 + (R - 0.06) * i / m, G * (2 * j / n - 1)
            dinh.append((r * math.cos(g), r * math.sin(g), 0))
            uv.append((j / n, i / m))
    for i in range(m):
        for j in range(n):
            q = i * (n + 1) + j
            mat.append((q, q + n + 1, q + n + 2, q + 1))
    me = bpy.data.meshes.new(ten)
    me.from_pydata(dinh, [], mat)
    me.materials.append(vl)
    lop = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        lop.uv[lp.index].vector = uv[lp.vertex_index]
    o = bpy.data.objects.new(ten, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = xe
    o.location = (MUI - 0.03, 0, 0.2)
    return o


def muot(u):
    u = max(0.0, min(1.0, u))
    return u ** 3 * (u * (6 * u - 15) + 10)          # êm cả ở hai đầu, để lúc bẻ lái không bị giật


def lech(s):
    """Độ lệch của xe so với tim đường khi tránh vật."""
    return sum(-ben * LECH * muot((s - c + 2.15) / 1.7) * (1 - muot((s - c - 0.7) / 1.7)) for c, ben in CHUONG)


def vi_tri_xe(s, truoc, sau):
    """Hai trục bánh bám đường đi; trả về vị trí gốc xe, hướng xe, góc bẻ lái."""
    F, B = diem(s + truoc, lech(s + truoc)), diem(s - sau, lech(s - sau))
    huong = math.atan2((F - B).y, (F - B).x)
    e = 0.02
    t = diem(s + truoc + e, lech(s + truoc + e)) - F
    lai = (math.atan2(t.y, t.x) - huong + PI) % (2 * PI) - PI
    goc = B + Vector((math.cos(huong), math.sin(huong), 0)) * sau
    return goc, huong, lai


def chay_thu():
    """Quãng đường theo từng khung: chạy đều, giảm tốc khi phát hiện vật, dừng ở đích."""
    s, v, ra, dt = S_DAU, 0.0, [S_DAU] * 9, 1 / 24
    while s < S_CUOI - 0.003 and len(ra) < 500:
        dich = 3.3
        for c, _ in CHUONG:
            if -0.75 < c - (s + MUI) < CAM_BIEN:
                dich = 1.45
        dich = min(dich, math.sqrt(2 * 2.4 * max(0, S_CUOI - s)) + 0.02)
        v += max(-6 * dt, min(3.6 * dt, dich - v))
        s = min(S_CUOI, s + v * dt)
        ra.append(s)
    return ra + [S_CUOI] * 12


TEN = "chay_ne_vat_can"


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


def vet_duong(sau, quang):
    """Vệt xe để lại, dài dần theo xe. Mỗi dáng là vệt đã vẽ tới một thời điểm."""
    cuoi = quang[-1] - sau
    dau = quang[0] - sau
    BUOC = 9
    khung = list(range(8, len(quang) - 12, BUOC)) + [len(quang) - 1]
    moc = [quang[f] - sau for f in khung]
    # Mỗi mốc có sẵn một hàng đỉnh để vệt không bị gấp khúc
    cat = sorted(set([dau, cuoi] + [round(x, 4) for x in np.arange(dau, cuoi, 0.11)]))
    soi = [(0.0, 0.045, 0.019, 1), (0.275, 0.03, 0.014, 0), (-0.275, 0.03, 0.014, 0)]

    def dang(toi):
        d = []
        for lech_ngang, w, z, _ in soi:
            for s in cat:
                t = min(s, toi)
                p, q = diem(t, lech(t)), diem(t + 0.02, lech(t + 0.02))
                h = (q - p).normalized()
                n = Vector((-h.y, h.x, 0))
                d += [p + n * (lech_ngang + w) + Vector((0, 0, z)), p + n * (lech_ngang - w) + Vector((0, 0, z))]
        return d
    n = len(cat)
    mat = [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for q in range(3) for b in [q * 2 * n] for i in range(n - 1)]
    me = bpy.data.meshes.new("vet_duong")
    me.from_pydata(dang(cuoi), [], mat)
    me.materials.append(bpy.data.materials["mau_den"])
    me.materials.append(bpy.data.materials["mau_xanh_nhat"])
    for i, p in enumerate(me.polygons):
        p.material_index = soi[i // (n - 1)][3]
    o = bpy.data.objects.new("vet_duong", me)
    bpy.context.scene.collection.objects.link(o)
    o.shape_key_add(name="goc")
    for i, toi in enumerate(moc[:-1]):
        kb = o.shape_key_add(name=f"toi_{i:02d}")
        kb.data.foreach_set("co", [c for v in dang(toi) for c in v])
        kb.value = 0
    khoa = o.data.shape_keys
    ad = khoa.animation_data_create()
    for i, kb in enumerate(khoa.key_blocks[1:]):
        for j in (i - 1, i, i + 1):
            if 0 <= j < len(khung):
                kb.value = 1.0 if j == i else 0.0
                kb.keyframe_insert("value", frame=1 + khung[j])
        for f in (0, len(quang) - 1):
            if khung[max(0, i - 1)] <= f <= khung[i + 1]:
                continue
            kb.value = 1.0 if i == 0 and f == 0 else 0.0
            kb.keyframe_insert("value", frame=1 + f)
    gan_track(ad, "vet_duong")
    for i, kb in enumerate(khoa.key_blocks[1:]):
        kb.value = 1.0 if i == 0 else 0.0
    return o


def hoat_anh(xe, song, song_gap):
    quang = chay_thu()
    banh = {c.name: c for c in xe.children if c.name.startswith("banh")}
    truoc, sau = banh["banh_truoc_trai"].location.x, -banh["banh_sau_trai"].location.x
    r = 0.1163
    vat = [xe, *banh.values()]
    for o in vat:
        o.rotation_mode = "XYZ"
        o.animation_data_create()
    lan = {ten: 0.0 for ten in banh}
    cu, cu_h = None, 0.0
    for f, s in enumerate(quang):
        goc, h, lai = vi_tri_xe(s, truoc, sau)
        h = cu_h + (h - cu_h + PI) % (2 * PI) - PI   # góc liên tục, không nhảy vòng
        cu_h = h
        xe.location, xe.rotation_euler = goc, (0, 0, h)
        xe.keyframe_insert("location", frame=1 + f)
        xe.keyframe_insert("rotation_euler", frame=1 + f)
        H = Matrix.Translation(goc) @ Matrix.Rotation(h, 4, "Z")
        moi = {ten: H @ c.location for ten, c in banh.items()}
        for ten, c in banh.items():
            if cu:
                lan[ten] += (moi[ten] - cu[ten]).length / r
            c.rotation_euler = (0, lan[ten], lai if "truoc" in ten else 0)
            c.keyframe_insert("rotation_euler", frame=1 + f)
        cu = moi
    for o in vat:
        gan_track(o.animation_data, o.name)

    # Sóng: xanh khi đang dò, đổi cam khi có vật trong tầm, tắt khi đã qua
    def khung_tai(x):
        return next(f for f, s in enumerate(quang) if s >= x)
    NHO = 0.001
    moc = {song.name: [(0, NHO)], song_gap.name: [(0, NHO)]}
    for c, _ in CHUONG:
        thay = khung_tai(c - CAM_BIEN - MUI)
        mo, qua = thay - 12, khung_tai(c - 0.5)
        moc[song.name] += [(mo, NHO), (mo + 7, 1), (thay, 1), (thay + 1, NHO)]
        moc[song_gap.name] += [(thay, NHO), (thay + 1, 1), (qua, 1), (qua + 5, NHO)]
    for o in (song, song_gap):
        ad = o.animation_data_create()
        for f, k in moc[o.name] + [(len(quang) - 1, NHO)]:
            o.scale = (k, k, k)
            o.keyframe_insert("scale", frame=1 + f)
        gan_track(ad, o.name)
        o.scale = (NHO,) * 3
    vet_duong(sau, quang)
    canh = bpy.context.scene
    canh.render.fps = 24
    canh.frame_start, canh.frame_end = 1, len(quang)
    canh.frame_set(1)
    print(f"Đã làm {TEN}: {len(quang) / 24:.1f} giây; sóng {moc}")


def dung():
    san()
    vat_can()
    xe = lay_xe()
    song = hinh_quat("vung_song", xe, "18C25A", "C9E84A")
    song_gap = hinh_quat("vung_song_gap_vat", xe, "FF3B1F", "FFB020")
    hoat_anh(xe, song, song_gap)


if __name__ == "__main__":
    dich = THU_MUC / "lop7.blend"
    if dich.exists() and "--ghi-de" not in sys.argv:
        sys.exit("Đã có lop7.blend. Thêm -- --ghi-de nếu chắc chắn muốn dựng lại từ đầu.")
    bpy.ops.wm.open_mainfile(filepath=str(THU_MUC.parent / "mau" / "mau.blend"))
    dung()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(dich), compress=True)
    print("Đã dựng:", dich)
