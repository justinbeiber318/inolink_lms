---
name: web-tho
description: Làm hoặc sửa trang web thô để xem mô hình GLB của 9 bài STEM. Dùng khi việc nằm trong web-tho/ hoặc cần xem thử mô hình trên trình duyệt. Không dùng để làm web chính thức.
---

# Web thô để xem mô hình

Trang này chỉ để biết mô hình lên web có đúng không. Sau này làm web mới và bỏ trang này, nên làm nhanh, gọn, không trau chuốt.

## Chỉ cần 5 thứ
1. Ô chọn bài, lớp 1–9.
2. Xoay, phóng to, thu nhỏ.
3. Mỗi hoạt ảnh trong GLB một nút phát, kèm nút dừng.
4. Bấm vật thể thì hiện tên của nó.
5. Không nạp được file thì hiện rõ lý do.

## Cách làm
- Một file `web-tho/index.html`, three.js nạp qua import map với phiên bản cố định. Không framework, không bước build.
- Tự đặt camera vừa khung theo kích thước mô hình (`Box3`).
- Ánh sáng môi trường cộng một đèn chính, nền sáng trung tính để thấy đúng màu.
- Khi đổi bài thì gỡ mô hình cũ và giải phóng tài nguyên.
- Hoạt ảnh phát bằng `AnimationMixer`, lấy tên từ `gltf.animations`, không viết cứng.

## Chạy
```bash
cd web-tho
python -m http.server 8000
```
Mở `http://localhost:8000`. Mở thẳng file HTML sẽ không nạp được mô hình.

## Không làm
Giao diện đẹp, trang chọn lớp, nhiệm vụ, chấm điểm, đăng nhập. Không vá lỗi mô hình bằng code: sửa trong Blender rồi xuất lại.
