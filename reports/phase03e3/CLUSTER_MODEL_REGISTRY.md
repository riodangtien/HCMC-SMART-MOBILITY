# Registry phân cụm v1

| Artifact | Model ID |
|---|---|
| A shape | A-shape-kmeans-k8-s87201-1e8cc0140477 |
| B shape | B-shape-kmeans-k3-s87201-7d9c524fd76b |
| C shape | C-shape-ward-k2-s87201-961c60e99513 |
| C magnitude | C-magnitude-ward-k2-s87201-3d2f6a8b0b5b |

Registry chứa schema version, model ID, nguồn/split, hash dataset và ma trận train, config, phiên bản runtime, cờ mô tả nghiên cứu và hash artifact. Model JSON chứa cột theo thứ tự train, preprocessing và tâm, không cần pickle. Dendrogram Ward và benchmark có mục đích riêng; số đo thời gian/RAM biến động theo tải máy. Replay xác minh digest, khớp bộ đặc trưng, tái lập cột train rồi so nhãn và sample. Registry v1 mẫu tại `work/models/<tập>/registry.json`. 03E.2 schema v4 kiểm PASS cho run V2 86121 D0 với 16 stream.
