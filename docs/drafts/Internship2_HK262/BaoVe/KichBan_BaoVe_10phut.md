# Kịch bản trình bày bảo vệ Thực tập 2 (10 phút)

Đề tài: Thẩm định cảnh báo và chẩn đoán sự cố trên hệ thống dịch vụ phân tán bằng mô hình ngôn ngữ lớn.

Tổng khoảng 1.278 tiếng trong 9:45, còn 0:15 dự phòng (~130 tiếng/phút). Mốc thời gian là thời điểm kết thúc slide; nếu tới slide 13 (Kết quả) đã trễ quá 15 giây, nói gọn slide 15–16 (Phân tích lỗi, Kết luận).

Cấu trúc: bối cảnh → động cơ → mục tiêu, ý nghĩa, phạm vi → công trình liên quan → khoảng trống → bài toán → giải pháp → thí nghiệm sơ bộ → kết luận → kế hoạch → tài liệu tham khảo.

## Phần trình bày

### 1. Mở đầu · 0:00 → 0:10 (10 giây)

Kính chào Quý Thầy Cô trong hội đồng. Em là Nguyễn Văn Hoàng Khang, xin trình bày đề tài thẩm định cảnh báo và chẩn đoán sự cố bằng mô hình ngôn ngữ lớn.

### 2. Bối cảnh đề tài · 0:10 → 0:40 (30 giây)

