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
| 30/12/2026 | L3-05 | Huy (Claude chạy hộ, Huy đã chốt) | Đạt | 0 |
| 30/12/2026 | L5-05 | Huy (Claude chạy hộ, Huy đã chốt) | Đạt | 0 |
| 30/12/2026 | L6-05 | Huy (Claude chạy hộ) | Cần sửa | 0 |
| 30/12/2026 | L2-05 | Người 2 (Claude chạy hộ, chờ Người 2 tự xem lại) | Đạt | 0 |
| 30/12/2026 | L8-05 | Huy (Claude chạy hộ, Huy đã chốt) | Đạt | 0 |
| 30/12/2026 | L6-06 (bản dựng lại) | Huy (Claude chạy hộ, chờ Huy tự xem hình) | Đạt | 0 |
| 30/12/2026 | L8-06 (xem lại) | Huy (Claude chạy hộ, Huy đã chốt) | Đạt | 0 |
| 30/12/2026 | L3-06 (xem lại) | Huy (Claude chạy hộ, Huy đã chốt) | Đạt | 0 |
| 30/12/2026 | L6-06 (xem lại) | Huy (Claude chạy hộ, chờ Huy tự xem hình) | Đạt | 0 |
| 30/12/2026 | L4-05 | Người 2 (Claude chạy hộ, chờ Người 2 tự xem lại) | Đạt | 0 |
| 30/12/2026 | L7-05 | Người 2 (Claude chạy hộ, chờ Người 2 tự xem lại) | Đạt | 0 |
| 30/12/2026 | L9-05 | Người 2 (Claude chạy hộ, chờ Người 2 tự xem lại) | Đạt | 0 |
| 30/12/2026 | L1-06 (xem lại) | Người 2 (Claude chạy hộ, chờ Người 2 tự xem lại) | Đạt | 0 |
| 30/12/2026 | L2-06 (xem lại) | Người 2 (Claude chạy hộ, chờ Người 2 tự xem lại) | Đạt | 0 |

### L1-05 – Lớp 1, 30/12/2026
- **[Chặn]** `web-tho/models/lop1.glb`, `ban_nho` – bạn nhỏ trượt qua đường, chân tay không cử động, cũng không quay đầu nhìn hai bên. Kênh `weights` trong GLB chỉ có 2 khung, toàn số 0, dù `lop1.blend` có đủ keyframe. Do chế độ `NLA_TRACKS` trong `tools/xuat_glb.py` không xuất được shape key. Đã thử đổi thành `export_animation_mode="ACTIONS", export_merge_animation="NLA_TRACK"`: ra đủ 258 khung; lớp 1, 2, 3 vẫn đủ tên hoạt ảnh và báo ĐẠT.
- **[Nên sửa]** `blender/lop-1/hoat_anh_lop1.py`, hàm `o_to` – 4 bánh xe không quay. Bánh đang ở kiểu xoay Quaternion nên Blender bỏ qua keyframe `rotation_euler`. Đã thử đặt `rotation_mode = "XYZ"` cho 4 bánh: quay đúng.
- **[Nên sửa]** `blender/lop-1/hoat_anh_lop1.py`, hàm `ban_nho` – sửa lỗi Chặn xong sẽ lộ ra lỗi này: `nhac_phai` tăng dần từ khung 1 tới 98 nên bạn nhỏ co chân phải trong lúc đứng chờ (khung 40 là 0,4; khung 75 là 0,76). Lúc dừng, khung 248 chân cũng đang co hết. Cần giữ 0 tới khung 97 và cho độ co về 0 ở nửa bước đầu, nửa bước cuối.
- **[Nên sửa]** Web thô chưa hiện tên tác giả hai model CC-BY của lớp 1 (Rules mục 4.4). Phần web, Người 2 làm. **Đã sửa 30/12/2026**, thêm cho cả lớp 2.
- **[Góp ý]** `tools/kiem_tra_glb.py` vẫn báo ĐẠT khi kênh hoạt ảnh đứng yên. Nên cảnh báo khi kênh shape key toàn số 0.

**Đã sửa 30/12/2026 (L1-06, Huy), chờ Người 2 xem lại:** cả lỗi Chặn, hai lỗi Nên sửa của `hoat_anh_lop1.py` và Góp ý. Đã chạy lại `hoat_anh_lop1.py` được.

