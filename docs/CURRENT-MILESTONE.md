# Mốc hiện tại

> Cập nhật file này khi bắt đầu một mốc mới. Agent đọc file này để biết được phép làm gì.
> Chỉ chép phần mốc hiện tại từ `docs/Final_Thesis_Phase2/04-implementation-roadmap.md`.
> Đóng mốc = DoD đạt + báo cáo `docs/milestones/M<n>-*.md` (4 phần) + người dùng đã xem (`04` §2).

---

## Trạng thái — 2026-12-09 (GĐ2 đã đóng băng tại tag `gd2-final`; mở GĐ3 Pha 1 / M13)

| Mốc | Trạng thái | Báo cáo / quyết định |
|---|---|---|
| M0 | QUA | `docs/milestones/M0-nen-tang.md` |
| M1 | QUA | `docs/milestones/M1-detector-bm25-judge.md`; QĐ-015..017 |
| M2 | QUA | `docs/milestones/M2-harness-gport.md`; QĐ-018, QĐ-019 |
| M3 | QUA (đóng 2026-10-19) | `docs/milestones/M3-graph-c1-gpaper.md`; QĐ-020, QĐ-021 |
| M4 | QUA (đóng 2026-10-29; GVHD đồng ý V24 (b)) | `docs/milestones/M4-h0.md`; QĐ-022..027 |
| M5 | QUA (đóng 2026-11-01; H1 giữ một phần, V28 (b)) | `docs/milestones/M5-h1.md`; QĐ-028, QĐ-029 |
| M6 | QUA (đóng 2026-11-11; H3 bỏ C2, C4; V30 (c), V31 (a), V32 (a)) | `docs/milestones/M6-ctav.md`; QĐ-030..032, QĐ-037 |
| M7 | QUA (đóng 2026-11-14; H0–H5 đã đăng ký, commit `be2b985`; V33 (a), V34 (b)) | `docs/milestones/M7-rescue-dang-ky.md`; QĐ-033, QĐ-034 |
| M8 | **QUA (đóng 2026-11-16; người dùng đã xem báo cáo, V36 (a) — QĐ-039; M8: xong phần API)** — hoàn tất 2026-11-16 (21.094 gọi mới, 0 lỗi, 15,85 USD theo token): **H0 đạt, H2 không đạt** (do 61% fault rơi vào 32 service thiếu ngưỡng `dev`; đối chứng `C3-trượt` đạt F1 0,120), **H3 & H4 đạt** | `docs/milestones/M8-g-test.md`; QĐ-034..039 |
| M9 | **QUA — H5 không được chấp nhận** (đóng 2026-11-17, người dùng đã xem — QĐ-043): `test` Hit@1 = Hit@3 = 0,471 = baseline, ΔHit@1 = 0, 0 lỗi cascade; `val` ARR `network_delay` 0,25 < 0,30; 0,2772 USD theo token | `docs/milestones/M9-rca.md`; QĐ-037, QĐ-039..043 |
| M10 | **QUA** (đóng 2026-11-17, người dùng đã xem — QĐ-049): platform end-to-end, API 7 endpoint, dashboard tiếng Anh 4 màn hình, `DEMO_OFFLINE=1` (`0` gọi API / `0,0000` USD), parity `val` 26/26 & `test` 38/38 & độ nhạy 114/114, `ch6-demo-platform.md` + 5 ảnh chụp, `253` pytest qua | `docs/milestones/M10-platform.md`; QĐ-045..049 |
| M11 | **QUA** (kỹ thuật xong 2026-11-22, đóng sổ 2026-12-09 — QĐ-052): V50 chấm mù 30/30 (`m11_diagnostic_quality_v1`, AI chấm nháp + tác giả duyệt sửa 9 dòng), V35 vá luật `m8_context_precision_v2` (C1 `0,0867` vs BM25 `0,0133`), phân tích trọn bộ 64 FP / 332 FN & ca RCA sai (`m11_error_analysis_test_v1`); `0` USD API | `docs/milestones/M11-danh-gia-nguoi.md`; QĐ-050..052 |
| M12 | **QUA** (đóng 2026-12-09 — QĐ-052): hoàn tất quyển báo cáo Thực tập 2 (`Internship2_HK262.pdf`, `77ab9da`), ops-console + GitHub Pages static mode, rà codebase, đóng băng GĐ2 tại tag **`gd2-final`** (`77ab9da`); `0` USD API | `docs/milestones/M12-dong-goi-gd2.md`; **QĐ-052** |
| **M13** | **Đạt kỹ thuật (`G-parity` QUA) — chờ duyệt đóng mốc & tag `core-v1.0.0`** (mở 2026-12-09, nhánh `phase3/m13-parity`) | **QĐ-052**, **QĐ-053**; `docs/milestones/M13-khoi-dong-gd3-parity.md` |

M10 tóm tắt (QĐ-045..049): `services/rca_agent/pipeline.py` nạp ClickHouse/PostgreSQL và đối chiếu parity 100% với M9 (`pipeline_val_v2`: 26/26, `5.764,165 ms`; `pipeline_test_v2`: 38/38, `4.242,424 ms`, dấu vân tay `b0c54fa68ef65535`; V48 `(b')+(a')` `pipeline_sens_test_v1`: 114/114, `10.646,898 ms`), chế độ `DEMO_OFFLINE=1` xoá khoá API và đọc 100% từ cache. API FastAPI chỉ đọc 7 endpoint (`services/api/`), giao diện React/Vite 4 màn hình chuyển ngữ 100% tiếng Anh (bảng tĩnh `experiment_table.json` kiểm khớp Chương 5), chọn ca demo xác định `seed=42` (`demo_cases.json`), kiểm trình duyệt thật 5 bước (`0` lỗi console, `0` kết nối ngoài `localhost`) kèm 5 ảnh (`docs/drafts/figures/m10-*.png`), nháp Chương 6 (`docs/drafts/ch6-demo-platform.md`), tóm tắt GVHD (`2026-11-17-mail-gvhd-platform.md`), `253` pytest qua (`0` skipped). `0` USD chi phí API mới.

M9 tóm tắt (QĐ-040..043): RCA Agent = grouping (`T_group` 180 s) + lan truyền ngược 1 bước (mức 1, dấu hiệu `alert`) +
summarizer `gemini-2.5-flash`; mức 2 đã cắt. Cấu hình chốt `eval/configs/rca_final.yaml` (`77786ec`, dấu vân tay
`b0c54fa68ef65535`). **H5 không được chấp nhận trên `test`** (`rca_final_test_v1`: 78 cảnh báo ở 5 service → 38 incident,
17 có nhãn): Hit@1 = Hit@3 = 0,471 [0,235; 0,706] = baseline, ΔHit@1 0, không có lỗi cascade để đo ARR; 29 / 50 lần tiêm
lỗi không có cảnh báo CTAV nào. Độ nhạy V36 (a) (438 cảnh báo, ngoài bản đăng ký): Hit@1 0,208 so với baseline 0,229, ARR
cascade 0,704. `val`: Hit@1 0,636, ARR `network_delay` 0,25 (DoD ≥ 0,30 không đạt), JSON valid rate 26 / 26 (`test` 38 / 38).

M8 tóm tắt (QĐ-038, QĐ-039): G-test trên `test` (11.985 cửa sổ telemetry, 346 fault), 21.094 lần gọi mới, 15,85 USD
theo token, 0 lỗi judge. **H0 chấp nhận** (C1 − BM25: ΔRecall +0,179, ΔFPR +0,0744). **H2 không được chấp nhận**:
CTAV 14 TP / 64 FP, F1 0,066 so với BM25 0,091 (ΔF1 −0,025 [−0,067; +0,014]); đạt vế FPR, không đạt vế F1 và vế
recall (−0,237). Nguyên nhân: 32 / 42 service (61,0% fault) không có ngưỡng `dev` p90 nên C3 hạ trọn 67 / 67 TP của
C1 ở đó (Phát hiện 11); ablation `c3_rolling_baseline` đạt 47 TP / 391 FP, F1 0,120 — chỉ là phân tích cơ chế.
**H3 đạt** (C3 đóng góp; xác nhận bỏ C2, C4; C5 +0 TP / +1 FP), **H4 đạt** (120 lần gọi: 0,034 so với 0,017).
V36 (a): H5 chính thức trên 78 cảnh báo `ctav_final_test_v1`, kèm dòng độ nhạy trên 438 cảnh báo C3-trượt.

M7 tóm tắt (QĐ-033): Rescue Score tính offline với A = cảnh báo CTAV; 147/147 tổ hợp khả thi, hợp 1.459 cửa
sổ chấm một lần (1,03 USD theo token). Quy tắc chọn η = (0; 0,4; 0,6), τ = 0,8 ⇒ công thức rút về 2 thành phần
(Λ_log không đóng góp); +2 TP / +16 FP, ΔF1 +0,001 [−0,014; +0,022], ΔFPR +0,0022 [+0,0011; +0,0034]
(Phát hiện 12: nút thắt ở judge, không ở cổng Rescue). H0–H5 **đã đăng ký 2026-11-14** ở cuối experiment-log
(QĐ-034): δ = 0,05; phương pháp chính = CTAV, C5 chỉ là một điểm ablation H3.

