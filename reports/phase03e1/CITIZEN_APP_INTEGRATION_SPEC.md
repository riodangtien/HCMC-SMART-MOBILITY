# Dữ liệu chuẩn bị cho VNeID Mobility

| Màn hình tham chiếu Chương 5 | Dữ liệu và hành vi |
|---|---|
| Trang chủ | Nguồn synthetic/provisional, version mạng và thời điểm dữ liệu. Gần đây có thể mô tả OD tổng hợp trong demo. |
| Lập hành trình | Validate OD edge, mode road và vClass; không yêu cầu vị trí thật. |
| Gợi ý lộ trình | Liệt kê route ID, cạnh, mét, ETA giây, độ mới và phương pháp chi phí mỗi cạnh. |
| Nhanh nhất | ETA thấp nhất trong candidate scope; có nhãn fallback nếu chỉ biết free-flow. |
| Ổn định nhất | Trạng thái BLOCKED, uncertainty null. Không vẽ khoảng tin cậy giả. |
| Xanh nhất | Cùng route ID nếu trùng, nhãn proxy chiều dài, không hiển thị con số CO₂. |
| Cảnh báo giao thông | Có thể trình bày stale, missing, closure và unreachable từ mã lý do. |
| Thay đổi tuyến | Giữ cùng đích, hiển thị đề xuất, chấp nhận/từ chối và ghi nguồn cập nhật. |

JSON `simulation/scenarios/citizen-routing-demo.json` do CLI xuất từ fixture với nhãn synthetic_demo. Chưa tích hợp VNeID, backend hay UI chính thức. Khóa tương tác khi xe chạy là yêu cầu sản phẩm theo mục 5.5 ở mốc App, chưa có triển khai trong CLI.
