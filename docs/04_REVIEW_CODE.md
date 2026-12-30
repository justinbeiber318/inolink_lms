# Review code và mô hình

## Khi nào
Trước mỗi lần gộp vào `main`. Người không viết phần đó duyệt; có thể nhờ Claude chạy skill `review-bai` trước rồi tự mở web thô xem.

## Mức lỗi
| Mức | Nghĩa | Xử lí |
|---|---|---|
| **Chặn** | Sai kiến thức, thiếu vật thể hoặc hoạt ảnh, không nạp được, vi phạm bản quyền | Sửa xong mới gộp |
| **Nên sửa** | Khó nhận ra, giật, vi phạm rule nhưng vẫn xem được | Sửa trong đợt này |
| **Góp ý** | Đẹp hơn, gọn hơn | Tùy người làm |

## A. Mô hình (quan trọng nhất)
- [ ] `python tools/kiem_tra_glb.py lop4 web-tho/models/lop4.glb` báo ĐẠT
- [ ] Đủ vật thể theo đặc tả, nhìn là nhận ra ngay
- [ ] Origin đúng tâm quay: bánh xe, tay đòn, thang không bị lệch
- [ ] Xoay một vòng không thấy mặt bị thủng, lật hay nhấp nháy
- [ ] Màu trên web thô giống trong Blender
- [ ] Nhìn từ xa trên máy chiếu vẫn rõ
- [ ] Tài nguyên tải về đã ghi nguồn

## B. Hoạt ảnh
- [ ] Phát được trên web thô, đúng tên
- [ ] Xem là hiểu hệ quả, không cần giải thích
- [ ] Không xuyên qua nhau, không giật, không văng ra ngoài cảnh
- [ ] Phát lại lần hai vẫn đúng từ đầu

## C. Script và web thô
- [ ] Script `bpy` chạy lại ra cùng kết quả, không chứa đường dẫn máy cá nhân
- [ ] Web thô nạp được bài, console không có lỗi đỏ
- [ ] Không có tính năng ngoài 5 thứ trong Rules mục 3

## D. Nội dung
- [ ] Hình dáng và diễn biến khớp `02_DAC_TA_9_BAI.md`
- [ ] Không có linh kiện, mạch điện ngoài phạm vi

## Mẫu ghi kết quả
```
Mã việc: L4-05          Người duyệt:            Ngày:
Kết luận: Đạt / Cần sửa
- [Chặn] file:dòng hoặc tên vật thể – lỗi – cách tái hiện
- [Nên sửa] ...
Chưa kiểm tra được: ...
```

## Nhật ký review
| Ngày | Mã việc | Người duyệt | Kết luận | Lỗi chặn |
|---|---|---|---|---|
