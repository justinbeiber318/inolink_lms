# Đặc tả 9 bài

Yêu cầu cần đạt rút từ Khung chương trình Tiểu học và THCS (Ver3). Tên vật thể đầy đủ nằm trong `tools/danh_sach_vat_the.json`.
> **Đang làm: chỉ mô hình.** Lấy mục **Cảnh** và **Hoạt ảnh** để dựng trong Blender.
> Mục Thao tác, Hệ quả, Nhiệm vụ, Kết luận **để dành cho bản web làm lại sau**; đọc để hiểu mô hình cần làm được gì.

Phần ghi **(mô phỏng)** dùng quy tắc đơn giản để minh họa; trên màn hình phải có dòng "Mô phỏng minh họa".

## Cần chốt (CB-05)
Đã đối chiếu đặc tả với 9 file GLB ngày 30/12/2026: **không thiếu vật thể hay hoạt ảnh nào**. Còn các điểm dưới đây chưa khớp. Đồng ý với đề xuất thì ghi "đồng ý" vào cột Chốt, không thì ghi cách khác. Chốt hết thì sửa vào đặc tả hoặc Rules rồi xóa mục này.

**Hai người cùng chốt**
| # | Bài | Chưa khớp | Đề xuất | Chốt |
|---|---|---|---|---|
| 1 | 1, 2, 3, 7 | Hoạt ảnh dài hơn mức 3–10 giây: `qua_duong` 10,7; `cuu_hoa_chay` 11,8; `quay_quanh` 20; `chay_ne_vat_can` 12,6 | Giữ nguyên cả bốn, cắt ngắn thì mất diễn biến hoặc lặp bị giật | Người 2 đồng ý (31/12/2026), chờ Huy |
| 2 | 1 | Đèn cho xe quay về phía người xem, người lái trong cảnh không nhìn thấy | Giữ nguyên để học sinh thấy đèn đổi màu | Người 2 đồng ý (31/12/2026), chờ Huy |
| 3 | 4 | Có thêm bàn, giá đỡ, bếp đun, bạn nhỏ, chưa ghi trong Cảnh | Ghi thêm vào Cảnh. Bếp đun nhắc ý "phải đun sôi mới uống được" | Người 2 đồng ý (31/12/2026), chờ Huy |
| 4 | 5 | Thao tác có "chọn số cánh sao" nhưng mô hình chỉ có sao 12 cánh | Giữ 12 cánh cho giai đoạn này. Khi làm web chính thức mới dựng thêm sao khác hoặc bỏ thao tác này | Người 2 đồng ý (31/12/2026), chờ Huy |
| 5 | 1, 2, 4 | 27 vật phụ (cây, vỉa hè, cổng trường, người…) có trong GLB nhưng không có trong `danh_sach_vat_the.json` | Chỉ thêm `bep_dun` vào danh sách. Các vật khác coi là trang trí, web không được dựa vào tên của chúng | Người 2 đồng ý (31/12/2026), chờ Huy |
| 6 | 3, 5, 6, 9 | Vật liệu ngoài Rules mục 2.6: bản đồ pháp tuyến (lớp 3, 5, 6), Transmission (lớp 6), Specular (lớp 9). Web thô đều hiện đúng | Thêm ba loại này vào Rules mục 2.6, web chính thức phải hỗ trợ | Người 2 đồng ý (31/12/2026), chờ Huy |

**Người phụ trách nội dung duyệt** (không có trong đặc tả)
| # | Bài | Nội dung cần duyệt | Đề xuất | Chốt |
|---|---|---|---|---|
| 7 | 3 | Vành đai tiểu hành tinh; lời và số liệu hành tinh trong `web-tho/models/lop3_thong_tin.json` | Giữ | |
| 8 | 5 | Thẻ "Ý nghĩa trống đồng" trong `web-tho/models/lop5_gioi_thieu.json`; ba vành hoa văn: chim lạc, răng cưa, vòng tròn nối nhau | Giữ | |
| 9 | 6 | Lưới nội chất, bộ máy Golgi, ti thể, ribôxôm trong tế bào chất. Bài chỉ dạy 6 thành phần, bấm vào chúng chỉ hiện tên tế bào chất | Giữ làm chi tiết nền, không đưa vào nhiệm vụ gắn tên | |
| 10 | 9 | `dau_do_do_am` (đầu đo độ ẩm đất), dựng thành khối kín, không dây | Giữ, vì kết luận của bài có nói "hệ thống đo độ ẩm" | |

