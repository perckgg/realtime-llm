# 01 — Lộ trình Giai đoạn 3 (Đồ án tốt nghiệp / Luận văn Thạc sĩ)

> **Cập nhật 2026-12-09 (QĐ-052).** Đã đồng bộ 100% với bản chốt trong báo cáo Thực tập 2
> (`docs/drafts/Internship2_HK262/Sections/KeHoach_ThucHien.tex`, commit `77ab9da`, tag **`gd2-final`**).
> Product (nhánh mở rộng riêng) nằm ở `02-mvp-product.md`; ranh giới luận văn ↔ MVP xem `03-ke-hoach-ranh-gioi-luan-van-va-mvp.md`.

---

## 0. Những gì giữ nguyên từ GĐ2

- **Hướng đề tài:** CTAV (thẩm định cảnh báo có hiệu chỉnh theo topology) + tác tử RCA, judge LLM qua API.
- **Kỷ luật thực nghiệm:** chọn cấu hình chỉ trên `dev`/`val`; **tiền đăng ký giả thuyết trước** tại cổng `G-reg` trước khi chạm `test`; `test` chạy **duy nhất một lần**; báo cáo trung thực kể cả khi không đạt; mọi lời gọi LLM đi qua cache; không ghi đè `eval/results/`.
- **Kết quả GĐ2 đóng băng (`gd2-final`, `77ab9da`):** H0–H5, parity `26/26`, `38/38`, `114/114`, fingerprint `b0c54fa68ef65535`. GĐ3 không sửa các con số này.
- **Phạm vi cốt lõi giữ 1 LLM cố định qua API + bộ phát hiện metric cố định** (nhằm cô lập tác động của CTAV, reranking và cổng tiền lọc); LLM thứ 2, đặc trưng trace/log cho detector và mô hình chạy cục bộ nằm ở **phạm vi mở rộng tùy chọn** (§5).

**Ràng buộc quan trọng:** tập `test` của Nezha đã được mở ở M8. Mọi cải tiến mới chỉ được **phân tích thăm dò** trên Nezha; kết luận chính thức của GĐ3 phải dựa trên **tập `test` mới niêm phong SHA-256** từ testbed độc lập (§2).

**Định vị giữa Luận văn và MVP thực tế (không đưa lên Production thật):**
- Trong phạm vi Đồ án tốt nghiệp (GĐ3), hệ thống **không triển khai lên môi trường Production thương mại thật** của doanh nghiệp bên ngoài để đảm bảo tính tái lập thực nghiệm 100% và có nhãn lỗi gốc (`ground-truth`) chính xác phục vụ kiểm định giả thuyết.
- Tuy nhiên, toàn bộ platform của luận văn (4 Protocol cắm-rút, pipeline CTAV + RCA có kiểm duyệt 5 quy tắc, ClickHouse/PostgreSQL, API và Dashboard vận hành, cộng thêm Testbed trực tuyến + Stream mode ở GĐ3) thể hiện trực tiếp bản **Technical Core MVP**. Chi tiết ánh xạ xem `03-ke-hoach-ranh-gioi-luan-van-va-mvp.md`.

---

## 1. Câu hỏi nghiên cứu & Giả thuyết dự kiến (RQ6–RQ9 / H6–H9)

GĐ2 kết luận: nguyên lý neo bằng chứng (C3) đúng (đối chứng `C3-trượt` nâng độ phủ span C1 từ `16,1%` → `91,2%` và nâng F1 trên `test` từ `0,066` → `0,120`, ΔF1 `+0,054` `[+0,017; +0,091]`, `p < 0,001`), nhưng ba nút thắt định lượng làm H2 và H5 không đạt: (i) ngưỡng tĩnh `dev` p90 thiếu `32/42` service (`61,0%` cửa sổ lỗi), (ii) nút thắt xếp hạng ngữ cảnh khiến judge bác `128` cửa sổ lỗi dù đủ 6 sự kiện, và (iii) RCA chỉ lan truyền 1 bước trên các service đã phát cảnh báo.

Các ngưỡng chấp nhận ($\delta_1$, $\delta_2$, $X\%$) được chốt cố định tại cổng **`G-reg`** trước khi mở tập `test` mới:

