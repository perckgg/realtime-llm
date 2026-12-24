# Kịch bản trình bày bảo vệ Thực tập 2

Đề tài: Thẩm định cảnh báo và chẩn đoán sự cố trên hệ thống dịch vụ phân tán bằng mô hình ngôn ngữ lớn.

Thời lượng: 15 phút trình bày, sau đó 5 phút demo (lời nói ở mục “Phần demo”).

Bản đầy đủ khoảng 2.162 tiếng, 14:35 (tính 150 tiếng/phút), vừa khung 15 phút. Mốc thời gian tính theo bản đầy đủ; nếu tới slide 19 (Kết quả trên test, mốc 8:45) đã trễ quá 30 giây, dùng câu rút gọn cho slide 21, 22, 25, 28. Nếu bị rút xuống 10 phút, dùng toàn bộ bảng câu rút gọn ở cuối phần trình bày, còn khoảng 9:40.

Cấu trúc: bối cảnh → động cơ → mục tiêu, ý nghĩa, phạm vi → công trình liên quan → khoảng trống → bài toán → giải pháp → thí nghiệm sơ bộ → kết luận → kế hoạch → tài liệu tham khảo.

## Phần trình bày

### 1. Mở đầu · 0:00 → 0:15 (15 giây)

Kính chào Quý Thầy Cô trong hội đồng. Em là Nguyễn Văn Hoàng Khang, xin trình bày đề tài thẩm định cảnh báo và chẩn đoán sự cố bằng mô hình ngôn ngữ lớn.

### 2. Bối cảnh đề tài · 0:15 → 0:55 (40 giây)

Hãy hình dung chín giờ tối đêm sale 11.11 trên một sàn thương mại điện tử. Service thanh toán (payment) chậm vì nghẽn mạng; vài phút sau, các service frontend và checkout đồng loạt báo động. Bên cạnh đó ở cart và currency service cũng có cảnh báo nhưng chỉ là do truy cập tăng lên.

Và điều này dẫn đến một dev ops khi trực cần trả lời hai câu: cảnh báo nào là thật, và lỗi bắt đầu từ đâu? Đó là bối cảnh của đề tài. Bộ dữ liệu em dùng có đúng kiến trúc cửa hàng này.

### 3. Bối cảnh: thách thức và luồng tổng thể · 0:55 → 1:25 (30 giây)

Tình huống đó gói gọn ba khó khăn. Một, bộ phát hiện trên metric sinh quá nhiều báo giả — trên tập test của em là hơn ba nghìn bốn trăm. Hai, nhờ LLM xác nhận từng cảnh báo thì tốn kém, chậm, và LLM dễ gật đầu theo cảnh báo. Ba, kỹ sư cần biết lỗi gốc ở đâu. Hình bên phải là luồng xử lý em đề xuất.

### 4. Động cơ hình thành đề tài · 1:25 → 2:15 (50 giây)

Ở thực tập 1, qua các thí nghiệm, kiến trúc lai cho thấy LLM chỉ thẩm định đúng khi có log, trace làm ngữ cảnh. Từ kết quả này em có bài báo tại ICAETM 2026: mở rộng ngữ cảnh theo đồ thị phụ thuộc bắt được lỗi lan truyền như service thanh toán ở tình huống đầu, nhưng báo động giả tăng từ 7 lên 137 ca, và nguyên nhân gây ra mới chỉ là dựa trên phỏng đoán. Hệ thống cũng mới dừng ở phân loại, chưa chỉ ra service gốc. Đề tài này đi tiếp đúng hai chỗ đó: một, tìm ra vì sao LLM xác nhận nhầm, rồi hiệu chỉnh cách nó ra quyết định; hai, chỉ ra service gốc.

### 5. Mục tiêu, ý nghĩa, phạm vi · 2:15 → 3:00 (45 giây)

Mục tiêu của đề tài là đề xuất và kiểm chứng một giải pháp khép kín: thẩm định cảnh báo bằng LLM có hiệu chỉnh, rồi chẩn đoán nguyên nhân gốc, trên một nền tảng tái lập được.

Về thực tiễn, nó giúp giảm báo động giả, và ước lượng được chi phí gọi LLM trước khi triển khai. Về khoa học, nó chỉ ra cơ chế khiến LLM xác nhận nhầm khi mở rộng ngữ cảnh, và cho thấy cách quyết định trên bằng chứng quan trọng hơn lượng ngữ cảnh đưa vào.

