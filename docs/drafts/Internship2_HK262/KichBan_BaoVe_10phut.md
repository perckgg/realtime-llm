# Kịch bản trình bày bảo vệ Thực tập 2 (10 phút)

Đề tài: Thẩm định cảnh báo và chẩn đoán sự cố trên hệ thống dịch vụ phân tán bằng mô hình ngôn ngữ lớn.

Tổng khoảng 1.500 tiếng, nhịp nói vừa phải (~150 tiếng/phút). Mốc thời gian là thời điểm kết thúc slide; nếu trễ quá 15 giây ở slide 11 (Kết quả), rút gọn slide 14–15 (Platform, Đóng góp).

## Phần trình bày

### 1. Mở đầu · 0:00 → 0:15 (15 giây)

Kính chào Quý Thầy Cô trong hội đồng. Em là Nguyễn Văn Hoàng Khang, xin trình bày đề tài thẩm định cảnh báo và chẩn đoán sự cố bằng mô hình ngôn ngữ lớn. Em xin bắt đầu bằng một tình huống quen thuộc.

### 2. Tình huống: đêm sale 11.11 · 0:15 → 0:50 (35 giây)

Hãy hình dung chín giờ tối đêm sale 11.11 trên một sàn thương mại điện tử. Service thanh toán bắt đầu chậm vì nghẽn mạng. Vài phút sau, frontend và checkout đồng loạt báo đỏ, vì chúng phải chờ thanh toán. Cùng lúc, giỏ hàng và quy đổi tiền tệ cũng báo — nhưng chỉ vì lượng truy cập tăng vọt, không hề có lỗi.

Kỹ sư trực lúc đó chỉ cần trả lời hai câu: cảnh báo nào là thật, và lỗi bắt đầu từ đâu? Đó chính là hai bài toán của đề tài. Và cửa hàng trực tuyến OnlineBoutique trong bộ dữ liệu em dùng có đúng kiến trúc như vậy.

### 3. Bối cảnh · 0:50 → 1:20 (30 giây)

Tình huống đó gói gọn ba khó khăn. Một, bộ phát hiện trên metric sinh quá nhiều báo giả — trên tập test của em là hơn ba nghìn bốn trăm. Hai, nhờ LLM xác nhận từng cảnh báo thì tốn kém, chậm, và LLM dễ gật đầu theo cảnh báo. Ba, kỹ sư cần biết lỗi gốc ở đâu.

Nên mục tiêu của em là một nền tảng khép kín: thẩm định cảnh báo bằng LLM có hiệu chỉnh, rồi chẩn đoán nguyên nhân gốc.

### 4. Hiện tượng xuất phát · 1:20 → 1:55 (35 giây)

Điểm xuất phát là bài báo của em tại ICAETM 2026. Chỉ tìm log theo từ khóa ở service báo lỗi thì LLM thấy ít bằng chứng, hay bác bỏ. Mở rộng sang service lân cận trên đồ thị thì bắt thêm được lỗi lan truyền — như ca thanh toán vừa rồi — nhưng báo giả tăng từ 7 lên 137 ca.

Vậy: vì sao LLM xác nhận nhầm, và sửa thế nào mà không mất phần lỗi bắt thêm được?

### 5. Câu hỏi nghiên cứu · 1:55 → 2:30 (35 giây)

Từ đó em đặt năm câu hỏi nghiên cứu, ứng với sáu giả thuyết. Giả thuyết chính là: CTAV giảm được báo giả mà vẫn giữ được recall.

Điều em muốn nhấn mạnh là kỷ luật đánh giá: mọi tiêu chí được khóa trong kho mã trước khi em chạm vào tập test, và tập test chỉ chạy đúng một lần. Nên lát nữa, giả thuyết nào không đạt, em cũng báo cáo đúng như vậy.

### 6. Kiến trúc · 2:30 → 3:05 (35 giây)

