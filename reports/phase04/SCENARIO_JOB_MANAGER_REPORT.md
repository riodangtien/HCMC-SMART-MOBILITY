# Scenario API và job manager

`POST /v1/runs` nhận scenario_id, network_id, seed, load, forecast, streaming, model_version và policy_version tùy chọn. Header Idempotency-Key tối đa 96 ký tự. Trả 202 + Location. Cùng key/request trả run ID cũ ngay cả khi dependency tạm unavailable. Cùng key khác request trả 409. Sai graph, mất forecast dependency, mode bị chặn và tải không đăng ký có reason riêng.

Giới hạn một owner và tối đa tám job QUEUED mặc định. FIFO theo timestamp/run_id. Queue cancel chuyển CANCELLED trong transaction, active cancel đặt marker ngoài thư mục evidence. Lượt truyền key được thử nhiều thread. V2 S0, S1 một nút, route H5/H15 và departure pilot là các lựa chọn trong catalog. S3, S3-off trên fixture, S3 Văn Thánh trả 422. [Catalog và worker](SIMULATION_WORKER_REPORT.md)