Phạm vi: bộ dữ liệu công khai Nezha, chạy phát lại, một LLM cố định qua API.

### 6. Công trình liên quan · 3:00 → 3:40 (40 giây)

Đề tài nằm ở giao điểm của bảy hướng nghiên cứu. Các bộ phát hiện bất thường trên metric thì nhanh, nhưng chỉ nhìn tín hiệu số. Các hệ dùng LLM cho log và RCA thì mạnh, nhưng giả định sự cố đã được xác nhận, và tốn nhiều lượt gọi. Các kiến trúc lai dùng LLM làm giám khảo chưa nối với đồ thị phụ thuộc. Các phương pháp RCA theo đồ thị chỉ xếp hạng trên sự cố biết trước. Còn các nghiên cứu về thiên lệch của LLM chủ yếu cho bài toán hỏi đáp, chưa cho thẩm định cảnh báo.

### 7. Khoảng trống và định vị · 3:40 → 4:15 (35 giây)

Từ đó em rút ra bốn khoảng trống. Một, thiếu cầu nối giữa phát hiện nhanh và thẩm định chính xác trong ngân sách LLM. Hai, đánh đổi của ngữ cảnh đồ thị chưa được kiểm soát. Ba, thiếu cơ chế hiệu chỉnh theo bằng chứng, và thiếu kiểm định từng thành phần một cách nghiêm ngặt. Bốn, thẩm định và chẩn đoán còn tách rời.

Đề tài định vị ở đúng chỗ nối các mảnh này: CTAV đứng giữa bộ phát hiện và tác tử RCA.

### 8. Bài toán nghiên cứu · 4:15 → 4:50 (35 giây)

Bài toán phát biểu như sau. Đầu vào là các cửa sổ metric, log, trace cùng đồ thị phụ thuộc service. Với mỗi cửa sổ nghi vấn, hệ thống phải quyết định cảnh báo thật hay giả, kèm bằng chứng; rồi gom cảnh báo thật thành sự cố và chỉ ra service gốc. Ràng buộc: ít báo giả, giữ được recall, trong ngân sách lượt gọi hữu hạn.

Từ đó em đặt năm câu hỏi nghiên cứu với sáu giả thuyết, tất cả khóa trước khi mở tập test.

### 9. Giải pháp đề xuất · 4:50 → 5:05 (15 giây)

Giải pháp gồm bốn khâu. Isolation Forest lọc rẻ trên metric — chỉ cửa sổ nghi vấn mới phải gọi LLM. CTAV thẩm định từng cảnh báo. Tác tử RCA tìm service gốc. Và platform để theo dõi, tái lập.

### 10. Phương pháp CTAV · 5:05 → 5:40 (35 giây)

CTAV theo nguyên tắc: truy xuất rộng, quyết định chặt. Bước một lấy log, trace của service báo lỗi và các service cách hai bước gọi, chọn sáu bằng chứng tốt nhất. Bước hai, LLM chỉ được xác nhận khi trích dẫn hợp lệ và tự tin từ 0,8. Bước ba, quan trọng nhất — neo bằng chứng: trace được trích phải thật sự chậm hơn mức nền phân vị 90.

Hai thành phần khác của thiết kế ban đầu bị loại vì không giúp gì.

### 11. Truy xuất đồ thị · 5:40 → 6:10 (30 giây)

Đây là phần “truy xuất rộng”. Từ service phát cảnh báo, em lan ra hai bước gọi trên đồ thị và lấy log, trace trong tám phút trước và sau. Mỗi bằng chứng được chấm theo ba tiêu chí: gần trên đồ thị, khớp từ khóa, và gần thời điểm cảnh báo. Sáu bằng chứng điểm cao nhất được đưa cho LLM. Cách này em kế thừa từ bài báo ICAETM.

### 12. Luồng quyết định của CTAV · 6:10 → 6:30 (20 giây)

Đây là phần “quyết định chặt”. Một cảnh báo phải qua lần lượt ba cửa: có trích dẫn hợp lệ, độ tin cậy từ 0,8, và bằng chứng thật sự bất thường. Trượt cửa nào thì bị hạ ở cửa đó. Các bước này chạy trên kết quả đã lưu, không gọi lại LLM.

