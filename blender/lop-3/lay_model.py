"""Lấy các phần cần dùng từ model tải về, chỉnh lại rồi lưu thành tai_ve.blend.

blender --background --factory-startup --python blender/lop-3/lay_model.py -- <solar_system_custom.glb>

Chỉ cần chạy lại khi đổi model gốc. Nguồn và giấy phép: docs/NGUON_TAI_NGUYEN.md.
Mỗi thiên thể được đưa về tâm (0, 0, 0), bán kính 1, cực Bắc hướng +Z, kinh tuyến gốc hướng +X.
"""
import sys
from math import pi
from pathlib import Path

import bmesh
import bpy
import numpy as np

THU_MUC = Path(__file__).resolve().parent
# Tên trong model gốc -> (tên của mình, bề ngang ảnh). Tên gốc đặt lẫn: "uranus" thật ra là Sao Hải Vương.
CAU = {
    "mercurio_mercurio_0": ("sao_thuy", 1024),
    "Sphere006_venus_0": ("sao_kim", 0),        # 0: chỉ lấy hình, ảnh lấy ở thư mục anh
    "Sphere001_tierra_0": ("trai_dat", 1024),
    "Sphere002_luna_0": ("mat_trang", 512),
    "Sphere003_14 - Default_0": ("sao_hoa", 0),
    "Sphere012_jupiter_0": ("sao_moc", 1024),
    "Sphere005_saturno_0": ("sao_tho", 1024),
    "Sphere011_pluto_0": ("sao_thien_vuong", 1024),
    "Sphere009_uranus_0": ("sao_hai_vuong", 1024),
    "Sphere008_neptune rings_0": ("mat_troi", 1024),
}
# Ảnh gốc quá tối so với các hành tinh khác: (gamma, độ rực màu)
LAM_SANG = {"trai_dat": (0.62, 1.35), "mat_trang": (0.7, 1), "sao_thuy": (0.85, 1)}
TIA_LUA_TOI_DA = 1.12  # tia lửa trên Mặt Trời cao nhất 12% bán kính, dài hơn thì trông như gai


