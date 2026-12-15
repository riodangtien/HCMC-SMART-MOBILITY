# Phase 06 · Kế hoạch thí nghiệm đăng ký trước

Ngày soạn 2026-12-15. Trạng thái **DRAFT**: chủ dự án báo đã chốt với GVHD nhưng các giá trị chưa được ghi vào repo. Kế hoạch máy đọc được nằm ở [`simulation/configs/phase06-confirmatory.json`](../../simulation/configs/phase06-confirmatory.json). Chuỗi xác nhận chỉ chạy khi `status` là `FROZEN` và mọi trường `advisor_decisions` đã điền; script từ chối nếu thiếu.

## 1. Câu hỏi và giả thuyết

| ID | Giả thuyết | Phép so sánh trong kế hoạch | Loại |
|---|---|---|---|
| H1 | Thời gian hành trình cao điểm giảm ít nhất 15% | S3-FIXTURE so với S0-FIXTURE; S2-ROUTING-PILOT so với S0 trên Văn Thánh V2 | Xác nhận |
| H5 | Nhóm không ưu tiên không bất lợi | P95 person-delay nhóm không ưu tiên, S3-FIXTURE so với S2-FIXTURE, không thua kém theo biên GVHD | Xác nhận |
| H2 | Tốc độ mạng tăng ít nhất 20% | S3-FIXTURE so với S0-FIXTURE | Khám phá cho tới khi có cửa sổ 17–19 h và khóa vehicle-km/vehicle-hour |
| Ablation | DPLA đóng góp riêng | S3-FIXTURE so với S3-DPLA-OFF | Khám phá |
| Thành phần | S1, S2 tách riêng | S1-SINGLE, S2-DEPARTURE-PILOT so với S0; S1/S2 fixture | Khám phá |

H3 (dự báo), H4 (mức tham gia), H6 (SUS) và Track A người dùng thật nằm ngoài batch này.

## 2. Thiết kế

- Hai thí nghiệm: `v2` (Văn Thánh V2, tải `pilot`, 4 nhánh) và `fixture` (dpla-lab-v1, tải `peak`, 5 nhánh). S3 trên V2 vẫn BLOCKED nên H1 đầy đủ chỉ kiểm được trên fixture.
- 30 seed ghép cặp 96001–96030, chưa dùng ở phase nào trước. Pilot dùng 96901–96902, không vào phân tích xác nhận.
- Tổng 270 lượt. Thứ tự theo seed, nhánh xáo trộn trong mỗi seed bằng `order_seed` 96000 để trôi môi trường không trùng một nhánh.
- Mọi lượt đi qua `POST /v1/runs` của backend Phase 04, cùng worker, cổng an toàn và manifest có SHA-256 như sản phẩm. Ước tính 1–1,5 giờ trên máy Windows hiện có.

## 3. Phân tích (đóng băng cùng kế hoạch)

- Đơn vị phân tích là cặp seed. Mỗi phép so sánh báo trung bình, hiệu ghép cặp, tỷ lệ thay đổi, CI 95% bootstrap phần trăm (10.000 lần, seed 96000), Shapiro-Wilk trên hiệu, Wilcoxon signed-rank (p chính) và paired t (phụ), Cohen dz.
- Holm trên các phép superiority xác nhận, α do GVHD chốt (mặc định 0,05).
- Superiority đạt khi p Holm < α, CI tỷ lệ không chứa 0 theo hướng có lợi và ước lượng điểm đạt ngưỡng tối thiểu. Non-inferiority đạt khi cận trên CI của (can thiệp − đối chứng) nhỏ hơn biên đã duyệt; thiếu biên thì kết quả là `BLOCKED_MARGIN_NOT_APPROVED`.
- Báo mọi phép so sánh, kể cả kết quả bất lợi. Lượt lỗi giữ trong ledger, chạy lại sinh run ID mới.

## 4. Quy tắc dừng và toàn vẹn

Dừng batch khi một lượt FAILED, BLOCKED, CANCELLED hoặc lỗi kết nối, giữ kết quả từng phần. Ledger ghi SHA-256 kế hoạch; đổi kế hoạch giữa chừng thì script dừng (`PLAN_CHANGED_DURING_BATCH`). Artifact KPI được kiểm SHA-256 với backend trước khi lưu.

## 5. Việc còn cần trước khi FROZEN

| Trường | Nguồn quyết định | Trạng thái |
|---|---|---|
| `research_question`, `primary_contrast` | P02-01, RD-02 | Chờ chủ dự án ghi giá trị đã chốt |
| `fairness_margin_person_s` | RD-07 | Chờ |
| `alpha`, `target_venue`, `approved_by`, `approved_date` | RD-06 | Chờ |
| Khóa KPI thật trong `metrics` | Pilot 96901–96902, `analyze --list-keys` | Chờ pilot |

## 6. Lệnh

```
python -m scripts.run_phase06_batch plan outputs/phase06/plan
python -m scripts.run_phase06_batch pilot outputs/phase06/pilot --base http://127.0.0.1:8000
python -m scripts.analyze_phase06_batch outputs/phase06/pilot --list-keys
python -m scripts.run_phase06_batch confirmatory outputs/phase06/confirmatory --base http://127.0.0.1:8000
python -m scripts.analyze_phase06_batch outputs/phase06/confirmatory
```

Kiểm thử: `pytest tests/test_phase06_batch.py` (6 test: lịch ghép cặp, từ chối kế hoạch chưa đóng băng, Holm, phát hiện hiệu ứng cài sẵn, từ chối hiệu ứng nhỏ và thiếu biên, chạy tiếp qua Idempotency-Key với backend giả).

Giới hạn: toàn bộ là SIMULATED trên mạng và nhu cầu SYNTHETIC/PROVISIONAL, chưa hiệu chỉnh bằng số đo Văn Thánh. Không suy ra tác động ngoài SUMO.