**Xem lại 30/12/2026 (L1-06, Người 2): Đạt**, không còn lỗi Chặn hay Nên sửa.
- Các lỗi cũ đều đã hết: bạn nhỏ bước chân, vung tay, nhìn đủ hai bên và đứng yên lúc chờ; 4 bánh xe lăn khớp quãng đường.
- Đèn đi bộ mới chạy đúng thứ tự: đèn xe đỏ (khung 55) → xe dừng hẳn (66) → đèn đi bộ xanh (70) → bạn nhỏ nhìn hai bên (74) → bước xuống đường (98).
- **[Góp ý]** `ban_nho` – khung 210–211, mũi giày trái lún vào mép vỉa hè phía trường tới gần 10 cm. Chỉ khoảng 0,1 giây, phóng to mới thấy. Nâng người sớm hơn khoảng 2 khung trong hàm `do_cao` là hết.
- **[Góp ý]** `cot_den` – đèn cho xe quay mặt về phía người xem, gần như song song với đường, nên người lái không nhìn thấy đèn. Giữ vậy thì học sinh dễ nhìn; hai người chốt khi duyệt bài mẫu (L1-07).

Đã kiểm tra: `kiem_tra_glb.py` ĐẠT (81.516 tam giác, 4,96 MB); đủ vật thể; xe dừng trước vạch, không chạm bạn nhỏ hay vật nào; phát lượt hai vẫn đúng từ đầu; nhìn các phía và từ trên không thủng; hai script chạy lại ra hình và hoạt ảnh giống hệt, xuất lại ra đúng file GLB đang dùng.
Chưa kiểm tra được: nhìn trên máy chiếu.

Đã kiểm tra: đủ vật thể, `kiem_tra_glb.py` ĐẠT, nhìn đủ bốn phía và từ trên xuống không thấy thủng hay nhấp nháy, console không có lỗi của trang, đèn đổi xanh → vàng → đỏ, xe dừng trước vạch, bạn nhỏ chỉ đi khi đèn đỏ, lặp lại vẫn đúng từ đầu, `dung_lop1.py` chạy lại được, không có linh kiện hay mạch điện.
Chưa kiểm tra được: nhìn trên máy chiếu; so màu trực tiếp với Blender; chạy lại `hoat_anh_lop1.py`.

### L2-05 – Lớp 2, 30/12/2026
Kết luận: **Đạt**, không có lỗi Chặn.
- **[Nên sửa]** `thang`, `cuu_hoa_than` (`blender/lop-2/dung_lop2.py:175` và hàm `goc_thang`) – cuối `cuu_hoa_chay`, thang xoay ngang 48° về phía nhà cháy, còn hai má đỡ màu vàng và chốt bản lề nằm trong `cuu_hoa_than` nên đứng yên. Trục thang tuột khỏi chốt, thân thang cắt qua má đỡ. Thấy rõ khi phóng to nóc xe từ giây 7,5 tới hết. Cách sửa: tách mâm xoay và má đỡ thành vật riêng (ví dụ `mam_xoay`, làm cha của `thang`), cho vật này xoay ngang còn `thang` chỉ nâng; hoặc bỏ xoay ngang, chỉ nâng thang rồi chỉnh lại điểm đầu của `tia_nuoc_1`.
- **[Góp ý]** Đuôi xe cứu thương sau khi ghép còn khe khoảng 10 cm giữa mép dưới `cuu_thuong_cua_sau` và cản sau, nhìn từ phía sau thấy xuyên gầm.
- **[Góp ý]** `hoi_nuoc_1`, `hoi_nuoc_2` là các quả cầu trắng đục, nhìn gần giống bông gòn hơn hơi nước. Cho hơi trong hoặc gồ ghề như cột khói thì dễ nhận hơn.
- **[Góp ý]** Ở góc nhìn mặc định trên web, xe cứu thương che gần hết xe cứu hỏa, nên lúc phát `ghep_cuu_hoa` khó đếm đủ 4 bánh. Nhìn thẳng từ phía trước thì không bị che. Đặt góc nhìn riêng cho lớp 2 trên web là đủ, không cần sửa mô hình (phần web, Người 2 làm).
- **[Góp ý]** `cuu_hoa_chay` dài 11,8 giây, hướng dẫn là 3–10 giây. Lí do hợp lí (chạy tới nơi rồi mới dập lửa), giữ được nếu cả hai đồng ý.

**Đã sửa 30/12/2026 (L2-06, Huy), chờ Người 2 xem lại:** lỗi Nên sửa. Mâm xoay và hai má đỡ tách thành `mam_xoay`, xoay ngang cùng thang quanh đúng một trục nên thang không tuột khỏi chốt nữa. Má đỡ còn quệt vào súng phun nên thu má đỡ nhỏ lại và dịch súng ra 6 cm; đo lại từ lúc xe dừng tới hết không còn chạm. Bốn Góp ý chưa sửa.

