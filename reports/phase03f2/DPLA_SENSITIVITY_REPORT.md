# Kiểm độ nhạy trên seed phát triển

16/16 lượt hoàn tất, giữ phạm vi riêng seed 94101. Các cột thay đổi tải, tỷ lệ bus/P0, ngưỡng, off policy, CMS variant, F, participation/compliance, occupancy và thiếu forecast/claims. Cặp sensitivity khác controls có thay tỷ lệ tham gia/nhu cầu nên không gộp vào hiệu quả primary.

| Can thiệp | Kích hoạt | Thời gian restricted |
|---|---:|---:|
| Low load, surge hoặc low priority | 0 ở mỗi ca | 0 s |
| High priority | 1 | 1.599 s |
| Cao hơn V/C và ratio | 0 | 0 s |
| Off ratio-held | 1 | 182 s |
| Context-only | 1 | 1.600 s |
| Threshold-only và conservative | 0 ở mỗi ca | 0 s |
| F = 0 | 1 | 1.600 s |
| Participation/compliance thấp | 1 | 1.631 s |
| Occupancy bus thấp | 1 | 1.600 s |
| Forecast thiếu, claim thiếu/hết hạn/mâu thuẫn | 0 ở mỗi ca | 0 s |

Trong ca off ratio-held không có xe sử dụng làn lúc restricted. Đây là ví dụ duration không nói được mức phục vụ. Surge ghi hai lần hủy. Bus occupancy 10 làm người-giây thay đổi dù số giây trễ xe giống ca phát triển chính. Không chọn ngưỡng hoặc cách đọc làm policy sau khi xem kết quả. Xem `sensitivity/runs.csv`.
