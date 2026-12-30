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
| 30/12/2026 | L1-05 | Người 2 (Claude chạy hộ, chờ Người 2 tự xem lại) | Cần sửa | 1: `lop1.glb` mất dáng đi của `ban_nho` |

### L1-05 – Lớp 1, 30/12/2026
- **[Chặn]** `web-tho/models/lop1.glb`, `ban_nho` – bạn nhỏ trượt qua đường, chân tay không cử động, cũng không quay đầu nhìn hai bên. Kênh `weights` trong GLB chỉ có 2 khung, toàn số 0, dù `lop1.blend` có đủ keyframe. Do chế độ `NLA_TRACKS` trong `tools/xuat_glb.py` không xuất được shape key. Đã thử đổi thành `export_animation_mode="ACTIONS", export_merge_animation="NLA_TRACK"`: ra đủ 258 khung; lớp 1, 2, 3 vẫn đủ tên hoạt ảnh và báo ĐẠT.
- **[Nên sửa]** `blender/lop-1/hoat_anh_lop1.py`, hàm `o_to` – 4 bánh xe không quay. Bánh đang ở kiểu xoay Quaternion nên Blender bỏ qua keyframe `rotation_euler`. Đã thử đặt `rotation_mode = "XYZ"` cho 4 bánh: quay đúng.
- **[Nên sửa]** `blender/lop-1/hoat_anh_lop1.py`, hàm `ban_nho` – sửa lỗi Chặn xong sẽ lộ ra lỗi này: `nhac_phai` tăng dần từ khung 1 tới 98 nên bạn nhỏ co chân phải trong lúc đứng chờ (khung 40 là 0,4; khung 75 là 0,76). Lúc dừng, khung 248 chân cũng đang co hết. Cần giữ 0 tới khung 97 và cho độ co về 0 ở nửa bước đầu, nửa bước cuối.
- **[Nên sửa]** Web thô chưa hiện tên tác giả hai model CC-BY của lớp 1 (Rules mục 4.4). Phần web, Người 2 làm. **Đã sửa 30/12/2026**, thêm cho cả lớp 2.
- **[Góp ý]** `tools/kiem_tra_glb.py` vẫn báo ĐẠT khi kênh hoạt ảnh đứng yên. Nên cảnh báo khi kênh shape key toàn số 0.

**Đã sửa 30/12/2026 (L1-06, Huy), chờ Người 2 xem lại:** cả lỗi Chặn, hai lỗi Nên sửa của `hoat_anh_lop1.py` và Góp ý. Đã chạy lại `hoat_anh_lop1.py` được.

Đã kiểm tra: đủ vật thể, `kiem_tra_glb.py` ĐẠT, nhìn đủ bốn phía và từ trên xuống không thấy thủng hay nhấp nháy, console không có lỗi của trang, đèn đổi xanh → vàng → đỏ, xe dừng trước vạch, bạn nhỏ chỉ đi khi đèn đỏ, lặp lại vẫn đúng từ đầu, `dung_lop1.py` chạy lại được, không có linh kiện hay mạch điện.
Chưa kiểm tra được: nhìn trên máy chiếu; so màu trực tiếp với Blender; chạy lại `hoat_anh_lop1.py`.
