"""Xuất GLB với cùng một thiết lập cho mọi bài.

blender blender/lop-4/lop4.blend --background --python tools/xuat_glb.py -- web-tho/models/lop4.glb
"""
import os
import sys

import bpy


def kenh_dong(o):
    """Tên các thuộc tính của vật có keyframe, ở action đang gắn hoặc trong NLA."""
    ad = o.animation_data
    if not ad:
        return set()
    actions = [ad.action] + [s.action for t in ad.nla_tracks for s in t.strips]
    return {fc.data_path
            for a in actions if a
            for lop in a.layers for dai in lop.strips
            for tui in dai.channelbags for fc in tui.fcurves}


def tim_loi(vat):
    """Các lỗi phải sửa trong Blender trước khi xuất."""
    scale, xoay, mat_shape = [], [], []
    for o in vat:
        if o.type != "MESH":
            continue
        dong = kenh_dong(o)
        # Vật có hoạt ảnh scale hoặc xoay thì được khác mặc định (ví dụ ẩn bằng scale gần 0)
        if "scale" not in dong and any(abs(s - 1) > 1e-4 for s in o.scale):
            scale.append(o.name)
        co_xoay = any(k.startswith("rotation") for k in dong)
        if not co_xoay and o.matrix_basis.to_quaternion().angle > 1e-3:
            xoay.append(o.name)
        # export_apply làm mất shape key của vật còn modifier
        if o.data.shape_keys and any(m.type != "ARMATURE" for m in o.modifiers):
            mat_shape.append(o.name)
    loi = []
    if scale:
        loi.append("Chưa apply scale: " + ", ".join(scale))
    if xoay:
        loi.append("Chưa apply rotation: " + ", ".join(xoay))
    if mat_shape:
        loi.append("Có cả shape key và modifier, xuất sẽ mất shape key "
                   "(apply modifier trước khi tạo shape key): " + ", ".join(mat_shape))
    return loi


def main():
    if "--" not in sys.argv or len(sys.argv) <= sys.argv.index("--") + 1:
        sys.exit("Thiếu đường dẫn file xuất, đặt sau dấu --")
    dich = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
    os.makedirs(os.path.dirname(dich), exist_ok=True)

    loi = tim_loi(bpy.context.scene.objects)
    if loi:
        sys.exit("\n".join(loi))

    bpy.ops.export_scene.gltf(
        filepath=dich,
        export_format="GLB",
        export_yup=True,
        export_apply=True,       # áp modifier khi xuất, không đổi file .blend
        export_cameras=False,
        export_lights=False,
        export_animations=True,
        export_morph_normal=False,  # pháp tuyến của shape key rất nặng, bóng đổ hầu như không khác
        # Các NLA track trùng tên ở nhiều vật thể được gộp thành một hoạt ảnh.
        # Không dùng chế độ NLA_TRACKS: vật vừa di chuyển vừa có shape key sẽ mất phần shape key
        export_animation_mode="ACTIONS",
        export_merge_animation="NLA_TRACK",
        export_anim_slide_to_zero=True,  # hoạt ảnh nào cũng bắt đầu từ giây 0
        # Giữ cả kênh đứng yên, nếu không vật sẽ nhảy về tư thế gốc khi phát hoạt ảnh
        export_optimize_animation_keep_anim_object=True,
    )
    print("Đã xuất:", dich)


main()