Kiến trúc gồm bốn khâu. Đầu tiên, Isolation Forest quét metric và đánh dấu các cửa sổ nghi vấn — đây là lớp lọc rẻ, chỉ cửa sổ nghi vấn mới phải gọi LLM. Thứ hai là CTAV, đóng góp chính, thẩm định từng cảnh báo. Thứ ba, tác tử RCA nhận cảnh báo đã thẩm định để tìm service gốc. Cuối cùng là platform để kỹ sư theo dõi và tái lập kết quả.

### 7. Phương pháp CTAV · 3:05 → 3:55 (50 giây)

CTAV theo một nguyên tắc: truy xuất rộng, nhưng quyết định chặt.

Bước một, em giữ lợi thế của đồ thị: lấy log và trace của service báo lỗi và các service cách nó hai bước gọi, trong khoảng tám phút, rồi chọn ra sáu bằng chứng liên quan nhất.

Bước hai, LLM chỉ được xác nhận khi trích dẫn bằng chứng hợp lệ và tự tin từ 0,8 trở lên.

Bước ba, quan trọng nhất — neo bằng chứng: trace mà LLM trích ra phải thực sự chậm bất thường, tức là vượt mức nền phân vị 90. Không đạt thì hạ cảnh báo.

Thiết kế ban đầu còn hai thành phần nữa, nhưng thí nghiệm loại trừ cho thấy chúng không giúp gì, nên em đã bỏ.

### 8. Tác tử RCA · 3:55 → 4:20 (25 giây)

Tác tử RCA làm ba việc. Gom các cảnh báo gần nhau trong 180 giây thành một sự cố. Lan truyền ngược trên đồ thị gọi dịch vụ để bỏ phiếu chọn service gốc. Rồi nhờ LLM viết báo cáo chẩn đoán dạng JSON, có bộ kiểm duyệt — trên test, 38 trên 38 báo cáo đều hợp lệ.

### 9. Giao thức đánh giá · 4:20 → 4:50 (30 giây)

Dữ liệu là bộ Nezha, gồm hai hệ thống microservice. Em chia dev, val, test theo từng đợt tiêm lỗi, có vùng đệm mười phút để không rò rỉ. Nezha chỉ lưu log và trace quanh thời điểm lỗi, nên một mô hình có thể “thắng giả” nhờ bác hết cửa sổ thiếu dữ liệu — vì vậy em chỉ chấm trên cửa sổ có telemetry. Mọi lời gọi LLM đều được cache để tái lập.

### 10. Cơ chế báo giả · 4:50 → 5:30 (40 giây)

Trước khi sửa, em cần biết LLM nhầm vì đâu. Em làm thí nghiệm can thiệp: giữ nguyên cửa sổ, chỉ thay loại bằng chứng đưa cho LLM.

Kết quả khá bất ngờ. Trace của service lân cận chỉ gây xác nhận nhầm khoảng 28%. Thủ phạm thật là trace của chính service đang báo lỗi, sát thời điểm cảnh báo: tỷ lệ nhầm lên tới 61%. Tức là LLM cứ thấy có hoạt động gần lúc cảnh báo là xác nhận, dù đó chỉ là hoạt động bình thường. Đây chính là lý do em thiết kế bước neo bằng chứng.

### 11. Kết quả trên test · 5:30 → 6:20 (50 giây)

Đây là kết quả chạy một lần trên tập test niêm phong.

Thứ nhất, hiện tượng của bài báo được tái lập: so với BM25, truy xuất đồ thị tăng recall khoảng 18 điểm phần trăm, nhưng báo giả cũng tăng theo — khác biệt có ý nghĩa thống kê.

Thứ hai, CTAV loại được 94,8% báo giả của truy xuất đồ thị, và có tỷ lệ báo giả thấp nhất, chỉ 0,55%.

Nhưng em nói thẳng: recall của CTAV chỉ còn 4%, bắt đúng 14 lỗi, F1 thấp hơn BM25. Tức là CTAV lọc rất sạch, nhưng lọc quá tay.

### 12. Kết luận giả thuyết · 6:20 → 6:50 (30 giây)

