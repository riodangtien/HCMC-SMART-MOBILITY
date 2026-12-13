# Phân tích thống kê có ghép cặp

Lấy absolute error trên đúng các cặp test giống nhau. Tính MAE trong từng run cho mỗi mô hình, rồi lấy hiệu ứng mô hình trừ Persistence với trọng số ngang nhau giữa bốn run. Resample nguyên các run ghép cặp 4.000 lần với seed 381, báo hai quantile 2,5/97,5%. Việc này giữ phụ thuộc thời gian và cạnh trong run. Nó chưa mô hình hóa khác biệt quan sát ngày, mạng hoặc thiết kế điều kiện.

| RF − Persistence | Số run | Delta MAE theo run (km/h) | Khoảng percentile mô tả |
|---|---:|---:|---:|
| H5 | 4 | −0,750 | [−0,851; −0,600] |
| H15 | 4 | −0,699 | [−0,747; −0,655] |

Mức cải thiện theo từng run nằm trong bảng `run-paired-bootstrap.csv`, tất cả mô hình và horizon đều có kèm. Khoảng trên chỉ phản ánh các run pilot tổng hợp có điều kiện nhận dữ liệu, không phải kết luận có ý nghĩa thống kê. Bốn run là số cụm, không dùng hàng chục nghìn cặp như quan sát độc lập. Không công bố p-value. Nếu có thêm run/ngày và cần DM, định trước loss, xử lý chuỗi loss difference, tương quan do nhãn chồng lấn và ước lượng HAC theo horizon, kiểm tra điều kiện trước khi dùng. [Diebold–Mariano 1995](https://doi.org/10.1080/07350015.1995.10524599).