## Lớp 1 – Con đường đến trường an toàn (bài mẫu)
- **Cần đạt:** nói được ý nghĩa đèn tín hiệu; nhận ra biển báo cho người đi bộ; biết qua đường an toàn.
- **Cảnh:** đoạn đường, vạch qua đường, cột đèn 3 màu cho xe, đèn đi bộ hình người đỏ và xanh, một ô tô, bạn nhỏ, trường học, một biển báo.
- **Hoạt ảnh:** `qua_duong`: đèn xe chuyển xanh → vàng → đỏ, ô tô dừng, đèn đi bộ đổi từ đỏ sang xanh, bạn nhỏ nhìn hai bên rồi đi qua vạch tới trường.
- **Thao tác:** bấm đổi đèn; bấm "Qua đường".
- **Hệ quả:** đèn xe **đỏ** → ô tô dừng, bạn nhỏ qua đường. Đèn xanh hoặc vàng → bạn nhỏ đứng yên trên vỉa hè và nhắc "Chờ xe dừng hẳn nhé". Không diễn cảnh tai nạn.
- **Nhiệm vụ:** đưa bạn nhỏ tới trường an toàn.
- **Kết luận:** Đèn xe màu đỏ, xe đã dừng, em quan sát hai bên rồi đi trên vạch qua đường.

## Lớp 2 – Xe cứu hỏa và xe cứu thương
- **Cần đạt:** gọi tên xe gắn với nghề; đếm số bánh; lắp xe đủ bộ phận.
- **Cảnh:** hai xe ở dạng khối lớn; bệnh viện, ngôi nhà có khói.
- **Hoạt ảnh:** `ghep_cuu_hoa`, `ghep_cuu_thuong`: các khối bay vào ghép thành xe. `nang_thang`: thang nâng lên. `cuu_hoa_chay`, `cuu_thuong_chay`: xe chạy tới đúng nơi, bánh quay. Xe cứu hỏa tới nơi thì nâng thang, phun nước dập lửa, hết lửa thì khói tan.
- **Thao tác:** chọn xe; chạm từng khối để ghép; kéo thanh nâng thang.
- **Hệ quả:** ghép đủ thì xe chạy được; tới đúng nơi thì hoàn thành, sai nơi thì gợi ý lại.
- **Nhiệm vụ:** ghép và đưa một xe tới đúng nơi làm việc.
- **Kết luận:** Lính cứu hỏa dùng xe cứu hỏa để chữa cháy, cứu người. Nhân viên y tế dùng xe cứu thương để đưa người bệnh đi cấp cứu.
- **Giới hạn:** chỉ khối lớn, chưa theo chi tiết bộ lắp ráp thật.

## Lớp 3 – Hệ Mặt Trời bao la
- **Cần đạt:** chỉ vị trí Mặt Trời, Trái Đất; chiều chuyển động; giải thích ngày và đêm; xếp hành tinh từ gần đến xa.
- **Cảnh:** Mặt Trời phát sáng, 8 hành tinh, Mặt Trăng, quỹ đạo.
- **Hoạt ảnh:** `tu_quay`: Trái Đất tự quay một vòng. `quay_quanh`: các hành tinh và Mặt Trăng chạy theo quỹ đạo.
- **Thao tác:** kéo thanh quay Trái Đất; nút chạy hoặc dừng; xếp thứ tự hành tinh.
- **Hệ quả:** nửa hướng về Mặt Trời sáng, nửa kia tối; điểm đánh dấu đi từ ngày sang đêm.
- **Đúng khoa học:** nhìn từ phía cực Bắc, Trái Đất tự quay, quay quanh Mặt Trời và Mặt Trăng quay quanh Trái Đất đều **ngược chiều kim đồng hồ**. Thứ tự: Sao Thủy → Sao Kim → Trái Đất → Sao Hỏa → Sao Mộc → Sao Thổ → Sao Thiên Vương → Sao Hải Vương.
- **Nhiệm vụ:** xếp đúng 8 hành tinh, rồi quay cho điểm đánh dấu vào ban đêm.
- **Kết luận:** Trái Đất tự quay nên các nơi lần lượt có ngày và đêm.
- **Ghi chú trên màn hình:** "Kích thước và khoảng cách không theo tỉ lệ thật".

