# Tái lập thí nghiệm

Run `phase03d-morning-forecast-on` và `phase03d-morning-forecast-on-repeat` dùng seed 7103 và 1.000 chuyến. 8/8 trường/artefact đối chiếu trùng, gồm input hashes, config hash, KPI, số bước, SHA-256 demand XML, signal timeline từng giây, closed-minute forecasts và tất cả 772 quyết định sau khi bỏ run ID và wall latency.

Forecast-on/off mỗi case còn đối chiếu được checksum actual trace và KPI bằng nhau ở 5/5 cặp. Reproducibility kỹ thuật cho một cặp lặp và protocol hiện tại, chưa đại diện tái lập qua nhiều máy hoặc network khác. Khóa môi trường, script, nguồn, manifest, config và checksums có trong ZIP. [Lệnh chạy lại](EVIDENCE_INDEX.md)
