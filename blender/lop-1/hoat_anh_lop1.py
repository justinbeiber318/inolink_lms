"""Thêm hoạt ảnh qua_duong vào lop1.blend. Chỉ thay hoạt ảnh, không dựng lại cảnh.

blender blender/lop-1/lop1.blend --background --python blender/lop-1/hoat_anh_lop1.py

Diễn biến (24 khung hình/giây):
  1-24    đèn xanh, ô tô chạy tới
  25-54   đèn vàng, ô tô giảm tốc
  55      đèn đỏ;  66: ô tô dừng hẳn trước vạch
  70      đèn đi bộ đổi từ đỏ sang xanh
  74-97   bạn nhỏ nhìn hai bên
  98-248  bạn nhỏ đi trên vạch tới cổng trường
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

TEN = "qua_duong"
CUOI = 258
VANG, DO = 25, 55                       # khung đèn đổi sang vàng, đỏ
DI_BO = 70                              # khung đèn đi bộ bật xanh, sau khi xe đã dừng hẳn
XE_DAU, XE_CUOI, PHANH, DUNG = -3.45, -1.42, 30, 66
DI, SO_BUOC, KHUNG_BUOC = 98, 15, 10    # khung bắt đầu đi, số bước, số khung mỗi bước
HE = 0.12
HONG, GOC_CHAN = 0.47, math.radians(24)
SAI_CHAN = 2 * HONG * math.sin(GOC_CHAN)  # quãng đường một bước, để chân trụ không trượt


def muot(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---------- Ghi hoạt ảnh ----------
def ghi(vat, duong_dan, gia_tri):
    """gia_tri: {khung: giá trị}. Nội suy tuyến tính giữa các khung."""
    chu = vat
    for khung, gt in gia_tri.items():
        setattr(chu, duong_dan, gt)
        chu.keyframe_insert(duong_dan, frame=khung)


def day_xuong_nla(chu, ten_action):
    ad = chu.animation_data
    ac = ad.action
    ac.name = ten_action
    for lop in ac.layers:
        for dai in lop.strips:
            for tui in dai.channelbags:
                for fc in tui.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = "LINEAR"
    khe = ad.action_slot
    track = ad.nla_tracks.new()
    track.name = TEN
    dai = track.strips.new(TEN, 1, ac)
    dai.action_slot = khe
    ad.action = None


def xoa_cu(vat):
    vat.animation_data_clear()
    khoa = vat.data.shape_keys
    if khoa:
        khoa.animation_data_clear()
        vat.shape_key_clear()


# ---------- Đèn ----------
def den():
    """Kính sáng đi ra trước khi bật, thụt vào hộp đèn khi tắt."""
    vat = bpy.data.objects
    # Hướng mặt đèn: từ tâm cột tới kính tắt, bỏ phần cao
    huong = vat["den_do"].location - vat["cot_den"].location
    huong.z = 0
    huong.normalize()
    lich = {"xanh": ((1, True), (VANG - 1, True), (VANG, False), (CUOI, False)),
            "vang": ((1, False), (VANG - 1, False), (VANG, True), (DO - 1, True), (DO, False), (CUOI, False)),
            "do": ((1, False), (DO - 1, False), (DO, True), (CUOI, True))}
    for ten, moc in lich.items():
        sang, tat = vat[f"den_{ten}_sang"], vat[f"den_{ten}"].location
        xoa_cu(sang)
        ghi(sang, "location", {k: tat + huong * (0.008 if bat else -0.082) for k, bat in moc})
        day_xuong_nla(sang, f"{TEN}_{sang.name}")


def den_di_bo():
    """Đỏ sáng lúc xe còn chạy; xe dừng hẳn thì đỏ thụt vào, xanh đẩy ra."""
    vat = bpy.data.objects
    hop = vat["den_di_bo"].location
    for ten, bat_dau, ve_sau in (("do", True, False), ("xanh", False, True)):
        sang = vat[f"den_di_bo_{ten}_sang"]
        xoa_cu(sang)
        huong = Vector((0.2, -0.98, 0)).normalized()
        giua = Vector((hop.x, hop.y, sang.location.z))
        ghi(sang, "location", {k: giua + huong * (0.106 if bat else 0.03) for k, bat in
                               ((1, bat_dau), (DI_BO - 1, bat_dau), (DI_BO, ve_sau), (CUOI, ve_sau))})
        day_xuong_nla(sang, f"{TEN}_{sang.name}")


# ---------- Ô tô ----------
def o_to():
    xe = bpy.data.objects["o_to"]
    v = (XE_CUOI - XE_DAU) / ((PHANH - 1) + (DUNG - PHANH) / 2)

    def quang_duong(f):
        if f <= PHANH:
            return v * (f - 1)
        t = min(f, DUNG) - PHANH
        return v * (PHANH - 1) + v * t - v * t * t / (2 * (DUNG - PHANH))

    khung = [*range(1, DUNG + 1), CUOI]
    xoa_cu(xe)
    y, z = xe.location.y, xe.location.z
    ghi(xe, "location", {f: (XE_DAU + quang_duong(f), y, z) for f in khung})
    day_xuong_nla(xe, f"{TEN}_o_to")
    for banh in xe.children:
        xoa_cu(banh)
        banh.rotation_mode = "XYZ"        # đang là Quaternion thì Blender bỏ qua keyframe rotation_euler
        r = banh.dimensions.z / 2
        ghi(banh, "rotation_euler", {f: (0, quang_duong(f) / r, 0) for f in khung})
        day_xuong_nla(banh, f"{TEN}_{banh.name}")


# ---------- Bạn nhỏ ----------
def tao_shape_key(be):
    """Dáng đi và quay đầu, tính từ dáng đứng. Mặt bạn nhỏ hướng +Y."""
    luoi = be.data
    than = {v for p in luoi.polygons if p.material_index == 0 for v in p.vertices}
    goc = [v.co.copy() for v in luoi.vertices]

    def xoay(p, tam, a, truc="X"):
        return tam + Matrix.Rotation(a, 3, truc) @ (p - tam)

    def tay_chan(p, chan_phai, nhac_phai=0.0, nhac_trai=0.0):
        """chan_phai: 1 là chân phải (+X) ra trước, -1 là ra sau. Tay vung ngược chân."""
        ben = 1 if p.x > 0 else -1
        ax = abs(p.x)
        tay = muot(0.145, 0.18, ax) * muot(0.735, 0.62, p.z) if 0.3 < p.z < 0.735 else 0
        if tay > 0:
            return xoay(p, Vector((p.x, 0, 0.70)), -ben * chan_phai * math.radians(26) * tay)
        chan = muot(HONG, 0.37, p.z) * (muot(0, 0.045, ax) if p.z > 0.36 else 1)
        if chan <= 0:
            return p.copy()
        nhac = nhac_phai if ben > 0 else nhac_trai
        q = p.copy()
        if nhac:                          # co gối: cẳng chân gập ra sau, đùi đưa ra trước
            q = xoay(q, Vector((p.x, 0, 0.24)), -math.radians(48) * nhac * muot(0.29, 0.19, p.z))
            return xoay(q, Vector((p.x, 0, HONG)), math.radians(20) * nhac * chan)
        return xoay(q, Vector((p.x, 0, HONG)), ben * chan_phai * GOC_CHAN * chan)

    def dau(p, a):
        return xoay(p, Vector((0, 0, 0)), a * muot(0.755, 0.85, p.z), "Z")

    dang = {"buoc_phai": lambda p: tay_chan(p, 1), "buoc_trai": lambda p: tay_chan(p, -1),
            "nhac_phai": lambda p: tay_chan(p, 0, nhac_phai=1), "nhac_trai": lambda p: tay_chan(p, 0, nhac_trai=1),
            "nhin_trai": lambda p: dau(p, math.radians(42)), "nhin_phai": lambda p: dau(p, -math.radians(42))}
    be.shape_key_add(name="dung", from_mix=False)
    for ten, ham in dang.items():
        k = be.shape_key_add(name=ten, from_mix=False)
        for i in than:
            k.data[i].co = ham(goc[i])
    return luoi.shape_keys


def do_cao(s, y0):
    """Độ cao thân người sau s bước. Chân trụ của bước k đứng yên tại y0 + k * SAI_CHAN.

    Chỉ hạ người khi chân sau đã rời vỉa hè, và nâng người trước khi chân trước đặt lên vỉa hè.
    """
    xuong = math.floor((-2.9 - y0) / SAI_CHAN)   # bước cuối còn đứng trên vỉa hè phía trước
    len_he = math.ceil((1.1 - y0) / SAI_CHAN)    # bước đầu đặt lên vỉa hè phía trường
    return HE * (1 - muot(xuong + 0.55, xuong + 0.95, s) + muot(len_he - 0.85, len_he - 0.5, s))


def ban_nho():
    be = bpy.data.objects["ban_nho"]
    xoa_cu(be)
    x, y0 = be.location.x, -3.35
    khoa = tao_shape_key(be)
    het = DI + SO_BUOC * KHUNG_BUOC

    def pha(f):
        """p: 1 là chân phải trước hết cỡ, -1 là chân trái. nhac: độ co của chân đang đưa tới."""
        if not DI <= f <= het:
            return 0.0, 0.0, 0.0
        s = (f - DI) / KHUNG_BUOC         # số bước đã đi; nửa bước đầu và cuối là lấy đà, dừng
        k = math.floor(s + 0.5)           # bước thứ k, đi từ thế k-1/2 tới k+1/2
        u = s + 0.5 - k                   # tiến độ trong bước, 0..1
        dau_ben = 1 if k % 2 == 0 else -1
        p = dau_ben * (2 * u - 1)
        nhac = math.sin(math.pi * u)
        if s < 0.5 or s > SO_BUOC - 0.5:  # nửa bước lấy đà và nửa bước dừng: từ đứng thẳng nhấc lên rồi đặt xuống
            nhac = 0.6 * math.sin(2 * math.pi * min(s, SO_BUOC - s))
        return p, nhac if dau_ben > 0 else 0.0, nhac if dau_ben < 0 else 0.0

    # Điểm thấp nhất của từng dáng, để bàn chân luôn vừa chạm đất, không lún
    cao = {}
    for k in khoa.key_blocks:
        co = np.empty(len(k.data) * 3, np.float32)
        k.data.foreach_get("co", co)
        cao[k.name] = co[2::3].copy()
    dung = cao["dung"]

    def thap_nhat(trong_so):
        return float((dung + sum(w * (cao[ten] - dung) for ten, w in trong_so.items() if w)).min() - dung.min())

    vi_tri, kenh = {1: (x, y0, HE)}, {k.name: {1: 0.0} for k in khoa.key_blocks[1:]}
    for f in range(DI, het + 1):
        p, co_phai, co_trai = pha(f)
        y = y0 + SAI_CHAN * (f - DI) / KHUNG_BUOC
        trong_so = {"buoc_phai": max(0, p), "buoc_trai": max(0, -p), "nhac_phai": co_phai, "nhac_trai": co_trai}
        vi_tri[f] = (x, y, do_cao((f - DI) / KHUNG_BUOC, y0) - thap_nhat(trong_so))
        for ten, gt in trong_so.items():
            kenh[ten][f] = gt
    vi_tri[CUOI] = vi_tri[het]
    for f, trai, phai in ((74, 0, 0), (78, 1, 0), (82, 1, 0), (85, 0, 0), (88, 0, 1), (92, 0, 1), (97, 0, 0)):
        kenh["nhin_trai"][f], kenh["nhin_phai"][f] = trai, phai
    ghi(be, "location", vi_tri)
    day_xuong_nla(be, f"{TEN}_ban_nho")
    for ten, gt in kenh.items():
        gt.setdefault(DI - 1, 0.0)        # đứng yên tới lúc bắt đầu đi, không thì chân co dần khi đang chờ
        gt.setdefault(CUOI, 0.0)
        khoi = khoa.key_blocks[ten]
        for f, v in sorted(gt.items()):
            khoi.value = v
            khoi.keyframe_insert("value", frame=f)
    day_xuong_nla(khoa, f"{TEN}_ban_nho_dang")
    print(f"Bạn nhỏ đi từ y={y0} tới y={vi_tri[het][1]:.2f}, mỗi bước {SAI_CHAN:.3f} m")


def lam_hoat_anh():
    canh = bpy.context.scene
    canh.frame_start, canh.frame_end = 1, CUOI
    canh.frame_set(1)
    for ac in [ac for ac in bpy.data.actions if ac.name.startswith(TEN)]:
        bpy.data.actions.remove(ac)       # bỏ hoạt ảnh của lần chạy trước
    den()
    den_di_bo()
    o_to()
    ban_nho()
    canh.frame_set(1)


if __name__ == "__main__":
    lam_hoat_anh()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_mainfile(compress=True)
    print("Đã thêm hoạt ảnh:", bpy.data.filepath)