### 13. Tác tử RCA · 6:30 → 6:45 (15 giây)

Tác tử RCA gom cảnh báo gần nhau thành sự cố, lan truyền ngược trên đồ thị để chọn service gốc, rồi sinh báo cáo chẩn đoán JSON có kiểm duyệt — 38 trên 38 báo cáo hợp lệ.

### 14. Platform điều hành · 6:45 → 7:05 (20 giây)

Khâu cuối là platform bảy màn hình, theo đúng việc của kỹ sư trực trong đêm sale lúc đầu: nhìn toàn cảnh, lọc cảnh báo, xem vì sao giữ hay hạ, rồi lần ra service gốc. Tất cả chạy từ cache, tái lập được.

### 15. Platform: chi tiết cảnh báo và sự cố · 7:05 → 7:20 (15 giây)

Bên trái là chi tiết một cảnh báo: kỹ sư thấy vì sao nó bị hạ. Bên phải là chi tiết một sự cố: service gốc và đường lan truyền trên đồ thị.

### 16. Thí nghiệm: bộ dữ liệu Nezha · 7:20 → 7:50 (30 giây)

Thí nghiệm dùng bộ dữ liệu công khai Nezha, thu metric, log, trace từ hai hệ microservice là OnlineBoutique và TrainTicket, có tiêm lỗi nên biết sẵn service gốc: 101 lần tiêm, gần 96 nghìn cửa sổ, 56 service.

Hai điều cần lưu ý: lỗi rất hiếm, khoảng 1 cửa sổ lỗi trên 135 cửa sổ bình thường; và log, trace chỉ được lưu quanh lúc có lỗi — điều này quyết định cách chấm ở slide tiếp theo.

### 17. Thí nghiệm: giao thức · 7:50 → 8:20 (30 giây)

Em chia dev, val, test theo từng đợt tiêm lỗi, có vùng đệm để chống rò rỉ. Chỉ chấm trên cửa sổ có log và trace, vì bộ dữ liệu chỉ lưu log, trace quanh lúc có lỗi — nếu chấm cả cửa sổ trống, hệ thống chỉ cần thấy có log là đoán đúng, điểm số sẽ đẹp giả. Mọi lời gọi LLM được cache nên tái lập được.

### 18. Thí nghiệm: cơ chế báo giả · 8:20 → 8:45 (25 giây)

Thí nghiệm đầu tiên tìm nguyên nhân báo giả. Giữ nguyên cửa sổ, chỉ đổi loại bằng chứng: trace của service lân cận gây nhầm khoảng 28%; còn trace của chính service báo lỗi, sát thời điểm cảnh báo, gây nhầm tới 61%. LLM cứ thấy hoạt động gần lúc cảnh báo là xác nhận — đó là lý do có bước neo bằng chứng.

### 19. Thí nghiệm: kết quả trên test · 8:45 → 9:15 (30 giây)

Trên tập test niêm phong, chạy đúng một lần. So với BM25, truy xuất đồ thị tăng recall khoảng 18 điểm phần trăm nhưng báo giả cũng tăng — hiện tượng của bài báo được tái lập.

CTAV loại 94,8% báo giả, đạt tỷ lệ báo giả thấp nhất, 0,55%. Nhưng em nói thẳng: recall chỉ còn 4%, F1 thấp hơn BM25. CTAV lọc rất sạch, nhưng lọc quá tay.

### 20. Thí nghiệm: phễu CTAV · 9:15 → 9:40 (25 giây)

Phễu này cho thấy vì sao CTAV truy xuất rộng rồi quyết định chặt. Truy xuất rộng giữ được 96 lỗi thật, trong khi BM25 chỉ được 34, nhưng kéo theo 1.235 báo giả. Quyết định chặt đưa 1.235 báo giả xuống còn 64. Cái giá là mất thêm 82 cảnh báo đúng, phần lớn ở service chưa có mức nền.

### 21. Thí nghiệm: kiểm định loại trừ và ngưỡng trượt · 9:40 → 10:55 (75 giây)

