# Kiểm thử hồi quy

| Bộ kiểm | Kết quả |
|---|---|
| Trước sửa, toàn repo | 226 PASS trong 34,69 s |
| 192 case kế thừa | 192 PASS trong 30,88 s |
| Sau sửa, toàn repo | 229 PASS trong 35,01 s |
| Ruff | PASS với file Python thay đổi |
| Đối chiếu khoa học | 4 SHA stream on/off khớp. So độc lập 03G theo scenario, seed, graph, clock, KPI và digest trong scientific-comparison.json |
| End-to-end | Pilot HTTP/WS thật, thử crash riêng và launcher từ thư mục ngoài repo |

Ba bài mới kiểm launcher sai cổng, PID của process không thuộc backend và Windows thu hồi process con sau worker crash. Có một cảnh báo Starlette về HTTPX TestClient. Các bài kiểm thử cũ vẫn có trong suite.
