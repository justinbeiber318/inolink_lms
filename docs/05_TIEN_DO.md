# Tiến độ

Cập nhật khi một bài qua mốc hoặc khi kết thúc phiên làm. Trạng thái từng việc nhỏ xem trong `Chia_viec_2_nguoi.xlsx`.

## Đang ở đâu
- **Đợt hiện tại:** Đợt 1, bài mẫu lớp 1
- **Việc tiếp theo:** Huy sửa lớp 7 (L7-06, làm trước vì chặn TK-01), lớp 4 (L4-06), lớp 9 (L9-06), Huy xem hình lớp 6 đã sửa không bào và ô khoét (L6-06), Huy duyệt bài mẫu lớp 1 (L1-07, Người 2 đã xem hình), Huy chốt điểm 1–6 của CB-05, người phụ trách nội dung chốt điểm 7–10
- **Cập nhật lần cuối:** 31/12/2026

## Mốc từng bài
Đánh `x` khi đạt, để trống khi chưa.

| Đợt | Bài | Đặc tả chốt | Khối thô | Mô hình đẹp | Hoạt ảnh | Review đạt | Nội dung duyệt |
|---|---|---|---|---|---|---|---|
| 1 | Lớp 1 – Đường đến trường (bài mẫu) | | x | x | x | x | |
| 2 | Lớp 3 – Hệ Mặt Trời | | x | x | x | x | |
| 2 | Lớp 5 – Trống đồng | | x | x | x | x | |
| 2 | Lớp 6 – Tế bào thực vật | | x | x | x | | |
| 3 | Lớp 4 – Bình lọc nước | | x | x | x | x | |
| 3 | Lớp 2 – Xe cứu hỏa, cứu thương | | x | x | x | x | |
| 3 | Lớp 9 – Vườn rau IoT | | x | x | x | x | |
| 4 | Lớp 7 – Xe tránh vật cản | | x | x | x | x | |
| 4 | Lớp 8 – Trebuchet | | x | x | x | x | |

**Khi nào được đánh dấu**
- **Đặc tả chốt:** cả hai đã đọc và không còn câu hỏi.
- **Khối thô:** GLB nháp đủ tên vật thể, đúng tâm quay.
- **Mô hình đẹp:** xong hình, vật liệu, xem được trên web thô.
- **Hoạt ảnh:** đủ hoạt ảnh, `kiem_tra_glb.py` báo ĐẠT.
- **Review đạt:** không còn lỗi Chặn.
- **Nội dung duyệt:** người phụ trách nội dung đồng ý.

## Kiểm tra tiến độ hằng tuần
1. Lọc Excel theo "Trễ" và "Chờ duyệt". Có việc nào nằm quá 2 ngày không?
2. Mốc trong file này có khớp Excel không?
3. Mở web thô, xem bài mới nhất. Chỉ tính là xong khi mô hình đã nạp và phát hoạt ảnh thật.
4. Hết đợt có kịp ngày báo cáo không? Nếu không, chuyển sang phương án 4 bài.

## Đang vướng
| Ngày | Mã việc | Vướng gì | Cần ai |
|---|---|---|---|
| 30/12/2026 | CB-05 | 10 điểm chưa khớp giữa đặc tả và mô hình, có sẵn đề xuất ở đầu `02_DAC_TA_9_BAI.md` | Điểm 1–6: Huy (Người 2 đã đồng ý). Điểm 7–10: người phụ trách nội dung |

## Quyết định đã chốt
| Ngày | Quyết định |
|---|---|
| 31/12/2026 | Duyệt bảng màu và kiểu khối trong `06_PHONG_CACH.md` (CB-04) |
| 30/12/2026 | Mô hình dựng bằng Blender |
| 30/12/2026 | Dùng Blender 5.3 cho cả hai máy |
| 30/12/2026 | Huy là Người 1 |
| 30/12/2026 | Được đẩy thẳng lên `main`; xong mỗi nhiệm vụ là push (Rules 5.4, 5.8) |
| 30/12/2026 | Đổi bài mẫu từ lớp 4 sang lớp 1 |
| 30/12/2026 | Vật khó dựng đẹp thì dùng model miễn phí (CC0, CC-BY). Ảnh tham khảo để trong `anh-minh-hoa/` |
| 30/12/2026 | Làm hệ quả trước, chưa làm linh kiện |
| 30/12/2026 | Xong mô hình 3D là ưu tiên số 1. Web chỉ làm thô để xem mô hình, sau làm lại web rồi đưa mô hình vào |

