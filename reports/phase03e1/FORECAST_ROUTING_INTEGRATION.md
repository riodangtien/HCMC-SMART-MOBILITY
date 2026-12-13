# Tích hợp dự báo cho routing

Tái sử dụng `ForecastAdapter`, HistGB pin `7209a8cd27fc5d00395d8ee0f1226ff2d74880e6d5c124815ed23446f9545b8d` và feature schema Phase 03C. Adapter cũ kiểm hash model, network, dataset, feature và envelope theo cạnh. Mỗi run V2 theo dõi 32 cạnh thường gặp nhất trên tập tuyến đã đăng ký cùng các cạnh láng giềng cần để tính feature. Không dùng lưu lượng/tốc độ của giây sau query. Cạnh thiếu phút đóng hoặc ngoài support ghi reason và quay về observed, rồi free-flow.

Pilot cố định H5 khi dùng giá trị forecast. Code có nhánh H15, kiểm horizon, schema, timestamp và out-of-domain; đánh giá *routing* H15 vẫn chưa có xác nhận bằng pilot độc lập. Không ép nhãn forecast cho cạnh rơi về free-flow hay dùng HistGB thuộc V2 trên fixture. Hiện chưa lượng hóa sai số bất định của ETA sau gộp đường. Báo số call, số request, tỷ lệ support, tỷ lệ edge cost fallback và P95 inference theo arm/seed trong `work/evaluation/run-kpis.csv`.

Kiểm thử sai graph, sai schema, horizon sai, stale/future và thiếu dữ liệu. Ca forecast hợp lệ theo schema nhưng cố ý sai minh họa rằng route đề xuất có thể kém đi; đó là fault test synthetic, không phải dự báo độc lập của HistGB.
