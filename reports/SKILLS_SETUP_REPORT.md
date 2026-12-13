# Báo cáo project skills

**Kết quả.** Viết 11 skill hoàn chỉnh theo mẫu của Skill Creator ở `.agents/skills/<name>/SKILL.md`. Có frontmatter name/description, hướng dẫn sử dụng theo nghiệp vụ, công cụ, tham chiếu, nghiệm thu, lỗi, an toàn, ví dụ và phép thử. Không tạo các scaffold cho skill hoãn.

**Bằng chứng nhận diện.** Codex CLI `0.177.4`, `app-server --listen stdio://`, gửi `initialize` và `skills/list` với `cwds` là repo, `forceReload=true` và `CODEX_HOME` riêng trong runtime kiểm tra. Kết quả trả đủ 11/11, 0 lỗi nạp. Kiểm tra cấu trúc tên/frontmatter chạy trước probe. Các ví dụ về SUMO, TraCI, GIS, QA và dữ liệu có bài kiểm thử kỹ thuật trong repo. Phép discovery không đánh giá hành vi của model khi tự chọn từng skill. [Hướng dẫn OpenAI](https://developers.openai.com/codex/skills).

| Skill | Trạng thái |
|---|---|
| `smart-mobility-domain` | Đã soạn, Codex nhận diện |
| `scientific-research` | Đã soạn, Codex nhận diện |
| `system-architect` | Đã soạn, Codex nhận diện |
| `project-manager` | Đã soạn, Codex nhận diện |
| `sumo-traffic-simulation` | Đã soạn, Codex nhận diện |
| `traci-integration` | Đã soạn, Codex nhận diện |
| `gis-urban-mapping` | Đã soạn, Codex nhận diện |
| `mobility-ux-ui` | Đã soạn, Codex nhận diện |
| `scientific-data-analysis` | Đã soạn, Codex nhận diện |
| `software-qa-testing` | Đã soạn, Codex nhận diện |
| `research-documentation` | Đã soạn, Codex nhận diện |
| `traffic-ai-forecasting` | Hoãn đến nguồn dữ liệu, target và horizon đã chốt |
| `traffic-signal-optimization` | Hoãn đến S0 hiệu chỉnh và ràng buộc tín hiệu được chốt |
| `dynamic-priority-lane` | Hoãn đến chính sách CMS/DPLA và tiêu chí công bằng được duyệt |
| `unity-digital-twin` | Hoãn đến snapshot schema ổn định và mốc Editor/URP |
| `fastapi-backend` | Hoãn đến API mốc triển khai |
| `react-dashboard` | Hoãn đến contract API và yêu cầu prototype web |
| `postgresql-postgis` | Hoãn đến quyết định lưu trữ và DB thử |
| `vneid-mock-security` | Hoãn đến contract consent/mock, quy tắc hiện ghi trong `docs/SECURITY_AND_PRIVACY.md` |
| `performance-optimization` | Hoãn đến workload hành lang và phép đo chuẩn |

Giữ tách SUMO và TraCI theo hai loại việc: xây/chạy mạng và tích hợp điều phối. Giữ nghiên cứu, phân tích và tài liệu theo ba đầu ra: thiết kế thí nghiệm, xử lý kết quả và truy xuất nguồn. Không sáp nhập các quy trình có đầu vào và nghiệm thu khác nhau.
