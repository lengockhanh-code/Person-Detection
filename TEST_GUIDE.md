# HƯỚNG DẪN TEST & ĐÁNH GIÁ MÔ HÌNH (MODEL EVALUATION & TESTING GUIDE)

Tài liệu này quy định chi tiết **tập test nào dùng để đánh giá model nào**, vị trí lưu trữ dữ liệu test và **câu lệnh chạy cụ thể (copy-paste chạy ngay)** để người kế thừa dự án có thể tái lập kết quả đánh giá cho từng model.

---

## 1. TỔNG HỢP CÁC TẬP TEST TRONG DỰ ÁN

| Tên tập Test | Vị trí lưu trữ | Quy mô | Đối tượng / Bối cảnh kiểm thử |
| :--- | :--- | :--- | :--- |
| **Tập Test Tổng quát & Ban đêm (Test 3.981)** | `dataset/nano_stage1_person_camera_40000/images/test` | **3.981 ảnh** (23.922 box) | Độ phân giải cao `1280x1024`, **85,5% là ảnh đêm/thiếu sáng** và người nhỏ từ xa. |
| **Tập Test Rà soát Chuẩn xưởng (Test 330)** | `evaluation/nguoi_tap_test_330/reviewed_test` | **330 ảnh** (5.261 box) | 100% ảnh bối cảnh nhà máy Đông La đã được kiểm duyệt nhãn đa tầng (Tight Box, khử bắt nhầm). |
| **Tập Benchmark Hiện trường Đông La (Eval 1.971)** | `evaluation/vms_dongla/` | **1.971 ảnh** | Toàn bộ ảnh trích xuất từ camera thực tế các ca làm việc tại xưởng Đông La. |

---

## 2. HƯỚNG DẪN CHẠY TEST CHI TIẾT THEO TỪNG MODEL

### 🔹 Model 1: `nano_stage1.pt` (YOLO26-Nano Stage 1)
- **Checkpoint:** `models/nano/stage1/nano_stage1.pt`
- **Tập Test chuẩn:** Dùng tập Test 3.981 ảnh tổng quát nằm ngay trong dataset Stage 1.
- **Config file:** `dataset/nano_stage1_person_camera_40000/data.yaml`
- **Lệnh chạy đánh giá:**
```bash
yolo val model="D:/Person Detection Model/models/nano/stage1/nano_stage1.pt" \
         data="D:/Person Detection Model/dataset/nano_stage1_person_camera_40000/data.yaml" \
         split=test \
         imgsz=640 \
         batch=32 \
         conf=0.25 \
         iou=0.5 \
         device=0
```

---

### 🔹 Model 2: `nano_stage2.pt` (YOLO26-Nano Stage 2)
- **Checkpoint:** `models/nano/stage2/nano_stage2.pt`
- **Tập Test 1 (Đối chiếu với Stage 1 trên 3.981 ảnh):**
  Vì dataset refine 2.709 ảnh không tách test riêng, để so sánh trực tiếp bước tiến giữa Stage 1 và Stage 2, dùng chung tập Test 3.981:
  ```bash
  yolo val model="D:/Person Detection Model/models/nano/stage2/nano_stage2.pt" \
           data="D:/Person Detection Model/dataset/nano_stage1_person_camera_40000/data.yaml" \
           split=test \
           imgsz=640 \
           batch=32 \
           conf=0.25 \
           iou=0.5 \
           device=0
  ```
- **Tập Test 2 (Kiểm định nghiệp vụ trên 330 ảnh nhà máy Đông La):**
  Đánh giá độ nhạy và tỷ lệ bắt nhầm trên môi trường bếp/xưởng sản xuất:
  ```bash
  yolo val model="D:/Person Detection Model/models/nano/stage2/nano_stage2.pt" \
           data="D:/Person Detection Model/evaluation/nguoi_tap_test_330/reviewed_test/data.yaml" \
           split=test \
           imgsz=640 \
           conf=0.25 \
           iou=0.5 \
           device=0
  ```

---

### 🔹 Model 3: `large_best.pt` (YOLO26-L High Recall v2)
- **Checkpoint:** `models/large/large_best.pt`
- **Đặc thù:** Model cỡ lớn chuyên bắt người nhỏ từ xa, **phải chạy ở `imgsz=1280`**.
- **Lệnh chạy đánh giá:**
```bash
yolo val model="D:/Person Detection Model/models/large/large_best.pt" \
         data="D:/Person Detection Model/dataset/nano_stage1_person_camera_40000/data.yaml" \
         split=test \
         imgsz=1280 \
         batch=16 \
         conf=0.25 \
         iou=0.5 \
         device=0
```

---

## 3. LƯU Ý KỸ THUẬT QUAN TRỌNG KHI TEST
1. **Độ phân giải `imgsz`:**
   - Dòng **Nano** (`stage1`, `stage2`): bắt buộc test ở `imgsz=640` để đo đúng tốc độ (FPS) và độ chính xác của thiết bị biên (Edge Device / Jetson / Mini PC).
   - Dòng **Large**: bắt buộc test ở `imgsz=1280` để tận dụng tối đa năng lực bắt vật thể người xa/nhỏ.
2. **Ngưỡng Confidence (`conf`):**
   - Mặc định báo cáo ở `conf=0.25` và `iou=0.5` theo chuẩn công nghiệp VMS.
   - Khi cần tối ưu Recall tối đa trong môi trường thiếu sáng, có thể hạ xuống `conf=0.15`.
