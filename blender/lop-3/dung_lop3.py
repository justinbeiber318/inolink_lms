"""Dựng bài lớp 3 – Hệ Mặt Trời. Chạy lại ra cùng kết quả và GHI ĐÈ lop3.blend.

blender blender/mau/mau.blend --background --python blender/lop-3/dung_lop3.py

Hình các thiên thể lấy từ tai_ve.blend, do lay_model.py tạo từ model tải về.
Kích thước và khoảng cách không theo tỉ lệ thật. Nguồn model và ảnh: xem docs/NGUON_TAI_NGUYEN.md.
"""
import random
from math import cos, pi, radians, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

THU_MUC = Path(__file__).resolve().parent
CAO = 0.8           # độ cao mặt phẳng quỹ đạo so với sàn
KHUNG_DAU = 1
DAI_QUAY_QUANH = 480  # 20 giây: đủ để mọi hành tinh về chỗ cũ, lặp không bị giật
DAI_TU_QUAY = 192     # 8 giây

# tên: (bán kính, bán kính quỹ đạo, góc ban đầu, số vòng trong quay_quanh, độ nghiêng trục)
# Số vòng là số nguyên, càng xa Mặt Trời càng chậm; không theo tỉ lệ thật.
HANH_TINH = {
    "sao_thuy": (0.08, 0.92, -50, 8, 0),
    "sao_kim": (0.14, 1.25, 200, 7, 0),
    "trai_dat": (0.19, 1.80, -75, 6, 23.4),
    "sao_hoa": (0.12, 2.36, 15, 5, 25.2),
    "sao_moc": (0.32, 3.22, 145, 4, 3.1),
    "sao_tho": (0.22, 3.93, -30, 3, 26.7),
    "sao_thien_vuong": (0.16, 4.48, 70, 2, 97.8),
    "sao_hai_vuong": (0.16, 4.81, -125, 1, 28.3),
}
BK_MAT_TROI = 0.66
BK_MAT_TRANG, QD_MAT_TRANG, VONG_MAT_TRANG, GOC_MAT_TRANG = 0.055, 0.30, 12, 20
# Vành đai lặp lại 4 lần quanh vòng tròn, nên quay 4,5 vòng là hình trùng khít để lặp hoạt ảnh
BK_VANH_DAI, RONG_VANH_DAI, SO_DA, LAP_DA, VONG_VANH_DAI = 2.68, 0.13, 40, 4, 4.5
VI_DO, KINH_DO = 21.0, 105.8  # điểm đánh dấu đặt ở Việt Nam


