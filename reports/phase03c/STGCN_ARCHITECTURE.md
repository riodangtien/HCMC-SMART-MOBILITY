# Kiến trúc STGCN và các hướng tham khảo

Yu, Yin và Zhu (2018), *Spatio-Temporal Graph Convolutional Networks: A Deep Learning Framework for Traffic Forecasting*, IJCAI, DOI 10.24963/ijcai.2018/505. Phase 03C triển khai biến thể edge-as-node có hướng, với hai Conv1d nhân quả kernel 3, cổng phi tuyến ReLU và tập hợp quan hệ chuẩn hóa theo hàng. Công trình gốc dùng temporal GLU và graph convolution Chebyshev hoặc bậc nhất. [Bài gốc](https://ijcai.org/Proceedings/2018/505)

Lấy 64 cạnh bằng BFS liên thông yếu theo turn edges, ưu tiên ứng viên theo số quan sát hợp lệ trên train rồi tie theo chuỗi ID. Chốt chỉ mục bằng mảng ID sắp xếp; graph hash, hash chỉ mục và ma trận trong registry. Chuẩn hóa P_r = D_r⁻¹(A_r+I) cho predecessor, successor và spatial. 85/85/222 phần tử ngoài đường chéo theo ba toán tử. Các quan hệ gần theo hình học nên có thể nối hai hướng chạy hoặc phân tầng đường chưa được phân giải. [Độ phủ](DATA_COVERAGE_REPORT.md)

Temporal Conv → concat [X, P_inX, P_outX, P_nearX] → affine và ReLU → Temporal Conv → ghép trạng thái cuối và trung bình các trạng thái đã quan sát → head H5/H15. Mỗi đầu vào có 3 kênh động và 3 mask; 16 hidden, causal left padding. Biến thể no-graph chỉ nhận X, directed bỏ P_near. Ghép thời gian nhân quả và không dùng future traffic. Mô hình chạy CPU, chi phí ma trận đặc tăng theo E², nên cần benchmark sparse/larger graph trước khi mở rộng. Mã viết nội bộ, dependency PyTorch BSD-style. [Giấy phép](https://github.com/pytorch/pytorch/blob/v2.9.1/LICENSE)

GRU của Cho và cộng sự (2014) dùng cổng reset r, update z và nội suy h_t = z ⊙ h_prev + (1−z) ⊙ h_candidate tùy quy ước ký hiệu. Tham khảo như RNN ít trạng thái hơn LSTM, vẫn cần thử missing và chi phí CPU theo thực nghiệm. [Bài gốc EMNLP](https://aclanthology.org/D14-1179/)

Li, Yu, Shahabi và Liu (2018), DCRNN, dùng nhiều bước random walk xuôi/ngược D_out⁻¹A và D_in⁻¹Aᵀ trong GRU, encoder–decoder cho horizon và scheduled sampling. Hợp đồ thị có hướng, nhưng chi phí recurrent nhiều bước và quy trình tuning cao hơn. GRU và DCRNN là tham khảo, không nhập mã hoặc cài package đặc thù của hai công trình. [Bài gốc ICLR](https://openreview.net/forum?id=SJiHXGWAZ)
