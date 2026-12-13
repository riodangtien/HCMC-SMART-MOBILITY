# Bàn giao AI · Phase 03A–03B

Repo `C:/Users/Admin/Documents/Codex/HCMC-SMART-MOBILITY`, nhánh main. Đọc AGENTS, PROJECT_STATUS, TASK_BACKLOG và `docs/RESEARCH_SCOPE_DECISIONS.md`. Commit huấn luyện `35aefe8`; dùng `git rev-parse HEAD` cho commit bàn giao.

- Phase 02 được nghiệm thu kỹ thuật. Phase 03A–03B chỉ dữ liệu và dự báo CPU. Văn Thánh vẫn PROVISIONAL; không có hiện trạng quan sát xác thực và không có suy luận giảm ùn tắc.
- Dataset `traffic03ab-70f0482e7a67fb8f` trong `outputs/phase03ab-dataset-v1`, model `phase03ab-cpu-v1` trong `outputs/phase03ab-models-v1`. Đọc `dataset.json` và `split.json` trước khi thử. 8/4/4 run, 399.980 hàng, 4 Parquet khóa byte-level.
- 5 model × H5/H15, RF có MAE test thấp nhất; HistGB thắng validation MAE và test RMSE. Giữ Persistence làm đối chứng, giữ test khóa. 10 artifact đã nạp lại, chỉ tin cậy artifact do training local sinh.
- 23/23 tests, hai lần huấn luyện khớp 1.305.600 dòng với tolerance 1e-10 m/s. H5/H15 có 73.196/57.471 cặp test hợp lệ, khoảng 17% lưới. Tải 5.000 chưa có test đạt cổng. Stress 10.000 ngoài ML.
- Khi được phép tiếp tục, xác nhận GVHD và quyền dữ liệu, bổ sung run/ngày theo preregistration. Kế hoạch tại `reports/phase03ab/PHASE_03C_DEVELOPMENT_PLAN.md`. Giao diện CLI chưa phải API. Chưa mở Phase 03C, chưa triển khai S1–S3, STGCN/GPU, 120 lượt chính hay phần mềm sản phẩm.

[Báo cáo Phase 03AB](reports/phase03ab/PHASE_03AB_COMPLETION_REPORT.md).
