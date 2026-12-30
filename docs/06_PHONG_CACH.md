# Phong cách mô hình

Dùng chung cho cả 9 bài. Xem lại một lần sau khi duyệt bài mẫu lớp 4 (L4-07).

![Ảnh mẫu phong cách](phong_cach.png)

## Kiểu khối
1. Ghép từ khối cơ bản: hộp, trụ, cầu, nón. Nhìn bóng dáng là nhận ra vật.
2. Bo mọi cạnh nhìn thấy: Bevel 3 đoạn, rộng khoảng 3–5% cạnh lớn nhất của vật.
3. Hình trụ và hình cầu 32 cạnh. Vật nhỏ lặp lại nhiều thì 12–16 cạnh.
4. Mỗi vật 1–2 màu chính. Chi tiết quá nhỏ, đứng xa không thấy thì bỏ.
5. Màu phẳng, không dùng ảnh texture, trừ khi bài thật sự cần (ví dụ hoa văn trống đồng).
6. Hai vật cạnh nhau phải khác nhau rõ về độ sáng tối, để lên máy chiếu vẫn phân biệt được.

## Bảng màu
Vật liệu có sẵn trong `blender/mau/mau.blend`. Chọn theo tên, không tự pha màu mới.

| Vật liệu | Mã màu | Gợi ý dùng cho | Đặc biệt |
|---|---|---|---|
| `mau_do` | #E5484D | Mái nhà, xe cứu hỏa, đèn đỏ, điểm nhấn |  |
| `mau_cam` | #F5862E | Điểm nhấn, vật cản |  |
| `mau_vang` | #FFC93C | Đèn vàng, biển báo, ngôi sao |  |
| `mau_xanh_la` | #58B368 | Cỏ, nền, đèn xanh, lá non |  |
| `mau_xanh_la_dam` | #2F7D4F | Tán cây, lá già |  |
| `mau_xanh_duong` | #3B82E0 | Xe, vật chính |  |
| `mau_xanh_nhat` | #9AD7F5 | Kính, cửa sổ |  |
| `mau_tim` | #8E5BD0 | Nhân tế bào, điểm nhấn |  |
| `mau_hong` | #F58FB0 | Màng tế bào, điểm nhấn |  |
| `mau_go` | #C98F55 | Gỗ, khung, cửa |  |
| `mau_nau` | #7A4E36 | Thân cây, đất |  |
| `mau_cat` | #EBCF94 | Cát, đất khô |  |
| `mau_trang` | #F7F5F0 | Tường, bông, xe cứu thương |  |
| `mau_xam_nhat` | #C9CED6 | Mâm xe, khói, chi tiết phụ |  |
| `mau_xam` | #7C8594 | Mặt đường, sỏi, khối kĩ thuật |  |
| `mau_den` | #2B2F38 | Lốp xe, than hoạt tính |  |
| `mau_dong` | #C07A3E | Trống đồng | kim loại 0.8 |
| `mau_phat_sang` | #FFB52E | Mặt Trời | phát sáng 0.5 |
| `mau_nhua_trong` | #DDEFF7 | Chai, cốc | độ đục 0.25 |
| `mau_nuoc_trong` | #5BB8F0 | Nước sạch, vùng sóng | độ đục 0.6 |
| `mau_nuoc_duc` | #8F7447 | Nước đục | độ đục 0.9 |

## Lưu ý
- Vật trong suốt chỉ dùng cho chai, cốc, nước, vùng sóng. Đặt nhiều lớp trong suốt lồng nhau thì phải xem thử trên web thô vì dễ hiện sai thứ tự.
- Để View Transform là **Standard** (file mẫu đã đặt sẵn) thì màu trong Blender mới gần với web.
- Thiếu màu: thêm vào `blender/mau/bang_mau.json`, chạy lại `tao_file_mau.py` rồi báo người còn lại. File bài đã tạo trước đó không tự cập nhật theo.
