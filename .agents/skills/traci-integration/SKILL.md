---
name: traci-integration
description: "Tích hợp TraCI với SUMO cục bộ, tiến step, đọc snapshot và xử lý lỗi kết nối."
---

# Mục đích và kiến thức

Một owner điều phối simulationStep. Dữ liệu TTL và sequence gắn với run; đóng kết nối để SUMO hoàn tất tripinfo.

## Quy trình

Khớp phiên bản SUMO/TraCI. Khởi chạy cục bộ, tiến từng step, đọc biến cần thiết, đóng kết nối và lưu chứng cứ khi tiến trình hoặc socket lỗi. Ghi timeout rõ.

**Công cụ** dùng Python traci/sumolib, loopback, scripts/run_smoke.py và pytest.

## Nghiệm thu

Có nhiều step, một signal, xe quan sát được và tiến trình đóng trong điều kiện thành công/lỗi đã thử.

Lỗi thường gặp: Nhầm localhost với quyền socket đã cấp, coi lỗi WinError 10013 là lỗi fixture hoặc khởi chạy hai owner.

An toàn: Chỉ kết nối vòng lặp cho fixture. Khi hạn chế quyền ngăn phép thử, giữ lỗi và dùng quy trình phê duyệt hiện hành. Không mở dịch vụ ra mạng công cộng.

## Ví dụ và phép thử sử dụng

Bài thử giới hạn hai bước lưu manifest failed và nguyên nhân.

Chạy pytest với test_failed_run_writes_evidence và xác nhận lỗi được ghi, không sinh KPI completed.

Tài liệu chính thức: [SUMO TraCI Python](https://eclipse.dev/sumo/docs/TraCI/Interfacing_TraCI_from_Python.html).

Với đèn S1, đọc actual state theo bước, khóa clearance và chỉ cập nhật remaining duration sau Safety Gate. Test fixture tiêm stale và ngắt socket có ghi manifest. [TraCI signal changes](https://sumo.dlr.de/docs/TraCI/Change_Traffic_Lights_State.html)
