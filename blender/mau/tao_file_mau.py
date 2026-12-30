"""Tạo file Blender mẫu, dùng chung cho 9 bài.

blender --background --factory-startup --python blender/mau/tao_file_mau.py
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vat_lieu import tao_vat_lieu  # noqa: E402

PHIEN_BAN = (5, 3)
HUONG_DAN = """FILE MẪU STEM 3D

1. Mở file này rồi Save As thành blender/lop-N/lopN.blend. Không lưu đè lên file mẫu.
2. Đơn vị mét, tỉ lệ 1. Cảnh nằm trong 10 x 10 m, tức X và Y từ -5 đến 5.
3. Mặt sàn ở Z = 0. Mặt trước quay về -Y (phím 1 trên bàn phím số).
4. Hoạt ảnh 24 khung hình/giây, bắt đầu từ khung 1.
5. Tên vật thể lấy từ tools/danh_sach_vat_the.json.
6. Vật liệu mau_... có sẵn, xem docs/06_PHONG_CACH.md.
7. Xuất bằng tools/xuat_glb.py, không xuất tay.
"""


def khung_nhin_co_mau():
    """Mở file ra là thấy vật liệu thật dưới nắng, nền trời sáng, không phải chế độ Solid xám. Không ảnh hưởng GLB."""
    troi = bpy.data.worlds.new("troi_sang")
    bpy.context.scene.world = troi
    troi.use_nodes = True
    cay = troi.node_tree
    N, L = cay.nodes, cay.links
    ra = next(n for n in N if n.type == "OUTPUT_WORLD")
    for n in [n for n in N if n != ra]:
        N.remove(n)
    # Nắng là một vùng sáng hẹp trên nền trời, nhờ vậy có bóng đổ mà không cần đặt đèn trong cảnh
    huong = N.new("ShaderNodeVectorMath")
    huong.operation = "DOT_PRODUCT"
    huong.inputs[1].default_value = Vector((-0.45, -0.5, 0.74)).normalized()
    L.new(N.new("ShaderNodeTexCoord").outputs["Generated"], huong.inputs[0])
    nang = N.new("ShaderNodeMapRange")
    for ten, gia_tri in (("From Min", 0.9), ("From Max", 1), ("To Min", 0.6), ("To Max", 16)):
        nang.inputs[ten].default_value = gia_tri
    L.new(huong.outputs["Value"], nang.inputs["Value"])
    sang, nen, tron = N.new("ShaderNodeBackground"), N.new("ShaderNodeBackground"), N.new("ShaderNodeMixShader")
    sang.inputs["Color"].default_value = (1, 0.98, 0.94, 1)
    L.new(nang.outputs["Result"], sang.inputs["Strength"])
    nen.inputs["Color"].default_value = (0.72, 0.87, 0.96, 1)   # màu nền nhìn thấy
    L.new(N.new("ShaderNodeLightPath").outputs["Is Camera Ray"], tron.inputs[0])
    L.new(sang.outputs[0], tron.inputs[1])
    L.new(nen.outputs[0], tron.inputs[2])
    L.new(tron.outputs[0], ra.inputs[0])
    for man_hinh in bpy.data.screens:
        for vung in man_hinh.areas:
            if vung.type != "VIEW_3D":
                continue
            nhin = vung.spaces.active
            nhin.shading.type = "MATERIAL"
            nhin.shading.color_type = "TEXTURE"      # nếu đổi về Solid vẫn thấy màu
            nhin.shading.use_scene_world = True
            r = nhin.region_3d                       # nhìn từ phía trước, hơi từ trên xuống
            r.view_perspective = "PERSP"
            r.view_rotation = Euler((math.radians(66), 0, math.radians(8))).to_quaternion()
            r.view_location, r.view_distance = Vector((0, 0, 1.6)), 17


def main():
    if bpy.app.version[:2] != PHIEN_BAN:
        sys.exit(f"Cần Blender 5.3, đang chạy {bpy.app.version_string}")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    canh = bpy.context.scene
    canh.name = "canh"
    canh.unit_settings.system = "METRIC"
    canh.unit_settings.length_unit = "METERS"
    canh.unit_settings.scale_length = 1
    canh.render.fps = 24
    canh.render.fps_base = 1
    canh.frame_start = 1
    canh.frame_end = 240  # 10 giây, mức dài nhất của một hoạt ảnh
    canh.frame_set(1)
    canh.view_settings.view_transform = "Standard"  # màu gần với web nhất
    tao_vat_lieu()
    khung_nhin_co_mau()
    bpy.data.texts.new("DOC_TRUOC").write(HUONG_DAN)

    dich = Path(__file__).resolve().parent / "mau.blend"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(dich), compress=True)
    print("Đã tạo:", dich)


main()