M6 tóm tắt (QĐ-031): CTAV đánh giá bằng replay verdict H0 đã cache (`py -m eval ctav`, 0 USD). H3 trên `val`
bỏ C4 (chạy C1 cho mọi candidate rẻ hơn và F1 cao hơn) và C2 (ΔFPR CI chạm 0). Cấu hình chốt
`eval/configs/ctav_final.yaml` = C1 + θ 0,80 + C3 (`dev` p90): F1 0,201 [0,138; 0,264] vs BM25 0,103,
FPR 0,007 vs 0,056, nhưng recall 0,139 < C1 0,263 (Phát hiện 10); 15 service không có ngưỡng `dev`
(Phát hiện 11; V31 (a): giữ cấu hình, C3-trượt là ablation bắt buộc ở M8 — QĐ-032).

M4 tóm tắt: H0 trên `val` tái lập **hiện tượng** (C1-paper − BM25: ΔRecall +0,100 [+0,052; +0,155],
ΔFPR +0,025 [+0,020; +0,031], McNemar có ý nghĩa; ΔF1 CI chứa 0) nhưng **không tái lập cơ chế**
(Phát hiện 7): C1-quota ≡ C1-paper; khác biệt do C1 chọn trace span sát t₀; mọi biến thể có judge F1
≈ detector-only. V24 → (b) đổi trục C2, C3, H1 sang độ gần thời gian / loại bằng chứng, giữ khung
CTAV (QĐ-027; GVHD đồng ý 2026-10-29).

M5 tóm tắt: H1 giữ một phần (QĐ-028). TRUE_ALERT tăng theo độ gần thời gian và cao hơn với trace, nhưng
chững lại từ 67% và tác động cả recall. Không chọn đặc trưng C2 từ H1; V28 (b): M6 chỉ quét θ trên verdict
đã cache, trọng tâm giảm FP sang C3 (QĐ-029).

---

## Mốc hiện tại: M13 (GĐ3 — Pha 1 / T1) — Khởi động GĐ3, trả nợ kỹ thuật & đóng gói lõi (`G-parity`)
## Mở 2026-12-09 (QĐ-052)

**Nhánh làm việc:** `phase3/m13-parity` (tách từ tag đóng băng GĐ2 **`gd2-final`** tại commit `77ab9da`; giữ nguyên `main` cho tới khi qua cổng `G-parity` và sẵn sàng gộp).
**Tài liệu đọc trước khi code M13:** `docs/phase3/01-lo-trinh-gd3.md` (đã đồng bộ với `KeHoach_ThucHien.tex`), `docs/review-2026-11-22-codebase.md` (danh sách nợ kỹ thuật), `docs/phase3/03-ke-hoach-ranh-gioi-luan-van-va-mvp.md`.
**Không được vi phạm:** 0 sửa `eval/results/` đã khóa của GĐ2; 0 thay đổi chữ ký 4 Protocol lõi; 0 gọi API LLM (`0` USD); **cổng chặn `G-parity` phải khớp 100% GĐ2**.

### Việc (Pha 1 / T1 — `01-lo-trinh-gd3.md` §M13)

| Mục tiêu / Việc | Đầu ra | Trạng thái |
|---|---|---|
| 1. Khóa sổ GĐ2 (`gd2-final` @ `77ab9da`), đóng M11–M12, đồng bộ `01-lo-trinh-gd3.md` theo `KeHoach_ThucHien.tex`, mở M13 (`QĐ-052`) | `M11`, `M12`, `01-lo-trinh-gd3.md`, `CURRENT-MILESTONE.md`, `experiment-log.md` | **Đã làm (2026-12-09)** |
| 2. Sửa bug điểm infeasible ở `eval/harness/rescue.py:186-211` (chỉ dựng `entry` cho điểm feasible) | Code sửa + unit test tái hiện điểm infeasible | **Đã làm (2026-12-09)** |
| 3. Thắt validation model ở `services/judge/registry.py` về đúng model đăng ký; bắt lỗi JSON ở `services/judge/backends.py:263` (trả về `manual_review` thay vì crash) | Code sửa + unit test | **Đã làm (2026-12-09)** |
| 4. Gỡ hardcode tham số (`services/api/readers.py`, `eval/harness/h1.py:318`, kiểm rà default trong `__init__` của detector/retrieval) → đọc từ config làm nguồn sự thật duy nhất | Config + code sạch hardcode | **Đã làm (2026-12-09)** |
| 5. Đồng bộ CLI `eval/__main__.py` (`ablation` vs `AGENTS.md`); xoá dead code `cross_modal` trong web types/tokens; thêm xử lý lỗi DB-down & `/health` cho `services/api/` | CLI & API sạch | **Đã làm (2026-12-09)** |
| 6. Đóng gói lõi (`packages/*`, `services/{retrieval,judge,rca_agent}`) thành package có phiên bản | `pyproject.toml` + `packages/core/__init__.py` (chờ gắn tag **`core-v1.0.0`**) | **Đã làm (2026-12-09)** |
| 7. **Kiểm cổng `G-parity`:** chạy full `pytest`, `mypy`, `ruff` và tái kiểm parity GĐ2 (`26/26`, `38/38`, `114/114`, fingerprint `b0c54fa68ef65535`) | `scripts/m13_verify_gd2_parity.py`, `docs/milestones/M13-khoi-dong-gd3-parity.md` | **Đã làm (2026-12-09)** |

**DoD M13 (`G-parity`):** `pytest`, `mypy`, `ruff` xanh; parity GĐ2 khớp 100% (`26/26`, `38/38`, `114/114`, fingerprint `b0c54fa68ef65535`); gói lõi cài đặt & import được sạch (`core-v1.0.0`); `0` USD API; báo cáo `docs/milestones/M13-*.md` đủ 4 phần.

**Ngân sách API M13:** `0` USD (ngưỡng dừng `1 USD`; mọi kiểm tra đọc cache).

### Vấn đề cần chốt cho GĐ3 (`P1–P6`)