| Mã | Câu hỏi nghiên cứu (RQ) | Giả thuyết dự kiến (H) | Phạm vi |
|---|---|---|---|
| **RQ6 / H6** *(chính)* | Ngưỡng nền trực tuyến chống nhiễm bẩn nền kết hợp xếp hạng lại ngữ cảnh theo ngưỡng có khôi phục độ phủ và Recall cho CTAV mà vẫn giữ FPR thấp không? | Trên `test` mới: CTAV nâng cấp đạt $\Delta\mathrm{F1}(\mathrm{CTAV} - \mathrm{BM25}) > 0$ (CI 95% không chứa `0`, McNemar `p < 0,05`), $\mathrm{FPR} \le \mathrm{FPR}(\mathrm{BM25})$ và $\mathrm{Recall} \ge \mathrm{Recall}(\mathrm{C1}) - \delta_1$. | **Lõi** |
| **RQ7 / H7** | Đánh đổi Recall–FPR của H0 và thiên lệch xác nhận có lặp lại trên dữ liệu mới độc lập (và trên một họ LLM khác) không? | Trên testbed mới: C1 tiếp tục tăng đồng thời Recall và FPR so với BM25; kiểm chứng chéo trên LLM thứ hai khác họ thực hiện khi đủ ngân sách. | **Lõi** (testbed) / **Mở rộng** (LLM 2) |
| **RQ8 / H8** | Cổng tiền lọc bằng chứng trước LLM hai tín hiệu (trace vượt ngưỡng **hoặc** log `ERROR`/`WARN`/ngoại lệ) đạt biên đánh đổi Chi phí – Độ trễ – Recall ra sao? | Cắt giảm ít nhất $X\%$ lượt gọi API và giảm độ trễ trung vị, đồng thời giữ $\Delta\mathrm{Recall} \ge -\delta_2$ toàn tập và bảo toàn Recall trên nhóm lỗi log thuần. | **Lõi** |
| **RQ9 / H9** | Khi đầu vào cảnh báo khôi phục độ phủ và RCA nâng cấp lan truyền đa bước trên đồ thị động, khả năng định vị và tóm tắt có vượt baseline trên luồng trực tuyến? | Trên sự cố testbed mới: $\Delta\mathrm{Hit@1}(\mathrm{RCA} - \mathrm{baseline}) > 0$ (CI 95% không chứa `0`), cải thiện chất lượng phân loại qua **chấm mù hai người độc lập (Cohen's $\kappa$)**, và đo được $p_{50}/p_{95}$ luồng trực tuyến. | **Lõi** |

---

## 2. Dữ liệu mới: Testbed OpenTelemetry Demo (Astronomy Shop)

| Thành phần | Thiết kế chốt (`KeHoach_ThucHien.tex`) | Ghi chú |
|---|---|---|
| Hệ microservice | **OpenTelemetry Demo (Astronomy Shop)** | Độc lập hoàn toàn với Nezha; có sẵn OTel Collector, bộ sinh tải và *feature flag* tiêm lỗi |
| Thu telemetry | OpenTelemetry Collector → Redpanda → ClickHouse | Profile `full` của `docker-compose.yml` đã chừa Redpanda |
| Tiêm lỗi | *Feature flag* tích hợp của OTel Demo + chaos hạ tầng (CPU, network delay, pod failure) có **seed cố định** | Chủ động tạo **lệch thành phần service** và **biến thiên tải** giữa các split để kiểm chứng độ bền `C3-Online` |
| Nhãn | Thời điểm + service + loại lỗi xuất tự động từ lịch tiêm | Chạy bộ kiểm nhãn tương đương `scripts/verify_labels.py` |
| Split & Niêm phong | `dev`/`val`/`test` theo **lần tiêm lỗi**, vùng đệm `600 s`, seed cố định | Niêm phong `test` bằng **SHA-256** ngay khi tạo và ghi hash vào `experiment-log.md` |
| Cỡ dữ liệu & Phần cứng | Chốt cụ thể ở M14 sau khi đo RAM/CPU/disk máy thực tế | OTel Demo nặng hơn Online Boutique (~6–8 GB RAM riêng Docker); đo tải trước, cắt service UI thừa hoặc thuê VM ngắn hạn lúc thu dữ liệu nếu cần |

**Giới hạn phải ghi trung thực:** dữ liệu mới vẫn từ hệ thống benchmark kiểm soát được, chứng minh khả năng **lặp lại** trên hệ mới độc lập với Nezha, chưa phải dữ liệu production doanh nghiệp.

---

## 3. Lộ trình 5 Pha (20 tuần) ánh xạ vào cột mốc M13–M22

Đánh số cột mốc nối tiếp GĐ2 (`M13..M22`) để giữ liền mạch `QĐ` trong `docs/experiment-log.md`, tổ chức thành **5 Pha (T1–T20)** với **5 cổng nghiệm thu bắt buộc**: **`G-parity`**, **`G-data`**, **`G-stream`**, **`G-reg`**, **`G-test2`**.

**Mốc thời gian đã chốt (`P1`, người dùng xác nhận 2026-12-09):** GĐ3 bắt đầu từ **tháng 01/2027** (mốc tham chiếu `T0 = 2027-01-04`, kết thúc T20 vào `2027-05-23`). Phần kỹ thuật **M13 (`G-parity`)** đã hoàn tất sớm trong tháng 12/2026 để mở đường chạy sớm M14 & né tuần nghỉ Tết Nguyên đán (đầu tháng 02/2027).

| Pha | Mốc | Tên | Cổng nghiệm thu (Gate) | Tuần | Hạn mềm (`T0 = 2027-01-04`) |
|---|---|---|---|---|---|
| **Pha 1** | **M13** | Khởi động GĐ3, trả nợ kỹ thuật & đóng gói lõi (`core-v1.0.0`) | **`G-parity`** (T1): khớp 100% GĐ2 | T1 *(làm sớm 12/2026)* | `2027-01-10` *(đạt kỹ thuật 2026-12-09)* |
| **Pha 1** | **M14** | Testbed OpenTelemetry Demo (Astronomy Shop) + bộ dữ liệu mới | **`G-data`** (T5): nhãn đạt kiểm định; `test` niêm phong SHA-256 | T2–T5 | `2027-02-07` |
| **Pha 2** | **M15** | Đường ống luồng trực tuyến (Redpanda, watermark, đồ thị động) | **`G-stream`** (T7): replay = stream 100% + $p_{50}/p_{95}$ từng tầng | T6–T7 | `2027-02-21` |
| **Pha 3** | **M16** | `C3-Online` chống nhiễm bẩn + reranking + cổng tiền lọc 2 tín hiệu + nâng cấp RCA (trên `val`) | Ablation CI 95% trên `val` | T8–T10 | `2027-03-14` |
| **Pha 3** | **M17** *(mở rộng)* | Judge thứ hai khác họ trên `val` (chỉ chạy nếu đủ ngân sách & tiến độ) | Quyết định có đưa LLM 2 vào `test` không | T10–T11 | `2027-03-21` |
| **Pha 3** | **M18** | Đóng băng cấu hình & tiền đăng ký giả thuyết H6–H9 | **`G-reg`** (T11): commit riêng chốt config & $\delta_1, \delta_2, X\%$ | T11 | `2027-03-21` |
| **Pha 4** | **M19** | Kiểm định một lần trên `test` niêm phong cho H6–H8 | **`G-test2`** (T13): 0 đổi tham số sau mở `test` | T12–T13 | `2027-04-04` |
| **Pha 4** | **M20** | RCA nâng cấp trên `test` (H9) + Dashboard SSE trực tuyến song song offline | H9 có kết luận; demo 2 chế độ | T14–T15 | `2027-04-18` |
| **Pha 4** | **M21** | Chấm mù **2 người độc lập (Cohen's $\kappa$)** + phân tích ca sai (gối đầu T15–T16) | Bảng chấm mù + Cohen's $\kappa$ | T15–T16 | `2027-04-25` |
| **Pha 5** | **M22** | Chốt số liệu, báo cáo Đồ án tốt nghiệp, kiểm tái lập sạch, slide & bảo vệ | Khớp 100% số liệu + tái lập sạch | T17–T20 | `2027-05-23` *(theo lịch Khoa)* |

Quy trình đóng mốc giữ nguyên `04` §2: DoD có bằng chứng → báo cáo `docs/milestones/M<n>-*.md` 4 phần → người dùng xem → cập nhật `docs/CURRENT-MILESTONE.md`.

---

## Chi tiết từng mốc (M13–M22)

### M13 (Pha 1 / T1) — Khởi động GĐ3, trả nợ kỹ thuật & đóng gói lõi (`G-parity`)

| Việc | Output |
|---|---|
| Sửa bug tiềm ẩn `eval/harness/rescue.py:186-211` (chỉ dựng `entry` cho điểm feasible) | Unit test tái hiện điểm infeasible |
| Thắt `services/judge/registry.py` về đúng model đăng ký; bắt lỗi JSON ở `services/judge/backends.py:263` | Unit test |
| Gỡ hardcode tham số (`services/api/readers.py`, `eval/harness/h1.py:318`, default trong `__init__`) → đọc từ config | Config là nguồn sự thật duy nhất |
| Đồng bộ CLI `eval/__main__.py` (`ablation`) với `AGENTS.md`; xoá dead code `cross_modal`; kiểm lỗi DB-down / `/health` API | CLI & API sạch |
| Đóng gói lõi (`packages/*`, `services/{retrieval,judge,rca_agent}`) thành package có phiên bản | `pyproject.toml` + tag `core-v1.0.0` |

**DoD M13 (`G-parity`):** `pytest`, `mypy`, `ruff` xanh; **chạy lại parity GĐ2 ra đúng `26/26`, `38/38`, `114/114` và fingerprint `b0c54fa68ef65535`**; `0` USD API.

### M14 (Pha 1 / T2–T5) — Testbed OpenTelemetry Demo & bộ dữ liệu mới (`G-data`)

| Việc | Output |
|---|---|
| Đo tài nguyên máy thực tế; dựng **OpenTelemetry Demo (Astronomy Shop)** + OTel Collector + Redpanda + ClickHouse; script dựng lại một lệnh | `infra/testbed/` |
| Lịch tiêm lỗi (*feature flag* + chaos hạ tầng) có seed cố định; tạo lệch thành phần service & biến thiên tải có chủ đích; ghi nhãn tự động | `data/testbed/<ver>/injections.json` |
| Thu telemetry, chuyển sang `TelemetryWindow` bằng `SourceAdapter` mới | `TestbedReplaySource` |
| Kiểm nhãn (trace `span_id`/`parent_span_id`, độ phủ telemetry quanh mỗi lần tiêm) | `docs/label-audit-testbed.md` |
| Chia `dev`/`val`/`test` theo lần tiêm lỗi (đệm `600 s`), niêm phong `test` bằng **SHA-256** | `data/splits/testbed_*.json` + hash trong `experiment-log.md` |
| Đếm candidate trên `dev`/`val` ⇒ chốt dự toán ngân sách API Pha 3–4 | Bảng ngân sách cập nhật trong `CURRENT-MILESTONE.md` |

**DoD M14 (`G-data`):** nhãn qua kiểm định; split đã commit; `test` niêm phong SHA-256 và chưa bị đọc; có ước tính candidate & chi phí.

### M15 (Pha 2 / T6–T7) — Luồng trực tuyến (`G-stream`)

| Việc | Output |
|---|---|
| Hiện thực `KafkaSource` (thay `NotImplementedError`) đọc Redpanda | `services/replayer/` |
| Cắt cửa sổ trực tuyến theo **watermark**; cập nhật **đồ thị phụ thuộc động** từ trace trực tiếp | Module streaming + dynamic graph |
| Gắn đo độ trễ phân vị $p_{50}/p_{95}$ cho từng tầng (detect, retrieve, gate, judge, RCA) | `runtime.json` mở rộng |

**DoD M15 (`G-stream`):** chạy cùng dòng sự kiện đã chốt watermark qua **replay** và **streaming** cho **khớp 100% tập ứng viên và phán quyết** (judge đọc cache); có báo cáo độ trễ $p_{50}/p_{95}$ từng tầng.

### M16 (Pha 3 / T8–T10) — Cải tiến lõi & Ablation trên `val`

| Việc | Output |
|---|---|
| **`C3-Online` chống nhiễm bẩn nền:** ngưỡng nền trượt `60` phút theo `(service, operation)`, tích hợp (a) cập nhật nền chọn lọc / thống kê bền vững Median–MAD chặn ngoại lai khi lỗi kéo dài làm phình $p_{90}$, và (b) dự phòng phân cấp `service–operation → service` khi khởi động lạnh | `services/judge/policy.py` mở rộng |
| **Luật neo mở rộng + Anomaly-aware reranking:** xét đa span & mức `WARN`; đẩy các span vượt ngưỡng nền lên top-6 trước judge (gỡ nút thắt bác 128 FN) | Biến thể có cờ bật/tắt |
| **Pre-LLM Evidence Gate hai tín hiệu song song (H8):** chỉ gọi judge khi có span trace vượt ngưỡng nền trượt **HOẶC** log `ERROR`/`WARN`/ngoại lệ trong cửa sổ (đồng nhất vị từ neo C3; bảo toàn Recall lỗi log thuần) | Biến thể có cờ bật/tắt |
| **Nâng cấp tác tử RCA (H9):** (a) lan truyền ngược **đa bước có hệ số suy giảm** trên đồ thị động; (b) cộng **điểm bất thường trace của service lân cận chưa phát cảnh báo** (nhất là callee); (c) chuẩn hóa prompt & luật phân loại bỏ thiên lệch `cpu_contention` | `services/rca_agent/` nâng cấp |
| Chạy ablation một-thay-đổi-một-lần trên `val` (CI 95%); thăm dò trên Nezha `test` ghi rõ "không phải kiểm định" | Bảng chọn cấu hình & config đóng băng |

**DoD M16:** cấu hình chốt có quy tắc chọn ghi trước khi xem số `val`; bảng ablation trên `val` có CI 95%.

### M17 (Pha 3 / T10–T11, Mở rộng tùy chọn) — Judge thứ hai khác họ trên `val`

- Thêm backend nhà cung cấp LLM thứ 2 trong `services/judge/registry.py` (cache key đã có `provider`/`model`).
- Chạy BM25, C1, CTAV-online trên tập con `val` cố định + kiểm tra cơ chế H1 thu nhỏ.
- Chốt trước `G-reg` xem LLM 2 có vào `test` không (chỉ chạy khi đủ ngân sách & tiến độ).

### M18 (Pha 3 / T11) — Tiền đăng ký giả thuyết H6–H9 (`G-reg`)

- Đóng băng toàn bộ file config sẽ chạy trên `test` mới (CTAV-online, reranking, Pre-LLM Evidence Gate, RCA đa bước) và chốt cứng các ngưỡng $\delta_1, \delta_2, X\%$.
- **DoD M18 (`G-reg`):** mục *"Đăng ký giả thuyết GĐ3 (H6–H9)"* cuối `docs/experiment-log.md`, **commit riêng** trước mọi lệnh chạm testbed `test`.

### M19 (Pha 4 / T12–T13) — Kiểm định một lần trên `test` niêm phong (`G-test2`)

- Chạy đúng các config đã đăng ký trên testbed `test` đúng **một lần** (`eval/results/*_tb_test_v1/`).
- Tính Bootstrap CI 95%, McNemar, kiểm lặp đo phương sai trên tập con, báo cáo biên đánh đổi Chi phí – Độ trễ – Recall của H8.
- **DoD M19 (`G-test2`):** `0` thay đổi tham số sau khi mở `test`; kết luận H6–H8 viết ra **dù kết quả là gì**.

### M20 (Pha 4 / T14–T15) — RCA nâng cấp (H9) + Dashboard hai chế độ (SSE + Offline)

- Chạy tác tử RCA nâng cấp (config đã đóng băng tại `G-reg`) trên cảnh báo CTAV-online của `test` → kết luận định lượng H9 (Hit@1, Hit@3, ARR, phân loại loại lỗi).
- Tích hợp luồng **SSE** trực tuyến lên Dashboard chạy song song với chế độ ngoại tuyến (`DEMO_OFFLINE=1`, `0` gọi API).

### M21 (Pha 4 / T15–T16) — Chấm mù hai người độc lập + Phân tích ca sai

- Rút mẫu sự cố `test` và thực hiện **chấm mù hai người độc lập** → tính trung bình ± SD, CI 95% và hệ số đồng thuận **Cohen's $\kappa$** (khắc phục hạn chế (7) GĐ2).
- Phân tích toàn bộ FP/FN còn lại của CTAV-online & ca RCA sai; đối chiếu với phân loại ca sai GĐ2.

### M22 (Pha 5 / T17–T20) — Hoàn thiện báo cáo Đồ án tốt nghiệp & Tái lập

- Chốt số liệu H6–H9, độ trễ $p_{50}/p_{95}$, chi phí; sinh bảng/biểu đồ tự động từ `eval/results/`.
- Hoàn thiện quyển Đồ án tốt nghiệp, README tái lập cho testbed, kiểm chứng tái lập trên môi trường sạch, tổng duyệt demo hai chế độ, slide và bảo vệ.

---

## 4. Ngân sách API (dự kiến `18–30 USD`, chốt chính xác sau `G-data`)

Tham chiếu GĐ2: M8 tốn **15,85 USD theo token** cho 21.094 lần gọi trên Nezha `test` (≈ 0,00075 USD/lần).

| Pha / Mốc | Phần tốn API | Ước | Ngưỡng dừng |
|---|---|---|---|
| Pha 1–2 (M13–M15) | Không (`G-parity` & `G-stream` đọc cache) | `0 USD` | `1 USD` |
| Pha 3 (M16) | Judge trên testbed `dev`/`val` | `4–8 USD` | `10 USD` |
| Pha 3 (M17, *mở rộng*) | Judge 2 trên tập con `val` | `2–4 USD` | `5 USD` |
| Pha 4 (M19) | Testbed `test` (+ judge 2 nếu giữ) | `6–12 USD` | `15 USD` |
| Pha 4 (M20) | Summarizer RCA | `< 1 USD` | `2 USD` |
| Dự phòng | Chạy lại do lỗi pipeline | `5 USD` | — |

Quy tắc chi giữ nguyên GĐ2: ước trước khi chạy, chạy thử một điều kiện, dừng khi chạm ngưỡng.

---

## 5. Phân tầng phạm vi và quản trị nguồn lực (`KeHoach_ThucHien.tex`)

Thay vì cắt giảm hạng mục cốt lõi, GĐ3 tách rõ hai tầng phạm vi:
- **Phạm vi cốt lõi (bắt buộc — không bao giờ cắt):** Trọn vẹn Pha 1–Pha 5 và 5 cổng `G-parity`, `G-data`, `G-stream`, `G-reg`, `G-test2`; đủ 4 giả thuyết **H6–H9** trên testbed OpenTelemetry Demo với **1 LLM cố định qua API** và **bộ phát hiện metric cố định**; chấm mù 2 người độc lập (Cohen's $\kappa$); báo cáo trung thực kể cả khi giả thuyết không đạt; duy trì chế độ demo ngoại tuyến.
- **Phạm vi mở rộng (tùy chọn theo nguồn lực & ngân sách):**
  1. Kiểm chứng chéo RQ7/H7 trên **LLM thứ hai khác họ** (M17).
  2. Bổ sung đặc trưng trace/log cho bộ phát hiện (Hạn chế (3) GĐ2).
  3. Khảo sát **mô hình LLM chạy cục bộ** (Hạn chế (6) & (8) GĐ2).
  4. Mở rộng kịch bản tải phức hợp / đồ thị RCA playback tương tác.

---

## 6. Vấn đề cần chốt cho GĐ3 (`P1–P6`)

| # | Vấn đề | Khuyến nghị | Chặn gì |
|---|---|---|---|
| ~~**P1**~~ | Ngày bắt đầu `T0` (20 tuần) theo lịch Khoa | **Đã chốt 2026-12-09:** GĐ3 bắt đầu **tháng 01/2027** (`T0 = 2027-01-04` → T20 `2027-05-23`); cập nhật ngày bảo vệ cụ thể khi Khoa thông báo | Đã chốt |
| ~~**P2**~~ | Phần cứng chạy **OpenTelemetry Demo (Astronomy Shop)** + Redpanda + ClickHouse | **Đã đo 2026-12-09:** 12 CPU logic · 31,3 GB RAM · 306,7 GB ổ C trống · đã cài `docker` & `kubectl` → chạy cục bộ hoàn toàn đủ, không cần thuê VM | Đã chốt |
| **P3** | Nhà cung cấp cho LLM thứ hai *(nếu kích hoạt nhánh mở rộng M17)* | Chọn model cùng hạng giá với `gemini-2.5-flash` | Chỉ chặn M17 (mở rộng) |
| **P4** | Ngân sách API GĐ3 (`18–30 USD`, chốt sau `G-data`) | Duyệt khung ngân sách và đặt spend cap AI Studio | Chặn từ Pha 3 (M16) |
| **P5** | GVHD duyệt kế hoạch trong `KeHoach_ThucHien.tex` | Đã đưa vào quyển Thực tập 2 (`77ab9da`); ghi nhận phản hồi sau buổi bảo vệ GĐ2 | Không chặn M13 |
| **P6** | Người chấm mù thứ 2 độc lập cho T15–T16 (Cohen's $\kappa$) | Sắp xếp trước từ Pha 2–3 | Chặn M21 |
