# Nghiên cứu tối ưu giờ xuất phát

| Phương pháp | Phù hợp với giao thông hỗn hợp và giới hạn |
|---|---|
| Departure time choice và schedule delay | Tách thời gian đi, đổi giờ và đến sớm/trễ. Ràng buộc giờ học/làm, ca cố định và lịch buýt. Hệ số ở pilot là thiết kế synthetic, không phải tham số ước lượng từ người dân. |
| Generalized cost và tối ưu ràng buộc | Duyệt giờ trong cửa sổ opt-in, chấm điểm từng cặp tuyến/giờ theo giây tương đương. Luôn giữ điểm gốc và mức cải thiện tối thiểu. |
| Time-dependent travel cost | Tổng hợp theo khung 5 phút của reference run độc lập. Chi phí cạnh được giữ cùng khung xuất phát trong một tuyến. Chưa giải bài toán liên tục theo thời gian tới từng cạnh hoặc kiểm FIFO đầy đủ. |
| Peak spreading và TDM | Dịch nhu cầu có thể giãn đỉnh gốc hoặc tạo đỉnh mới. Đo cả toàn cửa sổ, cohort và hàng chờ sau khung gốc. |
| Dynamic traffic assignment | DTA cho phép feedback giữa lưu lượng và chi phí nhiều vòng. Pilot chạy một lượt phân bổ tuần tự và mô phỏng đối chứng, chưa thiết lập cân bằng DTA. |
| Stochastic behavioral models | Tham gia và chấp nhận dùng hai draw độc lập, seed ghép. Phân biệt nhận offer với nhận đồng ý. Logit và phân cụm hành vi cần dữ liệu được duyệt. |
| Model predictive control | Có thể tối ưu lại theo horizon lăn nếu có trạng thái đủ quan sát, dự báo hợp lệ và ràng buộc kiểm chứng. Chưa dùng khi H15 routing chưa nghiệm thu và H30/H60 chưa có bằng chứng. |

Cùng một cửa sổ không đồng nghĩa chi phí đổi giờ như nhau giữa học tập, lao động hoặc phương tiện công cộng. Tách nhóm lịch cố định khỏi nhóm linh hoạt và không diễn giải chênh lệch hậu nghiệm như hiệu ứng nhân quả. [Small, The Scheduling of Consumer Activities](https://its.uci.edu/research_products/published-journal-article-the-scheduling-of-consumer-activities-work-trips/) · [Nghiên cứu về độ linh hoạt theo khả năng sắp xếp lại lịch](https://www.sciencedirect.com/science/article/pii/S096585641600032X) · [FHWA về departure-time choices và peak spreading](https://ops.fhwa.dot.gov/publications/mitig_traf_cong/traveler_choices.htm) · [FHWA, hướng dẫn DTA](https://ops.fhwa.dot.gov/publications/fhwahop13015/fhwahop13015.pdf)
