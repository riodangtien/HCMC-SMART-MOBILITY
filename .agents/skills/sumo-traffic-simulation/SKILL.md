---
name: sumo-traffic-simulation
description: "Xây và kiểm tra mạng, tuyến, nhu cầu tổng hợp và các kịch bản chạy headless bằng Eclipse SUMO."
---

# Mục đích và kiến thức

Một network version và bộ demand tách với scenario policy; cắt cửa sổ so sánh đúng thời gian. Tripinfo thể hiện arrival, timeLoss và waitingTime khác nhau.

## Quy trình

Xác thực nguồn network, tạo netconvert và route; chạy fixture trước, kiểm tra traffic light, scheduled/completed, log lỗi và teleport. Khóa phiên bản, seed, step và config hash.

**Công cụ** dùng netconvert, sumo, sumolib, scripts/run_smoke.py và kiểm thử fixture.

## Nghiệm thu

Có mạng hợp lệ, lệnh headless hoàn thành, cohort đúng và manifest đủ nguồn.

Lỗi thường gặp: Tập trung số chuyến đã đến rồi bỏ qua unfinished hoặc so hai khung giờ khác nhau.

An toàn: Chỉ chạy mạng mô phỏng; tài nguyên và dữ liệu kiểm thử luôn được gắn nhãn.

## Ví dụ và phép thử sử dụng

Chạy fixture S0 với seed 42; lưu tripinfo, log và metrics theo run ID duy nhất.

Chạy test_repeatability_and_export; xác nhận signal center và tám chuyến hoàn thành trong cả hai run.

Tài liệu chính thức: [SUMO Scenario Guide](https://eclipse.dev/sumo/docs/Tutorials/ScenarioGuide.html).

Với Phase 03D, dùng `scripts.run_signal_experiment fixture` rồi chạy smoke pilot có logging actual mỗi giây. Cùng SUMO network/demand/cutoff cho mọi policy. [Kiểm thử](../../../reports/phase03d/SIGNAL_SAFETY_TEST_REPORT.md)
