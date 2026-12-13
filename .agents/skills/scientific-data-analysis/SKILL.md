---
name: scientific-data-analysis
description: "Kiểm tra đầu ra mô phỏng hoặc UX, KPI có đơn vị, phân phối, sai số và khả năng tái lập."
---

# Mục đích và kiến thức

CSV, JSON và Parquet là các biểu diễn của cùng hàng KPI; run ID/seed lưu đối chiếu, không dùng vehicle làm lặp độc lập.

## Quy trình

Kiểm tra schema, đơn vị, cohort, missingness và hash. So benchmark theo run và ghép seed. Tính hiệu ứng và CI; ghi nhóm, cửa sổ và lý do loại.

**Công cụ** dùng Pandas, NumPy, SciPy, PyArrow, docs/KPI_DEFINITIONS.md.

## Nghiệm thu

Đọc lại được đầu ra, nhóm và đơn vị có nhãn, bảng đối chiếu giữ cả kết quả bất lợi.

Lỗi thường gặp: Tính tỷ lệ khi baseline bằng 0 hoặc dùng định dạng làm tròn trước phân tích.

An toàn: Không phát hành bộ khảo sát/quan sát có thể nhận diện; chỉ dùng dữ liệu được phép.

## Ví dụ và phép thử sử dụng

Đối chiếu CSV, JSON và Parquet của hai run có cùng seed. Bỏ runtime khỏi điều kiện ổn định khoa học.

Đọc KPI trong fixture và mô tả cohort, thời gian, units và ý nghĩa của so sánh kỹ thuật.

Tài liệu chính thức: [Pandas User Guide](https://pandas.pydata.org/docs/user_guide/index.html).

## Phase 03C

Ghép khóa theo run, cạnh, thời điểm và horizon trước khi tính sai số, kiểm số mẫu chung và chỉ loại dòng theo quy tắc đã đăng ký. Báo sai số ghép cặp theo run. Bootstrap cả run, ghi mẫu nhỏ là mô tả. Chốt vị trí, nhóm, mẫu số grid và quy tắc MAPE trước khi đọc holdout. Dùng `python -B -m pytest tests/test_phase03c.py -k "metrics or exact_target or independent"`. [Forecast accuracy](https://otexts.com/fpp3/accuracy.html).
