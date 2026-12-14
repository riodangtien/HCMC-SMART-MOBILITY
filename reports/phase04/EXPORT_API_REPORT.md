# Evidence export theo run

`GET /v1/runs/{id}/export` trả ZIP với `X-Artifact-SHA256`. Bên trong có manifest đã lọc, provenance, KPI JSON/CSV/Parquet, group fairness trong scope fixture nếu có, decision trace đã lọc và nội kiểm SHA. Export xác minh manifest + file hashes trước đọc và áp giới hạn tổng dung lượng/processing budget. Mặc định 64 MiB cho dữ liệu export, thời gian budget 15 giây trước khi nén.

Replay nguồn lịch sử có format native giới hạn. Không hỗ trợ upload ZIP hoặc giải nén tệp không tin cậy. Không xuất SQLite metadata, session token, Windows paths trong lỗi hoặc raw claim. End-to-end probe kiểm SHA header, CRC, presence Parquet và giữ file sample-export.zip.