## Bàn giao phiên
Mỗi phiên thêm một dòng lên đầu.
| Ngày | Người | Mã việc | Đã xong | Còn dở, lưu ý |
|---|---|---|---|---|
| 31/12/2026 | Người 2 | CB-04, CB-05 (một phần) | Người 2 duyệt CB-04 (Huy làm), Excel chuyển Xong. CB-05: Người 2 đồng ý điểm 1–6 theo đề xuất, Excel chuyển Chờ duyệt | Huy ghi ý kiến vào cột Chốt ở đầu `02_DAC_TA_9_BAI.md`. Huy đồng ý thì mới sửa đặc tả, Rules mục 2.6 và thêm `bep_dun` vào `danh_sach_vat_the.json`. Điểm 7–10 chờ người phụ trách nội dung |
| 31/12/2026 | Người 2 | Chốt lớp 1, 2, 4, 7, 9 | Người 2 đã tự xem trên web thô và chốt: L1-03 đến L1-06, L2-01 đến L2-06, L4-01 đến L4-05, L7-01 đến L7-05, L9-01 đến L9-05 chuyển Xong trong Excel, tick Review đạt | Lỗi Nên sửa của lớp 4, 7, 9 vẫn chờ Huy sửa (L4-06, L7-06, L9-06). L1-07 để "Chờ duyệt": Người 2 đã xem hình, còn chờ Huy |
| 30/12/2026 | Người 2 | CB-05 (một phần) | Đối chiếu đặc tả với 9 file GLB: đủ mọi vật thể và hoạt ảnh. Gom 10 điểm chưa khớp thành bảng "Cần chốt" ở đầu `02_DAC_TA_9_BAI.md`, kèm đề xuất. Sửa chữ "bài mẫu" từ lớp 4 sang lớp 1 | Hai người chốt điểm 1–6, người phụ trách nội dung chốt điểm 7–10, rồi mới sửa đặc tả và Rules |
| 30/12/2026 | Người 2 | Web thô, lớp 2 | Đặt góc nhìn riêng cho lớp 2 để hai xe không che nhau. Đã xem cả 5 hoạt ảnh trên web thô, góc nhìn các lớp khác không đổi | Chỉ sửa `web-tho/index.html` (`GOC_NHIN`, thêm tham số `ngang`), mô hình không đổi. Cuối `cuu_thuong_chay` đầu thang cứu hỏa còn chắn một chút đầu xe cứu thương |
| 30/12/2026 | Người 2 | L2-06 (xem lại) | Xem lại giá đỡ thang lớp 2 Huy đã sửa: Đạt, thang và má đỡ xoay cùng nhau, không còn tuột chốt. Chi tiết trong `04_REVIEW_CODE.md` | Người 2 tự mở web thô xem lại rồi chốt. Bốn Góp ý của L2-05 vẫn còn |
| 30/12/2026 | Người 2 | L1-06 (xem lại) | Xem lại lớp 1 Huy đã sửa: Đạt, các lỗi của L1-05 đã hết, đèn đi bộ mới chạy đúng thứ tự. Chi tiết trong `04_REVIEW_CODE.md` | Người 2 tự mở web thô xem lại rồi chốt, sau đó hai người duyệt bài mẫu (L1-07). Còn 2 Góp ý, sửa hay không tùy Huy; lớp 1 sát trần 5 MB |
| 30/12/2026 | Người 2 | L6-06 | Sửa hai lỗi Huy ghi khi xem lại lớp 6: không bào xanh dương rõ hơn; ô khoét phía trước lõm vào, thấy lục lạp, ti thể, lưới nội chất bên trong. ĐẠT, 99.432 tam giác, 4,91 MB. Tên vật thể và `thao_roi` không đổi, đã xem trên web thô | Huy xem lại hình rồi chốt. **Sát trần cả hai mức**, muốn thêm gì phải bớt chỗ khác. Ti thể, lưới nội chất vẫn chờ người phụ trách nội dung duyệt |
| 30/12/2026 | Người 2 | L7-05, L9-05 | Review lớp 7 và lớp 9: cả hai Đạt, không có lỗi Chặn, mỗi bài 1 lỗi Nên sửa. Chi tiết trong `04_REVIEW_CODE.md`. Excel: L4-05, L7-05, L9-05 sang "Chờ duyệt" | Người 2 tự mở web thô xem lại rồi chốt. Huy sửa màu sóng lớp 7 (L7-06) và thước đo bể lớp 9 (L9-06); lớp 9 sát trần 100.000 tam giác và 5 MB |
| 30/12/2026 | Người 2 | L4-05 | Review lớp 4: Đạt, không có lỗi Chặn, 2 lỗi Nên sửa. Chi tiết trong `04_REVIEW_CODE.md` | Người 2 tự mở web thô xem lại rồi chốt. Huy sửa lượng nước hứng và lớp bông khó thấy (L4-06) |
| 30/12/2026 | Người 2 | L8-06 | Cắt thước lớp 8 còn 22 vạch, không còn thò ra ngoài mép bãi. ĐẠT, 23.331 tam giác, 1,01 MB. Các vật khác và hoạt ảnh `ban` không đổi | Huy xem lại rồi chốt. Ba Góp ý của L8-05 chưa làm |
| 30/12/2026 | Người 2 | L6-06 | Dựng lại lớp 6 từ đầu theo kiểu mô hình giải phẫu vì bản trước vẫn giống đồ chơi (chi tiết trong `04_REVIEW_CODE.md`). Tên vật thể và `thao_roi` giữ nguyên. `kiem_tra_glb.py` ĐẠT, 97.984 tam giác, 4,82 MB; đã xem trên web thô, bấm đủ 6 thành phần | Huy xem lại hình. Sát trần cả tam giác lẫn 5 MB, đừng thêm chi tiết. Ảnh vân trong `blender/lop-6/anh/` do script tự vẽ, không tải về. Tế bào chất dùng Transmission, web chính thức cần giữ |
| 30/12/2026 | Người 2 | L2-05 | Review lớp 2: Đạt, không có lỗi Chặn, 1 lỗi Nên sửa. Chi tiết trong `04_REVIEW_CODE.md`. Excel: đổi người ở L2-05 (Người 2) và L2-06 (Người 1) cho khớp thực tế | Người 2 tự mở web thô xem lại rồi chốt. Huy sửa giá đỡ thang không xoay theo thang (L2-06). Tách vật mới thì phải thêm tên vào `danh_sach_vat_the.json`; lớp 2 đang sát trần 100.000 tam giác |
| 30/12/2026 | Người 2 | L3-06, L6-06 | **Lớp 3:** Mặt Trăng quay 12 vòng thay vì 18, ảnh Trái Đất còn 1024 px. ĐẠT, 72.350 tam giác, 2,53 MB. **Lớp 6:** làm lại hình theo góp ý của Huy (chi tiết trong `04_REVIEW_CODE.md`), tên vật thể và hoạt ảnh giữ nguyên. ĐẠT, 98.172 tam giác, 3,09 MB. Đã xem cả hai trên web thô | Huy xem lại cả hai bài. Lớp 6 sát trần 100.000 tam giác, đừng thêm chi tiết. Màu lớp 6 nằm ở từng đỉnh (`Color Attribute` tên `mau`), tế bào chất dùng Transmission: web chính thức cần giữ hai thứ này. Đổi mã màu `mau_te_bao_chat`, `mau_khong_bao` (chỉ lớp 6 dùng) và tạo lại `mau.blend` |
| 30/12/2026 | Huy | Lớp 1, lớp 2 (sửa theo ý Huy), L6-05 | **Lớp 1:** thêm đèn đi bộ (`den_di_bo`, `den_di_bo_do_sang`, `den_di_bo_xanh_sang`), xe dừng hẳn thì đổi sang xanh, bạn nhỏ mới đi. ĐẠT, 81.516 tam giác, 4,96 MB. **Lớp 2:** cuối `cuu_hoa_chay` xe nâng thang, phun nước, lửa nhỏ dần, hơi nước bốc lên rồi khói mới tan. ĐẠT, 98.404 tam giác, 3,53 MB. Đã xem cả hai trên web thô. Đặc tả hai bài đã cập nhật theo | Người 2 khi review lớp 1, 2 thì xem bản này. **Danh sách vật thể có tên mới:** lớp 1 thêm 3, lớp 2 thêm 7 (lửa tách khỏi `khoi_nha_chay`). `cuu_hoa_chay` dài 11,8 giây, hơn mức 3–10 giây. Lớp 1 sát trần 5 MB, lớp 2 sát trần 100.000 tam giác, đừng thêm chi tiết. **Lớp 6:** Huy chưa duyệt hình vì trông trẻ con, Người 2 sửa theo gợi ý trong `04_REVIEW_CODE.md` |
| 30/12/2026 | Người 2 (Claude) | L8-01 đến L8-04 | Dựng lớp 8 theo `anh-minh-hoa/lop-8/`: đủ 8 vật thể, hoạt ảnh `ban` dài 10 giây, `kiem_tra_glb.py` ĐẠT (23.367 tam giác, 1,01 MB), đã phát trên web thô. Chuyển động tính bằng `mo_phong.py` (mô phỏng vật lí, chiếu chậm 2,4 lần) rồi ghi thành keyframe; đạn trúng tâm bia. Không dùng model tải về | Chờ duyệt hình. Hoạt ảnh kết thúc lúc đạn nằm dưới đất, lặp lại thì về tư thế chờ. Hoạt ảnh chỉ đúng với một mức đối trọng và một vị trí trục; web cho kéo thanh trượt thì tự tính lại, dùng công thức trong `mo_phong.py`. Khối lượng trong đó chọn cho chuyển động đẹp, không phải số liệu bài học. Thước có 25 vạch, vạch đỏ thứ 20 ngang với bia; số, đường bay và cờ các lần bắn để web làm |
| 30/12/2026 | Huy | L6-05 | Review lớp 6: Đạt, không có lỗi Chặn. Chi tiết trong `04_REVIEW_CODE.md`. Excel: đổi lại người ở L3-05 (Người 1) và L3-06 (Người 2) cho khớp thực tế | Huy tự mở web thô xem lại rồi chốt. Người 2 sửa mép không bào bị răng cưa (L6-06). Các bào quan ngoài đặc tả cần người phụ trách nội dung duyệt |
| 30/12/2026 | Huy | L1-06, L3-05, L5-05 | Xóa chữ CICADA trên biển số trước và sau của ô tô lớp 1 (cả `tai_ve.blend` lẫn `lop1.blend`), xuất lại `lop1.glb`: ĐẠT, 4,88 MB. Review lớp 3 và lớp 5: cả hai Đạt, không có lỗi Chặn. Chi tiết trong `04_REVIEW_CODE.md` | Huy tự mở web thô xem lại rồi chốt. Lớp 3 có 2 lỗi Nên sửa cho Người 2: Mặt Trăng quay quá nhanh, ảnh Trái Đất 2048 px. Nội dung thêm ngoài đặc tả của hai bài cần người phụ trách nội dung duyệt |
| 30/12/2026 | Người 2 (Claude) | L6-01 đến L6-04 | Dựng lớp 6 theo `anh-minh-hoa/lop-6/`: đủ 6 thành phần, hoạt ảnh `thao_roi` dài 9,5 giây, `kiem_tra_glb.py` ĐẠT (72.354 tam giác, 1,67 MB), đã phát trên web thô. Tự dựng hết bằng `dung_lop6.py`, không dùng model tải về | Chờ duyệt hình. Vài bào quan ngoài đặc tả (dải cam đỏ, túi cam, hạt vàng) theo ảnh mẫu, gộp trong `te_bao_chat`, không có tên riêng: cần người phụ trách nội dung duyệt. Thành tế bào là một khối, tháo rời theo tầng chứ không bung từng mảnh như ảnh mẫu. Thêm 6 màu vào bảng màu. Phần so với tế bào động vật để web làm. Web thô có góc nhìn riêng cho lớp 6 |
| 30/12/2026 | Huy | L1-06 | Sửa hết lỗi trong review L1-05: bạn nhỏ bước chân và quay đầu, 4 bánh xe lăn khớp quãng đường, không co chân lúc chờ. Sửa thêm bàn chân lún xuống đất. `kiem_tra_glb.py` ĐẠT (79.852 tam giác, 4,88 MB), đã phát trên web thô. File lớp 1, 2, 4, 7 mở ra ở chế độ có màu | Chờ Người 2 xem lại. **`xuat_glb.py` đổi chế độ xuất** sang `ACTIONS` gộp theo NLA track: đã so từng kênh, lớp 2, 3, 4, 5, 7, 9 không đổi nên không cần xuất lại. `kiem_tra_glb.py` nay báo lỗi khi shape key đứng yên suốt. File lớp 3, 5 của Người 2 chưa đổi khung nhìn, muốn đổi thì chạy `blender/mau/khung_nhin.py`. |
| 30/12/2026 | Người 2 (Claude) | L5-01 đến L5-04 | Dựng lớp 5 theo `anh-minh-hoa/lop-5/`: đủ 9 vật thể, hoạt ảnh `tach_vanh` dài 9,5 giây, `kiem_tra_glb.py` ĐẠT (83.652 tam giác, 4,38 MB), đã phát trên web thô. Hoa văn lấy từ model Sketchfab (`lay_hoa_van.py` → `anh/` → `dung_lop5.py`) | Chờ duyệt hình. Ngôi sao 12 cánh; vành 1 chim lạc, vành 2 răng cưa, vành 3 vòng tròn nối nhau. Bỏ tượng cóc vì ảnh mẫu không có. Đường kính mô hình 4,12 m cho dễ nhìn, web tự ghi số đo thật. Thay bản nháp của Huy (bản cũ xem ở commit `28a74ad`); giữ ý tưởng `truc_giua` của Huy: trục vàng chỉ hiện khi tách vành. Làm trước khi bài mẫu lớp 1 được duyệt (L1-07). Web thô có thêm góc nhìn riêng và thẻ giới thiệu ý nghĩa trống đồng cho lớp 5; lời trong thẻ (`lop5_gioi_thieu.json`) cần người phụ trách nội dung duyệt |
| 30/12/2026 | Người 2 (Claude) | L1-05 | Review lớp 1: Cần sửa, 1 lỗi Chặn. Chi tiết ở nhật ký trong `04_REVIEW_CODE.md`. Web thô hiện tên tác giả model tải về cho lớp 1, 2, 3, 4, 7. Cập nhật Excel: CB-02, CB-03 Xong; L3-01 đến L3-04 Chờ duyệt | Người 2 tự mở web thô xem lại rồi chốt kết quả. Lớp 2 và lớp 3 đã đổi người làm nên đổi luôn người review: Người 2 xem lớp 2, Huy xem lớp 3 |
| 30/12/2026 | Huy | L9-01 đến L9-04 | Dựng lớp 9, đã làm lại theo `anh-minh-hoa/lop-9/`: 4 luống xếp chéo, ống tưới chạy giữa. Hoạt ảnh `tuoi_nuoc` dài 9,2 giây, `kiem_tra_glb.py` ĐẠT (99.876 tam giác, 4,87 MB), đã phát trên web thô | Chờ Người 2 review. **Sát trần** 100.000 tam giác và 5 MB, muốn thêm gì phải bớt chỗ khác. Thêm tên: `san_vuon`, `bau_troi` (phông trời cong, chỉ thấy từ phía trong; web chính thức có nền riêng thì ẩn vật này), `hang_rao`, `cay_1`, `cay_2`, `bon_hoa`, `may_bom`, `dau_do_do_am`; `tia_nuoc` tách thành `tia_nuoc_1` đến `_4`. `dau_do_do_am` không có trong đặc tả, dựng theo ảnh thành khối kín, không dây; cần duyệt nội dung. Đất sẫm dần nhờ `dat_uot` trồi lên khỏi `dat_kho` (shape key `kho`: 1 là khô, 0 là ướt hết). Bể vơi bằng scale Z của `nuoc_trong_be`. Bảng và thước bể để trống cho web ghi số. Rau rũ chưa đổi sang màu vàng vì GLB không đổi được màu |
| 30/12/2026 | Huy | L7-01 đến L7-04 | Dựng lớp 7 theo `anh-minh-hoa/lop-7/`, hoạt ảnh `chay_ne_vat_can` dài 12,7 giây, `kiem_tra_glb.py` ĐẠT (27.238 tam giác, 1,51 MB), đã phát trên web thô, xe không chạm vật cản nào | Chờ Người 2 review. Thêm 3 tên: `mat_ban`, `vung_song_gap_vat`, `vet_duong`. Màu vật liệu không đổi được trong GLB nên dùng hai vùng sóng: xanh khi dò, cam khi gặp vật, đổi bằng scale. Hoạt ảnh dài hơn mức 3–10 giây vì xe tránh đủ 3 chỗ. Web kéo vật cản thì phải tự tính lại đường xe, hoạt ảnh chỉ đúng với vị trí ban đầu |
| 30/12/2026 | Huy | Lớp 5 (**bản nháp**, giao Người 2) | Bài của Người 2, dựng nhầm từ máy Huy. Người 2 toàn quyền dùng, sửa hoặc làm lại; Excel để "Chưa làm". Bản nháp dựng theo `anh-minh-hoa/lop-5/`, hoạt ảnh `tach_vanh` dài 7 giây, `kiem_tra_glb.py` ĐẠT (73.600 tam giác, 4,11 MB), đã phát trên web thô | Thêm tên `truc_giua` (trục vàng, chỉ hiện khi tách vành). Vành 1 chim lạc, vành 2 răng cưa, vành 3 vòng tròn tiếp tuyến; cần người phụ trách nội dung duyệt hoa văn. Mới có sao 12 cánh, bản 14 cánh như ảnh mẫu chưa dựng. Đường bán kính, đường kính để web vẽ |
| 30/12/2026 | Huy | L4-01 đến L4-04 | Dựng lớp 4 theo `anh-minh-hoa/lop-4/`, hoạt ảnh `do_nuoc` dài 9,8 giây, `kiem_tra_glb.py` ĐẠT (75.828 tam giác, 3,41 MB), đã phát trên web thô | Chờ Người 2 review. Thêm 3 tên: `nuoc_tren_soi`, `nuoc_tham`, `dong_nuoc_sach`. Nước đổi độ trong bằng màu vệt thấm: nâu ở sỏi, nhạt dần tới bông. Mỗi lớp vật liệu là một vật riêng, gốc ở đáy lớp; riêng bông có dáng theo cổ chai nên đổi chỗ thì phải dựng thêm dáng. **Lưu ý khi xuất:** một vật vừa có hoạt ảnh scale vừa có shape key thì lên web bị mất phần shape key, muốn ẩn hãy dùng thêm một shape key thu về một điểm |
| 30/12/2026 | Huy | L2-01 đến L2-04 | Dựng lớp 2 theo `anh-minh-hoa/lop-2/`, đủ 5 hoạt ảnh, `kiem_tra_glb.py` ĐẠT (94.580 tam giác, 3,39 MB), đã phát trên web thô, hai xe không va chạm | Việc vốn của Người 2, Huy làm trước, nên Người 2 review thay. Thêm tên `cuu_hoa_khung`, `cuu_thuong_khung` (khung gầm, vật cha của cả xe). Chữ thập màu xanh vì chữ thập đỏ là biểu tượng được bảo hộ. Biển bệnh viện để trống cho web ghi chữ. `xuat_glb.py` nay giữ kênh đứng yên và cho mọi hoạt ảnh bắt đầu từ giây 0; `lop1.glb`, `lop3.glb` chưa xuất lại |
| 30/12/2026 | Claude | L3-02 | Thay hình lớp 3 bằng model Sketchfab đã chỉnh (`lay_model.py` → `tai_ve.blend` → `dung_lop3.py`), giữ 2 hoạt ảnh. `kiem_tra_glb.py` ĐẠT: 72.350 tam giác, 2,73 MB. Web thô thêm nền sao, quầng sáng, dòng ghi tác giả | Chờ duyệt hình. Thêm `vanh_dai_tieu_hanh_tinh` vào danh sách vật thể, cần báo Huy. Vành đai không có trong đặc tả, cần duyệt nội dung. Ảnh Trái Đất 2048 px (quy định 1024) để nhìn gần không bị mờ |
| 30/12/2026 | Huy | L1-03, L1-04 | Hoạt ảnh `qua_duong` dài 10,7 giây, `kiem_tra_glb.py` ĐẠT (4,86 MB), đã phát trên web thô | Chờ Người 2 review. `xuat_glb.py` bỏ pháp tuyến của shape key cho nhẹ. Ảnh tham khảo chuyển sang `anh-minh-hoa/lop-N/` |
| 30/12/2026 | Huy | L1-01, L1-02 | Dựng xong hình lớp 1 theo `anh-minh-hoa/lop-1/lop1.png`, GLB nháp đạt kiểm tra `--nhap` (79.852 tam giác, 4,46 MB) | Chờ duyệt hình. Chưa có hoạt ảnh. Chữ trên cổng để web làm. Thêm 4 bánh xe vào danh sách vật thể, cần báo Người 2 |
| 30/12/2026 | Claude | L3 (bản thử) | `blender/lop-3/` và `lop3.glb`: đủ vật thể, 2 hoạt ảnh, `kiem_tra_glb.py` ĐẠT. Web thô thêm bảng thông tin hành tinh, đọc từ `lop3_thong_tin.json` | Làm trước bài mẫu lớp 4 theo yêu cầu. Cần duyệt: lời giới thiệu và số liệu hành tinh; `quay_quanh` dài 20 giây (quy định khoảng 3–10) để cả 8 hành tinh về chỗ cũ, lặp không giật; dùng ảnh texture thay màu phẳng |
| 30/12/2026 | Claude | CB-03 | `web-tho/index.html`: chọn bài, xoay, phát hoạt ảnh, xem tên vật thể, báo lỗi. Đã thử trên Chrome bằng GLB mẫu xuất từ `xuat_glb.py` | Chờ duyệt, chưa thử với mô hình thật. Cần mạng để tải three.js. Máy không có lệnh `python` thì dùng `py -m http.server 8000` |
| 30/12/2026 | Huy | CB-04 | Bảng 30 vật liệu trong `mau.blend`, `06_PHONG_CACH.md`, ảnh mẫu `phong_cach.png` | Đã làm lại vì bản đầu giống đất sét. Chờ cả hai xem ảnh và duyệt. Rules mục 2.6 thêm độ trong suốt vì lớp 4 cần chai và nước |
| 30/12/2026 | Huy | CB-01 | Chốt Blender 5.3, tạo `blender/mau/mau.blend` | Người 2 cần cài Blender 5.3. Bài mới: mở file mẫu rồi Save As |
| 30/12/2026 | Claude | CB-02, CB-05 (một phần) | Sửa `xuat_glb.py`, `kiem_tra_glb.py`; thêm vật thể còn thiếu cho lớp 2, 3, 7, 8, 9; đưa dự án lên git | Báo người còn lại về tên mới và nhờ tải thử repo. Lớp 4 chưa chốt cách thể hiện nước đổi độ trong |
| 30/12/2026 | Huy | L8-05 | Review lớp 8: Đạt, không có lỗi Chặn. Chi tiết trong `04_REVIEW_CODE.md` | Huy tự mở web thô xem lại rồi chốt. Người 2 sửa đầu thước thò ra ngoài bãi (L8-06); tay đòn khựng và dây đơ sau khi nhả đạn thì tùy |
| 30/12/2026 | Huy | L3-06, L6-06 (xem lại) | Xem lại lớp 3 và lớp 6 sau khi Người 2 sửa: cả hai Đạt, các lỗi Nên sửa đã xử lí. Chi tiết trong `04_REVIEW_CODE.md` | Huy tự xem trên web thô, nhất là hình lớp 6, rồi chốt. Hai người thống nhất cho lớp 6 dùng Transmission (ngoài Rules mục 2.6) |
| 30/12/2026 | Huy | Web thô, lớp 3 | Theo ý Huy: bấm hành tinh (hoặc nút Toàn cảnh) thì camera bay sang trong 1,2–2,4 giây thay vì nhảy thẳng tới; camera không chui vào trong thiên thể nữa. Đã thử đủ 90 cặp hành tinh, cả lúc đứng yên lẫn lúc phát `quay_quanh` | Chỉ sửa `web-tho/index.html` (`batDauBay`, `bayTiep`, `bamTheo`, `tranhVat`), mô hình không đổi. Web chính thức nên giữ kiểu chuyển cảnh này |
| 30/12/2026 | Huy | Lớp 3 (làm lại hình hành tinh) | Theo ý Huy, giữ nguyên Mặt Trời. Ảnh bề mặt mới, nét hơn (`lay_anh.py`); Sao Thủy, Trái Đất, Mặt Trăng, Sao Hỏa có gồ ghề; Trái Đất có mây và quầng khí quyển; vành Sao Thổ rộng và rõ hơn; Sao Thiên Vương có vành mảnh; thiên thạch là đá xám nâu; quỹ đạo mảnh, màu xanh xám. ĐẠT, 87.664 tam giác, khoảng 4,2 MB, các thiên thể không chạm nhau, khung cuối trùng khung đầu | **Người 2 kéo bản mới về trước khi sửa lớp 3** (`lop3.blend`, `dung_lop3.py`, `lay_model.py`, `tai_ve.blend` đều đổi). Tên vật thể, hoạt ảnh, số vòng giữ nguyên; cỡ và quỹ đạo của 4 hành tinh ngoài đổi chút ít để đủ chỗ cho vành. Ảnh Trái Đất, Sao Hỏa, Sao Mộc 2048 px, đã ghi ngoại lệ ở `06_PHONG_CACH.md`. Có dùng bản đồ pháp tuyến, chưa có trong Rules mục 2.6, hai người thống nhất. Web thô: quỹ đạo mờ đi khi lại gần |
| 30/12/2026 | Huy | Web thô, lớp 3 | Theo ý Huy: chọn vành đai tiểu hành tinh thì đá sáng vàng, có dải sáng nhấp nháy nhẹ phủ quanh vòng; chọn thứ khác hoặc Toàn cảnh thì tắt. Bấm vào khoảng trống giữa các viên đá cũng nhận | Chỉ sửa `web-tho/index.html` (`taoVongSang`, `sangVanhDai`), mô hình không đổi. Web chính thức nên giữ |
| 30/12/2026 | Huy | L2-06, L6-06 (xem lại) | **Lớp 2:** thêm vật thể `mam_xoay` (mâm và má đỡ thang), xoay cùng thang; ĐẠT, 98.404 tam giác, 3,54 MB, đã xem trên web thô. **Lớp 6** bản dựng lại: Đạt, không có lỗi Chặn, 2 lỗi Nên sửa, chi tiết trong `04_REVIEW_CODE.md` | **Danh sách vật thể lớp 2 có tên mới `mam_xoay`.** Người 2 xem lại lớp 2, sửa lớp 6. Huy tự xem hình lớp 6 rồi chốt |
| 30/12/2026 | Huy | L8-06 (xem lại) | Thước lớp 8 đã nằm gọn trong bãi, Đạt. Không còn lỗi Nên sửa | Huy tự xem trên web thô rồi chốt |
| 30/12/2026 | Huy | Chốt lớp 5, lớp 8 | Huy đã chốt: L5-01 đến L5-06 và L8-01 đến L8-06 chuyển Xong trong Excel, tick Review đạt | Lời giới thiệu lớp 5 (`lop5_gioi_thieu.json`) vẫn chờ người phụ trách nội dung duyệt. Các Góp ý còn lại sửa hay không tùy Người 2 |
| 30/12/2026 | Huy | Chốt lớp 3 | Huy đã chốt: L3-01 đến L3-06 chuyển Xong trong Excel, tick Review đạt | Hình hành tinh do phía Huy làm lại sau lần review cuối, Người 2 chưa xem: Người 2 nên xem qua. Vẫn chờ người phụ trách nội dung duyệt vành đai tiểu hành tinh và số liệu trong `lop3_thong_tin.json` |

## Để sau (khi làm lại web)
- Chuyển động phụ trong cảnh: xem `07_CHUYEN_DONG_LAM_SAU.md`
- Trang chọn lớp, giao diện chính thức
- Thao tác, nhiệm vụ, kết luận của 9 bài theo đặc tả
- Mô phỏng theo lựa chọn của người học (đổi lớp lọc, đối trọng, ngưỡng tưới…)
- Gắn vào LMS