def doc_luoi(o):
    """Đỉnh đã gộp, mặt và UV từng góc, trong tọa độ thế giới."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    canh = max((v.co - bm.verts[:][0].co).length for v in bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=canh * 1e-5)
    bm.verts.index_update()
    lop = bm.loops.layers.uv.active
    dinh = np.array([v.co for v in bm.verts])
    mat = [[v.index for v in f.verts] for f in bm.faces]
    uv = [[tuple(l[lop].uv) for l in f.loops] for f in bm.faces] if lop else None
    return bm, dinh, mat, uv


def khop_cau(p):
    """Tâm và bán kính quả cầu, bỏ qua các đỉnh nhô ra (tia lửa)."""
    chon = p
    for _ in range(12):
        A = np.c_[2 * chon, np.ones(len(chon))]
        x = np.linalg.lstsq(A, (chon ** 2).sum(1), rcond=None)[0]
        tam, r = x[:3], np.sqrt(x[3] + x[:3] @ x[:3])
        lech = np.abs(np.linalg.norm(p - tam, axis=1) - r)
        chon = p[lech <= max(np.percentile(lech, 60), r * 1e-3)]
    return tam, r


def luu_mesh(ten, dinh, mat, uv=None, muot=True):
    me = bpy.data.meshes.new(ten)
    me.from_pydata(dinh.tolist(), [], mat)
    if uv:
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", [x for f in uv for c in f for x in c])
    me.polygons.foreach_set("use_smooth", [muot] * len(me.polygons))
    me.use_fake_user = True
    return me


def lay_cau(o, ten, rong_anh):
    bm, p, mat, uv = doc_luoi(o)
    bm.free()
    tam, r = khop_cau(p)
    p = (p - tam) / r
    # Suy hướng cực Bắc và kinh tuyến gốc từ UV. Ảnh trong model bị lật dọc: v = 0 là cực Bắc.
    diem = np.array([p[i] for f in mat for i in f])
    u, v = np.array([c for f in uv for c in f]).T
    trong_so = np.sin(pi * v)
    bac = (diem * np.cos(pi * v)[:, None]).sum(0)
    bac /= np.linalg.norm(bac)
    goc = (diem * (trong_so * np.cos(2 * pi * (u - .5)))[:, None]).sum(0)
    goc -= bac * (goc @ bac)
    goc /= np.linalg.norm(goc)
    dong = np.cross(bac, goc)
    if (diem @ dong * trong_so * np.sin(2 * pi * (u - .5))).sum() < 0:
        sys.exit(f"{ten}: ảnh bị soi gương")
    p = p @ np.array([goc, dong, bac]).T
    # Lật v và ảnh lại cho đúng chiều, để dùng chung với ảnh ở thư mục anh
    uv = [[(a, 1 - b) for a, b in f] for f in uv]
    if ten == "mat_troi":
        dai = np.linalg.norm(p, axis=1)
        p *= (np.minimum(dai, TIA_LUA_TOI_DA) / dai)[:, None]
    me = luu_mesh(ten, p, mat, uv)

    if rong_anh:
        vl = o.data.materials[0]
        n = next(n for n in vl.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        anh = tim_anh(n.inputs["Base Color"])
        anh.scale(rong_anh, rong_anh // 2)
        px = np.empty(rong_anh * rong_anh // 2 * 4, np.float32)
        anh.pixels.foreach_get(px)
        if ten in LAM_SANG:
            gamma, ruc = LAM_SANG[ten]
            mau = px.reshape(-1, 4)[:, :3] ** gamma
            xam = mau.mean(1, keepdims=True)
            px.reshape(-1, 4)[:, :3] = np.clip(xam + (mau - xam) * ruc, 0, 1)
        moi = bpy.data.images.new("anh_" + ten, rong_anh, rong_anh // 2)
        moi.pixels.foreach_set(px.reshape(rong_anh // 2, rong_anh, 4)[::-1].ravel())
        moi.file_format = "JPEG"
        moi.filepath_raw = str(THU_MUC / "anh" / f"{ten}.jpg")
        moi.save(quality=88)
    return me


def tim_anh(o_vao):
    """Lần ngược các node tới ảnh màu."""
    cho = [l.from_node for l in o_vao.links]
    while cho:
        n = cho.pop(0)
        if n.type == "TEX_IMAGE":
            return n.image
        cho += [l.from_node for i in n.inputs for l in i.links]
    sys.exit("Không tìm thấy ảnh màu")


def lay_da(o):
    """Tách vành đai thành từng viên, mỗi viên về tâm gốc và bán kính 1."""
    bm, p, mat, _ = doc_luoi(o)
    bm.free()
    cha = list(range(len(p)))

    def goc(i):
        while cha[i] != i:
            cha[i] = cha[cha[i]]
            i = cha[i]
        return i

    for f in mat:
        for i in f[1:]:
            cha[goc(i)] = goc(f[0])
    nhom = {}
    for f in mat:
        nhom.setdefault(goc(f[0]), []).append(f)
    vien = sorted(nhom.values(), key=len, reverse=True)
    print("SO VIEN DA", len(vien), "tam giac moi vien", {len(v) for v in vien})
    for k, ds in enumerate(vien[:8]):
        so = sorted({i for f in ds for i in f})
        doi = {i: j for j, i in enumerate(so)}
        q = p[so] - (p[so].max(0) + p[so].min(0)) / 2
        q /= np.linalg.norm(q, axis=1).max()
        luu_mesh(f"da_{k + 1}", q, [[doi[i] for i in f] for f in ds], muot=False)


def main():
    goc = sys.argv[sys.argv.index("--") + 1]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=goc)
    giu = {lay_cau(bpy.data.objects[t], *v) for t, v in CAU.items()}
    lay_da(bpy.data.objects["asteroides__0"])
    giu |= {m for m in bpy.data.meshes if m.name.startswith("da_")}
    bpy.context.preferences.filepaths.save_version = 0
    bpy.data.libraries.write(str(THU_MUC / "tai_ve.blend"), giu, fake_user=True, compress=True)
    print("Đã tạo tai_ve.blend:", sorted(m.name for m in giu))


main()
