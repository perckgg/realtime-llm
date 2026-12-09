# Nhật ký thực nghiệm — Giai đoạn 2

Ghi lại **quyết định** và **lần chạy thực nghiệm**, theo yêu cầu của
`docs/Final_Thesis_Phase2/04-implementation-roadmap.md` §9. Mỗi mục ghi: ngày,
bối cảnh, quyết định, hệ quả. Chỉ thêm vào cuối, không sửa mục cũ — nếu đổi ý
thì viết mục mới và dẫn chiếu ngược lại.

---

## 2026-08-31 — QĐ-001. Nezha có sẵn nhãn root-cause, không cần đổi dataset

**Bối cảnh.** Cổng chặn Tuần 1: nếu Nezha không có nhãn `root_cause_service`
thì toàn bộ Nhánh B không đo được Hit@1 / Hit@3, và phải chọn giữa gán tay
(2–3 ngày) hay đổi sang RCAEval.

**Phát hiện.** `scripts/verify_labels.py` cho thấy cả 101 lần tiêm lỗi đều có
nhãn trong `rca_data/<ngày>/<ngày>-fault_list.json`, gồm `inject_pod` và
`inject_type`. Nhãn ở **mức pod**; toàn bộ 28 pod bị tiêm lỗi ánh xạ được lên
20 service chuẩn bằng cách khớp tiền tố với danh sách service trong
`construct_data/root_cause_{hipster,ts}.json`. Trace có `SpanID` trên 100% span
và 97,86% span giải được về span cha trong cùng trace.

**Quyết định.** Giữ Nezha. Không gán tay, không đổi dataset. Cổng chặn Tuần 1
coi như qua.

**Hệ quả.** Nhánh B chấm Hit@k ở **mức service**, không phải mức pod. Bảy
service chạy nhiều replica (`ts-basic-service`, `ts-food-service`,
`ts-travel-service`, `ts-route-service`, `ts-contacts-service`,
`ts-preserve-service`, `ts-verification-code-service`) nên chấm ở mức service
dễ hơn mức pod — phải nói rõ điều này trong phần phương pháp của luận văn.

Bằng chứng: `docs/label-audit.md`.

---

## 2026-08-31 — QĐ-002. Join theo cột wall-clock, không theo cột epoch

**Bối cảnh.** Nezha ghi mọi mốc thời gian hai lần: `inject_time` /
`inject_timestamp` trong fault list, `Time` / `TimeStamp` trong metric CSV.
Pipeline Giai đoạn 1 (`legacy/nezha_setup/prepare_nezha_data.py`) dùng cột
epoch.

**Phát hiện.** Hai cột không khớp nhau ở hai chỗ:

1. Ngày **2023-01-29**, 24 trên 28 lần tiêm lỗi có `inject_timestamp` chậm hơn
   `inject_time` đúng 8 tiếng (dataset thu ở UTC+8; cột epoch bị ghi sai múi
   giờ). File metric của ngày đó đi theo `inject_time`.
2. Toàn bộ 1.209 dòng của
   `2022-08-22/metric/adservice-5f6585d649-fnmft_metric.csv` có `TimeStamp`
   vượt trước cột `Time` của chính nó khoảng 6,3 năm.

Các cột wall-clock khớp nhau trên cả bốn ngày.

**Quyết định.** Mặc định join theo cột wall-clock (`time_source="wall"` trong
`scripts/nezha_windows.py`). Giữ lại `--time-source epoch` để tái lập đúng nhãn
của Giai đoạn 1.

**Hệ quả — quan trọng cho Tuần 3.** Số nhãn thay đổi:

| Nguồn thời gian | Fault window | Lần tiêm lỗi có nhãn |
|---|---|---|
| epoch (như Giai đoạn 1) | 527 | 75 / 101 |
| wall-clock (dùng từ nay) | 704 | 101 / 101 |

Baseline Giai đoạn 1 (Precision 0.32, FPR 0.046) được đo trên **nhãn epoch**.
Cổng chặn Tuần 3 vì vậy phải chạy hai lần:

1. `--time-source epoch` để đối chiếu với con số 0.32 / 0.046. Đây mới là phép
   kiểm tra "port đúng hay sai".
2. `--time-source wall` để lấy con số baseline chính thức báo cáo trong luận
   văn. Con số này sẽ **khác** 0.32 / 0.046 và điều đó là đúng, không phải lỗi
   port.

Nếu bỏ qua bước 1, không phân biệt được "port sai" với "nhãn đã sửa".

---

## 2026-08-31 — QĐ-003. Định nghĩa cửa sổ và quy tắc gán nhãn

**Quyết định.** Một cửa sổ = **một mẫu metric của một pod = 60 s**, vì file
metric của Nezha lấy mẫu 60 s một lần. Toàn corpus: **95.660 cửa sổ**, trong đó
**704 fault** (0,74%).

`window_id = sha1(f"{service}|{pod}|{start_ts}")[:16]`, deterministic theo
`docs/Final_Thesis_Phase2/03-schemas-and-contracts.md` §1.1. Tài liệu 03 ghi
`hash(service + start_ts)`; ở đây thêm `pod` vì một service có thể có nhiều
replica sống cùng lúc và ground truth gắn vào pod. Không có `window_id` nào
trùng trên toàn corpus.

Quy tắc gán nhãn giữ nguyên của Giai đoạn 1: cùng pod **và** `start_ts` nằm
trong `[inject_ts − 60 s, inject_ts + 360 s]`.

---

## 2026-08-31 — QĐ-004. Split chốt cứng: nhóm theo lần tiêm lỗi, có vùng đệm

**Bối cảnh.** `02-data-and-experiment-protocol.md` §2 chỉ yêu cầu stratified
theo loại lỗi, seed 42, tỷ lệ 20/30/50.

**Quyết định.** Thêm hai ràng buộc chống rò rỉ, cả hai đã ghi trong docstring
của `scripts/make_splits.py`:

1. **Nhóm theo `injection_id`.** Cả 7 cửa sổ sinh ra từ một lần tiêm lỗi mô tả
   cùng một sự kiện. Chia lẻ chúng thì mô hình tinh chỉnh trên `val` sẽ được
   chấm trên các cửa sổ nó đã thấy. Đơn vị gán là lần tiêm lỗi, không phải cửa
   sổ.
2. **Vùng đệm 600 s.** Cửa sổ normal cùng pod, cách một lần tiêm lỗi dưới 600 s
   thì bị **loại khỏi cả ba split** (597 cửa sổ). Chúng vẫn nằm trong
   `data/window_index.csv`, chỉ không thuộc split nào.

Cửa sổ normal còn lại được gán theo khối `ngày|pod`.

**Kết quả.**

| Split | Cửa sổ | Fault window | Lần tiêm lỗi | Tỷ lệ thực |
|---|---|---|---|---|
| dev | 19.316 | 149 | 21 | 20,3% |
| val | 28.898 | 209 | 30 | 30,4% |
| test | 46.849 | 346 | 50 | 49,3% |

**Không lấy mẫu bớt cửa sổ normal.** Tỷ lệ mất cân bằng 1:135 được giữ nguyên
trong cả ba split vì Precision phụ thuộc trực tiếp vào tỷ lệ này; cân bằng lại
sẽ thổi Precision lên và làm hỏng cổng chặn Tuần 3. `tests/test_splits.py` canh
điều kiện này.

**Chốt cứng.** Ba file `data/splits/{dev,val,test}.json` đã commit. Sinh lại
phải ghi lý do vào commit message và thêm một mục mới trong file này. Kiểm tra
bằng `python scripts/make_splits.py --check`.

---

## 2026-08-31 — QĐ-005. `test` chưa bị chạm

Theo `02` §2.3, `test` không được chạy trước Tuần 11. Đến thời điểm này chưa có
thực nghiệm nào chạy trên bất kỳ split nào — mới chỉ sinh ra split. Ghi lại để
sau này đối chiếu.

---

## 2026-08-31 — QĐ-006. Vá `pyproject.toml` để `pip install -e` chạy được

`pip install -e ".[dev]"` (bước setup ở `07-setup-guide.md` §4) thất bại vì
setuptools thấy nhiều thư mục top-level (`data/`, `infra/`, `paper/`,
`archive/`, `legacy/`) và từ chối flat-layout discovery. Đã thêm khối
`[build-system]` và `[tool.setuptools.packages.find]` giới hạn ở
`packages*`, `services*`, `eval*`. Đồng thời thêm `python-dotenv` vào
dependencies vì bước kiểm tra môi trường ở `07` §11 dùng nó.

Môi trường hiện tại: `.venv` trên **Python 3.14.5** (máy chỉ có bản này). Mọi
dependency trong `pyproject.toml` cài được, không phải hạ phiên bản.

---

## 2026-08-31 — QĐ-007. Dựng MVP dashboard trước tiến độ, chọn React + Vite

**Bối cảnh.** Roadmap xếp dashboard vào Tuần 18. Việc dựng sớm ở Tuần 1 là
**lệch thứ tự, không lệch phạm vi**: `06-scope-guard.md` §3 có mục
"[x] Dashboard 4 màn hình" trong danh sách in-scope.

**Vì sao dựng sớm.** Bốn màn hình trong `01` §6.7 là hợp đồng ngược cho cả
pipeline: chúng quy định `services/api` phải trả gì, và do đó ClickHouse phải
lưu gì. Dựng vỏ trước với dữ liệu giả làm lộ ra sớm những trường còn thiếu
trong `03`, rẻ hơn nhiều so với phát hiện ở Tuần 18. Nó cũng cho một vật thể
chạy được để chụp hình đưa vào báo cáo ngay từ bây giờ, đúng tinh thần cuốn
chiếu.

**Quyết định: React + Vite + TypeScript + Tailwind + Recharts + react-flow
(`@xyflow/react`).**

| Phương án | Vì sao không chọn |
|---|---|
| Streamlit | Nhanh nhất để dựng, nhưng không vẽ được đồ thị lan truyền tương tác — mà đó chính là màn hình gây ấn tượng nhất khi bảo vệ (`01` §6.7). |
| FastAPI + Jinja + HTMX + Chart.js | Ít phụ thuộc nhất, nhưng phải tự viết layout đồ thị và tự quản lý trạng thái lọc. |
| **React + Vite (đã chọn)** | `@xyflow/react` cho đồ thị lan truyền kéo–thả, zoom, tô sáng đường root cause; Recharts cho thanh sai số CI 95%; Vite dev server có sẵn proxy sang FastAPI. |

**Đây có phải "web framework nặng" mà `06` §4 cấm không? Không.** Điều bị cấm
là Next.js / SSR / hệ thống thiết kế đầy đủ. Ở đây là một SPA tĩnh, build ra
một file JS, không có backend riêng, không có bước triển khai riêng.

**Ranh giới đã đặt để không trượt vào sản phẩm hoá.**

1. **Đúng bốn màn hình.** Danh sách sự cố là một tab trong Timeline chứ không
   phải màn hình thứ năm.
2. **Chỉ đọc.** Không có form, không có mutation, không có màn hình cấu hình
   (`06` §6.4).
3. **Chỉ light mode** (`06` §4 cấm dark mode).
4. **Màn hình không bao giờ import `mock/`.** Chúng chỉ gọi interface
   `DataSource` trong `src/api/client.ts`. Tuần 18 chỉ cần đặt
   `VITE_DATA_SOURCE=http` là chạy với dữ liệu thật, không sửa màn hình nào.
5. **Dải cảnh báo "dữ liệu giả"** hiện thường trực trên mọi màn hình khi chạy
   bằng fixture, để không ai chụp màn hình rồi đưa vào luận văn như kết quả
   thật.

**Trực quan hoá.** Bảng màu đã chạy qua bộ kiểm định mù màu (`ALL CHECKS PASS`,
light mode, nền `#fcfcfb`) và ghi lại trong `src/theme/tokens.ts`. Bốn ràng
buộc được giữ: một biểu đồ chỉ một trục (chỉ số 0–1 và độ trễ ms nằm ở hai biểu
đồ khác nhau); màu đi theo biến thể chứ không theo thứ hạng; danh tính luôn có
ký hiệu và nhãn chữ kèm màu; mọi biểu đồ đều có bảng số tương ứng.

**Kiểm chứng.** `npm run check` = typecheck + `scripts/smoke.tsx`. Smoke test
render cả bốn màn hình trong jsdom, chờ dữ liệu về, rồi khẳng định biểu đồ có vẽ
ra mark và bảng có dữ liệu — `tsc` không bắt được lớp lỗi đó. Đã bắt được một
lỗi thật ngay khi viết: alias `@/` mới chỉ khai trong `tsconfig.json` nên
TypeScript hiểu còn Vite thì không.
**Chưa làm.** Chưa nối API thật (Tuần 18). Bundle 859 kB chưa chia nhỏ;
`@xyflow/react` là phần nặng nhất, nếu cần thì lazy-load riêng màn hình 3.

---

## 2026-09-03 — QĐ-008. Toán học hoá chuẩn tắc và tách bạch ký hiệu Fusion Score & Rescue Score

**Bối cảnh.** Góp ý chiến lược từ phản biện (`5_diem_can_sua_chien_luoc_bao_luan_van.docx`, Điểm 1 & 2)
chỉ ra hai khiếm khuyết trong tài liệu và bản nháp trước:
1. Việc cộng trực tiếp `GraphDistance` vào điểm xếp hạng ranking bị sai chiều (khoảng cách càng lớn thì mức độ liên quan phải càng nhỏ).
2. Việc cùng dùng ký hiệu `(α, β, γ)` cho cả Fusion Score (RAG context ranking) và Rescue Score (candidate promotion) gây nhầm lẫn về mục tiêu nghiên cứu và vai trò của từng cơ chế.

**Quyết định.**
1. **Tách bạch ký hiệu và phạm vi áp dụng:**
   - **Fusion Score (Nhánh A — Paper & Luận văn):** Dùng bộ trọng số `(α, β, γ)` với `α + β + γ = 1`, `α, β, γ >= 0`.
     `Score_fusion(c | s0, t0) = α·BM25_norm(c, q) + β·TimeSim(tc, t0) + γ·GraphSim(sc, s0)`.
     Trong đó:
     - `BM25_norm(c, q)`: Chuẩn hóa Min-Max trên tập context ứng viên.
     - `TimeSim(tc, t0) = exp(- |tc - t0| / τ_time)`: Hàm phân rã thời gian số mũ (`τ_time = 300 s`).
     - `GraphSim(sc, s0) = 1 / (1 + d_G(sc, s0))`: Nghịch đảo khoảng cách đồ thị có hướng từ trace (hoặc `exp(-d_G / τ_graph)`). Khắc phục triệt để lỗi cộng trực tiếp khoảng cách.
   - **Rescue Score (Nhánh B — Luận văn):** Dùng bộ trọng số `(η1, η2, η3)` và ngưỡng `τ` (`η1 + η2 + η3 = 1`).
     `RescueScore(w | A) = η1·Λ_log(w) + η2·Φ_topo(w, A) + η3·Δ_time(w, A) >= τ`.
     Trong đó:
     - `Λ_log(w) = 1 - exp(- N_err(w) / k_log)`: Mật độ log lỗi bão hòa (`k_log = 10`), kháng log storm.
     - `Φ_topo(w, A) = max_{s_a ∈ S_A} [1 / (1 + d_G^undirected(s_w, s_a))]`: Độ cận kề topology vô hướng với tập alert đang hoạt động.
     - `Δ_time(w, A) = max_{t_a ∈ T_A} exp(- |t_w - t_a| / σ_rescue)`: Độ cận kề thời gian với sự cố (`σ_rescue = 300 s`).
2. **Hệ quả kiến trúc & cấu hình:**
   - Đồng bộ hóa các tài liệu `01-architecture-design.md`, `02-data-and-experiment-protocol.md`, `03-schemas-and-contracts.md`, `04-implementation-roadmap.md`, `06-scope-guard.md`.
   - Cấu hình YAML đổi `rescue.alpha, beta, gamma` thành `rescue.eta1, eta2, eta3, tau`.
   - `hybrid_bm25_graph` được định nghĩa rõ: hỗ trợ cả `fusion_mode: weighted` (chính, Paper core) và `fusion_mode: rrf` (baseline phụ không tham số).

---

## 2026-09-03 — QĐ-009. Cổng chặn Tuần 2: rolling buffer cho Isolation Forest, hoãn Rescue Score, và lỗi dữ liệu NaN latency

**Bối cảnh.** Tuần 2 port `IsolationForestDetector` từ
`legacy/src/detectors/isolation_forest_detector.py` sang `services/detector/`,
theo nguyên tắc "bọc, đừng viết lại" (`07-setup-guide.md` §8.1). Ba vấn đề
phát sinh trong quá trình port, không có trong roadmap gốc.

**1. Lệch đơn vị cửa sổ giữa Giai đoạn 1 và Giai đoạn 2.**
GĐ1 tính mean/std/min/max/last/delta trên nhiều mẫu thô trong một
`MetricWindow` (`window_size=120s` trên metric lấy mẫu 60s ⇒ ~2 điểm/cửa sổ).
`TelemetryWindow` của GĐ2 (QĐ-003) chỉ có đúng một điểm/60s. Áp công thức GĐ1
trực tiếp lên một điểm sẽ luôn cho std=0, delta=0 — vô nghĩa.

**Quyết định (người dùng chọn qua AskUserQuestion).** Giữ một rolling buffer
theo từng service (`_ServiceBuffer`, mặc định `buffer_size=2` ≈ 120s lịch sử ở
tần suất lấy mẫu 60s của Nezha, khớp `window_size=120s` của GĐ1) và tính công
thức GĐ1 trên buffer đó thay vì trên một `TelemetryWindow` đơn lẻ. `fit()`
replay buffer theo thứ tự thời gian trên toàn bộ tập fit để tránh lệch phân
phối giữa train và serve; buffer sống (`score()`) bắt đầu rỗng sau khi `fit()`
xong, không rò rỉ từ tập train.

**Hệ quả — cold-start guard.** Điểm cửa sổ đầu tiên của một service có lịch sử
một-điểm (std=0/delta=0 suy biến), về cấu trúc khác thường so với phần lớn
vector train (đa số 2-điểm) bất kể giá trị metric thật là gì. Nếu không chặn,
`is_candidate()` có thể bật/tắt cảnh báo chỉ vì buffer chưa đầy, không phải vì
bất thường thật. Đã thêm `_ServiceBuffer.is_full()`; `is_candidate()` luôn trả
`False` khi buffer chưa đầy, dù `score` cao. Kiểm chứng bằng
`tests/test_isolation_forest_detector.py` (`test_cold_start_first_point_can_look_unusual`,
`test_is_candidate_false_during_cold_start_even_if_score_is_high`).

**2. Rescue Score (nhánh "else" của SS6.2) chưa cài ở Tuần 2 — hoãn có chủ ý.**
Hai lý do: (a) `packages/schemas/loaders.py` chưa nạp `logs`/`spans` vào
`TelemetryWindow` (thiết kế có chủ ý của module đó, chưa ai yêu cầu chiến lược
join log/trace), mà `Λ_log(w)` trong Rescue Score (QĐ-008) cần mật độ log lỗi;
(b) `04-implementation-roadmap.md` đặt ablation Rescue Score ở Tuần 8 (Tháng
2), bảng việc Tuần 2 không nhắc đến. `IsolationForestDetector` vì vậy chỉ sinh
`AlertCandidate(source="metric")`, không có nhánh Rescue.

**3. Lỗi dữ liệu: chuỗi literal `"NaN"` trong 6 cột latency percentile.**
Chạy dry-run trên dữ liệu Nezha thật gây `ValueError: inf or nan encountered
in data` tại `statistics.pstdev`. Quét toàn corpus: 6 cột
`PodClientLatencyP90/95/99(s)`, `PodServerLatencyP90/95/99(s)` chứa chuỗi
`"NaN"` ở các cửa sổ 0 request (percentile không xác định, không phải độ trễ
0) — **27.335 / 95.660 dòng (28,58%)**, tổng **83.695 giá trị** trên toàn
corpus.

**Quyết định.** `packages/schemas/loaders.py::_row_to_window` bỏ giá trị metric
không hữu hạn (`not math.isfinite(parsed)`) — coi là "thiếu", không parse
thành 0.0 hay `inf`, vì cả hai đều mô tả sai một cửa sổ nhàn rỗi. Hồi quy:
`tests/test_loaders.py`.

**Kiểm chứng cổng chặn Tuần 2 (DoD `04` dòng 30–42).** Trên dữ liệu Nezha thật
(không cần Docker): fit trên toàn bộ split dev (19.316 cửa sổ) trong ~24,9s;
replay 50 cửa sổ đầu (`scripts/replay_smoke.py`) trong ~10,5s, sinh 14
`AlertCandidate`. Toàn bộ 32 test đơn vị (`pytest tests/ -q`) pass. Vế "ghi vào
ClickHouse" của DoD được kiểm chứng sau đó, ngày 2026-09-07 — xem QĐ-010.

---

## 2026-09-07 — QĐ-010. Hai lỗi hạ tầng Docker khi kiểm chứng cổng chặn Tuần 2, đã vá trong `docker-compose.yml`

**Bối cảnh.** Mở Docker Desktop và chạy `docker compose --profile dev up -d`
lần đầu trên máy này (Windows, Docker Desktop/WSL2) để chốt vế còn lại của DoD
Tuần 2 (QĐ-009). Hai lỗi hạ tầng gặp phải, không liên quan đến logic pipeline.

**1. Cổng host 9000 đã bị chiếm bởi phần mềm quản lý của công ty.**
`docker compose up -d` tạo container `clickhouse` nhưng không khởi động được:
`ports are not available: exposing port TCP 0.0.0.0:9000`. Xác định bằng
`Get-NetTCPConnection -LocalPort 9000` + `tasklist` rằng cổng 9000 bị giữ vĩnh
viễn bởi `ZSATunnel.exe` (tiến trình VPN/proxy Zscaler chạy nền trên máy công
ty) — không phải xung đột tạm thời, không được và không cần tắt tiến trình
này.

**Quyết định.** Đổi cổng host cho giao thức TCP gốc của ClickHouse từ
`9000:9000` thành `9004:9000` trong `docker-compose.yml`. Không ảnh hưởng
pipeline: `packages/storage/clickhouse.py` dùng `clickhouse_connect`, giao
tiếp qua HTTP ở cổng 8123 (không đổi); cổng 9000 chỉ dùng cho `clickhouse-client`
gõ tay, không có trong luồng chạy tự động nào.

**2. `./volumes/clickhouse` (bind mount) làm insert thất bại vì lỗi quyền ghi.**
Sau khi vá lỗi cổng, `scripts/replay_smoke.py` chạy hết fit + replay nhưng
insert vào ClickHouse báo `DatabaseError: ... filesystem error: in rename:
Permission denied`. Nguyên nhân: ClickHouse ghi dữ liệu bằng cách tạo thư mục
tạm rồi `rename()` sang tên chính thức (atomic insert); thao tác `rename` này
thất bại trên một bind mount trỏ vào ổ đĩa Windows chia sẻ qua WSL2 (khác
`postgres`, vốn healthy ngay với cùng kiểu bind mount `./volumes/postgres` vì
không dùng cơ chế rename tương tự).

**Quyết định.** Đổi volume của service `clickhouse` từ bind mount
`./volumes/clickhouse:/var/lib/clickhouse` sang named volume Docker
(`clickhouse-data:/var/lib/clickhouse`, khai ở khối `volumes:` cấp cao nhất
của `docker-compose.yml`). Named volume do Docker quản lý trực tiếp trên
filesystem của máy ảo WSL2, không đi qua lớp chia sẻ ổ đĩa Windows nên
`rename()` hoạt động bình thường. `postgres` giữ nguyên bind mount vì không có
lỗi.

**Kiểm chứng.** Sau hai thay đổi trên: `docker compose --profile dev up -d`
đưa cả hai container về `healthy`; `SHOW TABLES FROM aiops` liệt kê đúng
`fact_alert_evaluation` và `fact_retrieval_trace` (tự tạo từ
`infra/clickhouse/init.sql`); `scripts/replay_smoke.py --windows 50` chạy
xong, in "Wrote 50 rows to fact_alert_evaluation (14 alert candidates)"; truy
vấn trực tiếp `SELECT count(), sum(candidate_source='metric') FROM
aiops.fact_alert_evaluation WHERE run_id='week2-smoke'` trả về `50  14`,
khớp chính xác với output script. DoD Tuần 2 coi như qua hoàn toàn — xem
`docs/CURRENT-WEEK.md`.

**Hệ quả cho người dùng khác trên máy khác.** Named volume cho `clickhouse`
là lựa chọn an toàn hơn bind mount trên Windows nói chung (không riêng lỗi
Zscaler), nên giữ nguyên kể cả trên máy không có Zscaler. Cổng `9004` chỉ là
vá cho máy này; nếu máy khác không có gì chiếm cổng 9000, đổi lại
`docker-compose.yml` cho khớp môi trường đó không bắt buộc vì client chỉ dùng
8123.

---

## 2026-10-18 — QĐ-011. Đổi hướng GĐ2: từ "so sánh biến thể RAG" sang giải pháp CTAV + chứng minh, giữ platform demo; xếp lại lịch

**Bối cảnh.** GVHD yêu cầu GĐ2 phải đưa ra một giải pháp và chứng minh giải pháp đó,
không chỉ thực nghiệm như GĐ1. Kế hoạch cũ (Nhánh A = so sánh 5 biến thể RAG) vẫn là
thực nghiệm. Paper ICAETM 2026 đã cho thấy topology tăng recall (0.58 → 0.74) nhưng tăng
báo động giả trên traffic bình thường (7 → 137), F1 giảm (0.703 → 0.476) — một vấn đề
cụ thể chưa có lời giải. Review ngày 2026-10-18 còn phát hiện: (1) toàn bộ baseline GĐ1
Phase 4/5 (P 0.32, FPR 0.046, F1 không RAG 0.000, F1 có Rescue 0.781) đo bằng judge
`mock`; (2) `hybrid_bm25_graph` — lõi của paper — vừa nằm ở Tuần 10 vừa đứng đầu danh
sách cắt; (3) Tuần 3–7 không có tiến độ.

**Quyết định (người dùng yêu cầu cập nhật plan theo hướng này).**
1. Mục tiêu GĐ2: đề xuất và chứng minh **CTAV** = C1 Fusion Score topology (paper) +
   C2 asymmetric gating θ_topo > θ_local + C3 evidence anchoring + C4 adaptive two-tier
   routing (+ C5 Rescue Score); Nhánh B = RCA agent trên nền CTAV; platform demo giữ nguyên.
   Chi tiết: `docs/Final_Thesis_Phase2/08-research-direction.md`.
2. Chứng minh bằng giả thuyết H0–H5, đăng ký trước khi chạm `test`, kiểm định bootstrap
   CI + McNemar, ablation từng thành phần, ≥ 3 lần chạy.
3. Retrieval thu gọn còn `bm25_hybrid` và `hybrid_bm25_graph`; `temporal`/`graph` thành
   ablation của C1; `cross_modal` và RRF cắt (ghi `docs/ideas.md`).
4. Ngưỡng gating ký hiệu θ_local, θ_topo (không dùng η như paper, tránh trùng η1..η3 của
   Rescue Score — QĐ-008).
5. Lịch: giữ mốc bảo vệ Tuần 24 (tuần 2027-02-08); việc của Tuần 3 cũ làm ở Tuần 8;
   `test` chạm ở Tuần 16 thay vì Tuần 11; không còn tuần đệm; thứ tự cắt mới ở `04` §8.
6. Bỏ chỉ tiêu "F1 ≥ 0.78" (gốc từ số mock); chỉ tiêu mới theo H2–H5 (`00-INDEX.md`).

**Tài liệu đã cập nhật:** `00-INDEX.md`, `01` §6.3–6.4, `02` §5.3–5.4 và §6.5, `03` §1.3,
§1.4, §1.6, `04` (viết lại từ Tuần 8), `06` §1–§3, §4, §8, §10, `08`, `AGENTS.md`,
`docs/CURRENT-WEEK.md`.

**Còn mở:** Q1–Q5 ở `08` §9 (judge chính, phạm vi đánh giá, xử lý metric thiếu, lịch sử
buffer, mốc bảo vệ) — chốt đầu Tuần 8.

---

## 2026-10-18 — QĐ-012. Định nghĩa lại cổng chặn "tái lập baseline" thành hai cổng G-port và G-paper

**Bối cảnh.** Cổng chặn Tuần 3 cũ yêu cầu Precision ≈ 0.32 (±0.03), FPR ≈ 0.046 trên
"300 window đầu của dev". So với cấu hình đã sinh ra con số đó
(`legacy/nezha_setup/config/experiment_phase4_benchmark.yaml`), `eval/configs/bm25_baseline.yaml`
khác ở: ngưỡng detector (0.85 vs 0.95), cách fit (toàn dev vs 1.000 cửa sổ đầu), judge
(LLM thật vs `mock`), gate (không có vs 0.80/0.98, tối đa 30 lần gọi), tập cửa sổ (dev
theo thời gian, ~2 fault, vs `paper_300` đóng băng, 16 fault / 284 normal), đơn vị cửa
sổ (60 s vs 120 s bước 60 s). Thêm nữa P = 6/19, nên lệch 1 TP đã ra ngoài ±0.03. Cổng
cũ sẽ trượt dù port đúng, và không nói được lỗi nằm ở tầng nào.

**Quyết định.**
- **G-port (Tuần 9):** `eval/configs/gd1_phase4_parity.yaml` đúng cấu hình GĐ1 Phase 4,
  chạy trên `paper_300` ánh xạ sang `window_id` GĐ2. So từng tầng với đầu vào của GĐ1:
  retrieval (40 candidate từ audit GĐ1 → top-6 trùng doc ID), judge mock (verdict trùng),
  toàn pipeline (P 0.3158, FPR 0.0458, recall 0.375; lệch ≤ 1 cửa sổ mỗi ô ma trận nhầm
  lẫn, giải thích được), detector (so phân phối điểm, không đòi trùng tuyệt đối do đơn vị
  cửa sổ khác — QĐ-009).
- **G-paper (Tuần 10):** `eval/configs/paper_viewA_replay.yaml` tái lập Table 1 của paper
  trên `paper_500` từ cache Gemini, cache hit 100%.
- `bm25_baseline.yaml` giữ lại làm điểm xuất phát cho H0 trên split GĐ2 (Tuần 11), không
  còn là config của cổng chặn.

---

## 2026-10-18 — QĐ-013. Judge duy nhất là `gemini-2.5-flash-lite` qua API; không chạy LLM local, không local-first

**Bối cảnh.** Q1 của `08` §9. Kế hoạch cũ port nguyên local-first (llama3.2:3b qua
Ollama, fallback Gemini Flash Lite). Người dùng cho biết máy thực nghiệm không đủ tài
nguyên chạy LLM local, nên sẽ tập trung vào LLM API, nhưng cần lý do hợp lý để trình bày.

**Quyết định.** Mọi thực nghiệm chính (H0–H5) dùng một model API cố định
`gemini-2.5-flash-lite`, temperature 0, cùng prompt; không local-first, không fallback
sang model khác. Lỗi API: retry có trần, hết retry ⇒ `manual_review` + ghi log. Backend
`mock` chỉ dùng cho G-port.

**Lý do** (đầy đủ ở `08` §4.1):
1. Judge là biến cố định của thiết kế thực nghiệm; câu hỏi nghiên cứu nằm ở retrieval +
   chính sách quyết định.
2. Local-first tạo biến ẩn: model nào chấm một alert phụ thuộc lỗi/timeout của model local
   ⇒ so sánh giữa các cấu hình không còn có kiểm soát, không tái lập được.
3. Paper đo bằng `gemini-2.5-flash-lite`; cùng model mới tái lập được paper từ cache (G-paper).
4. GĐ1 đã đo (báo cáo GĐ1 §4.7.5, §4.8.4, qwen2.5:1.5b, 45 cửa sổ): 4/6 lần gọi phải
   chuyển sang Gemini (3 do `local_error`); độ trễ 4.585 ms vs 338 ms; F1 0.769 vs 0.800.
5. Phần cứng không đủ cho model local đủ lớn ở quy mô hàng nghìn lần gọi mỗi run.
6. Chi phí API thấp: paper đo ≈ 0,00013 USD/lần chấm (BM25), ≈ 0,00034 USD (topology);
   policy C2/C3 chạy lại trên cache không tốn lần gọi.
7. Nezha là benchmark công khai ⇒ không có vấn đề riêng tư khi gửi dữ liệu ra API.

**Hệ quả.**
- Cache key thêm `repeat` (mặc định 0): `sha256(prompt + model + temperature + max_tokens + repeat)`.
  Với temperature 0 + cache, "3 lần chạy" cho cùng kết quả; phương sai đo bằng
  `repeat ∈ {0, 1, 2}` trên tập con. Sửa quy tắc 4 trong `AGENTS.md`.
- Mỗi bản ghi lưu model id/phiên bản trả về để chống trôi phiên bản model.
- Demo bảo vệ chạy offline hoàn toàn từ cache.
- `eval/configs/bm25_baseline.yaml` đổi khối `judge` sang `backend: api`, `model: gemini-2.5-flash-lite`.
- Ollama không còn là yêu cầu cài đặt (`07` §1). Local-first được trình bày như kết quả GĐ1 và
  hướng GĐ3 (`docs/ideas.md`).

**Tài liệu đã cập nhật:** `00-INDEX.md` (bảng kế thừa, ngăn xếp công nghệ), `01` §5.4, §6.4,
sơ đồ §3, §7; `02` §3.1; `03` §1.4; `04` Tuần 8; `06` §3; `07` §1; `08` §4.1, §5.2, §9;
`AGENTS.md`; `docs/CURRENT-WEEK.md`; `docs/ideas.md`.

**Cần kiểm ở Tuần 9:** số candidate thật trên `val` ⇒ ước tính chi phí mỗi run và tổng
ngân sách API cho Chặng 2–3, ghi vào file này.

---

## 2026-10-18 — QĐ-014. Lộ trình theo cột mốc M0–M12 thay cho tuần; bắt buộc báo cáo sau mỗi mốc

**Bối cảnh.** QĐ-011 xếp lại lịch theo tuần lịch ("Tuần 8"), trong khi việc đang làm là
"Tuần 3" của bản gốc — người dùng thấy nhầm. Người dùng yêu cầu tổ chức lại theo cột mốc
(không cần theo tuần) và sau mỗi mốc phải có log ghi: cần review gì, plan cho mốc tiếp
theo, kết quả hiện tại, vấn đề cần người dùng giải quyết.

**Quyết định.**
1. `04-implementation-roadmap.md` viết lại thành 13 mốc M0–M12, mỗi mốc có DoD; cổng chặn:
   M0 (nhãn), M2 (G-port), M3 (G-paper), M4 (H0), M8 (G-test). Hạn ghi kèm chỉ là mục
   tiêu mềm để so với mốc bảo vệ (tuần 2027-02-08). Ánh xạ tuần cũ → mốc ở `04` §11.
2. Đóng một mốc = DoD đạt + báo cáo `docs/milestones/M<n>-<ten>.md` theo mẫu
   `docs/milestones/README.md`, đủ bốn phần: **Kết quả hiện tại · Cần review gì · Vấn đề
   cần bạn giải quyết · Plan cho mốc tiếp theo** + người dùng đã xem. Chưa có báo cáo thì
   chưa sang mốc sau. Báo cáo mốc là "không bao giờ cắt" (`04` §9).
3. `docs/CURRENT-WEEK.md` → `docs/CURRENT-MILESTONE.md` (đang ở M1); xoá bản mẫu trống
   `docs/Final_Thesis_Phase2/CURRENT-WEEK.md`.
