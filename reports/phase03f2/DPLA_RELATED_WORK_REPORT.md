# Công trình liên quan

| Hướng | Đối chiếu với nguyên mẫu |
|---|---|
| Dynamic Lane Management và Lane-use Control | FHWA phân loại đóng/mở làn động, biển cảnh báo trước và quản lý vận hành. Fixture này nghiên cứu cập nhật quyền theo chiều hiện có, với xác nhận quyền thực từ SUMO. [FHWA ATM](https://ops-dr.fhwa.dot.gov/publications/fhwahop17056/chap1.htm) |
| Dynamic/Intermittent Bus Lanes và person-throughput | Eichler và Daganzo nêu đánh đổi giữa trễ buýt, số người và mức bão hòa trên làn chung. Do đó đối chiếu cả người-giây và nhóm bất lợi. [UC Berkeley ITS](https://escholarship.org/uc/item/7881w553) |
| HOV | Làn có ngưỡng số người là kỹ thuật có trước. Fixture gắn class mô phỏng dựa trên eligibility theo chuyến, vẫn giữ các làn chung. [FHWA glossary](https://ops-dr.fhwa.dot.gov/atdm/resources/glossary.htm) |
| Emergency priority và transit signal priority | FHWA tách ưu tiên phương tiện vận tải công cộng và preemption, có ràng buộc clearance. DPLA này không nối CMS vào lệnh pha đèn. [Traffic Signal Timing Manual](https://ops.fhwa.dot.gov/publications/fhwahop08024/chapter9.htm) |
| DTA và spillback | Hàng chờ có thể lan sang cạnh khác và ảnh hưởng luồng không gây nghẽn ban đầu. Theo dõi queue hướng lân cận và proxy spillback. [TRB DTA Primer](https://onlinepubs.trb.org/onlinepubs/circulars/ec153.pdf) |
| Công bằng | Equity xem phân bố khả năng tiếp cận và gánh nặng. So nhóm không ưu tiên, không app, cố định và từng hướng trước khi suy luận. [Transportation and mobility justice](https://pmc.ncbi.nlm.nih.gov/articles/PMC7359804/) |

Các kỹ thuật làn động, ưu tiên buýt, DTA và tối ưu theo người có tiền lệ. Đóng góp dự kiến nằm ở việc ghép CMS theo chuyến với điều khiển có cổng an toàn, người-giây, fairness và khả năng giải thích trong bối cảnh đề tài. So sánh lịch sử với KC.01.02/21-30, ITS TP.HCM và AIAMO tại [sổ công trình](RELATED_WORK_AND_NOVELTY_REGISTER.md).