**Xem lại 30/12/2026 (L2-06, Người 2): Đạt**, không còn lỗi Chặn hay Nên sửa.
- Lỗi thang tuột khỏi chốt đã hết: `mam_xoay` và `thang` xoay ngang cùng góc, bản lề giữ nguyên chỗ trong cả `ghep_cuu_hoa`, `nang_thang`, `cuu_hoa_chay`. Má đỡ không còn chạm súng phun.
- Bốn Góp ý của L2-05 vẫn còn, sửa hay không tùy hai người. Riêng góc nhìn mặc định trên web, Người 2 **đã sửa 30/12/2026**: nhìn chếch từ trên, hai xe không còn che nhau.

Đã kiểm tra: `kiem_tra_glb.py` ĐẠT (98.404 tam giác, 3,54 MB); hai xe không chạm nhau, không chạm nhà, cây, người trong cả 5 hoạt ảnh; phát lượt hai `cuu_hoa_chay`, `nang_thang`, `ghep_cuu_hoa` vẫn đúng từ đầu; `dung_lop2.py` chạy lại ra hình và hoạt ảnh giống hệt, xuất lại ra đúng file GLB đang dùng.
Chưa kiểm tra được: nhìn trên máy chiếu.

Đã kiểm tra: `kiem_tra_glb.py` ĐẠT (98.404 tam giác, 3,53 MB); đủ vật thể và 5 hoạt ảnh đúng tên; cảnh nằm trong khung 10 m; bánh xe quay đúng chiều, khớp quãng đường; hai xe không chạm nhau, không chạm nhà, cây, người suốt 5 hoạt ảnh; hai tia nước tới đúng chỗ cháy, lửa tắt trước, khói tan sau; phát lượt hai vẫn đúng từ đầu; nhìn các phía và từ trên không thủng; console không có lỗi của trang; `dung_lop2.py` chạy lại ra hình và hoạt ảnh giống hệt; không có đường dẫn máy cá nhân; có ghi nguồn và hiện tên tác giả phần đầu nhân vật; không có chữ, linh kiện hay mạch điện.
Chưa kiểm tra được: nhìn trên máy chiếu.

### L3-05 – Lớp 3, 30/12/2026
Kết luận: **Đạt**, không có lỗi Chặn.
- **[Nên sửa]** `blender/lop-3/dung_lop3.py:35`, `VONG_MAT_TRANG = 18` – Mặt Trăng quay một vòng quanh Trái Đất chỉ mất 1,1 giây, chấm lại nhỏ nên nhìn toàn cảnh khó nhận ra chiều quay, trong khi đặc tả cần thấy chiều này. Giảm còn khoảng 12 vòng thì vẫn lặp khít.
- **[Nên sửa]** `blender/lop-3/anh/trai_dat.jpg` – ảnh 2048 × 1024 px, quá mức 1024 px ở `06_PHONG_CACH.md` mục 7. Thu nhỏ, hoặc hai người thống nhất cho Trái Đất là ngoại lệ (file mới 2,73 MB, còn dư chỗ).
- **[Góp ý]** `quay_quanh` dài 20 giây, hướng dẫn trong skill là 3–10 giây. Lí do hợp lí (mọi hành tinh về đúng chỗ cũ để lặp không giật), nên giữ được, chỉ cần cả hai đồng ý.
- **[Góp ý]** `diem_danh_dau` bán kính 1,6 cm, ở góc toàn cảnh gần như không thấy, phải bấm nút Trái Đất để lại gần. Làm to hơn sẽ dễ thấy trên máy chiếu.
- **Cần người phụ trách nội dung duyệt:** `vanh_dai_tieu_hanh_tinh` không có trong đặc tả; lời và số liệu trong `lop3_thong_tin.json`.

**Đã sửa 30/12/2026 (L3-06, Người 2), chờ Huy xem lại:** hai lỗi Nên sửa. Mặt Trăng còn 12 vòng, ảnh Trái Đất còn 1024 × 512 px. Hai Góp ý giữ nguyên: `quay_quanh` vẫn 20 giây, `diem_danh_dau` vẫn cỡ cũ.

