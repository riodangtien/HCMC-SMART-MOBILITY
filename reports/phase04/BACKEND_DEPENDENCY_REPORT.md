# Dependency và môi trường

Python 3.12.15 x64 Windows và SQLite 3.53.1 từ stdlib. Tổng thể SUMO 1.29.0 và bộ dựng Science CPU đã khóa từ Phase trước. `uv lock` thêm nhóm `backend` và `backend-test`. Các phiên bản thêm để phục vụ API được cài vào `.runtime/phase03c-dl`.

| Thành phần | Phiên bản |
|---|---|
| FastAPI | 0.168.0 |
| Pydantic | 2.14.4 |
| Uvicorn | 0.56.0 |
| websockets | 17.4 |
| fastapi-swagger, bộ tài nguyên Swagger UI 5 | 0.4.60 |
| HTTPX dùng trong kiểm thử | 0.29.0 |

`uv.lock` mở rộng thêm dependency closure. Giữ nhóm SUMO, deep-learning, plotting và runtime đã có, không thay driver hay thêm dịch vụ DB. Swagger assets được phục vụ cục bộ và validator từ xa bị tắt. Xem `work/uv-lock.log`, `work/uv-sync.log` và SHA lock trong preservation. [FastAPI](https://pypi.org/project/fastapi/) · [Pydantic](https://pypi.org/project/pydantic/) · [Uvicorn](https://pypi.org/project/uvicorn/) · [websockets](https://pypi.org/project/websockets/)