def vat_lieu_anh(ten, file_anh, phat_sang=False, trong_suot=False):
    vl = bpy.data.materials.new(ten)
    vl.use_nodes = True
    cay = vl.node_tree
    n = next(n for n in cay.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Roughness"].default_value = 0.9
    anh = cay.nodes.new("ShaderNodeTexImage")
    anh.image = bpy.data.images.load(str(THU_MUC / "anh" / file_anh))
    if phat_sang:
        n.inputs["Base Color"].default_value = (0, 0, 0, 1)
        cay.links.new(anh.outputs["Color"], n.inputs["Emission Color"])
        n.inputs["Emission Strength"].default_value = 1
    else:
        cay.links.new(anh.outputs["Color"], n.inputs["Base Color"])
    if trong_suot:
        cay.links.new(anh.outputs["Alpha"], n.inputs["Alpha"])
        vl.surface_render_method = "BLENDED"
        # Ánh sáng chiếu gần song song với vành nên vành rất tối, cho tự sáng nhẹ để dễ nhận ra
        cay.links.new(anh.outputs["Color"], n.inputs["Emission Color"])
        n.inputs["Emission Strength"].default_value = 0.4
    return vl


def them_cau(bm, r, doan=16, vong=8):
    bmesh.ops.create_uvsphere(bm, u_segments=doan, v_segments=vong, radius=r)
    for f in bm.faces:
        f.smooth = True


def them_thien_the(bm, ten, r):
    """Quả cầu bán kính 1 từ tai_ve.blend, cực Bắc +Z, kinh tuyến gốc +X."""
    bm.from_mesh(bpy.data.meshes[ten])
    bm.transform(Matrix.Scale(r, 4))


def them_vanh_dai(bm):
    """Đá rải quanh vành: rải một phần tư vòng rồi lặp lại."""
    rd = random.Random(3)
    for k in range(SO_DA):
        me = bpy.data.meshes[f"da_{k % 8 + 1}"]
        r = BK_VANH_DAI + rd.uniform(-RONG_VANH_DAI, RONG_VANH_DAI)
        goc = 2 * pi / LAP_DA * (k + rd.uniform(0, 1)) / SO_DA
        co = rd.uniform(0.012, 0.038)
        hinh = (Matrix.Translation((r, 0, rd.uniform(-0.05, 0.05)))
                @ Matrix.Rotation(rd.uniform(0, 2 * pi), 4, Vector([rd.uniform(-1, 1) for _ in range(3)]))
                @ Matrix.Diagonal((co, co * rd.uniform(0.55, 0.9), co * rd.uniform(0.5, 0.8), 1)))
        for lap in range(LAP_DA):
            truoc = len(bm.verts)
            bm.from_mesh(me)
            bm.verts.ensure_lookup_table()
            bmesh.ops.transform(bm, matrix=Matrix.Rotation(goc + 2 * pi * lap / LAP_DA, 4, "Z") @ hinh,
                                verts=bm.verts[truoc:])


def them_vanh(bm, trong, ngoai, doan=64):
    """Vành phẳng, u chạy từ mép trong ra mép ngoài. Dùng vật liệu thứ hai."""
    uv = bm.loops.layers.uv.verify()
    vong = [[bm.verts.new((r * cos(2 * pi * i / doan), r * sin(2 * pi * i / doan), 0))
             for i in range(doan)] for r in (trong, ngoai)]
    for i in range(doan):
        k = (i + 1) % doan
        f = bm.faces.new((vong[0][i], vong[1][i], vong[1][k], vong[0][k]))
        f.material_index = 1
        for lop, toa_do in zip(f.loops, ((0, .5), (1, .5), (1, .5), (0, .5))):
            lop[uv].uv = toa_do


def vat_lieu_quy_dao():
    """Đường quỹ đạo tự sáng màu cam như model gốc, để thấy rõ trên nền trời tối."""
    vl = bpy.data.materials.new("quy_dao_sang")
    vl.use_nodes = True
    n = next(n for n in vl.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (0, 0, 0, 1)
    n.inputs["Emission Color"].default_value = (0.55, 0.16, 0.04, 1)
    n.inputs["Emission Strength"].default_value = 1
    return vl


def them_ong_tron(bm, r, day, doan=128, canh=6):
    vong = [[bm.verts.new(((r + day * cos(2 * pi * j / canh)) * cos(2 * pi * i / doan),
                           (r + day * cos(2 * pi * j / canh)) * sin(2 * pi * i / doan),
                           day * sin(2 * pi * j / canh))) for j in range(canh)]
            for i in range(doan)]
    for i in range(doan):
        for j in range(canh):
            a, b = (i + 1) % doan, (j + 1) % canh
            bm.faces.new((vong[i][j], vong[a][j], vong[a][b], vong[i][b])).smooth = True


def tao_vat(ten, bm, vat_lieu, vi_tri, nghieng=0):
    """Độ nghiêng áp thẳng vào mesh nên rotation của vật vẫn bằng 0."""
    if nghieng:
        bm.transform(Matrix.Rotation(radians(nghieng), 4, "X"))
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    for vl in vat_lieu:
        me.materials.append(vl)
    o = bpy.data.objects.new(ten, me)
    o.location = vi_tri
    bpy.context.scene.collection.objects.link(o)
    return o


def tren_quy_dao(r, goc):
    return Vector((r * cos(goc), r * sin(goc), 0))


def day_xuong_nla(o, ten):
    """Đặt keyframe tuyến tính rồi đẩy action xuống một NLA track."""
    ac = o.animation_data.action
    ac.name = f"{ten}_{o.name}"
    for lop in ac.layers:
        for dai in lop.strips:
            for tui in dai.channelbags:
                for fc in tui.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = "LINEAR"
    khe = o.animation_data.action_slot
    track = o.animation_data.nla_tracks.new()
    track.name = ten
    dai = track.strips.new(ten, KHUNG_DAU, ac)
    dai.action_slot = khe
    o.animation_data.action = None


def main():
    canh = bpy.context.scene
    if canh.objects:
        raise SystemExit("Hãy mở blender/mau/mau.blend (file trống) rồi chạy script này")
    tam = Vector((0, 0, CAO))
    mau = bpy.data.materials
    vat = {}

    with bpy.data.libraries.load(str(THU_MUC / "tai_ve.blend")) as (nguon, dich):
        dich.meshes = nguon.meshes
    tai_ve = list(dich.meshes)

    bm = bmesh.new()
    them_thien_the(bm, "mat_troi", BK_MAT_TROI)
    tao_vat("mat_troi", bm, [vat_lieu_anh("be_mat_mat_troi", "mat_troi.jpg", phat_sang=True)], tam)

    for ten, (r, qd, goc, _, nghieng) in HANH_TINH.items():
        bm = bmesh.new()
        them_thien_the(bm, ten, r)
        vl = [vat_lieu_anh("be_mat_" + ten, ten + ".jpg")]
        if ten == "sao_tho":
            them_vanh(bm, r * 1.24, r * 1.75)
            vl.append(vat_lieu_anh("vanh_sao_tho", "vanh_sao_tho.png", trong_suot=True))
        # Trái Đất cần tự quay quanh trục nghiêng nên giữ độ nghiêng ở rotation
        vat[ten] = tao_vat(ten, bm, vl, tam + tren_quy_dao(qd, radians(goc)),
                           0 if ten == "trai_dat" else nghieng)

    trai_dat = vat["trai_dat"]
    r_td, qd_td, goc_td, vong_td, nghieng_td = HANH_TINH["trai_dat"]
    trai_dat.rotation_mode = "ZYX"  # tự quay quanh Z trước, rồi mới nghiêng theo X
    # Lúc đầu điểm đánh dấu quay về Mặt Trời, tức là ban ngày
    xoay_dau = radians(goc_td + 180 - KINH_DO)
    trai_dat.rotation_euler = (radians(nghieng_td), 0, xoay_dau)

    bm = bmesh.new()
    them_thien_the(bm, "mat_trang", BK_MAT_TRANG)
    vat["mat_trang"] = mat_trang = tao_vat(
        "mat_trang", bm, [vat_lieu_anh("be_mat_mat_trang", "mat_trang.jpg")],
        trai_dat.location + tren_quy_dao(QD_MAT_TRANG, radians(GOC_MAT_TRANG)))

    bm = bmesh.new()
    them_cau(bm, 0.016)
    vi_do, kinh_do = radians(VI_DO), radians(KINH_DO)
    dau = tao_vat("diem_danh_dau", bm, [mau["mau_do"]], r_td * Vector((
        cos(vi_do) * cos(kinh_do), cos(vi_do) * sin(kinh_do), sin(vi_do))))
    dau.parent = trai_dat

    bm = bmesh.new()
    for _, qd, *_ in HANH_TINH.values():
        them_ong_tron(bm, qd, 0.004)
    tao_vat("quy_dao", bm, [vat_lieu_quy_dao()], tam)

    bm = bmesh.new()
    them_vanh_dai(bm)
    vat["vanh_dai_tieu_hanh_tinh"] = vanh_dai = tao_vat(
        "vanh_dai_tieu_hanh_tinh", bm, [mau["mau_xam_nhat"]], tam)
    for me in tai_ve:
        bpy.data.meshes.remove(me)

    # tu_quay: ngược chiều kim đồng hồ khi nhìn từ cực Bắc, tức là góc Z tăng
    for khung, them in ((0, 0), (DAI_TU_QUAY, 2 * pi)):
        trai_dat.rotation_euler.z = xoay_dau + them
        trai_dat.keyframe_insert("rotation_euler", frame=KHUNG_DAU + khung)
    trai_dat.rotation_euler.z = xoay_dau
    day_xuong_nla(trai_dat, "tu_quay")

    # quay_quanh: keyframe dày trên đường tròn, để trục Trái Đất giữ nguyên hướng
    for khung in range(0, DAI_QUAY_QUANH + 1, 2):
        t = 2 * pi * khung / DAI_QUAY_QUANH
        for ten, (_, qd, goc, vong, _) in HANH_TINH.items():
            vat[ten].location = tam + tren_quy_dao(qd, radians(goc) + vong * t)
            vat[ten].keyframe_insert("location", frame=KHUNG_DAU + khung)
        vanh_dai.rotation_euler.z = VONG_VANH_DAI * t
        vanh_dai.keyframe_insert("rotation_euler", frame=KHUNG_DAU + khung)
        mat_trang.location = trai_dat.location + tren_quy_dao(
            QD_MAT_TRANG, radians(GOC_MAT_TRANG) + VONG_MAT_TRANG * t)
        mat_trang.rotation_euler.z = VONG_MAT_TRANG * t  # luôn quay một mặt về Trái Đất
        mat_trang.keyframe_insert("location", frame=KHUNG_DAU + khung)
        mat_trang.keyframe_insert("rotation_euler", frame=KHUNG_DAU + khung)
    mat_trang.rotation_euler.z = vanh_dai.rotation_euler.z = 0
    for o in vat.values():
        day_xuong_nla(o, "quay_quanh")

    canh.frame_end = KHUNG_DAU + DAI_QUAY_QUANH
    canh.frame_set(KHUNG_DAU)
    bpy.context.preferences.filepaths.save_version = 0
    dich = str(THU_MUC / "lop3.blend")
    bpy.ops.wm.save_as_mainfile(filepath=dich, compress=True)
    bpy.ops.file.make_paths_relative()  # ảnh trỏ tương đối để máy khác mở được
    bpy.ops.wm.save_mainfile(compress=True)
    print("Đã tạo:", dich)


main()