Để biết phần nào của CTAV thật sự cần, em bỏ hoặc thêm từng phần một. Bỏ neo bằng chứng, báo giả tăng từ 64 lên 1.235. Thêm lại ngưỡng theo nguồn thì kết quả không đổi; thêm định tuyến hai tầng thì tốn hơn mà F1 không tăng. Vì vậy em giữ neo bằng chứng và loại hai phần kia.

Dòng cuối là ngưỡng trượt. CTAV hiện dùng ngưỡng tĩnh: mức nền học một lần từ tập dev rồi giữ nguyên, nên service nào thiếu dữ liệu trong dev thì không có mức để so, và cảnh báo thường bị loại. Ngưỡng trượt thì khác: với mỗi cảnh báo, hệ thống lấy 60 phút trace ngay trước đó để tính lại phân vị 90. Khung 60 phút này trôi theo thời gian, nên gọi là trượt. Nó không cần nhãn, và hơn 90% bằng chứng có mức nền để so.

Nhờ vậy F1 tăng từ 0,066 lên 0,120, đổi lại báo giả tăng từ 64 lên 391. Đây là kết quả ngoài đăng ký, nên em chỉ xem là hướng cải tiến cho giai đoạn sau.

### 22. Thí nghiệm: kết quả tác tử RCA · 10:55 → 11:35 (40 giây)

Với tác tử RCA, trên test, tỷ lệ đúng service gốc ở hạng 1 là 0,471 — chỉ bằng baseline, nên không vế nào trong bốn tiêu chí đăng ký đạt. Phần chạy ổn định là báo cáo chẩn đoán: 38 trên 38 JSON hợp lệ.

Cột bên phải là phân tích độ nhạy, ngoài đăng ký: cho nhiều cảnh báo vào hơn bằng ngưỡng trượt, số cảnh báo lên 438 nhưng hạng 1 chỉ còn 0,208. Tức là thêm cảnh báo thôi chưa đủ để tìm đúng gốc; nguyên nhân em phân tích ngay sau phần kiểm định.

### 23. Thí nghiệm: kết luận kiểm định · 11:35 → 11:55 (20 giây)

Ba giả thuyết được chấp nhận: đánh đổi của đồ thị, neo bằng chứng là cần thiết, và hiệu quả khi ít lượt gọi. Cơ chế xác nhận nhầm đạt một phần. Giả thuyết chính về CTAV và giả thuyết về RCA không đạt — em giữ nguyên theo tiêu chí đã đăng ký.

### 24. Thí nghiệm: phân tích lỗi · 11:55 → 12:25 (30 giây)

Nguyên nhân đo được rõ. 32 trên 42 service của test không có mức nền từ dev, nên CTAV loại luôn cảnh báo đúng ở nhóm này. 128 lỗi bị LLM bác vì bằng chứng bất thường không nằm ở đầu. Và 29 trên 50 lần tiêm lỗi không có cảnh báo nào tới tác tử RCA.

Thay mức nền tĩnh bằng mức nền trượt 60 phút, F1 tăng gần gấp đôi — nền móng cho giai đoạn sau.

### 25. Thí nghiệm: tính hợp lệ và chi phí · 12:25 → 13:05 (40 giây)

Trước khi kết luận, em nêu các mối đe dọa tính hợp lệ. Ba rủi ro đã được kiểm soát: rò rỉ dữ liệu — chia theo đợt tiêm, có vùng đệm, test chạy một lần; tinh chỉnh sau khi xem kết quả — giả thuyết khóa trước khi mở test, kết quả âm em vẫn báo cáo nguyên văn; và điểm đẹp giả do cửa sổ thiếu dữ liệu.

Hai giới hạn còn lại là chỉ một bộ dữ liệu, một LLM, và mẫu RCA nhỏ. Toàn bộ thực nghiệm tốn khoảng 35 đô, phân tích lại 0 đồng nhờ cache.

### 26. Kết luận · 13:05 → 13:25 (20 giây)

Kết luận lại: với LLM thẩm định cảnh báo, cách quyết định trên bằng chứng quan trọng hơn lượng ngữ cảnh đưa vào. Đề tài có bốn đóng góp, và phần truy xuất đồ thị đã được công bố tại ICAETM 2026. Hạn chế chính là ngưỡng nền tĩnh và RCA mới lan truyền một bước.

### 27. Kế hoạch thực hiện · 13:25 → 13:45 (20 giây)

