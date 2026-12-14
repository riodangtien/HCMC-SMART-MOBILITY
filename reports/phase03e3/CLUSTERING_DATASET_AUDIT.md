# Kiểm kê dữ liệu phân cụm

| Mốc | Vai trò và giới hạn |
|---|---|
| 02 | Baseline SUMO, mạng và scenario provenance. Không có quan sát người dân hoặc công suất đối chứng. |
| 03A–B | Panel causal theo run/edge/minute và dữ liệu forecast, dùng cho kiểm feasibility H30/H60. |
| 03C | Manifest split, selection lock, H5/H15 và model weights dùng để đối chiếu bảo toàn. |
| 03D | Trace tín hiệu, bố trí kịch bản và cấu hình controller dùng đánh giá khả năng kế thừa, không dùng fit. |
| 03E.0 | Mạng và OSM snapshot đã đóng băng, cùng kiểm điểm điều khiển. |
| 03E.1 | Trace routing và quy tắc fallback làm cơ sở protocol H15. |
| 03E.2 | Run D0, kịch bản departure fixture và Văn Thánh V2 là đầu vào A/B/C. D3 chỉ dùng phân tích hậu nghiệm riêng. |

`work/audit/historical-source-audit.csv` ghi đường dẫn, hash, provenance, mức sẵn sàng, định dạng, schema và thống kê thiếu theo khả năng của từng nguồn. Các nguồn giữ bốn nhãn observed, simulated, synthetic và survey riêng. OSM là hình học tham chiếu. Dự án không có observed lưu lượng hoặc survey đã nghiệm thu để fit ba mô hình.

| Tập | Train | Validation | Evaluation | Đơn vị |
|---|---:|---:|---:|---|
| A | 840 | 720 | 720 | Chuyến tổng hợp độc lập theo run |
| B | 56 → 28 | 56 → 28 | 56 → 28 | Nút × run → hồ sơ mỗi nút |
| C | 200 → 100 | 200 → 100 | 200 → 100 | Đoạn có hướng × run → hồ sơ mỗi đoạn |

Hai seed mỗi nhóm lần lượt 86101/02, 86111/12 và 86121/22. B/C kiểm tổng quát theo run trên cùng hình học. Cửa sổ giây mô phỏng [1800,5400), mỗi bin 600 giây. Train giữ ≥3 bin có mẫu theo cấu hình. V/C và capacity của B hoàn toàn chưa biết. Manifest theo tập lưu seed, status, hash luồng và bộ cột. Log kiểm độc lập tái sinh byte của chín bảng/registry/panel.
