# Rules

## 1. Phạm vi
1. Làm đúng đặc tả của bài. Ý tưởng thêm ghi vào mục "Để sau" trong `05_TIEN_DO.md`.
2. Hệ quả trước, linh kiện sau. Bộ phận kĩ thuật chỉ là khối kín.
3. **Ưu tiên số 1 là xong mô hình 3D.** Web chỉ là trang thô để xem mô hình; sẽ làm lại web sau.
4. Bài mẫu lớp 1 chưa duyệt thì chưa làm bài khác.

## 2. Blender
1. Cả hai dùng cùng một phiên bản đã ghi trong Tổng quan.
2. Đơn vị mét, tỉ lệ 1. Cả cảnh nằm trong khoảng 10 × 10 m, mặt sàn ở Z = 0, mặt trước quay về **−Y**.
3. Tên vật thể: chữ thường, không dấu, nối bằng `_`, ví dụ `lop_cat`. Không dùng dấu chấm, khoảng trắng hay tên mặc định như `Cube.001`.
4. Vật nào cần chuyển động riêng thì là vật thể riêng, **origin đặt đúng tâm quay**.
5. Apply Rotation và Scale trước khi xuất. Scale phải là 1, 1, 1.
6. Vật liệu chỉ dùng Principled BSDF với màu, độ nhám, kim loại, phát sáng, độ trong suốt (Alpha). Lấy màu theo `06_PHONG_CACH.md`. Texture dạng procedural phải bake thành ảnh, vì glTF không mang theo được.
7. Không đặt chữ, đèn hay camera trong file xuất. Chữ và ánh sáng do web làm.
8. Giới hạn ban đầu mỗi bài: **100.000 tam giác, 5 MB**. Xem lại sau bài mẫu.
9. Hệ quả làm bằng hoạt ảnh trong file mô hình, tên lấy từ `danh_sach_vat_the.json`. Đặt mỗi hoạt ảnh thành một NLA track; các vật cùng tham gia thì đặt track **trùng tên**.
10. Hoạt ảnh chỉ dùng di chuyển, xoay, phóng to thu nhỏ và shape key. Không dựa vào đổi màu vật liệu, bật tắt hiển thị hay mô phỏng vật lí, vì không chắc sang được web. Cần đổi màu hoặc ẩn hiện thì dùng hai vật thể và thu nhỏ về gần 0.
11. Khung hình đầu của hoạt ảnh là trạng thái ban đầu của bài.
12. Xuất bằng `tools/xuat_glb.py`, không xuất tay, để lần nào cũng cùng thiết lập.

## 3. Web thô
1. Một trang HTML đơn giản, chỉ để xem mô hình. **Không** đầu tư giao diện, nhiệm vụ, hiệu ứng hay framework.
2. Đủ 5 thứ là dừng: chọn bài, xoay và phóng to, nút phát từng hoạt ảnh, bấm vật thể để xem tên, báo lỗi khi không nạp được file.
3. Không sửa lỗi mô hình bằng code web. Mô hình sai thì sửa trong Blender rồi xuất lại.
4. Mọi thứ cần giữ phải nằm trong file GLB. Web thô sẽ bỏ đi, GLB thì dùng lại.

## 4. Nội dung
1. Chữ hiển thị là tiếng Việt có dấu, câu ngắn. Lớp 1–2 tối đa khoảng 12 từ một câu.
2. Kiến thức lấy từ đặc tả. Muốn thêm thì phải có người phụ trách nội dung duyệt.
3. Khi làm web chính thức, bài mô phỏng có dòng "Mô phỏng minh họa".
4. Không dùng nhân vật, logo, mô hình có bản quyền. Vật khó tự dựng đẹp (người, xe, cây) thì được dùng model miễn phí trên mạng, chỉ nhận giấy phép **CC0** hoặc **CC-BY**; không nhận loại cấm thương mại (NC), cấm chỉnh sửa (ND) hay nhân vật giống phim, truyện, game. Tài nguyên tải về phải ghi nguồn và giấy phép vào `docs/NGUON_TAI_NGUYEN.md`; loại CC-BY phải hiện tên tác giả trên web.

## 5. Làm việc 2 người
1. **Excel** là nơi giao việc, hạn và trạng thái từng việc. **`05_TIEN_DO.md`** là mốc từng bài và ghi chú bàn giao.
2. File `.blend` không gộp được: mỗi file chỉ một người sửa tại một thời điểm. Người phụ trách bài giữ file, người kia cần sửa thì nhắn.
3. Đổi tên vật thể: sửa `danh_sach_vat_the.json`, báo người kia, rồi mới đổi trong Blender.
4. Được đẩy thẳng lên `main`. Bài trên `main` chưa chắc đã duyệt: xem cột trạng thái trong Excel. Việc dễ đụng phần người kia (web thô, script chung) thì nên làm trên nhánh đặt theo mã việc, ví dụ `l4-02-hoan-thien`.
5. File `.blend`, `.glb`, ảnh texture dùng Git LFS.
6. Người viết không tự duyệt việc của mình.
7. Vướng quá nửa ngày thì ghi vào "Đang vướng" và nhắn ngay.
8. **Xong mỗi nhiệm vụ là commit và push lên git ngay**, không để dồn. Trước khi push: kiểm tra đạt, cập nhật tài liệu, `git fetch` xem người kia có đẩy gì mới không; có thì gộp và giữ phần của cả hai.
