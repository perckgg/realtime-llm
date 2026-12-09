# M12 — Đóng gói báo cáo Thực tập 2 (GĐ2) & đóng băng mốc nộp

| | |
|---|---|
| Ngày đóng mốc | **2026-12-09** (QĐ-052; bản PDF nộp hoàn tất 2026-12-06 ở `77ab9da`) |
| Hạn mục tiêu | Bảo vệ tuần 2027-02-08 (hoàn tất bản nộp sớm ~2 tháng) |
| Kết luận | **QUA — Đã đóng băng GĐ2 tại tag `gd2-final` (`77ab9da`), mở GĐ3 trên nhánh riêng.** |
| Commit / Tag | `eba230c`, `faaf649`, `e5cb588`, `39f8f2d`, `13b5742`, `edf1f76`, `05c3098`, `cac1125`, `f099843`, `986491b`, `77ab9da` (**tag `gd2-final`**) |
| Quyết định liên quan | **QĐ-052** |

---

## 1. Kết quả hiện tại

| Việc / DoD (`04` §M12) | Đạt? | Bằng chứng (số liệu / lệnh tái lập / file) |
|---|---|---|
| 1. Chốt toàn bộ số liệu H0–H5, chi phí, độ trễ, V35 (`m8_context_precision_v2`), V50 (`m11_diagnostic_quality_v1`) vào bản thảo luận văn | **Đạt** | `docs/drafts/Internship2_HK262/Sections/{C1_TongQuanDeTai,Ch2_KienThucNenTang,Ch3_CongTrinhLienQuan,Ch4_DeXuatCTAV,Ch5_ThucNghiemVaDanhGia,Ch6_DemoPlatform,Ch7_ThaoLuan,Ch8_TongKet,Ch9_CongBoKhoaHoc,KeHoach_ThucHien,Phuluc_CTAV}.tex` (`77ab9da`) |
| 2. Hoàn thiện quyển báo cáo Thực tập 2 (`Internship2_HK262`) và biên dịch PDF bản cuối | **Đạt** | `docs/drafts/Internship2_HK262/finalver/Internship2_HK262.pdf`, `docs/drafts/Internship2_HK262/main.pdf` (`77ab9da`, 2026-12-06); Chương 6 cập nhật theo giao diện ops-console 7 màn hình (`986491b`) |
| 3. Nâng cấp dashboard demo + chế độ tĩnh GitHub Pages + hướng dẫn triển khai máy ít dung lượng (`Kiri` / Pure-Python) | **Đạt** | `cac1125`, `f099843` (ops-console dark/light + topology view + static export parity), `eba230c` (static GitHub Pages), `341f3a8`, `b204118` (`docs/prompts/kiri-deploy-handoff.md`) |
| 4. Rà soát toàn bộ codebase & dọn file tạm/build trước khi đóng băng | **Đạt** | `docs/review-2026-11-22-codebase.md` (`e5cb588`, xác nhận 0 lỗi ảnh hưởng số đóng băng H0–H5 và parity `26/26`, `38/38`, `114/114`), `05c3098` (dọn rác tạm/LaTeX intermediates) |
| 5. Đóng băng mốc nộp GĐ2 & hoạch định GĐ3 (Đồ án tốt nghiệp) | **Đạt** | Tag git **`gd2-final`** tại `77ab9da`; `KeHoach_ThucHien.tex` (chốt 5 pha T1–T20, 5 cổng `G-parity`..`G-test2`, RQ6–RQ9 / H6–H9) và bộ tài liệu `docs/phase3/01..07` |
| 6. Tổng duyệt demo lần 2 & slide bảo vệ GĐ2 | **Giữ cho tuần bảo vệ** | Chạy từ tag `gd2-final` (chế độ `DEMO_OFFLINE=1` hoặc static export, `0` USD API) khi có lịch bảo vệ chính thức |

**Chi phí API mới ở M12:** `0` lần gọi, `0,0000` USD.

---

## 2. Cần review gì

