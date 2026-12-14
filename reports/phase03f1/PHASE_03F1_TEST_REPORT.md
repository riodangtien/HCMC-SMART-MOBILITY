# Kiểm thử và tái lập Phase 03F.1

| Kiểm tra | Kết quả |
|---|---|
| Preflight trước sửa | 101 passed |
| Hồi quy cuối | 139 passed, gồm 38 case mới và các hồi quy SUMO/TraCI |
| Ruff | All checks passed |
| Schema | 480 trip objects, 2.794 claims, hai Citizen examples và một Dashboard example PASS |
| A/B/C/D/E fresh rebuild | 14/14 tệp khớp SHA-256 |
| Historical replay | 6/6 legacy manifests v4 PASS, matching seed/network/original cohort |
| Demo | Missing/expired → chỉnh mock → score → revoke/purge; kiểm UTF-8 với cp1252 |

Đã sửa đầu ra tiếng Việt trên Windows bằng UTF-8 sau khi phát hiện UnicodeEncodeError ở CLI. Ca kiểm tra ban đầu chọn một khách sau khi điều chỉnh phạm vi phân bổ nhóm, nên chuyển sang ca opt-in có giải thích điểm. Bộ kiểm cuối bao phủ công thức, weights, claim errors, ngưỡng, duty P0, conflict, deterministic explanations, TTL/purge, appeal, no linkage, person-delay/censoring, compatibility và schema. Xem `work/*-pytest.log`, `schema-validation.log` và `rebuild.log`.