Kế hoạch Đồ án tốt nghiệp đi thẳng vào các hạn chế đó. Trọng tâm là neo bằng chứng trực tuyến với mức nền trượt, kèm xếp hạng lại ngữ cảnh. Thêm cổng lọc trước LLM để giảm lượt gọi, RCA lan truyền nhiều bước, và kiểm lại toàn bộ trên một testbed mới.

### 28. Lộ trình 20 tuần · 13:45 → 14:10 (25 giây)

Lộ trình 20 tuần, năm giai đoạn, mỗi giai đoạn có cổng nghiệm thu: đóng gói lõi và dựng testbed OpenTelemetry Demo; chuyển sang luồng trực tuyến; hiện thực cải tiến và khóa cấu hình; chạy test mới đúng một lần, có hai người chấm mù; rồi hoàn thiện báo cáo. Ngân sách API dự kiến 18 đến 30 đô.

### 29. Tài liệu tham khảo · 14:10 → 14:15 (5 giây)

Đây là các tài liệu tham khảo chính; danh mục đầy đủ có trong báo cáo.

### 30–32. Tài liệu tham khảo (tiếp) · 14:15 → 14:20 (5 giây)

*(Bấm qua ba slide, không đọc.)*

### 33. Cảm ơn · 14:20 → 14:35 (15 giây)

Quay lại đêm sale lúc đầu: em hướng tới để kỹ sư trực nhận ít cảnh báo hơn, đúng hơn, và được chỉ thẳng tới service gốc. Em cảm ơn Quý Thầy Cô đã lắng nghe.

### Câu rút gọn khi thiếu giờ

Thay lời nói của các slide dưới đây bằng câu trong bảng; các slide khác giữ nguyên.

| Slide | Chỉ nói |
|---|---|
| 3 · Bối cảnh: thách thức và luồng tổng thể | Tình huống đó có ba khó khăn: quá nhiều báo giả, gọi LLM cho mọi cảnh báo thì tốn kém, và khó tìm lỗi gốc. |
| 5 · Mục tiêu, ý nghĩa, phạm vi | Mục tiêu là một giải pháp khép kín: thẩm định cảnh báo bằng LLM có hiệu chỉnh, rồi chẩn đoán nguyên nhân gốc. Phạm vi: bộ dữ liệu công khai Nezha, chạy phát lại, một LLM cố định qua API. |
| 6 · Công trình liên quan | Các nghiên cứu hiện có hoặc phát hiện nhanh nhưng chỉ nhìn metric, hoặc dùng LLM mạnh nhưng giả định sự cố đã được xác nhận. Trong các công trình em khảo sát, chưa hướng nào nối thẩm định cảnh báo với đồ thị phụ thuộc và chẩn đoán. |
| 8 · Bài toán nghiên cứu | Bài toán: với mỗi cửa sổ nghi vấn, quyết định cảnh báo thật hay giả kèm bằng chứng, rồi chỉ ra service gốc. Em đặt năm câu hỏi nghiên cứu với sáu giả thuyết, khóa trước khi mở tập test. |
| 11 · Truy xuất đồ thị | Từ service phát cảnh báo, em lan ra hai bước gọi, chấm điểm từng bằng chứng, rồi đưa sáu cái tốt nhất cho LLM. |
| 12 · Luồng quyết định của CTAV | Một cảnh báo phải qua ba cửa: trích dẫn hợp lệ, độ tin cậy từ 0,8, và bằng chứng thật sự bất thường. |
| 14 · Platform điều hành | Khâu cuối là platform bảy màn hình, chạy từ cache nên tái lập được. |
| 15 · Platform: chi tiết cảnh báo và sự cố | Đây là màn hình chi tiết của một cảnh báo và một sự cố. |
| 16 · Thí nghiệm: bộ dữ liệu Nezha | Thí nghiệm dùng bộ dữ liệu công khai Nezha: hai hệ microservice, 101 lần tiêm lỗi. Lỗi rất hiếm, và log, trace chỉ được lưu quanh lúc có lỗi. |
| 21 · Thí nghiệm: kiểm định loại trừ và ngưỡng trượt | Bỏ neo bằng chứng thì báo giả tăng từ 64 lên 1.235; hai thành phần kia không giúp gì nên em loại. Dòng cuối là ngưỡng trượt: tính lại mức nền từ 60 phút ngay trước mỗi cảnh báo, nhờ vậy F1 tăng gần gấp đôi. |
| 22 · Thí nghiệm: kết quả tác tử RCA | Với tác tử RCA, tỷ lệ đúng service gốc ở hạng 1 là 0,471, chỉ bằng baseline, nên không đạt tiêu chí. Báo cáo chẩn đoán thì ổn định: 38 trên 38 JSON hợp lệ. |
| 25 · Thí nghiệm: tính hợp lệ và chi phí | Rò rỉ dữ liệu và tinh chỉnh sau khi xem kết quả đã được kiểm soát. Giới hạn còn lại là một bộ dữ liệu, một LLM, và mẫu RCA nhỏ. |
| 28 · Lộ trình 20 tuần | Lộ trình 20 tuần, năm giai đoạn, mỗi giai đoạn có cổng nghiệm thu; test mới chỉ chạy đúng một lần. |