## Lớp 4 – Bình lọc nước cho bể cá
- **Cần đạt:** giải thích tác dụng từng lớp vật liệu; biết nước lọc xong vẫn cần đun sôi mới uống được.
- **Cảnh:** chai nhựa cắt úp ngược, cốc hứng, cốc nước đục, 4 lớp: sỏi, cát, than hoạt tính, bông.
- **Hoạt ảnh:** `do_nuoc`: cốc nước đục nghiêng, dòng nước qua các lớp, nước trong hơn dâng dần ở cốc hứng.
- **Thao tác:** thêm, bớt, đổi thứ tự lớp; bấm "Đổ nước".
- **Hệ quả (mô phỏng):** nước chảy qua từng lớp và đổi độ trong. Mỗi lớp có mặt làm nước trong hơn; thiếu bông thì hạt than, cát lọt xuống cốc.
- **Thứ tự gợi ý từ trên xuống:** sỏi → cát → than hoạt tính → bông ở cổ chai.
- **Nhiệm vụ:** làm nước đạt mức "trong hơn".
- **Kết luận:** Sỏi giữ rác lớn, cát giữ cặn nhỏ, than hoạt tính hấp phụ màu và mùi, bông chặn hạt mịn. Nước lọc xong phải đun sôi mới uống được.

## Lớp 5 – Trống đồng Đông Sơn thu nhỏ
- **Cần đạt:** mô tả hình dáng, hoa văn, ý nghĩa của trống; nhận biết hình trụ, tâm, bán kính, đường kính, vành đồng tâm.
- **Cảnh:** trống có mặt, thân, chân, quai; ngôi sao ở tâm; các vành hoa văn tách rời.
- **Hoạt ảnh:** `tach_vanh`: ngôi sao và các vành nhấc lên theo trục giữa rồi về chỗ, cho thấy chúng cùng tâm.
- **Thao tác:** kéo bán kính mặt trống; chọn số cánh sao; bật tắt từng vành; bấm bộ phận để xem tên.
- **Hệ quả:** trống đổi kích thước, hiện bán kính và đường kính; các vành luôn cùng tâm.
- **Nhiệm vụ:** chỉnh trống đạt đường kính cho trước và đặt đủ các vành.
- **Kết luận:** Đường kính gấp đôi bán kính. Trống đồng Đông Sơn là hiện vật tiêu biểu thời Văn Lang – Âu Lạc.
- **Lưu ý:** hoa văn vẽ đơn giản hóa; không ghi là bản sao của một chiếc trống cụ thể.

## Lớp 6 – Mô hình tế bào thực vật
- **Cần đạt:** nhận biết 6 thành phần và chức năng; phân biệt với tế bào động vật.
- **Cảnh:** tế bào cắt mở, mỗi thành phần là một vật thể riêng.
- **Hoạt ảnh:** `thao_roi`: các thành phần tách ra rồi về chỗ.
- **Thao tác:** thanh tháo rời; bấm thành phần; nút "So với tế bào động vật".
- **Hệ quả:** thành phần nổi lên kèm tên và chức năng. Khi so sánh, thành tế bào, lục lạp và không bào lớn mờ đi.
- **Chức năng:** thành tế bào – bảo vệ, giữ hình dạng; màng tế bào – kiểm soát các chất ra vào; tế bào chất – nơi diễn ra các hoạt động sống; nhân – điều khiển hoạt động của tế bào; lục lạp – quang hợp; không bào – chứa nước và các chất hòa tan.
- **Nhiệm vụ:** gắn đúng 6 tên.
- **Kết luận:** Tế bào thực vật có thành tế bào, lục lạp và không bào lớn; tế bào động vật thì không có.

