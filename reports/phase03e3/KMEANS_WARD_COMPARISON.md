# So sánh K-means và Ward

| Tập và k chính | ARI cùng k trên evaluation | Diễn giải |
|---|---:|---|
| A · k=8 | 1,000 | Hai cách gán cùng phân hoạch trong fixture. |
| B · k=3 | 0,399 | Hai thuật toán phân nhóm proxy khác nhau đáng kể. |
| C shape · k=2 | 0,960 | Đồng thuận cao trong không gian dạng đường cong. |
| C magnitude · k=2 | 0,930 | Đồng thuận cao với đầu vào theo độ lớn. |

So sau khi chia cùng run, cùng tiền xử lý và cùng k. Các thước đo ARI, NMI và tỷ lệ khớp sau hoán vị được xuất tại `metrics.json`; kích cỡ và chỉ số các k nằm trong `k-grid.csv`. Ward cắt dendrogram train rồi gán điểm evaluation vào tâm train. Chọn riêng k theo validation cho từng thuật toán để ghi bảng ứng viên; bảng trên cố định k của thuật toán chính để tách ảnh hưởng thuật toán.
