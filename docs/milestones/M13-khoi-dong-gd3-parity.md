# M13 — Khởi động GĐ3, trả nợ kỹ thuật & đóng gói lõi (`G-parity`)

| | |
|---|---|
| Ngày mở mốc | **2026-12-09** (QĐ-052) |
| Ngày hoàn tất kỹ thuật | **2026-12-09** (QĐ-053 — chờ người dùng duyệt chốt để đóng M13 & gắn tag `core-v1.0.0`) |
| Nhánh làm việc | `phase3/m13-parity` (tách từ tag đóng băng GĐ2 **`gd2-final`** @ `77ab9da`) |
| Kết luận | **ĐẠT CỔNG `G-parity` — chờ người dùng review & duyệt đóng M13.** Toàn bộ nợ kỹ thuật M13 đã xử lý, lõi đóng gói `packages.core` v`1.0.0` (tách dependency core vs platform cho cả hướng GĐ3 lẫn hướng Production `alert-triage`), parity GĐ2 khớp **100%** (`26/26`, `38/38`, `114/114`, fingerprint `b0c54fa68ef65535`), `0` USD API. |
| Quyết định liên quan | **QĐ-052**, **QĐ-053** |

---

## 1. Kết quả hiện tại

| Việc / DoD (`01-lo-trinh-gd3.md` §M13) | Đạt? | Bằng chứng (số liệu / lệnh tái lập / file) |
|---|---|---|
| 1. Khóa sổ GĐ2 (`gd2-final` @ `77ab9da`), đóng M11–M12, đồng bộ `01-lo-trinh-gd3.md` theo `KeHoach_ThucHien.tex` | **Đạt** | Commit `de2fd91` trên `phase3/m13-parity`, tag `gd2-final` @ `77ab9da`, `QĐ-052` |
| 2. Sửa bug điểm infeasible ở `eval/harness/rescue.py:186-211` | **Đạt** | `eval/harness/rescue.py`: chỉ dựng `entry()` cho điểm feasible (`<= cap`), ghi điểm infeasible vào `infeasible_points`, giữ nguyên `ValueError` khi điểm feasible có cửa sổ chưa chấm; guard `write()` khi `points` rỗng. Kiểm chứng bởi `tests/test_m13_core_and_debt.py::test_rescue_evaluate_*` |
| 3. Thắt `services/judge/registry.py` & bắt lỗi JSON HTTP 200 ở `services/judge/backends.py:263` | **Đạt** | `REGISTERED_API_MODELS = {"gemini-2.5-flash"}`; `gemini-2.5-flash-lite` chỉ được phép khi có `cache_read_paths` (G-paper replay); hỗ trợ `allow_unregistered_model` (cho M17/Production BYOK) và `timeout_seconds`. `_post_json_with_retry` bắt `(ValueError, TypeError, UnicodeDecodeError)` và trả `manual_review` thay vì crash |
| 4. Gỡ hardcode tham số (`services/api/readers.py`, `eval/harness/h1.py`, `services/retrieval/bm25_hybrid.py`) | **Đạt** | `readers.py::load_c1_defaults()` đọc `detector.threshold` và trọng số C1 trực tiếp từ `eval/configs/h0_test_c1_k0.yaml` (override qua `C1_CONFIG_PATH`), bổ sung kiểm số cột `_ALERT_SELECT_COL_COUNT` và chống path traversal `_safe_run_dir()`; `h1.analyze(..., gate_thetas=...)` nhận lưới $\theta$ từ tham số; `Bm25HybridRetriever` nhận `bm25_k1`, `bm25_b`, `bm25_blend`, `semantic_blend` |
| 5. Đồng bộ CLI `eval/__main__.py`, API health/503, và xoá dead code `cross_modal` ở web | **Đạt** | Thêm subcommand `py -m eval ablation --config <yaml>` (dispatch theo `kind: ctav \| rescue \| rca`), cập nhật docstring có `rca`/`ablation`. Thêm `GET /health/ready` + exception handler trả `503` khi ClickHouse/PostgreSQL down ở `services/api/main.py`. Xoá `cross_modal` ở `services/web/src/{api/types.ts,theme/tokens.ts,mock/fixtures.ts}`; `npm.cmd --prefix services/web run check` xanh 100% |
| 6. Đóng gói lõi có phiên bản cho **cả hai hướng (GĐ3 + Production `alert-triage`)** | **Đạt** | `pyproject.toml` nâng `version = "1.0.0"`, tách **10 dependency lõi** khỏi optional extra `[platform]` (ClickHouse/Postgres/FastAPI) và `[dev]`; tạo facade công khai `packages/core/__init__.py` (`__version__ == "1.0.0"`) export 4 Protocol lõi, model, CTAV policy, retrieval, judge và RCA |
| 7. **Cổng chặn `G-parity`** + kiểm chất lượng tĩnh/động (`0` USD API) | **Đạt** | `py scripts/m13_verify_gd2_parity.py`: **`rca_final_val_v1` 26/26**, **`rca_final_test_v1` 38/38**, **`rca_sens_test_c3rolling_v1` 114/114**, fingerprint **`b0c54fa68ef65535`**, cache hit 100%, `api_calls=0`. `mypy packages services`: sạch **44/44 file**; `ruff check` trên toàn bộ file M13: **All checks passed**; `pytest` non-DB (**215 passed, 0 failed** = `150` core tests gồm `11/11` ở `tests/test_m13_core_and_debt.py` + `63` harness/split/metric tests + `2/2` non-DB ở `tests/test_api.py`); `npm run check`: **0 lỗi** |