**Xem lại 30/12/2026 (Huy, Claude chạy hộ): Đạt.** Hai lỗi Nên sửa đã hết: Mặt Trăng quay đúng 12 vòng, khoảng 1,7 giây một vòng; `trai_dat.jpg` còn 1024 × 512 px, lại gần vẫn rõ các châu lục. Các phần khác không đổi: 8 hành tinh đúng thứ tự, khung cuối trùng khung đầu, không thiên thể nào chạm nhau, console không có lỗi đỏ, `dung_lop3.py` chạy lại ra cùng hoạt ảnh.
- **[Góp ý]** Trong `quay_quanh`, Trái Đất đi 6 vòng còn Mặt Trăng 12 vòng, tức một năm chỉ có 2 vòng Mặt Trăng (thật là khoảng 13). Nên thêm chữ "tốc độ" vào dòng ghi chú "không theo tỉ lệ thật" trong `lop3_thong_tin.json`.

Đã kiểm tra: `kiem_tra_glb.py` ĐẠT; đủ vật thể; đúng thứ tự 8 hành tinh; Trái Đất tự quay, các quỹ đạo và Mặt Trăng đều ngược chiều kim đồng hồ khi nhìn từ cực Bắc; trục Trái Đất giữ nguyên hướng; điểm đánh dấu đi từ ngày sang đêm rồi về ngày; các thiên thể không chạm nhau suốt 20 giây; khung cuối trùng khung đầu; phát lượt hai vẫn đúng; nhìn từ trên, dưới và nhiều phía không thủng; web có dòng "Kích thước và khoảng cách không theo tỉ lệ thật" và tên tác giả; console không có lỗi đỏ; `dung_lop3.py` chạy lại ra hoạt ảnh giống hệt; giấy phép model trên Sketchfab đúng là CC-BY.
Chưa kiểm tra được: nhìn trên máy chiếu; chạy lại `lay_model.py` (cần file model gốc); đối chiếu từng số liệu với trang NASA.

### L4-05 – Lớp 4, 30/12/2026
Kết luận: **Đạt**, không có lỗi Chặn.
- **[Nên sửa]** `nuoc_trong_coc` (`blender/lop-4/dung_lop4.py:391`, `hung(0.8)`) – nước trong hứng được nhiều gấp khoảng 2,3 lần nước đục đổ vào (đổ khoảng 0,36 m³, hứng 0,84 m³), học sinh tinh ý sẽ thắc mắc nước ở đâu ra. Cách sửa: hạ mực nước cuối xuống khoảng 0,40 m thay vì 0,8 m, hoặc cho cốc nước đục to hơn.
- **[Nên sửa]** `lop_bong` – bông có đủ xuống tới cổ chai, nhưng màu trắng nhạt lẫn vào vỏ chai trong và nền sáng, vòng của `gia_do` lại nằm ngang đúng chỗ đó, nên chỉ nhận ra một dải trắng mỏng trên vòng, phần dưới trông như chai rỗng. Bông là một lớp lọc cần nhận ra trong bài. Cách sửa: cho bông đậm bóng và gồ ghề hơn (trắng ngà), hoặc làm vòng đỡ mảnh hơn.
- **[Góp ý]** `nuoc_tham` – khoảng khung 125, vài vệt nước nhô thành gai nhọn ở miệng chai, dưới nắp xanh. Chỉ thấy khi phóng gần.

Đã kiểm tra: `kiem_tra_glb.py` ĐẠT (75.828 tam giác, 3,41 MB); đủ vật thể và hoạt ảnh `do_nuoc` (9,75 giây) đúng tên; cảnh nằm trong khung 10 m; đúng thứ tự sỏi, cát, than, bông; nước đục đổ vào, trong dần qua từng lớp, nước trong dâng lên ở cốc hứng; cốc rót không chạm chai, giá, bạn nhỏ hay bếp; phát lượt hai giống hệt lượt đầu; nhìn các phía và từ trên không thủng; console chỉ báo thiếu favicon; `dung_lop4.py` chạy lại ra kết quả giống hệt; không có đường dẫn máy cá nhân; có ghi nguồn và hiện tên tác giả phần đầu nhân vật; không có chữ, linh kiện hay mạch điện.
Chưa kiểm tra được: nhìn trên máy chiếu.

### L5-05 – Lớp 5, 30/12/2026
Kết luận: **Đạt**, không có lỗi Chặn hay Nên sửa.
- **[Góp ý]** Dải người múa trên `than_trong`: mép phải của mỗi cặp thứ hai có một nét dọc thẳng như bị cắt ngang hình, chỉ thấy khi phóng to. Sửa vùng cắt dải `nguoi` trong `lay_hoa_van.py` nếu có dịp.
- **[Góp ý]** Web thô có thẻ giới thiệu (lớp 5) và bảng thông tin (lớp 3), nằm ngoài 5 thứ ở Rules mục 3.2. Không cần gỡ, nhưng đừng làm thêm; nội dung đã để ở file JSON riêng nên web chính thức dùng lại được.
- **Cần người phụ trách nội dung duyệt:** lời trong `lop5_gioi_thieu.json`, nguồn hiện là Wikipedia.

