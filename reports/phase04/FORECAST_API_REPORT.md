# API dự báo

`POST /v1/forecast` dùng HistGB đã pin, version dataset, checksum registry/model, graph hash, supported edge, horizon, schema feature và causal timestamps. Client đưa feature giả lập với source rõ. Time base mô phỏng buổi chiều chuyển thành timestamp timezone-aware phục vụ inference service cũ. Không sử dụng cửa sổ future, target lệch horizon, TTL quá hạn hoặc topology sai. `status` và coverage (0/1 cho một edge) kèm reason, speed m/s và fallback persistence khi inference service có feature hợp lệ theo hợp đồng.

Kiểm thử H5 có output, stale, graph/registry mismatch, horizon không có. H15 có evidence streaming trong S2 pilot. Extended H30/H60 vẫn bị chặn. Bộ phân loại HistGB t+5 giữ RESEARCH_CANDIDATE_ONLY, quy tắc tốc độ quan sát mới đi vào stream classification. Không cung cấp bất định đã hiệu chuẩn.