Hãy hình dung chín giờ tối đêm sale 11.11 trên một sàn thương mại điện tử. Service thanh toán (payment chậm vì nghẽn mạng; vài phút sau, các service frontend và checkout đồng loạt báo động. Bên cạnh đó ở cart và currency service cũng có cảnh báo nhưng chỉ là do truy cập tăng lên.

Và điều này dẫn đến một dev ops khi trực cần trả lời hai câu: cảnh báo nào là thật, và lỗi bắt đầu từ đâu? Đó là bối cảnh của đề tài. Bộ dữ liệu em dùng có đúng kiến trúc cửa hàng này.

### 3. Động cơ hình thành đề tài · 0:40 → 1:10 (30 giây)

Ở thực tập 1, qua các thí nghiệm, kiến trúc lai cho thấy LLM chỉ thẩm định đúng khi có log, trace làm ngữ cảnh. Từ kết quả này em có bài báo tại ICAETM 2026: mở rộng ngữ cảnh theo đồ thị phụ thuộc bắt được lỗi lan truyền như service thanh toán ở slide trước, nhưng báo động giả tăng từ 7 lên 137 ca, và nguyên nhân gây ra mới chỉ là dựa trên phỏng đoán. Hệ thống cũng mới dừng ở phân loại, chưa chỉ ra service gốc. Đề tài này đi tiếp đúng hai chỗ đó.

### 4. Mục tiêu, ý nghĩa, phạm vi · 1:10 → 1:45 (35 giây)

Mục tiêu của đề tài là đề xuất và kiểm chứng một giải pháp khép kín: thẩm định cảnh báo bằng LLM có hiệu chỉnh, rồi chẩn đoán nguyên nhân gốc, trên một nền tảng tái lập được.

Về thực tiễn, nó giúp giảm báo động giả, và ước lượng được chi phí gọi LLM trước khi triển khai. Về khoa học, nó chỉ ra cơ chế khiến LLM xác nhận nhầm khi mở rộng ngữ cảnh, và cho thấy cách quyết định trên bằng chứng quan trọng hơn lượng ngữ cảnh đưa vào.

Phạm vi: bộ dữ liệu công khai Nezha, chạy phát lại, một LLM cố định qua API.

### 5. Công trình liên quan · 1:45 → 2:30 (45 giây)

Đề tài nằm ở giao điểm của bảy hướng nghiên cứu. Các bộ phát hiện bất thường trên metric thì nhanh, nhưng chỉ nhìn tín hiệu số. Các hệ dùng LLM cho log và RCA thì mạnh, nhưng giả định sự cố đã được xác nhận, và tốn nhiều lượt gọi. Các kiến trúc lai dùng LLM làm giám khảo chưa nối với đồ thị phụ thuộc. Các phương pháp RCA theo đồ thị chỉ xếp hạng trên sự cố biết trước. Còn các nghiên cứu về thiên lệch của LLM chủ yếu cho bài toán hỏi đáp, chưa cho thẩm định cảnh báo.

### 6. Khoảng trống và định vị · 2:30 → 3:05 (35 giây)

Từ đó em rút ra bốn khoảng trống. Một, thiếu cầu nối giữa phát hiện nhanh và thẩm định chính xác trong ngân sách LLM. Hai, đánh đổi của ngữ cảnh đồ thị chưa được kiểm soát. Ba, thiếu cơ chế hiệu chỉnh theo bằng chứng, và thiếu kiểm định từng thành phần một cách nghiêm ngặt. Bốn, thẩm định và chẩn đoán còn tách rời.

Đề tài định vị ở đúng chỗ nối các mảnh này: CTAV đứng giữa bộ phát hiện và tác tử RCA.

### 7. Bài toán nghiên cứu · 3:05 → 3:40 (35 giây)

Bài toán phát biểu như sau. Đầu vào là các cửa sổ metric, log, trace cùng đồ thị phụ thuộc service. Với mỗi cửa sổ nghi vấn, hệ thống phải quyết định cảnh báo thật hay giả, kèm bằng chứng; rồi gom cảnh báo thật thành sự cố và chỉ ra service gốc. Ràng buộc: ít báo giả, giữ được recall, trong ngân sách lượt gọi hữu hạn.

Từ đó em đặt năm câu hỏi nghiên cứu với sáu giả thuyết, tất cả khóa trước khi mở tập test.

### 8. Giải pháp đề xuất · 3:40 → 4:05 (25 giây)

Giải pháp gồm bốn khâu. Isolation Forest lọc rẻ trên metric — chỉ cửa sổ nghi vấn mới phải gọi LLM. CTAV thẩm định từng cảnh báo. Tác tử RCA tìm service gốc. Và platform để theo dõi, tái lập.

### 9. Phương pháp CTAV · 4:05 → 4:45 (40 giây)

CTAV theo nguyên tắc: truy xuất rộng, quyết định chặt. Bước một lấy log, trace của service báo lỗi và các service cách hai bước gọi, chọn sáu bằng chứng tốt nhất. Bước hai, LLM chỉ được xác nhận khi trích dẫn hợp lệ và tự tin từ 0,8. Bước ba, quan trọng nhất — neo bằng chứng: trace được trích phải thật sự chậm hơn mức nền phân vị 90.

Hai thành phần khác của thiết kế ban đầu bị loại vì không giúp gì.

### 10. Tác tử RCA · 4:45 → 5:05 (20 giây)

Tác tử RCA gom cảnh báo gần nhau thành sự cố, lan truyền ngược trên đồ thị để chọn service gốc, rồi sinh báo cáo chẩn đoán JSON có kiểm duyệt — 38 trên 38 báo cáo hợp lệ.

### 11. Thí nghiệm: giao thức · 5:05 → 5:30 (25 giây)

Thí nghiệm dùng bộ Nezha, chia dev, val, test theo từng đợt tiêm lỗi, có vùng đệm để chống rò rỉ. Chỉ chấm trên cửa sổ có log và trace, vì bộ dữ liệu chỉ lưu log, trace quanh lúc có lỗi — nếu chấm cả cửa sổ trống, hệ thống chỉ cần thấy có log là đoán đúng, điểm số sẽ đẹp giả. Mọi lời gọi LLM được cache nên tái lập được.

### 12. Thí nghiệm: cơ chế báo giả · 5:30 → 6:00 (30 giây)

Thí nghiệm đầu tiên tìm nguyên nhân báo giả. Giữ nguyên cửa sổ, chỉ đổi loại bằng chứng: trace của service lân cận chỉ gây nhầm khoảng 28%; còn trace của chính service báo lỗi, sát thời điểm cảnh báo, gây nhầm tới 61% — ngược với dự đoán của bài báo. LLM cứ thấy hoạt động gần lúc cảnh báo là xác nhận — đó là lý do có bước neo bằng chứng.

### 13. Thí nghiệm: kết quả trên test · 6:00 → 6:45 (45 giây)

Trên tập test niêm phong, chạy đúng một lần. So với BM25, truy xuất đồ thị tăng recall khoảng 18 điểm phần trăm nhưng báo giả cũng tăng — hiện tượng của bài báo được tái lập.

CTAV loại 94,8% báo giả, đạt tỷ lệ báo giả thấp nhất, 0,55%. Nhưng em nói thẳng: recall chỉ còn 4%, F1 thấp hơn BM25. CTAV lọc rất sạch, nhưng lọc quá tay.

### 14. Thí nghiệm: kết luận kiểm định · 6:45 → 7:10 (25 giây)

Ba giả thuyết được chấp nhận: đánh đổi của đồ thị, neo bằng chứng là cần thiết, và hiệu quả khi ít lượt gọi. Cơ chế xác nhận nhầm đạt một phần. Giả thuyết chính về CTAV và giả thuyết về RCA không đạt — em giữ nguyên theo tiêu chí đã đăng ký.

### 15. Thí nghiệm: phân tích lỗi · 7:10 → 7:45 (35 giây)

Nguyên nhân đo được rõ. 32 trên 42 service của test không có mức nền từ dev, nên CTAV loại luôn cảnh báo đúng ở nhóm này. 128 lỗi bị LLM bác vì bằng chứng bất thường không nằm ở đầu. Và 29 trên 50 lần tiêm lỗi không có cảnh báo nào tới tác tử RCA.

Thay mức nền tĩnh bằng mức nền trượt 60 phút, F1 tăng gần gấp đôi — nền móng cho giai đoạn sau.

### 16. Kết luận · 7:45 → 8:15 (30 giây)

Kết luận lại: với LLM thẩm định cảnh báo, cách quyết định trên bằng chứng quan trọng hơn lượng ngữ cảnh đưa vào. Đề tài có bốn đóng góp, và phần truy xuất đồ thị đã được công bố tại ICAETM 2026. Hạn chế chính là ngưỡng nền tĩnh, RCA mới lan truyền một bước, và chỉ trên một bộ dữ liệu, một LLM.

### 17. Kế hoạch thực hiện · 8:15 → 8:50 (35 giây)

Kế hoạch Đồ án tốt nghiệp đi thẳng vào các hạn chế đó. Trọng tâm là neo bằng chứng trực tuyến với mức nền trượt, kèm xếp hạng lại ngữ cảnh. Thêm cổng lọc trước LLM để giảm lượt gọi, RCA lan truyền nhiều bước, và kiểm lại toàn bộ trên một testbed mới.

### 18. Lộ trình 20 tuần · 8:50 → 9:25 (35 giây)

Lộ trình 20 tuần, năm giai đoạn, mỗi giai đoạn có cổng nghiệm thu: đóng gói lõi và dựng testbed OpenTelemetry Demo; chuyển sang luồng trực tuyến; hiện thực cải tiến và khóa cấu hình; chạy test mới đúng một lần, có hai người chấm mù; rồi hoàn thiện báo cáo. Ngân sách API dự kiến 18 đến 30 đô.

### 19. Tài liệu tham khảo · 9:25 → 9:30 (5 giây)

Đây là các tài liệu tham khảo chính; danh mục đầy đủ có trong báo cáo.

### 20. Cảm ơn · 9:30 → 9:45 (15 giây)

Quay lại đêm sale lúc đầu: em hướng tới để kỹ sư trực nhận ít cảnh báo hơn, đúng hơn, và được chỉ thẳng tới service gốc. Em cảm ơn Quý Thầy Cô đã lắng nghe.

## Câu hỏi dự kiến

Mỗi câu trả lời 15–30 giây; số trong ngoặc là slide phụ lục để mở kèm.

**Chỉ dùng bộ phát hiện có F1 0,112, cao hơn CTAV — vậy CTAV có ích gì?** (slide 30, 31)

Bộ phát hiện có recall cao vì giữ mọi cửa sổ nghi vấn, nhưng kèm 3.435 báo giả — kỹ sư trực không dùng được. CTAV đưa báo giả xuống còn 64. Vấn đề của CTAV là recall, và em đã chỉ ra nguyên nhân cụ thể.

**Thấy test kém, sao em không chỉnh lại cấu hình?** (slide 35, 38)

Vì tiêu chí đã khóa trước khi mở test. Chỉnh sau khi xem test là tinh chỉnh hậu nghiệm, con số sẽ không còn đáng tin. Hướng sửa (mức nền trượt) em ghi rõ là ngoài đăng ký và sẽ kiểm định lại trên test mới ở Đồ án tốt nghiệp.

**Mức nền trượt 60 phút có dùng thông tin của tập test không?** (slide 28)

Không dùng nhãn lỗi, chỉ dùng chính dữ liệu trace. Dù vậy em vẫn coi đây là kết quả ngoài đăng ký, không dùng để đổi kết luận của giả thuyết chính.

**Vì sao chọn phân vị 90?** (slide 26)

Chọn trên tập dev, không nhìn test. Mỗi cặp service–thao tác cần ít nhất 30 span sạch mới có ngưỡng — đây cũng là lý do nhiều service của test thiếu ngưỡng.

**Vì sao chọn sáu bằng chứng mà không phải số khác?** (slide 9, 25)

Số 6 em kế thừa từ Thực tập 1: ở đó tăng từ 6 lên 10 bằng chứng cho kết quả y hệt (F1 0,3429) mà tốn token hơn. Em giữ cố định 6 để tái lập được bài báo và để BM25 với truy xuất đồ thị so sánh công bằng; tham số khóa trước khi mở test, ngữ cảnh giới hạn khoảng 4.000 token mỗi lượt gọi. Phân tích lỗi cũng cho thấy vấn đề không nằm ở số lượng: 128 ca LLM bác dù đã có đủ 6 bằng chứng, vì bằng chứng bất thường không được xếp lên đầu. Em chưa quét k một cách hệ thống — Đồ án tốt nghiệp sẽ xếp hạng lại ngữ cảnh và khảo sát lại con số này.

**Vì sao bỏ hai thành phần của thiết kế ban đầu?** (slide 27, 28)

Ngưỡng theo nguồn bằng chứng không chặn thêm ca nào ngoài những gì neo bằng chứng đã chặn (McNemar p = 1,000). Định tuyến hai tầng làm chi phí tăng từ 8,16 lên 13,56 USD, thêm 4 báo giả, F1 không tăng.

**Vì sao giả thuyết về cơ chế xác nhận nhầm chỉ đạt một phần?** (slide 32)

Trace sát thời điểm cảnh báo làm tăng xác nhận trên cả cửa sổ bình thường lẫn cửa sổ lỗi, nên đặc trưng này không tách sạch hai nhãn.

**Vì sao RCA không vượt baseline?** (slide 36)

Nút thắt nằm ở đầu vào: 29/50 lần tiêm lỗi không có cảnh báo nào tới tác tử, service gốc hiếm khi tự phát cảnh báo. Cỡ mẫu cũng nhỏ, 17 sự cố có nhãn. Đồ án tốt nghiệp sẽ dùng cả trace bất thường của service chưa cảnh báo.

**Lan truyền ngược 1 bước có xử lý được trường hợp service ở giữa im lặng không?** (slide 10, 36)

Cấu hình hiện tại chưa xử lý trường hợp này. Em đã thử tính thêm cả service mà bộ phát hiện đánh dấu nghi vấn, nhưng trên val không cải thiện Hit@1 có ý nghĩa thống kê nên không giữ — và nó vẫn chỉ nhìn một bước. Trên tập test, trường hợp service ở giữa im lặng chiếm 2 trong 9 ca đoán sai; nguyên nhân lớn hơn là service gốc không phát cảnh báo, chiếm 7 trên 9. Đồ án tốt nghiệp sẽ lan truyền nhiều bước, hai chiều, và dùng trace bất thường của cả service chưa cảnh báo.

**Chi phí thực nghiệm bao nhiêu?** (slide 38)

Lượt chạy test tốn 15,85 USD, cả chiến dịch khoảng 35,53 USD, quy đổi theo token. Mọi phân tích lại đều 0 USD nhờ cache.

**Chỉ một bộ dữ liệu, một LLM — kết quả có tổng quát không?** (slide 38, 21)

Đó là giới hạn em đã nêu trong báo cáo. Đồ án tốt nghiệp sẽ kiểm lại trên testbed OpenTelemetry Demo, và trên LLM khác họ nếu đủ ngân sách.

**Các mức cho phép trong giả thuyết mới là bao nhiêu?** (slide 21)

Chưa chốt. Các mức này sẽ khóa ở tuần 11, sau khi thử trên val và trước khi mở test mới — đúng kỷ luật như Thực tập 2.

**Bài báo và đề tài khác nhau thế nào?** (slide 25, 35)

Bài báo là khảo sát bước đầu trên 500 cửa sổ mẫu và đề xuất hướng hiệu chỉnh. Đề tài hiện thực các hướng đó, kiểm định bằng thí nghiệm loại trừ trên test độc lập, và bổ sung tác tử RCA cùng platform.

**Đề tài khác gì các hệ thống AIOps thương mại?** (slide 22)

Datadog, Dynatrace, PagerDuty đã có gom cảnh báo và tác tử điều tra AI, nhưng là hộp đen — không kiểm định độc lập được tác động lên báo giả. Đề tài là nền tảng mở, tái lập từ cache, đo được từng thành phần.