4. Viết bù báo cáo M0 (`docs/milestones/M0-nen-tang.md`) từ review 2026-10-18.
5. Đánh số lại: kết quả sửa detector D1/D2 ghi ở **QĐ-015** (trước đây dự kiến QĐ-014).

**Tài liệu đã cập nhật:** `00`, `01` §5, §6.5, `02` §2, §4.4, §5.3–5.4, §6, `03` §1.4, §1.6,
`04` (viết lại), `05` R-A2 và checklist, `06` §7–§10, `07` checklist, `08` §5.3, §8, §9,
`AGENTS.md`, `README.md`.

---

## 2026-10-19 — QĐ-015. M1 việc 1: sửa detector (D1–D6) — điền metric thiếu, lịch sử liên tục theo pod, chấm điểm idempotent

**Bối cảnh.** Review 2026-10-18 (`docs/milestones/M0-nen-tang.md` §2, R1–R5) tìm ra các lỗi ở
`IsolationForestDetector` port ở M0. Người dùng chọn: metric thiếu → giá trị gần nhất của
cùng pod + cờ thiếu (Q3); detector được thấy lịch sử liên tục ngoài split (Q4).

**Thay đổi.**

| # | Vấn đề | Sửa | File |
|---|---|---|---|
| D1 | Metric thiếu (latency `"NaN"` bị loader bỏ) bị điền 0.0 trong vector đặc trưng | Điền bằng giá trị quan sát gần nhất của cùng pod; pod chưa từng có → median của tập fit; thêm đặc trưng `missing_fraction` cho mỗi metric (7 đặc trưng/metric thay vì 6) | `services/detector/isolation_forest.py` |
| D2 | Buffer chỉ thấy cửa sổ thuộc split → cửa sổ khởi phát lỗi có lịch sử từ ≥ 10 phút trước | `NezhaReplaySource(include_history=True)` phát mọi cửa sổ theo thời gian, split chỉ đánh dấu cửa sổ được chấm (`is_evaluated`); `detector.observe()` cho cửa sổ ngoài split; `fit(windows, train_ids)` dùng lịch sử đầy đủ nhưng chỉ lấy cửa sổ trong `train_ids` làm mẫu huấn luyện. Không dùng nhãn của cửa sổ ngoài split | `services/replayer/nezha_source.py`, `isolation_forest.py` |
| D3 | `score()` gọi hai lần là đẩy buffer hai lần | Đẩy idempotent theo `window_id`; `is_candidate()` chỉ đúng cho cửa sổ vừa được đẩy cuối cùng | `isolation_forest.py` |
| D4 | mypy dừng ngay (stub numpy cần ≥ 3.12); ruff 11 lỗi | `[tool.mypy] python_version = "3.12"`; sửa hết lỗi ruff | `pyproject.toml` |
| D5 | Chạy lại smoke cùng `run_id` nhân đôi dòng ClickHouse | `run_exists()`; `replay_smoke.py` bắt buộc `--run-id` và từ chối `run_id` đã có | `packages/storage/clickhouse.py`, `scripts/replay_smoke.py` |
| D6 | Buffer theo service, `TelemetryWindow` không có pod | Thêm `TelemetryWindow.pod` (`03` §1.1); buffer theo pod, fallback service | `packages/schemas/models.py`, `loaders.py` |

Phần còn lại của D6 (đưa `buffer_size`, cách fit vào `eval/configs/`; bỏ phụ thuộc
`packages` → `scripts`) dời sang M2 cùng harness.

**Kết quả.** Bảng QĐ-015-1. Detector trên split dev, fit và chấm cùng dev (in-sample, như
smoke M0), threshold 0.85, `buffer_size` 2, seed 42. Script đo: xem phụ lục báo cáo M1.

| Biến thể | Candidate | TP | FP | Recall detector | FPR |
|---|---|---|---|---|---|
| Trước (code M0) | 2.895 | 67 | 2.828 | 0.4497 | 0.1475 |
| Chỉ D1 + D6 (không lịch sử) | 2.896 | 66 | 2.830 | 0.4430 | 0.1476 |
| **Sau: D1 + D2 + D6** | **2.898** | **73** | **2.825** | **0.4899** | **0.1474** |

- 149 fault window dev: trước có 18/138 cửa sổ có mẫu liền trước không phải t−60 s; sau:
  137 cách đúng 60 s, 12 cách 59 hoặc 61 s (lệch nhịp lấy mẫu), 0 cold start ⇒ **149/149 có
  mẫu liền trước thật**.
- 4.164/19.316 cửa sổ dev (21,6%) có ít nhất một metric được điền thay vì 0.0.
- Mức tăng recall (+6 TP) đến từ D2; D1 trung tính về khả năng phát hiện (−1 TP, trong
  nhiễu) nhưng sửa đúng ngữ nghĩa dữ liệu (QĐ-009).
- FPR detector vẫn ~0,15 ⇒ trên `val` dự kiến ~4.300 candidate/run — đầu vào cho Q2 ở M2.

**Kiểm chứng.** `py -m pytest tests/ -q` → 48 pass (thêm 16 test: điền metric, idempotent,
`observe`, buffer theo pod, `train_ids`, chế độ history của replayer, `run_exists`);
`py -m mypy packages services` → sạch; `py -m ruff check .` → sạch.

**Smoke với ClickHouse thật** (`docker compose --profile dev up -d`, cả hai container
healthy): `py scripts/replay_smoke.py --windows 50 --run-id m1-smoke` → 50 dòng, 9 candidate,
48 s. Truy vấn trực tiếp: `run_id='m1-smoke'` có 50 dòng, 50 `window_id` khác nhau, 9
`candidate_source='metric'`. Cùng đúng 50 cửa sổ như `week2-smoke` (đều là normal): trước 14
candidate, sau 9, trùng 8 — tức 6 báo động giả của code M0 biến mất, thêm 1 mới; 50 cửa sổ
normal quá ít để kết luận. Chạy lại cùng `run_id` → script từ chối, số dòng giữ nguyên 50 (D5).

---

## 2026-10-19 — QĐ-016. M1 việc 2–5: hợp đồng retrieval/judge, kho bằng chứng, port BM25 + judge; tái lập nửa BM25 của paper từ cache; hai phát hiện về đánh giá của paper

**Bối cảnh.** Việc 2–5 của M1 (`docs/CURRENT-MILESTONE.md`). Ràng buộc từ M3 (G-paper):
prompt GĐ2 phải trùng từng byte prompt GĐ1 để trúng 100% cache Gemini của paper; đồng thời
M1 yêu cầu bỏ tag fault type khỏi truy vấn BM25 (lỗi paper §3.5). Hai yêu cầu mâu thuẫn nếu
chỉ có một chế độ, vì truy vấn GĐ1 chứa fault type.

**Quyết định.**

| # | Nội dung | File |
|---|---|---|
| 1 | 4 Protocol `01` §5, `runtime_checkable` | `packages/schemas/protocols.py` |
| 2 | `ContextEvent`, `RetrievalBudget`, `RetrievalResult`, `JudgedAlert` + trường CTAV theo `03` §1.3–1.4. Thêm `JudgedAlert.debug` (DoD M1 đòi "`JudgedAlert` có `debug`"; `08` §4.1 đòi ghi model id/phiên bản) và `AlertCandidate.pod/end_ts/metric_snapshot/top_features` (prompt GĐ1 đọc `node_id`, `time_window`, `metric_snapshot`, `top_features`) | `packages/schemas/models.py`, `03` §1 |
| 3 | Kho bằng chứng: mỗi dòng log/span Nezha → `EvidenceDoc` đúng định dạng GĐ1 (doc id, text, severity trace = WARN khi ≥ 1.000 ms, bỏ health-check, bỏ trùng). `NezhaEvidenceStore` đọc **toàn bộ** `rca_data` (4,18 M log + 4,12 M span) theo file từng phút, LRU 48 file; không lọc theo nhãn | `packages/schemas/evidence.py` |
| 4 | `bm25_hybrid` port nguyên văn công thức GĐ1. Mặc định: truy vấn không có fault type; `pool="window"` = bằng chứng của `s_0` trong ±8 phút, thống kê BM25 trên pool. Chế độ parity `pool="global"` + `extra_query_terms` (đưa lại `detector_label`, `fault_type`) chỉ dùng cho G-port/G-paper | `services/retrieval/bm25_hybrid.py`, `registry.py` |
| 5 | Judge: prompt nguyên văn; cache JSONL đọc thẳng file GĐ1, key GĐ1 + `|repeat=n` khi n > 0; `GeminiBackend` (request, retry, schema như GĐ1; ghi `modelVersion`); `MockBackend` = mock GĐ1; luật quyết định `03` §1.4 | `services/judge/` |
| 6 | Migration CTAV cho ClickHouse, idempotent | `infra/clickhouse/migrations/001_ctav_columns.sql`, `scripts/apply_clickhouse_migrations.py` |

Lý do `pool="window"`: GĐ1 tìm trên toàn corpus, lấy top `max(search_k, 20·top_k)` = 120
rồi mới lọc thời gian. Corpus GĐ1 chỉ có 11.696 event; trên 8,3 M event của Nezha đầy đủ,
120 kết quả toàn cục gần như không bao giờ rơi vào cửa sổ ±8 phút ⇒ hầu như mọi alert không
có bằng chứng. Giới hạn ở `s_0` làm baseline thành "chỉ bằng chứng cục bộ" — đúng tầng 1
của CTAV (`08` §4); bằng chứng service khác là việc của C1.

**Kiểm chứng tái lập GĐ1** (`scripts/dump_gd1_prompts.py` chạy lại pipeline Step 7 View A
của GĐ1 trên `paper_500`, biến thể `hybrid_bm25_top6`, judge ép `mock`, không gọi API, 84 s;
`scripts/check_gd1_parity.py` chạy port GĐ2 ở chế độ parity trên cùng đầu vào, 30 s):

Bảng QĐ-016-1. Port GĐ2 so với GĐ1 trên 489 lần gọi LLM của paper (BM25, full budget).

| Kiểm tra | Khớp |
|---|---|
| Prompt GĐ1 tái lập được và key có trong cache Gemini của paper | 489 / 489 |
| Top-6 doc ID của `bm25_hybrid` (parity) trùng GĐ1, đúng thứ tự | 489 / 489 |
| Chuỗi prompt GĐ2 trùng GĐ1 | 489 / 489 |
| Key cache GĐ2 trùng, trúng cache GĐ1 (không cần API key) | 489 / 489 |

Verdict của `LLMJudge` GĐ2 tính lại từ các câu trả lời đã cache: TRUE_ALERT 65 (58 fault,
7 normal), FALSE_POSITIVE 33, UNCERTAIN 391. Trên 100 fault của `paper_500`: P = 58/65 =
0,8923, R = 0,58, **F1 = 0,7030, FP = 7 — trùng Table 1 của paper** (BM25, full budget).
Nửa BM25 của cổng G-paper (M3) vì vậy đã đạt; nửa topology chờ port C1.

**Phát hiện 1 — có bằng chứng hay không gần như lộ nhãn, cả ở paper lẫn ở Nezha gốc.**
Hai nguyên nhân chồng lên nhau:

1. *Dataset:* Nezha chỉ có file log/trace cho một số phút quanh các lần tiêm lỗi (vd.
   2022-08-22: 72 phút có log trong khoảng 03:53–07:55; cả 4 ngày: 303 phút), trong khi metric
   liên tục cả ngày. Cửa sổ normal xa lần tiêm lỗi không có log/trace nào.
2. *GĐ1:* `legacy/nezha_setup/prepare_nezha_data.py` còn lọc tiếp, chỉ giữ log/trace của
   service/pod bị tiêm lỗi trong [−300 s, +600 s] quanh mỗi lần tiêm, tối đa 80 event mỗi
   nguồn (`context_filter_rule` trong `processed/summary.json`).

Bảng QĐ-016-2. Có bằng chứng hay không, theo nhãn, trên 489 lần gọi LLM của paper
(`py scripts/evidence_coverage.py`, 4 phút).

| | Fault (98) | Normal (391) |
|---|---|---|
| GĐ1/paper: top-6 không rỗng | 89 (90,8%) | 21 (5,4%) |
| GĐ2 (`NezhaEvidenceStore` đầy đủ, `pool="window"`): top-6 không rỗng | 98 (100%) | 76 (19,4%) |
| Có file log/trace trong ±8 phút | 98 (100%) | 106 (27,1%) |

Bảng QĐ-016-3. Cửa sổ của split GĐ2 có file log/trace trong ±8 phút.

| Split | Fault | Normal |
|---|---|---|
| dev | 149/149 (100%) | 4.881/19.167 (25,5%) |
| val | 209/209 (100%) | 7.427/28.689 (25,9%) |
| test | 346/346 (100%) | 11.639/46.503 (25,0%) |

Hệ quả. (i) Trong paper, 370/391 normal không có bằng chứng; 360 trong số đó được LLM gắn
true_alert và chỉ bị `require_evidence` chặn thành manual_review. FP = 7 của BM25 vì vậy chủ
yếu đến từ việc normal **không có** bằng chứng, không phải từ việc BM25 chọn bằng chứng tốt;
topology mở rộng sang service lân cận ⇒ thêm normal có bằng chứng ⇒ FP 137 — một cách giải
thích khác cho "thiên lệch xác nhận do ngữ cảnh", cần tách ra ở H1. (ii) **GĐ2 cũng mắc nếu
đánh giá trên toàn split**: ~75% normal của `val`/`test` không có log/trace nào, judge với
`require_evidence` sẽ "đúng" một cách tầm thường trên chúng. Giao thức đánh giá (Q2) phải
xử lý việc này — xem báo cáo M1 §3 V7. G-paper vẫn tái lập trên kho GĐ1 (để chứng minh port
đúng), nhưng kho này không dùng cho kết quả khoa học nào của GĐ2.

**Phát hiện 2 — confidence của Gemini chủ yếu là `anomaly_score` chép lại.** Trong 489 câu
trả lời của paper (BM25), 365 (74,6%) có `confidence` **bằng đúng** `anomaly_score` trong
prompt; 404 (82,6%) lệch ≤ 0,005. Smoke M1 lặp lại hiện tượng (0,8885 ↔ 0,8885; 0,8784 ↔
0,8784). Ngưỡng confidence (0,80 của GĐ1, θ_local/θ_topo của C2) vì thế phần lớn là ngưỡng
trên điểm detector.

**Smoke end-to-end** (`py scripts/judge_smoke.py`): detector fit trên dev (30 s), replay dev,
`bm25_hybrid` trên kho đầy đủ, judge mock và `gemini-2.5-flash-lite` thật (5 lần gọi API,
`modelVersion = gemini-2.5-flash-lite`, ~1.950 token prompt + ~460 token output mỗi lần).

Bảng QĐ-016-4. Năm candidate dev qua BM25 → judge.

| Run | Candidate | Nhãn | Pool | Mock | Gemini (conf) |
|---|---|---|---|---|---|
| `m1-judge-smoke` | cartservice 03:54 | normal | 4.032 | TRUE_ALERT | FALSE_POSITIVE (0,8885) |
| | cartservice 03:55 | normal | 4.638 | TRUE_ALERT | FALSE_POSITIVE (0,80) |
| | cartservice 03:56 | normal | 4.640 | TRUE_ALERT | FALSE_POSITIVE (0,80) |
| `m1-judge-smoke-fault` | checkoutservice 04:43 | cpu_contention | 6.816 | TRUE_ALERT | FALSE_POSITIVE (0,90) |
| | checkoutservice 04:44 | cpu_contention | 6.958 | TRUE_ALERT | TRUE_ALERT (0,8784) |

Độ trễ retrieval: 4–8 s khi phải đọc file lần đầu, 90–140 ms khi đã có trong LRU. Mock GĐ1
gắn TRUE_ALERT cho mọi context có span (luật `duration_ms=`), nên mock chỉ có giá trị cho
G-port. 5 candidate không đủ để kết luận gì về chất lượng.

**Kiểm chứng.** `py -m pytest tests/ -q` → 86 pass (thêm 38 test: protocol; định dạng doc so
trực tiếp với hàm GĐ1; bỏ trùng file chồng lấn; không rò fault type, kèm kiểm tra độ nhạy;
BM25 parity so trực tiếp `HybridRetriever` GĐ1 và top-6 thật của `paper_500`; prompt/mock so
trực tiếp code GĐ1; key cache = key GĐ1 với `repeat = 0`, khác với `repeat > 0`; cache hit
không cần API key; luật `require_evidence`, ID bịa, ngưỡng, lỗi API/JSON); `py -m mypy
packages services` → sạch; `py -m ruff check .` → sạch. Migration áp hai lần không lỗi, 100
dòng smoke M0/M1 giữ nguyên với giá trị mặc định.

**Chưa làm / dời.** `top_features` của detector GĐ2 còn rỗng; metric snapshot GĐ2 là 19
metric thô (GĐ1: 6 đặc trưng tổng hợp) — cả hai ảnh hưởng prompt của mọi run GĐ2, cần chốt
trước H0 (M4). Phụ thuộc `packages` → `scripts` tăng thêm một chỗ (`evidence.py` dùng
`scripts.nezha_windows`), gộp vào việc D6 ở M2.

---

## 2026-10-19 — QĐ-017. Chốt V7, V8, V9 sau báo cáo M1; mở M2

**Bối cảnh.** Báo cáo `docs/milestones/M1-detector-bm25-judge.md` §3 nêu ba vấn đề mới
(QĐ-016, Phát hiện 1–2). Người dùng đã xem báo cáo và chọn:

**Quyết định.**