Tổng kết lại: ba giả thuyết được chấp nhận — đồ thị đúng là có đánh đổi, neo bằng chứng là thành phần cần thiết, và CTAV hiệu quả khi ít lượt gọi. Cơ chế xác nhận nhầm đạt một phần. Còn giả thuyết chính về CTAV, và giả thuyết về tác tử RCA, thì không đạt. Em giữ nguyên các kết luận này theo đúng tiêu chí đã đăng ký, không chỉnh lại sau khi thấy kết quả. Slide tiếp theo em giải thích vì sao.

### 13. Phân tích lỗi · 6:50 → 7:35 (45 giây)

Có ba nguyên nhân, và đều đo được.

Một: neo bằng chứng cần mức nền học từ tập dev, nhưng 32 trên 42 service của tập test không có mức nền đó. Ở nhóm này, CTAV loại luôn cả cảnh báo đúng.

Hai: 128 lỗi bị LLM bác dù đủ ngữ cảnh, vì bằng chứng bất thường không được xếp lên đầu.

Ba: với RCA, 29 trên 50 lần tiêm lỗi không có cảnh báo nào tới được tác tử, nên không có gì để chẩn đoán.

Tin tốt là: chỉ cần thay mức nền tĩnh bằng mức nền trượt 60 phút, F1 tăng gần gấp đôi, từ 0,066 lên 0,120. Đây là phân tích ngoài đăng ký, nhưng là nền móng cho giai đoạn sau.

### 14. Platform · 7:35 → 7:55 (20 giây)

Toàn bộ pipeline được đóng gói thành platform bảy màn hình, theo đúng việc của kỹ sư trực trong đêm sale lúc đầu: nhìn toàn cảnh, lọc cảnh báo, xem vì sao giữ hay hạ, rồi lần ra service gốc. Tất cả chạy từ cache, tái lập được.

### 15. Đóng góp · 7:55 → 8:15 (20 giây)

Tóm lại có bốn đóng góp: giao thức đánh giá nghiêm ngặt; cơ chế khiến LLM xác nhận nhầm; phương pháp CTAV cùng kiểm định loại trừ; và tác tử RCA kèm platform. Phần truy xuất đồ thị đã công bố tại ICAETM 2026.

### 16. Kế hoạch Đồ án tốt nghiệp · 8:15 → 9:00 (45 giây)

Từ các nút thắt đã đo được, em lên kế hoạch cho Đồ án tốt nghiệp — mỗi nút thắt ứng với một hướng cải tiến.

Trọng tâm là đưa neo bằng chứng lên chạy trực tuyến, với mức nền trượt theo từng service và thao tác, có cơ chế chống nhiễu khi lỗi kéo dài; đồng thời xếp hạng lại ngữ cảnh để đưa bằng chứng bất thường lên đầu.

Bên cạnh đó là cổng lọc trước LLM để giảm lượt gọi, RCA lan truyền nhiều bước, và kiểm lại toàn bộ trên một testbed mới, độc lập với Nezha.

### 17. Lộ trình 20 tuần · 9:00 → 9:45 (45 giây)

Lộ trình kéo dài 20 tuần, chia năm pha, mỗi pha kết thúc bằng một cổng nghiệm thu.

Pha một, đóng gói lõi, khớp 100% kết quả hiện tại, và dựng testbed OpenTelemetry Demo — cũng là một cửa hàng trực tuyến. Pha hai, chuyển sang xử lý luồng trực tuyến. Pha ba, hiện thực các cải tiến, thử trên val, rồi khóa cấu hình và tiêu chí trước khi mở test. Pha bốn, chạy test mới đúng một lần, có hai người chấm mù. Pha năm, hoàn thiện báo cáo và tái lập.

Ngân sách API dự kiến từ 18 đến 30 đô.

### 18. Cảm ơn · 9:45 → 10:00 (15 giây)

Quay lại đêm sale lúc đầu: điều em hướng tới là kỹ sư trực nhận ít cảnh báo hơn, đúng hơn, và được chỉ thẳng tới service gốc. Em cảm ơn Quý Thầy Cô đã lắng nghe, và mong nhận được câu hỏi, góp ý của hội đồng.

