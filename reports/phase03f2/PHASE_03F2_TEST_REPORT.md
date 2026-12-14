# Hồi quy và kiểm thử lỗi

| Cổng | Kết quả |
|---|---|
| Hồi quy trước triển khai | 139/139 PASS |
| Hồi quy cuối | 163/163 PASS |
| Ruff | PASS trên source và tests 03F.2 |
| Source 03F.1 | 169 checksum ZIP, 14/14 kết quả CMS tái lập và đồng nhất nguồn repo |
| Độc lập | 15/15 hoàn tất, 8.370/8.370 arrival, actual permission và state readback verified |
| Fault injection | 8 lượt hoàn tất và 4 fail-stop dự kiến, đủ manifest |
| Replay | Hai seed mới, 8 stream hash + normalized timeline khớp ở mỗi seed |
| Schemas | 7/7 views hợp lệ |

24 case mới bao phủ geometry/insufficient lane/direction, capacity, denominator, stale, policy và CMS, transition, warning, clearing, incident, permission, recovered state và aborted state, score privacy, seed stability và running SUMO. Lần hồi quy trước cuối phát hiện JSON person-flow được ghi dạng array. Bộ đọc contract/biểu đồ đã dùng cùng định nghĩa Flows để diễn giải thứ tự cột. Hồi quy cuối qua đầy đủ. Logs và các guard receipts có trong evidence.