Đã kiểm tra: `kiem_tra_glb.py` ĐẠT; đủ 9 vật thể; ngôi sao 12 cánh; ngôi sao và 3 vành luôn cùng tâm, chỉ đổi độ cao, không xuyên nhau, về đúng chỗ cũ; `truc_giua` chỉ hiện khi tách vành; phát lượt hai vẫn đúng; nhìn trên, dưới, các phía không thủng; màu trên web giống khi render trong Blender; có ghi chú "không phải bản sao của một chiếc trống cụ thể" và tên tác giả; console không có lỗi đỏ; `dung_lop5.py` chạy lại ra file GLB giống hệt từng byte; giấy phép model trên Sketchfab đúng là CC-BY.
Chưa kiểm tra được: nhìn trên máy chiếu; chạy lại `lay_hoa_van.py` (cần file model gốc).

### L6-05 – Lớp 6, 30/12/2026
Kết luận: **Cần sửa**. Không có lỗi Chặn, nhưng Huy đã tự xem trên web thô và chưa duyệt hình.
- **[Nên sửa]** Nhìn chung mô hình (ý kiến của Huy) – hơi xấu, trông trẻ con, chưa hợp học sinh lớp 6. So với `anh-minh-hoa/lop-6/`, gợi ý sửa:
  - Màu đang phẳng và gắt như đồ chơi nhựa. Hạ độ rực, cho xanh lá và hồng trầm hơn, mỗi bộ phận có đậm nhạt.
  - Tế bào chất đang đục như bột nặn. Làm bóng và hơi trong như thạch.
  - Màng tế bào là dải hồng dày. Làm mỏng, trong hơn, ôm sát mặt trong của thành.
  - Thành tế bào trơn và cục ở 6 góc. Làm góc gọn hơn, mặt ngoài có vân hoặc gồ ghề nhẹ.
  - Không bào nên to và trong rõ hơn, vì đây là đặc điểm chính của tế bào thực vật.
- **[Nên sửa]** `khong_bao` và chỗ lõm trong `te_bao_chat` (`blender/lop-6/dung_lop6.py`, hàm `day_bao_quan`) – mép không bào chỗ giáp tế bào chất bị răng cưa, thấy rõ khi nhìn từ trên xuống hoặc phóng to. Lưới tế bào chất cắt ngang mặt túi trong suốt nên đường giao nhau gãy khúc.
- **[Góp ý]** Màu không bào trên web ngả xanh ngọc, trong Blender là xanh dương. Do túi trong suốt nằm trên nền xanh lá; tăng độ đục của `mau_khong_bao` thì hai bên gần nhau hơn.
- **[Góp ý]** Khi tháo rời, `nhan` chạm nhẹ vào một lục lạp bên trái (khoảng 3 mm, khung 72 đến 150). Mắt thường khó thấy; cho `nhan` nhấc cao hơn hoặc lệch thêm chút là hết.
- **Cần người phụ trách nội dung duyệt:** dải đỏ cam, túi cam, hạt vàng và hạt tím nhạt là bào quan ngoài đặc tả, bấm vào chỉ hiện tên `te_bao_chat`. Học sinh có thể hỏi đó là gì.

**Đã sửa 30/12/2026 (L6-06, Người 2), chờ Huy xem lại hình:** cả hai lỗi Nên sửa và hai Góp ý. Màu trầm hơn, có đậm nhạt; tế bào chất bóng, hơi trong; màng mỏng, ôm sát thành; thành có thớ sợi, góc gọn hơn; không bào to hơn, dáng hạt đậu, xanh dương hơn, mép hết răng cưa; `nhan` không còn chạm lục lạp khi tháo rời. Các bào quan ngoài đặc tả vẫn chờ người phụ trách nội dung.