### Kết quả kiểm tra phần cứng cho **P2** (`OpenTelemetry Demo — Astronomy Shop`)
Đo trực tiếp trên máy chủ phát triển ngày 2026-12-09:
- **CPU:** `12` luồng logic
- **RAM:** `31,3 GB` tổng (`10,8 GB` trống tại thời điểm đo)
- **Ổ đĩa `C:`:** `306,7 GB` trống / `921,2 GB`
- **Công cụ đã cài:** `docker.exe` và `kubectl.exe` đã có sẵn (chưa cài `kind`/`minikube`/`helm`, nhưng OTel Demo chạy thẳng bằng **Docker Compose** không bắt buộc K8s!).
- **Kết luận P2:** Máy cục bộ **dư sức chạy OpenTelemetry Demo (Astronomy Shop) + Redpanda + ClickHouse + PostgreSQL** — không cần thuê VM.

---

## 2. Cần review gì

| # | Kiểm gì | Ở đâu | Vì sao rủi ro |
|---|---|---|---|
| 1 | Ranh giới dependency `core` vs `[platform]` trong `pyproject.toml` | `pyproject.toml`, `packages/core/__init__.py` | Xác nhận repo sản phẩm `alert-triage` chỉ cần cài `core-v1.0.0` mà không kéo ClickHouse/FastAPI/Psycopg nếu chưa cần |
| 2 | Luật siết model trong `build_judge()` | `services/judge/registry.py` | Đảm bảo không chặn các config G-paper cũ (có `cache_read_paths`) nhưng chặn lọt model chưa đăng ký ở GĐ3 |
| 3 | Cơ chế phân nhánh song song 2 hướng (Production vs GĐ3) | `docs/phase3/03-ke-hoach-ranh-gioi-luan-van-va-mvp.md` | Nhánh Production **bắt buộc** khởi tạo ở repo riêng sau khi gắn tag `core-v1.0.0`, tuyệt đối không trộn vào repo luận văn |

---

## 3. Vấn đề cần bạn giải quyết

