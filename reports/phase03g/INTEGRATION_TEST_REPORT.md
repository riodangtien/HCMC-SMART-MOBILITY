# Kiểm thử tích hợp

Bộ pytest kiểm tra compatibility graph/model, horizon và target, cửa sổ chưa đóng, stale, missing, classifier boundary, V/C source, ETA null, event schema, phụ thuộc version, privacy allowlist, artifact export và replay tamper. Các test hồi quy sẵn có kiểm soát route guard/causality, optimizer departure, CMS scope/revocation, DPLA FSM/thời gian/cổng lane, signal synchronization và bắt lỗi TraCI.

Lượt tích hợp độc lập từ commit `eee6f68` khởi chạy mỗi run với một clock, kiểm tra offset timestamp, quản lý request hủy, gây controller exception tại t=350, bootstrap run sau hủy, xác minh hash và phát lại trên cả bốn định dạng. Ba ca config không hợp lệ dừng trước khi có tiến trình SUMO. Ca route off chạy với chi phí hiện tại, có fallback công bố. Dùng `work/integration/results.json` để đối chiếu expected/actual, boundary và benchmark. PowerShell Test-Json xác nhận 924 event mẫu, bao phủ run attempted từ đầu stream.