- **V7 → (a). Kết quả chính chấm trên cửa sổ có telemetry.** Một cửa sổ "có telemetry" khi
  Nezha có ít nhất một file log/trace trong ±8 phút quanh nó (cùng lề với `bm25_hybrid`).
  Chỉ số chính (P/R/F1/FPR, CI, McNemar) tính trên tập này; toàn split báo cáo làm số phụ.
  `val`: 209 fault + 7.427 normal; `test`: 346 + 11.639. Mask được tính từ danh sách file
  của dataset, không từ nhãn, nên không rò nhãn. **Thay mặc định của Q2** (`08` §9: "toàn
  split") — Q2 coi như đã chốt; số candidate thật trên `val` vẫn đo ở M2 để ước chi phí.
  Luận văn trình bày hiện tượng "có bằng chứng ⇔ gần sự cố" như hạn chế của giao thức paper
  và lý do của giao thức GĐ2.
- **V8 → (a). Giữ prompt GĐ1 nguyên văn cho mọi biến thể** (một judge, một prompt); C2
  (M6) gating dựa trên nguồn gốc/neo bằng chứng thay vì chỉ confidence; log-prob của nhãn
  đo thêm như ablation ở M4.
- **V9 → làm ở M2.** Detector GĐ2 báo top-3 đặc trưng lệch như GĐ1 để `top_features` của
  prompt không rỗng, trước khi chạy H0 (M4).

**Hệ quả.** Harness M2 phải ghi cột `has_telemetry` cho mọi cửa sổ và tính chỉ số trên cả
hai tập. `08` §9 Q2 và `02` §4.1 cập nhật cùng commit.

---

## 2026-10-19 — QĐ-018. M2: harness, V9, D6; cổng G-port đo theo tầng; số candidate thật trên `val`

**Thay đổi.**

| Việc | File |
|---|---|
| V9: `IsolationForestDetector.top_features()` — 3 metric lệch nhất so với tập fit (max theo metric của \|x − mean\| / std), như `_top_contributing_features` của GĐ1; `build_alert_candidate(..., top_features)` | `services/detector/isolation_forest.py`, `candidates.py` |
| D6: `scripts/nezha_windows.py` → `packages/schemas/nezha.py`; `packages` không còn import `scripts`; tham số detector (`threshold`, `buffer_size`, `fit`) đọc từ config | `packages/schemas/nezha.py`, harness |
| Harness `py -m eval run --config X`: replay có lịch sử → detector → gate GĐ1 (tùy chọn, có ngân sách) → retrieval → judge; 7 file output; ClickHouse tùy chọn (`fact_alert_evaluation` có cột CTAV, `fact_retrieval_trace`); `stages: detector` | `eval/harness/runner.py`, `eval/__main__.py` |
| Chỉ số trên tập có telemetry và toàn bộ (QĐ-017); CI bootstrap 95% (multinomial trên 4 ô — tương đương lấy mẫu lại cửa sổ); McNemar chính xác | `eval/harness/metrics.py`, `stats.py` |
| `NezhaEvidenceStore.has_telemetry()` — mask QĐ-017, chỉ dùng danh sách file | `packages/schemas/evidence.py` |
| Ánh xạ cửa sổ GĐ1 → GĐ2; dump Phase 4; so từng tầng | `scripts/map_gd1_windows.py`, `dump_gd1_prompts.py --split phase4`, `scripts/gport_layers.py` |

**Ánh xạ cửa sổ.** `paper_300` = 300 cửa sổ GĐ1 đầu tiên = 300 phút liên tiếp của **một**
pod (`cartservice-579f59597d-wc2lz`, 2022-08-22 03:51–08:50); fit Phase 4 = 1.000 cửa sổ
đầu của cùng pod. Cửa sổ GĐ1 [T, T+120) chứa đúng 2 mẫu (1.000/1.000); ánh xạ sang cửa sổ
GĐ2 của mẫu cuối (lệch T + 60 s ở 568 cửa sổ, T + 61 s ở 432 — GĐ1 dựng lưới cố định, nhịp
lấy mẫu Nezha trôi 1 s). Đồng hồ epoch như GĐ1. Nhãn: GĐ1 16 fault, GĐ2 (mẫu cuối) 14 — 2
cửa sổ cuối đợt lỗi (index 41, 50) mà GĐ1 gắn fault vì mẫu đầu còn lỗi; config parity dùng
nhãn GĐ1.

**Phát hiện về Phase 4.** Lần chạy Phase 4 đã commit (code GĐ1 cũ hơn) chuyển 10 candidate
hết ngân sách LLM thành **route_alert**; cả 10 là normal. **10/13 FP của Phase 4 đến từ quy
tắc hết ngân sách, chỉ 3 từ judge.** Code GĐ1 hiện tại mặc định manual_review. Config parity
dùng `budget_exhausted_action: route_alert` để tái lập.

**Cổng G-port** (`py scripts/gport_layers.py --run gd1_phase4_parity_v1` →
`eval/results/gport_layers_phase4.json`; `py -m eval run --config
eval/configs/gd1_phase4_parity.yaml` → `eval/results/gd1_phase4_parity_v1/`):

Bảng QĐ-018-1. G-port theo tầng, mỗi tầng nhận đúng đầu vào của GĐ1.

| Tầng | Đầu vào | Kết quả | Đạt |
|---|---|---|---|
| 0. Dump GĐ1 | Chạy lại Phase 4 | 40/40 candidate trùng audit đã commit | — |
| 1. Retrieval | 40 candidate GĐ1, corpus GĐ1 | Top-6 doc ID trùng **40/40**, đúng thứ tự | Đạt |
| 2. Judge mock | Candidate + context GĐ1 | Verdict trùng **30/30** lần GĐ1 chấm | Đạt |
| 3a. Gate + ngân sách + retrieval + judge + quyết định của harness | 300 cửa sổ, 40 candidate GĐ1 | TP/FP/FN/TN **6/13/10/271 = GĐ1**, 0 cửa sổ khác | Đạt |
| 3b. Toàn pipeline GĐ2 (detector GĐ2) | 300 cửa sổ ánh xạ | 6/**19**/10/**265**: P 0,2400 (GĐ1 0,3158), R 0,375 (=), FPR 0,0669 (GĐ1 0,0458) | **Lệch FP +6** (> ±1) |
| 4. Detector | 300 cửa sổ ánh xạ | Spearman điểm 0,79; trung bình 0,604 vs 0,584; candidate 41 vs 40, chung 32 | So phân phối (QĐ-009) |

Phân rã 14 cửa sổ lệch ở tầng 3b (cả 14 đều normal; TP, FN không đổi):
- 6 cửa sổ cả hai cùng chấm nhưng verdict mock khác (index 7, 8, 11, 87, 90, 99): context
  khác vì candidate GĐ2 mang cửa sổ thời gian [T+60, T+120) và metric/top-feature GĐ2 thay cho
  [T, T+120) và 6 đặc trưng chuẩn hoá của GĐ1 ⇒ truy vấn BM25 và điểm thời gian khác. Trên 22
  cửa sổ cả hai cùng chấm, chỉ 8 có top-6 giống. Mã retrieval/judge đã đúng ở tầng 1, 2, 3a.
- 8 cửa sổ do tập candidate khác (detector, QĐ-009) và hệ quả của nó lên thứ tự tiêu ngân
  sách 30 lần gọi (index 3, 174, 175, 176, 182, 190, 198, 219).

**Đếm candidate trên `val`** (`eval/configs/val_detector_count.yaml`, chỉ detector,
threshold 0,85, fit dev, 305 s):

Bảng QĐ-018-2. Detector GĐ2 trên `val`.

| Tập | Cửa sổ | Candidate | TP | Recall detector (CI 95%) | FPR |
|---|---|---|---|---|---|
| Có telemetry (chính) | 7.636 | 1.749 | 109 / 209 | 0,52 (0,45–0,59) | 0,221 |
| Toàn split | 28.898 | 5.677 | 109 / 209 | 0,52 | 0,194 |

Chi phí ước tính mỗi run trên tập chính: 1.749 lần gọi × ~0,00038 USD (≈ 1.950 token prompt
+ 460 token output đo ở smoke M1, giá 0,10/0,40 USD mỗi 1 M token) ≈ **0,67 USD**; toàn split
≈ 2,2 USD. Thời gian ở giới hạn 15 lần/phút của GĐ1: ≈ 2 giờ mỗi run trên tập chính —
giới hạn thực tế là tốc độ, không phải tiền.

**Kiểm chứng.** `py -m pytest tests/ -q` → 100 pass (thêm: top_features, harness stats/metrics/
gate/quyết định/config); mypy `packages services eval` sạch; ruff sạch; `make_splits.py
--check` khớp. Ghi ClickHouse thử với run `m2-clickhouse-smoke`: 300 dòng
`fact_alert_evaluation` có cột CTAV, 54 dòng `fact_retrieval_trace`; truy vấn `03` §3.3 ra
TP 6 / FP 19, khớp `metrics.json`.

---

## 2026-10-19 — QĐ-019. Chốt V10 (G-port đạt theo tầng), V11 (judge song song, 200 lần gọi/phút); tinh chỉnh Phát hiện 2

**V10 → (a).** Người dùng chốt: G-port **đạt**. Căn cứ: mọi tầng nhận đầu vào GĐ1 đều trùng
tuyệt đối (retrieval 40/40, judge 30/30, gate + ngân sách + retrieval + judge + quyết định
6/13/10/271); phần lệch FP +6 của toàn pipeline (QĐ-018, Bảng QĐ-018-1) do detector cửa sổ
60 s (QĐ-009) và candidate mang dữ liệu GĐ2, đã phân rã đủ 14 cửa sổ. Không viết detector
"chế độ GĐ1". Luận văn trình bày G-port theo tầng như Bảng QĐ-018-1.

**V11.** API key ở gói Pay-as-you-go Tier 1 (hạn mức 1.000+ RPM cho dòng Flash, ~80 USD
credit). Thay đổi:

| | Trước | Sau | File |
|---|---|---|---|
| Giới hạn tốc độ | 15 lần/phút, không an toàn đa luồng | `RateLimiter` dùng chung giữa các thread, mỗi lần thử HTTP (kể cả retry) lấy một slot; mặc định **200 lần/phút** | `services/judge/backends.py` |
| Judge trong harness | Tuần tự trong vòng replay | Pha 1 tuần tự (replay, detector, gate/ngân sách, retrieval); pha 2 `judge_all()` trên `judge.workers` thread (mặc định **8**); kết quả ghi theo thứ tự candidate ⇒ output không phụ thuộc số worker | `eval/harness/runner.py` |
| Cache | Có khoá | Không đổi; test 200 lần ghi đồng thời từ 8 thread | `services/judge/cache.py` |

200 lần/phút thấp hơn nhiều hạn mức Tier 1, và với độ trễ ~2,4 s mỗi lần gọi thì 8 worker
đạt đúng ~200 lần/phút; muốn tăng RPM phải tăng worker theo (RPM ≈ worker × 60 / 2,4).
Gate/ngân sách chỉ phụ thuộc thứ tự candidate, không phụ thuộc kết quả judge, nên tách pha
không đổi ngữ nghĩa: chạy lại `gd1_phase4_parity` cho `per_window.csv` trùng 300/300 dòng
(trừ cột độ trễ).

Bảng QĐ-019-1. Smoke judge song song với Gemini thật (`eval/configs/m2_parallel_judge_smoke.yaml`,
1.000 cửa sổ dev đầu tiên, BM25 GĐ2, 8 worker, 200 lần/phút).

| Chỉ số | Giá trị |
|---|---|
| Candidate / lần gọi API | 196 / 196 (cache trống) |
| Thời gian pha judge | 60,1 s (≈ 196 lần/phút — chạm trần limiter) |
| Lỗi / retry / 429 | 0 / 0 / 0 |
| Token prompt / output | 301.196 / 65.087 (trung bình 1.537 / 332 mỗi lần) |
| Chi phí | 0,056 USD (≈ 0,00029 USD mỗi lần) |
| Độ trễ LLM trung bình / P95 | 2,41 s / 3,09 s |
| Retrieval trung bình | 0,30 s (tuần tự, CPU) |
| Tổng thời gian run | 168 s (fit 28 s, replay + retrieval 80 s, judge 60 s) |

Ước tính một run trên tập chính của `val` (1.749 candidate, QĐ-018): judge ≈ 9 phút,
retrieval tuần tự ≈ 9 phút, replay + fit ≈ 6 phút ⇒ **~25 phút, ~0,50 USD**. Nút thắt giờ là
retrieval (CPU, tuần tự) — nếu M4 cần nhanh hơn: song song hoá retrieval bằng process, hoặc
dùng lại kết quả detector giữa các biến thể.

**Tinh chỉnh Phát hiện 2 (QĐ-016).** Tỷ lệ `confidence` = `anomaly_score`:

| | Có confidence = `anomaly_score` |
|---|---|
| Paper, prompt không có context | 316 / 379 (83,4%) |
| Paper, prompt có context | 49 / 110 (44,5%) |
| GĐ2 smoke (mọi candidate có context, có `top_features`) | 16 / 196 (8,2%) |

Hiện tượng chép điểm gắn chặt với việc prompt thiếu bằng chứng. Quyết định V8 (a) giữ nguyên
(C2 không dựa chỉ vào confidence), nhưng trên giao thức GĐ2 mức độ nhẹ hơn nhiều; đo lại trên
`val` ở M4.

**Kiểm chứng.** 103 test pass (thêm: limiter đa luồng, `judge_all` song song = tuần tự và
giữ thứ tự, cache ghi đồng thời); mypy, ruff sạch.

---

## 2026-10-19 — QĐ-020. Khảo sát trước M3: retrieval topology của paper không giới hạn thời gian; model Gemini bị chuyển ngầm; chặn lệch model

**Bối cảnh.** Chuẩn bị M3 (C1 + nửa topology của G-paper). Đọc code topology GĐ1
(`legacy/src/phase2/retrieval/`) và chạy lại biến thể `topology_aware_fusion_top6` của paper
offline: `py scripts/dump_gd1_prompts.py --variant topology_aware_fusion_top6` (judge mock).

**Kết quả tái lập.** 489/489 prompt topology tái lập được và có key trong cache Gemini của
paper ⇒ nửa topology của G-paper khả thi nếu port đúng.

**Phát hiện 3 — biến thể "topology" của paper chủ yếu là BM25 không giới hạn thời gian.**
`TopologyAwareRetriever` gộp (i) top-60 BM25 tìm trên **toàn corpus, không lọc thời gian**
và (ii) mở rộng đồ thị 2-hop trong ±8 phút, rồi xếp bằng Fusion Score. Trên 489 prompt:

Bảng QĐ-020-1. Nguồn và thời điểm của 2.934 context topology trong paper (BM25: QĐ-016 —
mọi context nằm trong ±8 phút).

| | Số context | Tỷ lệ |
|---|---|---|
| Chỉ từ BM25 toàn corpus | 2.612 | 89,0% |
| Chỉ từ mở rộng đồ thị | 229 | 7,8% |
| Cả hai | 93 | 3,2% |
| Ngoài ±8 phút quanh cửa sổ | 2.354 | 80,2% |
| … trong đó cách > 1 giờ | 2.200 | 75,0% |
| Prompt có ít nhất một context ngoài ±8 phút | 411 / 489 | 84,0% |
| Normal có context | 391 / 391 | 100% (BM25: 21 / 391) |

`graph_distance` của context: 0 → 1.364, 1 → 147, 2 → 401, 3+ → 190, không tới được → 832
(BM25 lấy cả service ngoài 2-hop). Kết hợp QĐ-016 (corpus GĐ1 chỉ gồm log/trace quanh các
lần tiêm lỗi): với biến thể topology, **mọi** normal nhận bằng chứng — phần lớn là log/trace
của sự cố ở thời điểm khác. Đây là một giải thích cạnh tranh cho FP 137 của paper, khác
"thiên lệch do topology": bằng chứng lệch thời gian, không phải bằng chứng lân cận trên đồ thị.

**Đồ thị service** (`legacy/outputs/phase2/service_graph_*`): dựng từ **toàn bộ** trace thô
(`rca_data` + `construct_data`, 4,18 M span), không lọc theo nhãn; 56 service, 68 cạnh (vô
hướng = có hướng, không có cặp hai chiều), trọng số cạnh nhỏ nhất 126 ⇒ `min_edge_count = 5`
(`02` §1.3) không loại cạnh nào; 18 service train-ticket cô lập. Coverage: 149/149 (dev),
209/209 (val), 346/346 (test) fault window nằm trên service có cạnh ⇒ ngưỡng fallback 60% không
kích hoạt (các service cô lập chưa từng bị tiêm lỗi).

**Model Gemini — yêu cầu nâng cấp của người dùng (chưa chốt, xem V12).** Thử một request
judge (payload GĐ1: temperature 0, `thinkingBudget: 0`, JSON schema) lên các model Flash
key được phép dùng:

Bảng QĐ-020-2. Thử một prompt paper (prompt 1.725 token) trên các model Flash, 2026-10-19.

| Model gọi | `modelVersion` API trả về | Độ trễ | Token output | Ghi chú |
|---|---|---|---|---|
| `gemini-2.5-flash-lite` | gemini-2.5-flash-lite | 2,3 s | 462 | Judge hiện tại (QĐ-013) |
| `gemini-2.5-flash` | gemini-2.5-flash | 3,4 s | 420 | Đúng model, phiên bản "001" |
| `gemini-3.5-flash` | **gemini-3.6-flash** | 3,0 s | 186 | Bị chuyển ngầm |
| `gemini-3.7-flash` | **gemini-3.8-flash** | 4,3 s | 180 | Bị chuyển ngầm |
| `gemini-3.8-flash` | gemini-3.8-flash | 4,5 s | 219 | Mới nhất |

Cả 5 chấp nhận `thinkingBudget: 0`. Hai id dòng 3.x được phục vụ bởi model mới hơn mà không
báo. **Quyết định:** `GeminiBackend` so `modelVersion` của mọi câu trả lời với model đã cấu
hình; lệch ⇒ `ModelVersionMismatch`, run dừng, câu trả lời không vào cache
(`services/judge/backends.py`, test `test_model_version_mismatch_stops_and_is_not_cached`).
Một run luôn do đúng một model chấm.

**Hệ quả cho M3–M4.** V12–V15 trong `docs/CURRENT-MILESTONE.md` (chờ người dùng). G-paper
không bị ảnh hưởng bởi việc đổi model: nó phát lại cache `gemini-2.5-flash-lite` của paper.

---

## 2026-10-19 — QĐ-021. Chốt V12–V15; M3: đồ thị, C1, cổng G-paper đạt; C1 của paper không đưa được bằng chứng lân cận trên dữ liệu đầy đủ

**Quyết định (người dùng duyệt toàn bộ đề xuất của QĐ-020).**

- **V12 → `gemini-2.5-flash`** là judge của mọi thực nghiệm GĐ2 (thay QĐ-013 ở điểm này);
  temperature 0, `thinkingBudget: 0`, cùng prompt. `gemini-2.5-flash-lite` chỉ còn dùng để
  phát lại cache của paper (G-paper). `GeminiBackend` không còn model mặc định
  (`JUDGE_MODEL`, `PAPER_MODEL` trong `services/judge/backends.py`).
- **V13 → C1 có cờ `bm25_pool`**: `global` = đúng paper (không giới hạn thời gian, chỉ trên
  corpus cố định — parity); `window` = GĐ2 (bằng chứng của các service trong 2-hop, ±8 phút,
  kho Nezha đầy đủ).
- **V14 → `origin`** theo khoảng cách: event ở `s0` là `local`, còn lại là `graph`; kênh tìm
  thấy ghi ở `debug.source_flags`.
- **V15 → dựng cả hai đồ thị**: vô hướng cho d_G của C1, có hướng cho C3.

**Kết quả M3.**

| Việc | Kết quả |
|---|---|
| Đồ thị (`packages/graph/service_graph.py`, `scripts/build_service_graph.py` → `data/graph/service_graph.json`) | 56 service, 68 cạnh; **trùng GĐ1 68/68 cạnh, cùng trọng số, 56/56 node**; 30 s |
| `docs/graph-coverage.md` (sinh tự động) | Service coverage 38/56 = 67,9% (< 80% → cảnh báo; 18 service train-ticket cô lập, không bị tiêm lỗi); edge density 0,0221; fault window có service trong graph 100% ở dev/val/test ⇒ không fallback |
| C1 `services/retrieval/hybrid_bm25_graph.py` | Port `TopologyAwareRetriever` + `FusionRanker` + `TopologyCandidateExpander`; registry; điểm prompt làm tròn 6 chữ số như GĐ1 |
| G-paper (`py scripts/check_gd1_parity.py --variant ...` → `eval/results/gpaper_viewA_paper500.json`) | Bảng QĐ-021-1 |
| Chặn chế độ parity trên `val`/`test` (`load_config`) | `parity_query_terms`, corpus GĐ1, `bm25_pool: global` bị từ chối |

Bảng QĐ-021-1. Cổng G-paper: tái lập Table 1 của paper (full budget) từ cache, không gọi API.

| Biến thể | Top-6 trùng | Prompt trùng | Cache hit | TP | FP | P | R | F1 | Paper |
|---|---|---|---|---|---|---|---|---|---|
| BM25 | 489/489 | 489/489 | 489/489 | 58 | 7 | 0,8923 | 0,58 | **0,7030** | 0,7030 / FP 7 |
| Topology | 489/489 | 489/489 | 489/489 | 74 | 137 | 0,3507 | 0,74 | **0,4759** | 0,4759 / FP 137 |

**Smoke judge `gemini-2.5-flash`** (`eval/configs/m3_flash_judge_smoke.yaml`, cùng 196
candidate dev với smoke flash-lite QĐ-019):

Bảng QĐ-021-2. flash so với flash-lite trên cùng 196 candidate (BM25 GĐ2, 8 worker, 200 lần/phút).

| | flash-lite (QĐ-019) | flash |
|---|---|---|
| Thời gian pha judge | 60 s | 74 s |
| Chi phí ước tính | 0,056 USD | 0,229 USD (≈ 0,00117 USD/lần — giá công bố tôi biết: 0,30 / 2,50 USD mỗi 1 M token, cần đối chiếu billing) |
| Độ trễ trung bình | 2,4 s | 2,9 s |
| Verdict thô TRUE / FP / UNCERTAIN | 26 / 124 / 46 | 40 / 155 / 1 |
| TP / FP / FN (pipeline, toàn bộ 1.000 cửa sổ) | 5 / 5 / 16 | 8 / 25 / 13 |
| confidence = `anomaly_score` | 16 | 1 |
| Verdict thô trùng nhau | 102 / 196 (52%) | |
| Lỗi | 0 | 1 × HTTP 403 (tạm thời; chạy lại run_id `_v2`: 1 lần gọi API, 195 cache hit, 0 lỗi) |

flash gần như không trả UNCERTAIN và chép `anomaly_score` ít hẳn. Ước một run trên tập chính
của `val` (1.749 lần gọi): ≈ 2 USD, judge ≈ 9–10 phút. `runtime.json` giờ ghi `judge_errors` và
CLI cảnh báo khi > 0 (chạy lại với run_id mới chỉ hỏi lại các câu lỗi).

**Phát hiện 4 — C1 với trọng số của paper không đưa được bằng chứng lân cận trên dữ liệu
đầy đủ.** Smoke C1 `bm25_pool: window` (`eval/configs/m3_c1_window_smoke.yaml`, 1.000 cửa
sổ dev đầu, judge mock):

Bảng QĐ-021-3. C1 (A4, `window`) trên kho Nezha đầy đủ, 196 lần retrieval.

| Chỉ số | Giá trị |
|---|---|
| Event được chọn (top-6) | 810, **100% local (d = 0)** |
| Prompt có ít nhất một bằng chứng lân cận | **0 / 196** |
| Ứng viên đồ thị trong pool (trung vị) | 200, trên 10 service tới được |
| Điểm của event hạng 6 (trung vị) | 0,841 |
| Điểm tối đa có thể của event lân cận d = 1 (BM25_norm = 1, TimeSim = 1) | 0,35 + 0,25 + 0,40 × 0,5 = **0,80** |
| Retrieval rỗng (không có telemetry) | 61 / 196 |
| Bằng chứng ngoài ±8 phút | 0 |
| Độ trễ retrieval trung bình / trung vị / P95 | 2,89 s / 2,63 s / 7,85 s (pool trung vị 146.667 event) |

Về cấu trúc: GraphSim(s0) = 1 > GraphSim(d = 1) = 0,5, và truy vấn chứa tên service/pod của
`s0` nên BM25 cũng ưu tiên `s0`. Khi `s0` có ≥ 6 event khớp trong cửa sổ, không event lân
cận nào vượt được. Trong paper bằng chứng lân cận xuất hiện (QĐ-020: 548 context ở d = 1–2)
vì corpus GĐ1 đã lọc theo nhãn rất thưa. Hệ quả: trên giao thức GĐ2, C1 đúng như công bố gần
như **trùng tầng 1 cục bộ** — H0 ("topology tăng recall và FPR") có nguy cơ không tái lập.
Cần quyết định trước M4 (báo cáo M3 §3, V16). Độ trễ ~2,9 s/lần ⇒ ~85 phút retrieval mỗi
run `val` (V17).

**Kiểm chứng.** 115 test pass (thêm: đồ thị, C1 so trực tiếp `TopologyAwareRetriever` GĐ1,
2 ca prompt topology thật của paper, time bounding, origin, chặn parity trên val/test,
lệch model); mypy, ruff sạch.

## 2026-10-20 — QĐ-022. V16 (b) C1-quota, V17 (a) tăng tốc C1 giữ ngữ nghĩa; thử đổi judge sang Gemini 3.x; phương án dự phòng

**Quyết định (người dùng, 2026-10-20).** V1 đã gửi. Làm V16 theo (b), V17 theo (a), bắt buộc có
phương án dự phòng. Thử đổi judge từ `gemini-2.5-flash` sang 3.8-flash hoặc 3.5-flash.

**V17 — tăng tốc C1, giữ nguyên ngữ nghĩa.**

- `services/retrieval/window_index.py` (mới): chỉ mục theo file phút (LRU 48 file), posting list
  numpy, BM25 cộng dồn theo đúng thứ tự token của truy vấn, cosine tính lại bằng `cosine()` gốc ở
  các ca mà thứ tự cộng float có thể khác. C1 có tham số `engine: vectorized` (mặc định) /
  `reference` (đường thuần Python cũ). `NezhaEvidenceStore` thêm `files_for()`, `load_file()`,
  memo `pod_to_service`.
- `eval/harness/runner.py`: `retrieval.workers` > 1 ⇒ retrieval chạy sau replay trên N process
  (đoạn liên tục theo thời gian). Retrieval là hàm thuần của (candidate, kho) nên kết quả không
  đổi; `latency_ms` đo dưới tải song song chỉ để tham khảo.
- Công cụ đo: `scripts/retrieval_bench.py` (`collect` / `run` / `compare`, kết quả ở `data/bench/`,
  không commit).

Bảng QĐ-022-1. C1 `window` trên 196 candidate của smoke M3 (dev, 1.000 cửa sổ đầu).

| | Tham chiếu (`reference`) | `vectorized`, 1 process | `vectorized`, 6 process (harness) |
|---|---|---|---|
| Top-6 trùng tham chiếu | — | 196/196, lệch điểm tối đa 0,0 | 196/196 event, score, origin; `per_window.csv` chỉ lệch cột latency |
| Độ trễ trung bình / trung vị / P95 | 3,56 s / 2,58 s / 10,7 s | 0,62 s / 0,15 s / 3,1 s | (tham khảo) 1,7 s / 0,25 s |
| Wall | 702 s (bench) · 593 s replay+retrieval (`m3_c1_window_smoke_v1`) | 122 s (bench) | **88 s replay+retrieval** (`m4_c1_vec_smoke_v1`), ≈ 0,45 s/lần theo throughput |

Phần còn lại chủ yếu là đọc + token hoá file phút lần đầu (~0,7 s/file); bản thân tìm kiếm
≈ 0,1 s/truy vấn. Ước run `val`: ~85 phút → ~12–15 phút retrieval với 6 process.
Khác biệt debug duy nhất: `timeout_exceeded` (phụ thuộc thời gian, 82/196) và 3 key mới.

**V16 — C1-quota.** `k_graph` (mặc định 0 = C1-paper): giữ tối thiểu min(`k_graph`, số có sẵn) chỗ
trong top-k cho event d_G ≥ 1 có Fusion Score cao nhất, phần còn lại theo thứ hạng, thứ tự cuối
vẫn theo Fusion Score; `debug.quota_promoted` ghi số event được đẩy vào. Không đổi trọng số
α, β, γ, không đổi signature Protocol.

Bảng QĐ-022-2. Ảnh hưởng của `k_graph` (cùng 196 candidate, top-6, retrieval-only, chưa có judge).

| `k_graph` | Prompt có ≥ 1 bằng chứng lân cận | Bằng chứng lân cận / prompt | Tỷ lệ bằng chứng lân cận |
|---|---|---|---|
| 0 (C1-paper) | 0 / 196 (0%) | 0 | 0% |
| 1 | 135 / 196 (68,9%) | 0,69 | 16,7% |
| 2 | 135 / 196 (68,9%) | 1,38 | 33,3% |
| 3 | 135 / 196 (68,9%) | 2,07 | 50,0% |

61 candidate không có telemetry nên retrieval rỗng; vậy mọi candidate có bằng chứng đều nhận
được bằng chứng lân cận khi `k_graph` ≥ 1. Chọn `k_graph` trên `val` cần tiêu chí, chưa chốt (V18).

**Kiểm chứng.** `tests/test_window_index.py` (12 test): chỉ mục ≡ `_Corpus` tham chiếu trên kho
ngẫu nhiên có trùng lặp, ts trùng, file chồng nhau; engine vectorized ≡ reference (k_graph 0 và 2,
service cô lập); kho không có file; quota (k = 0 ≡ paper, giữ thứ tự, ít lân cận hơn k, tham số sai).
124 test pass (bỏ `tests/test_storage.py` vì máy thiếu `clickhouse_connect` — lỗi môi trường có sẵn);
mypy sạch; ruff sạch trên các file đã sửa.

**Thử đổi judge.** `scripts/probe_gemini_models.py`: 1 lần gọi/model, prompt paper #0, so
`modelVersion` API trả về.

| Id gọi | `modelVersion` trả về | Dùng được? |
|---|---|---|
| `gemini-2.5-flash` | `gemini-2.5-flash` | Có (judge hiện tại) |
| `gemini-3.5-flash` | **`gemini-3.6-flash`** (bị chuyển ngầm) | **Không** — harness dừng với `ModelVersionMismatch` (QĐ-020) |
| `gemini-3.6-flash` | `gemini-3.6-flash` | Có |
| `gemini-3.8-flash` | `gemini-3.8-flash` | Có |
| `gemini-3.8-flash-001` | 404 | Không |

Giá 3.6/3.8-flash (0,75 / 3,75 USD mỗi 1 M token, giá khuyến mãi tới 31/12/2026) lấy từ trang
theo dõi giá bên thứ ba, **chưa đối chiếu trang giá Google** — chỉ dùng ước tính.

Bảng QĐ-022-3. Smoke judge trên cùng 196 candidate (BM25 GĐ2, 8 worker, 200 lần/phút). Không phải
kết quả khoa học.

| | 2.5-flash (`m3_flash_judge_smoke_v2`) | 3.6-flash (`m4_judge_g36_smoke_v1`) | 3.8-flash (`m4_judge_g38_smoke_v2`) |
|---|---|---|---|
| Verdict thô TRUE / FP / UNCERTAIN | 40 / **156** / 0 | 141 / **2** / 53 | 94 / **2** / 100 |
| Verdict cuối TRUE / FP / UNCERTAIN | 33 / 156 / 7 | 128 / 2 / 66 | 46 / 2 / **148** |
| Hạ cấp do thiếu bằng chứng hợp lệ | 7 | 13 | **48** |
| JSON hỏng | 0 | 0 | 1 (cắt cụt sau 28 token, nằm trong cache — chạy lại không hỏi lại) |
| TP / FP / FN (pipeline, 1.000 cửa sổ) | 8 / 25 / 13 | 11 / 117 / 10 | 6 / 40 / 15 |
| Độ trễ trung bình (lần gọi API thật) | 2,9 s | 2,5 s | 4,1 s |
| Chi phí ước tính | 0,229 USD | 0,330 USD | 0,315 USD |
| Verdict thô trùng 2.5-flash | — | 37 / 196 | 21 / 196 |

Dòng 3.x gần như **không bao giờ bác bỏ cảnh báo** (FALSE_POSITIVE 1%), thay bằng UNCERTAIN
(= chuyển người duyệt). CTAV cần judge biết bác bỏ báo động giả (H-FP); với 3.8, 75% candidate
rơi về người duyệt, và 3.8 thường không trích `evidence_event_ids` hợp lệ. Đổi model cũng
nghĩa là phải đổi/hiệu chỉnh lại prompt và làm lại baseline — ngoài phạm vi M4.
**Khuyến nghị: giữ `gemini-2.5-flash`** (V19, chờ người dùng chốt).

**Phương án dự phòng.**

| Rủi ro | Dự phòng |
|---|---|
| Engine vectorized có lỗi chưa phát hiện | `engine: reference` (oracle, đúng port); `scripts/retrieval_bench.py compare` đối chiếu bất kỳ lúc nào |
| Song song theo process lỗi / thiếu RAM (~1–1,5 GB/process) | `retrieval.workers: 1` (tuần tự, vẫn nhanh ~5,8×); giảm số process |
| C1-quota không tái lập được H0 | Báo cáo trung thực C1-paper (V16 a) + viết lại câu chuyện theo `08` §5.1; chỉnh GraphSim chỉ làm ablation (V16 c) |
| Model judge bị chuyển ngầm / ngừng hỗ trợ giữa chừng | Cache giữ mọi câu trả lời đã có ⇒ run cũ vẫn tái lập; run mới dừng (`ModelVersionMismatch`) ⇒ chốt một model trước H0, mọi run H dùng cùng model; dự phòng là `gemini-2.5-flash` |
| Giá 3.x tăng sau 2026 | Không phụ thuộc nếu giữ 2.5-flash |

**Phát hiện 5 — vì sao Gemini 3.x không bác bỏ cảnh báo: cột `PodSuccessRate(%)` của Nezha luôn
bằng 0.** `PodSuccessRate(%)` = 0,0 ở **95.660 / 95.660** dòng metric của Nezha (112 file) và ở
196/196 candidate smoke — cột chết (không có dữ liệu), nhưng `metric_snapshot` đưa nguyên giá trị
vào prompt (như paper). Prompt vì vậy luôn nói "tỷ lệ thành công 0%".

| Reasoning nhắc "success"/"0%" | 2.5-flash | 3.6-flash | 3.8-flash |
|---|---|---|---|
| … và trả FALSE_POSITIVE | 135 (coi nhẹ: "workload thấp", "trace bình thường") | 1 | 1 |
| … và trả TRUE_ALERT | 33 | 141 | 94 |
| … và trả UNCERTAIN | 0 | 44 | 93 |
| Reasoning nêu "thiếu log/bằng chứng" | 0 | 39 | 46 |

Giải thích: 3.x đọc "0% success" theo nghĩa đen là sự cố → không dám bác bỏ; khi bằng chứng
(log/trace) bình thường hoặc vắng thì 3.8 chọn `uncertain` đúng theo luật prompt "Use uncertain
when evidence is weak or unrelated". Ở 61 candidate không có telemetry, 3.8 thường trả TRUE_ALERT
với danh sách evidence rỗng → luật `require_evidence` hạ xuống UNCERTAIN (48 lần). 2.5-flash "đoán"
tín hiệu này là nhiễu nên bác bỏ nhiều, đúng hướng hơn với dữ liệu nhưng bằng suy diễn chứ không
nhờ bằng chứng. Hệ quả: hành vi judge phụ thuộc mạnh vào một cột lỗi của dataset — cũng ảnh hưởng
2.5-flash (33 TRUE_ALERT dựa vào "0%"). Bỏ cột chết khỏi prompt là thay đổi prompt (lệch parity
G-paper, phải làm lại smoke) ⇒ V20, chờ người dùng.

## 2026-10-20 — QĐ-023. Chốt V19 (judge giữ `gemini-2.5-flash`) và V20 (bỏ metric chết khỏi prompt GĐ2)

**Quyết định (người dùng, 2026-10-20).** Chốt theo khuyến nghị QĐ-022:

- **V20 → `judge.drop_metrics`**: danh sách metric bị bỏ khỏi `metric_snapshot` và `top_features`
  của prompt (`alert_payload`, `LLMJudge`, registry). Mặc định `[]` = prompt GĐ1 từng byte
  (G-paper, G-port không đổi). Mọi run GĐ2 có judge thật từ nay đặt
  `drop_metrics: ["PodSuccessRate(%)"]`. Chỉ thay đổi prompt; retrieval không đổi.
- **V19 → `gemini-2.5-flash`** tiếp tục là judge GĐ2 (QĐ-021 giữ nguyên), xác nhận bằng smoke
  sau V20 bên dưới.

**Căn cứ chọn cột (không đụng `test`).** Trên 48.214 cửa sổ dev + val (`iter_telemetry_windows`),
chỉ `PodSuccessRate(%)` là hằng (luôn 0,0); không metric nào khác hằng. Cột này không bao giờ vào
`top_features` (IForest không dùng được cột hằng) và không vào truy vấn BM25 (truy vấn lấy các
metric có |giá trị| lớn nhất).

Bảng QĐ-023-1. Smoke 196 candidate dev (BM25 GĐ2, 8 worker), tập có telemetry, pipeline. Không phải
kết quả khoa học (21 fault window, CI rộng).

| | 2.5-flash trước | **2.5-flash V20** | 3.8-flash trước | 3.8-flash V20 |
|---|---|---|---|---|
| Run | `m3_flash_judge_smoke_v2` | `m4_v20_g25_smoke_v2` | `m4_judge_g38_smoke_v2` | `m4_v20_g38_smoke_v1` |
| TP / FP / FN | 8 / 25 / 13 | **7 / 1 / 14** | 6 / 40 / 15 | 3 / 0 / 18 |
| P / R / F1 | 0,242 / 0,381 / 0,296 | **0,875 / 0,333 / 0,483** | 0,130 / 0,286 / 0,179 | 1,000 / 0,143 / 0,250 |
| F1 CI95 | [0,14; 0,45] | [0,24; 0,69] | [0,06; 0,30] | [0,00; 0,47] |
| FPR | 0,040 | **0,002** | 0,064 | 0,000 |
| Verdict thô TRUE / FP / UNC | 40 / 156 / 0 | 12 / 181 / 3 | 94 / 2 / 100 | 4 / 152 / 40 |
| Hạ cấp do thiếu bằng chứng | 7 | 4 | 48 | 1 |
| Pha judge / chi phí | 74 s / 0,229 USD | 76 s / 0,232 USD | — / 0,315 USD | 87 s, 3,4 s/lần / 0,332 USD |
| Verdict thô trùng bản trước | | 165 / 196 | | 15 / 196 |

Nhận xét:
- Bỏ "0% success" đổi hẳn hành vi 3.8 (trùng bản trước 15/196): giờ bác bỏ nhiều như 2.5 —
  xác nhận Phát hiện 5 là nguyên nhân. Nhưng 3.8 thận trọng hơn: recall 0,14 so với 0,33.
- 2.5-flash: 28 TRUE_ALERT trước đây dựa vào "0%" thành FALSE_POSITIVE; FP pipeline 25 → 1,
  mất 1 TP. 2.5-flash vẫn rẻ hơn, nhanh hơn, recall cao hơn 3.8 ⇒ giữ (V19).
- Phát hiện 5 hệ quả cho luận văn: một cột lỗi của dataset làm lệch judge mạnh hơn cả việc đổi
  model; paper (GĐ1) có cùng cột này trong prompt.

**Vấn đề mới (V21).** Câu trả lời JSON hỏng vẫn được ghi vào cache, nên chạy lại với run_id mới
không hỏi lại (`api_calls: 0` ở `m4_v20_g25_smoke_v2`): 1/196 ở 2.5 V20 (chuỗi bị cắt giữa
`evidence`), 1/196 ở 3.8 trước. Lỗi HTTP thì không bị cache nên vẫn hỏi lại được. Hiện câu lỗi
tính là UNCERTAIN/manual review (QĐ-016), không bao giờ thành TRUE_ALERT.

**Kiểm chứng.** Thêm test `drop_metrics` (prompt mặc định vẫn có cột, có `drop_metrics` thì không;
`top_features` cũng lọc). Docker `--profile dev` chạy: **127 test pass, gồm `tests/test_storage.py`**
(ClickHouse + Postgres thật; đã cài lại `clickhouse-connect`, `psycopg` có sẵn trong
`pyproject.toml`; `apply_clickhouse_migrations.py` chạy lại); mypy sạch.

---

## QĐ-024 — V18: quét `k_graph` trên `val` (2026-10-20)

**Thiết lập.** `m4_kgraph_val_k{0,1,2,3}_v1` (config `eval/configs/m4_kgraph_val_k*.yaml`): split
`val`, C1 window, `engine: vectorized`, `retrieval.workers: 6`, judge **mock** (chỉ để chạy
pipeline; không dùng số judge). Wall time 8 m 43 s / 7 m 41 s / 7 m 49 s / 7 m 52 s. Chọn bằng
`py scripts/kgraph_select.py` → `eval/results/m4_kgraph_selection_v2.json` (`_v1` cùng nội dung
nhưng ghi `NaN` không hợp lệ JSON; giữ nguyên, không ghi đè).

**Kết quả theo tiêu chí đã chốt (proxy root hit).** Tập xét: 109 fault window có telemetry, có
root label, có retrieval.

Bảng QĐ-024-1. Root hit trong top-6 (`val`, retrieval-only).

| `k_graph` | Root hit | CI95 | s0 = root | s0 ≠ root | Fault window có bằng chứng lân cận | McNemar vs k0 |
|---|---|---|---|---|---|---|
| 0 | 109/109 | [1,00; 1,00] | 109/109 | 0/0 | 0 | — |
| 1 | 109/109 | [1,00; 1,00] | 109/109 | 0/0 | 109 | p = 1 |
| 2 | 109/109 | [1,00; 1,00] | 109/109 | 0/0 | 109 | p = 1 |
| 3 | 109/109 | [1,00; 1,00] | 109/109 | 0/0 | 109 | p = 1 |

Quy tắc (hoà ⇒ k nhỏ nhất) cho **`k_graph = 1`**, nhưng **proxy suy biến**: trong nhãn GĐ2,
mọi fault window đều là cửa sổ của chính service gốc (`service == label_root_cause` ở 209/209
fault window; nhóm s0 ≠ root rỗng). Bằng chứng local luôn chứa root ⇒ proxy không phân biệt
được k. Đây là lỗi thiết kế tiêu chí (tôi đề xuất), không phải lỗi code.

**Số đo bổ sung (retrieval-only, có thông tin).** 1.640 candidate không lỗi có telemetry;
166 trong số đó trùng thời điểm với fault ở service khác.

Bảng QĐ-024-2. Candidate không lỗi (`val`).

| `k_graph` | Có bằng chứng lân cận | Top-6 chứa service gốc đang lỗi cùng lúc (/166) | Tỷ lệ chỗ local trong top-6 |
|---|---|---|---|
| 0 | 3 | 0 | 0,997 |
| 1 | 1.177 | 7 | 0,831 |
| 2 | 1.177 | 10 | 0,665 |
| 3 | 1.177 | 16 | 0,499 |

Nhận xét: k tăng chỉ thay chỗ local bằng lân cận; bằng chứng lan truyền thật (root đang lỗi)
rất hiếm (≤ 16/166 = 9,6%) vì root đồng thời thường không phải lân cận hoặc không có telemetry.
Ảnh hưởng thật của k lên FP/recall chỉ đo được bằng judge thật.

**Trạng thái.** Đã chốt (a) (người dùng, 2026-10-20): **`k_graph = 1`** cho C1-quota ở H0. Luận
văn phải ghi rõ proxy suy biến; ảnh hưởng thật của k đo ở H0 (C1-paper k = 0 vs C1-quota k = 1).
Sửa kèm: `summarize` ghi `null` thay `NaN`, `kgraph_select.py` dùng `allow_nan=False`.

---

## QĐ-025 — V22 (a) + M4 việc 3: ablation retrieval-only α, β, γ × `k_graph` trên `val` (2026-10-20)

**Quyết định (người dùng, 2026-10-20).** V22 → (a): ablation không gọi LLM, đo bằng (1) bằng
chứng lân cận trong top-6 (fault / không lỗi) và (2) "root đang lỗi cùng lúc": trong các
candidate không lỗi có fault ở service khác cùng timestamp, tỷ lệ top-6 chứa bằng chứng của
service đó. Root hit của fault window chỉ là kiểm tra hợp lý (suy biến, QĐ-024).

**Cài đặt.** `HybridBm25GraphRetriever.retrieve()` tách thành `build_pool()` (không phụ thuộc
α, β, γ, `k_graph`) + `top_events()`; `reweighted()` tạo bản sao với trọng số khác. Refactor
thuần: test cũ pass, test mới `test_reweighted_pool_equals_fresh_retriever` (4 bộ trọng số ×
k ∈ {0, 1, 3}) xác nhận pool xếp hạng lại ≡ `retrieve()` của retriever mới. Module
`eval/harness/fusion_ablation.py`, CLI `scripts/fusion_ablation.py`, config
`eval/configs/m4_fusion_ablation_val.yaml`. Lưới: đơn hình bước 0,25 (15 điểm, gồm lexical-only
(1, 0, 0), temporal-only (0, 1, 0), graph-only (0, 0, 1)) + trọng số paper, × `k_graph` ∈ {0, 1}
= 32 điểm. Không đổi signature Protocol.

**Run `m4_fusion_ablation_val_v1`.** 28.898 cửa sổ, 5.677 candidate, 6 process; replay 287 s,
dựng pool + xếp hạng 32 điểm 259 s (wall 9 m 10 s; 32 run harness riêng sẽ mất ~4 giờ).
**Đối chiếu:** ở trọng số paper, top-6 trùng từng event với `m4_kgraph_val_k0_v1` và
`m4_kgraph_val_k1_v1`: 5.677/5.677 mỗi run.

Tập xét: candidate có telemetry — 109 fault, 1.640 không lỗi (463 có retrieval rỗng), 166 không
lỗi có fault đồng thời ở service khác.

Bảng QĐ-025-1. `k_graph = 0` (C1-paper), các điểm có bằng chứng lân cận + đối chứng.

| α / β / γ | Không lỗi có lân cận (/1.177) | Tỷ lệ lân cận (không lỗi / fault) | Root đang lỗi cùng lúc (/166) | Root hit (/109) |
|---|---|---|---|---|
| **0,35 / 0,25 / 0,40 (paper)** | 3 | 0,003 / 0,000 | 0 | 109 |
| 0 / 0 / 1 (graph-only) | 3 | 0,003 / 0,000 | 0 | 109 |
| 1 / 0 / 0 (lexical-only) | 115 | 0,052 / 0,037 | 0 | 108 |
| 0,75 / 0,25 / 0 | 104 | 0,046 / 0,021 | 0 | 108 |
| 0,5 / 0,5 / 0 | 95 | 0,039 / 0,020 | 0 | 109 |
| 0,25 / 0,75 / 0 | 94 | 0,031 / 0,028 | 1 | 109 |
| **0 / 1 / 0 (temporal-only)** | 1.171 | **0,906 / 0,945** | 4 | **9** |
| 9 điểm còn lại có γ ≥ 0,25 | 3–66 | ≤ 0,032 / 0,000 | 0 | 109 |

Bảng QĐ-025-2. `k_graph = 1` (C1-quota) — mọi điểm có 1.177/1.177 prompt không lỗi và 109/109
fault có lân cận.

| α / β / γ | Tỷ lệ lân cận (không lỗi / fault) | Root đang lỗi cùng lúc (/166) | CI95 |
|---|---|---|---|
| **0,35 / 0,25 / 0,40 (paper)** | 0,169 / 0,167 | 7 (4,2%) | [1,2%; 7,8%] |
| 0 / 0 / 1 (graph-only) | 0,169 / 0,167 | 9 (5,4%) | [2,4%; 9,0%] |
| 1 / 0 / 0 (lexical-only) | 0,203 / 0,187 | 11 (6,6%) | [3,0%; 10,8%] |
| **0,25 / 0,75 / 0** (cao nhất) | 0,184 / 0,174 | **14 (8,4%)** | [4,2%; 13,3%] |
| 0 / 1 / 0 (temporal-only) | 0,907 / 0,950 | 4 (2,4%) | [0,6%; 4,8%]; root hit 9/109 |
| 11 điểm còn lại | 0,169–0,198 / 0,167–0,176 | 5–11 | |

**Phát hiện 6 — trọng số Fusion gần như không điều khiển được bằng chứng lân cận.**
1. Với `k_graph = 0`, mọi điểm có γ ≥ 0,25 đều giữ top-6 gần như toàn local (≤ 66/1.177 prompt
   có lân cận; trọng số paper: 3). Lý do như Phát hiện 4: GraphSim local = 1 > lân cận ≤ 0,5,
   cộng thêm BM25 của local cao hơn. Bỏ γ (γ = 0) chỉ đưa vào ≤ 5,2% lân cận; chỉ **temporal-only** đảo
   ngược hẳn (91–95% lân cận), và khi đó mất bằng chứng của chính service gốc (root hit 9/109).
   Không có điểm lưới nào trộn local + lân cận một cách cân bằng ⇒ cần quota (V16 b) chứ không
   phải chỉnh trọng số (V16 c) — củng cố lựa chọn C1-quota.
2. Bằng chứng lan truyền thật (root đang lỗi cùng lúc) hiếm ở mọi điểm: tối đa 14/166 (8,4%).
   CI của điểm cao nhất chồng lên CI của trọng số paper ⇒ không có căn cứ đổi trọng số.
3. Với `k_graph = 1`, trọng số chỉ chọn *lân cận nào* vào chỗ quota; tỷ lệ lân cận gần như cố
   định (≈ 1/6).

**Hệ quả cho H0.** Giữ trọng số paper (0,35 / 0,25 / 0,40) cho cả C1-paper (`k_graph = 0`) và
C1-quota (`k_graph = 1`); ablation này là kết quả mô tả, không dùng để tune. Không gọi API (0 USD).

---

## QĐ-026 — M4 việc 4: H0 trên `val` (thiết lập 2026-10-20, chạy xong 2026-10-28)

**Người dùng chốt (2026-10-20).** (1) Judge **toàn bộ** 5.677 candidate (chỉ số chính vẫn trên tập
có telemetry, phụ trên toàn bộ — QĐ-017). (2) LLM-không-RAG: số chính `require_evidence: false`
(với `true` recall = 0 theo cấu trúc), báo cáo thêm bản `true`. (3) Thêm ngân sách 120 lần gọi
theo thứ tự thời gian, chạy lại từ cache (0 USD).

**Cài đặt.** Retrieval `none` (`services/retrieval/no_retrieval.py`) — baseline LLM-không-RAG nằm
trong roadmap M4, không phải strategy thứ 3 (QĐ-011). Prompt chỉ phụ thuộc candidate + context
⇒ candidate có retrieval rỗng (4.391/5.677 ở C1) có prompt giống hệt giữa BM25 / C1 / không-RAG
và dùng chung cache. `py -m eval compare` (`eval/harness/compare.py`): P/R/F1/FPR + CI, hiệu số
so với run tham chiếu kèm CI bootstrap **có cặp** (multinomial trên 8 ô nhãn × dự đoán A × B),
McNemar chính xác trên mọi cửa sổ / fault / normal. Config `eval/configs/h0_val_*.yaml`: judge
`gemini-2.5-flash`, nhiệt độ 0, ngưỡng 0,80, `drop_metrics: ["PodSuccessRate(%)"]`, trọng số
C1 paper (QĐ-025), `k_graph` 0 / 1. Test: `tests/test_compare.py`; 148 test pass.

**Sự cố.** `h0_val_bm25_v1` dừng sau 4.722/5.677 lần gọi: API trả 429 "Your project has exceeded
its monthly spending cap". Câu trả lời đã nhận nằm trong cache; thư mục `h0_val_bm25_v1` rỗng,
không có kết quả; config chuyển sang `_v2`. Chi phí thực đo ≈ 0,00074 USD/lần (prompt ≈ 1.080
token, output ≈ 165 token) — tới lúc dừng ≈ 3,0 USD; còn ≈ 4.800 lần gọi ≈ 3,6 USD. Chờ người
dùng nâng spend cap (V23).

Người dùng báo đã nâng cap; thử lại mỗi phút trong ≈ 25 phút (tài liệu Google: trễ billing ≈ 10
phút) vẫn 429 ⇒ dừng, commit phần chuẩn bị `a351ca5`. Cần kiểm tra cap đặt đúng project của
`GEMINI_API_KEY`. Kết quả H0 sẽ ghi tiếp vào mục này.

### 2026-10-28 — chạy H0, kết quả

**V23 hết chặn.** Người dùng nâng spend cap; một lần gọi thử (`scripts/probe_gemini_models.py`)
trả `modelVersion = gemini-2.5-flash`.

**Sự cố thứ hai — timeout khi đọc response làm sập run.** `h0_val_bm25_v2` dừng sau 206 lần gọi
mới: `TimeoutError: The read operation timed out` ném ra trong `response.read()`, không phải
`URLError`, nên `_post_json_with_retry` không retry và lỗi lan lên làm sập `judge_all`. Sửa
(`services/judge/backends.py`): bắt `OSError` + `http.client.HTTPException` (gồm `URLError`,
`TimeoutError`, `ConnectionResetError`, `RemoteDisconnected`, `IncompleteRead`) — đúng như
docstring "retry … network errors"; hết retry thì câu đó thành `judge_errors` (không cache), run
chạy tiếp. Test `test_read_errors_are_retried_then_reported`; 150 test pass. Không đổi ngữ nghĩa
thực nghiệm. Thư mục `h0_val_bm25_v2` rỗng, để nguyên; BM25 chạy lại là `_v3` (206 câu đã vào cache).

**Chạy.** 9 run `h0_val_*` + `py -m eval compare` (`h0_val_compare_v1`), 11:01 → 12:54. Lần gọi API
mới: BM25 749, C1-k0 1.286, C1-k1 1.283, không-RAG 1.283 (+ 206 của `_v2`, + 1 probe) = 4.808.
Chi phí theo token thật (trường `usage` của 4.807 entry cache mới: 6,56 M token prompt, 0,97 M token
output, giá 0,30 / 2,50 USD mỗi 1 M) ≈ **4,40 USD**; **billing người dùng báo: 5 USD, ≈ 8k request**
(chưa đối chiếu được: log có ≈ 4.830 request HTTP gồm retry; khung thời gian của dashboard chưa rõ).
Ước tính 3,6 USD ghi lúc đầu là sai: dùng đơn giá của BM25 (≈ 600 token prompt / 60 output mỗi lần
gọi mới) cho C1, trong khi prompt C1 dài ≈ 2.000 / 310 token. Cache: 5.903 → 10.710 entry. JSON hỏng: 0/5.677
ở mọi run (V21: phương án (a) đủ; **đính chính ở QĐ-028:** 1/5.677 ở `c1_k0`, (a) vẫn đủ). Lỗi judge: 1 ở `h0_val_c1_k0_v1` (tính manual review, 1 cửa sổ
normal). Bốn run `_b120` và `norag_reqev` 100% từ cache.

Bảng QĐ-026-1. H0 trên `val`, tập có telemetry (7.636 cửa sổ, 209 fault) — số chính. CI95
bootstrap (`n_boot` mặc định, seed mặc định của `compare`).

| Phương pháp | TP | FP | P | R [CI95] | F1 [CI95] | FPR [CI95] |
|---|---|---|---|---|---|---|
| Detector-only | 109 | 1.640 | 0,062 | 0,522 [0,454; 0,589] | 0,111 [0,094; 0,131] | 0,221 [0,211; 0,230] |
| BM25 | 34 | 417 | 0,075 | 0,163 [0,115; 0,214] | 0,103 [0,072; 0,133] | 0,056 [0,051; 0,061] |
| C1-paper (k = 0) | 55 | 606 | 0,083 | 0,263 [0,205; 0,326] | 0,126 [0,095; 0,156] | 0,082 [0,075; 0,087] |
| C1-quota (k = 1) | 53 | 585 | 0,083 | 0,254 [0,197; 0,315] | 0,125 [0,094; 0,156] | 0,079 [0,073; 0,085] |
| LLM không RAG (`require_evidence: false`) | 18 | 166 | 0,098 | 0,086 [0,052; 0,128] | 0,092 [0,056; 0,134] | 0,022 [0,019; 0,026] |
| LLM không RAG (`require_evidence: true`) | 0 | 0 | — | 0 | 0 | 0 |

Bảng QĐ-026-2. Hiệu số so với BM25 (CI95 bootstrap có cặp) và McNemar chính xác (tập có telemetry).

| So sánh | ΔRecall | ΔFPR | ΔF1 | McNemar p (fault / normal) |
|---|---|---|---|---|
| C1-paper − BM25 | **+0,100 [+0,052; +0,155]** | **+0,025 [+0,020; +0,031]** | +0,023 [−0,004; +0,052] | 5,1 × 10⁻⁴ / 5,0 × 10⁻²⁴ |
| C1-quota − BM25 | **+0,091 [+0,040; +0,145]** | **+0,023 [+0,018; +0,028]** | +0,022 [−0,004; +0,051] | 1,3 × 10⁻³ / 2,2 × 10⁻²⁰ |
| C1-quota − C1-paper | −0,010 [−0,044; +0,028] | −0,003 [−0,006; +0,001] | −0,001 [−0,017; +0,016] | 0,79 / 0,16 |
| Không RAG − BM25 | −0,077 [−0,124; −0,034] | −0,034 [−0,040; −0,028] | −0,011 [−0,050; +0,022] | 2,5 × 10⁻³ / 4,0 × 10⁻³¹ |
| Detector-only − BM25 | +0,359 [+0,296; +0,426] | +0,165 [+0,156; +0,173] | +0,008 [−0,020; +0,036] | 5,3 × 10⁻²³ / ≈ 0 |

Toàn split (28.898 cửa sổ, số phụ): TP/FP như trên ở mọi biến thể có RAG (candidate không có
telemetry đều có retrieval rỗng ⇒ bị `require_evidence` chặn); FPR BM25 0,0145, C1-paper 0,0211,
C1-quota 0,0204; không-RAG `false` có FP 613 (thêm 447 trên cửa sổ không telemetry).

Ngân sách 120 lần gọi (theo thứ tự thời gian, từ cache), tập có telemetry: BM25 TP 2 / FP 44;
C1-paper và C1-quota cùng TP 3 / FP 52; không-RAG TP 0 / FP 8. 120 lần chỉ phủ ≈ 7% của 1.749
candidate có telemetry ⇒ một điểm ngân sách này không có thông tin; H4 cần đường cong ngân sách.

**Phân tích bằng chứng** (`py scripts/h0_evidence_diff.py --a h0_val_bm25_v3 --b h0_val_c1_k0_v1
--out h0_val_evidence_diff_v1`, chỉ đọc kết quả run).

Bảng QĐ-026-3. Bằng chứng trong prompt, candidate có telemetry.

| | BM25 normal | C1-paper normal | BM25 fault | C1-paper fault |
|---|---|---|---|---|
| Prompt có bằng chứng | 1.174 / 1.640 | 1.177 / 1.640 | 109 / 109 | 109 / 109 |
| Số event trung bình | 4,30 | 4,31 | 6,00 | 6,00 |
| Tỷ lệ bằng chứng lân cận | 0 | 0,0025 | 0 | 0 |
| Tỷ lệ trace span | 0,794 | **0,984** | 0,858 | **0,962** |
| Trung vị \|t_e − t_0\| | 167 s | **66 s** | 139 s | **73 s** |
| Verdict thô TRUE_ALERT | 495 | **684** | 34 | **55** |

Hai run chỉ chung trung bình 1,67/6 event mỗi prompt; 161/1.283 prompt có cùng tập event.
FP không tập trung quanh sự cố: 0% FP nằm trong ±10 phút của một fault window cùng service; tỷ lệ
gần fault của service khác (±5 phút: BM25 39%, C1 43%) ngang nhóm candidate normal không bị báo
(46%, 44%).

**Phát hiện 7 — H0 tái lập về hiện tượng, không tái lập về cơ chế.**
1. *Hiện tượng:* topology chưa hiệu chỉnh tăng recall (+0,10) và tăng FPR (+0,025) so với BM25, có
   ý nghĩa ở cả fault lẫn normal (McNemar); ΔF1 có CI chứa 0. Cùng chiều paper nhưng nhỏ hơn
   nhiều (paper: FPR 0,0175 → 0,3425).
2. *Cơ chế:* hiệu ứng **không** đến từ bằng chứng của service lân cận. C1-paper gần như không có
   lân cận (0,25% event ở normal, 0 ở fault — Phát hiện 4) mà đã tạo đủ hiệu ứng; thêm quota lân
   cận (C1-quota) không đổi gì (McNemar p = 0,79 / 0,16). Khác biệt nằm ở **bằng chứng cục bộ nào**
   được chọn: Fusion Score (β · TimeSim) kéo về các trace span sát thời điểm cửa sổ (trung vị 66–73 s
   so với 139–167 s), và judge xác nhận nhiều hơn ở cả fault lẫn normal. "Thiên lệch xác nhận do
   ngữ cảnh lân cận" của paper vì vậy không phải giải thích đúng trên giao thức GĐ2; giả thuyết cạnh
   tranh là **độ gần thời gian / loại bằng chứng** (cần H1 kiểm, không kết luận ở đây).
3. *Mức hiệu năng:* trên giao thức không lộ nhãn, mọi biến thể có judge có precision 0,075–0,098 và
   F1 0,09–0,13, không khác detector-only (ΔF1 CI chứa 0). Judge xác nhận 30–42% candidate normal có
   bằng chứng (495 và 684 / 1.640). Kết quả của paper (F1 0,70 BM25) không chuyển sang được khi bằng
   chứng không còn trùng nhãn (Phát hiện 1).

**Hệ quả.** Theo DoD M4, cần quyết định tiếp tục / viết lại câu chuyện (V24, báo cáo M4 §3): C2
(gating theo nguồn gốc lân cận) mất cơ sở vì không có bằng chứng lân cận nào tạo ra FP; C3
(neo bằng chứng) và H1 (cơ chế) vẫn có nghĩa nếu đổi trục từ "khoảng cách đồ thị" sang "nội dung /
thời điểm của bằng chứng". Chưa đổi gì trong `08` trước khi người dùng và GVHD xem.

---

## QĐ-027 — V24 (b): đổi trục CTAV sau Phát hiện 7, giữ khung; đóng M4 (2026-10-29)

**Quyết định (người dùng, 2026-10-29).** V24 → **(b) đổi trục, giữ khung**. **Chốt tạm**: chờ ý
kiến GVHD (mail `docs/drafts/2026-10-29-mail-gvhd-h0.md`); nếu GVHD không đồng ý thì mở lại V24.

**Căn cứ (QĐ-026, Phát hiện 7).** Trên giao thức GĐ2, topology vẫn tăng recall và FPR so với BM25,
nhưng không do bằng chứng của service lân cận (C1-quota ≡ C1-paper); khác biệt đến từ việc C1 chọn
bằng chứng cục bộ sát thời điểm cửa sổ (chủ yếu trace span). Mọi biến thể có judge xác nhận 30–42%
candidate normal có bằng chứng; F1 không khác detector-only.

**Vấn đề nghiên cứu, phát biểu lại.** *Thiên lệch xác nhận theo nội dung bằng chứng*: khi được đưa
telemetry bình thường của chính service bị cảnh báo, judge vẫn xác nhận sự cố; cách chọn bằng chứng
(độ gần thời gian, loại bằng chứng) làm mức thiên lệch thay đổi. Câu hỏi: giữ được mức tăng recall
của tầng topology mà không tăng báo động giả, trong cùng ngân sách LLM.

**Thay đổi so với `08` (QĐ-011).**

| Thành phần | Trước (QĐ-011) | Sau (QĐ-027) |
|---|---|---|
| C1 | Fusion Score topology | Giữ nguyên công thức, trọng số paper. Tầng 2 mặc định C1-paper (`k_graph = 0`) vì C1-quota không khác (QĐ-026); `k_graph` chốt lại ở M6 trên `val` |
| C2 | Ngưỡng bất đối xứng θ_local / θ_topo theo nguồn gốc *đồ thị* của bằng chứng | Ngưỡng bất đối xứng theo **hồ sơ bằng chứng** mà judge trích: tầng sinh ra (BM25 / C1), độ gần thời gian, loại (trace / log). Đặc trưng cụ thể chốt sau H1 (M5); vẫn chạy trên verdict đã cache |
| C3 | TRUE_ALERT phải có bằng chứng tại s₀ hoặc span lỗi/chậm trên đường gọi tới s₀ | TRUE_ALERT phải trích ít nhất một bằng chứng **bất thường** tại s₀: log ERROR/WARN, hoặc span có `duration_ms` vượt ngưỡng nền của cùng service + operation (phân vị tính trên `dev`); không có ⇒ UNCERTAIN. Nhắm thẳng vào việc judge xác nhận normal; chạy offline trên verdict đã cache (0 USD). Nhánh "đường gọi tới s₀" giữ làm biến thể phụ |
| C4 | BM25 trước, topology khi UNCERTAIN / thiếu bằng chứng | Giữ nguyên |
| H1 | FP tăng theo **tỷ lệ bằng chứng xa trên đồ thị** (0/33/67/100%) | FP tăng theo **độ gần thời gian** và **loại bằng chứng**, không theo số lượng hay thứ tự: trên mẫu cố định của `val`, giữ k = 6, thay (i) tỷ lệ event trong ±60 s quanh t₀ 0/33/67/100%, (ii) trace ↔ log, (iii) xáo thứ tự; một nhánh tỷ lệ lân cận 0/100% giữ làm đối chứng âm |
| H2–H5 | | Giữ hình thức; H2 so CTAV với BM25, C1, không-RAG, detector-only như cũ |

**Đóng M4.** DoD đạt (bảng H0 có CI + McNemar; quyết định ghi tại đây); báo cáo
`docs/milestones/M4-h0.md` đủ 4 phần; người dùng đã xem. Kết luận **QUA CÓ ĐIỀU KIỆN** — điều kiện:
GVHD không phản đối (b). Ngày đóng 2026-10-29 (hạn 2026-11-15, sớm 17 ngày).

**GVHD đồng ý (2026-10-29, người dùng báo).** V25 xong; điều kiện của M4 đạt ⇒ M4 **QUA**; mở M5.

**Chưa làm.** Chưa viết code nào cho C2/C3 mới hay H1; `08`, `04` và nháp chương Bài toán đã sửa
theo bảng trên. Chi phí ước tính M5: mỗi điều kiện H1 ≈ 1.200 lần gọi ≈ 1,6 USD theo token (prompt
≈ 2.000 / 310 token), ≈ 1,9 USD nếu billing cao hơn token ≈ 14% như ngày 2026-10-28.

## QĐ-028 — M5: kết quả H1 trên `val`, chưa chọn được đặc trưng C2 (2026-11-01)

**Thiết lập.** Mẫu `eval/samples/h1_val_v1.json.gz` (seed 42), judge `gemini-2.5-flash`, 9 điều kiện,
`repeat` 1, 2 trên `ref` và `near_trace` (`--subset 200`). Phân tích:
`eval/results/h1_val_analysis_v2/h1_analysis.json`; bảng đầy đủ ở `docs/milestones/M5-h1.md`.

**Kiểm tra trước khi phân tích (không gọi API).** Dựng lại prompt của 8 điều kiện đã chạy bằng code hiện
tại: cache trúng 100%, 0 verdict lệch so với `judged.jsonl`. Không có file code, config hay mẫu nào bị
sửa sau lần chạy 2026-10-29, nên không cần chạy lại. `neighbor_trace` thiếu 1/659 lần gọi, đã chạy nốt.

**Kết quả.**

| Biến | Normal | Fault |
|---|---|---|
| Độ dốc theo tỷ lệ bằng chứng gần (0 → 100%) | +0,094 [+0,050; +0,134] | +0,230 [+0,086; +0,370] |
| `near_log` − `near_trace` | −0,326 [−0,389; −0,269] | −0,456 [−0,596; −0,333] |
| `neighbor_trace` − `near_trace` | −0,331 [−0,375; −0,286] | −0,281 [−0,439; −0,123] |
| `order_rev` − `ref_flat` | −0,012 [−0,037; +0,013] | +0,009 [−0,064; +0,073] |
| `ref_flat` − `ref` | +0,020 [+0,001; +0,042], McNemar p = 0,0617 | −0,009 [−0,073; +0,055] |

**Kết luận H1: giữ một phần.**
- Giữ: TRUE_ALERT trên normal tăng theo độ gần thời gian và cao hơn rõ với trace so với log; thứ tự không
  có tác dụng đo được.
- Không đạt chặt: tiêu chí "đơn điệu" của `08` §5.1. Đường normal là 0,515 / 0,554 / 0,611 / 0,600, chững
  lại từ 67%.
- Chưa kiểm: vế "không phải do số lượng", vì `k` giữ cố định = 6.
- Điểm phải viết rõ trong luận văn: tác động **không riêng cho normal**. Recall cũng tăng, độ dốc trên
  fault không nhỏ hơn normal. Đây là độ nhạy chung của judge với bằng chứng, chưa phải thiên lệch chỉ tạo FP.
- Nhánh `neighbor_trace` không trung tính nên không phải đối chứng âm đúng nghĩa, nhưng đi ngược giả
  thuyết cũ của QĐ-011: trace lân cận làm giảm TRUE_ALERT.

**Đặc trưng C2: chưa chọn được (V28).** Trên các điều kiện đã đo, ngưỡng confidence không tách nhãn nhất
quán; θ = 0,95 loại gần hết alert (≤ 0,089 ở mọi điều kiện). Tỷ lệ bằng chứng gần được trích trên normal và
fault có CI chồng nhau (`time_33` 0,485 và 0,638; `time_67` 0,840 và 0,854). Các số này đo trên prompt dựng
và chưa có CI cho ngưỡng; verdict H0 đã cache chỉ được quét ở M6. Khuyến nghị: M6 quét θ trên cache, không
tốn API, đặt trọng tâm vào C3 và báo GVHD. Chờ người dùng chốt.

**Phương sai judge.** Tỷ lệ lật cờ TRUE_ALERT qua `repeat` 0/1/2: `ref` 0,007 (140 normal) và 0,000
(109 fault); `near_trace` 0,000 (70 normal) và 0,035 (57 fault). Nhỏ so với hiệu ứng thời gian và loại
bằng chứng; chỉ đo trên hai điều kiện.

**Chi phí: ước tính theo token, chưa đối chiếu billing (V26).** Token ghi trong log × giá trong code
(0,30 / 2,50 USD mỗi 1 triệu). M5: 6.988 lần gọi thành công, ≈ 9,48 USD, trong đó ngày 2026-11-01 là 753
lần gọi, 1,0093 USD. Không tính request lỗi, retry và request bị ngắt. Số tiền thực bị tính chưa biết; hệ
số 1,14 chỉ suy từ một lần đối chiếu và không được coi là số billing.

**Đính chính QĐ-026.** Dòng "JSON hỏng: 0/5.677 ở mọi run" là sai: lỗi judge duy nhất ở
`h0_val_c1_k0_v1` là JSON bị cắt (1/5.677; `invalid judge JSON: Unterminated string`, candidate
`cand-46328c6dd473c922`, normal). V21 (a) vẫn đủ.

**Sửa code.** `analyze` thêm `gate`, `cited_near_share`, `repeat_stability`. `h1_val.yaml` thêm `run_id`
để `test_committed_configs_load` pass (không đổi prompt).

## QĐ-029 — V28 (b): giảm vai trò C2, trọng tâm sang C3; đóng M5, mở M6 (2026-11-01)

**Người dùng chốt.** Kết luận H1 **giữ một phần** (QĐ-028). V28 chọn **(b)**.

**Nội dung (b).**
- Không chọn đặc trưng C2 nào từ H1: độ gần, loại bằng chứng và confidence chưa tách được normal và fault
  trên các điều kiện đã đo.
- C2 không bị bỏ ngay vì chưa được đo trên verdict H0 thật. M6 chỉ quét θ trên verdict đã cache, không gọi
  thêm LLM.
- Trọng tâm giảm FP của CTAV chuyển sang C3 (bằng chứng bất thường tại `s_0`).
- C2 được giữ hay bỏ theo tiêu chí có sẵn của H3 (`08` §5.1): ablation trên `val` không cho thấy C2 đóng
  góp ⇒ bỏ khỏi phương pháp và ghi lại. Tiêu chí này ghi trước khi quét để tránh chọn sau khi xem số.

**Đóng M5.** QUA, ngày 2026-11-01 (hạn 2026-11-22, sớm 21 ngày). DoD "đặc trưng cho C2" đạt theo nghĩa đã
ghi quyết định không chọn đặc trưng nào, với lý do và số liệu ở QĐ-028.

**GVHD.** Chưa được báo tại thời điểm ghi QĐ này. (b) đổi trọng tâm phương pháp nên người dùng cần báo
GVHD; nếu GVHD phản đối thì mở lại V28.

**Sửa tài liệu.** `08` §4, §5.1 và `04` M5, M6 theo nội dung trên. Chưa viết code M6.

## QĐ-030 — M6 việc 1: baseline `dev` chỉ phủ ≈ 32% span trên `val`; chờ V30 (2026-11-01)

**Thiết lập.** `services/judge/span_baseline.py`, `scripts/build_span_baseline.py`; p50/90/95/99 của
`duration_ms` theo (service, operation), khóa cần ≥ 30 span. Vì nhãn chỉ theo pod, span được giữ phải thuộc
cửa sổ normal của `dev` **và** nằm ngoài mọi khoảng tiêm lỗi [−60 s; +360 s] của cùng hệ thống. Kết quả:
`data/span_baseline.parquet` (không commit), `eval/results/m6_span_baseline_v1/summary.json`. 0 lần gọi LLM.

**Bảng M6-1. Phân loại span trong 303 file trace.**

| Loại | Span |
|---|---:|
| Giữ lại | 123.613 |
| Cửa sổ normal của `dev` nhưng đang có tiêm lỗi trong hệ thống | 518.468 |
| Cửa sổ fault của `dev` | 41.636 |
| Không thuộc `dev` | 3.409.584 |
| Không có cửa sổ | 3.811 |
| Trùng do các file phút chồng lấn | 26.836 |

**Kết quả.** 106 khóa, 96 khóa đủ mẫu. 80,7% span normal của `dev` nằm trong lúc tiêm lỗi, nhưng trung vị p95
lúc tiêm lỗi / lúc sạch chỉ là 1,036 (52 khóa so sánh được; 63,5% khóa cao hơn). Bộ lọc đúng nguyên tắc nhưng
tác động lên ngưỡng nhỏ.

**Phát hiện 8 — đặc tả "phân vị tính trên `dev`" không thực hiện được cho đa số span.** Baseline chỉ phủ
33,2% span cục bộ retrieval của `h0_val_bm25_v3` và 31,8% của `h0_val_c1_k0_v1`. Nguyên nhân là split: normal
chia theo `day|pod`, nên `adservice`, `checkoutservice`, `ts-order-service`, `ts-seat-service`,
`ts-inside-payment-service` không có cửa sổ normal nào trong `dev`. Nới lỏng bộ lọc gần như không giúp: giữ cả
span trong lúc tiêm lỗi chỉ tăng độ phủ từ 2.041 lên 2.055 event (BM25). Không được sinh lại split.

**Bảng M6-2. Thử baseline trượt** (`scripts/span_baseline_probe.py`,
`eval/results/m6_rolling_probe_v1/summary.json`): cùng khóa, trong N phút trước cửa sổ alert, kết thúc 60 s
trước cửa sổ, cần ≥ 30 span. Không dùng nhãn.

| Run | Baseline | Độ phủ | Event vượt p95 trong phần phủ | Trung vị p95 trượt / p95 `dev` |
|---|---|---|---|---|
| BM25 | `dev` | 33,2% | 7,5% | |
| BM25 | trượt 10 phút | 71,6% | 12,7% | 0,281 |
| BM25 | trượt 30 phút | 84,6% | 11,5% | 0,273 |
| BM25 | trượt 60 phút | 93,2% | 13,2% | 0,277 |
| C1 | `dev` | 31,8% | 10,1% | |
| C1 | trượt 10 phút | 68,3% | 7,1% | 0,326 |
| C1 | trượt 30 phút | 84,2% | 7,1% | 0,327 |
| C1 | trượt 60 phút | 92,7% | 7,3% | 0,371 |

**Chưa giải thích được.** Trên khóa có cả hai baseline, p95 trượt chỉ bằng ≈ 0,3 lần p95 `dev`. Chưa kiểm
nguyên nhân (khác ngày, khác tải, khác pod đều có thể). Chênh lệch này khiến việc trộn hai loại ngưỡng không an
toàn. Baseline trượt có thể lẫn span lỗi nếu lỗi bắt đầu trước cửa sổ alert. Mọi số trên chưa dùng nhãn, chưa
cho biết C3 có tách được normal và fault hay không.

**Chờ V30.** Đổi nguồn baseline là đổi đặc tả C3 trong `08`, người dùng quyết định.

## QĐ-031 — M6: V30, CTAV replay trên verdict đã cache, H3 bỏ C2 và C4, chốt `ctav_final.yaml` (2026-11-01)

**V30 — agent tự quyết trong chế độ tự chạy (người dùng cần xác nhận).** Dựng cả hai ngưỡng nền và để quy tắc
chọn quyết định: baseline trượt 60 phút (lùi 60 s, ≥ 30 span; `RollingSpanBaseline` trong
`services/judge/span_baseline.py`) và baseline `dev` (QĐ-030). Đặc trưng neo cho mọi event mà hai run H0 lấy
về: `scripts/build_anchor_features.py`, `eval/configs/m6_anchor_features_val.yaml` →
`eval/results/m6_anchor_features_val_v1/` (0 lần gọi LLM). Độ phủ span: trượt 93,2% / 92,7%, `dev` 33,2% /
31,8% (BM25 / C1) — khớp probe QĐ-030.

**Thiết kế.**
- `services/judge/policy.py` (C2 + C3) và `services/judge/routing.py` (C4) là hàm thuần trên câu trả lời
  judge; thứ tự luật: `require_evidence` → θ_local → gating (θ_local ≤ conf < θ_topo, chỉ tầng 2) → neo.
  Neo = log ERROR/WARN hoặc span chậm hơn ngưỡng nền của chính `s_0`; span không có ngưỡng không neo được.
- C4 đẩy lên tầng 2 khi tầng 1 không có ngữ cảnh, UNCERTAIN (gồm bị C2/C3 hạ) hoặc **FALSE_POSITIVE với
  confidence < `fp_confidence`**. Lý do (đo trên `val`, telemetry): 28/209 fault được C1 bắt thêm đều là
  câu FALSE_POSITIVE có ngữ cảnh của BM25, không câu UNCERTAIN nào. Tầng 2 không chấm khi C1 không lấy được
  event nào.
- `eval/harness/ctav.py` + `py -m eval ctav --config ...`: replay hai run H0 đã chấm **mọi** candidate
  (tầng 1 = `h0_val_bm25_v3`, tầng 2 = `h0_val_c1_k0_v1`); chỉ cộng lần gọi / token của tầng thực sự dùng.
  Ngân sách theo thứ tự thời gian như `runner.Gate`. 0 lần gọi LLM, 0 USD.
- **Kiểm chứng replay:** tắt C2/C3 thì `local_only` và `topology_only` khớp quyết định của `h0_val_bm25_v3`
  và `h0_val_c1_k0_v1` trên toàn bộ cửa sổ (0 lệch); mô phỏng ngân sách 120 khớp
  `h0_val_{bm25,c1_k0,norag}_b120_v1` (0 lệch).
- Đơn giá `gemini-2.5-flash` 0,30 / 2,50 USD mỗi 1M token (theo token, chưa nhân hệ số billing V26).

**Bước 1 — chọn trước khi xem số** (`eval/configs/m6_ctav_select_val.yaml` → `m6_ctav_select_val_v1`).
Lưới θ_topo ∈ {0,80; 0,85; 0,90; 0,95} × `fp_confidence` ∈ {0,80; …; 0,95} × phân vị ∈ {90, 95, 99}, baseline
trượt. Quy tắc: F1 cao nhất trên cửa sổ có telemetry của `val`, chỉ trong điểm `two_tier`; hòa ⇒ ít lần gọi
hơn ⇒ FPR thấp hơn. Chọn θ_topo 0,90, `fp_confidence` 0,95, p90.

**Bảng M6-3. Ablation tại điểm bước 1** (`val`, 7.636 cửa sổ có telemetry, 209 fault; Δ = biến thể − CTAV).

| Biến thể | TP | FP | P | R | F1 [CI95] | FPR | Lần gọi | USD | ΔF1 [CI95] | ΔFPR [CI95] |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|---|
| CTAV hai tầng | 35 | 381 | 0,084 | 0,168 | 0,112 [0,079; 0,145] | 0,051 | 6.687 | 4,88 | | |
| bỏ C2 | 35 | 414 | 0,078 | 0,168 | 0,106 | 0,056 | 6.687 | 4,88 | −0,006 [−0,008; −0,003] | +0,004 [+0,003; +0,006] |
| bỏ C3 | 59 | 614 | 0,088 | 0,282 | 0,134 | 0,083 | 6.512 | 4,65 | +0,022 [−0,001; +0,045] | +0,031 [+0,028; +0,035] |
| bỏ C4 (C1 mọi candidate) | 34 | 217 | 0,136 | 0,163 | 0,148 | 0,029 | 5.677 | 3,28 | **+0,036 [+0,022; +0,049]** | −0,022 [−0,026; −0,019] |
| C3 với `dev` | 29 | 86 | 0,252 | 0,139 | 0,179 | 0,012 | 6.888 | 5,14 | +0,067 [+0,031; +0,104] | −0,040 [−0,044; −0,035] |

**Phát hiện 9 — C4 không đóng góp trên `val`.** TRUE_ALERT của BM25 ở tầng 1 chỉ cần θ_local = 0,80 và
đi thẳng ra quyết định: 276 cảnh báo, 15 TP / 261 FP. Chạy C1 cho mọi candidate với θ_topo và C3 vừa rẻ hơn
(prompt C1 không dài hơn BM25 trên `val`: ≈ 911 / 937 token vào trung bình) vừa F1 cao hơn có ý nghĩa.
Theo tiêu chí H3 (`08` §5.1, "không đóng góp ⇒ bỏ khỏi phương pháp, ghi lại") ⇒ **bỏ C4**.

**Bước 2 — chọn lại trong phương pháp đã rút gọn** (`m6_ctav_select_val_v2.yaml` → `m6_ctav_select_val_v2`).
Cùng quy tắc, chỉ trong điểm `topology_only`; baseline (trượt / `dev`) thành một chiều của lưới. **Đây là lần
nhìn `val` thứ hai**: số `val` của cấu hình chốt lạc quan; chỉ M8 (`test`) cho số không thiên lệch chọn.
Chọn: `dev`, p90, θ_topo 0,85.

**Bảng M6-4. Đường θ** (C1 mọi candidate, C3 `dev` p90; θ_local 0,80).

| θ_topo | TP | FP | Recall | FPR | F1 |
|---|---:|---:|---:|---:|---:|
| 0,80 | 29 | 51 | 0,139 | 0,0069 | 0,201 |
| 0,85 | 29 | 49 | 0,139 | 0,0066 | 0,202 |
| 0,90 | 27 | 47 | 0,129 | 0,0063 | 0,191 |
| 0,95 | 2 | 2 | 0,010 | 0,0003 | 0,019 |

Confidence của judge rời rạc (chủ yếu 0,80 / 0,85 / 0,90) nên đường θ chỉ có bậc. Bỏ C2 (θ_topo → 0,80) chỉ
thêm 2 FP: ΔFPR +0,0003 [+0,0000; +0,0007], cận dưới không > 0 ⇒ theo QĐ-029 **bỏ C2**.

**Cấu hình chốt** `eval/configs/ctav_final.yaml` → `ctav_final_val_v1`: mọi candidate chấm trên ngữ cảnh C1;
θ = 0,80; C3 với ngưỡng `dev` p90, log ERROR/WARN. Ablation thêm lại từng thành phần đã bỏ.

**Bảng M6-5. H3 trên `val` tại cấu hình chốt** (Δ = biến thể − CTAV; McNemar trên fault / normal).

| Biến thể | TP | FP | P | R | F1 [CI95] | FPR | USD | ΔF1 [CI95] | ΔP [CI95] | ΔFPR [CI95] |
|---|---:|---:|---:|---:|---|---:|---:|---|---|---|
| **CTAV** | 29 | 51 | 0,363 | 0,139 | **0,201 [0,138; 0,264]** | 0,0069 | 3,28 | | | |
| + C2 (θ_topo 0,85) | 29 | 49 | 0,372 | 0,139 | 0,202 | 0,0066 | 3,28 | +0,001 | | −0,0003 |
| bỏ C3 (= C1) | 55 | 606 | 0,083 | 0,263 | 0,126 | 0,0816 | 3,28 | −0,074 [−0,124; −0,027] | −0,279 [−0,382; −0,187] | +0,075 [+0,068; +0,081] |
| + C4 (`fp_confidence` 0,95) | 31 | 90 | 0,256 | 0,148 | 0,188 | 0,0121 | 5,14 | −0,013 [−0,030; +0,008] | | +0,005 [+0,004; +0,007] |
| C3 baseline trượt | 34 | 255 | 0,118 | 0,163 | 0,137 | 0,0343 | 3,28 | −0,064 [−0,109; −0,022] | | +0,028 [+0,024; +0,031] |

Kết luận H3 trên `val`: **C3 đóng góp** (bỏ C3 ⇒ precision giảm, CI < 0; McNemar normal p ≈ 10⁻¹⁶⁷).
**C2 không đóng góp.** **C4 không đóng góp** (thêm C4 tốn hơn 57% và F1 không cao hơn). Theo QĐ-029 / `08`
§5.1, C2 và C4 bỏ khỏi phương pháp; code giữ lại để chạy ablation ở M8.

**Bảng M6-6. So với baseline (H2 sơ bộ trên `val` — chưa phải kiểm định).**

| | TP | FP | P | R | F1 [CI95] | FPR | CTAV − X: ΔF1 [CI95] | ΔR [CI95] |
|---|---:|---:|---:|---:|---|---:|---|---|
| BM25 | 34 | 417 | 0,075 | 0,163 | 0,103 [0,072; 0,133] | 0,056 | +0,098 [+0,046; +0,149] | −0,024 (McNemar fault p = 0,41) |
| C1 | 55 | 606 | 0,083 | 0,263 | 0,126 [0,095; 0,156] | 0,082 | +0,074 [+0,027; +0,124] | −0,124 [−0,170; −0,079] |
| LLM không RAG | 18 | 166 | 0,098 | 0,086 | 0,092 [0,056; 0,134] | 0,022 | +0,109 [+0,051; +0,174] | +0,053 [0,000; +0,105] |
| Detector-only | 109 | 1.640 | 0,062 | 0,522 | 0,111 [0,094; 0,131] | 0,221 | | |

**Phát hiện 10 — CTAV trên `val` là phương pháp giảm FP, không giữ được recall của topology.** FPR giảm 8 lần
so với BM25 và 12 lần so với C1; F1 cao hơn có ý nghĩa. Nhưng recall thấp hơn C1 0,124 [0,079; 0,170], nên vế
"recall ≥ C1 − δ" của H2 chỉ đạt với δ ≥ 0,124 (ước lượng điểm; 0,17 theo cận CI). Recall mất chủ yếu ở `network_delay`: 10 fault C1 bắt được thì
CTAV mất cả 10; 29 TP còn lại là `cpu_contention` 19, `cpu_consumed` 8, `exception` 2. Mọi neo đều là span
(không có log ERROR/WARN nào được trích).

**Phát hiện 11 — ngưỡng `dev` thắng một phần nhờ "im lặng có cấu trúc".** 15 service (`adservice`,
`checkoutservice`, `ts-order-service`, `ts-seat-service`, `ts-inside-payment-service`, …) không có ngưỡng `dev`
nên span của chúng không bao giờ neo được; với log toàn INFO, CTAV không thể cảnh báo trên các service này.
Ngưỡng trượt phủ 93% nhưng thấp ≈ 0,3 lần `dev` (QĐ-030, chưa giải thích) nên neo quá dễ. Đây là rủi ro hiệu
lực lớn nhất trước M8: phân bố service của `test` khác `val` thì số của CTAV có thể đổi mạnh (V31).

**Bảng M6-7. H4 — F1 theo ngân sách** (lần gọi theo thứ tự thời gian; hết ngân sách ⇒ không cảnh báo).

| Ngân sách | CTAV | BM25 | C1 | Không RAG |
|---:|---|---|---|---|
| 120 | 0,028 (3 TP / 0 FP) | 0,016 (2 / 44) | 0,023 (3 / 52) | 0,000 (0 / 8) |
| 250 = 500 = 1.000 | 0,109 (12 / 0) | 0,081 (12 / 75) | 0,076 (12 / 95) | 0,053 (6 / 11) |
| 2.000 | 0,195 (23 / 4) | 0,127 (26 / 175) | 0,141 (38 / 292) | 0,092 (12 / 39) |
| 4.000 | 0,207 (25 / 7) | 0,096 (28 / 345) | 0,115 (42 / 479) | 0,075 (12 / 97) |
| đủ (5.677) | 0,201 (29 / 51) | 0,103 | 0,126 | 0,092 |

CTAV ≥ không-RAG ở 120 lần gọi và trội ở mọi mức (ước lượng điểm; CI ở 120 chồng nhau, ở `ctav.json`).
Đoạn phẳng 250–1.000: candidate thứ 250–1.000 theo thời gian không có telemetry. Một lần gọi CTAV = một lần
gọi C1, nên cùng ngân sách số lần gọi với C1.

**Grouping (M6 việc 7).** `services/rca_agent/grouping.py` + model `Incident` (`03` §1.5): cụm thời gian
liên kết đơn (khoảng cách ≤ `t_group_seconds`, mặc định 300 s do nơi gọi truyền từ config) → thành phần liên
thông của đồ thị con dịch vụ (vô hướng) cảm sinh bởi các service bị cảnh báo. Không gọi LLM. Chưa chạy trên
alert thật (M9).

**Chi phí M6:** 0 lần gọi LLM, 0 USD.

**Tái lập.**
```bash
py scripts/build_anchor_features.py --config eval/configs/m6_anchor_features_val.yaml   # ~1 phút, run_id mới
py -m eval ctav --config eval/configs/m6_ctav_select_val.yaml      # bước 1, ~20 s
py -m eval ctav --config eval/configs/m6_ctav_select_val_v2.yaml   # bước 2
py -m eval ctav --config eval/configs/ctav_final.yaml              # cấu hình chốt
```

## QĐ-032 — V31 (a), V32 (a); đóng M6, mở M7 (2026-11-11)

**Người dùng chốt.**
- **V31 → (a).** Giữ `eval/configs/ctav_final.yaml` (C3 dùng ngưỡng `dev` p90) như quy tắc chọn đã định
  trước. Biến thể C3 dùng baseline trượt 60 phút được **đăng ký làm ablation bắt buộc ở M8** để đo rủi ro
  15 service không có ngưỡng `dev` (Phát hiện 11). Không thêm biến thể "`dev`, thiếu thì trượt" (cần thêm một
  lần nhìn `val`).
- **V32 → (a).** Giữ H2 nguyên văn. M8 báo trung thực kết quả vế recall (Phát hiện 10: recall CTAV < C1 trên
  `val`), không đăng ký lại H2 sau khi đã thấy `val`.

**Đóng M6.** QUA CÓ ĐIỀU KIỆN, ngày đóng 2026-11-11 (hạn 2026-12-06). V30 vẫn chờ người dùng xác nhận
(không chặn). V29 (báo GVHD việc V28 (b) và bỏ C2, C4) **chặn bước đăng ký giả thuyết M7**, không chặn việc
Rescue của M7.

**Mở M7.** Rescue Score (C5) + đăng ký giả thuyết H0–H5; danh sách config `test` phải gồm ablation C2/C3/C4 và
C3-trượt (V31).

## QĐ-033 — M7: Rescue Score (C5) trên `val`; công thức rút về 2 thành phần, đóng góp không có ý nghĩa (2026-11-11)

**Thiết kế (cố định trong code trước khi chấm LLM).**
- `services/detector/rescue.py`: hàm thuần `lambda_log`, `phi_topo`, `delta_time`, `active_alerts`,
  `RescueParams` (η ≥ 0, tổng 1), `rescue_score`, `is_rescued`, `eta_grid` (21 điểm với bước 0,2) — đúng `01` §6.2.
- **A = cảnh báo của chính CTAV chốt** (`ctav_final_val_v1`, 80 cảnh báo), không dùng nhãn; nhân quả:
  0 ≤ t_w − t_a ≤ `active_seconds` = 300 s (cửa sổ gom incident `01` §6.5). Cửa sổ được cứu **không** quay lại
  A (không lan truyền dây chuyền) ⇒ quét 147 tổ hợp không cần gọi LLM.
- `N_err` = số dòng log của pod trong chính cửa sổ 60 s, khử trùng lặp (ts, pod, message); dòng lỗi = mức
  ERROR/FATAL/CRITICAL hoặc mẫu `status/code 5xx`, `exception|panic|traceback`; `k_log` = 10, σ = 300 s.
  Khoảng cách Φ_topo: đồ thị dịch vụ vô hướng (`graph.distances`). Mọi tham số ở
  `eval/configs/m7_rescue_features_val.yaml`.
- Lệch roadmap: đặc trưng ghi vào `eval/results/m7_rescue_features_val_v1/rescue_features.parquet`
  (có snapshot config, không ghi đè) thay vì `data/rescue_features.parquet`.
- Khả thi (`02` §6.3): số lần gọi thêm ≤ 50% số lần gọi của CTAV (5.677) ⇒ ≤ 2.838.
- Đánh giá: hợp các cửa sổ được cứu của mọi tổ hợp khả thi chấm **một lần** bằng prompt C1 (cùng retrieval,
  model, temperature với `h0_val_c1_k0_v1`; runner `rescue.windows`, `source = "rescue"`), rồi áp offline
  chính sách CTAV (θ 0,80, C3 `dev` p90) qua `eval/harness/rescue.py`.
- **Quy tắc chọn** (ghi trong code trước khi chấm): trong các tổ hợp khả thi **và "off"**, F1 cao nhất trên
  `val` telemetry; hòa ⇒ ít lần gọi ⇒ FPR thấp ⇒ ít η khác 0. **Rút gọn công thức:** giữ thành phần có η > 0
  ở tổ hợp chọn; mặt `without_<thành phần>` là tổ hợp tốt nhất khi η của thành phần đó = 0.

**Bước 1 — đặc trưng** (`m7_rescue_features_val_v1`, 118 s, 0 LLM). 28.898 cửa sổ, 23.221 không là candidate.
7.254 dòng log lỗi, nhưng 5.742 dòng thuộc pod không có cửa sổ `val` (chủ yếu `frontend` 5.484), chỉ 812 dòng
rơi vào cửa sổ. Số cửa sổ không-candidate có thành phần > 0: **Λ_log 13**, Φ_topo 486, Δ_time 1.457.

**Bước 2 — kế hoạch** (`m7_rescue_plan_val_v1`, 0 LLM). 147/147 tổ hợp khả thi (lớn nhất cứu 1.457 cửa sổ);
hợp 1.459 cửa sổ, tất cả có telemetry, 21 fault (detector bỏ sót 100 fault có telemetry).

**Bước 3 — chấm** (`m7_rescue_val_c1_v1`): 1.459 lần gọi API, 0 lỗi judge, 1.528.366 token vào / 229.047 ra =
**1,03 USD theo token** (≈ 1,18 USD × 1,14). 974/1.459 cửa sổ C1 không lấy được event nào. Câu trả lời thô:
5 TP / 114 FP; sau chính sách CTAV: 2 TP / 51 FP (`m7_anchor_features_rescue_val_v1` cho C3).

**Bảng M7-1. Rescue Score trên CTAV** (`m7_rescue_val_v1`; `val`, 7.636 cửa sổ telemetry, 209 fault).

| | η (Λ, Φ, Δ) | τ | +lần gọi | TP | FP | P | R | F1 [CI95] | FPR |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|
| CTAV (off) | | | 0 | 29 | 51 | 0,363 | 0,139 | 0,201 [0,138; 0,264] | 0,0069 |
| **chọn** | (0; 0,4; 0,6) | 0,8 | 52 | 31 | 67 | 0,316 | 0,148 | 0,202 [0,143; 0,261] | 0,0090 |
| recall cao nhất lưới | (0,6; 0,4; 0) | 0,4 | | 31 | 73 | | 0,148 | | |

CTAV+C5 − CTAV: ΔF1 +0,001 [−0,014; +0,022], ΔRecall +0,010 [0,000; +0,025], **ΔP −0,046 [−0,089; −0,010]**,
**ΔFPR +0,0022 [+0,0011; +0,0034]**; McNemar (mọi cửa sổ): CTAV đúng / C5 sai 16, ngược lại 2, p = 0,0013.

**Bảng M7-2. Đường τ tại η = (0; 0,4; 0,6).**

| τ | 0,3 | 0,4 | 0,5 | 0,6 | 0,7 | 0,8 | 0,9 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cửa sổ được cứu | 1.286 | 1.130 | 614 | 447 | 159 | 52 | 4 |
| Lần gọi LLM | 6.963 | 6.807 | 6.291 | 6.124 | 5.836 | 5.729 | 5.681 |
| Recall | 0,148 | 0,148 | 0,148 | 0,148 | 0,148 | 0,148 | 0,139 |
| FPR | 0,0137 | 0,0133 | 0,0124 | 0,0116 | 0,0097 | 0,0090 | 0,0070 |
| F1 | 0,181 | 0,183 | 0,187 | 0,190 | 0,199 | 0,202 | 0,200 |

**Kết luận theo quy tắc ghi trước:** tổ hợp chọn khác "off" ⇒ `c5_kept = true`; **công thức rút về 2 thành
phần** (Φ_topo, Δ_time; η1 = 0) — hai tham số tự do η2 : η3 và τ. Mặt `without_lambda_log` trùng tổ hợp chọn
(Λ_log không đóng góp); bỏ Φ_topo hoặc Δ_time đều về F1 của "off".

**Phát hiện 12 — C5 không thêm được recall trên `val`.** Cả lưới chỉ cứu thêm tối đa **2 TP** trên 100 fault
detector bỏ sót. Nút thắt không ở cổng Rescue mà ở judge: trong 21 fault được đưa vào, C1 trả lời
FALSE_POSITIVE 16 (đa số đủ 6 bằng chứng, confidence 0,80–0,90), TRUE_ALERT 5; C3 hạ tiếp 3 xuống
UNCERTAIN. Λ_log gần như luôn 0 vì log lỗi của Nezha nằm ở pod không có cửa sổ (`frontend`). Lựa chọn của quy
tắc dựa trên chênh F1 +0,0013 (đổi 2 TP lấy 16 FP); FPR tệ hơn có ý nghĩa. Khớp rủi ro số 2 của roadmap
("Rescue rút về 2 tham số hoặc bỏ C5"). ⇒ **V34**: giữ C5 trong phương pháp chính hay chỉ làm ablation.

**Chi phí M7:** 1.459 lần gọi, 1,03 USD theo token (ngân sách 4 USD, ngưỡng dừng 6 USD).

**Tái lập.**
```bash
py scripts/build_rescue_features.py --config eval/configs/m7_rescue_features_val.yaml       # ~2 phút
py -m eval rescue --config eval/configs/m7_rescue_plan_val.yaml                             # 0 LLM
py -m eval run --config eval/configs/m7_rescue_val_c1.yaml                                  # 1.459 lần gọi (cache)
py scripts/build_anchor_features.py --config eval/configs/m7_anchor_features_rescue_val.yaml
py -m eval rescue --config eval/configs/m7_rescue_val.yaml                                  # 0 LLM
```
(Mỗi lệnh cần `run_id` mới nếu thư mục kết quả đã có.)

## QĐ-034 — V29 đã gửi, V33 (a), V34 (b), V27 toàn bộ, V26 đóng; đăng ký giả thuyết, đóng M7, mở M8 (2026-11-14)

**Người dùng chốt (2026-11-14).**
- **V29:** đã gửi GVHD nội dung V28 (b), việc H3 bỏ C2, C4 (QĐ-031) và kết quả C5 (QĐ-033). Điều kiện của bản
  đăng ký là GVHD **đã được báo**; phản hồi của GVHD (nếu có) ghi thành QĐ mới, không sửa bản đăng ký.
- **V33 → (a):** δ = 0,05 cố định trong vế "recall ≥ C1 − δ" của H2 (người dùng chốt theo khuyến nghị của báo
  cáo M7 §3).
- **V34 → (b):** phương pháp chính = CTAV (`ctav_final.yaml`); C5 chỉ là một điểm ablation của H3 trên `test`
  (η = (0; 0,4; 0,6), τ = 0,8, không quét) (người dùng chốt theo khuyến nghị của báo cáo M7 §3).
- **V27 → toàn bộ:** M8 chấm mọi candidate của `test` (như H0 trên `val`), không giới hạn ở cửa sổ có telemetry.
- **V26 → đóng:** người dùng báo billing đã reset; số dư credit còn ≈ 1.000.000 đ ≈ 38 USD (≈ 26.000 đ/USD).
  Bảng ngân sách tính lại từ số dư này; không đối chiếu ngược các lần chạy trước.

**Đóng M7.** DoD đạt khi mục "Đăng ký giả thuyết H0–H5" dưới đây được commit riêng trước mọi lệnh chạm `test`.
**Mở M8** (G-test) sau commit đó.

## Đăng ký giả thuyết H0–H5 (M7) — **ĐÃ ĐĂNG KÝ 2026-11-14**

> Trạng thái: **ĐÃ ĐĂNG KÝ 2026-11-14** (QĐ-034): GVHD đã được báo V28 (b), việc bỏ C2/C4 (QĐ-031) và kết quả
> C5 (QĐ-033) — V29; người dùng chốt δ = 0,05 (V33 (a)), C5 chỉ là ablation (V34 (b)), chấm toàn bộ candidate
> (V27). Mục này được commit riêng **trước** mọi lệnh chạm `test` và **không sửa** sau đó; mọi lệch khi chạy
> M8 ghi thành QĐ mới.

**Phương pháp đóng băng.** CTAV = `eval/configs/ctav_final.yaml`: C1-paper (`k_graph` 0) cho mọi candidate →
judge `gemini-2.5-flash`, temperature 0, `repeat` 0 → θ 0,80, `require_evidence` → C3 (log ERROR/WARN hoặc
span vượt ngưỡng `dev` p90 của `data/span_baseline.parquet` của chính service). Detector IForest ngưỡng 0,85
fit trên `dev`. C2, C4 đã bỏ (QĐ-031). C5 **không** thuộc phương pháp chính (V34 (b)): chỉ là một điểm ablation
của H3, tham số chốt η = (0; 0,4; 0,6), τ = 0,8 (QĐ-033). Không tham số nào được chỉnh sau khi xem `test`.

**Giao thức chung.**
- `test` chạy một lần (G-test, M8). Phạm vi chấm: **toàn bộ candidate** của `test` (V27). Chỉ số chính: cửa sổ
  có telemetry (QĐ-016/017); "mọi cửa sổ" là phụ.
- CI 95% bootstrap (1.000 mẫu, seed 42) cho chỉ số và hiệu ghép cặp; McNemar chính xác hai phía, α = 0,05.
  H2 là giả thuyết chính; H0, H3, H4 là phụ — báo p thô, không hiệu chỉnh đa so sánh, ghi rõ trong luận văn.
- Cùng judge, prompt, temperature cho mọi phương pháp. Phương sai LLM: `repeat` 1, 2 trên tập con 200 cửa sổ
  telemetry cố định (seed 42) của BM25, C1; báo độ lệch, không dùng để quyết định giả thuyết.
- Lỗi pipeline / judge ⇒ chạy lại với `run_id` mới chỉ hỏi lại câu lỗi (cache); không đổi tham số.

| | Giả thuyết | So sánh trên `test` | Tiêu chí **chấp nhận** (đều phải đạt) |
|---|---|---|---|
| **H0** | Topology chưa hiệu chỉnh tăng recall và tăng FPR so với BM25 | C1 − BM25 | CI ΔRecall có cận dưới > 0 **và** CI ΔFPR có cận dưới > 0; McNemar fault, normal p < 0,05 |
| **H1** | (Cơ chế — đã kiểm trên mẫu `val` ở M5, QĐ-028: giữ một phần) | Không chạy lại trên `test` | — |
| **H2** (chính) | CTAV tốt hơn BM25 | CTAV − BM25; phụ: CTAV − C1, − LLM-không-RAG, − detector-only | (i) CI ΔF1(CTAV − BM25) cận dưới > 0 và McNemar p < 0,05; (ii) FPR không tệ hơn BM25 có ý nghĩa: CI ΔFPR(CTAV − BM25) **không** có cận dưới > 0; (iii) recall ≥ C1 − δ: ước lượng điểm ΔRecall(CTAV − C1) ≥ −δ, **δ = 0,05** (V33 (a); báo kèm CI). Báo riêng từng vế; vế (iii) không đạt thì ghi "H2 đạt một phần" (V32 (a)) |
| **H3** | Mỗi thành phần còn lại đóng góp; thành phần đã bỏ không đóng góp | Một-thay-đổi-một-lần quanh CTAV | **C3:** bỏ C3 ⇒ CI ΔPrecision cận trên < 0. **C2** (thêm θ_topo 0,85): xác nhận bỏ nếu CI ΔFPR chứa 0 hoặc > 0. **C4** (thêm, `fp_confidence` 0,95): xác nhận bỏ nếu chi phí tăng và CI ΔF1 không có cận dưới > 0. **C3-trượt** (V31): báo ΔF1, ΔFPR, số service không neo được. **C5** (QĐ-033): báo ΔRecall, ΔFPR, +lần gọi |
| **H4** | Ở ngân sách nhỏ CTAV không kém LLM-không-RAG | Ngân sách 120 lần gọi theo thứ tự thời gian; đường {120, 250, 500, 1.000, 2.000, 4.000, đủ} | Ước lượng điểm F1(CTAV) ≥ F1(không-RAG) ở 120; báo CI và đường F1 của CTAV, BM25, C1, không-RAG |
| **H5** | Tác tử RCA định vị đúng service gốc | Incident `test` gom từ cảnh báo CTAV của M8 (grouping `01` §6.5); baseline "service có anomaly score cao nhất" | Hit@1 ≥ 0,60, Hit@3 ≥ 0,80, CI ΔHit@1 (RCA − baseline) cận dưới > 0; Alert Reduction ≥ 30% trên incident cascade. Chạy sau M9 |

**Danh sách config `test` (tạo ở M8, sao từ bản `val`, chỉ đổi `split: test`, `g_test: true`, `run_id`).**

| # | Config (`eval/configs/`) | Từ bản `val` | Dùng cho | LLM |
|---|---|---|---|---|
| 1 | `h0_test_bm25.yaml` | `h0_val_bm25.yaml` | H0, H2, H3 (tầng 1 của +C4), detector-only | có |
| 2 | `h0_test_c1_k0.yaml` | `h0_val_c1_k0.yaml` | H0, H2, CTAV (tầng C1) | có |
| 3 | `h0_test_norag.yaml` | `h0_val_norag.yaml` | H2, H4 | có |
| 4 | `h0_test_{bm25,c1_k0,norag}_b120.yaml` | `h0_val_*_b120.yaml` | H4 | 0 (cache) |
| 5 | `m8_anchor_features_test.yaml` | `m6_anchor_features_val.yaml` (runs = #1, #2) | C3, C3-trượt | 0 |
| 6 | `ctav_final_test.yaml` | `ctav_final.yaml` (tầng = #1, #2; ablation: +C2 0,85, bỏ C3, +C4 0,95, C3-trượt) | H2, H3, H4 | 0 (replay) |
| 7 | `m8_rescue_{features,plan}_test.yaml`, `m8_rescue_test_c1.yaml`, `m8_rescue_test.yaml` | bản `m7_*_val` (một điểm η = (0; 0,4; 0,6), τ = 0,8, không quét) | H3 (C5) | có (chỉ cửa sổ được cứu) |
| 8 | `h0_test_{bm25,c1_k0}_rep{1,2}.yaml` | `repeat` 1, 2 trên tập con 200 cửa sổ như M5 (cơ chế chọn tập con dựng ở M8) | phương sai | có |
| 9 | `py -m eval compare` BM25, C1, không-RAG + detector-only | H0 compare | H0, H2 | 0 |

Phạm vi chấm (toàn bộ candidate hay chỉ cửa sổ telemetry) theo V27, chốt khi mở M8.
## QĐ-035 — M8: đếm candidate `test`, ước chi phí trước khi gọi API (2026-11-14)

**Chuẩn bị (0 USD, đã commit trước khi chạy).** Config `test` #1–#8 của bản đăng ký (`30f3f92`, `e6a71cb`,
`48ee7f5`), mỗi file chỉ khác bản `val` ở `run_id`, `split`, `g_test` và tên run đầu vào. Code đánh giá thêm
cho M8, không đổi tham số phương pháp: runner từ chối `split: test` thiếu `g_test`; `ablations()` sinh `with_c2`
khi phương pháp chính không gating (ablation "+C2 0,85" đã đăng ký; kiểm trên `val`: số chính trùng
`ctav_final_val_v1`, ΔFPR bỏ C2 = [0,0000; +0,0007] như QĐ-031); `grid.points` cho Rescue một điểm;
`scripts/make_repeat_subset.py` chọn 200 candidate có telemetry theo seed 42, không dùng nhãn hay verdict.

**Lần đầu chạm `test`:** `m8_test_detector_count_v1` (chỉ detector, 512 s, 0 lần gọi LLM).

| | Cửa sổ | Có telemetry | Candidate | Candidate có telemetry |
|---|---:|---:|---:|---:|
| `val` (`h0_val_bm25_v3`) | 28.898 | 7.636 | 5.677 (19,6%) | 1.749 |
| `test` | 46.849 | 11.985 | **13.699 (29,2%)** | 3.659 |

Detector (ngưỡng 0,85, fit `dev`, không đổi) đưa lên nhiều candidate hơn hẳn trên `test`: 2,41 × `val` trong khi
số cửa sổ chỉ 1,62 ×. Ghi nhận, không chỉnh gì (tham số đã đóng băng).

**Ước chi phí (đơn giá theo token đo trên `val`, đúng loại prompt — quy tắc ngân sách 1).** Từ `metrics.json`
của ba run `val`: prompt không bằng chứng ≈ 0,00034 USD/lần; BM25 có bằng chứng ≈ 0,00121; C1 có bằng chứng
≈ 0,00112. Trên `val` C1 và không-RAG chỉ gọi mới 1.286 và 1.283 lần (phần còn lại trùng prompt đã cache của BM25).

| Run | Lần gọi API mới (ước) | USD theo token |
|---|---:|---:|
| `h0_test_bm25` | 13.699 (10.040 không telemetry + 3.659 có) | ≈ 7,8 |
| `h0_test_c1_k0` | ≈ 2.700 (tối đa 3.659) | ≈ 3,0 (tối đa 4,1) |
| `h0_test_norag` | ≈ 2.700 (tối đa 3.659) | ≈ 0,9 (tối đa 1,2) |
| `repeat` 1, 2 × BM25, C1 (200 cửa sổ) | 800 | ≈ 1,0 |
| C5 một điểm | vài trăm | ≈ 0,3 |
| **Tổng** | | **≈ 13,0 (tối đa 14,4)** ⇒ ≈ 14,8 (tối đa 16,4) sau khi nhân 1,14 |

Trong ngân sách M8 18 USD, dưới ngưỡng dừng 20 USD; số dư ≈ 38 USD. Thứ tự chạy: BM25 trước (điều kiện thử,
quy tắc ngân sách 2), đọc `runtime.json`, rồi mới chạy C1 và không-RAG.

## QĐ-036 — M8: độ lệch detector `dev` → `val` → `test` (mô tả, 0 USD) (2026-11-14)

Phân tích mô tả theo yêu cầu bổ sung của người dùng; không chỉnh ngưỡng, không chạy cấu hình detector nào khác.
Cùng một detector đã đóng băng (IForest, ngưỡng 0,85, fit `dev`) chấm ba split:
`m8_test_shift_dev_detector_v1` (`dev`, chính tập fit), `val_detector_count_v1`, `m8_test_detector_count_v1`.
Kết quả: `eval/results/m8_detector_shift_test_v1/` (`shift.json`, `tables.md` gồm Bảng S2 theo service, S3 theo ngày).

**Bảng M8-S1. Detector theo split.**

| | `dev` | `val` | `test` |
|---|---:|---:|---:|
| Cửa sổ | 19.316 | 28.898 | 46.849 |
| Candidate | 2.898 (15,0%) | 5.677 (19,6%) | 13.699 (29,2%) |
| Điểm anomaly p50 / p75 / p90 / p95 | 0,500 / 0,750 / 0,900 / 0,950 | 0,549 / 0,805 / 0,910 / 0,938 | 0,588 / 0,885 / 0,953 / 0,984 |
| Candidate trong cửa sổ có telemetry | 898 / 5.030 (17,9%) | 1.749 / 7.636 (22,9%) | 3.659 / 11.985 (30,5%) |
| Candidate trong cửa sổ không telemetry | 2.000 / 14.286 (14,0%) | 3.928 / 21.262 (18,5%) | 10.040 / 34.864 (28,8%) |
| Candidate trong fault (= recall detector-only) | 73 / 149 (49,0%) | 109 / 209 (52,2%) | 224 / 346 (64,7%) |
| Candidate trong normal có telemetry (= FPR detector-only, chỉ số chính) | 825 / 4.881 (16,9%) | 1.640 / 7.427 (22,1%) | 3.435 / 11.639 (29,5%) |
| Candidate trong normal, mọi cửa sổ | 2.825 / 19.167 (14,7%) | 5.568 / 28.689 (19,4%) | 13.475 / 46.503 (29,0%) |
| Cửa sổ ngày 2022-08 (Online Boutique): số, tỉ lệ candidate | 4.991 (25,8% split), 28,2% | 3.805 (13,2%), 42,8% | 10.191 (21,8%), 66,8% |
| Cửa sổ ngày 2023-01 (TrainTicket): số, tỉ lệ candidate | 14.325, 10,4% | 25.093, 16,1% | 36.658, 18,8% |
| Service "luôn bật" (≥ 90% cửa sổ là candidate, ≥ 100 cửa sổ) | 2 service, 1.431 cửa sổ | 3 service, 3.001 cửa sổ | 5 service, 6.435 cửa sổ |
| Tỉ lệ candidate ở các service còn lại | 8,2% | 10,4% | 18,0% |

**Đọc bảng.**
- Điểm anomaly là hạng phần trăm trên `dev` (phân vị `dev` trùng đúng 0,10 … 0,99), nên ngưỡng 0,85 cho đúng 15%
  candidate trên `dev` theo cách dựng. Ra ngoài `dev` tỉ lệ này tăng dần: 19,6% (`val`), 29,2% (`test`).
- Độ lệch `val` → `test` đến từ **thành phần service của split**, không từ một ngày bất thường: `test` có nhiều
  cửa sổ Online Boutique hơn (21,8% so với 13,2%) và ở đó tỉ lệ candidate cao hơn hẳn (66,8% so với 42,8%);
  phần TrainTicket chỉ tăng 16,1% → 18,8%. Năm service "luôn bật" của `test` (`checkoutservice`,
  `currencyservice`, `frontend`, `productcatalogservice`, `ts-ui-dashboard`) cho 6.407 candidate = 47% số
  candidate của `test`; `frontend` (1.221 / 1.221) không có cửa sổ nào trong `val`. Split gom theo lần tiêm lỗi nên
  tập service của mỗi split khác nhau (Bảng S2).
- Lệch xảy ra ở cả cửa sổ có và không có telemetry, ở cả fault và normal.

**Hệ quả (ghi trước khi có kết quả judge trên `test`).**
- *Detector-only:* recall 0,647 và FPR 0,295 trên `test` (cửa sổ có telemetry), so với 0,522 và 0,221 trên `val`.
  So sánh `val` cạnh `test` của mọi phương pháp phải đọc cùng độ lệch này: mẫu số candidate đã khác.
- *Đường ngân sách H4:* mức "đủ" trên `test` là 13.699 lần gọi (5.677 trên `val`). Các mốc đã đăng ký
  {120, …, 4.000} tính theo thứ tự thời gian nên phủ phần nhỏ hơn: 4.000 lần gọi = 29% candidate của `test`
  (70% của `val`), và nằm trọn trong ngày 2022-08-22 (4.381 candidate), tức chỉ phản ánh Online Boutique.
- *Chi phí:* số lần gọi BM25 trên `test` gấp 2,41 lần `val` (đã tính ở QĐ-035).

**Tái lập.**
```bash
py -m eval run --config eval/configs/m8_test_shift_dev_detector.yaml       # ~4 phút, 0 LLM
py scripts/m8_detector_shift.py --runs dev=m8_test_shift_dev_detector_v1,val=val_detector_count_v1,test=m8_test_detector_count_v1 --out <tên-mới>
```

---

## QĐ-037 — M8 (tiếp): hoàn tất BM25, C1 (H0 đạt trên `test`) và đặc trưng neo C3; `h0_test_norag_v1` dừng ở 2.917/3.287 câu (2026-11-14 → kiểm kê 2026-11-16)

**Các run đã xong.**
- **`h0_test_bm25_v1`** (`da2bb91`, 10.650,1 s): 13.699 lần gọi LLM = 13.699 lần gọi API mới (3.287 có bằng chứng, 10.412 retrieval rỗng), 0 lỗi judge, 13.304.247 token vào / 1.952.107 token ra = **8,87 USD theo token** (trên cửa sổ có telemetry: 3.659 lần gọi, 7.269.460 / 1.344.920 token, 5,54 USD).
- **`h0_test_c1_k0_v1`** (`0c7689e`, 1.953,1 s): 13.699 lần gọi LLM, **3.299 lần gọi API mới** (10.400 trúng cache BM25 = 75,9%), 0 lỗi judge, **4,71 USD theo token** tính trên 3.299 câu mới trong cache (6.483.088 token vào / 1.104.891 token ra; tổng cả run gồm phần cache là 8,16 USD; riêng cửa sổ telemetry: 3.659 lần gọi, 4,83 USD).
- **`m8_anchor_features_test_v1`** (`cb191d5`, 90,9 s, 0 LLM): dựng đặc trưng neo cho `h0_test_bm25_v1` và `h0_test_c1_k0_v1`. Độ phủ ngưỡng nền trên span truy xuất: baseline trượt 60 phút phủ **95,5%** (13.364/13.992, BM25) và **91,2%** (17.261/18.928, C1); baseline `dev` chỉ phủ **19,1%** (2.676/13.992, BM25) và **16,1%** (3.044/18.928, C1) — thấp hơn trên `val` (33,2% / 31,8%) do `test` có nhiều cửa sổ của các service thiếu ngưỡng `dev` (khớp QĐ-036 và Phát hiện 11).

**Kết quả H0 trên `test`** (đối chiếu từ `eval/results/h0_test_{bm25,c1_k0}_v1/metrics.json`, `eval.harness.compare.compare_subset(..., n_boot=1000, seed=42)` và bản nháp `docs/drafts/ch5-ket-qua-test.md` §5.7.3).

Bảng QĐ-037-1. BM25, C1 và detector-only trên `test` (cửa sổ có telemetry: 11.985 cửa sổ, 346 fault; mọi cửa sổ: 46.849).

| Phương pháp | Tập cửa sổ | TP | FP | P [CI95] | R [CI95] | F1 [CI95] | FPR [CI95] |
|---|---|---:|---:|---|---|---|---|
| BM25 | có telemetry | 34 | 369 | 0,084 [0,058; 0,111] | 0,098 [0,070; 0,130] | 0,091 [0,064; 0,119] | 0,0317 [0,0285; 0,0350] |
| C1 (`k_graph = 0`) | có telemetry | 96 | 1.235 | 0,072 [0,059; 0,085] | 0,277 [0,230; 0,321] | 0,115 [0,093; 0,135] | 0,1061 [0,1007; 0,1118] |
| Detector-only | có telemetry | 224 | 3.435 | 0,061 [0,054; 0,069] | 0,647 [0,601; 0,699] | 0,112 [0,100; 0,126] | 0,2951 [0,2870; 0,3036] |
| BM25 | mọi cửa sổ | 34 | 369 | 0,084 [0,058; 0,112] | 0,098 [0,069; 0,130] | 0,091 [0,064; 0,118] | 0,0079 [0,0071; 0,0088] |
| C1 (`k_graph = 0`) | mọi cửa sổ | 96 | 1.235 | 0,072 [0,059; 0,086] | 0,277 [0,231; 0,324] | 0,115 [0,094; 0,135] | 0,0266 [0,0251; 0,0281] |
| Detector-only | mọi cửa sổ | 224 | 13.475 | 0,016 [0,014; 0,019] | 0,647 [0,600; 0,702] | 0,032 [0,028; 0,036] | 0,2898 [0,2857; 0,2937] |

Bảng QĐ-037-2. Bốn vế tiêu chí H0 đã đăng ký trên `test` (C1 − BM25, cửa sổ có telemetry).

| Vế của tiêu chí | `test` | Kết quả | `val` (tham chiếu, M4) |
|---|---|---|---|
| CI ΔRecall có cận dưới > 0 | **+0,179 [+0,138; +0,226]** | **Đạt** | +0,100 [+0,052; +0,155] |
| CI ΔFPR có cận dưới > 0 | **+0,0744 [+0,0694; +0,0798]** | **Đạt** | +0,0254 [+0,0204; +0,0306] |
| McNemar trên fault, p < 0,05 | **p < 0,001** (p = 3,6 × 10⁻¹⁶; C1 đúng / BM25 sai: 65; ngược lại: 3) | **Đạt** | p < 0,001 (28; 7) |
| McNemar trên normal, p < 0,05 | **p < 0,001** (p = 1,5 × 10⁻¹⁷⁸; BM25 đúng / C1 sai: 966; ngược lại: 100) | **Đạt** | p < 0,001 (276; 87) |
| ΔF1 (báo kèm, không thuộc tiêu chí) | +0,024 [−0,001; +0,052] | — | +0,023 [−0,004; +0,052] |

**Kết luận: H0 được chấp nhận trên `test`** (cả 4 vế đều đạt; hiện tượng tái lập với biên độ lớn hơn `val`).

**Trạng thái `h0_test_norag_v1` và chi phí lũy kế (kiểm kê 2026-11-16).**
- `h0_test_norag_v1` bắt đầu lúc 15:54 ngày 2026-11-14 và bị ngắt lúc 16:18 khi phiên kết thúc; hiện không còn tiến trình `py`/`python` nào đang chạy nền. Thư mục `eval/results/h0_test_norag_v1/` đang rỗng (giữ nguyên, không ghi đè; khi chạy tiếp đổi `run_id` sang `h0_test_norag_v2`).
- Cache `data/llm_cache/gemini.jsonl` có 39.072 dòng (+19.915 dòng kể từ mốc 19.157 đầu M8): sau 13.699 (`bm25`) + 3.299 (`c1_k0`), `h0_test_norag_v1` đã lưu **2.917 / 3.287** câu gọi mới (88,7%; 1.785.322 token vào / 175.248 token ra = **0,97 USD theo token**), chỉ còn thiếu **370 lần gọi API** (≈ 0,12 USD).
- Tổng chi phí M8 đã tiêu trong cache tới nay: **14,55 USD theo token** (8,87 + 4,71 + 0,97; 21.572.657 token vào / 3.232.246 token ra). Người dùng đã đồng ý chạy tiếp phần còn lại (`h0_test_norag_v2`, C5 một điểm, `repeat` ×4, ước thêm ≈ 1,2–1,5 USD theo token ⇒ tổng M8 ≈ 15,8–16,0 USD theo token) dù có thể vượt ngưỡng dừng 20 USD khi quy đổi billing.

**Quyết định của người dùng (2026-11-16).**
- **V30 → (c):** Xác nhận dựng cả hai ngưỡng nền cho C3 (`RollingSpanBaseline` trượt 60 phút và `dev` cố định), để quy tắc chọn trên `val` quyết định ⇒ giữ `dev` p90 cho cấu hình chính (`eval/configs/ctav_final.yaml`) và giữ baseline trượt 60 phút làm ablation bắt buộc ở M8. Điều kiện còn lại của M6 hoàn tất ⇒ **M6 chuyển từ `QUA CÓ ĐIỀU KIỆN` sang `QUA`**.
- **V35 → (a):** Chấm thủ công context precision 50 cửa sổ trên `test` là phép đo mô tả, không gắn tiêu chí giả thuyết. Agent tự chọn 50 cửa sổ có telemetry (`seed = 42`, cân theo phương pháp), xuất file mù `eval/manual/context_precision_test_v1.csv` kèm hướng dẫn ≤ 1 trang; người dùng chấm sau, **không chặn** đóng M8 / mở M9.
- **V29 → đóng:** Phần trao đổi với GVHD do người dùng tự giải quyết, không chặn mốc nào.
- **Xác nhận 2 thiết kế Rescue của M7 & M8 (QĐ-033):** (i) tập cảnh báo đang hoạt động $A$ = cảnh báo của chính CTAV chốt trong khoảng nhân quả $0 \le t_w - t_a \le 300\text{ s}$, không lan truyền dây chuyền; (ii) lưu đặc trưng tại `eval/results/m7_rescue_features_<split>_v1/rescue_features.parquet` (kèm snapshot config) thay cho `data/rescue_features.parquet`.
- **Chốt 3 lựa chọn rút ngắn đường găng M8 → M12:**
  1. Cho phép chạy song song các làn (M8 thực nghiệm `test` / M9-A trên `val` dùng backend `mock` tới khi M8 xong phần API / viết nháp Ch1–Ch4) thay vì chờ tuần tự từng mốc.
  2. Tính kết quả chính thức **H5 ngay ở M9-B qua harness** (trên cảnh báo CTAV của M8); sang M10 pipeline E2E phải tái lập khớp (parity) đúng tập incident đó và đo thêm độ trễ.
  3. Áp dụng sẵn 3 ưu tiên cắt giảm theo `04` §9: cắt `propagation.py` mức 2 (LLM full call chain — ưu tiên cắt 1), chỉ làm mức 1 (1-hop ngược thuần thuật toán); màn hình `ExperimentComparison` trên Dashboard dùng bảng tĩnh sinh từ `eval/results/` (ưu tiên cắt 4); và ở M11 xuất 30 incident ngẫu nhiên để người dùng chấm tối thiểu **15 incident đầu** là đủ hợp lệ (ưu tiên cắt 3).

---

## QĐ-038 — M8 hoàn tất: kết quả G-test H0–H4 trên `test`, Phát hiện 11, C5 một điểm, phương sai `repeat` và quyết toán API (2026-11-16)

**Hoàn tất toàn bộ cấu hình đã đăng ký ở `be2b985` (0 lỗi judge ở mọi run).**
- **`h0_test_norag_v2`** (tiếp tục phần dở của `_v1`, giữ nguyên thư mục `eval/results/h0_test_norag_v1/` rỗng; cập nhật `run_id` ở `h0_test_norag.yaml` và `baselines.norag` ở `ctav_final_test.yaml`): 13.699 lần gọi LLM, **370 lần gọi API mới** (97,3% trúng cache = 10.412 câu từ BM25 + 2.917 câu từ `_v1`), 0 lỗi judge, 0,1239 USD theo token cho 370 câu mới (tổng `norag` mới `_v1 + _v2` = 3.287 câu, 2.008.165 token vào / 198.075 token ra = **1,0976 USD theo token**; tổng cả 13.699 câu gồm phần cache rỗng là 4,37 USD).
- **Ba bản ngân sách nhỏ `_b120`** (`h0_test_{bm25,c1_k0,norag}_b120_v1`): 120 lần gọi LLM mỗi run, **0 lần gọi API mới** (100% trúng cache), 0 lỗi judge; khớp tuyệt đối (100%) với điểm `budget = 120` trên đường ngân sách của `ctav_final_test_v1/ctav.json`.
- **Replay CTAV và kiểm định ghép cặp (0 LLM):** `ctav_final_test_v1` (`py -m eval ctav`), `m8_finding11_test_v1` và `m8_finding11_val_v1` (`scripts/m8_finding11.py`), `h0_test_compare_bm25ref_v1` và `h0_test_compare_c1ref_v1` (`py -m eval compare`), `m8_test_tables_v1` (`scripts/m8_tables.py --rescue m8_rescue_test_v1`).
- **C5 một điểm trên `test`** (`η = (0; 0,4; 0,6), τ = 0,8`, không quét): `m8_rescue_features_test_v1` (46.849 cửa sổ, 0 LLM) → `m8_rescue_plan_test_v1` (61 cửa sổ được cứu, tất cả đều có telemetry: 3 fault, 58 normal) → `m8_rescue_test_c1_v1` (**61 lần gọi API mới**, 0 lỗi judge, 121.146 token vào / 21.336 token ra = **0,0897 USD theo token**) → `m8_anchor_features_rescue_test_v1` → `m8_rescue_test_v1`.
- **Phương sai judge `repeat` 1, 2** trên tập con cố định 200 candidate có telemetry (`eval/samples/m8_repeat_test_v1.csv`, seed 42: 6 fault, 194 normal): chạy tuần tự 4 run `h0_test_{bm25,c1_k0}_rep{1,2}_v1`, 0 lỗi judge ở cả 4 run. Tổng cộng **748 lần gọi API mới** (`bm25_rep1` 200, `bm25_rep2` 200, `c1_k0_rep1` 174, `c1_k0_rep2` 174 — 26 cửa sổ mỗi run C1 không có bằng chứng nên trúng cache `bm25_rep1`/`rep2`), 1.448.622 token vào / 258.335 token ra = **1,0804 USD theo token**.
- **Mẫu mù chấm tay context precision (V35 (a), 0 LLM):** `eval/manual/context_precision_test_v1.csv` (50 cửa sổ có telemetry = 25 fault + 25 normal, seed 42; 525 sự kiện bằng chứng phân biệt, ẩn phương pháp và nhãn), file khóa `.key.csv` và hướng dẫn ≤ 1 trang `eval/manual/README-context-precision.md`.

**Bảng QĐ-038-1. Toàn bộ phương pháp trên `test` (cửa sổ có telemetry: 11.985 cửa sổ, 346 fault — chỉ số chính; mọi cửa sổ: 46.849).**

| Phương pháp | Tập cửa sổ | TP | FP | Precision | Recall [CI95] | F1 [CI95] | FPR [CI95] |
|---|---|---:|---:|---:|---|---|---|
| Detector-only | có telemetry | 224 | 3.435 | 0,061 | 0,647 [0,601; 0,699] | 0,112 [0,100; 0,126] | 0,2951 [0,2870; 0,3036] |
| LLM-không-RAG | có telemetry | 37 | 371 | 0,091 | 0,107 [0,077; 0,139] | 0,098 [0,071; 0,126] | 0,0319 [0,0288; 0,0351] |
| BM25 | có telemetry | 34 | 369 | 0,084 | 0,098 [0,070; 0,130] | 0,091 [0,064; 0,119] | 0,0317 [0,0285; 0,0350] |
| C1 (`k_graph = 0`) | có telemetry | 96 | 1.235 | 0,072 | 0,277 [0,230; 0,321] | 0,114 [0,093; 0,135] | 0,1061 [0,1007; 0,1118] |
| **CTAV** (`dev` p90) | có telemetry | **14** | **64** | **0,179** | **0,040 [0,022; 0,061]** | **0,066 [0,036; 0,100]** | **0,0055 [0,0042; 0,0069]** |
| LLM-không-RAG | mọi cửa sổ | 37 | 1.203 | 0,030 | 0,107 [0,077; 0,138] | 0,047 [0,033; 0,061] | 0,0259 [0,0244; 0,0274] |
| CTAV (`dev` p90) | mọi cửa sổ | 14 | 64 | 0,179 | 0,040 [0,022; 0,062] | 0,066 [0,036; 0,099] | 0,0014 [0,0010; 0,0017] |

*(BM25, C1 và detector-only trên mọi cửa sổ đã ghi ở Bảng QĐ-037-1; trên các cửa sổ không có telemetry, `require_evidence: false` khiến LLM-không-RAG sinh thêm 832 FP, nâng tổng từ 371 lên 1.203 FP.)*

**Bảng QĐ-038-2. Kết quả kiểm định các giả thuyết H0–H4 theo đúng tiêu chí đã đăng ký (`be2b985`, cửa sổ có telemetry).**

| Giả thuyết | Vế / Thành phần | Số đo trên `test` | Kết quả | Đối chiếu `val` |
|---|---|---|---|---|
| **H0** | Cả 4 vế (C1 − BM25) | ΔRecall +0,179 [+0,138; +0,226]; ΔFPR +0,0744 [+0,0694; +0,0798]; McNemar fault, normal p < 0,001 | **Chấp nhận** | Chấp nhận (QĐ-026) |
| **H2** (chính) | (i) CI ΔF1(CTAV − BM25) cận dưới > 0 & McNemar p < 0,05 | ΔF1 −0,025 [−0,067; +0,014]; McNemar mọi cửa sổ p < 0,001 (fault p = 0,004 nghiêng về BM25) | **Không đạt** | Đạt (+0,098 [+0,046; +0,149]) |
| **H2** | (ii) CI ΔFPR(CTAV − BM25) không có cận dưới > 0 | ΔFPR **−0,0262 [−0,0297; −0,0229]** (Precision +0,095 [+0,014; +0,186]) | **Đạt** | Đạt (−0,0493) |
| **H2** | (iii) ΔRecall(CTAV − C1) ≥ −0,05 | ΔRecall **−0,237 [−0,281; −0,193]** | **Không đạt** | Không đạt (−0,124) |
| **H2** | **Kết luận chung H2** | Đạt vế (ii), không đạt vế (i) và (iii) | **Không được chấp nhận** | Đạt một phần |
| **H3** | C3 (`no_c3 − CTAV`: CI ΔPrecision cận trên < 0) | ΔPrecision **−0,107 [−0,197; −0,030]** (14/64 → 96/1.235) | **Đạt** (C3 đóng góp) | Đạt (−0,279) |
| **H3** | C2 (`with_c2 − CTAV`: CI ΔFPR chứa 0 hoặc > 0) | ΔFPR **+0,0000 [+0,0000; +0,0000]** (14/64 → 14/64; 54 cửa sổ bị gating hạ đều đã bị C3 hạ) | **Đạt** (xác nhận bỏ C2) | Đạt (−0,0003 [−0,0007; 0,0000]) |
| **H3** | C4 (`with_c4 − CTAV`: chi phí tăng & CI ΔF1 không có cận dưới > 0) | 16.985 so với 13.699 lần gọi (13,56 so với 8,16 USD); ΔF1 **−0,001 [−0,001; +0,000]** (14/68) | **Đạt** (xác nhận bỏ C4) | Đạt (−0,013; 5,14 vs 3,28 USD) |
| **H3** | C3-trượt (`c3_rolling_baseline − CTAV`, báo mô tả) | **47 TP, 391 FP, P = 0,107, R = 0,136, F1 = 0,120 [0,090; 0,151], FPR = 0,0336**; ΔF1 **+0,054 [+0,017; +0,091]**, ΔRecall **+0,095 [+0,061; +0,133]**, ΔFPR +0,0281 [+0,0247; +0,0315] | — | 34/255, F1 0,137 (ΔF1 −0,064) |
| **H3** | C5 một điểm (`η = (0; 0,4; 0,6), τ = 0,8`, báo mô tả) | 61 cửa sổ được cứu → **14 TP, 65 FP** (+0 TP, +1 FP); ΔRecall +0,000, ΔFPR +0,0001 [+0,0000; +0,0003], ΔF1 −0,000 [−0,001; +0,000], +61 lần gọi | — | +2 TP / +16 FP, +52 lần gọi |
| **H4** | Ngân sách 120 lần gọi: F1(CTAV) ≥ F1(LLM-không-RAG) | CTAV **0,034 [0,011; 0,064]** (6 TP, 0 FP, P = 1,000) so với không-RAG **0,017 [0,000; 0,038]** (3 TP, 3 FP); BM25 0,017; C1 0,058 | **Chấp nhận** | Đạt (0,028 vs 0,000) |

**Nguyên nhân H2 không đạt và kiểm chứng Phát hiện 11 trên `test` (`m8_finding11_test_v1` đối chiếu `m8_finding11_val_v1`).**
- Trên phễu quyết định của 11.985 cửa sổ có telemetry (346 fault): detector giữ 3.659 candidate (224 fault, 3.435 normal) → judge với C1 trả `TRUE_ALERT` thô cho 1.418 cửa sổ (96 fault, 1.322 normal) → luật `require_evidence` hạ 87 normal (còn 96 TP, 1.235 FP; ngưỡng θ = 0,80 hạ 0) → C3 (`dev` p90) hạ tiếp 1.253 cửa sổ (**82 fault và 1.171 normal**), còn **14 TP, 64 FP**.
- Phân tách theo độ phủ ngưỡng nền `dev` (`m8_finding11_test_v1`): trên `test`, **32 / 42 service** có telemetry (10.557 / 11.985 cửa sổ = **88,1%**; 11 / 20 service có fault với **211 / 346 fault = 61,0%**, cao hơn nhiều so với 105 / 209 = 50,2% trên `val`) **không có ngưỡng `dev` p90** trong `data/span_baseline.parquet` (gồm các service nhiều fault nhất của `test`: `checkoutservice` 35 fault / 17 C1 TP, `adservice` 21 / 9, `currencyservice` 21 / 10, `ts-food-service` 18 / 9, `productcatalogservice` 14 / 8, `ts-preserve-service` 7 / 7, `ts-basic-service` 32 / 5). Vì các service này đồng thời không phát log ERROR/WARN trong cửa sổ GĐ2, C3 với ngưỡng `dev` hạ **trọn 67 / 67 C1 TP về 0 TP** (và 1.136 C1 FP về 0 FP), làm mất **0,194 recall** trên toàn tập (so với 0,110 = 23/209 trên `val`). Ở 10 service có ngưỡng `dev` (135 fault), C1 bắt 29 TP / 99 FP và CTAV giữ 14 TP / 64 FP (recall 0,104).
- Ngược lại, khi thay **duy nhất** nguồn ngưỡng của C3 từ `dev` tĩnh sang ngưỡng trượt 60 phút đã đăng ký trước trong H3 (`c3_rolling_baseline`, phủ 91,2% span C1 trên `test` thay vì 16,1%), hệ thống đạt **47 TP, 391 FP, F1 = 0,120 [0,090; 0,151], FPR = 0,0336**: bắt nhiều hơn BM25 **13 fault** (47 so với 34 TP, +38%), cắt **68,3% cảnh báo sai của C1** (1.235 xuống 391 FP, đưa FPR về sát BM25: 0,0336 so với 0,0317), và đạt F1 điểm cao nhất trong mọi phương pháp trên `test` (cao hơn CTAV `dev` một cách có ý nghĩa: ΔF1 +0,054 [+0,017; +0,091]). Như vậy, việc H2 bác bỏ cấu hình đóng băng đến từ **độ lệch độ phủ service của ngưỡng tĩnh `dev` dưới giao thức chia split theo lần tiêm lỗi** (Phát hiện 11 kết hợp độ lệch thành phần split QĐ-036), không phải do bản thân nguyên lý neo bằng chứng bất thường tại `s_0` thất bại. Báo cáo giữ nguyên kết luận **H2 không được chấp nhận** cho cấu hình đóng băng theo đúng cam kết tiền đăng ký, đồng thời trình bày đối chứng `c3_rolling_baseline` trong phần phân tích cơ chế (§5.8.1–5.8.2).
- Ở C5 một điểm (`m8_rescue_test_v1`), trong 61 cửa sổ được cứu chỉ có 3 cửa sổ fault và cả 3 đều bị judge trên bằng chứng C1 trả `FALSE_POSITIVE` ngay trước C3 (0/3 thành cảnh báo), trong khi 58 cửa sổ normal sinh 19 `TRUE_ALERT` ở C1 và C3 lọc còn 1 FP (+0 TP, +1 FP) — xác nhận trọn vẹn Phát hiện 12 trên `test`.

**Phương sai judge qua `repeat` 0, 1, 2 (200 cửa sổ có telemetry: 6 fault, 194 normal).**
- **BM25:** tỉ lệ `TRUE_ALERT` thô ở `repeat` 0 / 1 / 2 là 0,120 (24) / 0,110 (22) / 0,120 (24); tỉ lệ quyết định cảnh báo cuối cùng là 0,085 (17) / 0,075 (15) / 0,085 (17). Có **198 / 200 cửa sổ (99,0%)** đồng thuận cả 3 lần; chỉ **2 / 200 (0,010 [0,000; 0,025])** đổi quyết định (0/6 fault, 2/194 normal), F1 dao động 0,0870–0,0952 (SD = 0,0048).
- **C1:** tỉ lệ `TRUE_ALERT` thô là 0,370 (74) / 0,375 (75) / 0,375 (75); tỉ lệ cảnh báo cuối cùng là 0,335 (67) / 0,340 (68) / 0,340 (68). Có **199 / 200 cửa sổ (99,5%)** đồng thuận cả 3 lần; chỉ **1 / 200 (0,005 [0,000; 0,015])** đổi quyết định (0/6 fault, 1/194 normal), F1 dao động 0,1351–0,1370 (SD = 0,0011). Phương sai ngẫu nhiên của `gemini-2.5-flash` ở temperature 0 là không đáng kể so với mọi hiệu ứng giữa các phương pháp.

**Bảng QĐ-038-3. Quyết toán API của M8 trong `data/llm_cache/gemini.jsonl` (dòng 19.157 → 40.251).**

| Nhóm run | API mới (ước QĐ-035) | API mới (thực) | Token vào | Token ra | USD theo token (ước) | USD theo token (thực) |
|---|---:|---:|---:|---:|---:|---:|
| `h0_test_bm25_v1` | 13.699 | 13.699 | 13.304.247 | 1.952.107 | 7,80 | **8,8715** |
| `h0_test_c1_k0_v1` | ≈ 2.700 | 3.299 | 6.483.088 | 1.104.891 | 3,00 | **4,7072** |
| `h0_test_norag` (`_v1` 2.917 + `_v2` 370) | ≈ 2.700 | 3.287 | 2.008.165 | 198.075 | 0,90 | **1,0976** |
| `m8_rescue_test_c1_v1` (C5 một điểm) | vài trăm | 61 | 121.146 | 21.336 | 0,30 | **0,0897** |
| 4 run `repeat` (`bm25` 2×200, `c1` 2×174) | 800 | 748 | 1.448.622 | 258.335 | 1,00 | **1,0804** |
| **Tổng M8** | **≈ 20.100** | **21.094** | **23.365.268** | **3.534.744** | **13,00** | **15,8464** |

*(Riêng phiên 2026-11-16 tiêu 1.179 lần gọi mới = 1,2940 USD theo token; toàn bộ phần gọi API của M8 đã hoàn tất 100%, nằm gọn dưới ngân sách M8 18 USD theo token.)*

**Tái lập phần chạy nốt của M8.**
```bash
py -m eval run --config eval/configs/h0_test_norag.yaml          # h0_test_norag_v2
py -m eval run --config eval/configs/h0_test_bm25_b120.yaml      # + c1_k0_b120, norag_b120 (100% cache)
py -m eval ctav --config eval/configs/ctav_final_test.yaml
py scripts/m8_finding11.py --ctav ctav_final_test_v1 --c1 h0_test_c1_k0_v1 --out m8_finding11_test_v1
py scripts/m8_finding11.py --ctav ctav_final_val_v1 --c1 h0_val_c1_k0_v1 --out m8_finding11_val_v1
py scripts/build_rescue_features.py --config eval/configs/m8_rescue_features_test.yaml
py -m eval rescue --config eval/configs/m8_rescue_plan_test.yaml
py -m eval run --config eval/configs/m8_rescue_test_c1.yaml
py scripts/build_anchor_features.py --config eval/configs/m8_anchor_features_rescue_test.yaml
py -m eval rescue --config eval/configs/m8_rescue_test.yaml
py -m eval run --config eval/configs/h0_test_bm25_rep1.yaml      # chạy tuần tự rep1, rep2 cho bm25 và c1_k0
py -m eval compare --runs bm25=h0_test_bm25_v1,c1=h0_test_c1_k0_v1,norag=h0_test_norag_v2,ctav=ctav_final_test_v1 --detector-only h0_test_bm25_v1 --out h0_test_compare_bm25ref_v1
py -m eval compare --runs c1=h0_test_c1_k0_v1,ctav=ctav_final_test_v1 --out h0_test_compare_c1ref_v1
py scripts/m8_tables.py --split test --compare-bm25 h0_test_compare_bm25ref_v1 --compare-c1 h0_test_compare_c1ref_v1 --ctav ctav_final_test_v1 --rescue m8_rescue_test_v1 --out m8_test_tables_v1
py scripts/m8_context_precision_sample.py --bm25 h0_test_bm25_v1 --c1 h0_test_c1_k0_v1 --out eval/manual/context_precision_test_v1.csv
```

---

## QĐ-039 — Người dùng đã xem báo cáo M8; V36 (a); đóng M8, mở M9 (2026-11-16)

**Người dùng chốt (2026-11-16, sau khi đọc `docs/milestones/M8-g-test.md`, ghi chú bàn giao và QĐ-033..038).**
- **V36 → (a):** chỉ số **chính thức** của H5 ở M9-B tính trên đúng tập cảnh báo của cấu hình đóng băng
  `ctav_final_test_v1` (78 cảnh báo: 14 TP, 64 FP), theo nguyên văn bản đăng ký `be2b985` ("Incident `test` gom
  từ cảnh báo CTAV của M8"). Kết luận từng vế của H5 (Hit@1 ≥ 0,60; Hit@3 ≥ 0,80; cận dưới CI ΔHit@1 > 0;
  Alert Reduction ≥ 30%) **chỉ** lấy từ tập này.
- **Dòng độ nhạy (báo kèm, mô tả):** chạy đúng cùng cấu hình RCA đã chốt trên `val` (`rca_final.yaml`, không đổi
  tham số nào) trên 438 cảnh báo của ablation `c3_rolling_baseline` (47 TP, 391 FP) của `ctav_final_test_v1`.
  Dòng này không thuộc tiêu chí H5, không dùng để chọn lại `T_group` hay quy tắc xếp hạng, và phải ghi nhãn rõ
  "độ nhạy, ngoài bản đăng ký" ở mọi bảng. Quyết định này được ghi **trước** khi M9-B chạm `test`.
- Lý do (báo cáo M8 §3): CTAV đóng băng không phát cảnh báo nào ở 11 / 20 service có fault trên `test` (thiếu
  ngưỡng `dev`, Phát hiện 11), nên đánh giá RCA chỉ trên 78 cảnh báo sẽ có mẫu incident nhỏ và CI rộng.

**Đóng M8.** Ba điều kiện của `04` §2 đã đủ: DoD đạt (bảng H0–H4 trên `test`, kết luận H2 viết ra — QĐ-038),
báo cáo mốc đủ 4 phần, người dùng đã xem và trả lời vấn đề chặn mốc sau (V36). Commit M8 hoàn tất: `b639e42`.
V35 (chấm tay 525 dòng context precision) vẫn mở, hạn trước M12, không chặn M9–M11.

**Mở M9 (RCA Agent).** Theo QĐ-037: M9-A trên `val` (grouping, propagation mức 1, summarizer; chốt
`eval/configs/rca_final.yaml` bằng commit riêng) rồi M9-B trên `test` (H5, một lần). Propagation mức 2 đã cắt.
M8 đã xong phần API nên M9 được gọi Gemini thật trong ngân sách 1 USD (ngưỡng dừng 2 USD). M9 dùng QĐ-040..044.

**Ghi chú khi đọc lại M8 (không đổi kết luận nào).**
- *Đính chính làm tròn:* F1 của C1 trên `test` (cửa sổ có telemetry) là 2·96 / (2·96 + 1.235 + 250) = 0,1145 ⇒
  **0,114** như Bảng QĐ-038-1; Bảng QĐ-037-1 ghi 0,115 là lệch làm tròn.
- *`c3_rolling_baseline` là phân tích cơ chế, không phải phương pháp thay thế:* trên `val` nó kém cấu hình `dev`
  (F1 0,137 so với 0,201) nên quy tắc chọn ở M6 đã chọn đúng theo dữ liệu lúc đó; trên `test` FPR của nó xấp xỉ
  BM25 (0,0336 so với 0,0317) và CI F1 chồng lên CI của BM25.
- *H4 đạt trên mẫu nhỏ:* 6 TP so với 3 TP ở 120 lần gọi, hai CI chồng nhau, tiêu chí đăng ký chỉ dùng ước lượng
  điểm; cùng ngân sách đó C1 đạt F1 0,058, cao hơn CTAV.
- *Vế C2 của H3:* ΔFPR bằng đúng 0 vì cả 54 cửa sổ C2 hạ đều đã bị C3 hạ trước — đạt theo tiêu chí, nhưng không
  phải bằng chứng độc lập rằng C2 vô ích khi không có C3.

---

## QĐ-040 — M9-A: thiết lập đánh giá RCA trên `val`; định nghĩa và quy tắc chọn viết trước khi xem số (2026-11-16)

**Bối cảnh.** Người dùng giao M9-A qua prompt P2 (`docs/prompts/M8-M12-prompts.md`), dẫn chiếu QĐ-037 và QĐ-039.
So với lúc prompt được viết: M8 đã đóng nên không còn phiên chạy song song, và "M8: xong phần API" đã đạt nên
summarizer được gọi Gemini thật. Phiên này **chỉ dùng `val`**: không đọc, không chạy, không tạo gì thuộc `test`.

**Quyết định (đều nằm trong code ở commit `e455004`, trước lần chạy đầu tiên trên `val`).**

1. *Đầu vào.* 80 cảnh báo của `ctav_final_val_v1` (`decision == alert`); nội dung bằng chứng lấy từ
   `h0_val_c1_k0_v1/retrieval.jsonl`. Harness còn đọc được cảnh báo của một biến thể ablation replay từ config
   CTAV (`input.ctav_config` + `input.variant`) để M9-B làm dòng độ nhạy V36 (a); trên `val` đã kiểm: biến thể
   `ctav` cho đúng 80 cảnh báo, `c3_rolling_baseline` cho 289 = TP + FP ghi ở `ctav.json`.
2. *Nhãn incident* (`02` §4.3, QĐ-001, QĐ-003). Một lần tiêm lỗi phủ [cửa sổ fault đầu; cửa sổ fault cuối + 60 s).
   Một cảnh báo thuộc mọi lần tiêm lỗi mà cửa sổ của nó giao về thời gian, **bất kể service**. Incident `labelled`
   khi các cảnh báo của nó thuộc đúng một lần tiêm lỗi; `ambiguous` khi thuộc từ hai lần trở lên (loại khỏi Hit@k,
   có đếm); `no_fault` khi không thuộc lần nào (không có root cause để tìm; loại, có đếm). Lần tiêm lỗi của split
   lấy từ `data/window_index.csv` **lọc theo `window_id` của split đang chạy**.
3. *Alert Reduction Ratio* trên một tập cảnh báo = 1 − (số incident chứa ít nhất một cảnh báo của tập) / (số cảnh
   báo của tập). Các tập: `all`; `fault`; `type:<loại lỗi>`; `cascade`.
4. *Propagation mức 1* (`services/rca_agent/propagation.py`). Lỗi lan ngược chiều gọi, nên từ mỗi service có cảnh
   báo đi **một bước theo chiều gọi**: service đó đổ lỗi cho các callee trực tiếp có dấu hiệu bất thường, không có
   thì đổ cho chính nó; mỗi service có cảnh báo góp đúng một phiếu, chia đều. Điểm = số phiếu / số service có cảnh
   báo; hoà thì xét anomaly score cao nhất của service trong khoảng thời gian incident, rồi tên. Phiếu đếm theo
   **service**, không theo số cảnh báo, và chia cho số service có cảnh báo ⇒ thứ hạng không phụ thuộc số cảnh báo
   tuyệt đối. Baseline của H5: xếp các service có cảnh báo theo anomaly score cao nhất trong các cảnh báo của incident.
5. *Hit@k* trên incident `labelled`; báo thêm Hit@k trên **mọi lần tiêm lỗi** của split (lần không có incident
   `labelled` nào tính là trượt; có nhiều incident thì lấy incident sớm nhất).
6. *CI.* Bootstrap percentile, 1.000 mẫu, seed 42. Hit@k lấy mẫu lại theo incident (ΔHit@1 ghép cặp dùng cùng bộ
   mẫu); ARR lấy mẫu lại theo cụm thời gian của `T_group` lớn nhất đang xét (chứa trọn incident của mọi `T_group`
   nhỏ hơn).
7. *Quy tắc chọn `T_group`* (`select_t_group`): (i) chỉ giữ các `T` có ít incident `ambiguous` nhất; (ii) mốc
   tham chiếu là 300 s (`01` §6.5) nếu còn được giữ, không thì `T` nhỏ nhất còn lại; (iii) một `T` khác chỉ thay
   mốc khi ARR trên tập `fault` cao hơn với cận dưới CI95 ghép cặp > 0, nhiều `T` như vậy thì lấy ARR cao nhất rồi
   `T` nhỏ hơn; (iv) chênh lệch nằm trong CI, hoặc hoà, thì giữ mốc.
8. *Quy tắc chọn dấu hiệu bất thường* (`select_sign`): mặc định `alert` (chỉ service có cảnh báo CTAV mới tính
   là bất thường — không phụ thuộc số candidate của detector); `candidate` (thêm service có cửa sổ bị detector
   gắn cờ trong khoảng incident ± 60 s) chỉ thay khi ΔHit@1 ghép cặp có cận dưới CI95 > 0.
9. *Summarizer.* Service gốc trong báo cáo **không do LLM chọn**: lấy hạng 1 của mức 1. LLM chỉ viết loại lỗi, độ
   tin cậy, bằng chứng, đường lan truyền, việc nên làm. JSON valid rate = số báo cáo qua validation / số lần gọi LLM.
10. *Mức 2 (LLM lập luận trên toàn call chain)*: **không làm**, đã cắt theo `04` §9 ưu tiên 1 (QĐ-037). Hệ quả: luận
    văn không có so sánh 1-hop với full path; `01` §6.5 ghi "cả hai mức phải chạy được" không còn áp dụng.

**Agent tự quyết — chờ người dùng xác nhận (V40..V43, báo cáo M9 §3).**
- *V40 — định nghĩa "cascade".* Tài liệu không định nghĩa. Chọn: lần tiêm lỗi mà cảnh báo của nó chạm **≥ 2
  service** (`labels.cascade_min_services: 2`). Đã bỏ: "≥ 2 cảnh báo" (không phải lan truyền, chỉ là lỗi kéo dài).
- *V41 — nhãn `ambiguous` giữ nguyên văn `02` §4.3*, kể cả khi hai lần tiêm lỗi liền nhau có cùng service gốc.
- *V42 — chỗ đặt code ghi PostgreSQL:* `services/rca_agent/store.py` (vùng file của P2), không phải `packages/storage/`.
- *V43 — sửa ngoài vùng file P2*, đều là thêm: `packages/schemas/models.py` (thêm `DiagnosticReport`,
  `EvidenceItem`, `SuggestedAction` đúng `03` §2), `tests/test_harness.py` (thêm loại config `rca` vào test duyệt
  mọi config), `eval/__main__.py` (thêm lệnh con `rca`, 39 dòng thêm, 0 dòng đổi).

---

## QĐ-041 — M9-A: kết quả RCA trên `val`, chốt `eval/configs/rca_final.yaml` (2026-11-16)

**Chạy.** `rca_select_val_v1` (quét, 0 LLM) → `rca_mock_val_v1` (summarizer backend `mock`, có ghi PostgreSQL —
chỉ để kiểm đường chạy, không phải kết quả) → `rca_final_val_v1` (Gemini thật). Thứ tự commit: `e455004` (code +
quy tắc chọn) → chạy quét → `77786ec` (**commit riêng chỉ chứa `rca_final.yaml`**) → commit kết quả và tài liệu.

**Đầu vào trên `val`.** 80 cảnh báo ở 8 service; 36 cảnh báo giao thời gian với một lần tiêm lỗi (29 trong đó nằm
đúng pod bị tiêm = 29 TP mức cửa sổ của M6; 7 nằm ở pod / service khác trong lúc có lỗi), 44 nằm ngoài mọi lần tiêm
lỗi. `val` có 30 lần tiêm lỗi (9 `network_delay`, 7 `cpu_contention`, 6 `exception`, 5 `return`, 3 `cpu_consumed`);
**18 / 30 lần không có cảnh báo CTAV nào** (cả 5 `return`, 4 / 6 `exception`, 6 / 9 `network_delay`, 2 / 7
`cpu_contention`, 1 / 3 `cpu_consumed`).

**Bảng QĐ-041-1. Quét `T_group` trên `val` (`rca_select_val_v1`; CI95 bootstrap theo 13 cụm thời gian của 600 s).**

| `T_group` | Incident | `labelled` | `ambiguous` | `no_fault` | Nhiều service | ARR `all` [CI95] | ARR `fault` [CI95] | ARR `network_delay` [CI95] | Hit@1 mức 1 | Hit@1 baseline |
|---:|---:|---:|---:|---:|---:|---|---|---|---|---|
| **180 s** | 26 | 11 | 1 | 14 | 1 | 0,675 [0,543; 0,728] | 0,667 [0,545; 0,733] | 0,250 [0,000; 0,500] | 7 / 11 = 0,636 | 7 / 11 = 0,636 |
| 300 s | 19 | 9 | 2 | 8 | 1 | 0,763 [0,585; 0,835] | 0,694 [0,550; 0,788] | 0,250 [0,000; 0,500] | 5 / 9 = 0,556 | 5 / 9 = 0,556 |
| 600 s | 17 | 9 | 2 | 6 | 1 | 0,788 [0,590; 0,865] | 0,694 [0,550; 0,788] | 0,250 [0,000; 0,500] | 5 / 9 = 0,556 | 5 / 9 = 0,556 |

- *Chọn `T_group` = 180 s* theo quy tắc (i)–(ii): 180 s có 1 incident `ambiguous`, 300 s và 600 s có 2 (ở 300 s
  hai lần tiêm lỗi `2022-08-22#018` và `#019` trên `recommendationservice`, cách nhau 240 s, bị gộp làm một).
  300 s − 180 s trên tập `fault`: ΔARR +0,028 [0,000; +0,067] — cận dưới không > 0, và 300 s đã bị loại ở bước (i).
  **Đây là khác biệt 1 incident**; quy tắc viết trước nên giữ nguyên kết quả, không diễn giải thêm.
- *Chọn dấu hiệu `alert`:* `candidate` − `alert` ở 180 s: ΔHit@1 +0,091 [0,000; +0,273] (8 / 11 so với 7 / 11) —
  cận dưới không > 0 ⇒ giữ mặc định.

**Bảng QĐ-041-2. Kết quả cấu hình chốt trên `val` (`rca_final_val_v1`: `T_group` 180 s, dấu hiệu `alert`; CI95
bootstrap 1.000 mẫu, seed 42; ARR lấy mẫu theo 22 cụm thời gian, Hit@k theo 11 incident `labelled`).**

| Chỉ số | Giá trị | CI95 | Ngưỡng | Đạt? |
|---|---|---|---|---|
| Incident / `labelled` / `ambiguous` / `no_fault` | 26 / 11 / 1 / 14 | | | |
| ARR mọi cảnh báo (80 → 26) | 0,675 | [0,600; 0,730] | | |
| ARR cảnh báo trong lỗi (36 → 12) | 0,667 | [0,565; 0,725] | | |
| ARR `cascade` (6 → 2; chỉ 1 lần tiêm lỗi) | 0,667 | [0,667; 0,667] (suy biến) | ≥ 0,30 (H5, trên `test`) | — |
| **ARR `network_delay` (4 → 3)** | **0,250** | [0,000; 0,500] | ≥ 0,30 (DoD M9) | **Không** |
| ARR `cpu_contention` (21 → 6) / `cpu_consumed` (8 → 2) / `exception` (3 → 1) | 0,714 / 0,750 / 0,667 | | | |
| **Hit@1 mức 1** | **7 / 11 = 0,636** | [0,364; 0,909] | ≥ 0,60 (H5, trên `test`) | — |
| **Hit@3 mức 1** | **7 / 11 = 0,636** | [0,364; 0,909] | ≥ 0,80 (H5, trên `test`) | — |
| Hit@1 / Hit@3 baseline | 7 / 11 = 0,636 / 0,636 | [0,364; 0,909] | | |
| **ΔHit@1 (mức 1 − baseline), ghép cặp** | **0,000** | [0,000; 0,000] (0 cặp lệch) | cận dưới > 0 (H5) | — |
| Hit@1 = Hit@3 trên mọi lần tiêm lỗi (30) | 6 / 30 = 0,200 | [0,067; 0,333] | | |
| **JSON valid rate** | **26 / 26 = 1,000** | [1,000; 1,000] | ≥ 0,95 (DoD M9) | **Có** |

**Nguyên nhân từ dữ liệu.**
- *ARR `network_delay` 0,25 < 0,30:* chỉ 3 / 9 lần tiêm `network_delay` có cảnh báo CTAV, với 1, 2 và 1 cảnh báo.
  Mỗi lần tiêm lỗi thành đúng một incident, tức grouping đã gom hết mức có thể; trần của ARR trên 4 cảnh báo này
  (không gộp lỗi khác nhau) là 1 − 3 / 4 = 0,25 ở **mọi** `T_group`. Chỉ số bị chặn bởi recall của CTAV trên
  `network_delay`, không phải bởi `T_group`.
- *Mức 1 ≡ baseline:* 25 / 26 incident chỉ có một service, khi đó cả hai cách đều trả về chính service đó. Incident
  nhiều service duy nhất (`ts-gateway-service` + `ts-travel2-service`) là `ambiguous` nên không được chấm; ở đó mức
  1 xếp `ts-travel2-service` (đúng service gốc của cả hai lần tiêm lỗi) hạng 1, baseline xếp `ts-gateway-service`.
- *Hit@3 = Hit@1:* danh sách xếp hạng của incident một service chỉ có một phần tử.
- *4 incident trượt:* cả 3 incident `network_delay` (cảnh báo ở `recommendationservice`, lỗi ở
  `productcatalogservice` — callee trực tiếp; cảnh báo ở `ts-travel2-service`, lỗi ở `ts-contacts-service` và
  `ts-security-service` — cách 2 bước trên đồ thị vô hướng, không có đường gọi có hướng) và 1 incident
  `cpu_contention` (cảnh báo sớm ở `ts-travel2-service`, lỗi ở `ts-travel-service`; hai service không kề nhau nên
  cùng lần tiêm lỗi `2023-01-30#009` tách thành hai incident, incident sau trúng). Ca `productcatalogservice` là ca
  duy nhất dấu hiệu `candidate` gỡ được.
- *14 / 26 incident là `no_fault`* (44 cảnh báo sai của CTAV, dồn ở `ts-travel2-service` và `ts-auth-service` ngày
  2023-01-30): grouping giảm số việc SRE phải xem nhưng không lọc được cảnh báo sai.

**Summarizer (`rca-summary-v1`, `gemini-2.5-flash`, temperature 0).** 26 lần gọi, 26 báo cáo qua validation, 0 bị
loại, 0 `suspicious`, 0 báo cáo trích id bằng chứng bịa; mỗi báo cáo trích 3–4 bằng chứng, 2–3 việc nên làm; độ trễ
trung vị 2,64 s / incident. **Hạn chế đã thấy (mô tả, ngoài DoD):** loại lỗi LLM ghi là `cpu_contention` ở 22 / 26
báo cáo và `network_delay` ở 4, không lần nào `unknown`, kể cả 14 incident `no_fault`; trên 11 incident `labelled`
khớp nhãn 7 (6 `cpu_contention`, 1 `network_delay`), 2 `cpu_consumed` bị ghi `cpu_contention` (từ vựng `03` §2 không
có `cpu_consumed`), 2 `network_delay` bị ghi `cpu_contention`. JSON valid rate chỉ đo cú pháp và quy tắc `03` §2.1,
không đo độ đúng của nội dung — việc đó thuộc M11.

**PostgreSQL** (`services/rca_agent/store.py`, một transaction): `run_registry` 1 dòng, `incidents` 26,
`diagnostic_reports` 26, `diagnostic_rejected` 0 cho `rca_final_val_v1` (và 26 / 26 / 0 cho `rca_mock_val_v1`).

**Chi phí API.** 26 lần gọi mới, 66.080 token vào / 9.528 token ra = **0,0436 USD theo token** (ước trước khi chạy:
tối đa 0,080 USD; ngân sách M9 1 USD, ngưỡng dừng 2 USD). Cache `data/llm_cache/gemini.jsonl`: 40.251 → 40.277 dòng.

**Chốt.** `eval/configs/rca_final.yaml` (commit `77786ec`): `T_group` 180 s; mức 1 với dấu hiệu `alert`, đệm 60 s;
`cascade_min_services` 2; summarizer `gemini-2.5-flash`, `max_output_tokens` 1024, `max_evidence` 12, prompt
`rca-summary-v1` (dấu vân tay `8c1d50e6ba757ee6`), `require_evidence`; 1.000 mẫu bootstrap, seed 42. Dấu vân tay
phương pháp do harness in ra: **`b0c54fa68ef65535`** — bản `test` của M9-B phải in đúng giá trị này. Từ đây không
đổi tham số RCA.

**Điều cần biết trước M9-B (không sửa được, chỉ để đọc kết quả cho đúng).** Trên `val`: Hit@1 0,636 có CI rộng
(n = 11); Hit@3 0,636 < 0,80; ΔHit@1 bằng đúng 0 vì gần như mọi incident chỉ có một service. Nếu incident trên
`test` cũng chủ yếu một service thì vế "cận dưới CI ΔHit@1 > 0" và vế Hit@3 của H5 sẽ không đạt; kết quả đó phải
báo đúng như nó là.

Lệnh tái lập (cần `docker compose --profile dev up -d`; `run_id` đã có thì đổi `run_id`):

```bash
py -m eval rca --config eval/configs/rca_select_val.yaml   # 0 LLM
py -m eval rca --config eval/configs/rca_mock_val.yaml     # summarizer mock + PostgreSQL
py -m eval rca --config eval/configs/rca_final.yaml        # 100% cache sau lần chạy đầu
py -m pytest tests/test_rca_propagation.py tests/test_rca_summarizer.py tests/test_rca_harness.py tests/test_grouping.py -q
```

---

## QĐ-042 — M9-B: H5 trên `test` không được chấp nhận; H5 tính qua harness ở M9 thay vì ở M10 (2026-11-17)

**Người dùng chốt (2026-11-17).** Sau khi xem kết quả M9-A, người dùng cho chạy tiếp M9-B dù DoD "ARR ≥ 30% trên
`network_delay`" không đạt trên `val` (V44). V40 (cascade = lần tiêm lỗi có cảnh báo ở ≥ 2 service) chưa được trả lời
riêng; định nghĩa đó đã nằm trong `rca_final.yaml` (`77786ec`) từ trước khi chạm `test` và được giữ nguyên.

**Lệch `04` M10 (theo QĐ-037).** Kết quả chính thức của H5 được tính **ở M9-B qua harness** `py -m eval rca`, không
phải bằng lần chạy end-to-end của M10. M10 phải **tái lập đúng tập incident này** (38 incident của `rca_final_test_v1`,
`incident_id` là hàm băm của `run_id` + danh sách cảnh báo nên so khớp theo danh sách `alert_ids`) và chỉ đo thêm độ trễ.

**Chạy (mỗi config đúng một lần, không có biến thể nào khác trên `test`).** Commit `7ebe57a` chứa hai config trước khi
chạy: `rca_final_test.yaml` và `rca_sens_test.yaml`, đều là `rca_final.yaml` chỉ đổi `split`, `h5_test`, `input`, `run_id`.
Cả hai lần chạy in dấu vân tay phương pháp **`b0c54fa68ef65535`**, trùng bản `val`. `rca_final.yaml` không bị sửa.

**Bảng QĐ-042-1. H5 trên `test` — con số đăng ký (`rca_final_test_v1`: 78 cảnh báo của `ctav_final_test_v1`; CI95
bootstrap 1.000 mẫu, seed 42; Hit@k theo 17 incident có nhãn, ARR theo 37 cụm thời gian).**

| Vế của H5 (bản đăng ký `be2b985`) | Số đo trên `test` | CI95 | Đạt? |
|---|---|---|---|
| Hit@1 ≥ 0,60 | 8 / 17 = **0,471** | [0,235; 0,706] | **Không** |
| Hit@3 ≥ 0,80 | 8 / 17 = **0,471** | [0,235; 0,706] | **Không** |
| Cận dưới CI ΔHit@1 (RCA − baseline) > 0 | ΔHit@1 = **0,000** (baseline cũng 8 / 17; 0 cặp lệch) | [0,000; 0,000] | **Không** |
| Alert Reduction ≥ 30% trên incident cascade | **Không tính được**: 0 / 50 lần tiêm lỗi có cảnh báo ở ≥ 2 service (0 incident nhiều service) | — | **Không** (không có đối tượng để đo) |

**Kết luận: H5 không được chấp nhận trên `test`** — không vế nào đạt.

**Bảng QĐ-042-2. `val` cạnh `test`, và dòng độ nhạy (ngoài bản đăng ký).**

| | `val` (`rca_final_val_v1`) | **`test` — đăng ký** (`rca_final_test_v1`) | `test` — **độ nhạy, ngoài bản đăng ký** (`rca_sens_test_c3rolling_v1`) |
|---|---|---|---|
| Cảnh báo đầu vào / số service có cảnh báo | 80 / 8 | 78 / 5 | 438 / 22 |
| Cảnh báo giao thời gian với một lần tiêm lỗi | 36 | 45 | 203 |
| Lần tiêm lỗi: tổng / có incident có nhãn / chỉ trong incident `ambiguous` / không có cảnh báo | 30 / 10 / 2 / 18 | 50 / 17 / 4 / **29** | 50 / 34 / 15 / 1 |
| Incident: tổng / có nhãn / `ambiguous` / không ứng với lỗi | 26 / 11 / 1 / 14 | 38 / 17 / 3 / 18 | 114 / 48 / 14 / 52 |
| Incident nhiều service | 1 | 0 | 39 |
| Cảnh báo mỗi incident: trung vị / lớn nhất; số incident 1 cảnh báo | 3 / 6; 7 | 1 / 9; 21 | 2 / 31; 46 |
| Hit@1 mức 1 | 7 / 11 = 0,636 [0,364; 0,909] | 8 / 17 = 0,471 [0,235; 0,706] | 10 / 48 = 0,208 [0,104; 0,333] |
| Hit@3 mức 1 | 0,636 [0,364; 0,909] | 0,471 [0,235; 0,706] | 15 / 48 = 0,313 [0,188; 0,458] |
| Hit@1 / Hit@3 baseline | 0,636 / 0,636 | 0,471 / 0,471 | 11 / 48 = 0,229 [0,125; 0,354] / 0,313 |
| ΔHit@1 ghép cặp | 0,000 [0,000; 0,000] | 0,000 [0,000; 0,000] | −0,021 [−0,063; 0,000] |
| Hit@1 trên mọi lần tiêm lỗi | 6 / 30 = 0,200 [0,067; 0,333] | 8 / 50 = 0,160 [0,060; 0,280] | 10 / 50 = 0,200 [0,100; 0,320] |
| Hit@3 trên mọi lần tiêm lỗi | 0,200 | 0,160 | 14 / 50 = 0,280 [0,160; 0,400] |
| ARR mọi cảnh báo | 0,675 [0,600; 0,730] | 0,513 [0,362; 0,626] | 0,740 [0,654; 0,796] |
| ARR cảnh báo trong lỗi | 0,667 [0,565; 0,725] | 0,556 [0,382; 0,674] | 0,695 [0,587; 0,762] |
| ARR cascade (số lần tiêm lỗi cascade) | 0,667 (1) | không tính được (0) | 0,704 [0,591; 0,777] (41) |
| ARR `network_delay` | 0,250 [0,000; 0,500] | 0,545 [0,273; 0,703] | 0,720 [0,422; 0,835] |
| JSON valid rate | 26 / 26 | 38 / 38 | 114 / 114 |
| Lần gọi LLM mới / USD theo token | 26 / 0,0436 | 38 / 0,0495 | 114 / 0,1841 |

**Nguyên nhân từ dữ liệu (tập đăng ký).**
- *Không có incident nhiều service.* 78 cảnh báo chỉ nằm ở 5 service (CTAV đóng băng chỉ phát cảnh báo ở service có
  ngưỡng `dev`, Phát hiện 11). Cả 38 incident đều một service ⇒ mức 1 và baseline cho cùng một câu trả lời ở mọi
  incident (ΔHit@1 = 0, Hit@3 = Hit@1) và không lần tiêm lỗi nào là cascade.
- *9 / 17 incident có nhãn trượt, tất cả cùng một dạng:* cảnh báo chỉ nổ ở service phía gọi, service gốc không có
  cảnh báo nào. `frontend` thay cho `checkoutservice` (2), `currencyservice` (2), `paymentservice` (1);
  `ts-travel-service` thay cho `ts-basic-service` (2), `ts-route-service` (1), `ts-security-service` (1). 8 incident
  trúng đều là lỗi tiêm ngay tại service có cảnh báo.
- *29 / 50 lần tiêm lỗi không có cảnh báo CTAV nào* (8 / 9 `return`, 4 / 5 `cpu_consumed`, 7 / 10 `exception`, 5 / 11
  `cpu_contention`, 5 / 15 `network_delay`), thêm 4 lần chỉ nằm trong incident `ambiguous` ⇒ Hit@1 trên mọi lần tiêm
  lỗi chỉ 0,160.
- *So với `val`:* số cảnh báo gần bằng nhau (78 so với 80) nhưng `test` có nhiều incident hơn (38 so với 26) và incident
  nhỏ hơn (trung vị 1 cảnh báo so với 3; 21 incident chỉ có 1 cảnh báo) ⇒ ARR chung thấp hơn (0,513 so với 0,675). Đây
  là mô tả; không tham số nào được chọn lại.

**Dòng độ nhạy đọc thế nào (không dùng cho kết luận H5).** Với 438 cảnh báo của `c3_rolling_baseline` ở 22 service,
gần như mọi lần tiêm lỗi có cảnh báo (49 / 50) và 39 incident có nhiều service, nhưng định vị **không** tốt hơn:
Hit@1 0,208, thấp hơn baseline 0,021 (1 cặp lệch, baseline đúng). Trong 48 incident có nhãn, service gốc thật chỉ nằm
trong số service có cảnh báo ở 15 incident — đúng bằng số trúng Hit@3 — nên trần của mọi cách xếp hạng trên tập
service có cảnh báo là 0,313. Trên 16 incident có nhãn nhiều service: mức 1 trúng 3, baseline trúng 4. Dòng này cho
thấy H5 không đạt **không** chỉ do tập cảnh báo đăng ký quá hẹp: khi có nhiều cảnh báo hơn, cảnh báo vẫn ít khi rơi
vào service gốc, và bước lan truyền một bước không bù được. ARR cascade ở đây là 0,704 (41 lần tiêm lỗi cascade).

**Summarizer trên `test`.** 38 / 38 và 114 / 114 báo cáo qua validation, 0 bị loại, 0 `suspicious`. Số báo cáo LLM có
trích id bằng chứng không có trong ngữ cảnh (id bị bỏ, báo cáo vẫn còn bằng chứng hợp lệ): 1 và 4. Loại lỗi LLM ghi:
35 `cpu_contention`, 2 `network_delay`, 1 `unknown` (tập đăng ký); 96 / 14 / 3 và 1 `exception` (độ nhạy) — vẫn không
phân biệt được như trên `val`.

**PostgreSQL.** `rca_final_test_v1`: 38 `incidents`, 38 `diagnostic_reports`, 0 `diagnostic_rejected`;
`rca_sens_test_c3rolling_v1`: 114 / 114 / 0.

**Chi phí API M9 (toàn mốc).** 178 lần gọi mới = **0,2772 USD theo token** (`val` 0,0436 + `test` đăng ký 0,0495:
74.151 token vào / 10.887 ra + độ nhạy 0,1841: 290.535 / 38.789); ngân sách 1 USD, ngưỡng dừng 2 USD. Cache
`data/llm_cache/gemini.jsonl`: 40.277 → 40.429 dòng.

Lệnh tái lập (đã chạy; chạy lại phải đổi `run_id`, summarizer sẽ đọc 100% từ cache):

```bash
py -m eval rca --config eval/configs/rca_final_test.yaml
py -m eval rca --config eval/configs/rca_sens_test.yaml
```

---

## QĐ-043 — Người dùng đã xem kết quả M9; đóng M9, mở M10 (2026-11-17)

**Người dùng chốt (2026-11-17, sau khi nhận kết quả M9-B và bảng kiểm định H5).**
- **V46 → đóng M9** với kết luận **"QUA — H5 không được chấp nhận"**, theo tiền lệ M8 (H2 không đạt vẫn đóng mốc: DoD là
  *có bảng kiểm định, báo đúng kết quả*). Ghi nhận rõ hai chỗ không đạt: DoD "ARR ≥ 30% trên `network_delay`" trên `val`
  (0,250; V44 đã cho đi tiếp) và cả bốn vế của H5 trên `test` (QĐ-042).
- **V45 còn mở** (cách trình bày H5 không đạt trong luận văn; khuyến nghị (b) ở báo cáo M9 §3): không chặn M10, cần trước
  khi viết chương thảo luận / kết luận.
- V40–V43 (agent tự quyết ở M9-A) không bị phản đối và đã thành một phần của kết quả `test`; coi như giữ nguyên.

**Đóng M9.** Ba điều kiện của `04` §2: bảng kiểm định H5 đã có và kết luận viết ra; báo cáo `docs/milestones/M9-rca.md`
đủ 4 phần; người dùng đã xem và cho mở mốc sau. Commit M9: `e455004`, `77786ec`, `2b215cf`, `7ebe57a`, `27164e7`.
Chi phí API cả mốc: 178 lần gọi, 0,2772 USD theo token.

**Mở M10 (Platform end-to-end + dashboard dữ liệu thật)**, prompt P4 ở `docs/prompts/M8-M12-prompts.md`. Ràng buộc từ M9:
`pipeline.py` chạy trên `test` phải tái lập đúng 38 incident và thứ hạng service gốc của `rca_final_test_v1` (QĐ-042) —
lệch là bug pipeline, sửa pipeline, không sửa số đã báo cáo; summarizer đọc 100% từ cache. `ExperimentComparison` là bảng
tĩnh (QĐ-037). **Đánh số:** M9 đã dùng V45, V46 (ngoài dải V40..V44 của mình) ⇒ M10 dùng **V47..V49** và QĐ-045..049
(QĐ-044 bỏ trống).

---

## QĐ-045 — M10-A: `pipeline.py` end-to-end, nạp ClickHouse / PostgreSQL và parity 26/26, 38/38 (2026-11-17)

**Quyết định người dùng chốt đầu phiên M10 (2026-11-17):**
- **V48 → (a) kèm (b) dự phòng:** bước 4 kịch bản demo dùng lần tiêm cascade duy nhất của `val` (`rca_final_val_v1` / `pipeline_val_v1`, ARR 0,667), kèm một incident nhiều service từ `rca_sens_test_c3rolling_v1` làm dự phòng; ghi rõ nguồn trên màn hình, slide và Ch6, không trình bày như kết quả H5.
- **V47 → (a):** giữ `services/rca_agent/store.py` ở `services/rca_agent/`; phần đọc cho API tách riêng trong `services/api/`; cập nhật `packages/storage/README.md`.
- **V49 → (a):** bật service `web` trong `docker-compose.yml` (profile `dev`) để một lệnh `docker compose --profile dev up -d` dựng đủ `api` và `web`.
- **V45 → (b):** trình bày H5 không đạt đúng bảng kiểm định, kèm dòng độ nhạy và phân tích nguyên nhân, và nêu rõ ở chương thảo luận rằng nhánh B chỉ đạt phần gom cảnh báo và sinh báo cáo đúng lược đồ.

**Thực hiện M10-A (`services/rca_agent/pipeline.py`, `tests/test_pipeline.py`):**
- Điều phối `load_alerts` (đọc mọi candidate từ `judged.jsonl` của `ctav_final_{val,test}_v1` + bằng chứng từ `evidence_run` `h0_{val,test}_c1_k0_v1`) → `grouping` (`T_group = 180 s`) → `propagation` mức 1 (`sign = alert`) → `summarizer` (`CacheOnlyGeminiSummaryBackend`, chỉ đọc `data/llm_cache/gemini.jsonl`, cache miss ném `RuntimeError`) → kiểm parity trước khi ghi DB → ClickHouse (`fact_alert_evaluation`, `fact_retrieval_trace`) + PostgreSQL (`run_registry`, `incidents`, `diagnostic_reports`, `diagnostic_rejected`) → `eval/results/pipeline_{val,test}_v1/` + `runtime.json`.
- **Kỹ thuật giữ cache hit 100% không trùng khoá chính PostgreSQL:** `grouping._incident_id` băm `(run_id, alert_ids)` và `compose_prompt` đưa `incident_id` vào chuỗi prompt; trong khi PostgreSQL dùng `incident_id` làm khoá chính toàn bảng `incidents`. Pipeline giữ `incident_id` theo `pipeline_{val,test}_v1` khi lưu DB, còn khi tạo prompt gửi `CacheOnlyGeminiSummaryBackend` thì tạm truyền `incident_id` của run M9 gốc (`rca_final_{val,test}_v1`) rồi ánh xạ lại `incident_id` / `run_id` vào `DiagnosticReport` — cho 100% cache hit mà không gọi API và không sửa bảng M9.
- `fact_retrieval_trace`: lưu thêm `content` vào `debug_json` để M10-B API đọc trực tiếp từ ClickHouse mà không đổi DDL.
- Kiểm phương pháp: cả hai lượt đều in `method fingerprint b0c54fa68ef65535` và khớp `main` + `reduction` với `rca.json` của M9.

**Kết quả thực chạy (0 lần gọi API, 0,0000 USD, cache hit summarizer 100%):**

| Chỉ số | `pipeline_val_v1` (`val`) | `pipeline_test_v1` (`test`) |
|---|---|---|
| Nguồn CTAV / bằng chứng | `ctav_final_val_v1` / `h0_val_c1_k0_v1` | `ctav_final_test_v1` / `h0_test_c1_k0_v1` |
| Run M9 đối chiếu parity | `rca_final_val_v1` | `rca_final_test_v1` |
| Candidate nạp ClickHouse (`fact_alert_evaluation`) | 5.677 (80 `TRUE_ALERT`) | 13.699 (78 `TRUE_ALERT`) |
| Dòng bằng chứng (`fact_retrieval_trace`) | 7.716 | 19.794 |
| Incident / Report PostgreSQL | 26 / 26 (0 rejected) | 38 / 38 (0 rejected) |
| Parity (`alert_ids` / `level1` & `baseline` / hash báo cáo JSON) | **26 / 26** (khớp 100%) | **38 / 38** (khớp 100%) |
| `load_alerts_ms` | 605,644 ms | 1.238,991 ms |
| `clickhouse_write_ms` | 2.561,603 ms | 1.339,031 ms |
| `grouping_ms` / `propagation_ms` | 3,166 / 1,355 ms | 3,588 / 2,080 ms |
| `summarizer_ms` (cache-only) | 374,643 ms | 465,857 ms |
| `postgres_write_ms` | 340,412 ms | 185,270 ms |
| **Tổng E2E (`e2e_wall_ms`, replay từ cache)** | **5.031,030 ms** | **4.313,077 ms** |
| Token CTAV trong cache (prompt / completion) | 5.173.670 / 691.941 | 12.736.820 / 1.734.808 |
| Token Summarizer trong cache (prompt / completion) | 66.080 / 9.528 | 74.151 / 10.887 |

*Lưu ý:* độ trễ trên là độ trễ **replay từ cache / đĩa**, không phải độ trễ gọi API LLM trực tiếp (tất cả `llm_latency_ms` từng candidate CTAV vẫn lưu nguyên trong `fact_alert_evaluation`).

```bash
docker compose --profile dev up -d
py -m services.rca_agent.pipeline --config eval/configs/rca_final.yaml
py -m services.rca_agent.pipeline --config eval/configs/rca_final_test.yaml
```

---

## QĐ-046 — M10-B: API FastAPI chỉ đọc (7 endpoint), hợp đồng `types.ts` và Docker `api` (2026-11-17)

**Thực hiện M10-B (`services/api/{main,readers,schemas}.py`, `infra/Dockerfile.api`, `docker-compose.yml`, `tests/test_api.py`):**
- **7 endpoint chỉ đọc, không auth** khớp `services/web/src/api/client.ts` (đăng ký ở cả `/` và `/api`):
  - `GET /health`
  - `GET /runs` (đọc `run_registry` PostgreSQL, sắp xếp ưu tiên `pipeline_*` lên đầu để UI mặc định chọn run có đủ ClickHouse + PostgreSQL)
  - `GET /runs/{run_id}/metrics` (đọc `eval/results/<run_id>/{rca,ctav,metrics}.json` + `runtime.json`)
  - `GET /alerts?run_id=&verdict=&limit=&offset=` (đọc `fact_alert_evaluation` ClickHouse; trả 404 nếu `run_id` chưa tồn tại, `200 []` nếu run rỗng)
  - `GET /alerts/{alert_id}` (đọc `fact_alert_evaluation` + `fact_retrieval_trace` ClickHouse, `reasoning` + `evidence_event_ids` từ `judged.jsonl`, chuỗi `metric_series` từ `per_window.csv` kèm fallback `NezhaReplaySource`)
  - `GET /incidents?run_id=` (đọc `incidents` + `diagnostic_reports` PostgreSQL; `graph_edges_used` chuẩn hoá thành số nguyên khớp `types.ts`)
  - `GET /incidents/{incident_id}` (đọc `incidents` + `diagnostic_reports` + `diagnostic_rejected` PostgreSQL, alerts từ ClickHouse, dựng `nodes` + `edges` từ `data/graph/service_graph.json`, `error_rate = 0.0`)
- **Cập nhật hợp đồng (`services/web/src/api/types.ts`, `services/web/src/mock/fixtures.ts`):** chỉ thêm 6 trường policy CTAV vào `Alert`: `raw_verdict`, `routing_tier`, `evidence_origin`, `threshold_applied`, `downgraded_by_gating`, `downgraded_by_anchoring`.
- **Đo thời gian thực tế `GET /alerts?run_id=pipeline_test_v1` (13.699 dòng):** `0,561 s` (`<= 1,0 s`) ⇒ giữ mặc định `limit = None` (trả toàn bộ 13.699 dòng), vẫn hỗ trợ `limit` / `offset` tuỳ chọn.
- **Docker:** `infra/Dockerfile.api` (`python:3.12-slim`), bật service `api` trong `docker-compose.yml` profile `dev` / `full`, `docker compose --profile dev up -d --build api` dựng thành công container `internship1-api-1` ở trạng thái `healthy`; kiểm tra cả 7 endpoint qua HTTP `http://127.0.0.1:8000` trả `200 OK` trên dữ liệu thật.
- **Kiểm thử hợp đồng (`tests/test_api.py`):** đọc trực tiếp `services/web/src/api/types.ts` và xác nhận mọi khoá JSON trả về của API thực tế trên `pipeline_val_v1` và `pipeline_test_v1` phủ đủ tập khoá của từng interface TypeScript (`Run`, `RunMetrics`, `MetricWithCI`, `Alert`, `WindowLabel`, `AlertDetail`, `ContextEvent`, `Incident`, `IncidentDetail`, `GraphNode`, `GraphEdge`, `DiagnosticReport`, `EvidenceItem`, `SuggestedAction`), cùng các ca `404` và ca run rỗng (`200 []`).

---

## QĐ-047 — M10-C: 4 màn hình nối API thật, bảng tĩnh ExperimentComparison và Docker web (2026-11-17)

**Thực hiện M10-C (`scripts/m10_experiment_table.py`, `services/web/`, `infra/Dockerfile.web`, `docker-compose.yml`, `tests/test_experiment_table.py`):**
- **Bảng thực nghiệm tĩnh (`scripts/m10_experiment_table.py`):** trích trực tiếp từ 13 file JSON trong `eval/results/` (`h0_test_compare_{bm25ref,c1ref}_v1`, `m8_test_side_val_compare_{bm25ref,c1ref}_v1`, `ctav_final_{test,val}_v1`, `m8_rescue_test_v1`, `m7_rescue_val_v1`, `m8_test_tables_v1`, `h1_val_analysis_v2`, `rca_final_{val,test}_v1`, `rca_sens_test_c3rolling_v1`) ra `eval/results/m10_experiment_table_v1/experiment_table.json` và `services/web/src/data/experiment_table.json` (`52.004` byte), kiểm parity tự động với `eval/results/m8_test_tables_v1/tables.md` và `docs/drafts/ch5-ket-qua-test.md` (0 số tự chế).
- **Nối 4 màn hình sang API thật (`VITE_DATA_SOURCE=http` mặc định trong `client.ts`; `__USE_MOCK__` chỉ dùng cho SSR `smoke.tsx`):**
  - `App.tsx` + `runContext.ts`: giữ thanh điều hướng và hộp chọn run theo đúng `split`/`seed` động, cho phép `/compare` xem được cả khi API mất kết nối.
  - `Timeline.tsx`: bổ sung guard `runsLoading`/`runsError`/empty, hiện `incidentsQ.error`, cột `CTAV (tầng · nguồn)` + lý do hạ chính sách (`C3 neo`, `C2 gate`, `thiếu chứng cứ`), ô thống kê `Hạ bởi CTAV (C3)`, phân trang phía client `200` dòng/trang cho run `test` `13.699` alert, và xử lý `ground_truth_service === null` thành `— không nhãn`.
  - `AlertDetail.tsx`: thêm thẻ `Chính sách quyết định CTAV & Nguồn gốc bằng chứng` (`raw_verdict → verdict`, `routing_tier`, `evidence_origin`, `threshold_applied`, C3 anchoring, C2 gating, luật thiếu bằng chứng), hiển thị inline `origin`, `d_G`, `Δt`, `duration_ms` trên từng sự kiện RAG và `<Empty>` khi 0 sự kiện.
  - `IncidentDetail.tsx`: xử lý sạch `ground_truth_service === null` (`Không có nhãn Nezha (ngoài lỗi / mơ hồ)`) và `<Empty>` cho đồ thị / danh sách alert rỗng.
  - `ExperimentComparison.tsx`: bỏ gọi `/runs/{id}/metrics` và số mock cũ, đọc hoàn toàn bảng tĩnh `src/data/experiment_table.json` (có nút chuyển `test` / `val`): bảng giả thuyết `H0–H5` (báo trung thực H5 không đạt nhánh A + đạt nhánh B kèm dòng độ nhạy `C3-trượt` theo V45/QĐ-045), biểu đồ cột 5 phương pháp + râu CI95, bảng ghép cặp `H0/H2`, bảng `H3 + C5 Rescue`, đường cong ngân sách `H4` (`120..Đủ`), và bảng `H5 RCA` (`val`, `test`, `C3-trượt`).
- **Docker `web` (`infra/Dockerfile.web`, `docker-compose.yml`, `vite.config.ts`):** cấu hình proxy `/api` cho cả `server` và `preview` tới `http://api:8000`; build image `internship1-web` (`node:22-alpine`) và khởi chạy trong profile `dev`/`full` cổng `5173`.
- **Kiểm chứng thực tế:** cả 4 container (`web`, `api`, `clickhouse`, `postgres`) đạt trạng thái `healthy`; probe live qua Vite preview proxy `http://127.0.0.1:5173/` (`200 OK`), `/api/health` (`{"status":"ok"}`), `/api/runs` (`6` run DB thật), `/api/alerts/{id}` (`6` context events, `TRUE_ALERT -> UNCERTAIN`), `/api/incidents/{id}` (`inc-e0cd6ff1d9e44f38`, `3` node/edge, `cartservice`).
- **Kiểm tra sau sửa code:** `npm.cmd --prefix services/web run check` (exit `0`, toàn bộ SSR smoke test `ok`), `npm.cmd --prefix services/web run build` (`1,81 s`), `py -m mypy packages services` (`Success: no issues found in 43 source files`), `py -m ruff check services scripts/m10_experiment_table.py tests` (`All checks passed!`), `py -m pytest tests/ -q` (`248 passed in 22.92s`, `0` skipped, đã thêm `tests/test_experiment_table.py`).

### QĐ-047 — bổ sung (M10-C.1, 2026-11-17)

Nội dung QĐ-047 gốc không sửa. Sau review M10-C (`55228a7`), thực hiện M10-C.1 (`docs/prompts/M10-handoff.md` §7) sửa **F1–F10** (`F11` không làm vì `baseline_ms` không có sẵn trong `retrieval.jsonl` `debug`) và chốt **V48 mở lại → (b') kèm (a')** cho M10-D:
- **F1 & F2 (`scripts/m10_experiment_table.py`, `services/web/src/screens/ExperimentComparison.tsx`):**
  - Dòng H5 sửa đúng 4 vế Bảng 5.26 (`Hit@1 ≥ 0,60`, `Hit@3 ≥ 0,80`, `Cận dưới CI95 của ΔHit@1 (RCA − baseline) > 0`, `Alert Reduction ≥ 30% trên sự cố cascade`), mọi `met = false`, nhãn `"Không được chấp nhận (0 / 4 vế)"`; ARR chung `0,513` để trong `summary` (ghi rõ tham chiếu); ý V45 (b) (`JSON hợp lệ 38 / 38`) tách sang trường `note` riêng.
  - Dòng H1 sửa `status = "partial"`, nhãn `"Giữ một phần (val, M5 — QĐ-028); không chạy lại trên test"`, toàn bộ số dùng dấu phẩy thập phân.
  - Xuất bản bảng mới `eval/results/m10_experiment_table_v2/experiment_table.json` (`52.379` byte, không đè `_v1`) và `services/web/src/data/experiment_table.json`; mở rộng `tests/test_experiment_table.py`.
- **F3 (`services/web/src/lib/util.ts`, `AlertDetail.tsx`, `Timeline.tsx`):** hàm thuần `policySteps()` theo đúng thứ tự `services/judge/policy.py::decide`; thẻ C3 chỉ ghi `"đạt ngưỡng neo"` khi `verdict === "TRUE_ALERT"`, `"đã hạ verdict"` khi `downgraded_by_anchoring`, còn lại `"không áp dụng"` kèm bước đã dừng (`raw_verdict ≠ TRUE_ALERT` / luật bằng chứng / ngưỡng `θ` / C2 gating); kiểm 4 ca trong `services/web/scripts/smoke.tsx`.
- **F4 (`services/rca_agent/pipeline.py`, `tests/test_pipeline.py`, `AlertDetail.tsx`):** tách `_build_eval_row` đọc `int(bool(alert.cache_hit))` thật từ `judged.jsonl`; chạy `pipeline_val_v2` (parity **26 / 26** với `rca_final_val_v1`, `0` gọi API, E2E `5.764,165 ms`) và `pipeline_test_v2` (parity **38 / 38** với `rca_final_test_v1`, `0` gọi API, E2E `4.242,424 ms`, dấu vân tay `b0c54fa68ef65535`; `_v1` giữ nguyên trong DB). `AlertDetail` hiển thị `"judge M8: trúng cache"` / `"judge M8: gọi trực tiếp"` kèm `"replay từ judged.jsonl"`.
- **F5 (`services/api/readers.py`, `services/web/src/api/client.ts`, `Timeline.tsx`, `IncidentDetail.tsx`, `AlertDetail.tsx`):** truyền `?run_id=` qua `getAlert(alertId, runId)` và query string `AlertDetail`; thiếu `run_id` thì API chọn run `pipeline_%` mới nhất theo `run_registry.started_at`.
- **F6 (`services/api/schemas.py`, `readers.py`, `types.ts`, `fixtures.ts`, `App.tsx`, `Timeline.tsx`):** thêm `alert_count` vào `RunResponse` / `Run` bằng một truy vấn `GROUP BY run_id`; tách `<optgroup>` `"Có cảnh báo"` (`pipeline_*`) và `"Chỉ có incident (RCA M9)"` (`rca_*`); Timeline của run có `alert_count = 0` hiện hộp thông báo + nút mở tab `Sự cố`.
- **Mức thấp F7–F10:** thêm ngày `dd/MM` ở trục X và tooltip Timeline khi đổi ngày (`F7`); đổi `"Đúng cảnh báo"` → `"Xác nhận cảnh báo"` (`F8`); bổ sung kiểm có cấu trúc Bảng 5.18 / Bảng 5.26 vào `_verify_markdown_parity` (`F9`); tự tìm run CTAV nguồn từ `eval/results/*/{runtime,rca}.json` trong `_discover_ctav_runs` (`F10`).
- **Kiểm tra sau sửa:** `npm.cmd --prefix services/web run check` sạch (26/26 kiểm SSR + 4 ca `policySteps`); `py -m mypy packages services` (43 file sạch); `py -m ruff check services scripts/m10_experiment_table.py tests` sạch; `py -m pytest tests/ -q` **`249 passed in 28.75s`** (`0` skipped).
- **Kiểm live container & error state (`docker compose --profile dev up -d --build api web`):** cả 4 container `(healthy)`; probe live proxy `:5173/api/runs` trả `pipeline_test_v2` (`13.699` alert) ở đầu, `cand-20cb5635b4f1be92:hybrid_bm25_graph:r0?run_id=pipeline_test_v2` có `raw_verdict=FALSE_POSITIVE, cache_hit=False`, `cand-edb7ef9fff67043e:hybrid_bm25_graph:r0?run_id=pipeline_test_v2` có `downgraded_by_anchoring=True, cache_hit=False`. Khi `docker compose stop api`: `http://127.0.0.1:5173/compare` vẫn `200`, `http://127.0.0.1:5173/api/runs` trả `502 Bad Gateway` (kích hoạt `<ErrorBox>` trên UI), sau `docker compose start api` thì `/api/health` trả `{"status":"ok"}`. *(Chưa kiểm tương tác qua cửa sổ trình duyệt Chromium vì subagent `browser` đã bị người dùng huỷ ở bước mở `/timeline`.)*


---

## QĐ-048 — M10-D: Giao diện tiếng Anh, `pipeline_sens_test_v1` (V48 b'+a'), `DEMO_OFFLINE=1`, chọn ca demo `seed=42` và tự kiểm trình duyệt (2026-11-17)

**Quyết định người dùng chốt trước M10-D (2026-11-17):**
- **Chuyển toàn bộ giao diện dashboard (`services/web/`) sang 100% tiếng Anh** trước khi đóng gói và chụp ảnh M10-D, giữ nguyên `scripts/m10_experiment_table.py` và `services/web/src/data/experiment_table.json` trên đĩa để bảo toàn kiểm khớp với Chương 5 (`tests/test_experiment_table.py`).
- **V48 mở lại → (b') kèm (a'):** nạp lượt độ nhạy ngoài đăng ký `rca_sens_test_c3rolling_v1` thành `pipeline_sens_test_v1` phục vụ bước 4 demo cascade kèm băng cảnh báo nổi bật trên UI và giải trình trung thực cùng ca tách của `val` (`pipeline_val_v2`) trong Chương 6.

**Thực hiện M10-D:**
- **Chuyển ngữ UI tiếng Anh (`services/web/`):** cập nhật `index.html`, `src/theme/tokens.ts`, `src/components/ui.tsx`, `src/lib/util.ts`, `src/api/client.ts`, `src/App.tsx` (thêm dải cảnh báo độ nhạy khi `runId` chứa `"sens"` hoặc `"c3rolling"`), `Timeline.tsx`, `AlertDetail.tsx`, `IncidentDetail.tsx` (bổ sung băng cảnh báo cho `V48 (b')`), `ExperimentComparison.tsx` (dịch động nhãn, tóm tắt giả thuyết H0–H5 và dấu chấm thập phân ở tầng hiển thị từ `experiment_table.json`) và `scripts/smoke.tsx` (`26 / 26` kiểm tra SSR `ok`).
- **Mở rộng `services/rca_agent/pipeline.py`:**
  - Tách `_build_loaded_alerts` dùng chung cho `load_alerts` và `load_alerts_from_ctav_variant` (hỗ trợ cấu hình `input.ctav_config` + `input.variant` phát lại ngoại tuyến từ `eval.harness.ctav.Replay`).
  - Sửa `check_parity` sắp xếp `(start_ts, _incident_id(reference_dir.name, alert_ids))` khi so sánh ngang hàng hai `run_id` khác nhau lúc có sự cố trùng `start_ts`.
  - Hỗ trợ `DEMO_OFFLINE=1` xoá `GEMINI_API_KEY` và `GOOGLE_API_KEY` sau `load_dotenv`, ghi nhận `"offline_mode": true` vào `runtime.json`.
- **Nạp `pipeline_sens_test_v1` (`eval/results/rca_sens_test_c3rolling_v1/config.snapshot.yaml`):** dấu vân tay `b0c54fa68ef65535`, parity **114 / 114** (incidents, rankings, hash báo cáo JSON), `13.699` dòng `fact_alert_evaluation` (`438` `TRUE_ALERT`), `19.794` dòng `fact_retrieval_trace`, PostgreSQL `114 / 114 / 0` (`incidents / diagnostic_reports / rejected`), `0` gọi API, E2E `10.646,898 ms`, cache hit `100%` (`eval/results/pipeline_sens_test_v1/runtime.json`).
- **Chọn ca demo xác định theo quy tắc (`scripts/m10_pick_demo_cases.py`, `seed=42` → `eval/results/m10_demo_cases_v1/demo_cases.json`):**
  - Bước 2 (`c3_downgrade`, tập lọc `1.171` cửa sổ normal bị C3 hạ `TRUE_ALERT → UNCERTAIN` trên `test`): `cand-ad327c0b162f6198:hybrid_bm25_graph:r0` (`productcatalogservice`, `pipeline_test_v2`, điểm bất thường `0,9901`).
  - Bước 3 (`topo_rescue_network_delay`, tập lọc `2` ca `network_delay` bị `BM25` bỏ sót nhưng CTAV giữ `TRUE_ALERT` trên `test`): `cand-fa85e82f02f08574:hybrid_bm25_graph:r0` (`cartservice`, `pipeline_test_v2`; `BM25 = FALSE_POSITIVE`, `CTAV = TRUE_ALERT` nhờ span `CartService/GetCart`, kèm ghi chú trung thực `0` ca trên `val` theo Phát hiện 10).
  - Bước 4 (`incident_cascade`): ca chính V48 `(b')` (tập lọc `3` sự cố đa service có nhãn và Hit@1 đúng ở `pipeline_sens_test_v1`) là `inc-46289ea526eaa3f3` (`ts-basic-service → ts-preserve-service`, `cpu_contention`, `3` cảnh báo, `level1_hit1 = true`), kèm giới hạn V48 `(a')` từ `pipeline_val_v2` (tiêm `2023-01-30#009` tách thành `inc-436591bffc66bccb` và `inc-6f002204f405e84e`).
- **Tự kiểm trình duyệt thật (`docker compose --profile dev up -d --build api web`, Chromium `1440x900` tại `http://localhost:5173`):**
  - Đi trọn 5 bước kịch bản `08` §6, kiểm DOM/console/network và đối chiếu `[BROWSER_HOST_FACTS]` (`visited_origins: http://localhost:5173`, `blocked_origins: none`), `0` lỗi console, `0` request HTTP `>= 400`, `0` URL ngoài `localhost`, `0` từ UI tiếng Việt; chụp và lưu 5 ảnh vào `docs/drafts/figures/m10-{timeline,alert-c3-downgrade,alert-topo-rescue,incident-cascade,experiment-comparison}.png`.
- **Soạn nháp Chương 6 (`docs/drafts/ch6-demo-platform.md`):** đủ §6.1–6.5 theo `suon-bao-cao-gd2.md` và `style-guide-luan-van.md`, Bảng 6.1 số đo từ `runtime.json` (`pipeline_val_v2`, `pipeline_test_v2`, `pipeline_sens_test_v1`), 5 hình chụp, Bảng 6.2 kịch bản 5 phút và 3 khiếm khuyết demo mức thấp/thẩm mỹ còn lại.

**Kiểm tra sau sửa cuối:** `npm.cmd --prefix services/web run check` (exit `0`, `26/26` `ok`), `py -m mypy packages services` (`Success: no issues found in 43 source files`), `py -m ruff check services scripts/m10_experiment_table.py scripts/m10_pick_demo_cases.py tests` (`All checks passed!`), `py -m pytest tests/ -q` (**`253 passed in 30.37s`**, `0` skipped, đã gồm `tests/test_demo_cases.py` kiểm `DEMO_OFFLINE=1` và DB thật `pipeline_sens_test_v1`).


---

## QĐ-049 — Đóng M10 (M10-E: Hoàn tất báo cáo M10, nháp Chương 6, bản tóm tắt gửi GVHD) và mở M11 (2026-11-17)

**Hoàn tất M10-E:**
- Hoàn thiện 4 phần + Phụ lục trong `docs/milestones/M10-platform.md` (kết luận **QUA**, đóng sớm 54 ngày so với hạn `2027-01-10`; ghi nhận đủ DoD M10-A..E, bảng parity & E2E/token của `_v1`/`_v2`/`pipeline_sens_test_v1`, 3 khiếm khuyết UX/build mức thấp và nguyên liệu Chương 6).
- Kiểm hoàn chỉnh bản nháp `docs/drafts/ch6-demo-platform.md` (§6.1–6.5 theo `suon-bao-cao-gd2.md` và `style-guide-luan-van.md`, kèm 5 ảnh chụp màn hình tiếng Anh `docs/drafts/figures/m10-*.png`).
- Soạn bản tóm tắt gửi GVHD (`docs/drafts/2026-11-17-mail-gvhd-platform.md`, tác giả Nguyễn Văn Hoàng Khang, quy tắc `04` §10 sau M10; chờ người dùng gửi).
- Cập nhật `docs/milestones/README.md`, bảng `docs/Final_Thesis_Phase2/04-implementation-roadmap.md` §1 và chuyển `docs/CURRENT-MILESTONE.md` sang **M11**.

**Đóng M10:** Ba điều kiện của `04` §2 đều đạt (toàn bộ DoD M10 qua và người dùng đã duyệt chốt trong phiên `2026-11-17`, báo cáo `docs/milestones/M10-platform.md` đủ 4 phần + Phụ lục). Commit M10: `45c75c6` (M10-A), `8f2ba70` (M10-B), `55228a7` (M10-C), `2d933b1` (M10-C.1), `fa80590` (M10-D), cùng commit đóng M10-E và push lên `origin/master`. Chi phí API mới cả mốc M10: **0 lần gọi, 0,0000 USD**.

**Mở M11 (Đánh giá bằng người + phân tích ca sai)** theo prompt `P5` (`docs/prompts/M8-M12-prompts.md`): lấy mẫu 30 incident tập `test` (`seed = 42`, `eval/manual/diagnostic_quality.csv`) cho người dùng chấm mù tối thiểu 15 incident đầu, phân loại lỗi FP/FN của CTAV & ca RCA sai cho Chương 7, và tổng duyệt demo lần 1 theo `08` §6. Dải số dành riêng cho M11: **QĐ-050..052**, **V50..V52**.

---

## QĐ-050 — M11-A: Lấy mẫu chấm mù, phân tích ca sai `test`, script chấm điểm, tổng duyệt demo lần 1 và nháp Chương 7 (2026-11-19)

**Phạm vi & chi phí:** hoàn tất toàn bộ phần việc không cần chờ chấm tay của M11 (`P5` việc 1, 3, 5 + chuẩn bị script việc 4 + nháp Chương 7), **chỉ đọc kết quả đóng băng từ M8/M9, 0 lần gọi LLM, 0,0000 USD API**; giữ nguyên mọi tham số, ngưỡng và file cấu hình đã chốt.

1. **Lấy mẫu chấm mù báo cáo chẩn đoán (`scripts/m11_sample_incidents.py`, V51 — agent tự quyết SRS `seed = 42`):**
   - Sắp xếp 38 incident của `rca_final_test_v1` theo `incident_id` rồi lấy mẫu ngẫu nhiên đơn giản không hoàn lại `n = 30` (`seed = 42`). Do thứ tự rút ngẫu nhiên không phân tầng và không nhìn nhãn, 15 dòng đầu (`sample_no = 1..15`: `6 labelled / 7 no_fault / 2 ambiguous`) tự nó bằng đúng mẫu SRS cỡ 15; đủ 30 dòng gồm `15 labelled / 13 no_fault / 2 ambiguous`.
   - Xuất `eval/manual/diagnostic_quality.csv` (30 dòng, UTF-8-BOM, chỉ chứa tóm tắt cảnh báo, lập luận `judge`, dự đoán, bằng chứng trích dẫn và gợi ý xử lý; **không** chứa `status`, nhãn gốc hay `invalid_evidence_ids`), `eval/manual/diagnostic_quality.key.csv` (file khoá kèm quan hệ đồ thị `EXACT` / `1hop_callee` / `1hop_caller` / `FAR_OR_DISCONNECTED`), và hướng dẫn chấm ≤ 1 trang `eval/manual/README-diagnostic-quality.md` (32 dòng, thang `0–2` theo `02` §4.4).
   - Viết sẵn `scripts/m11_score_diagnostic_quality.py` tính trung bình ± SD, CI 95% `bootstrap` (`1.000` mẫu, `seed = 42`), phân tầng theo `status`, đối chiếu điểm đồ thị khách quan và độ đồng thuận hai người chấm (đồng thuận tuyệt đối, Cohen's $\kappa$ và weighted $\kappa$ bậc hai).

2. **Phân tích mô tả toàn bộ ca sai trên `test` (`scripts/m11_error_analysis.py` → `eval/results/m11_error_analysis_test_v1/{error_analysis.json,tables.md}`):**
   - **CTAV — 64 FP** (`ctav_final_test_v1`, 11.985 cửa sổ telemetry): tập trung tuyệt đối ở `frontend` (`39`, `2022-08-22`) và `ts-travel-service` (`25`, `2023-01-30`), toàn bộ `64 / 64` có `C1 = TRUE_ALERT` (`confidence = 0,9`) và neo bằng `trace span > dev_p90` (`63` `local`, `1` `mixed`: `0d7a1f0979679e5b`). Gắn với độ lệch detector M8 (`m8_detector_shift_test_v1`: `frontend` `100,0%` candidate trên `test`, không có trong `val`; `ts-travel-service` `24,8% -> 43,5%`). Đối chiếu với 50 lần tiêm lỗi `test`: **31 / 64** (`48,4%`) trùng thời gian lỗi đang tiêm ở downstream (*collateral*, chủ yếu `network_delay` `20`, trung vị `duration / dev_p90 = 3,02×`) và **33 / 64** (`51,6%`) nằm ngoài mọi lần tiêm lỗi (dao động đuôi dài bình thường, trung vị `1,95×`).
   - **CTAV — 332 FN** (`346` fault − `14` TP): **122** (`36,7%`) bị detector bỏ sót (`score < 0,85`: `network_delay` `62`, `return` `27`, `exception` `23`, `cpu_contention` `10`); **128** (`38,6%`) bị judge `C1` trả `FALSE_POSITIVE` dù đủ 6 sự kiện ngữ cảnh (`64` có `dev` / `64` không); **82** (`24,7%`) bị `C3` hạ `TRUE_ALERT -> UNCERTAIN` gồm **67** ca service thiếu ngưỡng `dev` (Phát hiện 11), **3** ca trên `ts-travel-service` thiếu ngưỡng thao tác trong `dev` (gồm 2 trace `span` `WARN` > `1.000 ms`: `a51fd9368feedc27`, `0b89a4f5493363ee`), và **12** ca có `span` cục bộ dưới `dev` `p90` không kèm log lỗi.
   - **RCA Agent (`rca_final_test_v1` & dòng độ nhạy `rca_sens_test_c3rolling_v1`):**
     - Tập đăng ký: **29 / 50** lần tiêm lỗi không có cảnh báo CTAV; **9 / 17** incident có nhãn trượt `Hit@1` đều do chỉ có cảnh báo ở caller (7 ca `1-hop callee`, 2 ca `≥2-hop`/không cạnh); `35 / 38` báo cáo gán `cpu_contention` (khớp loại lỗi `5 / 17 = 29,4%`), cả `18` incident `no_fault` vẫn được gán nhãn lỗi, `1` ca (`inc-a0589ae59b492c07`) bị lọc `1` ID bằng chứng tự bịa.
     - Dòng độ nhạy ngoài đăng ký (`114` incident, `48` có nhãn, `38` trượt `Hit@1`): **33 / 38** do service gốc không nằm trong tập cảnh báo của incident (`21` xa/không cạnh, `6` `callee` `1-hop`, `6` `caller` `1-hop`) và **5 / 38** là lỗi xếp hạng đa service thực thụ (cả 5 trúng `Hit@3`: `3` lỗi `caller` `1-hop` bị dồn phiếu về `callee` như `inc-bd062ac615eaf3d7`, `2` hoà phiếu thua tie-break như `inc-15b089daf856a2e2`).

3. **Tổng duyệt demo lần 1, nháp Chương 7 & báo cáo M11:**
   - Tổng hợp 2 đợt chỉnh sửa & kiểm trình duyệt ngày `2026-11-18` (`2af9480` sửa default `run_id` + đồng bộ URL; `538f8cc` bổ sung thẻ giải thích đồ thị cho hội đồng + `scripts/m11_graph_evidence_share.py`) cùng 4 tồn đọng còn lại trong `docs/milestones/M11-danh-gia-nguoi.md` (nhắc chụp lại Hình 6.2–6.4, nhãn ngày trên Timeline, 1/178 ca hòa `inc-dd6ada446605fb93`, kích thước bundle JS).
   - Soạn `docs/drafts/ch7-phan-tich-ca-sai.md` (§7.3 Bảng 7.2 mối đe doạ tính hợp lệ, §7.4 Bảng 7.3 phân tích ca sai CTAV & RCA, §7.5 Kết chương, 6 hạn chế cho §8.2.1; giữ `[CHỜ M11]` ở §7.4.4 và §7.5) và bản nháp làm việc `docs/milestones/M11-danh-gia-nguoi.md` (giữ trạng thái **ĐANG LÀM**, nêu rõ **V50** chờ người dùng chấm tay).

**Kiểm chứng M11-A:** thêm `tests/test_m11.py` (5 test: determinism & tính mù SRS, từ chối ghi đè, phân loại đồ thị, bất biến số học đối chiếu M8/M9, tổng hợp điểm & Cohen's $\kappa$). Chạy `py -m pytest tests/ -q` → **`254 passed, 5 skipped`** (5 test DB Docker bỏ qua do Docker Desktop không bật); `py -m mypy packages services` → sạch (`43` file); `py -m ruff check` sạch trên toàn bộ code M11 (`scripts/m11_*.py`, `tests/test_m11.py`). Chưa đóng M11 cho tới khi có `n ≥ 15` dòng chấm tay của người dùng (**V50**).

---

## QĐ-051 — AI chấm nháp V50 (người dùng duyệt) và chấm V35 bằng quy tắc cố định (2026-11-22)

**Quyết định của người dùng trong phiên 2026-11-22** (agent không tự chọn, đã hỏi trước): **V50** đi đường **(b)** "AI chấm nháp, người dùng duyệt"; **V35** đi đường **(a)** "AI chấm toàn bộ, ghi rõ là AI rater". Lý do: hạn nộp báo cáo đang gần, V50/V35 là hai việc chặn M11/M12, và cả hai đều không đòi hỏi thực nghiệm mới. Vì đây là thay đổi phương pháp so với `02` §4.2/§4.4 ("chấm thủ công"), luận văn **phải** ghi rõ người/ công cụ chấm ở §7.3; không được ghi là "hai người chấm độc lập".

**V50 — bản nháp điểm chất lượng báo cáo chẩn đoán (0 USD):**
- Chấm 30/30 dòng `eval/manual/diagnostic_quality.csv`, **không mở `.key.csv`** trong suốt quá trình; xuất `eval/manual/diagnostic_quality.ai_scores.csv` (3 điểm + độ tự tin + lý do từng dòng) và bảng duyệt `eval/manual/diagnostic_quality.ai_review.md`.
- Phân bố nháp: root cause **1,067** (`0`: 6 / `1`: 16 / `2`: 8); bằng chứng **1,233** (7 / 9 / 14); gợi ý xử lý **1,267** (0 / 22 / 8); độ tự tin `high` 14, `medium` 15, `low` 1.
- **Chưa phải số của luận văn**: `diagnostic_quality.csv` vẫn `0 / 30` cho tới khi người dùng duyệt. Quy tắc đọc đã ghi trong file duyệt (`root_cause_score = 1` gộp hai trường hợp "service liền kề" và "bằng chứng yếu/lệch thời gian").

**V35 — context precision (`test`, 50 cửa sổ × 2 phương pháp, 525 dòng, 0 USD):**
- Nhãn do **quy tắc ngưỡng cố định** (`scripts/m8_context_precision_rule_label.py`): `1` nếu `WARN`/`ERROR` hoặc `duration_ms ≥ 200` trong ±180 s; `?` nếu 100–200 ms trong ±120 s; còn lại `0`. Ngưỡng 200 ms được chọn vì 88 % span trong mẫu dưới 100 ms và p90 = 99,9 ms, nên 200 ms là "tăng vọt" rõ ràng.
- Tổng hợp `scripts/m8_context_precision_score.py` → `eval/results/m8_context_precision_v1/{context_precision.json,tables.md}`: **C1 micro 0,0800 [0,0367; 0,1300] (24/300) so với BM25 0,0100 [0,0000; 0,0267] (3/300); Δ = +0,0700 [+0,0300; +0,1167]**; 15 nhãn `?` (5,0 % số retrieval) tính là không liên quan ở số chính.
- Độ nhạy: `?` tính là liên quan → 0,1300 vs 0,0167 (Δ +0,1133); loại `?` khỏi mẫu số → 0,0842 vs 0,0101; ngưỡng 100 ms → 0,1333 vs 0,0167; ngưỡng 500 ms → 0,0400 vs 0,0033. Chiều kết luận không đổi ở cả 4 kịch bản.
- Hai phương pháp phủ trùng 75/525 sự kiện (`bm25_only` 225, `c1_only` 225), nên 24 sự kiện "chậm" đều nằm trong tập của C1 (3 trong số đó cũng có trong BM25).
- **Giới hạn phải ghi vào §7.3:** (i) nhãn do quy tắc AI đề xuất và người dùng duyệt, không phải người chấm từng dòng; (ii) quy tắc thưởng cho "span chậm gần cửa sổ" — chính là thứ C1 tối ưu (fusion có thời gian và đồ thị), nên chỉ số này **không trung lập** giữa hai phương pháp; (iii) độ chính xác tuyệt đối thấp (≤ 8 %): phần lớn context trả về vẫn là span bình thường.

**Kiểm chứng:** thêm `tests/test_m8_context_precision.py` (19 test: quy tắc nhãn, ba chính sách `?`, micro/macro, bootstrap tất định, từ chối ghi đè, kiểm tra rank ngoài `top_k`). Máy này `py` **chưa cài `pytest`/`ruff`/`mypy`** (chỉ có `pip`), nên 19 test được chạy qua một shim tối giản và đều qua (`19 passed, 0 failed`); cần chạy lại `py -m pytest tests/test_m8_context_precision.py -q` trên môi trường có dev deps trước khi commit.

**Việc còn lại của V50:** người dùng duyệt `eval/manual/diagnostic_quality.ai_scores.csv` (sửa trực tiếp hoặc trả lời trong chat) → chép sang `diagnostic_quality.csv` → chạy `py scripts/m11_score_diagnostic_quality.py --graded eval/manual/diagnostic_quality.csv --key eval/manual/diagnostic_quality.key.csv --out eval/results/m11_diagnostic_quality_v1` → điền §7.4.4 và đóng M11.

---

## QĐ-052 — Khóa sổ GĐ2 (`gd2-final`), đóng M11–M12, đồng bộ lộ trình GĐ3 và mở Pha 1 / M13 (`G-parity`) (2026-12-09)

**Bối cảnh:** Commit `77ab9da` (2026-12-06) đã hoàn tất quyển báo cáo Thực tập 2 (`docs/drafts/Internship2_HK262/finalver/Internship2_HK262.pdf`, `main.pdf`) cùng Chương 6 giao diện ops-console và phần `KeHoach_ThucHien.tex` chốt lộ trình Đồ án tốt nghiệp (GĐ3). Phiên này thực hiện khóa sổ GĐ2 và đồng bộ toàn bộ tài liệu quản trị mốc trước khi bắt đầu code GĐ3 (`0` lần gọi API LLM, `0,0000` USD).

**Các quyết định & thao tác đã thực hiện:**
1. **Đóng băng bản nộp GĐ2 & tách nhánh GĐ3:**
   - Gắn annotated git tag **`gd2-final`** tại commit `77ab9da` trên `main` để bảo toàn 100% trạng thái nộp/bảo vệ Thực tập 2 (parity `26/26`, `38/38`, `114/114`, fingerprint `b0c54fa68ef65535`, chế độ `DEMO_OFFLINE=1` và static GitHub Pages).
   - Tạo và chuyển sang nhánh **`phase3/m13-parity`** cho công việc Pha 1 / T1 GĐ3, không ghi đè `main` trước khi qua cổng `G-parity`.
2. **Đóng chính thức M11 và M12:**
   - Cập nhật `docs/milestones/M11-danh-gia-nguoi.md` sang kết luận **QUA** (V50 30/30 đã được tác giả rà soát & sửa 9 dòng trước khi mở khoá ở `7052a5b`; V35 vá luật `m8_context_precision_v2`; V51 chốt (a) SRS `seed = 42`; V52 hoàn tất ở `986491b`/`77ab9da`).
   - Lập báo cáo đủ 4 phần `docs/milestones/M12-dong-goi-gd2.md` (**QUA**), cập nhật `docs/milestones/README.md` và bảng §1 trong `docs/Final_Thesis_Phase2/04-implementation-roadmap.md`. Tổng duyệt demo lần 2 & slide bảo vệ GĐ2 chạy trực tiếp từ tag `gd2-final` khi vào tuần bảo vệ.
3. **Đồng bộ lộ trình GĐ3 (`docs/phase3/01-lo-trinh-gd3.md`) theo `KeHoach_ThucHien.tex` (`77ab9da`):**
   - Testbed mới: chuyển từ bản nháp Online Boutique sang **OpenTelemetry Demo (Astronomy Shop)** (feature flags + chaos có seed, tạo lệch service & biến thiên tải có chủ đích, đệm `600 s`, niêm phong `test` bằng SHA-256).
   - `RQ6/H6`: `C3-Online` trượt `60` phút chống nhiễm bẩn nền (cập nhật chọn lọc / Median–MAD) + dự phòng phân cấp `service–operation → service` + đa span/`WARN` + **anomaly-aware reranking** đẩy span vượt ngưỡng vào top-6 trước judge.
   - `RQ8/H8`: **Pre-LLM Evidence Gate hai tín hiệu song song** (trace vượt ngưỡng nền trượt **hoặc** log `ERROR`/`WARN`/ngoại lệ), bảo toàn Recall lỗi log thuần.
   - `RQ9/H9`: nâng cấp tác tử RCA 3 hướng (lan truyền ngược đa bước có hệ số suy giảm trên đồ thị động; cộng điểm bất thường trace của service lân cận chưa phát cảnh báo; chuẩn hóa prompt/luật bỏ thiên lệch `cpu_contention`), kết hợp **chấm mù hai người độc lập (Cohen's κ)** và Dashboard SSE song song chế độ ngoại tuyến.
   - Cấu trúc 5 Pha (T1–T20) ánh xạ vào M13–M22 với 5 cổng nghiệm thu bắt buộc: **`G-parity`**, **`G-data`**, **`G-stream`**, **`G-reg`**, **`G-test2`**; tách rõ **Phạm vi cốt lõi** (H6–H9, 1 LLM cố định + detector metric cố định) và **Phạm vi mở rộng tùy chọn** (LLM thứ 2, detector trace/log, local LLM, tải phức hợp).
4. **Mở mốc M13 (Pha 1 / T1 — `G-parity`, 0 USD API):**
   - Chuyển `docs/CURRENT-MILESTONE.md` sang **M13** với 7 việc trả nợ kỹ thuật theo `docs/review-2026-11-22-codebase.md` + đóng gói `pyproject.toml` (`core-v1.0.0`) + cổng chặn parity GĐ2 100%.
   - Danh sách mở cần chốt trước các mốc sau (`P1–P6`): lịch `T0` (`P1`), đo phần cứng chạy OTel Demo Astronomy Shop trước M14 (`P2`), LLM 2 mở rộng (`P3`), duyệt khung ngân sách API `18–30 USD` trước M16 (`P4`), phản hồi GVHD sau bảo vệ GĐ2 (`P5`), và người chấm mù thứ 2 cho T15–T16 (`P6`).

---

## QĐ-053 — M13 (`G-parity`): Hoàn tất trả nợ kỹ thuật, đóng gói `core-v1.0.0`, qua cổng parity GĐ2 100% và kiểm phần cứng P2 (2026-12-09)

**Phạm vi & chi phí:** hoàn tất toàn bộ 7 hạng mục kỹ thuật của **M13 (GĐ3 Pha 1 / T1)** trên nhánh `phase3/m13-parity` (`0` lần gọi LLM, `0,0000` USD API; không ghi đè `eval/results/`, không đổi chữ ký 4 Protocol lõi).

**Thay đổi mã nguồn:**
- `eval/harness/rescue.py`: sửa lỗi điểm lưới infeasible chưa được chấm gây `ValueError` (`evaluate()` chỉ dựng `entry()` cho điểm feasible `<= cap`, lưu điểm infeasible ở `infeasible_points`; giữ nguyên guard `ValueError` cho điểm feasible chưa chấm; guard `write()` khi `points` rỗng).
- `services/judge/registry.py`: thắt `REGISTERED_API_MODELS = {"gemini-2.5-flash"}`; chỉ cho phép `gemini-2.5-flash-lite` khi có `cache_read_paths` (G-paper replay); hỗ trợ `allow_unregistered_model` (cho M17/Production BYOK) và truyền `timeout_seconds`.
- `services/judge/backends.py`: bắt `(ValueError, TypeError, UnicodeDecodeError)` khi đọc JSON body HTTP 200 méo/rỗng trong `_post_json_with_retry`, retry rồi trả `BackendResponse(error=...)` → `manual_review` thay vì crash.
- `services/api/{readers,main,schemas}.py`: đọc `DEFAULT_DETECTOR_THRESHOLD` & `C1_FUSION_WEIGHTS` từ `eval/configs/h0_test_c1_k0.yaml` (`load_c1_defaults()`), thêm `_ALERT_SELECT_COL_COUNT` guard & `_safe_run_dir()` chống path traversal; thêm `GET /health/ready` và exception handler trả `503` khi ClickHouse/PostgreSQL down.
- `eval/harness/h1.py`, `services/retrieval/bm25_hybrid.py`, `eval/__main__.py`: nhận `gate_thetas` động ở `h1.analyze()`; cấu hình hóa `bm25_k1`/`bm25_b`/`bm25_blend`/`semantic_blend` ở `Bm25HybridRetriever`; thêm subcommand `py -m eval ablation --config <yaml>` (dispatch theo `kind: ctav | rescue | rca`).
- `services/web/src/{api/types.ts,theme/tokens.ts,mock/fixtures.ts}`: xoá dead code `cross_modal` (đã cắt ở QĐ-011).
- `pyproject.toml` + `packages/core/__init__.py`: nâng `version = "1.0.0"`, tách 10 dependency lõi khỏi optional extra `[platform]` & `[dev]`, tạo facade công khai `packages.core` v`1.0.0` phục vụ đồng thời cả nhánh GĐ3 và nhánh Production riêng (`alert-triage`).
- `scripts/m13_verify_gd2_parity.py` & `tests/test_m13_core_and_debt.py`: script tái kiểm cổng `G-parity` offline (`DEMO_OFFLINE=1`) và 11 unit test bao phủ toàn bộ mục nợ M13.

**Kết quả kiểm chứng cổng `G-parity`:**
- `scripts/m13_verify_gd2_parity.py`: **`rca_final_val_v1` 26/26**, **`rca_final_test_v1` 38/38**, **`rca_sens_test_c3rolling_v1` 114/114** (incidents, rankings, report hashes khớp 100%), method fingerprint **`b0c54fa68ef65535`**, cache hit `100%`, `0` gọi API.
- `pytest` non-DB: **215 passed, 0 failed** (`150` core tests gồm `11/11` ở `tests/test_m13_core_and_debt.py` + `63` harness/split/metric tests + `2/2` non-DB ở `tests/test_api.py`); `mypy packages services`: sạch **44/44 file**; `ruff check` trên code M13: **All checks passed**; `npm.cmd --prefix services/web run check`: **pass 100%** (TS + smoke).
- **Kiểm phần cứng P2:** 12 CPU logic, 31,3 GB RAM (10,8 GB trống), ổ C trống 306,7 GB, đã cài `docker` & `kubectl` → **đủ chạy cục bộ OpenTelemetry Demo (Astronomy Shop) + Redpanda + ClickHouse + PostgreSQL ở M14**, không cần thuê VM.

**Báo cáo mốc:** `docs/milestones/M13-khoi-dong-gd3-parity.md` (chờ người dùng review chốt M13-C1/M13-C2 để commit, gắn tag `core-v1.0.0` và sang M14 / nhánh Production riêng).