## Phần demo

Chạy ngay sau slide 33. Khoảng 460 tiếng, cộng thời gian bấm chuột là 4:05, vừa khung 5 phút. Mốc thời gian tính riêng từ lúc bắt đầu demo. Chuẩn bị máy theo Phần D của `ChecklistVaCauHoi_BaoVe.md`.

### Mở đầu demo · 0:00 → 0:20 (20 giây)

- *Thao tác:* Mở sẵn trang Operations, luồng `pipeline_test_v2`.

Sau đây em xin demo platform. Đây là dữ liệu của tập test, chạy lại hoàn toàn từ cache: không gọi LLM, không cần mạng, và mọi con số khớp với báo cáo.

### Bước 1 · Toàn cảnh và dòng cảnh báo · 0:20 → 1:15 (55 giây)

- *Thao tác:* Chỉ bốn thẻ số ở hàng trên, rồi đồ thị phụ thuộc.
- *Thao tác:* Sang **Alert Stream**, bật **Eval Overlay**, bấm **Next Confirmed Alert** một lần.

Đây là màn hình đầu tiên kỹ sư trực nhìn thấy: 56 service và các đường gọi giữa chúng. Từ 13.699 cửa sổ nghi vấn, hệ thống giữ lại 78 cảnh báo trên 5 service, rồi gom thành 38 sự cố.

Còn đây là dòng cảnh báo theo thời gian. Em nhảy tới cảnh báo được xác nhận kế tiếp. Đường đậm là lỗi thật theo nhãn. Có những đỉnh lỗi không có cảnh báo nào bên dưới: đó là nhóm service thiếu mức nền mà em vừa phân tích.

### Bước 2 · Một báo giả bị chặn · 1:15 → 2:10 (55 giây)

- *Thao tác:* **Guided Scenarios**, kịch bản 2 (`productcatalogservice`).
- *Thao tác:* Chỉ lần lượt: điểm bất thường, lời giải thích của LLM, bảng ba quy tắc.

Đây là một báo giả, trên service danh mục sản phẩm. Cửa sổ này thực ra bình thường, nhưng điểm bất thường lên tới 0,99, và LLM xác nhận là sự cố với độ tin cậy 0,9. Nó dẫn ra hai trace của chính service này và nói độ trễ tăng.

Nhìn vào ba cửa kiểm tra: trích dẫn hợp lệ, qua. Độ tin cậy trên 0,8, qua. Tới neo bằng chứng thì bị hạ, vì cả hai trace đều nằm dưới mức nền, tức là không chậm bất thường. Đây chính là kiểu xác nhận nhầm em đã trình bày, và cách CTAV chặn nó.

### Bước 3 · Một lỗi thật được giữ · 2:10 → 2:50 (40 giây)

- *Thao tác:* **Guided Scenarios**, kịch bản 3 (`cartservice`).
- *Thao tác:* Chỉ bảng ba quy tắc, rồi trace `CartService/GetCart`.

Neo bằng chứng không chỉ để chặn. Đây là một lỗi nghẽn mạng thật trên service giỏ hàng. Cũng cửa sổ này, khi tìm bằng chứng theo từ khóa, LLM chỉ thấy trace bình thường nên bỏ qua. CTAV lấy được một trace đọc giỏ hàng vượt mức nền, nên cảnh báo qua cả ba cửa và được giữ.