**Xem lại 30/12/2026 (Huy, Claude chạy hộ): Đạt về kĩ thuật, chờ Huy tự xem hình.** Hình đã gần ảnh minh họa hơn hẳn: màu trầm, có đậm nhạt, tế bào chất bóng và hơi trong, thành có thớ và góc gọn, nhân cắt góc thấy rõ bên trong, không bào to và trong. `kiem_tra_glb.py` ĐẠT; tháo rời không bộ phận nào chạm nhau rồi về đúng chỗ cũ; nhìn trên, dưới, các phía không thủng; console không có lỗi đỏ; `dung_lop6.py` chạy lại ra hình như cũ (lệch dưới 0,1 mm).
- **[Góp ý]** Mép không bào đã đỡ nhiều nhưng chưa hết hẳn răng cưa: phóng to vẫn thấy gợn nhỏ bên trong mép phải, và viền sáng lởm chởm quanh vài lục lạp khi nhìn từ trên xuống. Góc nhìn thường không thấy.
- **[Góp ý]** Vật liệu `te_bao_te_bao_chat` dùng Transmission, chưa có trong danh sách ở Rules mục 2.6. Web thô hiện đúng. Hai người thống nhất cho lớp 6 là ngoại lệ, và nhớ khi làm web chính thức.

**Dựng lại 30/12/2026 (L6-06, Người 2), chờ Huy xem lại hình:** Huy thấy bản sửa trên vẫn giống đồ chơi nên dựng lại từ đầu theo kiểu mô hình giải phẫu. Thành thẳng cạnh, thấy các lớp ở mặt cắt, có vân sợi, khoét một ô phía trước để nhìn vào trong. Tế bào chất trong như thạch. Nhân có màng kép và lỗ nhân. Lục lạp có nhiều chồng đĩa mỏng nối nhau. Mọi bề mặt có vân và bóng khe. **Cần người phụ trách nội dung duyệt:** lưới nội chất, bộ máy Golgi, ti thể, ribôxôm vẽ rõ hơn bản cũ nhưng không có trong đặc tả, bấm vào chỉ hiện `te_bao_chat`.

**Xem lại 30/12/2026 (Huy, Claude chạy hộ): Đạt về kĩ thuật, chờ Huy tự xem hình.** Không có lỗi Chặn. Hết hẳn vẻ đồ chơi: nhân thấy màng kép và hạch nhân, lục lạp có chồng đĩa rõ, thành có lớp và vân sợi, mép không bào hết răng cưa. `kiem_tra_glb.py` ĐẠT (97.984 tam giác, 4,82 MB); lúc tháo rời các bộ phận không chạm nhau, về đúng chỗ cũ; nhìn trên, dưới, các phía không thủng; console không có lỗi đỏ; `dung_lop6.py` chạy lại ra hình như cũ (lệch dưới 0,1 mm), ảnh vân giống hệt.
- **[Nên sửa]** `khong_bao` – trên web nhạt và ngả xanh lá, gần lẫn vào tế bào chất khi chưa tháo rời, nhìn xa khó nhận ra. Đây là bộ phận to nhất và là đặc điểm riêng của tế bào thực vật, ảnh minh họa là xanh dương rõ. Tăng độ đục (đang 0,42) hoặc cho màu xanh dương đậm hơn trong `CHAT`.
- **[Nên sửa]** Ô khoét phía trước `thanh_te_bao` – nhìn vào chỉ thấy một tấm phẳng màu be, trống trơn, dễ tưởng là miếng bìa dán. Đó là màng nằm trước tế bào chất. Cho thấy được bên trong (tế bào chất trong hơn, có vài bào quan ở mặt này), hoặc bỏ ô khoét.
- **[Góp ý]** Lại gần, dưới mép trước của nhân có một vệt bầu dục mờ, là phần đáy nhân nhìn xuyên qua tế bào chất.
- **[Góp ý]** File sát trần cả hai mức (97.984/100.000 tam giác, 4,82/5 MB), sửa tiếp thì đừng thêm chi tiết.

**Đã sửa 30/12/2026 (L6-06, Người 2), chờ Huy xem lại hình:** cả hai lỗi Nên sửa. `khong_bao` xanh dương đậm hơn, độ đục từ 0,42 lên 0,62. Sau ô khoét, tế bào chất được khoét lõm vào 0,33 m, bên trong thấy lục lạp, ti thể, lưới nội chất cắt mở quay ra trước; lục lạp này chuyển từ mặt trên xuống nên tổng số vẫn là 7. Màng nhạt bớt (độ đục từ 0,28 xuống 0,2) để nhìn xuyên qua được. Bấm vào ô khoét sẽ hiện `mang_te_bao` vì màng nằm ngoài cùng. `kiem_tra_glb.py` ĐẠT (99.432 tam giác, 4,91 MB); khung đầu trùng khung cuối, lúc tách hẳn các bộ phận không chạm nhau; bấm chọn được đủ 6 thành phần; chạy lại script ra kết quả giống hệt. Góp ý về vệt mờ dưới nhân giữ nguyên.

