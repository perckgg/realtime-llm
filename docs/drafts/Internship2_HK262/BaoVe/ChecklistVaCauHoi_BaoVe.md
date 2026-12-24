# Checklist trình bày và bộ câu hỏi dự đoán: Bảo vệ Thực tập 2

Đi kèm: [KichBan_BaoVe_10phut.md](KichBan_BaoVe_10phut.md) · [Slide_internship2.pdf](Slide_internship2.pdf)

Cách dùng:

- **Phần A** dùng khi tập nói. Mỗi slide có các ý bắt buộc phải nói (☐), các con số phải thuộc, và chỗ trên slide dễ gây thắc mắc (⚠).
- **Phần B** là bộ câu hỏi hội đồng dễ hỏi, xếp theo slide. ★★★ là rất dễ bị hỏi, ★★ là có thể bị hỏi, ★ là chỉ gặp nếu hội đồng soi kỹ. Mỗi câu trả lời dài 15–30 giây, kèm số slide cần mở (từ slide 34 trở đi là phụ lục).
- **Phần C** liệt kê những chỗ script và slide đang lệch nhau hoặc dễ bị bắt lỗi. Nên sửa trước buổi bảo vệ.
- **Phần D** là checklist cho phần demo: chuẩn bị trước, các ý phải nói và chỉ ở từng bước, và các câu hội đồng dễ hỏi khi xem demo.

---

## Phần A. Checklist theo slide

### Slide 1 · Mở đầu (0:15)

- ☐ Chào hội đồng, nêu tên và tên đề tài.

### Slide 2 · Bối cảnh (0:55)

- ☐ Kể tình huống: payment nghẽn mạng là **lỗi gốc**; frontend và checkout báo đỏ là **hệ quả**; cart và currency báo đỏ chỉ do tải tăng, tức là **báo giả**.
- ☐ Nêu hai câu hỏi của kỹ sư trực: *cảnh báo nào thật?* (CTAV trả lời) và *lỗi bắt đầu từ đâu?* (tác tử RCA trả lời).
- ☐ Nói rõ đây là **tình huống minh họa**. Nezha có kiến trúc OnlineBoutique tương tự, nhưng không có "đêm sale" thật.
- ⚠ Hội đồng có thể hiểu nhầm là dữ liệu lấy từ sự cố thật. Câu nói về tình huống minh họa là bắt buộc.

### Slide 3 · Thách thức và luồng tổng thể (1:25)

- ☐ Nêu ba khó khăn: quá nhiều báo giả, gọi LLM cho mọi cửa sổ thì tốn và chậm, khó tìm service gốc.
- ☐ Nêu con số: riêng bộ phát hiện đã sinh **3.435 báo giả** trên tập test.
- ☐ Chỉ hình bên phải theo thứ tự: bộ phát hiện → CTAV → tác tử RCA → dashboard. Chưa giải thích sâu, slide 9 sẽ nói.
- ⚠ 3.435 chỉ đếm trên 11.985 cửa sổ có log, trace, còn 13.699 là toàn bộ cửa sổ nghi vấn. Đừng trộn hai số này (B-9.1).

### Slide 4 · Động cơ (2:15)

- ☐ Nêu bài báo ICAETM 2026: truy xuất theo đồ thị bắt được lỗi lan truyền mà BM25 bỏ sót.
- ☐ Nêu cái giá: **7 → 137 báo giả**, đo trên tập khảo sát nhỏ của bài báo (~500 cửa sổ), không phải tập test của đề tài.
- ☐ Nêu câu hỏi chuyển tiếp: *vì sao LLM xác nhận nhầm, và sửa thế nào mà vẫn giữ recall.*
- ☐ Nói câu gài: *bài báo đoán là do nhiễu từ service lân cận, nhưng chưa kiểm chứng.* Slide 18 sẽ lật lại câu này.
- ⚠ Chữ trên slide vẫn ghi "mở rộng ngữ cảnh sang service lân cận". Hội đồng vẫn có thể hỏi chỗ này (xem B-4.1).

### Slide 5 · Mục tiêu, ý nghĩa, phạm vi (3:00)

- ☐ Nêu mục tiêu bằng một câu: thẩm định có hiệu chỉnh, rồi chẩn đoán, trên nền tảng tái lập được.
- ☐ Nêu phạm vi: Nezha (2 hệ thống, 5 loại lỗi), **chạy phát lại offline**, gemini-2.5-flash với temperature 0, **không fine-tune**.
- ☐ Nêu thước đo: Precision, Recall, F1, **FPR**, định vị service gốc, chi phí.
- ⚠ Ý nghĩa khoa học có ghi "báo cả kết quả âm". Câu này giúp chuẩn bị tinh thần hội đồng cho slide 19, 23.

### Slide 6 · Công trình liên quan (3:40)

- ☐ Mỗi hướng nghiên cứu chỉ cần nói **một hạn chế** liên quan trực tiếp tới bài toán, không đọc hết bảng.
- ☐ Nhấn ý: các hệ LLM cho RCA **giả định sự cố đã được xác nhận**. Đề tài làm bước trước đó là thẩm định.
- ⚠ Bảng có 7 hướng và rất nhiều trích dẫn. Hội đồng có thể chỉ vào một công trình bất kỳ (RCAgent, CIRCA, BARO, FrugalGPT) và hỏi "khác gì?" (xem B-6.x).

### Slide 7 · Khoảng trống (4:15)

- ☐ Nói đủ 4 khoảng trống, mỗi cái kèm một mũi tên giải pháp.
- ☐ Chốt câu định vị: **truy xuất rộng, quyết định chặt**. CTAV đứng giữa bộ phát hiện và RCA.

### Slide 8 · Bài toán (4:50)

- ☐ Nêu đầu vào, đầu ra, ràng buộc. Nhấn ba chữ: **ít báo giả, giữ recall, ngân sách lượt gọi**.
- ☐ Nói: **5 câu hỏi nghiên cứu, 6 giả thuyết** (câu 4 tách thành hai giả thuyết).
- ☐ Nêu ba chữ khóa của kỷ luật đánh giá: **khóa trước khi mở test, chạy test một lần, có bootstrap và McNemar**.
- ⚠ Slide ghi "khóa trong kho mã". Nếu được hỏi bằng chứng là gì, trả lời bằng commit `be2b985`.

### Slide 9 · Giải pháp 4 khâu (5:05)

- ☐ Nêu 4 khâu: Isolation Forest → CTAV → RCA → Platform.
- ☐ Nêu ý bộ lọc rẻ: chỉ cửa sổ nghi vấn mới gọi LLM. Trên test có **13.699 lượt gọi trên 46.849 cửa sổ** (29,2%).
- ⚠ Con số 46.849 là toàn bộ cửa sổ, còn bảng kết quả lại chấm trên **11.985** cửa sổ. Dễ bị hỏi vì sao hai con số khác nhau (xem B-9.1).

### Slide 10 · CTAV (5:40)

- ☐ Bước 1: truy xuất 2 bước gọi, trong ±8 phút, giữ top 6 bằng chứng.
- ☐ Bước 2: trích dẫn hợp lệ và độ tin cậy ≥ 0,80.
- ☐ Bước 3 là quan trọng nhất: **neo bằng chứng**, tức trace được trích phải chậm hơn p90 của mức nền học từ dev.
- ☐ Nói rõ 2 thành phần đã bị loại có bằng chứng.
- ⚠ Trên test, **ngưỡng 0,80 không hạ cửa sổ nào**. Phần lọc thật sự đến từ luật trích dẫn (hạ 87 cửa sổ) và neo bằng chứng. Nếu hội đồng hỏi về ngưỡng 0,80 thì phải biết điều này (B-10.2).
- ⚠ Chữ "Calibrated" trong tên CTAV dễ bị hiểu là hiệu chuẩn xác suất (ECE). Xem B-10.1.

### Slide 11 · Truy xuất đồ thị (6:10)