| # | Vấn đề | Phương án | Khuyến nghị | Chặn mốc sau? |
|---|---|---|---|---|
| **M13-C1** | Duyệt đóng M13, commit code M13 và gắn tag **`core-v1.0.0`** | **(a)** Gắn tag `core-v1.0.0` ngay trên `phase3/m13-parity` (giữ `main` ở `gd2-final` cho tới khi bảo vệ xong GĐ2); **(b)** Merge `phase3/m13-parity` vào `main` rồi gắn tag | **(a)** để giữ `main` nguyên trạng bản nộp GĐ2 cho buổi bảo vệ | Chặn mở M14 & khởi tạo repo `alert-triage` |
| **M13-C2** | Thứ tự ưu tiên giữa **2 hướng** ngay sau khi có `core-v1.0.0` | **(a)** Làm **M14 (`G-data`: Testbed OpenTelemetry Demo)** trước — vì cả GĐ3 lẫn Production `v0.1` đều cần testbed chạy thật để kiểm chứng; **(b)** Khởi tạo khung repo riêng `alert-triage` v0.1 trước song song với M14; **(c)** Đẩy trọn Pha 1–2 GĐ3 (`M14–M15`) rồi mới sang `alert-triage` v0.1 | **(a)** dựng Testbed OTel Demo (`infra/testbed/`) ở M14 trước, sau đó có thể chạy song song `alert-triage` v0.1 ở repo riêng trên cùng testbed đó (đúng `03-ke-hoach-ranh-gioi-luan-van-va-mvp.md` Pha 2) | Định hướng bước tiếp theo |
| ~~**P1**~~ / **P4 / P6** | `P1` **đã chốt 2026-12-09: GĐ3 bắt đầu tháng 01/2027** (`T0 = 2027-01-04` → T20 `2027-05-23`); còn khung ngân sách API `18–30 USD` (`P4`) và người chấm mù thứ 2 (`P6`) | Xác nhận `P4` & `P6` trước khi vào Pha 3 (M16, cuối 02/2027) | Chưa chặn M14–M15 (`0 USD` API) | Không chặn M14 |

---

## 4. Plan cho mốc tiếp theo (Song hành 2 hướng)

1. **Hướng GĐ3 (Luận văn — ưu tiên tiếp theo, M14 / Pha 1 T2–T5: `G-data`, `0` USD API):**
   - Tạo `infra/testbed/` chạy **OpenTelemetry Demo (Astronomy Shop)** qua Docker Compose + OTel Collector xuất thẳng sang **Redpanda → ClickHouse** (cắt bỏ các service UI/observability thừa nếu cần tiết kiệm RAM).
   - Thiết kế lịch tiêm lỗi có `seed` cố định (kết hợp *feature flag* của OTel Demo + chaos hạ tầng), tạo lệch thành phần service & biến thiên tải có chủ đích giữa `dev`/`val`/`test` (đệm `600 s`).
   - Hiện thực `TestbedReplaySource` theo đúng Protocol `SourceAdapter`, chạy kiểm nhãn (`docs/label-audit-testbed.md`), niêm phong `test` bằng **SHA-256**, và đếm số candidate để chốt dự toán ngân sách API Pha 3–4.
2. **Hướng Production (`alert-triage` v0.1 — repo riêng tách biệt):**
   - Sau khi chốt tag **`core-v1.0.0`** và thống nhất quy định IP với GVHD/Khoa, khởi tạo repository riêng `alert-triage` import gói `aiops-rca-platform==1.0.0` (hoặc pin tag `core-v1.0.0`).
   - Xây dựng khung v0.1 (*Non-Suppressing Triage*): Webhook Ingest Alertmanager (`202 Accepted < 150ms`), Federated Adapters (Loki/Tempo/Prometheus), PII Scrubber, Hard Spend Cap + Fail-open, và thẻ Slack Socket Mode — chạy shadow mode trực tiếp trên testbed M14 (tuyệt đối không chạm tập `test` niêm phong của GĐ3).

---

## Phụ lục — Lệnh tái lập cổng `G-parity` (0 USD API)

```bash
.venv\Scripts\python.exe scripts/m13_verify_gd2_parity.py
.venv\Scripts\python.exe -m pytest tests/test_m13_core_and_debt.py -v
.venv\Scripts\python.exe -m mypy packages services
.venv\Scripts\python.exe -m ruff check services/judge/registry.py services/judge/backends.py services/api/main.py services/api/schemas.py services/retrieval/bm25_hybrid.py packages/core/__init__.py eval/__main__.py scripts/m13_verify_gd2_parity.py tests/test_m13_core_and_debt.py
npm.cmd --prefix services/web run check
```
