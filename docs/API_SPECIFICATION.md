# Đặc tả API dự kiến

API nội bộ nguyên mẫu chưa triển khai. Prefix kế hoạch `/api/v1`; contract và OpenAPI sẽ được kiểm tra khi có FastAPI/Pydantic. Mọi thao tác chạy trong môi trường mô phỏng.

| Endpoint dự kiến | Kết quả |
|---|---|
| `GET /networks/{version}/edges` | GeoJSON theo version và nguồn giấy phép |
| `GET /scenarios` | Scenario ID, version, khả năng thực thi, giả định |
| `POST /runs` | Tạo run, seed, config version và idempotency key; HTTP 202 |
| `GET /runs/{run_id}` | Trạng thái, manifest và trường lỗi đã làm sạch |
| `GET /runs/{run_id}/snapshot` | Sequence, sim time, timestamps và nguồn |
| `GET /runs/{run_id}/kpis` | Chỉ số, đơn vị, cohort, cửa sổ và status |
| `WS /runs/{run_id}/stream` | Sự kiện versioned, resume hoặc yêu cầu load lại snapshot |
| `POST /mock/consents` | Hành động cấp/thu hồi cho tài khoản giả lập |

Dự kiến dùng 404 cho ID vắng, 409 khi idempotency key xung đột payload, 422 cho dữ liệu không hợp lệ. Không trả thông tin đăng nhập, thao tác điều khiển đường thật hay dữ liệu khảo sát định danh. [FastAPI](https://fastapi.tiangolo.com/). [Pydantic](https://docs.pydantic.dev/latest/).
