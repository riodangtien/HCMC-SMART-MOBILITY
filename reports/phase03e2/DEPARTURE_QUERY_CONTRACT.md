# Query và replay contract v4

`simulation/scenarios/departure-replay-contract-v4.json` đặc tả query, kết quả và manifest. Đầu vào gồm query/trip ID tổng hợp, OD edge, vClass, original/earliest/latest/as-of, preferred arrival tùy chọn, max detour, policy, participation, consent, graph version/hash và forecast version. Timestamp là giây đồng hồ mô phỏng.

Output ghi giờ gốc/đề xuất, signed shift, tuyến đề xuất, ETA gốc/đề xuất, duration, arrival, travel gain và generalized gain tách riêng, schedule penalty, reason, forecast availability, uncertainty và fallback. `KEEP_ORIGINAL` là lựa chọn hợp lệ khi thiếu bằng chứng, không opt-in hoặc lợi ích chưa đủ. `UNAVAILABLE` khi tuyến gốc bị đóng. Reason và support nhiều phương án ghi trong journal; đây là data contract, không thu hoặc hiển thị thông tin định danh thực.

Manifest v4 có original/adjusted hash, seed, arm, p/c, cửa sổ, graph, signal policy, reference sources, runtime code hash và stream hash. Replay v1–v3 trả LEGACY_READ_ONLY để dùng verifier phù hợp. Partial failed run vẫn xác minh được các stream đã ghi.
