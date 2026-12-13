---
name: software-qa-testing
description: "Chạy và ghi kiểm thử setup, lỗi đầu vào, tái lập và hợp đồng dữ liệu dự án."
---

# Mục đích và kiến thức

Một test có điều kiện và đầu ra quan sát được. Định dạng và lint không chứng minh run hoặc API hoạt động.

## Quy trình

Chọn nhóm test, xác nhận interpreter, ghi lệnh và mã thoát. Giữ đối chứng thất bại, phân biệt lỗi quyền với lỗi nghiệp vụ. So khớp báo cáo với log hoặc manifest.

**Công cụ** dùng pytest, Ruff, test fixture và git diff; Playwright chỉ đến mốc frontend.

## Nghiệm thu

Nghiệm thu có lệnh lặp lại được, số test, lỗi còn lại và dấu vết lần chạy.

Lỗi thường gặp: Che thiếu test bằng skip không giải thích hoặc xem custom skill được discover là kiểm thử toàn bộ hành vi.

An toàn: Chỉ chạy fixture riêng, giữ quyền hiện hành, không sửa dữ liệu thật trong kiểm thử.

## Ví dụ và phép thử sử dụng

Kiểm tra duplicate run ID từ chối ghi đè, và cap hai bước lưu manifest lỗi.

Chạy Ruff check/format và pytest; phân loại lỗi nếu port loopback bị chặn.

Tài liệu chính thức: [pytest](https://docs.pytest.org/en/stable/) và [Ruff](https://docs.astral.sh/ruff/).

Phase 03D, chạy `python -B -m pytest tests/test_phase03d.py`, phân biệt fixtures tổng hợp, lỗi socket thực và analyst assertions. Kiểm actual SUMO states cùng log Gate, giữ manifest failed.
