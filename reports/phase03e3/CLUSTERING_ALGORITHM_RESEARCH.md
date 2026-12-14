# Nghiên cứu thuật toán phân cụm

| Phương pháp | Quyết định và điều kiện |
|---|---|
| K-means++ | Dùng cho A/B và đối chứng C. Tối thiểu hóa tổng bình phương khoảng cách Euclidean. Khởi tạo nhiều lần với seed cố định. Nhạy thang đo, điểm ngoại lệ và hình cụm phi cầu. |
| MiniBatch K-means | Cập nhật tâm trên các batch nhỏ, hữu ích cho tập lớn. Cần đối chiếu inertia và độ ổn định nếu đổi kích thước batch. K-means đầy đủ chạy dưới giây trên mẫu hiện tại. |
| Ward | Dùng chính cho C và đối chứng A/B. Ghép cụm giảm mức tăng phương sai nội cụm. Dùng Euclidean, giới hạn 3.000 hàng và lưu dendrogram. Gán tập ngoài mẫu theo tâm cụm đã lưu, vì Ward không có predict nguyên sinh. |
| Agglomerative average/complete | Có thể so thêm nếu giả định cụm nhỏ gọn theo phương sai không phù hợp. Linkage dựa vào khoảng cách trung bình/cặp xa nhất, cần chọn metric tương thích và dự trù chi phí theo số profile. |
| DBSCAN/HDBSCAN | Xem xét nếu có cụm mật độ khác nhau và đủ dữ liệu để hiệu chỉnh khoảng cách, min_samples, nhãn nhiễu. Chưa dùng trong kết quả. |
| GMM | Ứng viên khi cần membership xác suất và dữ liệu đủ để ước lượng covariance. |
| Gower / k-medoids | Ứng viên cho khảo sát đa kiểu có biến ordinal và categorical, sau khi chốt trọng số và chi phí tính cặp. |
| DTW | Ứng viên cho đường cong lệch pha. Phải kiểm xem căn chỉnh làm mất thời điểm cao điểm có ích hay không. |
| PCA | Fit trên train để trực quan hóa. K-means/Ward dùng không gian đặc trưng đầy đủ. UMAP dành cho nghiên cứu thêm khi có kiểm tra tham số và độ ổn định. |

Chọn k 2–8 trên validation. Loại ứng viên cụm nhỏ hoặc suy biến, cộng thứ hạng Silhouette cao, Davies–Bouldin thấp và Calinski–Harabasz cao. Khi bằng nhau dùng k nhỏ hơn. Dùng WCSS và dendrogram để kiểm hình học. Chỉ mở tập evaluation sau khi đóng giao thức. Chuẩn tham chiếu các chỉ số đo hình học, chưa đo ích lợi phân luồng.

[scikit-learn](https://scikit-learn.org/stable/modules/clustering.html) · [K-means++](https://research.google/pubs/k-means-the-advantages-of-careful-seeding/) · [Ward](https://doi.org/10.1080/01621459.1963.10500845) · [Silhouette](https://doi.org/10.1016/0377-0427(87)90125-7) · [UMAP](https://arxiv.org/abs/1802.03426)
