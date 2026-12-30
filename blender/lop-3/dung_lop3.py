"""Dựng bài lớp 3 – Hệ Mặt Trời. Chạy lại ra cùng kết quả và GHI ĐÈ lop3.blend.

blender blender/mau/mau.blend --background --python blender/lop-3/dung_lop3.py

Mặt Trời lấy từ tai_ve.blend (lay_model.py tạo từ model tải về). Ảnh bề mặt hành tinh do lay_anh.py chỉnh sẵn.
Kích thước và khoảng cách không theo tỉ lệ thật. Nguồn model và ảnh: xem docs/NGUON_TAI_NGUYEN.md.
"""
import random
from math import cos, pi, radians, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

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
    "sao_moc": (0.31, 3.20, 145, 4, 3.1),
    "sao_tho": (0.20, 3.92, -30, 3, 26.7),
    "sao_thien_vuong": (0.135, 4.50, 70, 2, 97.8),
    "sao_hai_vuong": (0.145, 4.83, -125, 1, 28.3),
}
BK_MAT_TROI = 0.66
VANH_SAO_THO, VANH_THIEN_VUONG = (1.22, 1.98), (1.23, 1.28)  # mép trong, mép ngoài so với bán kính hành tinh
GO_GHE = {"sao_thuy", "trai_dat", "mat_trang", "sao_hoa"}      # có bản đồ gồ ghề <tên>_gho.jpg
# Quầng khí quyển: màu và các lớp vỏ (bán kính, độ đục), càng ra ngoài càng mờ
KHI_QUYEN = {
    "trai_dat": ((0.30, 0.62, 1.0), tuple((1.010 + 0.0125 * i, 0.20 - 0.022 * i) for i in range(8))),
    "sao_kim": ((1.0, 0.80, 0.45), ((1.014, 0.16), (1.030, 0.10), (1.048, 0.06))),
    "sao_thien_vuong": ((0.55, 0.95, 1.0), ((1.014, 0.16), (1.030, 0.10), (1.048, 0.06))),
    "sao_hai_vuong": ((0.25, 0.50, 1.0), ((1.014, 0.18), (1.030, 0.12), (1.048, 0.07))),
}
BK_MAT_TRANG, QD_MAT_TRANG, VONG_MAT_TRANG, GOC_MAT_TRANG = 0.055, 0.30, 12, 20
# Vành đai lặp lại 4 lần quanh vòng tròn, nên quay 4,5 vòng là hình trùng khít để lặp hoạt ảnh
BK_VANH_DAI, RONG_VANH_DAI, SO_DA, LAP_DA, VONG_VANH_DAI = 2.68, 0.13, 40, 4, 4.5
VI_DO, KINH_DO = 21.0, 105.8  # điểm đánh dấu đặt ở Việt Nam


