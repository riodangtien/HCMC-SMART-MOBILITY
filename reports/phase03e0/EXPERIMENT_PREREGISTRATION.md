# Giao thức thực nghiệm đã đăng ký

Protocol máy đọc được `simulation/configs/phase03e0-preregister.json` được khóa tại commit `cdf8f1e` trước các lần chạy. Development 83201 và validation 83202 chạy đủ 5 biến thể, không gộp vào đánh giá độc lập. Pilot độc lập dùng hai seed 83211/83212 trong mỗi ô morning/afternoon × 500/1000/2500; 12 bộ nhu cầu × 5 chính sách = 60 lượt dự kiến. Hai profile thay đổi tỷ lệ luồng chính trong nửa đầu/nửa sau. Các policy trong một ô dùng cùng graph và XML nhu cầu, giờ xuất phát, route, loại xe, seed và cutoff.

Đối chiếu test fixed với actuated, pressure, forecast-off, forecast-on. Contrast forecast-on/off riêng với cùng quy tắc phối hợp hạ lưu. Báo các chênh lệch gốc theo seed, số chuyến hoàn thành, phân rã theo profile/tải, tác động bất lợi và cận dưới censoring. Không suy luận từ cửa sổ phụ thuộc như các quan sát độc lập, không đặt ngưỡng non-inferiority. Các lượt 5000, 10000 và 120 lượt chính thức nằm ngoài giao thức pilot này.

Protocol holdout `simulation/configs/phase03e0-v2-holdout.json` được commit riêng trước hai cặp V2. Seed 83221/83222 là mới, chỉ kiểm chứng HistGB tại site 2146838337 với 500/2500 chuyến afternoon. Đánh giá accuracy H5/H15 theo edge/movement có target đóng đúng thời điểm và báo riêng phạm vi thiếu dữ liệu. Các kết quả này nằm ngoài 60 lượt fixture.
