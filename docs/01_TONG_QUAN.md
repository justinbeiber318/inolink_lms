# Tổng quan dự án

## Mục tiêu
**Xong 9 mô hình 3D trước tiên**, mỗi lớp một bài, để báo cáo sếp. Mô hình dựng bằng Blender và dùng lại được khi làm web chính thức cho LMS cấp 1 – cấp 2.

> **Về web:** hiện chỉ cần một trang thô để xem mô hình, không cần đẹp. Web sẽ được làm lại sau rồi đưa mô hình vào.

## Phạm vi giai đoạn 1
| Làm | Để sau |
|---|---|
| 9 mô hình Blender hoàn chỉnh | Giao diện web chính thức, trang chọn lớp |
| Hoạt ảnh thể hiện hệ quả, nằm trong file GLB | Thao tác, nhiệm vụ, kết luận từng bài |
| Trang web thô: nạp, xoay, phát hoạt ảnh | Đăng nhập, nộp bài, chấm điểm |
| Ảnh và video để báo cáo | Linh kiện, mạch điện, code robot, file in 3D |

## 9 bài
| Lớp | Bài | Nền tảng | Loại | Độ khó | Đợt |
|---|---|---|---|---|---|
| 1 | Con đường đến trường an toàn | Chế tạo và thí nghiệm | Chính khóa | Vừa | 1 (bài mẫu) |
| 3 | Hệ Mặt Trời bao la | Chế tạo và thí nghiệm | Chính khóa | Dễ | 2 |
| 5 | Trống đồng Đông Sơn thu nhỏ | Thiết kế và in 3D | Tăng cường | Dễ | 2 |
| 6 | Mô hình tế bào thực vật | Chế tạo và thí nghiệm | Chính khóa | Dễ | 2 |
| 4 | Bình lọc nước cho bể cá | Chế tạo và thí nghiệm | Chính khóa | Vừa | 3 |
| 2 | Xe cứu hỏa và xe cứu thương | Robotics | Chính khóa | Vừa | 3 |
| 9 | Vườn rau IoT | Điện, điện tử, IoT | Tăng cường | Vừa | 3 |
| 7 | Xe tự lái tránh vật cản | Robotics | Tăng cường | Khó | 4 |
| 8 | Chế tạo cần cẩu đá Trebuchet | Thiết kế và cắt laser | Chính khóa | Khó | 4 |

Nếu gấp: làm trước lớp 4, 6, 7, 8.

## Quy trình một bài
```
Đặc tả → Khối thô → Hoàn thiện mô hình → Hoạt ảnh → Xuất GLB, xem trên web thô → Người kia review → Chốt
```

## Công nghệ
- **Blender:** cả hai dùng cùng một phiên bản. Phiên bản đang dùng: **5.3** (chốt 30/12/2026).
- **Định dạng bàn giao:** GLB (glTF 2.0), mang theo cả hình, vật liệu và hoạt ảnh.
- **Web thô:** một file HTML dùng three.js, không cần framework.

## Cấu trúc thư mục
```
stem-3d/
├── CLAUDE.md
├── Chia_viec_2_nguoi.xlsx
├── docs/                     tổng quan, đặc tả, rule, review, tiến độ
├── .claude/skills/           3 skill cho Claude
├── tools/                    xuất GLB, kiểm tra GLB, danh sách vật thể và hoạt ảnh
├── anh-minh-hoa/lop-N/       ảnh tham khảo của từng bài, thả ảnh vào đây
├── blender/mau/mau.blend     file mẫu, mở ra rồi Save As cho từng bài
├── blender/lop-4/lop4.blend  file gốc, mỗi lớp một thư mục (giữ lâu dài)
└── web-tho/
    ├── index.html            trang xem thô (sẽ bỏ khi làm web mới)
    └── models/lop4.glb       kết quả bàn giao (giữ lâu dài)
```

## Hai vai trò
Cả hai cùng dựng Blender, mỗi người phụ trách trọn bài và review bài của người kia.
- **Người 1 (Huy):** lớp 1 (bài mẫu), 3, 4, 9, 7.
- **Người 2:** web thô, lớp 5, 6, 2, 8.

## Xong giai đoạn 1 khi
- [ ] 9 bài qua đủ các mốc trong `05_TIEN_DO.md`
- [ ] Mở web thô xem được cả 9 mô hình và mọi hoạt ảnh
- [ ] Người chưa biết dự án nhìn mô hình là hiểu bài nói về gì
- [ ] Hình dáng và diễn biến đã có người phụ trách nội dung duyệt
- [ ] Có ảnh và video dự phòng cho buổi báo cáo

## Còn chờ chốt
- Ngày báo cáo: `__________`
- Thiết bị trình chiếu: `__________` (mặc định: laptop + máy chiếu)
- Màu, kiểu dáng: đề xuất trong `06_PHONG_CACH.md`, chờ duyệt
