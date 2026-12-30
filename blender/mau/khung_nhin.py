"""Cho file .blend mở ra ở chế độ có màu, nền trời sáng. tao_file_mau.py dùng cho file mẫu.

File đã dựng trước đó thì chạy (chỉ đổi khung nhìn, không đụng mô hình):
blender blender/lop-N/lopN.blend --background --python blender/mau/khung_nhin.py
"""
import math

import bpy
from mathutils import Euler, Vector


def khung_nhin_co_mau():
    """Mở file ra là thấy vật liệu thật dưới nắng, nền trời sáng, không phải chế độ Solid xám. Không ảnh hưởng GLB."""
    troi = bpy.data.worlds.get("troi_sang") or bpy.data.worlds.new("troi_sang")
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


if __name__ == "__main__":
    khung_nhin_co_mau()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_mainfile(compress=True)
    print("Đã đổi khung nhìn:", bpy.data.filepath)