## Lớp 7 – Xe tự lái tránh vật cản
- **Cần đạt:** nêu vai trò của cảm biến với an toàn giao thông; hiểu ý tưởng phát hiện rồi tránh.
- **Cảnh:** sân chạy, vạch xuất phát, đích, 3–5 vật cản kéo được, xe là **một khối hoàn chỉnh** có 4 bánh quay.
- **Hoạt ảnh:** `chay_ne_vat_can`: xe chạy, vùng sóng hiện ra khi gặp vật, xe giảm tốc, rẽ tránh, đi tiếp về đích; bánh quay suốt đường.
- **Thao tác:** kéo vật cản; chỉnh "khoảng cách phát hiện"; bấm "Chạy" và "Làm lại".
- **Hệ quả (mô phỏng):** vùng sóng quét phía trước đổi màu khi gặp vật; xe giảm tốc, rẽ sang bên trống, đi tiếp về đích và để lại vệt đường. Khoảng cách phát hiện quá ngắn thì xe dừng sát vật cản và báo "Phát hiện quá muộn".
- **Nhiệm vụ:** đặt ít nhất 3 vật cản mà xe vẫn về đích.
- **Kết luận:** Xe phát sóng siêu âm, nhận sóng dội lại để biết có vật phía trước, rồi đổi hướng. Phát hiện càng sớm càng kịp tránh.
- **Giới hạn:** không có bo mạch, dây, cảm biến rời, bám line hay phần lập trình.

## Lớp 8 – Chế tạo cần cẩu đá Trebuchet
- **Cần đạt:** xác định điểm tựa nằm giữa; giải thích tác dụng của đối trọng; mô tả thế năng chuyển thành động năng.
- **Cảnh:** khung, tay đòn quay quanh trục, hộp đối trọng, dây, viên đạn xốp, mục tiêu, vạch đo.
- **Hoạt ảnh:** `ban`: đối trọng rơi, tay đòn quay quanh trục, đạn bay theo đường cong tới bia.
- **Thao tác:** kéo khối lượng đối trọng; kéo vị trí trục; bấm "Bắn".
- **Hệ quả (mô phỏng):** đạn bay theo đường cong, hiện tầm bắn, lưu 5 lần gần nhất. Cùng tay đòn, đối trọng nặng hơn thì bắn xa hơn. Tỉ lệ tay đòn có một khoảng tốt nhất, không phải càng dài càng xa.
- **Nhiệm vụ:** bắn trúng mục tiêu.
- **Kết luận:** Trebuchet là đòn bẩy có điểm tựa nằm giữa. Đối trọng rơi, thế năng chuyển thành động năng của viên đạn.
- **An toàn:** đích là bia, không dùng hình người hoặc con vật.

## Lớp 9 – Vườn rau IoT
- **Cần đạt:** nêu vai trò của nước với cây; mô tả hệ thống tưới tự động; đặt ngưỡng hợp lí để tiết kiệm nước.
- **Cảnh:** luống rau, đất đổi màu theo độ ẩm, vòi tưới, bể nước, bảng số liệu, Mặt Trời.
- **Hoạt ảnh:** `tuoi_nuoc`: tia nước hiện, nước trong bể vơi, rau đang rũ vươn lên, tia nước tắt.
- **Thao tác:** kéo độ ẩm đất; đặt ngưỡng bật và ngưỡng tắt; nút "Trời nắng" làm đất khô nhanh.
- **Hệ quả (mô phỏng):** dưới ngưỡng bật thì tưới, đất sẫm dần, tới ngưỡng tắt thì dừng; bể vơi theo lượng tưới. Đất khô lâu thì rau rũ, đặt ngưỡng quá cao thì báo tốn nước.
- **Nhiệm vụ:** giữ rau tươi qua một ngày nắng mà bể chưa cạn.
- **Kết luận:** Hệ thống đo độ ẩm, so với ngưỡng rồi tự bật hoặc tắt nước, nên cây đủ nước mà không lãng phí.
- **Giới hạn:** máy bơm, bo mạch chỉ là khối kín.