## Câu hỏi dự kiến

Mỗi câu trả lời 15–30 giây; số trong ngoặc là slide phụ lục để mở kèm.

**Chỉ dùng bộ phát hiện có F1 0,112, cao hơn CTAV — vậy CTAV có ích gì?** (slide 26, 27)

Bộ phát hiện có recall cao vì giữ mọi cửa sổ nghi vấn, nhưng kèm 3.435 báo giả — kỹ sư trực không dùng được. CTAV đưa báo giả xuống còn 64. Vấn đề của CTAV là recall, và em đã chỉ ra nguyên nhân cụ thể.

**Thấy test kém, sao em không chỉnh lại cấu hình?** (slide 31, 34)

Vì tiêu chí đã khóa trước khi mở test. Chỉnh sau khi xem test là tinh chỉnh hậu nghiệm, con số sẽ không còn đáng tin. Hướng sửa (mức nền trượt) em ghi rõ là ngoài đăng ký và sẽ kiểm định lại trên test mới ở Đồ án tốt nghiệp.

**Mức nền trượt 60 phút có dùng thông tin của tập test không?** (slide 24)

Không dùng nhãn lỗi, chỉ dùng chính dữ liệu trace. Dù vậy em vẫn coi đây là kết quả ngoài đăng ký, không dùng để đổi kết luận của giả thuyết chính.

**Vì sao chọn phân vị 90?** (slide 22)

Chọn trên tập dev, không nhìn test. Mỗi cặp service–thao tác cần ít nhất 30 span sạch mới có ngưỡng — đây cũng là lý do nhiều service của test thiếu ngưỡng.

**Vì sao bỏ hai thành phần của thiết kế ban đầu?** (slide 23, 24)

Ngưỡng theo nguồn bằng chứng không chặn thêm ca nào ngoài những gì neo bằng chứng đã chặn (McNemar p = 1,000). Định tuyến hai tầng làm chi phí tăng từ 8,16 lên 13,56 USD, thêm 4 báo giả, F1 không tăng.

**Vì sao giả thuyết về cơ chế xác nhận nhầm chỉ đạt một phần?** (slide 28)

Trace sát thời điểm cảnh báo làm tăng xác nhận trên cả cửa sổ bình thường lẫn cửa sổ lỗi, nên đặc trưng này không tách sạch hai nhãn.

**Vì sao RCA không vượt baseline?** (slide 32)

Nút thắt nằm ở đầu vào: 29/50 lần tiêm lỗi không có cảnh báo nào tới tác tử, service gốc hiếm khi tự phát cảnh báo. Cỡ mẫu cũng nhỏ, 17 sự cố có nhãn. Đồ án tốt nghiệp sẽ dùng cả trace bất thường của service chưa cảnh báo.

**Chi phí thực nghiệm bao nhiêu?** (slide 34)

Lượt chạy test tốn 15,85 USD, cả chiến dịch khoảng 35,53 USD, quy đổi theo token. Mọi phân tích lại đều 0 USD nhờ cache.

**Chỉ một bộ dữ liệu, một LLM — kết quả có tổng quát không?** (slide 34, 20)

Đó là giới hạn em đã nêu trong báo cáo. Đồ án tốt nghiệp sẽ kiểm lại trên testbed OpenTelemetry Demo, và trên LLM khác họ nếu đủ ngân sách.

**Các mức cho phép trong giả thuyết mới là bao nhiêu?** (slide 20)

Chưa chốt. Các mức này sẽ khóa ở tuần 11, sau khi thử trên val và trước khi mở test mới — đúng kỷ luật như Thực tập 2.

**Bài báo và đề tài khác nhau thế nào?** (slide 21, 31)

Bài báo là khảo sát bước đầu trên 500 cửa sổ mẫu và đề xuất hướng hiệu chỉnh. Đề tài hiện thực các hướng đó, kiểm định bằng thí nghiệm loại trừ trên test độc lập, và bổ sung tác tử RCA cùng platform.