Đã kiểm tra: `kiem_tra_glb.py` ĐẠT; đủ 6 thành phần, mỗi thành phần một vật thể; thứ tự lớp từ ngoài vào đúng (thành → màng → tế bào chất); `thao_roi` tách theo tầng rồi về đúng chỗ cũ, các lớp không xuyên nhau ngoài chỗ chạm nhẹ đã ghi; phát lượt hai vẫn đúng; nhìn trên, dưới, các phía không thủng; cao nhất khoảng 6 m, nằm trong khung 10 m; console không có lỗi đỏ; `dung_lop6.py` chạy lại ra hình giống hệt (chỉ khác thứ tự tam giác trong file); không dùng model tải về; không có đường dẫn máy cá nhân.
Chưa kiểm tra được: nhìn trên máy chiếu.

### L7-05 – Lớp 7, 30/12/2026
Kết luận: **Đạt**, không có lỗi Chặn.
- **[Nên sửa]** `vung_song_gap_vat` (`blender/lop-7/dung_lop7.py:426`, `khung_tai(c - 0.5)`) – xe rẽ thì vùng sóng quay theo, không còn chạm vật cản, nhưng vẫn giữ màu cam thêm khoảng 1 giây trong lúc quét vào khoảng trống (chạm vật tới khung 39, 131, 217; tắt ở khung 63, 154, 241). Học sinh dễ hiểu nhầm là đường trống mà xe vẫn báo có vật, trái với ý "sóng đổi màu khi gặp vật". Cách sửa: khi vùng quét hết chạm vật thì chuyển lại `vung_song` màu xanh, hoặc tắt sóng ngay lúc đó.
- **[Góp ý]** Sóng xanh chỉ hiện đủ cỡ khoảng 0,3 giây trước khi đổi sang cam, khó kịp thấy. Cho hiện sớm hơn, hoặc để sóng xanh quét suốt đường.
- **[Góp ý]** Hoạt ảnh dài 12,6 giây, hướng dẫn là 3–10 giây. Lí do hợp lí (tránh đủ 3 chỗ), giữ được nếu cả hai đồng ý.

Đã kiểm tra: `kiem_tra_glb.py` ĐẠT (27.238 tam giác, 1,51 MB); đủ vật thể và hoạt ảnh `chay_ne_vat_can` đúng tên; cảnh nằm trong khung 10 m; xe giảm tốc khi gặp vật (từ khoảng 3,1 xuống 1,5 m/giây), tránh cả 3 chỗ, không chạm vật cản nào (gần nhất 28 cm), về qua đích rồi dừng; tâm bánh đúng chỗ, bánh trước bẻ lái, góc quay khớp quãng đường; vệt đường dài dần theo xe; phát lượt hai vẫn đúng từ đầu; nhìn các phía và từ trên không thủng; console chỉ báo thiếu favicon; `dung_lop7.py` chạy lại ra kết quả giống hệt; không có đường dẫn máy cá nhân; có ghi nguồn và hiện tên tác giả xe; không có chữ, linh kiện hay mạch điện.
Chưa kiểm tra được: nhìn trên máy chiếu.

### L8-05 – Lớp 8, 30/12/2026
Kết luận: **Đạt**, không có lỗi Chặn.
- **[Nên sửa]** `vach_do` (`blender/lop-8/dung_lop8.py`, hàm `vach_do`) – đầu phải của thước thò ra ngoài mép bãi khoảng 20 cm, lơ lửng, thấy ngay ở góc nhìn mặc định. Thước kéo tới x = 5,16 m, bãi ở chỗ đó chỉ tới khoảng 4,9 m. Thu ngắn mỗi ô hoặc nới góc bãi, miễn là vạch đỏ thứ 20 vẫn thẳng hàng với bia.
- **[Góp ý]** Tay đòn khựng lại khoảng 0,3 giây sau khi nhả đạn (khung 94 đến 104, còn hơi lùi) rồi mới quay tiếp. Do hàm `sau_khi_nem` trong `mo_phong.py` đặt lực cản 60 ngay khi rời dây; giảm số này hoặc cho tăng dần thì tay đòn vung tiếp mượt hơn.
- **[Góp ý]** Sau khi nhả đạn, `day_nem` vẫn thẳng đơ và chìa ngang như que, tới gần cuối mới rũ xuống. Cho rũ nhanh hơn, hoặc thêm shape key để dây chùng.
- **[Góp ý]** Lúc văng, viên đạn ra tới x = -5,38 m, quá khung 10 × 10 m khoảng 0,4 m trong chốc lát. Không ảnh hưởng khi xem.
- **Lưu ý khi làm web chính thức:** vạch 0 của thước nằm ngay trước khung máy, không phải ở trục quay hay chỗ nhả đạn. Tầm bắn hiện trên web phải tính từ vạch 0 này.

