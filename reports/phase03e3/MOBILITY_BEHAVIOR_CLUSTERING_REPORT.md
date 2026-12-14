# A · Phân cụm chuyến tổng hợp

K-means k=8, evaluation 720 chuyến. Silhouette 0,595, Davies–Bouldin 0,700, Calinski–Harabasz 711,49. Số chuyến theo nhãn 0–7 là 109, 185, 97, 121, 39, 37, 105 và 27. Ward cùng k có ARI 1,000. K=8 nằm sát giới hạn khảo sát. Robust scaling cho ARI 0,837 và bỏ chiều dài tuyến cho 0,537. Thuộc tính fixture ảnh hưởng đáng kể.

Ví dụ cluster 3 có 121 chuyến, nhóm peak với flex trung vị 0 phút và khoảng cách trung vị xấp xỉ 823 m. Cluster 7 có 27 chuyến, peak với flex trung vị 30 phút và khoảng cách trung vị xấp xỉ 259 m. Hai profile phản ánh cơ chế tạo chuyến. Độ linh hoạt là thuộc tính fixture, chưa đo sẵn sàng của dân cư.

Hai run D3 trên fixture có Spearman giữa flex và dịch giờ tuyệt đối xấp xỉ 0,166 và 0,147. V2 thiếu biến thiên nên chỉ số là null. Phân tích hậu nghiệm D3 tách khỏi fit. Không suy diễn nhân quả, tỷ lệ chấp nhận ngoài đời hay hiệu quả chính sách từ kết quả này. Xem `work/models/A-shape/cluster-profiles.json` và `work/audit/posthoc-correlations.csv`.
