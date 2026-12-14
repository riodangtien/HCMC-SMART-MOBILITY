# Hợp đồng dữ liệu bản nghiên cứu

Schema tại `simulation/scenarios/clustering-research-contract-v1.json`, kiểm bổ sung tại `services/clustering/contracts.py`. Dashboard GeoJSON v1 có lớp junction và corridor_direction. Thuộc tính gồm entity_id hạ tầng, coverage, model/dataset/network version và quality SIMULATED_PROVISIONAL. Trạng thái EXPLORATORY đi cùng nhãn aggregate. Trạng thái insufficient đi cùng nhãn null. Đầu vào feature dùng manifest schema từng tập và hash bytes.

Citizen contract trả `planner_preferences_only`, bảo toàn giờ đi và `INSUFFICIENT_INFORMATION` trong fixture. Allowlist từ chối cluster ID và thông tin người. Profile các cụm dùng scope mô tả nghiên cứu. Các trường thay đổi điểm/quyền, danh tính thật, lựa chọn chính sách tín hiệu và trạng thái xác minh VNeID nằm ngoài hợp đồng. Không có kết nối định danh hoặc API live.

Schema `simulation/scenarios/clustering-interface-catalog-v1.json` mô tả catalog cho Research Analytics và Dashboard. Catalog có k, seed, feature whitelist, manifest digest, registry, profile, k-grid, metric và stability. Dashboard nhận đường dẫn panel cùng đơn vị, lọc theo scope, cluster, model status và network. Catalog chỉ chứa đại diện hạ tầng đủ coverage, chọn theo khoảng cách đến tâm đã đăng ký.
