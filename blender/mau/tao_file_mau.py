"""Tạo file Blender mẫu, dùng chung cho 9 bài.

blender --background --factory-startup --python blender/mau/tao_file_mau.py
"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from khung_nhin import khung_nhin_co_mau  # noqa: E402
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
