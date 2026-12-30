# Phong cách mô hình

Kiểu **mô hình sa bàn**: hình gọn, cạnh sắc, đủ chi tiết để giống đồ thật, mỗi chất liệu nhìn ra chất liệu đó. Dùng chung cho cả 9 bài, xem lại một lần sau khi duyệt bài mẫu lớp 1 (L1-07).

![Ảnh mẫu phong cách](phong_cach.png)

## Kiểu khối
1. **Đúng dáng trước:** dựng theo hình dáng thật của vật (thân xe có mui, hốc bánh, kính vát), không xếp hộp và cầu trơn.
2. **Cạnh sắc:** Bevel 2 đoạn, rộng 0,5–2 cm với vật cỡ 1–3 m, bật Harden Normals. Chỉ thân xe và vật vốn bo tròn mới tới 3 cm.
3. **Chi tiết vừa đủ:** mỗi vật chính có 3–6 chi tiết giúp nhận ra nó, ví dụ khung cửa sổ, hàng ngói, đèn xe, mâm, tay nắm. Đứng xa không thấy thì bỏ.
4. **Khác chất liệu:** chọn vật liệu theo chất thật. Sơn bóng, kính, kim loại đặt cạnh cỏ, gỗ, đất nhám.
5. **Tán lá:** nhiều lá nhỏ phủ quanh khối tròn, 2 tông màu, như cây trong `blender/lop-1/lop1.blend`. Đá thì để mặt phẳng (Shade Flat). Các vật còn lại làm mượt theo góc 30–35°.
6. **Vật tròn:** 48 cạnh cho vật chính, 10–24 cạnh cho vật nhỏ.
7. Màu phẳng, không dùng ảnh texture, trừ model tải về và khi bài thật sự cần (ví dụ hoa văn trống đồng, vân bề mặt tế bào lớp 6). Ảnh để JPEG, tối đa 1024 px, chi tiết phụ 512 px. Lớp 6 dùng màu riêng, khai báo ở đầu `dung_lop6.py`. Ngoại lệ lớp 3: ảnh Trái Đất, Sao Hỏa, Sao Mộc 2048 px vì camera bay lại sát.
8. Vật chứa trong suốt có thành dày thật, nước nằm lọt bên trong, không trùng mặt với thành.

**Tránh kiểu đất sét:** mọi vật cùng độ nhám, cạnh bo to tròn, khối trơn không chi tiết, ánh sáng phẳng không có bóng.

## Bảng màu
Vật liệu có sẵn trong `blender/mau/mau.blend`. Chọn theo tên, không tự pha màu mới.

