"""Tạo vật liệu dùng chung từ bang_mau.json. Tên vật liệu: mau_<tên màu>."""
import json
from pathlib import Path

import bpy


def doc_bang_mau():
    return json.loads((Path(__file__).resolve().parent / "bang_mau.json").read_text("utf-8"))


def tuyen_tinh(hex_mau):
    """Đổi mã màu sRGB sang giá trị tuyến tính mà Blender dùng."""
    kenh = [int(hex_mau[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in kenh]


def tao_vat_lieu():
    ket_qua = {}
    for ten, m in doc_bang_mau().items():
        vl = bpy.data.materials.get("mau_" + ten) or bpy.data.materials.new("mau_" + ten)
        vl.use_nodes = True
        vl.use_fake_user = True  # giữ lại trong file dù chưa vật nào dùng
        n = next(n for n in vl.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        mau = (*tuyen_tinh(m["hex"]), 1)
        n.inputs["Base Color"].default_value = mau
        n.inputs["Roughness"].default_value = m.get("nham", 0.6)
        n.inputs["Metallic"].default_value = m.get("kim_loai", 0)
        n.inputs["Alpha"].default_value = m.get("do_duc", 1)
        if "phat_sang" in m:
            n.inputs["Emission Color"].default_value = mau
            n.inputs["Emission Strength"].default_value = m["phat_sang"]
        if "do_duc" in m:
            vl.surface_render_method = "BLENDED"
        vl.diffuse_color = (*mau[:3], m.get("do_duc", 1))  # màu ở chế độ Solid
        ket_qua[ten] = vl
    return ket_qua