- ☐ Nói đây là phần **truy xuất rộng**: lan ra 2 bước gọi, lấy log, trace trong ±8 phút.
- ☐ Nêu ba tiêu chí chấm điểm: gần trên đồ thị (0,40), khớp từ khóa (0,35), gần thời điểm cảnh báo (0,25). Giữ 6 bằng chứng tốt nhất.
- ☐ Nói rõ cách này **kế thừa từ bài báo ICAETM**. Phần mới của đề tài nằm ở bước quyết định.
- ⚠ Slide ghi giữ 96 lỗi thật so với 34 của BM25. Đừng giải thích là "nhờ service lân cận": chỉ **0,38%** bằng chứng đến từ đó (B-4.1).
- ⚠ Dễ bị hỏi vì sao chọn 2 bước, ±8 phút, 6 bằng chứng và các trọng số (B-10.3, B-10.4).

### Slide 12 · Luồng quyết định của CTAV (6:30)

- ☐ Nói đây là phần **quyết định chặt**, gồm ba cửa theo thứ tự: trích dẫn hợp lệ → độ tin cậy từ 0,80 → bằng chứng thật sự bất thường.
- ☐ Nói: chạy trên phán quyết đã lưu, **không gọi lại LLM**, nên thử biến thể tốn 0 USD.
- ⚠ Cửa thứ ba nhận trace vượt mức nền **hoặc log ERROR/WARN**. Lời nói chỉ nhắc "bất thường", nên phải nhớ vế log (B-10.5).
- ⚠ Service thiếu mức nền (dưới 30 span sạch trên dev) thì không qua được cửa ba bằng trace. Đây là một trong ba nguyên nhân nêu ở slide 24.

### Slide 13 · Tác tử RCA (6:45)

- ☐ Nêu 3 bước: gom cảnh báo (T_group = 180 s), lan truyền ngược 1 bước bằng bỏ phiếu, báo cáo JSON.
- ☐ Nêu 38/38 JSON hợp lệ. Đây là chỉ số **kỹ thuật**, không phải độ đúng của chẩn đoán.
- ⚠ Hình ghi "fixed root_cause_service": **LLM không chọn service gốc**, chỉ viết báo cáo. Vì vậy gọi là "tác tử" có thể bị chất vấn (B-13.1).

### Slide 14 · Platform điều hành (7:05)

- ☐ Nêu 7 màn hình, đi theo việc của kỹ sư trực: nhìn toàn cảnh → lọc cảnh báo → xem lý do giữ hay hạ → tìm service gốc.
- ☐ Nói: chạy từ cache, tái lập được. Báo trước là sẽ có demo sau phần trình bày.
- ⚠ Slide ghi "phát lại 13.699 cửa sổ nghi vấn". Đây là **phát lại**, chưa phải luồng trực tuyến (D-3).

### Slide 15 · Chi tiết cảnh báo và sự cố (7:20)

- ☐ Bên trái: vì sao một báo giả bị hạ. Bên phải: service gốc và đường lan truyền.
- ☐ Nói nhanh, vì phần demo sẽ mở lại đúng hai màn hình này.
- ⚠ Ảnh bên phải lấy từ **luồng độ nhạy, ngoài đăng ký**, vì luồng chính thức không có sự cố nhiều service. Slide không ghi điều này, nên nói miệng nếu bị hỏi.

### Slide 16 · Bộ dữ liệu Nezha (7:50)

- ☐ Nêu quy mô: 2 hệ microservice, 56 service, **101 lần tiêm lỗi**, 95.660 cửa sổ dài 60 giây.
- ☐ Nêu hai điều cần lưu ý: lỗi rất hiếm (~1:135), và log, trace có ở 100% cửa sổ lỗi nhưng chỉ ~25% cửa sổ bình thường.
- ☐ Nối sang slide 17: chính điều thứ hai quyết định cách chấm.
- ⚠ Nếu hỏi vì sao chọn Nezha: công khai, đủ metric, log, trace, và có nhãn service gốc.
- ⚠ Cửa sổ tính theo **từng pod** (103 pod), không theo service (B-17.1).

### Slide 17 · Giao thức (8:20)

- ☐ Chia split theo **lần tiêm lỗi**, giữ khối 7 cửa sổ, có vùng đệm 600 s.
- ☐ Giải thích lý do chỉ chấm trên cửa sổ có telemetry: Nezha chỉ lưu log và trace quanh lỗi (100% cửa sổ lỗi có, chỉ ~25% cửa sổ thường có). Nếu chấm hết, LLM thắng giả nhờ từ chối các cửa sổ trống.
- ☐ Nêu chi phí: test 15,85 USD, cả chiến dịch ≈ 35,53 USD, phân tích lại tốn 0 USD nhờ cache.
- ⚠ Bảng split trong PDF bị lệch cột khi trích chữ, nhưng hình hiển thị bình thường. Nên thuộc số: dev 21 lần tiêm / 5.030 cửa sổ có telemetry / 149 lỗi; val 30 / 7.636 / 209; test 50 / 11.985 / 346. Cửa sổ dài **60 s**, nhưng slide không ghi.

### Slide 18 · Cơ chế báo giả (8:45)

- ☐ Nêu thiết kế: **giữ nguyên cửa sổ, chỉ đổi loại bằng chứng**. Đây là thí nghiệm can thiệp, không phải quan sát.
- ☐ Nêu 4 con số: log cục bộ 18,1%, trace lân cận 27,7%, đầy đủ 51,5%, **trace cục bộ 60,8%**.
- ☐ Kết luận: giả thuyết "nhiễu từ service lân cận" bị bác bỏ, **ngược với dự đoán của bài báo**. Thủ phạm là trace của chính s0 sát t0, và từ đó mới có bước neo bằng chứng.
- ☐ Nói "đạt một phần" vì hiệu ứng xảy ra cả trên cửa sổ lỗi.
- ⚠ Tỷ lệ 51,5% ở đây khác hẳn FPR 0,106 ở slide 19 (B-18.2).
- ⚠ Thí nghiệm này chỉ chạy trên **val**.

### Slide 19 · Kết quả test (9:15)

- ☐ Nói rõ test **niêm phong, chạy một lần**.
- ☐ Truy xuất đồ thị so với BM25: recall tăng 0,179 và FPR tăng 0,074. Như vậy đã tái lập được hiện tượng của bài báo.
- ☐ CTAV loại **94,8%** báo giả (1.171/1.235), có FPR thấp nhất **0,0055** (BM25 là 0,0317).
- ☐ Tự nói trước điểm yếu: **recall 0,040 (14 lỗi), F1 0,066 thấp hơn BM25 (0,091)**. Nói thẳng là "lọc quá tay".
- ⚠ Có 3 dòng có F1 **cao hơn** CTAV: bộ phát hiện (0,112), truy xuất đồ thị (0,114) và đối chứng ngưỡng trượt (0,120). Đây là slide bị hỏi nhiều nhất (B-19.x).
- ⚠ Precision của CTAV chỉ 0,179, nghĩa là cứ 5 cảnh báo CTAV giữ lại thì có hơn 4 cái vẫn là báo giả.

### Slide 20 · Phễu CTAV (9:40)

- ☐ Truy xuất rộng giữ **96 lỗi thật** (BM25 chỉ 34), nhưng kéo theo **1.235 báo giả**.
- ☐ Quyết định chặt đưa 1.235 báo giả xuống **64**.
- ☐ Nói luôn cái giá: mất thêm **82 cảnh báo đúng**, trong đó 67 thuộc service thiếu mức nền.
- ⚠ Con số LLM xác nhận trên phễu là 1.322 cửa sổ bình thường, sau luật trích dẫn mới còn 1.235. Tỷ lệ 94,8% tính trên **1.235**.
- ⚠ 332 lỗi bị bỏ sót chia ba: bộ phát hiện bỏ 122, LLM bác 128, neo bằng chứng hạ 82. Phần lớn mất **trước** bước neo.
- ⚠ 31/64 báo giả còn lại trùng lỗi tiêm ở service phía sau (B-17.2).

### Slide 21 · Kiểm định loại trừ và ngưỡng trượt (10:55)

