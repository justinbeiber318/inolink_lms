# Chuyển động làm sau

Những chỗ trong cảnh nên tự chuyển động cho sinh động (khói bay, lửa cháy, cờ bay…) nhưng **chưa làm ở giai đoạn này**. Hoạt ảnh chính theo đặc tả vẫn làm như thường.

**Cách ghi:** dựng xong bài nào thì thêm ngay các chỗ của bài đó vào bảng. Lúc này chỉ dựng dáng tĩnh cho đẹp. Khi làm phải theo Rules (chỉ di chuyển, xoay, phóng to thu nhỏ, shape key) và thêm tên hoạt ảnh mới vào `tools/danh_sach_vat_the.json`.

| Bài | Chỗ cần chuyển động | Vật thể | Chuyển động mong muốn | Lưu ý khi làm | Xong |
|---|---|---|---|---|---|
| Lớp 1 | Lá cờ trên trường | `truong_hoc` | Bay nhẹ, lặp liên tục | Cờ đang gộp trong `truong_hoc`, phải tách ra | |
| Lớp 2 | Cột khói trên mái | `khoi_nha_chay` | Cuộn và bay lên, to dần, nhạt dần rồi tan | Khói đã tách khỏi lửa. Trong `cuu_hoa_chay` khói đã có di chuyển và scale, chuyển động mới phải ghép chung | |
| Lớp 2 | Lửa ở hai cửa sổ và trên mái | `lua_cua_so`, `lua_cua_tron`, `lua_mai` | Lưỡi lửa lay, cao thấp liên tục | Như trên | |
| Lớp 2 | Đèn ưu tiên của hai xe | `cuu_hoa_cabin`, `cuu_thuong_den` | Đỏ, xanh nháy luân phiên khi xe chạy | Không đổi màu vật liệu được, phải tách đèn thành vật riêng rồi thu nhỏ, phóng to | |
| Lớp 4 | Hơi nước trên nồi | chưa có | Bay lên từ nắp, mờ dần, lặp liên tục | Phải dựng thêm vật thể hơi nước, làm giống khói lớp 2 | |
| Lớp 4 | Nước sôi trong nồi | `bep_dun` | Sủi bọt, nắp rung nhẹ | Nắp đang gộp trong `bep_dun`, phải tách ra | |
| Lớp 4 | Mặt nước trong cốc hứng | `nuoc_trong_coc` | Gợn sóng tròn lan ra chỗ dòng nước rơi | Đã có hoạt ảnh nước dâng, phải ghép chung | |
| Lớp 7 | Vùng sóng siêu âm | `vung_song`, `vung_song_gap_vat` | Các vòng sóng lan từ mũi xe ra ngoài, lặp liên tục | Vòng sóng đang nằm trong ảnh vật liệu, phải tách thành từng vòng riêng rồi phóng to dần | |
| Lớp 7 | Đèn vàng trên rào chắn | `vat_can_1`, `vat_can_4` | Nháy luân phiên | Đèn đang gộp trong rào, phải tách ra | |
| Lớp 7 | Băng đích | `vach_dich` | Bay nhẹ | Băng đang gộp với cổng đích và là tấm cứng, phải tách ra và chia nhỏ lưới | |
| Lớp 9 | Mặt Trời | `mat_troi` | Vòng tia nắng xoay chậm, lặp liên tục | Mặt Trời có mặt cười nên phải tách vòng tia thành vật riêng rồi mới xoay | |
| Lớp 9 | Lá rau, hoa hướng dương, tán cây | `cay_rau`, `bon_hoa`, `cay_1`, `cay_2` | Đung đưa nhẹ theo gió | Rau đã có shape key rũ, vươn nên phải ghép chung. Hoa đang gộp trong `bon_hoa`, phải tách ra. File sát trần 5 MB nên hạn chế thêm shape key | |
| Lớp 9 | Mặt nước trong bể | `nuoc_trong_be` | Gợn sóng nhẹ khi đang tưới | Vật này đã có hoạt ảnh scale, đừng thêm shape key chung vì lên web sẽ mất; tách mặt nước thành vật riêng | |
| Lớp 9 | Máy bơm | `may_bom` | Rung nhẹ khi đang tưới | Gốc đã ở chân máy, dùng di chuyển hoặc scale rất nhỏ | |
| Lớp 8 | Tán cây, bụi cây, khóm cỏ | `san_ban` | Đung đưa nhẹ theo gió | Đang gộp trong `san_ban`, phải tách ra | |