| Vật liệu | Mã màu | Độ nhám | Gợi ý dùng cho | Đặc biệt |
|---|---|---|---|---|
| `mau_do` | #D62839 | 0.25 | Xe cứu hỏa, đèn đỏ, điểm nhấn |  |
| `mau_cam` | #F07F13 | 0.3 | Vật cản, đèn xe, điểm nhấn |  |
| `mau_vang` | #FFBF1F | 0.3 | Đèn vàng, biển báo, ngôi sao |  |
| `mau_xanh_la` | #2FA84F | 0.3 | Đèn xanh, lục lạp |  |
| `mau_xanh_duong` | #1767D2 | 0.25 | Xe, biển báo, vật chính |  |
| `mau_xanh_nhat` | #7CC8F2 | 0.3 | Điểm nhấn |  |
| `mau_tim` | #7A3FC4 | 0.3 | Nhân tế bào |  |
| `mau_hong` | #F0719B | 0.35 | Màng tế bào |  |
| `mau_trang` | #F4F5F7 | 0.35 | Khung cửa, vạch đường, xe cứu thương, bông |  |
| `mau_xam_nhat` | #BFC5CD | 0.5 | Vỉa hè, bê tông, khói |  |
| `mau_xam` | #717A86 | 0.6 | Cản xe, sỏi, khối kĩ thuật |  |
| `mau_den` | #1E2127 | 0.4 | Chi tiết nhựa đen, than hoạt tính |  |
| `mau_co` | #6DA544 | 0.95 | Nền cỏ |  |
| `mau_la_dam` | #3B7A35 | 0.85 | Tán lá phần tối |  |
| `mau_la_sang` | #5E9E3E | 0.85 | Tán lá phần sáng, rau |  |
| `mau_go` | #A86A3A | 0.7 | Gỗ, cửa, khung trebuchet |  |
| `mau_nau` | #5E3D28 | 0.9 | Thân cây, gỗ tối |  |
| `mau_dat` | #805A3C | 0.95 | Đất |  |
| `mau_cat` | #E3C483 | 0.95 | Cát, đất khô |  |
| `mau_tuong` | #F3E9D6 | 0.9 | Tường nhà |  |
| `mau_ngoi` | #B5472F | 0.75 | Mái ngói, gạch |  |
| `mau_nhua_duong` | #42474F | 0.95 | Mặt đường |  |
| `mau_cao_su` | #191A1D | 0.85 | Lốp xe |  |
| `mau_kim_loai` | #D3D7DC | 0.25 | Mâm xe, tay nắm, trục quay | kim loại 1 |
| `mau_dong` | #B8763A | 0.35 | Trống đồng | kim loại 1 |
| `mau_kinh` | #16293A | 0.05 | Kính xe, cửa sổ |  |
| `mau_phat_sang` | #FFB52E | 0.6 | Mặt Trời | phát sáng 0.5 |
| `mau_nhua_trong` | #E4F3FA | 0.05 | Chai, cốc | độ đục 0.14 |
| `mau_nuoc_trong` | #1E90E8 | 0.05 | Nước sạch, vùng sóng | độ đục 0.65 |
| `mau_nuoc_duc` | #6E4510 | 0.3 | Nước đục | độ đục 0.96 |
| `mau_den_do_tat` | #5C1B20 | 0.3 | Kính đèn đỏ khi tắt |  |
| `mau_den_vang_tat` | #5E4614 | 0.3 | Kính đèn vàng khi tắt |  |
| `mau_den_xanh_tat` | #154A2B | 0.3 | Kính đèn xanh khi tắt |  |
| `mau_den_do_sang` | #FF2B2B | 0.3 | Kính đèn đỏ khi sáng | phát sáng 0.9 |
| `mau_den_vang_sang` | #FFB400 | 0.3 | Kính đèn vàng khi sáng | phát sáng 0.9 |
| `mau_den_xanh_sang` | #19D65C | 0.3 | Kính đèn xanh khi sáng | phát sáng 0.9 |
| `mau_tuong_vang` | #F3CB74 | 0.9 | Tường trường học |  |
| `mau_xanh_son` | #3F7FAE | 0.45 | Cửa, hàng rào, cổng |  |
| `mau_gach_he` | #C9C3B8 | 0.9 | Gạch vỉa hè, bậc thềm |  |
| `mau_da_nguoi` | #F0B08A | 0.6 | Bàn tay nhân vật |  |
| `mau_khoi` | #5B5E66 | 1.0 | Khói đám cháy |  |
| `mau_xam_than` | #3A3F47 | 0.45 | Hạt than hoạt tính sáng hơn |  |
| `mau_da_nau` | #A08468 | 0.6 | Sỏi, đá nâu |  |
| `mau_xanh_dam` | #23406E | 0.8 | Quần đồng phục |  |
| `mau_nuoc_duc_loang` | #8A6430 | 0.1 | Nước đục đọng trên sỏi | độ đục 0.72 |
| `mau_nuoc_loc` | #5DBBF2 | 0.05 | Nước đã lọc, trong hơn | độ đục 0.55 |
| `mau_dong_sang` | #D9A560 | 0.38 | Hoa văn nổi trên trống đồng | kim loại 0.6 |
| `mau_go_sang` | #D8A56A | 0.6 | Mặt bàn gỗ sáng |  |
| `mau_go_nhat` | #D3B48E | 0.6 | Mặt bàn gỗ nhạt, lớp 7; lối đi đất, lớp 9 |  |
| `mau_nhua_xanh` | #7DBBF0 | 0.15 | Thân bồn nước nhựa xanh trong | độ đục 0.3 |
| `mau_tia_nuoc` | #BFE6FA | 0.1 | Giọt nước phun | độ đục 0.85 |
| `mau_vien_kinh` | #CFEAF7 | 0.05 | Viền miệng cốc, chai, vệt bóng | độ đục 0.5 |
| `mau_vo_te_bao` | #4C9A32 | 0.4 | Thành tế bào |  |
| `mau_vo_te_bao_sang` | #7DB843 | 0.4 | Mép thành tế bào, đĩa trong lục lạp |  |
| `mau_te_bao_chat` | #BFDDA6 | 0.28 | Tế bào chất |  |
| `mau_tim_nhat` | #C79BE6 | 0.35 | Mặt cắt nhân tế bào |  |
| `mau_luoi_noi_chat` | #E8704F | 0.35 | Bào quan phụ trong tế bào chất |  |
| `mau_khong_bao` | #6DB2F5 | 0.05 | Không bào | độ đục 0.62 |
| `mau_den_xanh_duong` | #1F7BFF | 0.3 | Đèn ưu tiên của xe cứu hỏa, cứu thương | phát sáng 0.8 |

## Lưu ý
- **Ánh sáng trên web:** kính, sơn và kim loại cần có môi trường để phản chiếu. Web phải đặt environment map (three.js: `RoomEnvironment`) và một đèn nắng có bóng đổ. Thiếu thì kim loại bị đen, hình bị phẳng.
- Vật trong suốt chỉ dùng cho chai, cốc, nước, vùng sóng. Lồng nhiều lớp thì phải xem thử trên web vì dễ hiện sai thứ tự.
- File mẫu mở lên ở chế độ **Material Preview** với nền trời sáng. Chế độ Solid không cho thấy đúng màu, đừng dùng để đánh giá hình. File cũ còn mở ở Solid thì chạy `blender/mau/khung_nhin.py` (cách chạy ghi trong file).
- Để View Transform là **Standard** (file mẫu đã đặt sẵn) thì màu trong Blender mới gần với web.
- Thiếu màu: thêm vào `blender/mau/bang_mau.json`, chạy lại `tao_file_mau.py` rồi báo người còn lại. File bài đã tạo trước đó không tự cập nhật theo.
