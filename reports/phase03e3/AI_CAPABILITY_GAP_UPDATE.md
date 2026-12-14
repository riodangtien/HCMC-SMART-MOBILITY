# Trạng thái năng lực AI

| RTM | Kết quả và điều kiện tiếp |
|---|---|
| AIM-07 | H5/H15 HistGB đã khóa. Dùng forecast cùng provenance, TTL và fallback; protocol routing H15 trong báo cáo feasibility. |
| AIM-08/09 | H30 kiểm được nhãn lịch sử và sẵn sàng thiết kế thí nghiệm. H60 thiếu coverage. Cả hai chưa có model được nghiệm thu. |
| AIM-10/11 | Chốt taxonomy 3 lớp ground truth theo BC Bảng 4.10 trước khi bàn mapping sang 4 dải UX. Cần định nghĩa từ dữ liệu độc lập và khóa threshold trước evaluation. Baseline đa lớp, macro-F1, recall lớp nghiêm trọng, support và confusion raw/normalized theo split và profile. |
| AIM-12 | Proxy cấp chuyến tổng hợp, PARTIALLY IMPLEMENTED. Tập người và đủ biến theo đề bài cần Track A hợp lệ. |
| AIM-13 | BLOCKED với V/C 24h. Mô hình B đủ cho nghiên cứu thăm dò hạ tầng. |
| AIM-14 | Ward theo hướng đã triển khai trên V2 mô phỏng. PARTIALLY IMPLEMENTED do thiếu kiểm ngoài mạng/ngoài giờ. |
| AIM-15–17 | Workflow K-means/Ward, Sil/DB và PCA train-only có kết quả, kiểm và tái lập. |
| AIM-18/19 | Reason codes mô tả cluster và trace quyết định. Permutation importance theo run, kiểm dấu và ổn định; dùng SHAP với background train và hội tụ nếu cần attribution prediction ở 03G. |
| AIM-20 | RL extension, chỉ xem xét sau khi có baseline rule và safety envelope, chi phí thiên lệch, tách seed huấn luyện/holdout, fallback và đánh giá đa kịch bản. |

Sai lệch calibration ETA, thiếu quan sát và bias coverage cần theo riêng. Cluster output không thay thế forecast hoặc chỉ số tác động.