Trên test chỉ có hai ca như vậy, nên em xem đây là ca minh họa, không phải bằng chứng thống kê.

### Bước 4 · Từ cảnh báo tới service gốc · 2:50 → 3:55 (65 giây)

- *Thao tác:* **Guided Scenarios**, kịch bản 4 (`inc-46289ea526eaa3f3`).
- *Thao tác:* Chỉ hai dải vàng **trước tiên**, rồi thẻ ba bước, đồ thị, báo cáo bên phải.

Cuối cùng là một sự cố lan truyền. Em nói trước: ca này lấy từ luồng ngoài đăng ký, dùng ngưỡng trượt, như hai dải vàng phía trên ghi rõ, vì ở luồng chính thức mọi sự cố đều chỉ có một service.

Ba cảnh báo trong vòng một phút được gom lại. Service đặt vé gọi service dữ liệu cơ bản, nên phiếu dồn về service bị gọi, và kết quả đúng với nhãn. Ba bước này không dùng LLM; LLM chỉ viết báo cáo bên phải, có trích trace và gợi ý xử lý.

Ca này cho thấy cơ chế chạy đúng khi đủ cảnh báo, nhưng không thay đổi kết luận: tác tử RCA chưa vượt baseline.

### Chốt demo · 3:55 → 4:05 (10 giây)

- *Thao tác:* Để nguyên màn hình cuối.

Phần demo của em đến đây là hết. Bảng kiểm định đầy đủ cũng có trên platform, em sẽ mở nếu Quý Thầy Cô cần. Em xin nhận câu hỏi.

### Khi có trục trặc

- Quá 15 giây mà trang chưa lên: quay về slide 14, 15 và nói bước 2, bước 4 trên ảnh chụp.
- Thiếu giờ: bỏ bước 3, nói luôn sang bước 4.
- Không nói “nhờ service lân cận mà bắt được lỗi” ở bước 3, dù tiêu đề kịch bản trên màn hình ghi “Topology Context Rescue”: trace quyết định nằm ở chính service giỏ hàng.
- Màn hình bước 3 không hiện kết quả của BM25, chỉ nói bằng lời.
- Nếu bị hỏi vì sao thẻ ghi 96,6% còn slide ghi 94,8%: thẻ tính trên mọi cảnh báo LLM đã xác nhận bị hạ (2.223 trên 2.301), kể cả cảnh báo đúng và cửa sổ không có log, trace; slide chỉ tính báo giả bị neo bằng chứng loại (1.171 trên 1.235).

## Câu hỏi dự kiến

Mỗi câu trả lời 15–30 giây; số trong ngoặc là slide để mở kèm (từ 34 trở đi là phụ lục).

**Chỉ dùng bộ phát hiện có F1 0,112, cao hơn CTAV — vậy CTAV có ích gì?** (slide 37, 38)

Bộ phát hiện có recall cao vì giữ mọi cửa sổ nghi vấn, nhưng kèm 3.435 báo giả — kỹ sư trực không dùng được. CTAV đưa báo giả xuống còn 64. Vấn đề của CTAV là recall, và em đã chỉ ra nguyên nhân cụ thể.

**Thấy test kém, sao em không chỉnh lại cấu hình?** (slide 42, 25)

Vì tiêu chí đã khóa trước khi mở test. Chỉnh sau khi xem test là tinh chỉnh hậu nghiệm, con số sẽ không còn đáng tin. Hướng sửa (mức nền trượt) em ghi rõ là ngoài đăng ký và sẽ kiểm định lại trên test mới ở Đồ án tốt nghiệp.

**Mức nền trượt 60 phút có dùng thông tin của tập test không?** (slide 21)

Không dùng nhãn lỗi, chỉ dùng chính dữ liệu trace. Dù vậy em vẫn coi đây là kết quả ngoài đăng ký, không dùng để đổi kết luận của giả thuyết chính.

**Vì sao chọn phân vị 90?** (slide 12)

Chọn trên tập dev, không nhìn test. Mỗi cặp service–thao tác cần ít nhất 30 span sạch mới có ngưỡng — đây cũng là lý do nhiều service của test thiếu ngưỡng.

**Vì sao chọn sáu bằng chứng mà không phải số khác?** (slide 10, 11)

