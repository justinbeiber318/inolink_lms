---
name: dung-blender
description: Dựng, sửa hoặc xuất mô hình Blender cho bài học STEM 3D. Dùng khi việc liên quan tới file .blend, script bpy, vật liệu, origin, hoạt ảnh hoặc xuất GLB.
---

# Dựng mô hình bằng Blender

## Trước khi dựng
1. Đọc mục của bài trong `docs/02_DAC_TA_9_BAI.md` và phần Blender trong `docs/03_RULES.md`.
2. Xem ảnh của bài trong `docs/hinh-minh-hoa/` nếu có, dựng theo bố cục và màu của ảnh.
3. Lấy danh sách vật thể của bài trong `tools/danh_sach_vat_the.json`.
4. Xem `blender/lop-N/` đã có file chưa. Có thì sửa tiếp, không dựng lại từ đầu.

## Cách làm
**Khối thô trước**
- Dựng đủ vật thể bằng khối cơ bản, đúng tên, đúng vị trí, đúng origin.
- Xuất GLB nháp, xem trên web thô để chắc tỉ lệ và hướng đúng trước khi làm đẹp.

**Hoàn thiện sau**
- Theo `docs/06_PHONG_CACH.md`: cạnh sắc, đủ chi tiết nhận dạng, vật liệu `mau_...` có sẵn trong file mẫu.
- Vật nhỏ lặp lại (lá, sỏi, cánh hoa) dùng chung mesh data.
- Giữ nguyên tên và origin đã chốt.

**Hoạt ảnh sau cùng**
- Làm đúng các hoạt ảnh trong mục "Hoạt ảnh" của đặc tả, dài khoảng 3–10 giây.
- Tạo keyframe xong thì đẩy action xuống NLA (Push Down) và đặt tên **track** theo `danh_sach_vat_the.json`.
- Nhiều vật cùng chuyển động trong một hoạt ảnh (xe, 4 bánh, vùng sóng) thì đặt track **trùng tên** trên từng vật; khi xuất sẽ gộp thành một.
- Chỉ dùng di chuyển, xoay, phóng to thu nhỏ, shape key. Đèn sáng tắt hay dòng nước hiện ẩn: thu nhỏ vật thể về gần 0.
- Bánh xe quay khớp quãng đường: góc quay (radian) = quãng đường ÷ bán kính.

**Dựng bằng script bpy**
- Lưu script ở `blender/lop-N/dung_lopN.py`, chạy lại phải ra cùng kết quả.
- Ưu tiên `bpy.data` và `bmesh`; `bpy.ops` phụ thuộc ngữ cảnh nên dễ lỗi khi chạy nền.
- API đổi theo phiên bản Blender: lỗi thuộc tính thì tra tài liệu đúng phiên bản, không đoán.
- Sau khi người đã chỉnh tay file `.blend`, **không** chạy lại script đè lên. Lưu ra file mới.

## Origin cần đúng
| Vật | Origin |
|---|---|
| Bánh xe | Tâm trục bánh |
| `tay_don` | Trục quay |
| `thang` | Bản lề ở gốc thang |
| Hành tinh | Tâm quả cầu |
| Lớp lọc | Tâm mặt đáy của lớp |
| Vật đặt trên sàn | Tâm mặt đáy, Z = 0 |

## Xuất và kiểm tra
```bash
blender blender/lop-4/lop4.blend --background --python tools/xuat_glb.py -- web-tho/models/lop4.glb
python tools/kiem_tra_glb.py lop4 web-tho/models/lop4.glb
```
Phải báo **ĐẠT** (khối thô thì thêm `--nhap`). Sau đó render hoặc chụp ít nhất 3 góc (trước, bên, trên) và **nhìn ảnh** trước khi báo xong; script không thấy được hình xấu, thủng hay lệch.

## Lỗi hay gặp
- **Web ra màu khác Blender:** vật liệu dùng node ngoài Principled BSDF, cần bake.
- **Vật quay văng ra xa:** origin sai hoặc chưa apply transform.
- **Không tìm thấy vật trên web:** tên có dấu chấm hoặc khoảng trắng nên bị three.js đổi.
- **Thiếu hoạt ảnh sau khi xuất:** action chưa đẩy xuống NLA, track bị tắt (mute) hoặc sai tên.
- **File nặng:** modifier Subdivision quá cao hoặc texture quá lớn.

## Không làm
Linh kiện, mạch điện, ốc vít, dây nối; chữ 3D; mô phỏng chất lỏng hay vật lí; cần thì tạo keyframe bằng tay.
