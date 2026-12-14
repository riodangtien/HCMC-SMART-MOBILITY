# OpenAPI và mô hình dữ liệu

Chạy launcher và mở `/openapi.json` hoặc `/docs`. Ứng dụng 0.4.0, version schema DB 1, event v1. Schema được export từ ASGI thực và lưu trong evidence. Swagger UI nạp JS/CSS cùng origin, validator tắt. WebSocket dùng `/v1/runs/{run_id}/events?after=sequence`, envelope domain có `/v1/event-schema` và schema 03G. Swagger chỉ mô tả HTTP.

Các DTO có giới hạn kích cỡ và strict types, field lạ bị từ chối. Model đồng bộ run state, source, hoặc null cho giá trị thiếu. Các replies nghiên cứu giữ cấu trúc linh hoạt theo scope và version của evidence. Endpoint catalog cùng response thực có trong `work/pilot/http.jsonl`, OpenAPI không dùng làm kết quả kiểm thử. Ảnh Swagger và console do Chrome render từ server đang chạy. [FastAPI OpenAPI](https://fastapi.tiangolo.com/tutorial/first-steps/#openapi) · [Swagger validator configuration](https://swagger.io/docs/open-source-tools/swagger-ui/usage/configuration/)