Số 6 em kế thừa từ Thực tập 1: ở đó tăng từ 6 lên 10 bằng chứng cho kết quả y hệt (F1 0,3429) mà tốn token hơn. Em giữ cố định 6 để tái lập được bài báo và để BM25 với truy xuất đồ thị so sánh công bằng; tham số khóa trước khi mở test, ngữ cảnh giới hạn khoảng 4.000 token mỗi lượt gọi. Phân tích lỗi cũng cho thấy vấn đề không nằm ở số lượng: 128 ca LLM bác dù đã có đủ 6 bằng chứng, vì bằng chứng bất thường không được xếp lên đầu. Em chưa quét k một cách hệ thống — Đồ án tốt nghiệp sẽ xếp hạng lại ngữ cảnh và khảo sát lại con số này.

**Vì sao bỏ hai thành phần của thiết kế ban đầu?** (slide 36, 21)

Ngưỡng theo nguồn bằng chứng không chặn thêm ca nào ngoài những gì neo bằng chứng đã chặn (McNemar p = 1,000). Định tuyến hai tầng làm chi phí tăng từ 8,16 lên 13,56 USD, thêm 4 báo giả, F1 không tăng.

**Vì sao giả thuyết về cơ chế xác nhận nhầm chỉ đạt một phần?** (slide 39)

Trace sát thời điểm cảnh báo làm tăng xác nhận trên cả cửa sổ bình thường lẫn cửa sổ lỗi, nên đặc trưng này không tách sạch hai nhãn.

**Vì sao RCA không vượt baseline?** (slide 22)

Nút thắt nằm ở đầu vào: 29/50 lần tiêm lỗi không có cảnh báo nào tới tác tử, service gốc hiếm khi tự phát cảnh báo. Cỡ mẫu cũng nhỏ, 17 sự cố có nhãn. Đồ án tốt nghiệp sẽ dùng cả trace bất thường của service chưa cảnh báo.

**Lan truyền ngược 1 bước có xử lý được trường hợp service ở giữa im lặng không?** (slide 13, 22)

Cấu hình hiện tại chưa xử lý trường hợp này. Em đã thử tính thêm cả service mà bộ phát hiện đánh dấu nghi vấn, nhưng trên val không cải thiện Hit@1 có ý nghĩa thống kê nên không giữ — và nó vẫn chỉ nhìn một bước. Trên tập test, trường hợp service ở giữa im lặng chiếm 2 trong 9 ca đoán sai; nguyên nhân lớn hơn là service gốc không phát cảnh báo, chiếm 7 trên 9. Đồ án tốt nghiệp sẽ lan truyền nhiều bước, hai chiều, và dùng trace bất thường của cả service chưa cảnh báo.

**Chi phí thực nghiệm bao nhiêu?** (slide 25)

Lượt chạy test tốn 15,85 USD, cả chiến dịch khoảng 35,53 USD, quy đổi theo token. Mọi phân tích lại đều 0 USD nhờ cache.

**Chỉ một bộ dữ liệu, một LLM — kết quả có tổng quát không?** (slide 25, 34)

Đó là giới hạn em đã nêu trong báo cáo. Đồ án tốt nghiệp sẽ kiểm lại trên testbed OpenTelemetry Demo, và trên LLM khác họ nếu đủ ngân sách.

**Các mức cho phép trong giả thuyết mới là bao nhiêu?** (slide 34)

Chưa chốt. Các mức này sẽ khóa ở tuần 11, sau khi thử trên val và trước khi mở test mới — đúng kỷ luật như Thực tập 2.

**Bài báo và đề tài khác nhau thế nào?** (slide 35, 11)

Bài báo là khảo sát bước đầu trên 500 cửa sổ mẫu và đề xuất hướng hiệu chỉnh. Đề tài hiện thực các hướng đó, kiểm định bằng thí nghiệm loại trừ trên test độc lập, và bổ sung tác tử RCA cùng platform.

**Đề tài khác gì các hệ thống AIOps thương mại?** (slide 35)

Datadog, Dynatrace, PagerDuty đã có gom cảnh báo và tác tử điều tra AI, nhưng là hộp đen — không kiểm định độc lập được tác động lên báo giả. Đề tài là nền tảng mở, tái lập từ cache, đo được từng thành phần.