- ☐ Bỏ neo bằng chứng: báo giả tăng từ **64 lên 1.235**, nên neo là cần thiết.
- ☐ Hai thành phần bị loại: ngưỡng theo nguồn không đổi kết quả; định tuyến hai tầng tốn thêm 5,40 USD mà F1 không tăng (B-10.6).
- ☐ Giải thích ngưỡng trượt: tính lại phân vị 90 từ **60 phút trace ngay trước** mỗi cảnh báo, không cần nhãn.
- ☐ Nêu cả hai mặt: F1 0,066 → **0,120**, báo giả 64 → **391**. Phải nói chữ **ngoài đăng ký**.
- ⚠ Bỏ neo bằng chứng thì F1 lại **tăng** (0,066 → 0,114). Hội đồng có thể hỏi vậy sao còn gọi là cần thiết. Trả lời theo báo giả và precision: 0,179 xuống 0,072 (B-19.5).
- ⚠ Hai câu gần như chắc chắn bị hỏi: sao không chọn ngưỡng trượt làm cấu hình chính (B-19.2), và nó có nhìn trước dữ liệu không (B-24.2).
- ⚠ Đây là slide nói dài nhất (75 giây). Nếu đang trễ, dùng câu rút gọn trong kịch bản.

### Slide 22 · Kết quả tác tử RCA (11:35)

- ☐ Nói thẳng: trên test, đúng service gốc ở hạng 1 là **0,471, bằng baseline**, **0/4 tiêu chí** đạt.
- ☐ Nêu phần chạy ổn định: 38/38 báo cáo JSON hợp lệ.
- ☐ Cột độ nhạy: cảnh báo tăng lên 438 nhưng hạng 1 chỉ còn 0,208. Nói rõ là **ngoài đăng ký**.
- ⚠ Ở cột độ nhạy, 0,208 còn **thấp hơn baseline** (0,229). Nếu bị chỉ ra thì thừa nhận, rồi trả lời theo B-23.4.
- ⚠ Trên val, hạng 1 đạt 0,636, qua mức 0,60 nhưng cũng chỉ bằng baseline. Đừng lấy số này để bù cho test.
- ⚠ Hạng 1 và top 3 bằng nhau trông rất lạ, vì mọi sự cố trên test chỉ có một service (B-23.3).

### Slide 23 · Kết luận kiểm định (11:55)

- ☐ Chấp nhận 3: đánh đổi đồ thị (H0), thành phần cần thiết (H3), ít lượt gọi (H4). Đạt một phần 1: cơ chế (H1). Không chấp nhận 2: CTAV vượt BM25 (H2, giả thuyết chính) và RCA (H5).
- ☐ Nhấn ý: em **giữ nguyên kết luận theo tiêu chí đã đăng ký**, không diễn giải lại.
- ⚠ H4 được chấp nhận dù CI95 chồng nhau, vì tiêu chí đăng ký chỉ so **ước lượng điểm** (B-23.1).
- ⚠ RCA có Hit@1 = Hit@3 = 0,471 = baseline. Ba con số bằng nhau trông rất lạ (B-23.3).

### Slide 24 · Phân tích lỗi (12:25)

- ☐ Nguyên nhân 1: **32/42 service của test không có ngưỡng nền dev**, chiếm 61% số cửa sổ lỗi. Neo bằng chứng loại sạch nhóm này (0 lỗi bắt đúng).
- ☐ Nguyên nhân 2: **128 cửa sổ lỗi bị LLM bác** dù đủ 6 bằng chứng, vì bằng chứng bất thường không nằm ở đầu danh sách.
- ☐ Nguyên nhân 3: **29/50 lần tiêm không có cảnh báo nào tới RCA**.
- ☐ Hướng sửa: ngưỡng trượt 60 phút, không dùng nhãn, F1 0,066 → 0,120. Phải nói chữ **ngoài đăng ký**.
- ⚠ Câu "(61,0% số lỗi)" trên slide dễ hiểu nhầm thành 61% service. Thực ra là 61% số **cửa sổ lỗi** (211/346) thuộc nhóm thiếu ngưỡng.
- ⚠ Chữ "đủ 6 bằng chứng" dễ bị hiểu là đủ bằng chứng **đúng**. Thực ra là đủ 6 mục được truy xuất, nhưng mục bất thường không nằm ở thứ hạng đầu.

### Slide 25 · Tính hợp lệ và chi phí (13:05)

- ☐ Ba rủi ro đã kiểm soát: rò rỉ dữ liệu, tinh chỉnh sau khi xem kết quả, điểm đẹp giả do cửa sổ thiếu log, trace.
- ☐ Hai giới hạn còn lại: một bộ dữ liệu với một LLM, và mẫu RCA nhỏ (17 sự cố có nhãn).
- ☐ Nêu chi phí: cả chiến dịch khoảng 35 USD, phân tích lại 0 USD nhờ cache.
- ⚠ Chi phí quy đổi từ **số token đã ghi lại**, chưa đối chiếu với hóa đơn nhà cung cấp.
- ⚠ CI95 của RCA rất rộng, [0,235; 0,706], nên không kết luận mạnh từ con số 0,471.
- ⚠ Khoảng tin cậy lấy mẫu theo cửa sổ, không theo lần tiêm. Slide không ghi hạn chế này (B-17.3).

### Slide 26 · Kết luận (13:25)

- ☐ Nêu thông điệp chính bằng một câu: **cách quyết định trên bằng chứng quan trọng hơn lượng ngữ cảnh**.
- ☐ Nêu 4 đóng góp và bài báo ICAETM 2026 (đã chấp nhận và trình bày).
- ☐ Nêu 3 hạn chế: ngưỡng tĩnh, RCA chỉ lan truyền 1 bước, chỉ một bộ dữ liệu và một LLM.

### Slide 27 · Kế hoạch (13:45)

- ☐ Mỗi nút thắt đã đo được đi kèm một hướng sửa (đọc bảng theo hàng ngang).
- ☐ Trọng tâm là **neo bằng chứng trực tuyến** (ngưỡng trượt kết hợp Median/MAD) và **xếp hạng lại ngữ cảnh**.
- ☐ Nói rõ kết quả Nezha được giữ đóng băng làm tham chiếu, còn kiểm định mới chạy trên **test mới**.

### Slide 28 · Lộ trình (14:10)

