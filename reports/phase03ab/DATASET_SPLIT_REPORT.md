# Split và quản lý phiên bản

Dataset **`traffic03ab-70f0482e7a67fb8f`**, schema v1, 399.980 hàng edge-minute đầy đủ. Nguồn từ 16 run đạt cổng. Metadata ghi checksum raw/reference manifest, snapshots/edge series, config, version mạng, file feature và graph. Tái dựng 4 tệp Parquet cho SHA-256 từng tệp giống nhau.

| Split | Run/seed đã dùng |
|---|---|
| Train | 1101, 1102, 1103, 1104, 1105, 1106, 1107, 1108 |
| Validation | 2101, 12102, 2103, 2104 |
| Test | 3101 (offpeak), 3102 (morning), 3104 (dense), 3105 (afternoon) |

Tách cả run và xác minh run ID, seed, demand hash không trùng split. Không random split edge-time. Lập phút theo từng run, nhãn ghép exact `t+h`, chỉ giữ mốc đủ 60 giây. Các split không chia chung một chuỗi thời gian nên không có cửa sổ chồng lấn qua biên. Nếu Phase sau chia trong một run, áp dụng embargo tối thiểu 300/900 giây tương ứng trước khi ghép nhãn. Fit scaler/imputer và median trên train, không dùng test chọn siêu tham số. Test chiều 2.500 được seal theo metadata riêng trước fit, test 5.000 chưa đủ điều kiện.

| Split | Horizon | Hàng hợp lệ để so sánh |
|---|---:|---:|
| test | 5 phút | 73.196 |
| test | 15 phút | 57.471 |
| train | 5 phút | 135.200 |
| train | 15 phút | 108.392 |
| validation | 5 phút | 72.782 |
| validation | 15 phút | 57.671 |

Cùng tập train hoặc test giữa các mô hình trong một horizon. Hai horizon có số nhãn khác nhau vì cuối run và mất phủ cạnh. Không mở 30/60 phút trong bộ so sánh này.
