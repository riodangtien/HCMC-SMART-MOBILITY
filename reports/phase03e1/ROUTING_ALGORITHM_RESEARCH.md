# Nghiên cứu thuật toán định tuyến

| Phương pháp | Chi phí và điều kiện | Quyết định |
|---|---|---|
| Dijkstra | Heap trên trạng thái cạnh và suffix turn restriction. Với chi phí không âm, thường O((V+E) log V) trên đồ thị trạng thái đã mở rộng. | Đối chiếu và đường ngắn hợp lệ R0. |
| A* | Dùng cận dưới Euclid giữa đầu ra hai cạnh, nhân tỷ lệ chiều dài thực tối thiểu và chi phí trên mét thấp nhất. Hiệu lực phụ thuộc hình học và đơn vị. Worst case có thể gần Dijkstra. | Dùng cho graph một chiều, kiểm kết quả cùng cost với Dijkstra. |
| Time-dependent shortest path | Trạng thái thời điểm đến, hàm chi phí theo thời gian; Dijkstra sửa đổi chỉ có thể chốt nhãn trong điều kiện FIFO phù hợp. Nhảy giữa hai horizon và chọn mức dự báo theo ETA chưa chứng minh FIFO. | Cố định một snapshot và một horizon cho từng truy vấn. Không diễn giải là solver time-dependent đầy đủ. |
| K-shortest loopless, Yen | Tách mỗi tuyến đã chọn thành prefix và spur search, kiểm tra đường lặp và loại trùng; tệ nhất tăng theo K × số cạnh đường và chi phí shortest path. | Rà tối đa K ứng viên hợp lệ trong ngân sách cố định, ưu tiên K nhỏ. Không khẳng định liệt kê mọi tuyến. |
| Dynamic cost | Đi từ quãng đường tới chi phí giây đồng nhất, cập nhật mỗi snapshot. Phải tách stale, missing, zero và closure. | R1 free flow, R2 observed, R3 HistGB khi đủ điều kiện. |
| Route choice | Gợi ý cho một nhóm có thể đổi trạng thái mạng và làm dịch chuyển hàng chờ. Mô hình xác suất synthetic hai biến cần dùng cùng OD và seed. | So độ nhạy tham gia/chấp nhận, báo người bị ảnh hưởng và lưu lượng các cạnh. |
| SUMO routing và TraCI | SUMO có route import, shortest path và re-route. API setRoute cần tuyến bắt đầu từ cạnh xe đang chạy. Lane và kết nối ngoài graph mô hình phải đối chiếu rõ. | Dùng netcompile và một TraCI owner, kiểm riêng current lane, destination và stop. |

Xe máy, ô tô, buýt và cấp cứu dùng vClass SUMO tương ứng. Chưa hiệu chuẩn hành vi xe hỗn hợp thực địa. Bài toán tối ưu tác nghiệp từng truy vấn khác với tổng chi phí toàn mạng.

- [Dijkstra, 1959, A note on two problems in connexion with graphs](https://doi.org/10.1007/BF01386390)
- [Hart, Nilsson và Raphael, 1968, A formal basis for the heuristic determination of minimum cost paths](https://ai.stanford.edu/~nilsson/OnlinePubs-Nils/PublishedPapers/astar.pdf)
- [Yen, 1971, Finding the K Shortest Loopless Paths in a Network](https://www.jstor.org/stable/2629312)
- [Orda và Rom, 1990, Shortest-path and minimum-delay algorithms in networks with time-dependent edge-length](https://dblp.uni-trier.de/rec/journals/jacm/OrdaR90.html)
- [SUMO Routing Algorithms](https://sumo.dlr.de/docs/Routing_Algorithms.html) · [SUMO Simulation Routing](https://sumo.dlr.de/docs/Simulation/Routing.html) · [TraCI Change Vehicle State](https://sumo.dlr.de/docs/TraCI/Change_Vehicle_State.html)