- ☐ Nêu 5 giai đoạn, mỗi giai đoạn có 1 cổng nghiệm thu.
- ☐ Ngân sách API 18–30 USD.
- ☐ Nêu: chấm mù 2 người (Cohen's κ).
- ⚠ Báo cáo đã bỏ nhãn "20 tuần" ở roadmap (commit `ca704ea`), nhưng slide vẫn ghi "Lộ trình 20 tuần". Xem Phần C.

### Slide 29–33 · Tài liệu tham khảo, Cảm ơn (14:35)

- ☐ Quay về tình huống đêm sale: ít cảnh báo hơn, đúng hơn, chỉ thẳng tới service gốc.

### Số cần thuộc

| Nhóm | Con số |
|---|---|
| Dữ liệu | 2 hệ thống, 5 loại lỗi, 56 service, 68 cạnh; cửa sổ 60 s; tỷ lệ mất cân bằng ~1:135 |
| Test | 46.849 cửa sổ, 11.985 có telemetry, 346 cửa sổ lỗi, 50 lần tiêm; 13.699 cửa sổ nghi vấn |
| CTAV test | 14 TP / 64 FP; P 0,179; R 0,040; F1 0,066; FPR 0,0055 |
| BM25 test | 34 / 369; R 0,098; F1 0,091; FPR 0,0317 |
| Đồ thị test | 96 / 1.235; R 0,277; F1 0,114; FPR 0,1061 |
| Ngưỡng trượt | 47 / 391; F1 0,120; ΔF1 so với CTAV +0,054 [+0,017; +0,091] |
| H2 | ΔF1 (CTAV − BM25) −0,025 [−0,067; +0,014] |
| Phễu | 3.659 cửa sổ nghi vấn → LLM xác nhận 1.418 → luật trích dẫn hạ 87 → neo bằng chứng hạ 1.253 (82 TP, 1.171 FP) → 78 cảnh báo |
| Bỏ sót 332 | Bộ phát hiện bỏ 122, LLM bác 128, neo bằng chứng hạ 82 |
| RCA test | 78 cảnh báo / 5 service; 38 sự cố, 17 có nhãn; Hit@1 = Hit@3 = 0,471 = baseline; CI95 [0,235; 0,706] |
| Chi phí | test 15,85 USD (21.094 lượt gọi); cả chiến dịch ≈ 35,53 USD |

---

## Phần B. Bộ câu hỏi dự đoán theo slide

> Nguyên tắc trả lời: **thừa nhận, đưa số liệu, chỉ hướng.** Không cãi với hội đồng về kết quả âm. Vì đã đăng ký trước, kết quả âm là phát hiện, không phải thất bại.

### Slide 2, 4 · Bối cảnh, động cơ

**B-4.1 ★★★ Slide 4 nói mở rộng sang service lân cận làm tăng báo giả, nhưng slide 18 lại nói service lân cận không phải thủ phạm. Vậy rốt cuộc nguyên nhân là gì?**
Giả thuyết ban đầu, cũng là giả thuyết trong bài báo, cho rằng báo giả đến từ service lân cận. Thí nghiệm can thiệp đã bác bỏ điều đó. Thực tế chỉ **0,38%** bằng chứng của truy xuất đồ thị đến từ service lân cận, và 63/64 báo giả còn lại của CTAV dùng bằng chứng cục bộ. Truy xuất đồ thị tăng báo giả vì nó kéo thêm nhiều **trace cục bộ sát t0**, do có thành phần độ gần thời gian và cơ chế lấy 20 sự kiện gần t0 của mỗi service, kể cả s0. Tên gọi "đồ thị" mô tả không gian tìm kiếm; bằng chứng thực sự được chọn lại chủ yếu là cục bộ. *(Slide 18, 39)*

**B-4.2 ★★ Số 7 → 137 đo trên tập nào? Có so sánh trực tiếp được với kết quả test không?**
Con số đó lấy từ tập khảo sát nhỏ của bài báo (~500 cửa sổ mẫu), nên không so trực tiếp được. Trên test niêm phong của đề tài, hiện tượng được tái lập với 369 → 1.235 báo giả, McNemar p < 0,001. *(Slide 19, 37)*

**B-2.1 ★ Tình huống đêm sale 11.11 có trong dữ liệu không?**
Không. Đó là tình huống minh họa. Nezha có kiến trúc OnlineBoutique tương tự, nhưng lỗi được tiêm có chủ đích trong môi trường thử.

### Slide 5 · Mục tiêu, phạm vi

**B-5.1 ★★ Vì sao chọn gemini-2.5-flash mà không dùng GPT hay mô hình mã nguồn mở?**
Vì chi phí thấp, có JSON mode, và giữ cùng họ mô hình với bài báo để tái lập kết quả. Phạm vi đề tài là kiểm định phương pháp với **một LLM cố định**, không phải so sánh các LLM. Thử LLM khác họ đã nằm trong phần mở rộng của Đồ án tốt nghiệp. *(Slide 25)*

**B-5.2 ★★ Temperature 0 thì có tất định không? Nếu gọi lại API có ra cùng kết quả không?**
Không hoàn toàn tất định. Em đã đo tỷ lệ **lật phán quyết qua 3 lần gọi** trên 200 cửa sổ nghi vấn. Mọi phân tích chính đều chạy trên **cache sha256**, nên tái lập được 100% từ cache, nhưng không đảm bảo trùng khớp nếu gọi lại API. *(Slide 17)*

**B-5.3 ★ Vì sao không fine-tune LLM?**
Vì muốn tách tác động của **chính sách quyết định** ra khỏi tác động của trọng số mô hình, và vì ngân sách hạn chế. Fine-tune cũng sẽ cần nhãn, trong khi neo bằng chứng thì không cần.

### Slide 6, 7 · Công trình liên quan, khoảng trống

**B-6.1 ★★ RCAgent, RCACopilot cũng dùng LLM cho sự cố. Đề tài khác gì?**
Các hệ đó bắt đầu từ một sự cố **đã được xác nhận** và gọi nhiều lượt cho mỗi sự cố. Đề tài làm bước trước đó: quyết định cảnh báo nào đáng thành sự cố, với khoảng 1 lượt gọi cho mỗi cửa sổ nghi vấn, và đo được báo giả.

**B-6.2 ★★ Vì sao không so với các baseline RCA mạnh như BARO, CIRCA, RCD?**
RCA ở Thực tập 2 chỉ so với baseline xếp hạng theo điểm bất thường. Nút thắt hiện tại nằm ở **đầu vào** (29/50 lần tiêm không có cảnh báo nào), nên thay thuật toán xếp hạng chưa tạo khác biệt. Bổ sung baseline mạnh hơn là việc của Đồ án tốt nghiệp, khi RCA đa bước dùng thêm trace bất thường.

**B-7.1 ★ Khoảng trống 4 nói thẩm định và chẩn đoán còn tách rời. Nối hai khâu lại có thực sự giúp ích không?**
Trên test thì chưa. CTAV lọc quá chặt nên RCA thiếu đầu vào. Đó là một phát hiện: nối hai khâu đòi hỏi khâu thẩm định phải giữ được recall ở service gốc. *(Slide 22)*

### Slide 8 · Bài toán

**B-8.1 ★★ Em đăng ký trước giả thuyết như thế nào? Lấy gì chứng minh là đăng ký trước khi xem test?**
Sáu giả thuyết, tiêu chí chấp nhận và cấu hình được commit vào kho mã tại `be2b985` **trước** bất kỳ lượt chạy nào trên test. Test được niêm phong bằng SHA-256. Lịch sử git có dấu thời gian.

**B-8.2 ★★ Vì sao có 5 câu hỏi nhưng 6 giả thuyết?**
Câu hỏi 4 gồm hai ý: thành phần nào cần thiết (H3) và hiệu quả khi ít lượt gọi (H4). Mỗi ý có tiêu chí riêng.

**B-8.3 ★ Em có hiệu chỉnh đa so sánh không?**
Không. H2 là giả thuyết chính. H0, H3, H4 là giả thuyết phụ, có báo p thô và đã ghi rõ điều này trong báo cáo.

### Slide 9 · Giải pháp

**B-9.1 ★★★ Test có 46.849 cửa sổ và 13.699 lượt gọi, nhưng bảng kết quả chỉ chấm 11.985 cửa sổ. Vậy các cửa sổ còn lại đi đâu?**
Bộ phát hiện chạy trên toàn bộ 46.849 cửa sổ và đánh dấu 13.699 cửa sổ nghi vấn (29,2%). LLM chấm tất cả cửa sổ nghi vấn. **Chỉ số chính** thì chỉ tính trên 11.985 cửa sổ có telemetry, trong đó có 3.659 cửa sổ nghi vấn. Lý do: cửa sổ không có telemetry thì LLM gần như luôn bác, và tính cả vào sẽ làm FPR đẹp giả. Kết quả trên toàn split vẫn được báo cáo làm chỉ số phụ. *(Slide 17)*

**B-9.2 ★★ Vì sao chọn Isolation Forest mà không dùng detector mạnh hơn (MTAD-GAT, GDN)?**
Vì nó rẻ, không cần nhãn, và vai trò của nó chỉ là **bộ lọc rẻ** trước LLM. Bộ phát hiện được đóng băng để tách bạch đóng góp của CTAV. Tuy vậy nó là trần recall (0,647) và đã bỏ sót 122 lỗi, chủ yếu là `network_delay`. Hướng cải thiện là thêm đặc trưng từ trace và log mức ERROR. *(Slide 41)*

**B-9.3 ★★ Tỷ lệ cửa sổ nghi vấn tăng từ 15% ở dev lên 29% ở test dù ngưỡng không đổi. Có phải dữ liệu bị lệch phân bố?**
Đúng. Test có tỷ trọng OnlineBoutique cao hơn (21,8% so với 13,2% ở val), và 5 service gần như luôn vượt ngưỡng, chiếm 47% số cửa sổ nghi vấn. `frontend` không xuất hiện ở val. Việc chia split theo lần tiêm lỗi chống được rò rỉ, nhưng không cân bằng được thành phần service. Đây cũng là một mối đe dọa đến tính hợp lệ.

### Slide 10 · CTAV

**B-10.1 ★★★ Tên CTAV có chữ "Calibrated". Em có đo hiệu chuẩn (ECE, reliability diagram) không?**
Không đo ECE. "Hiệu chỉnh" trong đề tài là hiệu chỉnh **ở tầng quyết định**: buộc phán quyết của LLM phải khớp với một tiêu chí khách quan (bằng chứng vượt mức nền), chứ không phải hiệu chuẩn xác suất đầu ra. Em thừa nhận tên gọi dễ gây hiểu nhầm. Đo calibration của độ tin cậy tự báo cáo là hướng có thể bổ sung, và tài liệu [22], [46] cho thấy độ tin cậy tự báo cáo của LLM thường thiếu tin cậy. Đó chính là lý do em không dựa vào nó.

**B-10.2 ★★★ Ngưỡng tin cậy 0,80 đóng góp bao nhiêu?**
Trên test, ngưỡng 0,80 **không hạ cửa sổ nào**, vì LLM tự báo độ tin cậy rất cao. Phần lọc đến từ luật trích dẫn hợp lệ (hạ 87 cửa sổ bình thường) và chủ yếu từ neo bằng chứng. Phát hiện này củng cố thông điệp: không nên tin vào độ tin cậy LLM tự báo, mà phải neo vào số đo. *(Slide 20)*

**B-10.3 ★★ Vì sao chọn p90, ±8 phút, 6 bằng chứng, 2 bước gọi?**
p90 và các tham số của ngưỡng nền được chọn trên dev và val. ±8 phút, 2 bước gọi và 6 bằng chứng lấy từ bài báo, giữ trong giới hạn 4.000 token, và đã kiểm lại bằng cách tái lập đúng kết quả bài báo từ cache. Mỗi cặp service–thao tác cần ít nhất 30 span sạch mới có ngưỡng. *(Slide 11, 12)*

**B-10.4 ★★ Trọng số Fusion α = 0,35, β = 0,25, γ = 0,40 được chọn thế nào?**
Em quét lưới 32 tổ hợp và quét hạn ngạch k_graph ∈ {0..3} trên val, ngoại tuyến nên tốn 0 lượt gọi. Không tổ hợp nào tốt hơn rõ rệt, nên em giữ cấu hình của bài báo. *(Slide 11)*

**B-10.5 ★★ Neo bằng chứng chủ yếu xét trace. Lỗi chỉ thể hiện qua log (exception, return) thì sao?**
Neo có nhận log, nhưng chỉ log mức **ERROR hoặc WARN của chính service phát cảnh báo**, và log đó phải được LLM trích dẫn. Lỗi ghi ở mức khác thì vẫn bị bỏ lọt; đây là hạn chế. Ở Đồ án tốt nghiệp, giả thuyết mới có vế "giữ lỗi chỉ thể hiện qua log" để kiểm điểm này. *(Slide 27, 34)*

**B-10.6 ★ Hai thành phần bị loại là gì? Vì sao lúc đầu lại thiết kế chúng?**
C2 là ngưỡng theo nguồn bằng chứng, thiết kế dựa trên giả thuyết rằng service lân cận gây nhiễu. Giả thuyết đó sai, nên mọi cảnh báo C2 chặn đều đã bị neo bằng chứng chặn trước (p = 1,000). C4 là định tuyến hai tầng, làm chi phí tăng từ 8,16 lên 13,56 USD, thêm 4 báo giả, F1 không tăng. *(Slide 36, 21)*

### Slide 13 · Tác tử RCA

**B-13.1 ★★★ LLM có quyết định service gốc không? Gọi là "tác tử" có đúng không?**
Không. Service gốc do thuật toán bỏ phiếu lan truyền ngược chọn, và được **cố định** trước khi đưa vào LLM. LLM chỉ viết báo cáo chẩn đoán, sau đó báo cáo đi qua bộ kiểm duyệt 5 quy tắc. Em chủ động tách như vậy để kiểm định được và tránh để LLM bịa ra service gốc. Chữ "tác tử" dùng theo nghĩa một khâu tự động nhiều bước có dùng công cụ. Nếu hội đồng thấy chưa chuẩn, em sẵn sàng đổi thành "bộ chẩn đoán".

**B-13.2 ★★ 38/38 JSON hợp lệ thì chứng minh được gì?**
Chỉ chứng minh độ tin cậy **kỹ thuật**: đúng schema, có bằng chứng, không chứa lệnh shell. Nó không đo độ đúng của chẩn đoán. Độ đúng được đo bằng Hit@1 và Hit@3. Ở Đồ án tốt nghiệp sẽ có 2 người chấm mù.

**B-13.3 ★ Vì sao T_group = 180 s?**
Em quét {180, 300, 600} trên val theo quy tắc định trước. Mức 180 s tạo ít sự cố đa lỗi nhập nhằng nhất.

### Slide 17 · Giao thức

**B-17.1 ★★ Một cửa sổ dài bao nhiêu? Nhãn lỗi gán thế nào?**
Mỗi cửa sổ dài 60 s, không chồng lấn, tính theo pod. Nhãn gán theo thời gian thực: cửa sổ của pod bị tiêm lỗi trong khoảng tiêm là cửa sổ lỗi. Mỗi lần tiêm có khối 7 cửa sổ.

**B-17.2 ★★★ Cảnh báo ở service phía sau trong lúc đang có lỗi bị tính là báo giả. Như vậy có bất công cho phương pháp không?**
Có phần đúng. Trong 64 báo giả của CTAV, **31 ca (48,4%) trùng với lần tiêm lỗi ở service phía sau**, tức là triệu chứng thật nhưng không nằm ở pod được gán nhãn. Em giữ quy ước gán nhãn chặt để thống nhất với giao thức đã đăng ký. Nếu nới quy ước, precision của CTAV sẽ cao hơn đáng kể. *(Slide 20)*

**B-17.3 ★★ Bootstrap theo cửa sổ thì có bỏ qua tương quan giữa các cửa sổ trong cùng một lần tiêm không?**
Đúng, đây là hạn chế. Em dùng bootstrap phân vị 1.000 mẫu, lấy mẫu lại **theo từng cửa sổ** (`eval/harness/stats.py`), nên CI có thể hơi hẹp hơn thực tế khi các cửa sổ trong cùng một lần tiêm có tương quan. Kết luận chính không bị ảnh hưởng: ΔF1 của H2 đã chứa 0 ngay cả với CI hẹp, nên CI rộng hơn càng không đổi kết luận. Còn các kết luận có ý nghĩa của H0 có cận dưới cách xa 0 (ΔRecall [+0,138; +0,226], ΔFPR [+0,0694; +0,0798]), nên khó bị lật. Bootstrap theo cụm lần tiêm là cải tiến em sẽ áp dụng ở Đồ án tốt nghiệp.

**B-17.4 ★ Vì sao chia dev 21, val 30, test 50 lần tiêm? Test lớn hơn dev thì có lạ không?**
Em ưu tiên để test đủ lớn cho kiểm định, còn dev chỉ dùng huấn luyện bộ phát hiện và dựng ngưỡng nền. Hệ quả phụ là dev **phủ thiếu service**, và đó chính là nguyên nhân của 32/42 service thiếu ngưỡng. Em đã nêu điều này trong phân tích lỗi.

### Slide 18 · Cơ chế báo giả

**B-18.1 ★★ Vì sao chỉ chạy thí nghiệm cơ chế trên val, không chạy trên test?**
Đây là thí nghiệm can thiệp, cần 9 điều kiện và khoảng 7.000 lượt gọi. Theo đăng ký, test chỉ được chạy một lần cho các phương pháp. Trên test chỉ có bằng chứng quan sát cùng chiều: 63/64 báo giả dùng bằng chứng cục bộ.

**B-18.2 ★★★ Slide 18 ghi 51,5% xác nhận nhầm, nhưng FPR của truy xuất đồ thị chỉ là 0,106. Con số nào đúng?**
Cả hai đều đúng nhưng mẫu số khác nhau. 51,5% tính trên các **cửa sổ bình thường đã bị bộ phát hiện đánh dấu nghi vấn và có ngữ cảnh khác rỗng** (1.177 cửa sổ của val). FPR tính trên **toàn bộ** cửa sổ bình thường có telemetry. Phần lớn cửa sổ bình thường không bao giờ tới được LLM.

**B-18.3 ★★ Có thể LLM đúng không? Trace sát t0 biết đâu là dấu hiệu thật?**
Chính vì vậy giả thuyết H1 chỉ đạt một phần: trace sát t0 làm tăng xác nhận trên **cả** cửa sổ lỗi (0,411 → 0,643). Đặc trưng "có hoạt động gần t0" không tách được hai nhãn. Phải xét **mức độ** bất thường của hoạt động đó, và neo bằng chứng làm đúng việc này. *(Slide 39)*

**B-18.4 ★ Đây có phải là sycophancy hay thiên lệch xác nhận không?**
Đây là thiên lệch xác nhận: prompt nói có cảnh báo, LLM thấy có hoạt động là xác nhận. Hiện tượng liên quan tới sycophancy [20]. Em không khẳng định cơ chế bên trong mô hình, chỉ đo hành vi.

### Slide 19 · Kết quả test

**B-19.1 ★★★ CTAV có F1 thấp hơn BM25, thấp hơn cả bộ phát hiện. Vậy đề xuất của em có giá trị gì?**
F1 bị chi phối bởi recall, và recall thấp có nguyên nhân đo được (ngưỡng nền dev phủ thiếu), chứ không nằm ở nguyên lý neo. CTAV giảm báo giả gần 6 lần so với BM25 (0,0055 so với 0,0317), và **chỉ cần đổi nguồn ngưỡng** sang ngưỡng trượt, không dùng nhãn, thì F1 lên 0,120, cao hơn mọi dòng khác. Bộ phát hiện có F1 0,112 nhưng kèm 3.435 báo giả, nên kỹ sư trực không dùng được. *(Slide 24, 21, 38)*

**B-19.2 ★★★ Ngưỡng trượt cho F1 tốt nhất. Sao không chọn nó làm cấu hình chính?**
Vì trên **val**, ngưỡng trượt cho F1 **thấp hơn** (0,137 so với 0,201 của ngưỡng dev). Theo quy tắc chọn đã ghi trước, em phải chọn ngưỡng dev. Em đã đưa ngưỡng trượt vào diện **theo dõi bắt buộc** trong H3 trước khi mở test, nhưng kết quả của nó trên test vẫn được coi là ngoài đăng ký. *(Slide 21)*

**B-19.3 ★★★ Em nói test chạy một lần, nhưng slide có 6 phương pháp và nhiều biến thể trên test. Như vậy có mâu thuẫn không?**
Không. "Một lần" nghĩa là phán quyết của LLM được sinh một lần, sau khi khóa cấu hình. Các biến thể CTAV chỉ là **hàm chính sách chạy lại trên phán quyết đã cache**, tất định và tốn 0 USD. Tất cả biến thể đã được đăng ký từ trước, trừ việc diễn giải ngưỡng trượt được ghi rõ là ngoài đăng ký. *(Slide 12)*

**B-19.4 ★★ Precision của CTAV chỉ 0,179, nghĩa là kỹ sư vẫn nhận hơn 4 cảnh báo sai trên 5. Như vậy có thực dụng không?**
Về giá trị tuyệt đối thì chưa. Nhưng trên tỷ lệ mất cân bằng ~1:135, số báo giả giảm từ 3.435 (bộ phát hiện) và 369 (BM25) xuống còn 64. Gần một nửa trong 64 ca đó trùng với lỗi thật ở service phía sau (B-17.2), và toàn bộ 64 ca chỉ nằm ở 2 service (`frontend` 39, `ts-travel-service` 25), nên dễ xử lý tiếp.

**B-19.5 ★★ Truy xuất đồ thị có F1 0,114, cao hơn CTAV. Sao không dùng luôn truy xuất đồ thị?**
Vì nó có 1.235 báo giả, FPR 0,106, tức gấp 3 lần BM25. Mục tiêu của bài toán là ít báo giả nhưng giữ recall, không phải chỉ tối đa F1. F1 trên dữ liệu mất cân bằng nặng không phản ánh đủ gánh nặng báo giả.

**B-19.6 ★ Dòng "LLM, không truy xuất bằng chứng" có F1 (0,098) cao hơn BM25 (0,091). Vậy RAG bằng BM25 có vô ích không?**
Chênh lệch nhỏ, nằm trong CI. Trên Nezha, BM25 cục bộ hầu như không thêm thông tin hữu ích. Điều này khớp với động cơ của đề tài: cần truy xuất rộng hơn, nhưng phải quyết định chặt hơn.

### Slide 23 · Kết luận kiểm định

**B-23.1 ★★★ H4 được chấp nhận trong khi CI95 chồng nhau. Như vậy có hợp lý không?**
Tiêu chí đăng ký của H4 là so **ước lượng điểm** F1(CTAV) ≥ F1(không RAG) ở mốc 120 lượt gọi, chứ không đòi ý nghĩa thống kê. Em báo cáo nguyên văn là CI95 chồng nhau. Mốc 120 lượt gọi chỉ chiếm 0,9% số cửa sổ nghi vấn và rơi vào đầu ngày OnlineBoutique, nơi `frontend` có ngưỡng dev. Em coi đây là bằng chứng yếu và đã ghi rõ. *(Slide 40)*

**B-23.2 ★★ H2 trượt vế nào, đạt vế nào?**
Đạt vế (ii) về FPR. Trượt vế (i): ΔF1 = −0,025 [−0,067; +0,014], CI chứa 0, và McNemar trên cửa sổ lỗi có ý nghĩa nhưng **theo chiều bất lợi**. Trượt vế (iii): recall giảm quá 0,05 so với truy xuất đồ thị. *(Slide 37)*

**B-23.3 ★★★ Vì sao Hit@1 = Hit@3 = baseline = 0,471?**
Vì trên test, cả **38 sự cố đều chỉ có một service**: 78 cảnh báo nằm trên 5 service. Khi sự cố chỉ có một service, lan truyền ngược trùng hoàn toàn với baseline, và top 3 không có thêm ứng viên. Cũng vì không có sự cố lan truyền nhiều service nên không đo được vế gom giảm. *(Slide 22)*

**B-23.4 ★★ Khi cho nhiều cảnh báo hơn (dòng độ nhạy 438 cảnh báo), Hit@1 lại tụt còn 0,208. Vậy thuật toán RCA có vấn đề?**
Chủ yếu không phải do thuật toán. Trong 38 ca trượt, **33 ca có service gốc không nằm trong tập service có cảnh báo**, nên bất kỳ thuật toán nào chỉ xếp hạng trên tập đó cũng có trần 0,313. Chỉ 5 ca là lỗi thật của cách bỏ phiếu. Vì vậy Đồ án tốt nghiệp sẽ dùng cả trace bất thường của service chưa phát cảnh báo.

### Slide 24 · Phân tích lỗi

**B-24.1 ★★★ Vấn đề phủ ngưỡng nền đã thấy từ val. Sao vẫn khóa cấu hình?**
Đúng, trên val ngưỡng dev chỉ phủ 31,8–33,2% span, và em đã ghi nhận điều này **trước khi khóa**. Theo quy tắc chọn đã ghi, cấu hình có F1 val cao nhất được chốt. Đổi quy tắc giữa chừng sẽ phá kỷ luật đăng ký. Trên test vấn đề nặng hơn nhiều (16,1%) do thành phần service lệch.

**B-24.2 ★★★ Ngưỡng trượt 60 phút có dùng dữ liệu tương lai hay nhãn của test không?**
Không. Ngưỡng chỉ tính trên khoảng **[t_start − 60 s − 60 phút, t_start − 60 s)**, tức hoàn toàn là quá khứ, có khoảng đệm 60 s, không dùng nhãn. Chạy trực tuyến được. Dù vậy, vì nó được diễn giải sau khi thấy test, em vẫn coi kết quả là ngoài đăng ký và sẽ kiểm định lại trên test mới. *(Slide 21)*

**B-24.3 ★★ Nếu trong 60 phút trước đó đã có lỗi thì ngưỡng nền có bị "nhiễm bẩn" không?**
Có thể. Đó là lý do kế hoạch Đồ án tốt nghiệp thêm Median/MAD để chống nhiễm bẩn và có phương án dự phòng khi khởi động lạnh. *(Slide 27)*

**B-24.4 ★★ 128 lỗi bị LLM bác dù đủ 6 bằng chứng. "Bằng chứng bất thường không nằm ở đầu" là sao?**
Trong top 6 có bằng chứng bất thường, nhưng nó bị xếp sau các bằng chứng khớp từ khóa hoặc gần thời gian mà lại bình thường. LLM ưu tiên những mục đầu nên bác. Hướng sửa là **xếp hạng lại ngữ cảnh**: đẩy các bằng chứng vượt ngưỡng lên đầu trước khi đưa cho LLM.

### Slide 26 · Kết luận

**B-26.1 ★★ Kết luận "cách quyết định quan trọng hơn lượng ngữ cảnh" dựa trên bằng chứng nào, khi giả thuyết chính không đạt?**
Dựa trên H0, H1 và H3. Thêm ngữ cảnh làm tăng recall và báo giả (H0). Báo giả do cách LLM quyết định trên bằng chứng sát t0 (H1). Bỏ neo bằng chứng thì báo giả tăng từ 64 lên 1.235 (H3). Kết luận này không dựa vào H2.

**B-26.2 ★ Bài báo và đề tài khác nhau thế nào?** (đã có trong script)

### Slide 27, 28 · Kế hoạch

**B-27.1 ★★ Các mức cho phép trong giả thuyết mới là bao nhiêu?**
Chưa chốt. Các mức này sẽ khóa ở tuần 11, sau khi thử trên val và trước khi mở test mới. *(Slide 34)*

**B-27.2 ★★ OpenTelemetry Demo khác Nezha thế nào? Có nhãn sẵn không?**
OpenTelemetry Demo là hệ thống em tự chạy, tự tiêm lỗi có seed, nên nhãn đến từ lịch tiêm lỗi. Em chủ động chia split, kể cả **đảm bảo dev phủ đủ service**, để tránh lặp lại nút thắt hiện tại.

**B-27.3 ★★ Ngưỡng trượt + xếp hạng lại + cổng lọc là 3 thay đổi cùng lúc. Làm sao biết cái nào có tác dụng?**
Mỗi thay đổi đều có thí nghiệm loại trừ trên val ở giai đoạn 3, theo đúng cách làm của H3 ở Thực tập 2. Cấu hình chỉ được khóa sau bước đó.

**B-28.1 ★ 18–30 USD có đủ không, khi Thực tập 2 đã tốn 35 USD?**
Thực tập 2 tốn nhiều cho thí nghiệm cơ chế (9,48 USD) và các nhánh khảo sát. Đồ án tốt nghiệp có cổng lọc trước LLM để giảm lượt gọi, và cache tái sử dụng được.

### Câu hỏi tổng quát

**B-X.1 ★★★ Nếu làm lại từ đầu, em sẽ làm khác điều gì?**
Hai điều. Một, chia split sao cho **dev phủ đủ service**. Hai, đưa ngưỡng trượt vào làm ứng viên chính ngay từ val thay vì chỉ để đối chứng. Cả hai đều đã nằm trong kế hoạch Đồ án tốt nghiệp.

**B-X.2 ★★ Đề tài khác gì các hệ AIOps thương mại?** (đã có trong script, slide 35)

**B-X.3 ★★ Kết quả trên dữ liệu tiêm lỗi có áp dụng được cho hệ thống thật không?**
Chưa khẳng định được. Dữ liệu là chạy phát lại và lỗi được tiêm có chủ đích. Đồ án tốt nghiệp sẽ chạy luồng trực tuyến (Redpanda) và đo độ trễ p50/p95, nhưng vẫn trên testbed chứ chưa phải hệ thống sản xuất.

**B-X.4 ★ Em có dùng AI để viết báo cáo hay code không?**
Trả lời trung thực theo đúng thực tế. Báo cáo đã có trích dẫn công cụ AI cho phần hình vẽ.

---

## Phần C. Chỗ nên sửa hoặc lưu ý trước buổi bảo vệ

1. ✅ **Đã sửa script slide 8**: đổi thành "năm câu hỏi nghiên cứu với sáu giả thuyết", khớp với slide 23.
2. ✅ **Đã sửa script slide 4 và 18**: slide 4 giờ nói "mở rộng truy xuất theo đồ thị… bài báo đoán là do nhiễu từ service lân cận, nhưng chưa kiểm chứng". Slide 18 chốt lại "ngược với dự đoán của bài báo". Slide 18 trở thành điểm lật ngược có chủ đích chứ không còn là mâu thuẫn.
3. **Slide 10 và script** trình bày ngưỡng tin cậy 0,80 như một bước lọc, trong khi trên test nó hạ 0 cửa sổ. Không cần sửa slide, nhưng phải thuộc câu trả lời B-10.2.
4. **Slide 28** ghi "Lộ trình 20 tuần" trong khi báo cáo đã bỏ nhãn 20 tuần (commit `ca704ea`). Nên kiểm tra lại cho khớp với bản báo cáo nộp.
5. **Slide 24** ghi "(61,0% số lỗi)", nên hiểu và nói là *61% số cửa sổ lỗi*.
6. **Slide 17** không ghi độ dài cửa sổ (60 s). Nên nói miệng khi trình bày.
7. **Bootstrap lấy mẫu theo cửa sổ, không theo cụm lần tiêm** (`eval/harness/stats.py`). Báo cáo chưa nêu điểm này là hạn chế. Nếu hội đồng có người mạnh về thống kê thì dễ bị hỏi, nên thuộc câu B-17.3.

---

## Phần D. Checklist demo

Phần này dựa trên kịch bản 5 bước trong `docs/drafts/ch6-demo-platform.md` (Bảng 6.2) và mô tả 7 màn hình ở Chương 6. Các ca demo được chọn sẵn trong `eval/results/m10_demo_cases_v1/demo_cases.json` (`seed = 42`) và mở nhanh được từ menu **Guided Scenarios** ở thanh bên trái. Thời lượng ghi trong ngoặc là mức gốc của kịch bản, bạn tự ước lượng lại. Lời nói từng bước nằm ở mục “Phần demo” của `KichBan_BaoVe_10phut.md`.

### Chuẩn bị trước khi vào phòng

- ☐ Chạy `docker compose --profile dev up -d` với `DEMO_OFFLINE=1`, rồi kiểm tra trang `http://localhost:5173` mở được.
- ☐ **Mở sẵn các tab** theo đúng thứ tự 5 bước, đỡ mất thời gian gõ URL hay chờ tải. Chạy thử cả 5 ca một lượt để chắc mã ca và URL còn khớp với bản platform hiện tại (kịch bản viết từ 11/2026).
- ☐ Đặt lựa chọn luồng dữ liệu là `pipeline_test_v2` (luồng đăng ký), bật **Eval Overlay** nếu muốn so với nhãn.
- ☐ Chọn nền sáng nếu máy chiếu kém, và phóng to trình duyệt (Ctrl +) để hội đồng đọc được chữ.
- ☐ Chuẩn bị phương án dự phòng: snapshot tĩnh `VITE_DATA_SOURCE=static`, hoặc ảnh chụp 7 màn hình trong phụ lục báo cáo và slide 14, 15.
- ☐ Rút mạng hoặc tắt wifi cũng chạy được, vì demo không gọi API (0 USD). Đây là một ý đáng nói.

### Câu mở đầu demo

- ☐ Nói rõ: *đây là chạy lại offline toàn bộ tập test từ cache, không gọi LLM, mọi con số khớp 100% với báo cáo.*
- ☐ Nêu 2 phân khu: **Operations** (dành cho kỹ sư trực) và **Evaluation** (dành cho hội đồng).

### Bước 1 · Operations và Alert Stream (~60 s)

`/overview` → `/timeline?run_id=pipeline_test_v2`

- ☐ Chỉ đồ thị phụ thuộc **56 service, 68 cạnh**. Đồ thị này dùng cho cả truy xuất 2 bước gọi và gom sự cố.
- ☐ Đọc 4 thẻ chỉ số: 13.699 cửa sổ nghi vấn → **78 cảnh báo xác nhận trên 5/56 service** → **38 sự cố**.
- ☐ Ở Alert Stream, bấm **Simulate Live Replay** hoặc **Next Confirmed Alert** để cho thấy luồng cảnh báo đi qua bộ lọc theo thời gian.
- ☐ Khi bật Eval Overlay, **tự chỉ ra** các đỉnh lỗi không có vạch xanh nào bên dưới: *đây là nhóm 32/42 service thiếu ngưỡng nền, đúng như slide 24.* Chủ động nói trước thì hội đồng sẽ không xem đó là lỗi demo.
- ⚠ **Thẻ ghi "chặn 96,6%" (2.223/2.301), còn slide 19 ghi 94,8%.** Hội đồng sẽ hỏi vì sao lệch. Trả lời: thẻ tính **mọi cảnh báo LLM đã xác nhận bị hạ**, trên cả 13.699 cửa sổ nghi vấn, gồm cả cửa sổ không có telemetry (883 ca) và cả cảnh báo đúng. Slide chỉ tính **báo giả** bị neo bằng chứng loại (1.171/1.235) trên 11.985 cửa sổ có telemetry.

### Bước 2 · Alert Detail: báo giả bị neo bằng chứng hạ (~60 s)

`cand-ad327c0b162f6198`, `productcatalogservice`, cửa sổ **bình thường**

- ☐ Nêu bối cảnh: điểm bất thường **0,99**, LLM kết luận **True Alert** với độ tin cậy 0,9.
- ☐ Đọc lý do LLM đưa ra: thấy 2 span trace cục bộ có độ trễ tăng. Đây chính là **thiên lệch xác nhận** ở slide 18, hiện ra trên dữ liệu thật.
- ☐ Đi qua bảng 3 quy tắc: trích dẫn **passed** → ngưỡng 0,80 **passed** → neo bằng chứng **downgraded**. Lý do: cả 2 span đều nằm dưới p90 của dev, nên phán quyết bị hạ xuống **Uncertain**.
- ☐ Chỉ thẻ **How C1 built this context**: vùng tìm có 3 dải d = 0, 1, 2, nhưng **cả 6 bằng chứng đều ở d = 0**, tức của chính service. Câu này khớp với ý "service lân cận không phải thủ phạm" (chỉ 0,38% bằng chứng đến từ service lân cận).
- ⚠ Ngưỡng 0,80 hiện "passed", đúng như B-10.2: ngưỡng này không lọc được gì, việc lọc là do neo bằng chứng.

### Bước 3 · Ca `network_delay` mà BM25 bỏ sót (~60 s)

`cand-fa85e82f02f08574`, `cartservice`, lỗi thật `network_delay`

- ☐ BM25 kết luận **False Positive** (độ tin cậy 0,9) vì chỉ thấy span bình thường. Màn hình này không hiện kết quả BM25, phải nói bằng lời.
- ☐ CTAV giữ **True Alert** vì truy xuất lấy được span `CartService/GetCart` **vượt ngưỡng nền**, nên vượt qua cả 3 cổng.
- ☐ Thông điệp của bước: neo bằng chứng **không chỉ chặn**, mà còn **giữ được** cảnh báo thật khi có bằng chứng bất thường.
- ⚠ Bằng chứng quyết định ở bước này vẫn là **cục bộ (d = 0)**. Đừng nói "nhờ service lân cận cứu", sẽ mâu thuẫn với bước 2 và slide 18. Nên nói: *truy xuất rộng lấy được đúng span bất thường mà BM25 không xếp lên.*
- ⚠ Trên test chỉ có **2 ca** kiểu này. Nếu bị hỏi thì thừa nhận đây là ca minh họa, không phải bằng chứng thống kê. Bằng chứng thống kê nằm ở slide 19.

### Bước 4 · Incident Detail: sự cố lan truyền (~75 s)

`inc-46289ea526eaa3f3`, chạy trên **`pipeline_sens_test_v1`**

- ☐ **Nói trước tiên:** *ca này lấy từ luồng độ nhạy ngoài đăng ký (ngưỡng trượt 60 phút), vì luồng đăng ký không sinh ra sự cố đa service nào.* Chỉ vào 2 dải vàng ở đầu trang.
- ☐ Đi qua 3 bước định vị **tất định, không dùng LLM**: gom 3 cảnh báo trong ≤ 180 s → mũi tên lan truyền ngược (`ts-preserve-service` gọi `ts-basic-service` 465 lần) → bỏ phiếu cho `ts-basic-service` điểm **1,00**, khớp nhãn `cpu_contention`.
- ☐ Chỉ báo cáo JSON đã qua 5 quy tắc kiểm duyệt: có trích trace và khuyến nghị xử lý. Nói rõ LLM **chỉ viết báo cáo**, không chọn service gốc.
- ☐ Chốt: *ca này cho thấy cơ chế chạy đúng khi đủ đầu vào, nhưng **không thay đổi** kết luận H5 không đạt.*
- ⚠ Nếu quên nói "ngoài đăng ký", hội đồng có thể cho rằng bạn chọn ca đẹp để che kết quả âm. Đây là ý quan trọng nhất của bước này.

### Bước 5 · Benchmark và Methodology (~45 s, có thể bỏ nếu thiếu giờ)

`/compare` → `/guide`

- ☐ Bảng H0–H5 có cột trạng thái 3 màu, CI95 và McNemar. Có thể chuyển test/val ngay tại chỗ.
- ☐ `/guide` có 4 công thức của từng tầng, lý do loại C2, C4, C5, và phần giải nghĩa thuật ngữ. Nên giữ tab này mở để dùng trong phần hỏi đáp.
- ⚠ Nội dung trùng với slide 19, 23. Nếu thiếu giờ thì bỏ bước này, chỉ nói "bảng kiểm định đầy đủ có ở đây" rồi chuyển sang hỏi đáp.

### Câu chốt demo

- ☐ *Toàn bộ những gì vừa xem chạy offline, tái lập 100% từ cache, mọi con số trùng với báo cáo.*

### Câu hỏi dễ gặp khi xem demo

**D-1 ★★★ Thẻ ghi chặn 96,6% sao slide ghi 94,8%?**
Hai con số đếm khác nhau: thẻ tính mọi cảnh báo LLM đã xác nhận bị hạ (cả đúng lẫn giả) trên 13.699 cửa sổ nghi vấn, còn slide chỉ tính báo giả bị neo bằng chứng loại trên cửa sổ có telemetry. Giải thích chi tiết ở Bước 1.

**D-2 ★★★ Các ca demo có phải được chọn tay cho đẹp không?**
Không. Các ca được rút tự động bằng quy tắc cố định với `seed = 42`, lưu ở `demo_cases.json`. Ca ở Bước 4 lấy từ luồng ngoài đăng ký và đã được ghi rõ trên màn hình.

**D-3 ★★ Chạy trên dữ liệu khác hoặc trực tuyến được không?**
Hiện tại chưa. Platform đang phát lại offline. Chạy trực tuyến với Redpanda và OpenTelemetry Demo thuộc giai đoạn 2 của Đồ án tốt nghiệp.

**D-4 ★★ Độ trễ xử lý một cảnh báo là bao nhiêu?**
Truy xuất mất khoảng 0,45 s mỗi truy vấn. Thời gian gọi LLM chưa đo trên luồng thật, vì demo đọc từ cache. Đo p50/p95 nằm trong kế hoạch Đồ án tốt nghiệp. *(Nên mở Bảng 6.1 trong báo cáo để lấy thêm số E2E nếu cần.)*

**D-5 ★ Vì sao giao diện dùng tiếng Anh?**
Để nhãn trên màn hình khớp chính xác với tên trường trong kho kết quả, đồng thời theo thói quen của công cụ vận hành.
