# Giải thích theo mô-đun

| Mô-đun | Minh chứng giải thích | Phạm vi |
|---|---|---|
| Forecast | Permutation nhóm trong từng run của năm seed holdout, 3 lần xáo, đến 3.000 dòng/run; `permutation-summary.csv` | Lag/rolling đứng đầu H5 với median ΔMAE 2,582 km/h. Nhóm tương quan có thể thay thế nhau; kết quả phụ thuộc mẫu và mô hình. |
| Phân loại | Ranh speed ratio, kiểm tra null, ngưỡng từ chối 0,60, confusion theo ngữ cảnh | Xác suất thô từ candidate chỉ dùng báo cáo. |
| Routing / departure | Loại cost theo cạnh, tuổi forecast, đường cũ, điều kiện thay tuyến, lý do tuân thủ, penalty và candidate window | Các nguyên nhân ghi theo từng truy vấn; ETA lỗi lớn được giữ lại để điều tra. |
| CMS / DPLA | Consent, trạng thái chứng cứ, tier theo chuyến, reason, điều kiện trigger, actual/proposed, warning và readback | Giữ lựa chọn, không chiếu tier thành quyền hoặc điểm công dân. |
| Clustering | Profile centroid, nhãn đại diện, support và độ ổn định trong registry 03E.3 | Mô tả mẫu tổng hợp; không diễn giải theo đặc điểm con người thật. |
| Signal | Pressure của site, trạng thái pha và timeline SUMO | Decision stream native lưu đủ timestamp. |

Không phân bổ tác động nhân quả từ importance. [Permutation importance](https://scikit-learn.org/stable/modules/permutation_importance) · [Calibration](https://scikit-learn.org/stable/modules/calibration.html)
