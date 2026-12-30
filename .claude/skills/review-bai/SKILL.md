---
name: review-bai
description: Review một bài học STEM 3D trước khi gộp vào main, gồm mô hình GLB, hoạt ảnh, script và nội dung. Dùng khi được nhờ review, duyệt hoặc kiểm tra một bài hay một mã việc.
---

# Review một bài

1. Xác định mã việc và bài. Đọc đặc tả của bài, `docs/03_RULES.md`, `docs/04_REVIEW_CODE.md`.
2. Xem thay đổi: `git diff main...HEAD`. Chỉ review phần thay đổi và phần nó ảnh hưởng.
3. Chạy `tools/kiem_tra_glb.py`.
4. Mở web thô, xoay đủ các phía, phát từng hoạt ảnh hai lần.
5. Đi qua mục A–D trong `04_REVIEW_CODE.md`.
6. Tự kiểm lại từng lỗi: tái hiện được không, dòng nào. Không chắc thì ghi "nghi ngờ".
7. Trả kết quả theo mẫu, lỗi Chặn để trước, và thêm dòng vào Nhật ký review.

## Lưu ý
- Đang ưu tiên mô hình. Không bắt lỗi web thô vì xấu hay thiếu tính năng.
- **Không tự sửa code** khi đang review, trừ khi được nhờ.
- Không đánh dấu mục chưa thật sự kiểm tra; ghi vào "Chưa kiểm tra được".
- Kiến thức nghi sai thì so với đặc tả; đặc tả cũng nghi sai thì hỏi người phụ trách nội dung.
- Không có lỗi thì nói "Đạt", không cần tìm cho có.
