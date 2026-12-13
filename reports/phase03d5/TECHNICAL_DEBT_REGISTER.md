# Sổ nợ kỹ thuật

Audit chỉ đọc, không thay đổi mã thuật toán. Phân loại ưu tiên theo việc có chặn cổng tiếp hay không.

| Mã | Chứng cứ và ảnh hưởng | Mốc xử lý / kiểm tra |
|---|---|---|
| TD-01 P0 | `services/signal_control/network.py` và audit v2 chỉ 1/52 đủ điều kiện. J1–J7 theo focus IDs là nodes priority, gần TLS chưa đủ. | 03E.0 từ nguồn và mapping movement, freeze v3 và rerun audit. |
| TD-02 P0 | `controller.py` quan sát one-site. `forecast.py` feeds H5 có dữ liệu một cạnh, penalties cân hai pha. | Đo support phân biệt, phạm vi feed, test độc lập mới. Không retune bằng pilot cũ để chứng minh. |
| TD-03 P0 | `simulation/scenarios/scenarios.json` còn S1 planned trong khi pilot riêng đã chạy. Hai nguồn trạng thái có khả năng lệch. | Chốt schema scenario/catalog với migration v1, không đổi nội dung historical ledger. |
| TD-04 P0 | `kpi.py` hiện để TTI/V/C null; storage ở signal control là proxy 7,5 m và turning equal, chưa biết capacity. | 03E.0/03F khóa source capacity/free-flow, validity và thời gian. Không dùng dự báo speed thay V/C. |
| TD-05 P1 | Snapshot v1 engine xuất theo mốc; actual phase trace 1 s và forecasts theo phút, chưa có envelope chung. | 04 version contract, record quality, seq, clocks, roles, signed/checksummed manifests và consumer tests. |
| TD-06 P1 | Cả `forecasting.py` và `advanced_inference.py` có load/validate version khác nhau; trusted-local đúng trong pilot nhưng đường cung artifact cần kiểm chặt khi thêm API. | 04/03G chuẩn policy tập artifact SHA allowlist, không nạp path do client gửi, tập fixtures tương thích V1/V2; giữ baseline. |
| TD-07 P1 | Jobs tương lai: report/replay/engine dùng file-based lifecycle. Chưa có ACL theo run, cancel idempotent, rate/resource caps hay log redaction API. | 04 làm threat model, test HTTP/WS access và storage boundaries; vẫn local-only. |
| TD-08 P1 | Experiment CLI và engine đều có lifecycle SUMO, với fixture chuyên biệt. Logging và print run có chỗ phụ thuộc kiểu paths folder. | Đánh giá phạm vi reuse trước tích hợp; giữ fixture độc lập để kiểm oracle. Chỉ refactor theo test compat. |
| TD-09 P1 | Experiment evidence pair mạnh, nhưng test distribution thiếu 3/5/7 nút, 5000 load, pedestrian pilot, app e2e và Unity replay adapter. | Gắn cổng test mới với tính năng, giữ hồi quy 53/53 và actual signal audit. |
| TD-10 P1 | Data lineage có manifest nhưng chưa role/source manifest cho dữ liệu người dùng. User research không được nhập vào run logs/counterfactual training. | Track A tách kho research, consent/TTL, restricted exports và moderation audit. |
| TD-11 P2 | Repo giữ `services/ai-engine` placeholder và `services/ai_engine` code thực. Dễ dẫn link nhầm khi onboard. | Ghi canonical path và xử lý sau khi có plan tương thích; không xóa trong audit. |
| TD-12 P2 | CPU demo tốt, chưa có phép đo đồng thời web+Unity, VRAM và renderer vs official KPI. | 06/07 đo scene, sampler/gap, 2D fallback và release offline. |
| TD-13 P2 | Chưa DASH/App hoặc User Research Design baseline, chưa data resolver BPR→SUMO, chưa formal confidence model cho predicted values UI. | Chốt nguồn độ bất định và vocabulary để không vẽ certainty giả. |

Không công bố kiểm thử xâm nhập hoặc chứng chỉ bảo mật. Mục đích là rà soát phòng thủ và đặt cổng kiểm chứng cho mã được triển khai sau.
