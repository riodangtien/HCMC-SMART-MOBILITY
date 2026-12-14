# Công trình liên quan đến CMS

| Nguồn | Đối chiếu theo đơn vị đánh giá, dữ liệu và kiểm chứng |
|---|---|
| Mobility credits | Yang–Wang phân bổ tín chỉ đi lại trên mạng, xét biểu phí và nền cân bằng. CMS dùng thuộc tính từng chuyến để giải thích mức tham chiếu trong mô phỏng. Không phát hành hoặc trao đổi tín chỉ. [Yang và Wang](https://doi.org/10.1016/j.trb.2010.10.002) |
| Ưu tiên vận tải công cộng và khẩn cấp | Tín hiệu ưu tiên transit dùng yêu cầu phương tiện và mục tiêu giảm trễ tại nút. Đối chiếu cần tách lợi ích xe buýt với tác động đến đường ngang, P0 và an toàn. Phase này đánh giá chính sách ngoại tuyến. [FHWA](https://ops.fhwa.dot.gov/publications/fhwahop08024/chapter9.htm) |
| Person-delay | Sử dụng đơn vị người-giây, tách ra khỏi delay/phương tiện, khai báo occupancy và thiết kế mẫu ghép trước khi suy hiệu quả. SUMO cung cấp các trường trip info có semantics riêng. [SUMO TripInfo](https://eclipse.dev/sumo/docs/Simulation/Output/TripInfo.html) |
| Điều khiển làn động | Mở/đóng làn có tiền lệ và cần báo trước. Tác động phụ thuộc hình học, năng lực, tình huống và phân phối trễ. [FHWA ATM](https://ops-dr.fhwa.dot.gov/publications/fhwahop17056/chap1.htm) |
| Xác minh thuộc tính tối thiểu | W3C VC thảo luận tối thiểu hóa và selective disclosure. Đơn vị hiện tại là claim mock một chuyến; chưa triển khai giao thức credential hoặc phát hành chứng thực. [W3C VC 2.0](https://www.w3.org/TR/vc-data-model-2.0/) |
| Giải thích và chấp nhận | Giải thích gợi ý có thể được đánh giá qua nhiệm vụ chấp nhận, từ chối hoặc hiểu lý do. Trace theo thành phần cho phép thử hiểu lý do và sửa dữ liệu khi có phê duyệt UX. [Human-centred explanations](https://doi.org/10.1080/00140139.2024.2334427) · [Fuest và cộng sự](https://www.tandfonline.com/doi/abs/10.1080/15230406.2020.1855251) |
| Công bằng vận tải | Đánh giá cần theo cách phân phối khả năng tiếp cận và gánh nặng, kể cả nhóm ít được phục vụ. Mô phỏng dùng nhóm khách, lịch cố định và loại xe, theo dõi tail/completion cùng trung bình. [Transportation and mobility justice](https://pmc.ncbi.nlm.nih.gov/articles/PMC7359804/) |

Các mốc KC.01.02/21-30, ITS TP.HCM và AIAMO được đối chiếu trong [sổ công trình](RELATED_WORK_AND_NOVELTY_REGISTER.md). Đóng góp dự kiến nằm ở cách tích hợp mô phỏng có thể kiểm tra, trace theo chuyến, bảo vệ người không tham gia và đánh giá thiết kế. Dữ liệu hiện tại chưa đủ xác nhận tính mới tuyệt đối, tác động thực địa hay mức chấp nhận của người dân.