| # | Kiểm gì | Ở đâu | Vì sao rủi ro |
|---|---|---|---|
| 1 | Khớp giữa tag `gd2-final` và bản PDF đã nộp cho Khoa/GVHD | `git show --stat gd2-final`, `docs/drafts/Internship2_HK262/finalver/Internship2_HK262.pdf` | Đảm bảo khi bảo vệ GĐ2 có thể checkout lại đúng trạng thái đã nộp |
| 2 | Tổng duyệt demo offline lần 2 & bộ slide bảo vệ | Tag `gd2-final`, `DEMO_OFFLINE=1` | Tránh trục trặc khi trình diễn trước hội đồng (không phụ thuộc thay đổi của nhánh GĐ3) |
| 3 | File chưa track cục bộ (`.agents/skills/*`, `.claude/launch.json`) | `git status` | Không để file cấu hình cục bộ vô tình commit vào nhánh `phase3/*` |

---

## 3. Vấn đề cần bạn giải quyết (trước các mốc GĐ3 dùng hạ tầng/API)

| # | Vấn đề | Phương án | Khuyến nghị | Chặn mốc sau? |
|---|---|---|---|---|
| **P1** | Ngày bắt đầu `T0` (20 tuần) và mốc bảo vệ Đồ án tốt nghiệp theo lịch Khoa | Xác nhận lịch thực tế để thay ngày tạm trong `01-lo-trinh-gd3.md` | Cập nhật ngay khi có lịch Khoa | Không chặn M13 (`G-parity`) |
| **P2** | Phần cứng chạy **OpenTelemetry Demo (Astronomy Shop)** + Redpanda + ClickHouse ở `G-data` (T2–T5) | **(a)** Chạy trên máy hiện tại (cắt service UI/monitoring không dùng nếu thiếu RAM); **(b)** Thuê VM theo giờ chỉ trong vài ngày thu dữ liệu | Đo thử RAM/CPU/disk máy hiện tại ngay trước khi mở M14 | **Chặn M14 (`G-data`)**, không chặn M13 |
| **P4** | Ngân sách API GĐ3 dự kiến **18–30 USD** (chốt sau đếm candidate ở `G-data`) | Duyệt khung `18–30 USD` và đặt spend cap trên AI Studio | Duyệt khung dự kiến; M13–M15 tốn `0 USD` | Chặn từ Pha 3 (T8) |
| **P6** | Người chấm mù thứ 2 (độc lập) cho T15–T16 để tính Cohen's κ (RQ9/H9) | Nhờ trước 1 bạn cùng lab / kỹ sư SRE có kinh nghiệm | Sắp xếp sớm từ Pha 2–3 | Chặn T15–T16 |

---

## 4. Plan cho mốc tiếp theo — M13 (GĐ3 Pha 1 / T1: `G-parity`)

- **Nhánh làm việc:** `phase3/m13-parity` (tách từ tag `gd2-final`, không sửa `main` trước khi kiểm xong parity & sẵn sàng gộp).
- **Việc (0 USD API):**
  1. Sửa bug điểm infeasible ở `eval/harness/rescue.py:186-211` kèm unit test tái hiện.
  2. Thắt validation model ở `services/judge/registry.py` và bắt lỗi JSON ở `services/judge/backends.py:263`.
  3. Gỡ hardcode tham số ở `services/api/readers.py`, `eval/harness/h1.py`, mặc định `__init__` → đọc từ config.
  4. Đồng bộ CLI `eval/__main__.py` (`ablation`) với `AGENTS.md`, xoá dead code `cross_modal`, bổ sung healthcheck/error handling API.
  5. Đóng gói lõi (`packages/*`, `services/{retrieval,judge,rca_agent}`) qua `pyproject.toml` và gắn tag `core-v1.0.0`.
- **DoD M13 (cổng `G-parity`):** `pytest`, `mypy`, `ruff` xanh; chạy lại parity GĐ2 ra đúng `26/26`, `38/38`, `114/114` và dấu vân tay `b0c54fa68ef65535`; `0` USD API.
- **Rủi ro đã biết:** thay đổi default `__init__` hoặc `readers.py` nếu sơ ý có thể làm lệch một số test cũ hoặc parity — phải chạy full test suite và kiểm parity trước khi đóng M13.
