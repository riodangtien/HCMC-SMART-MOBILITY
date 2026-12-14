# Hình thực nghiệm

Trong `work/visuals` có 18 ảnh PNG. Với mỗi A/B/C shape/C magnitude, có một ảnh silhouette/DB/CH/WCSS theo k, một ảnh PCA/heatmap/profile size/stability, một dendrogram Ward và một ảnh missingness. Hai ảnh còn lại là bản đồ mạng và đường cong flow theo bin của B/C. `figure-provenance.json` ghi dữ liệu, cửa sổ, model và cách sinh hình.

Bản đồ raster dùng tọa độ mạng SUMO. GeoJSON xuất georeference theo mạng để dùng cho kỹ thuật Dashboard. Cụm thiếu coverage có trạng thái và nhãn null. OSM có attribution. Dashboard xuất đủ registry để đọc coverage cùng model ID.
