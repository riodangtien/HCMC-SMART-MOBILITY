# Chiến lược kiểm thử

| Lớp | Kiểm tra Phase 01 | Mở rộng khi có sản phẩm |
|---|---|---|
| Runtime | Python riêng x64, import, sync khóa | Kiểm thử tái dựng trên máy khác |
| Mã | Ruff lint/format, pytest | Unit test kiểm soát logic, lỗi và concurrency |
| SUMO | Phiên bản CLI/GUI build, netconvert, TraCI, seed lặp | Tải cao điểm, mất kết nối và nhiều run |
| GIS | Đọc GeoJSON, kiểm tra geometry, chuyển CRS | Hình học thực được cấp phép, topology và phủ đường |
| Export | CSV/JSON/Parquet đọc lại đồng nhất; run lỗi giữ bằng chứng | Kiểm tra schema, lỗi xuất và sản phẩm nghiên cứu |
| API và UI | Contract đề xuất, chưa triển khai | FastAPI tests, Vitest, Playwright browser khớp bản package, accessibility và UX thật |

Dữ liệu fixture không có PII và không dùng trong kết quả khoa học. Hồ sơ test ghi lệnh, số mẫu, phiên bản, pass/fail và hạn chế màn hình/loopback. [Báo cáo test](../TEST_REPORT.md).
