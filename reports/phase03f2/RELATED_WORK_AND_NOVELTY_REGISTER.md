# Đối chiếu công trình và phạm vi đóng góp

| Công trình | Phạm vi đối chiếu và nguồn |
|---|---|
| KC.01.02/21-30 | Digital Twin hỗ trợ quản lý giao thông đô thị đã có ở đề tài cấp quốc gia. Cần so chi tiết kịch bản, dữ liệu, đầu ra và cách đánh giá khi có hồ sơ. [Bộ KH&CN](https://mst.gov.vn/thong-tin-ve-ket-qua-thuc-hien-nhiem-vu-khoa-hoc-va-cong-nghe-cap-quoc-gia-ma-so-kc0102-21-30-197260317214354421.htm) |
| Hạ tầng ITS TP.HCM | Camera/cảm biến/lưu lượng/tín hiệu trong danh mục chính thức. Quyền truy cập và coverage cần thẩm định riêng. [Công báo TP.HCM](https://www.congbao.hochiminhcity.gov.vn/DKC.MFiles.CB/VanBan/File/50336?cbid=cbid&ngaybanhanh=12-10-2026&sovanban=6750%2FQ%C4%90-UBND#page=52) |
| AIAMO | Tích hợp nguồn dữ liệu và AI cho mobility đã có ở cấp chương trình. [AIAMO](https://www.aiamo.de/en) |
| VNeID | Có trường hợp giấy phép giao thông trên VNeID. Tương thích kiến trúc nghiên cứu chỉ giả lập. [Báo Điện tử Chính phủ](https://cms.baochinhphu.vn/tu-1-7-nguoi-dan-co-the-xuat-trinh-giay-phep-lai-xe-qua-vneid-102240701143007033.htm) |
| SUMO/Digital Twin | Công trình khai thác LiDAR và mô phỏng SUMO là đối chứng về phương pháp. [ISPRS](https://isprs-annals.copernicus.org/articles/X-4-2024/411/2024/) |
| Nhu cầu và làn động | Mobility credits, dynamic lane use và tối ưu lịch chuyến có tiền lệ. CMS và DPLA có thể so ở cấp mục tiêu, fairness, giả định và validation. [Yang–Wang](https://doi.org/10.1016/j.trb.2010.10.002) · [FHWA](https://ops-dr.fhwa.dot.gov/publications/fhwahop17056/chap1.htm) · [Small](https://its.uci.edu/research_products/published-journal-article-the-scheduling-of-consumer-activities-work-trips/) |
| Phân cụm và UX | K-means++, Ward và Silhouette là phương pháp chuẩn. Thiết kế bản đồ đã được nghiên cứu về lựa chọn tuyến. [K-means++](https://research.google/pubs/k-means-the-advantages-of-careful-seeding/) · [Ward](https://doi.org/10.1080/01621459.1963.10500845) · [Fuest và cộng sự](https://www.tandfonline.com/doi/abs/10.1080/15230406.2020.1855251) |

Đóng góp có thể bảo vệ là giao thức tái lập, phân biệt ba đơn vị phân tích, mở contract hiển thị theo đặc tính hạ tầng và phân tích độ nhạy trên bối cảnh Văn Thánh. Tính mới của một hệ thống tích hợp, khả năng chuyển mô hình và tác động thực địa còn cần đối chiếu nghiên cứu đầy đủ. Không có căn cứ cho phần trăm trùng lặp hoặc quyền tích hợp dịch vụ.


## Cập nhật Phase 03F.1

CMS mô tả chuyến, tách đối chiếu threshold và context, đồng thuận và TTL. So mobility credits, transit priority, person-delay, credential disclosure, công bằng, xung đột quy tắc, thiết kế UX và acceptance ở [báo cáo liên quan Phase 03F.1](../phase03f1/CMS_RELATED_WORK_REPORT.md). Kết quả mới là thực thi quy tắc, phân tích độ nhạy và kiểm tra ghép dữ liệu mô phỏng. Chưa có xác nhận đóng góp ứng dụng ngoài thực tế hoặc tuyên bố công thức mới tuyệt đối.


## Cập nhật Phase 03F.2

Làn động, HOV, ưu tiên buýt/cấp cứu, DTA và fairness có các công trình tiền lệ. Đối chiếu ở [DPLA related work](DPLA_RELATED_WORK_REPORT.md). Phần đã kiểm chứng của đề tài là chuỗi mô phỏng có checksum, decision trace, person-delay và mô tả bất lợi. Các chính sách và điều kiện mạng ngoài fixture còn chờ thẩm định.