def vat_lieu_anh(ten, file_anh, phat_sang=False, trong_suot=False, gho=None):
    vl = bpy.data.materials.new(ten)
    vl.use_nodes = True
    cay = vl.node_tree
    n = next(n for n in cay.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Roughness"].default_value = 0.9
    anh = cay.nodes.new("ShaderNodeTexImage")
    anh.image = bpy.data.images.load(str(THU_MUC / "anh" / file_anh), check_existing=True)
    if phat_sang:
        n.inputs["Base Color"].default_value = (0, 0, 0, 1)
        cay.links.new(anh.outputs["Color"], n.inputs["Emission Color"])
        n.inputs["Emission Strength"].default_value = 1
    else:
        cay.links.new(anh.outputs["Color"], n.inputs["Base Color"])
    if gho:
        anh_gho, pt = cay.nodes.new("ShaderNodeTexImage"), cay.nodes.new("ShaderNodeNormalMap")
        anh_gho.image = bpy.data.images.load(str(THU_MUC / "anh" / gho), check_existing=True)
        anh_gho.image.colorspace_settings.name = "Non-Color"
        cay.links.new(anh_gho.outputs["Color"], pt.inputs["Color"])
        cay.links.new(pt.outputs["Normal"], n.inputs["Normal"])
    if trong_suot:
        cay.links.new(anh.outputs["Alpha"], n.inputs["Alpha"])
        vl.surface_render_method = "BLENDED"
        # Ánh sáng chiếu gần song song với vành nên vành rất tối, cho tự sáng nhẹ để dễ nhận ra
        cay.links.new(anh.outputs["Color"], n.inputs["Emission Color"])
        n.inputs["Emission Strength"].default_value = 0.75
    return vl


def vat_lieu_mau(ten, mau, duc=1.0, sang=0.0):
    vl = bpy.data.materials.new(ten)
    vl.use_nodes = True
    n = next(n for n in vl.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*mau, 1)
    n.inputs["Roughness"].default_value = 1
    n.inputs["Alpha"].default_value = duc
    n.inputs["Emission Color"].default_value = (*mau, 1)
    n.inputs["Emission Strength"].default_value = sang
    if duc < 1:
        vl.surface_render_method = "BLENDED"
    return vl


def them_cau(bm, r, doan=16, vong=8):
    bmesh.ops.create_uvsphere(bm, u_segments=doan, v_segments=vong, radius=r)
    for f in bm.faces:
        f.smooth = True


def them_hanh_tinh(bm, r, doan=72, vong=36, vl=0, lat=False):
    """Quả cầu có UV theo kinh vĩ độ: giữa ảnh (kinh tuyến gốc) hướng +X, cực Bắc +Z.

    lat: lật mặt vào trong, để chỉ thấy phần vỏ ló ra quanh mép hành tinh (quầng khí quyển).
    """
    uv = bm.loops.layers.uv.verify()
    luoi = [[bm.verts.new((r * sin(pi * j / vong) * cos(2 * pi * i / doan - pi),
                           r * sin(pi * j / vong) * sin(2 * pi * i / doan - pi), r * cos(pi * j / vong)))
             for i in range(doan)] for j in range(1, vong)]
    bac, nam = bm.verts.new((0, 0, r)), bm.verts.new((0, 0, -r))

    def mat(goc):
        f = bm.faces.new([v for v, _ in (goc[::-1] if lat else goc)])
        f.smooth, f.material_index = True, vl
        for lop, (_, t) in zip(f.loops, goc[::-1] if lat else goc):
            lop[uv].uv = (t[0] / doan, 1 - t[1] / vong)

    for i in range(doan):
        k = (i + 1) % doan
        mat([(bac, (i + .5, 0)), (luoi[0][i], (i, 1)), (luoi[0][k], (i + 1, 1))])
        mat([(nam, (i + .5, vong)), (luoi[-1][k], (i + 1, vong - 1)), (luoi[-1][i], (i, vong - 1))])
        for j in range(vong - 2):
            mat([(luoi[j][i], (i, j + 1)), (luoi[j + 1][i], (i, j + 2)),
                 (luoi[j + 1][k], (i + 1, j + 2)), (luoi[j][k], (i + 1, j + 1))])


def them_thien_the(bm, ten, r):
    """Quả cầu bán kính 1 từ tai_ve.blend, cực Bắc +Z, kinh tuyến gốc +X."""
    bm.from_mesh(bpy.data.meshes[ten])
    bm.transform(Matrix.Scale(r, 4))


def tao_da(rd):
    """Một viên đá méo mó: khối cầu bị bóp và đục lõm bằng nhiễu."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1, calc_uvs=True)
    lech = Vector([rd.uniform(-50, 50) for _ in range(3)])
    for v in bm.verts:
        v.co *= 1 + 0.42 * noise.noise(v.co * 1.1 + lech) + 0.22 * noise.noise(v.co * 2.6 + lech)
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new("da")
    bm.to_mesh(me)
    bm.free()
    return me


def them_vanh_dai(bm):
    """Đá rải quanh vành: rải một phần tư vòng rồi lặp lại."""
    rd = random.Random(3)
    cac_da = [tao_da(rd) for _ in range(8)]
    for k in range(SO_DA):
        r = BK_VANH_DAI + rd.uniform(-RONG_VANH_DAI, RONG_VANH_DAI)
        goc = 2 * pi / LAP_DA * (k + rd.uniform(0, 1)) / SO_DA
        co = 0.010 + 0.026 * rd.random() ** 2
        hinh = (Matrix.Translation((r, 0, rd.uniform(-0.05, 0.05)))
                @ Matrix.Rotation(rd.uniform(0, 2 * pi), 4, Vector([rd.uniform(-1, 1) for _ in range(3)]))
                @ Matrix.Diagonal((co, co * rd.uniform(0.6, 0.9), co * rd.uniform(0.55, 0.8), 1)))
        for lap in range(LAP_DA):
            truoc = len(bm.verts)
            bm.from_mesh(cac_da[k % 8])
            bm.verts.ensure_lookup_table()
            bmesh.ops.transform(bm, matrix=Matrix.Rotation(goc + 2 * pi * lap / LAP_DA, 4, "Z") @ hinh,
                                verts=bm.verts[truoc:])
    for me in cac_da:
        bpy.data.meshes.remove(me)


def them_vanh(bm, trong, ngoai, doan=96):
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
    """Đường quỹ đạo mảnh, tự sáng nhẹ màu xanh xám như ảnh minh họa, không lấn át hành tinh."""
    vl = bpy.data.materials.new("quy_dao_sang")
    vl.use_nodes = True
    n = next(n for n in vl.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (0, 0, 0, 1)
    n.inputs["Emission Color"].default_value = (0.13, 0.19, 0.32, 1)
    n.inputs["Emission Strength"].default_value = 1
    return vl


def them_ong_tron(bm, r, day, doan=160, canh=4):
    vong = [[bm.verts.new(((r + day * cos(2 * pi * j / canh)) * cos(2 * pi * i / doan),
                           (r + day * cos(2 * pi * j / canh)) * sin(2 * pi * i / doan),
                           day * sin(2 * pi * j / canh))) for j in range(canh)]
            for i in range(doan)]
    for i in range(doan):
        for j in range(canh):
            a, b = (i + 1) % doan, (j + 1) % canh
            bm.faces.new((vong[i][j], vong[a][j], vong[a][b], vong[i][b])).smooth = True


def tao_vat(ten, bm, vat_lieu, vi_tri, nghieng=0, phap_cau=False):
    """Độ nghiêng áp thẳng vào mesh nên rotation của vật vẫn bằng 0."""
    if nghieng:
        bm.transform(Matrix.Rotation(radians(nghieng), 4, "X"))
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    for vl in vat_lieu:
        me.materials.append(vl)
    if phap_cau:
        # Mọi mặt cong đều có pháp tuyến hướng ra ngoài, kể cả vỏ khí quyển lật mặt: phía ban ngày sáng, ban đêm tối
        me.normals_split_custom_set([
            me.vertices[me.loops[i].vertex_index].co.normalized() if f.use_smooth else f.normal
            for f in me.polygons for i in f.loop_indices])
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
        dich.meshes = ["mat_troi"]
    tai_ve = list(dich.meshes)

    bm = bmesh.new()
    them_thien_the(bm, "mat_troi", BK_MAT_TROI)
    tao_vat("mat_troi", bm, [vat_lieu_anh("be_mat_mat_troi", "mat_troi.jpg", phat_sang=True)], tam)

    for ten, (r, qd, goc, _, nghieng) in HANH_TINH.items():
        bm = bmesh.new()
        them_hanh_tinh(bm, r)
        vl = [vat_lieu_anh("be_mat_" + ten, ten + ".jpg", gho=ten + "_gho.jpg" if ten in GO_GHE else None)]
        vl[0].use_backface_culling = True
        if ten == "sao_tho":
            them_vanh(bm, r * VANH_SAO_THO[0], r * VANH_SAO_THO[1])
            vl.append(vat_lieu_anh("vanh_sao_tho", "vanh_sao_tho.png", trong_suot=True))
        if ten == "sao_thien_vuong":
            them_vanh(bm, r * VANH_THIEN_VUONG[0], r * VANH_THIEN_VUONG[1])
            vl.append(vat_lieu_mau("vanh_thien_vuong", (0.45, 0.62, 0.68), 0.5, 0.35))
        mau_khi, lop_khi = KHI_QUYEN.get(ten, (None, ()))
        for i, (ti_le, duc) in enumerate(lop_khi):
            them_hanh_tinh(bm, r * ti_le, 36, 14, len(vl), lat=True)
            vl.append(vat_lieu_mau(f"khi_quyen_{ten}_{i + 1}", mau_khi, duc, 0.08))
            vl[-1].use_backface_culling = True
        # Trái Đất cần tự quay quanh trục nghiêng nên giữ độ nghiêng ở rotation
        vat[ten] = tao_vat(ten, bm, vl, tam + tren_quy_dao(qd, radians(goc)),
                           0 if ten == "trai_dat" else nghieng, phap_cau=True)

    trai_dat = vat["trai_dat"]
    r_td, qd_td, goc_td, vong_td, nghieng_td = HANH_TINH["trai_dat"]
    trai_dat.rotation_mode = "ZYX"  # tự quay quanh Z trước, rồi mới nghiêng theo X
    # Lúc đầu điểm đánh dấu quay về Mặt Trời, tức là ban ngày
    xoay_dau = radians(goc_td + 180 - KINH_DO)
    trai_dat.rotation_euler = (radians(nghieng_td), 0, xoay_dau)

    bm = bmesh.new()
    them_hanh_tinh(bm, BK_MAT_TRANG, 56, 28)
    bm.transform(Matrix.Rotation(radians(GOC_MAT_TRANG + 180), 4, "Z"))  # mặt quen thuộc quay về Trái Đất
    vat["mat_trang"] = mat_trang = tao_vat(
        "mat_trang", bm, [vat_lieu_anh("be_mat_mat_trang", "mat_trang.jpg", gho="mat_trang_gho.jpg")],
        trai_dat.location + tren_quy_dao(QD_MAT_TRANG, radians(GOC_MAT_TRANG)), phap_cau=True)

    bm = bmesh.new()
    them_cau(bm, 0.016)
    vi_do, kinh_do = radians(VI_DO), radians(KINH_DO)
    dau = tao_vat("diem_danh_dau", bm, [mau["mau_do"]], r_td * Vector((
        cos(vi_do) * cos(kinh_do), cos(vi_do) * sin(kinh_do), sin(vi_do))))
    dau.parent = trai_dat

    bm = bmesh.new()
    for _, qd, *_ in HANH_TINH.values():
        them_ong_tron(bm, qd, 0.003)
    tao_vat("quy_dao", bm, [vat_lieu_quy_dao()], tam)

    bm = bmesh.new()
    them_vanh_dai(bm)
    vat["vanh_dai_tieu_hanh_tinh"] = vanh_dai = tao_vat(
        "vanh_dai_tieu_hanh_tinh", bm, [vat_lieu_anh("be_mat_da", "sao_thuy.jpg")], tam)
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