**Đã sửa 30/12/2026 (L8-06, Người 2), chờ Huy xem lại:** lỗi Nên sửa. Thước còn 22 vạch thay vì 25, cả thước nằm gọn trên lối cát (đầu phải x = 4,43 m). Khoảng cách vạch và vạch 0 giữ nguyên, vạch đỏ thứ 20 vẫn thẳng hàng với bia. Ba Góp ý (tay đòn khựng, dây ném thẳng đơ, đạn ra ngoài khung trong chốc lát) giữ nguyên.

**Xem lại 30/12/2026 (Huy, Claude chạy hộ): Đạt, hết lỗi Nên sửa.** Thước nằm gọn trên lối cát ở mọi góc nhìn (x từ -0,63 tới 4,43 m), vạch đỏ thứ 20 vẫn thẳng hàng với bia. `kiem_tra_glb.py` ĐẠT (23.331 tam giác, 1,01 MB); hoạt ảnh `ban` như cũ, đạn trúng bia ở khung 157; `dung_lop8.py` chạy lại ra file GLB giống hệt từng byte; console không có lỗi đỏ. Ba Góp ý chưa sửa, không ảnh hưởng việc chốt. Lưu ý khi làm web chính thức: thước chỉ còn tới vạch 22, bắn xa hơn thì không có vạch để đọc.

Đã kiểm tra: `kiem_tra_glb.py` ĐẠT; đủ 8 vật thể, đối chiếu ảnh minh họa; trục quay nằm giữa tay đòn, tâm quay của tay đòn, thùng và dây đều đúng chỗ; đối trọng rơi thì đầu dài vung lên, đạn bay theo đường cong, trúng tâm bia ở khung 157, bật ra rồi lăn dừng; thùng không chạm khung, đạn không xuyên tay đòn hay bia; phát lượt hai vẫn đúng; nhìn trên, dưới, trước, sau không thủng; console không có lỗi đỏ; `dung_lop8.py` chạy lại ra file GLB giống hệt từng byte; đích là bia, không có hình người hay con vật; không có linh kiện, không có đường dẫn máy cá nhân.
Chưa kiểm tra được: nhìn trên máy chiếu; so màu trực tiếp với Blender.

### L9-05 – Lớp 9, 30/12/2026
Kết luận: **Đạt**, không có lỗi Chặn.
- **[Nên sửa]** `be_nuoc` (`blender/lop-9/dung_lop9.py:452`) – cột xanh trên thước đo trước bể luôn đầy tới vạch trên cùng, trong khi `nuoc_trong_be` vơi còn khoảng một nửa. Thước báo sai mực nước, mà theo dõi mực nước là ý chính của bài. Cách sửa: bỏ cột xanh, để thước trống cho thấy nước phía sau; hoặc tách cột thành vật riêng (ví dụ `cot_muc_nuoc`) và thu ngắn cùng lúc với nước, nhớ thêm tên vào `danh_sach_vat_the.json`.
- **[Góp ý]** Nhìn gần, phần vai bể trong tới mức nắp xanh trông như lơ lửng. Tăng nhẹ độ đục của `nhua_xanh` là đủ.
- **[Góp ý]** Rau rũ vẫn xanh tươi, riêng bắp cải lúc khô chỉ hơi xòe lá nên khó nhận ra là đang thiếu nước. Cho bắp cải rũ nhiều hơn ở vòng lá ngoài.

Đã kiểm tra: `kiem_tra_glb.py` ĐẠT (99.876 tam giác, 4,87 MB, sát trần cả hai mức); đủ vật thể và hoạt ảnh `tuoi_nuoc` (9,25 giây) đúng tên; cảnh nằm trong khung 10 m; tia nước hiện, đất sẫm dần từ gần vòi ra xa, nước trong bể vơi, rau vươn lên, tia nước tắt; phát lượt hai vẫn đúng từ đầu; nhìn các phía và từ trên không thủng (`bau_troi` nhìn từ sau thì trong suốt, đúng chủ ý); console chỉ báo thiếu favicon; `dung_lop9.py` chạy lại ra kết quả giống hệt; không có đường dẫn máy cá nhân; không dùng model tải về; máy bơm, hộp điều khiển là khối kín, không có dây hay mạch điện.
Chưa kiểm tra được: nhìn trên máy chiếu; `dau_do_do_am` không có trong đặc tả, cần người phụ trách nội dung duyệt.
