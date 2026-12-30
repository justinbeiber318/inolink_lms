"""Lửa, khói và vết cháy của nhà lớp 2. Được dung_lop2.py gọi, không chạy riêng.

Màu lửa và khói nằm trong ảnh nhỏ do script tự vẽ: chiều dọc ảnh là độ cao, chiều ngang là mép lưỡi lửa
hoặc khe giữa các cuộn khói. Nhờ vậy màu chuyển dần mà vẫn sang được GLB.
"""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

PI = math.pi


# ---------- Vật liệu có ảnh ----------
def _anh(ten, mang):
    """mang: (cao, ngang, 4), sRGB 0..1, hàng 0 ở dưới."""
    h, w = mang.shape[:2]
    a = bpy.data.images.new(ten, w, h, alpha=True)
    a.pixels.foreach_set(np.clip(mang, 0, 1).astype(np.float32).ravel())
    a.pack()
    return a


def _vat_lieu(ten, nen=None, sang=None, trong=False):
    vl = bpy.data.materials.new(ten)
    vl.use_nodes = True
    cay = vl.node_tree
    n = next(n for n in cay.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Roughness"].default_value = 1
    n.inputs["Base Color"].default_value = (0, 0, 0, 1)
    if nen:
        t = cay.nodes.new("ShaderNodeTexImage")
        t.image, t.extension = nen, "EXTEND"
        cay.links.new(t.outputs["Color"], n.inputs["Base Color"])
        if trong:
            cay.links.new(t.outputs["Alpha"], n.inputs["Alpha"])
            vl.surface_render_method = "BLENDED"
    if sang:
        t = cay.nodes.new("ShaderNodeTexImage")
        t.image, t.extension = sang, "EXTEND"
        cay.links.new(t.outputs["Color"], n.inputs["Emission Color"])
        n.inputs["Emission Strength"].default_value = 1
    return vl


def _dai(x, moc):
    """Nội suy dải màu. moc: [(vị trí, mã hex)]."""
    vt = [m[0] for m in moc]
    mau = np.array([[int(m[1][i:i + 2], 16) / 255 for i in (0, 2, 4)] for m in moc])
    return np.stack([np.interp(x, vt, mau[:, i]) for i in range(3)], -1)


def _them_kenh(rgb, a=1.0):
    return np.concatenate([rgb, np.broadcast_to(a, rgb.shape[:2])[..., None]], -1)


def vat_lieu_lua():
    v, u = np.mgrid[0:128, 0:32] / np.array([127, 31]).reshape(2, 1, 1)
    nong = 1.08 - 0.95 * v - 0.42 * u ** 1.6
    return _vat_lieu("lua", sang=_anh("lua", _them_kenh(_dai(nong, [
        (0.0, "C4200A"), (0.22, "F04A08"), (0.45, "FF7E0C"), (0.68, "FFB422"), (0.88, "FFE15C"), (1.05, "FFF4BE")]))))


def vat_lieu_khoi():
    v, u = np.mgrid[0:128, 0:32] / np.array([127, 31]).reshape(2, 1, 1)
    nen = _dai(v, [(0, "2A2828"), (0.3, "3F3F43"), (0.65, "6A6C72"), (1, "A3A6AC")]) * (0.5 + 0.62 * u)[..., None]
    hong = _dai(v + 0.1 * u, [(0, "D8500C"), (0.07, "7A2806"), (0.2, "000000")])   # ánh lửa hắt lên chân cột khói
    return _vat_lieu("khoi_dam", _anh("khoi_dam", _them_kenh(nen)), _anh("khoi_anh_lua", _them_kenh(hong)))


def vat_lieu_am_khoi():
    """Vết ám khói trên tường: đậm ở dưới, loang và nhạt dần lên trên."""
    v, u = np.mgrid[0:128, 0:96] / np.array([127, 95]).reshape(2, 1, 1)
    rung = np.array([[noise.fractal(Vector((x * 5, y * 4, 3)), 1, 2, 4) for x in np.linspace(0, 1, 96)] for y in np.linspace(0, 1, 128)])
    rong = 0.32 + 0.14 * v + 0.10 * rung
    a = np.clip((rong - abs(u - 0.5)) / 0.2, 0, 1) * np.clip((1 - v + 0.3 * rung) * 1.25, 0, 1) * np.clip(v / 0.05, 0, 1)
    a *= np.clip((0.5 - abs(u - 0.5)) / 0.06, 0, 1) * np.clip((1 - v) / 0.1, 0, 1)
    return _vat_lieu("am_khoi", _anh("am_khoi", _them_kenh(_dai(v, [(0, "191513"), (1, "3A332E")]), a * 0.88)), trong=True)


# ---------- Lửa ----------
def _luoi_lua(goc, cao, rong, pha, det):
    """Một lưỡi lửa uốn chữ S. Trả về (đỉnh, uv, mặt)."""
    VONG, CANH = 13, 10
    dinh, uv = [], []
    for i in range(VONG):
        t = i / (VONG - 1)
        r = rong * (1 - t) ** 0.85 * (0.62 + 1.7 * t)
        uon = 0.17 * cao * t ** 1.25
        x = uon * math.sin(5.2 * t + pha)
        y = 0.5 * uon * math.cos(4.1 * t + pha * 1.7)
        for j in range(CANH):
            a = 2 * PI * j / CANH
            dinh.append(goc + Vector((x + r * math.cos(a), y + r * det * math.sin(a), cao * t)))
            uv.append((abs(math.cos(a)), t))
    mat = [(i * CANH + j, i * CANH + (j + 1) % CANH, (i + 1) * CANH + (j + 1) % CANH, (i + 1) * CANH + j)
           for i in range(VONG - 1) for j in range(CANH)]
    return dinh, uv, mat


def _dam_lua(rd, tam, rong, cao, n, det, sau=0.0):
    """Cụm lưỡi lửa: giữa cao, hai bên thấp. Trả về danh sách tham số từng lưỡi."""
    ds = []
    for i in range(n):
        s = 2 * (i + 0.5) / n - 1
        c = cao * (1 - 0.62 * abs(s) ** 1.3) * rd.uniform(0.72, 1.12)
        ds.append((Vector(tam) + Vector((s * rong / 2, rd.uniform(-1, 1) * sau - (i % 2) * 0.012, 0)),
                   c, rong / n * rd.uniform(0.85, 1.15), rd.uniform(0, 2 * PI), det))
    return ds


# ---------- Khói ----------
def _giu_vo_ngoai(me):
    """Bỏ các bọt rỗng bên trong, chỉ giữ mảng lưới lớn nhất."""
    bm = bmesh.new()
    bm.from_mesh(me)
    con, mang = set(bm.verts), []
    while con:
        hang = [con.pop()]
        nhom = list(hang)
        while hang:
            for e in hang.pop().link_edges:
                for v in e.verts:
                    if v in con:
                        con.remove(v)
                        hang.append(v)
                        nhom.append(v)
        mang.append(nhom)
    mang.sort(key=len)
    bmesh.ops.delete(bm, geom=[v for n in mang[:-1] for v in n], context="VERTS")
    bm.to_mesh(me)
    bm.free()


def _cot_khoi(rd, chan):
    """Cột khói cuộn: trộn nhiều cầu thành một khối liền, rồi làm gồ ghề bằng nhiễu."""
    bm = bmesh.new()

    def cau(vt, r):
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation(vt))
    CAO = 1.75
    for i in range(17):
        t = i / 16
        r = 0.10 + 0.25 * t ** 0.8
        tam = chan + Vector((0.42 * t ** 1.6 + 0.07 * math.sin(7 * t), 0.1 * math.sin(5 * t + 1), CAO * t * 0.86))
        cau(tam, r * 0.8)
        for k in range(5):                           # các cuộn nhỏ bao quanh
            a = 2.4 * (5 * i + k) + rd.uniform(-0.3, 0.3)
            cau(tam + Vector((math.cos(a), math.sin(a), rd.uniform(-0.4, 0.5))) * r * 0.78, r * rd.uniform(0.38, 0.62))
    me = bpy.data.meshes.new("tam")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("tam", me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("a", "REMESH")
    m.mode, m.voxel_size = "VOXEL", 0.026
    m = o.modifiers.new("b", "SMOOTH")
    m.factor, m.iterations = 0.5, 3
    bpy.context.view_layer.update()

    def lay_luoi():
        return bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    min_ = lay_luoi()
    for v in min_.vertices:                          # gồ ghề kiểu súp lơ
        n = min(0.5, noise.voronoi(v.co * 7.5)[0][0])
        v.co += v.normal * (0.045 - 0.11 * n) * min(1, 0.45 + (v.co.z - chan.z) / CAO)
    o.modifiers.clear()
    o.data = min_
    m = o.modifiers.new("a", "REMESH")               # dựng lại vỏ để hết chỗ tự cắt nhau
    m.mode, m.voxel_size = "VOXEL", 0.022
    m = o.modifiers.new("b", "SMOOTH")
    m.factor, m.iterations = 0.5, 2
    bpy.context.view_layer.update()
    vo = lay_luoi()
    o.modifiers.clear()
    _giu_vo_ngoai(vo)
    o.data = vo
    m = o.modifiers.new("c", "DECIMATE")
    m.ratio = min(1, 9000 / sum(len(p.vertices) - 2 for p in vo.polygons))
    bpy.context.view_layer.update()
    kq = lay_luoi()
    bpy.data.objects.remove(o)

    # Khe lõm giữa các cuộn: so đỉnh với trung bình vùng quanh nó
    co = np.array([v.co[:] for v in kq.vertices])
    phap = np.array([v.normal[:] for v in kq.vertices])
    canh = np.array([e.vertices[:] for e in kq.edges])
    tb = co.copy()
    for _ in range(14):
        tong, dem = np.zeros_like(tb), np.zeros(len(tb))
        for a, b in ((0, 1), (1, 0)):
            np.add.at(tong, canh[:, a], tb[canh[:, b]])
            np.add.at(dem, canh[:, a], 1)
        tb = tong / np.maximum(dem, 1)[:, None]
    loi = np.clip(0.55 + ((co - tb) * phap).sum(1) / 0.05, 0, 1)
    cao = np.clip((co[:, 2] - chan.z) / (co[:, 2].max() - chan.z), 0, 1)
    dinh = [Vector(c) for c in co]
    return dinh, list(zip(loi, cao)), [tuple(p.vertices) for p in kq.polygons]


def _tao_vat(ten, goc, dinh, uv, mat, vl):
    me = bpy.data.meshes.new(ten)
    me.from_pydata(dinh, [], mat)
    me.materials.append(vl)
    lop = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        lop.uv[lp.index].vector = uv[lp.vertex_index]
    me.shade_smooth()
    me.update()
    o = bpy.data.objects.new(ten, me)
    o.location = goc
    bpy.context.scene.collection.objects.link(o)
    return o


def tao_lua_khoi(cho, dam_lua, chan_khoi):
    """Mỗi đám cháy là một vật, gốc ở chân lửa, để lúc bị dập thì tắt tại chỗ. Khói cũng là vật riêng.

    dam_lua: {tên: (gốc, [(tâm chân lửa, rộng, cao, số lưỡi, độ dẹt, độ sâu)], viền ô kính rực lửa hoặc None)}.
    Toạ độ tính theo nhà, cho: vị trí nhà.
    """
    rd = random.Random(8)
    cho, vl, kq = Vector(cho), vat_lieu_lua(), {}
    for ten, (goc, dam, vien) in dam_lua.items():
        goc, dinh, uv, mat = Vector(goc), [], [], []
        for d in dam:
            for l in _dam_lua(rd, *d):
                p, u, m = _luoi_lua(*l)
                mat += [tuple(len(dinh) + i for i in f) for f in m]
                dinh += p
                uv += u
        if vien:                                     # trong cửa sổ rực sáng, lửa tắt thì thấy lại kính
            z1, z2 = min(p[2] for p in vien), max(p[2] for p in vien)
            mat.append(tuple(range(len(dinh), len(dinh) + len(vien))))
            uv += [(0.5, 0.25 + 0.45 * (p[2] - z1) / (z2 - z1)) for p in vien]
            dinh += [Vector(p) for p in vien]
        kq[ten] = _tao_vat(ten, cho + goc, [p - goc for p in dinh], uv, mat, vl)
    chan = Vector(chan_khoi)
    d, u, m = _cot_khoi(rd, chan)
    kq["khoi_nha_chay"] = _tao_vat("khoi_nha_chay", cho + chan, [p - chan for p in d], u, m, vat_lieu_khoi())
    return kq


# ---------- Nước chữa cháy ----------
def tia_nuoc(ten, dau, dich, vong, day):
    """Tia nước cong từ đầu phun tới chỗ cháy, gốc ở đầu phun.

    Lõi là ống nước thuôn, quanh lõi là các vệt nước. Shape key `chay` đẩy mỗi vệt tới đúng chỗ vệt kế trước,
    nên cho nó chạy 0 -> 1 lặp lại thì trông như nước đang chảy.
    """
    dau, dich, rd = Vector(dau), Vector(dich), random.Random(len(ten))
    BUOC, HANG = 14, 3

    def cho(s, r=0.0, a=0.0):
        s = max(0.0, min(1.0, s))
        p = (dich - dau) * s + Vector((0, 0, vong * 4 * s * (1 - s)))
        h = ((dich - dau) + Vector((0, 0, vong * 4 * (1 - 2 * s)))).normalized()
        b1 = h.cross(Vector((0, 0, 1))).normalized()
        return p + (b1 * math.cos(a) + h.cross(b1) * math.sin(a)) * r
    d0, d1, mat = [], [], []
    N, C = 16, 8
    for i in range(N + 1):
        s = i / N
        for c in range(C):
            p = cho(s, day * (0.55 + 0.75 * s), 2 * PI * c / C)
            d0.append(p)
            d1.append(p)
    mat += [(i * C + c, i * C + (c + 1) % C, (i + 1) * C + (c + 1) % C, (i + 1) * C + c) for i in range(N) for c in range(C)]
    mat += [tuple(range(C))[::-1], tuple(range(N * C, N * C + C))]
    for hang in range(HANG):
        for k in range(-1, BUOC):
            lech = hang / HANG
            nen = len(d0)
            for kq, them in ((d0, 0), (d1, 1)):
                for i, w in enumerate((0.15, 1, 0.8, 0.1)):
                    s = (k + lech + them + i * 0.24) / BUOC
                    r = day * (0.75 + 2.1 * max(0, min(1, s)))
                    a = 2 * PI * hang / HANG + 2.2 * s
                    to = day * 0.42 * w * (1 if 0 < s < 1 else 0.02)
                    tam, canh = cho(s, r, a), cho(s, r + to, a)
                    ngang = (cho(s + 0.01) - cho(s - 0.01)).normalized().cross(canh - tam)
                    huong = canh - tam
                    kq += [tam + huong, tam + ngang, tam - huong, tam - ngang]
            mat += [(nen + i * 4 + c, nen + i * 4 + (c + 1) % 4, nen + i * 4 + 4 + (c + 1) % 4, nen + i * 4 + 4 + c)
                    for i in range(3) for c in range(4)]
    me = bpy.data.meshes.new(ten)
    me.from_pydata([Vector(p) for p in d0], [], mat)
    me.materials.append(bpy.data.materials["mau_tia_nuoc"])
    me.shade_smooth()
    o = bpy.data.objects.new(ten, me)
    o.location = dau
    bpy.context.scene.collection.objects.link(o)
    o.shape_key_add(name="Basis", from_mix=False)
    khoa = o.shape_key_add(name="chay", from_mix=False)
    for v, p in zip(khoa.data, d1):
        v.co = p
    return o


def hoi_nuoc(ten, goc, rong, seed):
    """Cụm hơi nước trắng bốc lên chỗ nước gặp lửa."""
    rd, bm = random.Random(seed), bmesh.new()
    for i in range(6):
        a, r = 2.4 * i, rong * (0.25 + 0.75 * i / 5)
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rong * rd.uniform(0.42, 0.62),
                                   matrix=Matrix.Translation((r * math.cos(a) * 0.8, r * math.sin(a) * 0.5, rong * rd.uniform(0.2, 1.3))))
    me = bpy.data.meshes.new(ten)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bpy.data.materials["mau_trang"])
    me.shade_smooth()
    o = bpy.data.objects.new(ten, me)
    o.location = goc
    bpy.context.scene.collection.objects.link(o)
    return o


def tam_am_khoi(ten_vl, o, cac_tam):
    """Dán vết ám khói lên lưới của o. cac_tam: [(x giữa, y, z chân, rộng, cao)], mặt hướng -Y."""
    me = o.data
    me.materials.append(ten_vl)
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap")
    for x, y, z, w, h in cac_tam:
        goc = ((0, 0), (1, 0), (1, 1), (0, 1))
        f = bm.faces.new([bm.verts.new((x + (a - 0.5) * w, y, z + b * h)) for a, b in goc])
        f.material_index = len(me.materials) - 1
        for lp, g in zip(f.loops, goc):
            lp[uv].uv = g
    bm.to_mesh(me)
    bm.free()
