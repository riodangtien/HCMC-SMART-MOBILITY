# Nhật ký sửa chữa

| ID | Sửa thực tế | Kiểm thử / bằng chứng |
|---|---|---|
| R04-01 | Worker Windows tự gắn vào Job Object KILL_ON_JOB_CLOSE trước khi mở SUMO. Handle chỉ worker sở hữu. Nếu Windows không cho gắn job, worker dừng trước khi mở SUMO. Đã dừng thủ công đúng orphan trước sửa sau khi xác minh đường dẫn. | `test_phase04_windows_job.py`, `fault-results.json`, crash-recovery |
| R04-02 | Ghi cổng và nhận diện worker server từ command line/PID, xác minh readiness trả đúng PID và marker port trước khi START báo READY. | `test_phase04_launcher.py`, `launcher-wrong-port-after.log`, guard liên quan port và restart |
| R04-03 | Tách timeout đóng, handshake và resume trong probe. Pilot sync dùng close timeout 0,5 s. API nhận tín hiệu disconnect độc lập với loop gửi và giữ timeout gửi cùng giới hạn subscriber. | `after/reconnect-metrics.json`, test subscriber/cursor, journal có sequence |
| R04-04 | Console hiện run ID khi tạo run, dùng status event cho tiến trình và đồng bộ DOM log theo frame. | Chrome thực, `test-console-running.png`, kiểm replay và download ZIP |
| R04-05 | Probe tăng khoảng cách polling và chạy bằng giới hạn tốc độ riêng của instance nghiệm thu. Mặc định API vẫn 240 request/phút. | `fault-results.json` và log trước sửa |
| R04-06 | Tách tiến trình Python trên Windows, đóng các handle không dùng và trỏ stdin/stdout/stderr trực tiếp tới thiết bị null hoặc tệp log. | `launcher-pipe-before.log`, `launcher-restart.json` thu lại qua pipe, exit 0 khi backend READY |

Không có thay package, driver, Windows hay sửa mạng/model. Không đổi kết quả thí nghiệm gốc. [Chẩn đoán](PHASE_04_ERROR_DIAGNOSIS_REPORT.md)
