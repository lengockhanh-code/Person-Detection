# Notebook huấn luyện và đánh giá

Tên thư mục và notebook thống nhất theo nhóm model, giai đoạn và quy mô dữ liệu.

| Thư mục | Nội dung |
| --- | --- |
| `nano/stage1/` | Huấn luyện nền tảng trên 40.000 ảnh |
| `nano/stage2/` | Tinh chỉnh CCTV từ model Stage 1 |
| `nano/stage3/500/` | Tinh chỉnh với tập 500 ảnh |
| `nano/stage3/1000/` | Tinh chỉnh với tập 1.000 ảnh |
| `nano/stage3/3000/` | Tinh chỉnh với tập 3.000 ảnh |
| `nano/stage3/full/` | Tinh chỉnh với toàn bộ dữ liệu Stage 3 |
| `nano/stage4/night/` | Tinh chỉnh ảnh đêm, kết hợp ôn dữ liệu cũ từ Stage 3 Full |
| `large/stage1_40000/` | Huấn luyện nền tảng Large; gồm bản chính, mẫu cấu hình và bản tiếp tục từ epoch 14/25 |
| `large/stage2_refine/` | Tinh chỉnh Large với dữ liệu CCTV |
| `large/high_recall_v2/` | Notebook High Recall v2 của bản Large cuối cùng |
| `nano/experiments/`, `large/experiments/` | Các hướng thử nghiệm trước đây |
| `data_preparation/` | Chuẩn bị dữ liệu |
| `evaluation/` | Đánh giá và so sánh model |

Mỗi thư mục Nano chính có một notebook và file `kernel-metadata.json` trỏ đúng tên notebook. Mã định danh từ xa và các đường dẫn `/kaggle/input`, `/kaggle/working` trong mã được giữ vì cần cho môi trường thực thi.

Notebook Stage 3 bản 3.000 và Full được tải từ phiên bản đã lưu của từng lượt huấn luyện. Các notebook lịch sử được giữ để truy vết; không coi chúng là cấu hình thay thế cho model hiện tại. Bản notebook trùng hoàn toàn và file tạo notebook đã được đưa ra khỏi thư mục dự án.

Việc đổi tên, di chuyển notebook không tự khởi chạy lại các lượt huấn luyện.