| # | Vấn đề | Khuyến nghị | Chặn gì |
|---|---|---|---|
| ~~**P1**~~ | Ngày bắt đầu `T0` (20 tuần) theo lịch Khoa | **Đã chốt 2026-12-09:** GĐ3 bắt đầu **tháng 01/2027** (`T0 = 2027-01-04` → T20 `2027-05-23`) | Đã chốt |
| ~~**P2**~~ | Phần cứng chạy **OpenTelemetry Demo (Astronomy Shop)** + Redpanda + ClickHouse | **Đã đo 2026-12-09:** 12 CPU logic · 31,3 GB RAM · 306,7 GB ổ C trống · có sẵn `docker` & `kubectl` → chạy cục bộ đủ, không cần thuê VM | Đã chốt |
| **P3** | Nhà cung cấp cho LLM thứ hai *(nhánh mở rộng M17)* | Chọn model cùng hạng giá với `gemini-2.5-flash` | Chỉ chặn M17 (mở rộng) |
| **P4** | Ngân sách API GĐ3 dự kiến **18–30 USD** (chốt sau `G-data`) | Duyệt khung ngân sách và đặt spend cap AI Studio | Chặn từ Pha 3 (M16) |
| **P5** | Phản hồi GVHD về kế hoạch GĐ3 (`KeHoach_ThucHien.tex`) | Ghi nhận sau buổi bảo vệ GĐ2 | Không chặn M13 |
| **P6** | Người chấm mù thứ 2 độc lập cho T15–T16 (Cohen's κ) | Sắp xếp sớm từ Pha 2–3 | Chặn M21 |
| ~~V50~~–~~V52~~ | Chấm mù M11, SRS `seed=42`, ảnh Ch6 | **Đã đóng cùng M11–M12 (QĐ-051, QĐ-052, `77ab9da`)** | |
| V3 | Mốc bảo vệ GĐ2 (tuần 2027-02-08) — chạy demo từ tag `gd2-final` | Tổng duyệt demo lần 2 & slide trước ngày bảo vệ | Không chặn M13 |

---

## Ngân sách API (ghi 2026-10-29; số dư cập nhật 2026-11-14, QĐ-034)

**Credit còn lại (người dùng báo 2026-11-14, sau khi billing reset):** ≈ 1.000.000 đ ≈ **38 USD** (ước theo
≈ 26.000 đ/USD). Số 48 USD ghi 2026-10-29 không còn dùng. Đơn giá thực đo (QĐ-026, M5): ≈ 0,0014 USD / lần gọi theo token với prompt có 6 bằng chứng
(≈ 2.000 token vào / 310 ra); ≈ 0,0006 USD với prompt không bằng chứng; billing ≈ 1,14 × số theo token
(ngày 2026-10-28). Số dưới đây là **ước tính đã nhân 1,14, không phải số billing thật**: hệ số này chỉ
suy từ một lần đối chiếu, giá trong code và số dư credit chưa được đối chiếu (V26).

| Mốc | Phần tốn API | Ngân sách | Ngưỡng dừng |
|---|---|---|---|
| M5 (còn lại) | Xong: 753 lần gọi, 1,0093 USD **theo token** (billing thật chưa biết) | 1,5 USD | 3 USD |
| M6 | Xong: 0 lần gọi (replay cache H0, QĐ-031) | 2 USD | 4 USD — đổi prompt judge = lập lại ngân sách trước khi chạy |
| M7 | Xong phần Rescue: 1.459 lần gọi, 1,03 USD **theo token** (`m7_rescue_val_c1_v1`) | 4 USD | 6 USD |
| M8 | **Xong phần API** (`test` một lần, toàn bộ candidate — V27): **15,85 USD theo token** / 21.094 câu mới (`bm25` 8,87 + `c1_k0` 4,71 + `norag` 1,10 + `C5` 0,09 + `repeat` 1,08) | 18 USD | 20 USD (người dùng đã duyệt vượt ở QĐ-037) |
| M9 | **Xong: 178 lần gọi, 0,2772 USD theo token** (`val` 0,0436 / 26; `test` đăng ký 0,0495 / 38; độ nhạy 0,1841 / 114 — QĐ-041, QĐ-042) | 1 USD | 2 USD |
| M10–M12 | Xong: demo offline từ cache; đánh giá bằng người; đóng gói GĐ2 (`0` USD API) | 0 | 1 USD |
| **GĐ3: M13–M15** *(Pha 1–2)* | Không (`G-parity` & `G-stream` đọc cache) | `0` | `1 USD` |
| **GĐ3: M16** *(Pha 3)* | Judge trên testbed OpenTelemetry Demo `dev`/`val` | `4–8 USD` | `10 USD` |
| **GĐ3: M17** *(mở rộng)* | Judge 2 trên tập con `val` (chỉ khi đủ nguồn lực) | `2–4 USD` | `5 USD` |
| **GĐ3: M19** *(Pha 4, `G-test2`)* | Testbed `test` niêm phong (+ judge 2 nếu giữ) | `6–12 USD` | `15 USD` |
| **GĐ3: M20** *(Pha 4)* | Summarizer RCA nâng cấp | `< 1 USD` | `2 USD` |
| Dự phòng GĐ3 | Chạy lại do lỗi pipeline | `5 USD` | — |
| **Tổng dự kiến GĐ3 (chốt sau `G-data`)** | | **18–30 USD** *(Pha 1–2 = 0 USD)* | |

**Đã tiêu (ước tính theo token, không phải billing; không gồm request lỗi, retry, request bị ngắt):**
M4 ≈ 8,6 USD; M5 ≈ 9,48 USD / 6.988 lần gọi: 2026-10-29 ≈ 8,47 USD (`ref_flat` 1,77, `order_rev` 1,77,
`time_0/33/67` 0,80 / 0,75 / 0,76, `near_trace` 0,84, `near_log` 0,89, `neighbor_trace` 0,876 tính từ
`usage` trong cache), 2026-11-01 1,0093 USD (`neighbor_trace` 0,0016, `repeat` 1 0,5022, `repeat` 2 0,5056);
M7 ≈ 1,03 USD / 1.459 lần gọi; **M8 (hoàn tất 2026-11-16) = 15,8464 USD / 21.094 lần gọi mới trong cache**
(`h0_test_bm25_v1` 8,8715 / 13.699; `h0_test_c1_k0_v1` 4,7072 / 3.299; `h0_test_norag` `_v1 + _v2` 1,0976 / 3.287;
`m8_rescue_test_c1_v1` 0,0897 / 61; 4 run `repeat` 1,0804 / 748); **M9 (2026-11-16..17) = 0,2772 USD / 178 lần gọi**
(`rca_final_val_v1` 0,0436 / 26; `rca_final_test_v1` 0,0495 / 38; `rca_sens_test_c3rolling_v1` 0,1841 / 114; cache 40.429 dòng).

**Quy tắc (áp cho mọi mốc):**
1. Trước mỗi lần chạy có gọi API: ước số lần gọi mới (trừ phần trúng cache) × đơn giá theo **token của
   đúng loại prompt** — không dùng đơn giá của run khác loại (bài học QĐ-026).
2. Điều kiện / config mới: chạy thử một điều kiện trước, đọc `runtime.json` (`estimated_usd_by_tokens`),
   rồi mới chạy phần còn lại.
3. Một mốc chạm **ngưỡng dừng** ⇒ dừng, báo người dùng, không tự chạy tiếp.
4. Ghi chi phí thực của mỗi lần chạy vào experiment-log (QĐ của mốc) và cập nhật dòng "Đã tiêu" ở đây.
5. Người dùng đặt spend cap ở AI Studio ≈ 40 USD làm chốt chặn cuối.

---

## Ghi chú bàn giao — 2026-12-09 (khóa sổ GĐ2 tại `gd2-final`, mở GĐ3 Pha 1 / M13)

**Trạng thái:** Đã kéo commit `77ab9da` (bản nộp cuối `Internship2_HK262.pdf`), gắn tag đóng băng **`gd2-final`** tại `77ab9da` và tạo nhánh **`phase3/m13-parity`** (giữ `main` nguyên trạng GĐ2). Hoàn tất đóng sổ **M11–M12** (`docs/milestones/M11-danh-gia-nguoi.md`, `M12-dong-goi-gd2.md`, `docs/milestones/README.md`, `04-implementation-roadmap.md` §1), đồng bộ `docs/phase3/01-lo-trinh-gd3.md` khớp 100% với `KeHoach_ThucHien.tex` (OpenTelemetry Demo Astronomy Shop, `C3-Online` chống nhiễm bẩn + anomaly-aware reranking, Pre-LLM Evidence Gate 2 tín hiệu, RCA đa bước + trace lân cận + bỏ thiên lệch `cpu_contention`, 5 pha / 5 cổng `G-parity..G-test2`, chấm mù 2 người Cohen's κ), ghi **QĐ-052** vào `docs/experiment-log.md`. `0` lần gọi LLM, `0,0000` USD API.
**Việc đầu tiên phiên sau:** Thực hiện code **M13 (`G-parity`, 0 USD API)** trên nhánh `phase3/m13-parity` (việc 2–7 ở bảng trên: sửa `rescue.py:186-211`, thắt `registry.py` + `backends.py:263`, gỡ hardcode `readers.py`/`h1.py`/`__init__`, đồng bộ CLI `ablation` & bỏ `cross_modal`, đóng gói `pyproject.toml` + `core-v1.0.0`, kiểm parity GĐ2 `26/26`, `38/38`, `114/114` & `b0c54fa68ef65535`). Song song có thể đo RAM/CPU/disk máy để chốt **P2** trước M14.

## Ghi chú bàn giao — 2026-11-19 (M11-A xong, chờ người dùng chấm tay)

**Trạng thái:** M11 vẫn **Đang làm** (chưa đóng mốc; chờ người dùng chấm mù **V50**). Đã hoàn tất 100% việc kỹ thuật 0 USD của M11 (`P5` việc 1, 3, 5 + script chấm điểm việc 4 + nháp Chương 7; **QĐ-050**). `0` lần gọi LLM, `0,0000` USD API.
**Đã làm ở M11-A:**
- `scripts/m11_sample_incidents.py`: rút mẫu SRS không hoàn lại (`seed = 42`, `30 / 38` incident `test` của `rca_final_test_v1`) → xuất `eval/manual/diagnostic_quality.csv` (30 dòng mù, 15 dòng đầu = SRS hợp lệ `6 labelled / 7 no_fault / 2 ambiguous`), `.key.csv` và `eval/manual/README-diagnostic-quality.md` (32 dòng).
- `scripts/m11_score_diagnostic_quality.py`: sẵn sàng tính trung bình ± SD, CI 95% bootstrap, đối chiếu `.key.csv` và Cohen's $\kappa$ khi người dùng chấm xong.
- `scripts/m11_error_analysis.py` → `eval/results/m11_error_analysis_test_v1/{error_analysis.json,tables.md}`: phân tích toàn bộ **64 FP** CTAV (`31` collateral trùng lỗi downstream + `33` dao động đuôi dài bình thường; 100% ở `frontend`/`ts-travel-service`, neo `span > dev_p90`), **332 FN** CTAV (`122` detector + `128` judge `FALSE_POSITIVE` + `82` C3 gồm `67` thiếu `dev`, `3` thiếu thao tác gồm 2 `WARN` > 1.000 ms, `12` span dưới `p90`), và toàn bộ ca RCA sai (`9/17` tập đăng ký + `29/50` không cảnh báo; `38/48` dòng độ nhạy gồm `33` thiếu cảnh báo gốc + `5` lỗi xếp hạng đa service).
- Soạn `docs/drafts/ch7-phan-tich-ca-sai.md` (§7.3 Bảng 7.2, §7.4 Bảng 7.3, §7.5 Kết chương, 6 hạn chế §8.2.1), bản nháp `docs/milestones/M11-danh-gia-nguoi.md` (gồm tổng duyệt demo lần 1 từ `2af9480`, `538f8cc` và 4 tồn đọng), thêm `tests/test_m11.py`.
- Kiểm chứng: `py -m pytest tests/ -q` → `254 passed, 5 skipped` (5 test DB Docker bỏ qua do Docker tắt); `mypy` 43 file sạch; `ruff check` sạch trên code M11.
**Việc đầu tiên phiên sau (M11-B):** Sau khi người dùng duyệt `eval/manual/diagnostic_quality.ai_scores.csv` (bản nháp AI, 30/30 dòng), chép điểm sang `eval/manual/diagnostic_quality.csv`, chạy `scripts/m11_score_diagnostic_quality.py`, điền số vào `ch7-phan-tich-ca-sai.md` §7.4.4–§7.5, hoàn thiện `M11-danh-gia-nguoi.md`, đóng M11 sang **M12**.
**Còn chờ người dùng:** Duyệt bản nháp **V50** (`eval/manual/diagnostic_quality.ai_review.md` + `diagnostic_quality.ai_scores.csv`, tối thiểu soi 9 dòng dễ tranh cãi, không mở `.key.csv`); xác nhận **V51** (SRS `seed = 42`); chụp lại Hình 6.2–6.4 (**V52**, ở M12). ~~V35~~ đã xong 2026-11-22.

## Ghi chú bàn giao — 2026-11-17 (đóng M10, mở M11)

**Trạng thái:** Người dùng đã chốt kết quả và cho đóng M10 (**QĐ-049**): M10 **QUA** (sớm 54 ngày, `0` lần gọi API mới / `0,0000` USD cả mốc). M11 đã mở (`QĐ-049`); toàn bộ code + ảnh + tài liệu M10-D..E đã commit và push lên `origin/master`.
**Đã hoàn tất ở M10-D & M10-E (`fa80590` + commit đóng M10-E):**
- Chuyển 100% giao diện dashboard (`services/web/`) sang tiếng Anh; giữ `experiment_table.json` trên đĩa nguyên vẹn để bảo toàn kiểm khớp Ch5 (`ExperimentComparison.tsx` dịch nhãn và thập phân lúc hiển thị); rebuild `api` + `web`.
- Mở rộng `pipeline.py` hỗ trợ `input.ctav_config` + `input.variant`, sửa tie-break parity trong `check_parity`, thêm `DEMO_OFFLINE=1` xoá `GEMINI_API_KEY`/`GOOGLE_API_KEY`; nạp `pipeline_sens_test_v1` (`114/114` parity, `13.699` / `19.794` / `114`, E2E `10.646,898 ms`, `0` API).
- `scripts/m10_pick_demo_cases.py` (`seed=42`) xuất `eval/results/m10_demo_cases_v1/demo_cases.json`; kiểm trình duyệt thật 5 bước trên `http://localhost:5173` (`0` lỗi console, `0` request ngoài `localhost`) và lưu 5 ảnh vào `docs/drafts/figures/m10-*.png`.
- Soạn nháp Chương 6 (`docs/drafts/ch6-demo-platform.md`), tóm tắt gửi GVHD (`docs/drafts/2026-11-17-mail-gvhd-platform.md`, tác giả Nguyễn Văn Hoàng Khang), hoàn tất `docs/milestones/M10-platform.md` (4 phần + Phụ lục), cập nhật `docs/milestones/README.md`, `04-implementation-roadmap.md` §1 và `docs/experiment-log.md` (`QĐ-048`, `QĐ-049`).
- Kiểm tra cuối trước khi đóng M10: `npm.cmd --prefix services/web run check` (26/26 ok), `mypy` (43 file sạch), `ruff` sạch, `pytest tests/ -q` **`253 passed in 30.37s`** (`0` skipped).
**Việc đầu tiên phiên sau:** Làm **M11** theo prompt **P5** trong `docs/prompts/M8-M12-prompts.md` (`scripts/m11_sample_incidents.py` lấy mẫu 30 incident từ `rca_final_test_v1`, `seed = 42`, xuất `eval/manual/diagnostic_quality.csv` cho người dùng chấm mù tối thiểu 15 incident đầu; phân tích ca sai CTAV & RCA cho Ch7; tổng duyệt demo lần 1).
**Còn chờ người dùng:** ~~Sửa dòng H5 `"Chờ M9"` ở Bảng 5.18~~ (đã sửa 2026-11-18: H5 "Không được chấp nhận", cột `val` 2/4 vế); chấm `V35` (`eval/manual/context_precision_test_v1.csv`, 525 dòng, hạn trước M12); gửi mail `2026-11-17-mail-gvhd-platform.md` nếu muốn báo cáo Cô ngay.

## Ghi chú bàn giao — 2026-11-17 (xong M10-C.1, chờ M10-D)

**Trạng thái:** M10-C.1 hoàn tất (QĐ-047 bổ sung, 0 lần gọi API). Người dùng đã chốt **V48 mở lại → (b') kèm (a')** cho M10-D.
**Đã làm:**
- Sửa F1–F10 theo `M10-handoff.md` §7.2: bảng `eval/results/m10_experiment_table_v2/experiment_table.json` (`52.379` B) chuẩn hoá H1 `"partial"` / H5 4 vế Bảng 5.26 & thập phân dấu phẩy; hàm thuần `policySteps()` + thẻ C3 `"không áp dụng"` cho raw FP / bị chặn sớm; `_build_eval_row` đọc `cache_hit` thật & chạy `pipeline_val_v2` (**26/26**, E2E `5.764,165 ms`) và `pipeline_test_v2` (**38/38**, E2E `4.242,424 ms`, giữ nguyên `_v1`); `getAlert` truyền `?run_id=`; `Run.alert_count` + `<optgroup>` hộp chọn run + F7..F10.
- Kiểm chứng: `npm.cmd --prefix services/web run check` sạch (26/26 kiểm SSR + 4 ca `policySteps`); `py -m mypy packages services` sạch (43 file); `py -m ruff check services scripts/m10_experiment_table.py tests` sạch; `py -m pytest tests/ -q` **`249 passed in 28.75s`**. Rebuild container `api` & `web`, cả 4 container `healthy`; probe proxy `:5173` và `docker compose stop api` / `start api` (error state `502` trên API trong khi `/compare` vẫn `200`, phục hồi `{"status":"ok"}`).
- **Chưa kiểm:** thao tác click kiểm trực tiếp trên cửa sổ trình duyệt Chromium (subagent `browser` đã bị người dùng huỷ khi mở `/timeline`; khuyến nghị mở lại trong bước chụp ảnh M10-D).
**Việc đầu tiên phiên sau:** làm **M10-D** theo prompt `P4-D` (`scripts/m10_pick_demo_cases.py`, triển khai **V48 (b')** nạp `pipeline_sens_test_v1` parity `114/114` kèm nhãn `"dòng độ nhạy, không phải kết quả H5"`, `DEMO_OFFLINE`, mở trình duyệt thật & chụp `docs/drafts/figures/m10-*.png`).
**Còn chờ người dùng:** sửa dòng H5 `"Chờ M9"` ở Bảng 5.18 của `ch5-ket-qua-test.md`; V35 (chấm 525 dòng context precision, hạn trước M12).

## Ghi chú bàn giao — 2026-11-17 (review M10-C, mở M10-C.1)

**Trạng thái:** đã review code M10-A..C và mở dashboard thật. Kiểm tự động sạch, parity đúng, số TP / FP khớp M8; nhưng có
2 lỗi mức cao (bảng Experiment ghi H5 "đạt nhánh B" với một vế không có trong đăng ký, H1 "Bác bỏ" thay vì "giữ một phần")
và 4 lỗi mức trung bình. Phiên review không sửa code; chỉ thêm §7 vào `docs/prompts/M10-handoff.md` (danh sách F1..F11, DoD,
prompt P4-C1). 0 lần gọi API.
**Việc đầu tiên phiên sau:** prompt **P4-C1** trong `docs/prompts/M10-handoff.md` §7.6 (M10-C.1), trước M10-D.
**Còn chờ người dùng:** chốt lại **V48** (`M10-handoff.md` §7.3 — phương án (a) không dùng được trên dữ liệu thật); sửa dòng
H5 "Chờ M9" ở Bảng 5.18 của `ch5-ket-qua-test.md`; V35.

## Ghi chú bàn giao — 2026-11-17 (xong M10-C, chờ M10-D)

**Trạng thái:** M10-C hoàn tất (QĐ-047, 0 lần gọi API).
**Đã làm:**
- Viết `scripts/m10_experiment_table.py` sinh bảng thực nghiệm tĩnh `eval/results/m10_experiment_table_v1/experiment_table.json` và `services/web/src/data/experiment_table.json` (`52.004` B) từ 13 file JSON kết quả thật trong `eval/results/`, kiểm parity tự động với `tables.md` và `ch5-ket-qua-test.md`; thêm `tests/test_experiment_table.py`.
- Cập nhật frontend `services/web/`: `client.ts` mặc định dùng `httpSource` (`globalThis.__USE_MOCK__ = true` cho SSR smoke), `vite.config.ts` cấu hình proxy `/api` cho cả `server` và `preview`, `App.tsx`/`runContext.ts` giữ shell & hiện đúng `split`/`seed`, `Timeline.tsx` thêm tier/nguồn gốc/lý do policy C3 + phân trang 200/trang, `AlertDetail.tsx` thêm thẻ chính sách CTAV & badge `origin`/`d_G`/`Δt`/`duration_ms`, `IncidentDetail.tsx` xử lý `ground_truth_service === null` và `<Empty>`, `ExperimentComparison.tsx` hiển thị bảng tĩnh H0–H5, 5 phương pháp, H3+C5, đường cong ngân sách H4 và H5 RCA (`val`/`test`/`C3-trượt`).
- Tạo `infra/Dockerfile.web` và bật service `web` trong `docker-compose.yml` profile `dev`/`full` (cổng `5173`); cả 4 container (`web`, `api`, `clickhouse`, `postgres`) chạy `healthy`; probe `http://127.0.0.1:5173/`, `/api/health`, `/api/runs`, `/api/alerts/{id}`, `/api/incidents/{id}` đều `200 OK`.
- Kiểm chứng sau sửa code: `npm.cmd --prefix services/web run check` (exit 0), `npm.cmd --prefix services/web run build` (exit 0), `py -m mypy packages services` (43 file sạch), `py -m ruff check services scripts/m10_experiment_table.py tests` (sạch), `py -m pytest tests/ -q` (`248 passed in 22.92s`, `0` skipped).
**Việc đầu tiên phiên sau:** làm **M10-D** theo prompt P4-D trong `docs/prompts/M10-handoff.md` §6 (`scripts/m10_pick_demo_cases.py`, kiểm chứng chế độ offline `DEMO_OFFLINE` khi rút mạng, mở trình duyệt thật kiểm tra 4 màn hình & kịch bản `08` §6, chụp ảnh vào `docs/drafts/figures/`).
**Còn chờ người dùng:** V35 (chấm 525 dòng context precision, hạn trước M12).

## Ghi chú bàn giao — 2026-11-17 (xong M10-B, chờ M10-C)

**Trạng thái:** M10-B hoàn tất (QĐ-046, 0 lần gọi API).
**Đã làm:**
- Thêm 6 trường policy CTAV (`raw_verdict`, `routing_tier`, `evidence_origin`, `threshold_applied`, `downgraded_by_gating`, `downgraded_by_anchoring`) vào `services/web/src/api/types.ts` + cập nhật `services/web/src/mock/fixtures.ts`; `npm run check` sạch.
- Viết `services/api/{main,readers,schemas}.py` phục vụ 7 endpoint chỉ đọc tại `/` và `/api`. Thời gian thực đo `GET /alerts?run_id=pipeline_test_v1` (13.699 dòng): `0,561 s` (`<= 1,0 s`) ⇒ giữ mặc định `limit = None`, vẫn có `limit`/`offset` tuỳ chọn.
- Tạo `infra/Dockerfile.api`, bật service `api` trong `docker-compose.yml`; container `internship1-api-1` đang `healthy` ở cổng `8000` (cùng `clickhouse` và `postgres`), probe HTTP trực tiếp cả 7 endpoint đều `200 OK`.
- Viết `tests/test_api.py`: kiểm tra ca thật (`pipeline_val_v1`, `pipeline_test_v1`), ca `404`, ca run rỗng (`200 []`) và test hợp đồng khoá JSON ⊇ interface `types.ts`.
**Việc đầu tiên phiên sau:** làm **M10-C** theo prompt P4-C trong `docs/prompts/M10-handoff.md` §6 (`VITE_DATA_SOURCE=http` trên 4 màn hình, hiện nguồn gốc bằng chứng & lý do policy ở `AlertDetail`, loading/empty/error, bảng tĩnh `ExperimentComparison` từ `scripts/m10_experiment_table.py`, bật service `web` trong `docker-compose.yml`).
**Còn chờ người dùng:** V35 (chấm 525 dòng context precision, hạn trước M12).

## Ghi chú bàn giao — 2026-11-17 (xong M10-A, chờ M10-B)

**Trạng thái:** M10-A hoàn tất (QĐ-045, 0 lần gọi API). Người dùng đã chốt V45 → (b), V47 → (a), V48 → (a) kèm (b) dự phòng, V49 → (a).
**Đã làm:** viết `services/rca_agent/pipeline.py` và `tests/test_pipeline.py`; chạy `pipeline_val_v1` (`val`) và `pipeline_test_v1` (`test`) với dấu vân tay `b0c54fa68ef65535`:
- ClickHouse `fact_alert_evaluation`: `5.677` (`val`, 80 `TRUE_ALERT`) và `13.699` (`test`, 78 `TRUE_ALERT`); `fact_retrieval_trace`: `7.716` (`val`) và `19.794` (`test`, lưu thêm `content` trong `debug_json`).
- PostgreSQL: `26` incident + `26` report (`pipeline_val_v1`) và `38` incident + `38` report (`pipeline_test_v1`), 0 rejected.
- Parity so với `rca_final_{val,test}_v1`: **26/26** (`val`) và **38/38** (`test`) ở `alert_ids`, thứ hạng `level1`/`baseline` và hash JSON `DiagnosticReport`.
- Độ trễ replay từ cache (`runtime.json`): E2E `5.031,03 ms` (`val`), `4.313,077 ms` (`test`); `100%` cache hit (`26/26`, `38/38`), `0` gọi API.
**Việc đầu tiên phiên sau:** làm **M10-B** theo prompt P4-B trong `docs/prompts/M10-handoff.md` §6 (`services/api`, `types.ts`/`fixtures.ts`, `infra/Dockerfile.api`, `docker-compose.yml`, `tests/test_api.py`).
**Còn chờ người dùng:** V35 (chấm 525 dòng context precision, hạn trước M12).

## Ghi chú bàn giao — 2026-11-17 (bàn giao M10, chia mốc con)

**Trạng thái:** M10 đã chia thành 5 mốc con M10-A..E, mỗi mốc con có cổng chặn, QĐ dành sẵn và prompt dán được
(`docs/prompts/M10-handoff.md`). Phiên này chỉ đọc repo, kiểm DB, viết tài liệu; chưa viết code M10, 0 lần gọi API.
**Kiểm thực tế:** Docker `clickhouse`, `postgres` đang chạy; PostgreSQL có 4 run RCA (26 / 38 / 26 / 114 incident, đủ báo cáo);
ClickHouse `fact_alert_evaluation` **chỉ có 3 run smoke** — verdict CTAV `val` / `test` mới nằm ở
`eval/results/ctav_final_{val,test}_v1/judged.jsonl` (5.677 / 13.699 candidate, đã có trường policy). `types.ts` thiếu trường
policy CTAV; `services/api` chưa có code; `services/web` chuyển sang API thật bằng `VITE_DATA_SOURCE=http`.
**Việc đầu tiên phiên sau:** prompt P4-A trong `docs/prompts/M10-handoff.md` §6.
**Còn chờ người dùng:** V48 (trước M10-D); V45; V35.

## Ghi chú bàn giao — 2026-11-17 (đóng M9, mở M10)

**Trạng thái:** người dùng đã xem kết quả M9 và chốt đóng mốc (QĐ-043): M9 **QUA — H5 không được chấp nhận**. M10 mở; phiên
này chỉ sửa tài liệu để đóng / mở mốc, chưa viết code M10, 0 lần gọi API.
**Việc đầu tiên phiên sau:** M10 việc 1 theo prompt P4 — `services/rca_agent/pipeline.py`, dựng trên `val`, rồi kiểm parity
với 38 incident của `rca_final_test_v1`. Bật Docker trước (`docker compose --profile dev up -d`).
**Còn chờ người dùng:** V45 (trình bày H5 không đạt); V35 (chấm 525 dòng context precision, hạn trước M12).

## Ghi chú bàn giao — 2026-11-17 (M9-B xong, M9 chờ người dùng xem)

**Trạng thái:** người dùng cho chạy M9-B (V44 (a)). M9 xong mọi việc 1–11; báo cáo `docs/milestones/M9-rca.md` đủ 4
phần; §5.9 đã thêm vào `docs/drafts/ch5-ket-qua-test.md`; QĐ-042. **Chưa chuyển file này sang M10**: chờ người dùng xem
báo cáo M9 và chốt V46 (đóng M9), V45 (cách trình bày H5 không đạt).
**Commit:** `7ebe57a` (hai config `test`, trước khi chạy) → commit kết quả `test` + tài liệu. Chưa push.
`eval/configs/rca_final.yaml` không bị sửa sau `77786ec`; không có biến thể nào khác chạy trên `test`.
**Số `test` (con số đăng ký):** Hit@1 = Hit@3 = 8 / 17 = 0,471 [0,235; 0,706], bằng baseline; ΔHit@1 0,000; ARR cascade
không tính được (0 lỗi cascade); ARR chung 0,513 [0,362; 0,626]; JSON valid rate 38 / 38. **H5 không được chấp nhận.**
Độ nhạy (438 cảnh báo, ngoài bản đăng ký): Hit@1 0,208 / baseline 0,229; Hit@3 0,313; ARR cascade 0,704.
**Chi phí M9:** 178 lần gọi, 0,2772 USD theo token (ngân sách 1 USD).
**Kiểm:** 239 test qua (gồm `tests/test_storage.py` và test ghi PostgreSQL thật); `mypy packages services` sạch;
`ruff` chỉ còn E402 cũ ở `scripts/`. Chưa ai đọc nội dung các báo cáo chẩn đoán (M11); chưa đo E2E latency (M10).
**Việc đầu tiên phiên sau:** người dùng xem `docs/milestones/M9-rca.md` (mục 1B, §3), chốt V45, V46 ⇒ đóng M9, cập
nhật `04` §1, mở M10 (prompt P4). M10 phải tái lập đúng 38 incident của `rca_final_test_v1` (QĐ-042). Docker cần bật
(`docker compose --profile dev up -d`); PostgreSQL đang giữ 4 run RCA (2 `val`, 2 `test`).

## Ghi chú bàn giao — 2026-11-16 (M9-A xong, chờ M9-B)

**Trạng thái:** M9-A việc 1–7 xong (QĐ-040, QĐ-041; bản nháp `docs/milestones/M9-rca.md`, `docs/drafts/ch5-rca-val.md`).
Phiên này không đọc, không chạy, không tạo gì thuộc `test`. Commit: `e455004` (code + quy tắc chọn, trước số `val`) →
`77786ec` (**chỉ** `eval/configs/rca_final.yaml`) → commit kết quả + tài liệu. Chưa push.
**Cấu hình chốt (`rca_final.yaml`, dấu vân tay phương pháp `b0c54fa68ef65535`):** `T_group` 180 s; mức 1 với dấu hiệu
`alert`, đệm 60 s; cascade = lần tiêm lỗi có cảnh báo ở ≥ 2 service; summarizer `gemini-2.5-flash`, prompt
`rca-summary-v1` (`8c1d50e6ba757ee6`), `max_evidence` 12, `require_evidence`; bootstrap 1.000 mẫu, seed 42.
**Số `val`:** 80 cảnh báo → 26 incident (11 có nhãn, 1 `ambiguous`, 14 không ứng với lỗi); Hit@1 = Hit@3 = 7 / 11 = 0,636
[0,364; 0,909], **bằng baseline** (ΔHit@1 0,000 [0,000; 0,000]: 25 / 26 incident chỉ có một service); Hit@1 trên mọi
lần tiêm lỗi 6 / 30; ARR 0,675 [0,600; 0,730] chung, 0,667 cascade (1 lần tiêm lỗi), **0,250 [0,000; 0,500] trên
`network_delay` — DoD ≥ 0,30 không đạt** (chỉ 3 / 9 lần tiêm có cảnh báo, 4 cảnh báo → 3 incident là trần);
JSON valid rate 26 / 26 = 1,000. Chi phí 0,0436 USD theo token (26 lần gọi).
**Kiểm:** 239 test qua (gồm `tests/test_storage.py` và test ghi PostgreSQL thật — Docker đang bật); `mypy packages
services` sạch; `ruff` chỉ còn E402 cũ ở `scripts/`.
**Chưa làm / chưa kiểm:** mức 2 (cắt, QĐ-037); chưa có ai đọc nội dung 26 báo cáo (M11); `packages/storage/README.md`
vẫn ghi "PostgreSQL client chưa có" (ngoài vùng file P2 — code ghi nằm ở `services/rca_agent/store.py`, V42); chưa đo
E2E latency đúng nghĩa (M10; số 2,64 s / incident ở QĐ-041 chỉ là định vị + một lần gọi LLM).
**Chờ người dùng trước M9-B:** V40 (định nghĩa cascade ≥ 2 service), V44 (đồng ý sang M9-B dù DoD ARR `network_delay`
không đạt trên `val`); V41–V43 không chặn (báo cáo M9 §3).
**Việc đầu tiên phiên M9-B (prompt P3):** bật Docker; tạo `eval/configs/rca_final_test.yaml` = `rca_final.yaml` chỉ đổi
`split: test`, thêm `h5_test: true`, `input.alerts_run` / `input.evidence_run` sang run `test`, `run_id`; in diff, commit,
chạy một lần, kiểm harness in `method fingerprint b0c54fa68ef65535`. Dòng độ nhạy V36 (a): cùng tham số với
`input: {ctav_config: ..., variant: c3_rolling_baseline, evidence_run: ...}` và `run_id` riêng (đường này đã kiểm trên
`val`: 289 cảnh báo = TP + FP của `ctav.json`). Harness tự ước chi phí và dừng nếu vượt 1 USD.

## Ghi chú bàn giao — 2026-11-16 (đóng M8, mở M9)

**Trạng thái:** người dùng đã xem báo cáo M8 và chốt **V36 (a)** ⇒ M8 đóng, M9 mở (QĐ-039). Phiên này chỉ sửa tài
liệu (experiment-log, báo cáo M8, file này, `04` §1, `milestones/README.md`); chưa viết code M9, 0 lần gọi API.
Code RCA hiện có: `services/rca_agent/grouping.py` + `tests/test_grouping.py`; chưa có `propagation.py`,
`summarizer.py`, harness `eval/harness/rca*.py`, lệnh con `py -m eval rca`.
**Việc đầu tiên phiên sau:** bật Docker, chạy M9-A theo prompt P2 (`docs/prompts/M8-M12-prompts.md`; điều kiện
"M8 xong phần API" đã đạt nên summarizer được gọi Gemini thật, ngân sách 1 USD). Không chạm `test` trước khi
`eval/configs/rca_final.yaml` được commit riêng.
**Còn chờ người dùng:** V35 (chấm 525 dòng context precision, hạn trước M12); mail GVHD
`docs/drafts/2026-11-16-mail-gvhd-gtest.md` mới soạn, chưa ghi nhận đã gửi.

## Ghi chú bàn giao — hoàn tất M8 ngày 2026-11-16 (**M8: xong phần API**)

**Trạng thái:**
- **M8: xong phần API** (cache `data/llm_cache/gemini.jsonl` đạt 40.251 dòng = +1.179 dòng trong phiên này, **0 lỗi judge** ở tất cả các run). Phiên M9 đã được gỡ khóa hoàn toàn để gọi Gemini thật trong ngân sách M9 (1 USD).
- **Toàn bộ việc 1–10 của M8 đã xong (QĐ-038):** `h0_test_norag_v2` (370 gọi mới = 0,12 USD), 3 bản `_b120_v1` (0 USD, khớp 100% đường ngân sách), `ctav_final_test_v1` + `m8_finding11_{test,val}_v1` (0 USD), chuỗi C5 một điểm `m8_rescue_*_test_v1` (61 gọi mới = 0,09 USD; +0 TP, +1 FP), 4 run tuần tự `h0_test_{bm25,c1_k0}_rep{1,2}_v1` (748 gọi mới = 1,08 USD; đồng thuận 99,0% và 99,5%), `h0_test_compare_{bm25ref,c1ref}_v1` + `m8_test_tables_v1`, mẫu mù `eval/manual/context_precision_test_v1.csv` + hướng dẫn, hoàn tất `docs/drafts/ch5-ket-qua-test.md` (§5.7.1–§5.8.6), báo cáo `docs/milestones/M8-g-test.md` và mail GVHD `docs/drafts/2026-11-16-mail-gvhd-gtest.md`.
- **Chi phí phiên:** 1.179 câu mới = **1,2940 USD theo token** (≈ 35–44k đ trên số dư ≈ 300k đ của tháng). Tổng toàn mốc M8 = **15,8464 USD theo token** / 21.094 câu mới.
- **Việc đầu tiên phiên sau:** Người dùng xem báo cáo `docs/milestones/M8-g-test.md`, chốt **V36** (báo kèm dòng độ nhạy `c3_rolling_baseline` cho H5 ở M9-B hay không) ⇒ chính thức chuyển `CURRENT-MILESTONE.md` sang **M9 (RCA Agent: `grouping.py`, `propagation.py` mức 1, `summarizer.py`)**.

## Ghi chú bàn giao — kiểm kê 2026-11-16 (M8 đang làm)

**Trạng thái thực tế sau phiên 2026-11-14 (`da2bb91`..`4f736aa`, QĐ-037):**
- **Đã xong:** `h0_test_bm25_v1` (8,87 USD, `da2bb91`), `h0_test_c1_k0_v1` (3.299 gọi mới, 4,71 USD, `0c7689e`), `m8_anchor_features_test_v1` (90,9 s, 0 USD, `cb191d5`), bản nháp §5.7.1–5.7.3 ở `docs/drafts/ch5-ket-qua-test.md` (**H0 đạt cả 4 vế trên `test`**), và các dàn ý luận văn (`759fb2f`, `7198e2d`, `4f736aa`).
- **Đang dở:** `h0_test_norag_v1` bị ngắt lúc 16:18 ngày 2026-11-14; không còn tiến trình Python nào đang chạy. Thư mục `eval/results/h0_test_norag_v1/` đang rỗng (giữ nguyên, không ghi đè). Trong `data/llm_cache/gemini.jsonl` (39.072 dòng) đã lưu **2.917 / 3.287** câu mới của `norag` (0,97 USD theo token), chỉ còn **370 lần gọi API** (≈ 0,12 USD).
- **Chưa xong phần API** (phiên song song như M9-A vẫn phải dùng backend `mock` cho tới khi xong `norag_v2`, C5 một điểm và `repeat` ×4).
- **Quyết định người dùng chốt 2026-11-16 (QĐ-037):** V30 → (c) (M6 **QUA**); V35 → (a) (không chặn); V29 người dùng tự giải quyết; xác nhận 2 thiết kế Rescue M7/M8 ($A$ = cảnh báo CTAV không lan truyền dây chuyền, file `eval/results/m7_rescue_features_<split>_v1/rescue_features.parquet`); đồng ý 3 lựa chọn rút ngắn đường găng M8–M12 (chạy song song các làn, H5 tính ở M9-B + M10 parity, cắt `propagation` mức 2 / `ExperimentComparison` bảng tĩnh / M11 chấm tối thiểu 15/30 incident).
- **Ngân sách:** đã tiêu tại M8 **14,55 USD theo token**; phần gọi API còn lại ước **≈ 1,2–1,5 USD theo token** (tổng ≈ 15,8–16,0 USD theo token; người dùng đã duyệt chạy tiếp dù quy đổi billing có thể vượt ngưỡng dừng 20 USD).
- **Thứ tự chạy tiếp phiên sau (theo `P1b` trong `docs/prompts/M8-M12-prompts.md`):**
  1. Đổi `run_id` trong `eval/configs/h0_test_norag.yaml` sang `h0_test_norag_v2` → `py -m eval run --config eval/configs/h0_test_norag.yaml` (chỉ hỏi nốt 370 câu, giữ nguyên `_v1` rỗng).
  2. `py -m eval ctav --config eval/configs/ctav_final_test.yaml` + `py scripts/m8_finding11.py` (0 USD) + ba bản `h0_test_{bm25,c1_k0,norag}_b120.yaml` (0 USD, 100% cache sau `norag_v2`).
  3. C5 một điểm (`m8_rescue_features_test.yaml`, `m8_rescue_plan_test.yaml`, `m8_rescue_test_c1.yaml`, `m8_anchor_features_rescue_test.yaml`, `m8_rescue_test.yaml`).
  4. `repeat` ×4 (`h0_test_{bm25,c1_k0}_rep{1,2}.yaml`) → ghi dòng `"M8: xong phần API"` vào đây.
  5. `py -m eval compare` + `py scripts/m8_tables.py` + `py scripts/m8_context_precision_sample.py` → hoàn tất `docs/drafts/ch5-ket-qua-test.md`, viết `docs/milestones/M8-g-test.md` và `docs/drafts/<ngày>-mail-gvhd-gtest.md`.

## Ghi chú bàn giao — phiên 2026-11-14 (đóng M7, mở M8)

**Trạng thái:** người dùng báo đã gửi GVHD (V29), chốt V33 (a), V34 (b), V27 toàn bộ, V26 đóng (QĐ-034). Mục
đăng ký H0–H5 commit riêng `be2b985` trước mọi lệnh chạm `test`. M7 đóng, M8 mở.
**Việc đang làm:** M8 việc 1–3 (xem danh sách trên).
**Cập nhật 15:45:** BM25 xong (8,87 USD theo token). `h0_test_c1_k0_v1` đang chạy (tiến trình sống sót qua lần phiên bị ngắt 15:40 —
không chạy lại). Chuỗi nền 1: chờ C1 → `h0_test_norag` → `m8_anchor_features_test` → `ctav_final_test` → `m8_finding11_test_v1` →
`h0_test_compare_v1`, `h0_test_compare_c1ref_v1` → `m8_test_tables_v1`. Chuỗi 2 (chạy sau chuỗi 1): C5 một điểm → `repeat` ×4 →
`m8_test_tables_v2` → mẫu context precision → ba bản `_b120`. **Chưa xong phần API** (phiên khác vẫn dùng backend `mock`).
**Ngân sách:** người dùng báo đã tốn ≈ 300.000 đ sau BM25 (≈ 28.000–33.800 đ cho mỗi USD theo token, tùy thời điểm đọc); dự phóng cả
M8 440–570 nghìn đ, có thể vượt ngưỡng dừng 20 USD (≈ 520 nghìn đ). **Người dùng đồng ý chạy tiếp `repeat` và C5 dù vượt ngưỡng**
(2026-11-14, ghi lại ở QĐ-037 cùng kết quả).

## Ghi chú bàn giao — phiên 2026-11-11 (tiếp, M7)

**Trạng thái:** M7 việc 1–2 xong (QĐ-033, báo cáo `docs/milestones/M7-rescue-dang-ky.md`); bản nháp đăng ký
H0–H5 cuối experiment-log, commit riêng. 1,03 USD theo token. Test, mypy sạch; ruff chỉ còn E402 cũ ở `scripts/`.
**Việc đầu tiên phiên sau:** người dùng báo GVHD (V29), chốt V33, V34 ⇒ sửa bản nháp thành "ĐÃ ĐĂNG KÝ",
commit riêng, đóng M7, mở M8. Không chạm `test` trước đó.

## Ghi chú bàn giao — phiên 2026-11-11

**Trạng thái:** người dùng chốt V31 (a), V32 (a) (QĐ-032) ⇒ đóng M6, mở M7. V30 chờ xác nhận (không chặn).
**Việc đầu tiên phiên sau:** M7 việc 1–2 (Rescue, không cần chờ GVHD). Đăng ký giả thuyết (việc 3) chờ V29.

## Ghi chú bàn giao — phiên 2026-11-01 (tiếp, M6)

**Trạng thái:** M6 xong mọi việc (QĐ-031, báo cáo `docs/milestones/M6-ctav.md`), chờ người dùng xem. Chạy tự
động nên V30 do agent tự quyết. 0 USD. Test: 179 pass; mypy sạch; ruff chỉ còn E402 cũ ở `scripts/`.
**Việc đầu tiên phiên sau:** người dùng xác nhận V30, chốt V31, V32, báo GVHD (V29) ⇒ mở M7.

## Ghi chú bàn giao — phiên 2026-11-01

**Trạng thái:** M5 đóng (QĐ-028, QĐ-029, `h1_val_analysis_v2`): H1 giữ một phần, V28 (b). M6 đã mở,
M6 việc 1 dừng ở QĐ-030: baseline `dev` phủ ≈ 32% span trên `val`, chờ V30. Đính chính M4 (JSON bị cắt
1/5.677) đã ghi ở QĐ-028.
**Việc đầu tiên phiên sau:** hỏi V30, kết quả báo GVHD (V29) và số billing cho V26. Không làm M6 việc 2
trước khi có V30.

## Ghi chú bàn giao — phiên 2026-10-29

**Trạng thái:** V24 chốt (b), GVHD đồng ý ⇒ M4 QUA; M5 mở. Code H1 (`eval/harness/h1.py`,
`scripts/h1.py`, `tests/test_h1.py`, `eval/configs/h1_val.yaml`), mẫu `eval/samples/h1_val_v1.json.gz`
và 8 run `eval/results/h1_val_*` **chưa commit**. Người dùng bảo dừng giữa lúc chạy `neighbor_trace`.
Sơ bộ: `ref_flat` − `ref` trên normal +0,020 [+0,001; +0,042], McNemar p = 0,06 (điểm hiển thị gần như
không đổi hành vi judge). Cần sửa ghi chép M4: lỗi duy nhất ở `h0_val_c1_k0_v1` là **JSON bị cắt
(1/5.677)**, không phải lỗi mạng; V21 (a) vẫn đủ.
**Việc đầu tiên phiên sau:** hỏi người dùng có chạy tiếp không; nếu có: `neighbor_trace` →
`repeat` 1, 2 (`--subset 200`) → `py scripts/h1.py analyze` → báo cáo M5, QĐ-028, commit.

## Ghi chú bàn giao — phiên 2026-10-28

**Trạng thái:** M4 xong mọi việc, chờ **V24** để đóng. H0 chạy xong (9 run + 2 compare + `h0_val_evidence_diff_v1`); nháp chương `docs/drafts/chuong-bai-toan.md`.
**Commit:** `1b04c88` (ghi chú bàn giao 10-20). Kết quả H0, sửa retry, script `h0_evidence_diff.py`, nháp chương: xem `git log` (chưa push).
**Sự cố:** `h0_val_bm25_v2` sập do `TimeoutError` khi đọc response không được retry ⇒ sửa `_post_json_with_retry` (bắt `OSError` + `HTTPException`), test mới; BM25 chạy lại `_v3`. Thư mục `_v1`, `_v2` rỗng, để nguyên.
Test: 150 pass. Chi phí phiên: ≈ 4,4 USD theo token (4.808 lần gọi), billing người dùng báo 5 USD / ≈ 8k request — chưa đối chiếu (QĐ-026); M4 ≈ 8,6 USD theo token. Cache Gemini 10.710 entry (không commit — giữ file).
**Việc đầu tiên phiên sau:** người dùng chốt V24 (báo cáo M4 §3); nếu (b) ⇒ QĐ-027, sửa `08` §2/§4/§5 + mô tả M5–M6 trong `04`, cập nhật mục 5–6 nháp chương, đóng M4.

## Ghi chú bàn giao — phiên 2026-10-20

**Trạng thái:** M4 đã mở; nháp báo cáo `docs/milestones/M4-h0.md`. V16 (b) và V17 (a) đã cài, test, đo (QĐ-022, kèm bảng phương án dự
phòng). V19, V20 đã chốt (QĐ-023); V18 đã chốt (a): `k_graph = 1` (QĐ-024, `m4_kgraph_val_k*_v1`); ablation α/β/γ xong (QĐ-025); code H0 xong (QĐ-026), run H0 đang chờ V23. Docker `--profile dev` cần chạy cho `tests/test_storage.py`.
**Commit:** `20fe298` (M4 tới V18, QĐ-022..024) · `4695008` (ghi hash) · `59012f4` (ablation, QĐ-025) · `a351ca5` (chuẩn bị H0, QĐ-026). Chưa push.
Test: 148 pass (gồm `test_compare`, `test_fusion_ablation`, `test_storage`, `test_window_index`, `test_kgraph_select`).
Chi phí API phiên 2026-10-20 ≈ 4,2 USD: ≈ 1,2 USD trước H0 (probe 5 lần, smoke 3.8 ≈ 0,315, 3.6 ≈ 0,33, V20: 2.5 ≈ 0,23, 3.8 ≈ 0,33) + ≈ 3,0 USD cho `h0_val_bm25_v1` (4.722 lần gọi, dừng vì spend cap); quét V18 và ablation dùng judge mock / không gọi LLM (0 USD).
Cache Gemini `data/llm_cache/gemini.jsonl`: 5.903 entry (không commit — giữ file này, H0 chạy tiếp từ đây).
**Việc đầu tiên phiên sau:** kiểm tra API hết 429 (spend cap đúng project của `GEMINI_API_KEY`), rồi chạy H0 theo "Lệnh tái lập M4" bên dưới.
Config mới: `m4_c1_vec_smoke.yaml` (V17, judge mock), `m4_judge_g36_smoke.yaml`,
`m4_judge_g38_smoke.yaml`, `m4_v20_g25_smoke.yaml`, `m4_v20_g38_smoke.yaml`, `m4_kgraph_val_k{0..3}.yaml` (V18, judge mock). Đo retrieval: `py scripts/retrieval_bench.py run --config ... --name ... --set k_graph=1`.
Chọn k: `scripts/kgraph_select.py` + `eval/harness/kgraph.py`.
Ablation α/β/γ (QĐ-025, 0 USD): `scripts/fusion_ablation.py` + `eval/harness/fusion_ablation.py`, config `m4_fusion_ablation_val.yaml` (lưới bước 0,25 — tôi chọn, chưa hỏi), kết quả `eval/results/m4_fusion_ablation_val_v1/`. C1 tách `build_pool`/`top_events`/`reweighted` (refactor thuần, có test).
H0 (QĐ-026): retrieval `none` (`services/retrieval/no_retrieval.py`), `py -m eval compare` (`eval/harness/compare.py`), 9 config `eval/configs/h0_val_*.yaml`. `h0_val_bm25_v1/` (spend cap) và `_v2/` (timeout, 2026-10-28) là thư mục rỗng do run dừng — để nguyên (không ghi đè), run tiếp là `_v3`.

## Ghi chú bàn giao — dừng phiên 2026-10-19

**Trạng thái:** M0–M3 đã đóng; M4 chưa mở. Phiên kế tiếp bắt đầu bằng việc người dùng chốt
**V16** (C1-quota hay giữ đúng paper) và **V17** (tăng tốc C1) — xem bảng trên và
`docs/milestones/M3-graph-c1-gpaper.md` §3. Không viết code M4 trước khi có hai quyết định này.

**Commit của phiên 2026-10-19** (theo thứ tự): `7dbb07f` M1 việc 2–5 (QĐ-016) · `48b2284`,
`b3d1761`, `a688a8a` M2 (QĐ-017, QĐ-018) · `cc3a595` judge song song (QĐ-019) · `aa859f0`
khảo sát M3 (QĐ-020) · `5595e61` M3 (QĐ-021) · commit bàn giao này.

**Báo cáo cột mốc cần đọc:** `docs/milestones/M1-detector-bm25-judge.md`,
`M2-harness-gport.md`, `M3-graph-c1-gpaper.md`.

**Bốn phát hiện quan trọng cho luận văn** (đã ghi trong experiment-log):
1. QĐ-016/017 — Nezha chỉ có log/trace quanh lần tiêm lỗi (100% fault, ~25% normal có); kho
   bằng chứng của paper còn lọc theo nhãn ⇒ chỉ số chính GĐ2 tính trên cửa sổ có telemetry.
2. QĐ-020 — 80% bằng chứng topology của paper lệch thời gian > 8 phút; 100% normal có bằng chứng.
3. QĐ-021 — C1 đúng paper trên dữ liệu đầy đủ chọn 0 bằng chứng lân cận (V16).
4. QĐ-016/019/021 — Gemini chép `anomaly_score` làm confidence khi thiếu bằng chứng (83% ở
   paper); `gemini-2.5-flash` trên prompt GĐ2 chỉ 1/196.

**Ghi nhớ kỹ thuật:**
- Judge GĐ2 = `gemini-2.5-flash` (`JUDGE_MODEL`); flash-lite chỉ cho G-paper (`PAPER_MODEL`).
  Run dừng nếu `modelVersion` lệch (một số id 3.x bị API chuyển ngầm).
- Harness: `py -m eval run --config X`; judge song song 8 worker, 200 lần gọi/phút (Tier 1).
  Lỗi judge ⇒ `runtime.json.judge_errors`; chạy lại với run_id mới chỉ hỏi lại câu lỗi.
- Cache Gemini GĐ2: `data/llm_cache/gemini.jsonl` (397 entry, không commit — giữ file này).
  Dump GĐ1: `data/gd1_parity/` (tạo lại bằng `scripts/dump_gd1_prompts.py`).
- Chi phí API của phiên: ≈ 0,30 USD (smoke M1 5 lần, thử model 5 lần, smoke flash-lite 196 lần
  ≈ 0,056, smoke flash 197 lần ≈ 0,23).
- Docker `clickhouse`, `postgres` đang chạy; volume mới cần `py scripts/apply_clickhouse_migrations.py`.
- Khi sửa file bằng script: heredoc `py - <<'EOF'` làm hỏng chuỗi chứa ký tự xuống dòng thoát (backslash-n) — viết script ra file riêng rồi chạy.
- V17 gợi ý: nút thắt là BM25 thuần Python trên pool trung vị ~147 nghìn event/truy vấn.

---

## Lệnh tái lập M4 (tới nay)

```bash
py -m eval run --config eval/configs/m4_c1_vec_smoke.yaml          # V17, run_id mới
py -m eval run --config eval/configs/m4_v20_g25_smoke.yaml         # V20, cần GEMINI_API_KEY
py -m eval run --config eval/configs/m4_kgraph_val_k0.yaml         # V18: k0..k3, ~8 phút/run
py scripts/kgraph_select.py --runs 0=m4_kgraph_val_k0_v1,1=m4_kgraph_val_k1_v1,2=m4_kgraph_val_k2_v1,3=m4_kgraph_val_k3_v1 --out <file-mới>.json
py scripts/fusion_ablation.py --config eval/configs/m4_fusion_ablation_val.yaml  # QĐ-025, đổi run_id; ~9 phút

# H0 (QĐ-026) — cần GEMINI_API_KEY, chạy đúng thứ tự (các run sau dùng lại cache của run trước)
py -m eval run --config eval/configs/h0_val_bm25.yaml          # _v3 (v1: spend cap, v2: timeout — cả hai thư mục rỗng)
py -m eval run --config eval/configs/h0_val_c1_k0.yaml
py -m eval run --config eval/configs/h0_val_c1_k1.yaml
py -m eval run --config eval/configs/h0_val_norag.yaml         # require_evidence: false
py -m eval run --config eval/configs/h0_val_norag_reqev.yaml   # 100% cache
py -m eval run --config eval/configs/h0_val_bm25_b120.yaml     # + c1_k0/c1_k1/norag _b120, 100% cache
py -m eval compare --runs bm25=h0_val_bm25_v3,c1_k0=h0_val_c1_k0_v1,c1_k1=h0_val_c1_k1_v1,norag=h0_val_norag_v1 --detector-only h0_val_bm25_v3 --out h0_val_compare_v1
py -m eval compare --runs c1_k0=h0_val_c1_k0_v1,c1_k1=h0_val_c1_k1_v1 --out h0_val_compare_k1_vs_k0_v1
py scripts/h0_evidence_diff.py --a h0_val_bm25_v3 --b h0_val_c1_k0_v1 --out h0_val_evidence_diff_v1   # Phát hiện 7
```

## Lệnh tái lập M3

```bash
py scripts/build_service_graph.py
py scripts/dump_gd1_prompts.py --variant topology_aware_fusion_top6
py scripts/check_gd1_parity.py --variant hybrid_bm25_top6
py scripts/check_gd1_parity.py --variant topology_aware_fusion_top6
py -m eval run --config eval/configs/m3_c1_window_smoke.yaml       # run_id mới
```

## Lệnh tái lập M0

```bash
bash scripts/download_nezha.sh          # nếu chưa có data/Nezha/
py scripts/verify_labels.py             # -> docs/label-audit.md (~80 s)
py scripts/make_splits.py --check       # xác nhận split không đổi
docker compose --profile dev up -d      # clickhouse + postgres
py -m pytest tests/ -q                  # 115 test (sau QĐ-021)
py scripts/replay_smoke.py --windows 50 --run-id <run_id-mới>   # fit + replay + ghi ClickHouse
```

## Lệnh tái lập M2

```bash
py scripts/map_gd1_windows.py
py scripts/dump_gd1_prompts.py --split phase4 --max-total-calls 40
py -m eval run --config eval/configs/gd1_phase4_parity.yaml      # run_id mới nếu đã có
py scripts/gport_layers.py --run gd1_phase4_parity_v1
py -m eval run --config eval/configs/val_detector_count.yaml     # ~5 phút
```

## Lệnh tái lập M1

```bash
py scripts/apply_clickhouse_migrations.py                # cột CTAV (idempotent)
py scripts/dump_gd1_prompts.py                           # 489 prompt GĐ1 paper_500, ~85 s
py scripts/check_gd1_parity.py                           # port GĐ2 vs GĐ1: 489/489
py scripts/evidence_coverage.py                          # bằng chứng theo nhãn: GĐ1 vs GĐ2
py scripts/judge_smoke.py --run-id <mới> --candidates 3  # BM25 -> judge mock + Gemini
```
