# BẢN ĐỒ ÁNH XẠ DATASET THEO TỪNG MODEL (DATASET TO MODEL MAPPING)

Tài liệu này chuẩn hóa và định danh rõ ràng tập dataset nào thuộc về model nào trong hệ thống. Tên thư mục dataset đã được đổi trực tiếp tương ứng với tên model trong `models/`.

---

## 1. CÁC TẬP DATASET ĐÃ ĐƯỢC ĐẶT TÊN THEO MODEL

### 📌 Model: `models/nano/stage1/` (`nano_stage1.pt`)
- **Tên thư mục Dataset:** [dataset/nano_stage1_person_camera_40000](./nano_stage1_person_camera_40000/)
- **Vị trí:** `D:\Person Detection Model\dataset\nano_stage1_person_camera_40000`
- **Quy mô:** 40.000 ảnh (Train: 32.879 | Val: 3.140 | Test: 3.981).
- **Vai trò:** Dữ liệu nền tảng nhận diện người góc rộng tổng quát. Cả 2 nhánh model `nano/stage1` và `large` đều sử dụng tập này để khởi tạo trọng số.
- **File cấu hình:** `data.yaml`, `train.txt`, `val.txt`, `test.txt` (đã cập nhật trỏ đúng đường dẫn mới).

---

### 📌 Model: `models/nano/stage2/` (`nano_stage2.pt`)
- **Tên thư mục Dataset:** [dataset/nano_stage2_cctv_refine_2709](./nano_stage2_cctv_refine_2709/) + [evaluation/vms_dongla](../evaluation/vms_dongla/) (gộp thành `combined_cctv_dataset` trên Kaggle).
- **Vị trí:** `D:\Person Detection Model\dataset\nano_stage2_cctv_refine_2709` và `D:\Person Detection Model\evaluation\vms_dongla`.
- **Quy mô:** 4.680 ảnh = 2.709 ảnh refine + 1.971 ảnh VMS Đông La (Train: 3.978 | Val: 702 | Dùng chung tập Test 3.981 của Stage 1; bản lọc trùng còn 3.827 ảnh).
- **Vai trò:** Tinh chỉnh các tình huống góc khó (camera nóc trần nhìn thẳng xuống, người cúi khom) và bổ sung 42,86% ảnh âm (background) để triệt tiêu báo động giả.
- **File cấu hình:** `/kaggle/working/combined_cctv_dataset/data.yaml` (đã đối chiếu log lần train Nano VIP Stage 2 trên Kaggle).

---

### 📌 Model: `models/nano/stage3/500/` (`nano_stage3_500.pt`)
- **Tên thư mục Dataset:** [dataset/nano_stage3/500](./nano_stage3/500/)
- **Vị trí:** `D:\Person Detection Model\dataset\nano_stage3\500`
- **Quy mô:** 500 ảnh (Train: 400 | Val: 100), gồm 375 ảnh có nhãn người, 125 ảnh nhãn rỗng và 1.659 khung người; 24 camera.
- **Vai trò:** Tinh chỉnh từ `nano_stage2.pt` với tập 500 ảnh, duy trì 25% ảnh âm (background).
- **File cấu hình:** [500_train_val/data.yaml](./nano_stage3/500_train_val/data.yaml).

---

### 📌 Model: `models/nano/stage3/1000/` (`nano_stage3_1000.pt`)
- **Tên thư mục Dataset:** [dataset/nano_stage3/1000](./nano_stage3/1000/)
- **Vị trí:** `D:\Person Detection Model\dataset\nano_stage3\1000`
- **Quy mô:** 1.000 ảnh (Train: 800 | Val: 200), gồm 750 ảnh có nhãn người, 250 ảnh nhãn rỗng và 3.200 khung người; 24 camera.
- **Vai trò:** Tinh chỉnh từ `nano_stage2.pt` với tập 1.000 ảnh, duy trì 25% ảnh âm (background).
- **File cấu hình:** [1000_train_val/data.yaml](./nano_stage3/1000_train_val/data.yaml).

---

### 📌 Model: `models/nano/stage3/3000/` (`nano_stage3_3000.pt`)
- **Tên thư mục Dataset:** [dataset/nano_stage3/3000](./nano_stage3/3000/)
- **Vị trí:** `D:\Person Detection Model\dataset\nano_stage3\3000`
- **Quy mô:** 3.000 ảnh (Train: 2.400 | Val: 600), gồm 2.250 ảnh có nhãn người, 750 ảnh nhãn rỗng và 10.518 khung người; 24 camera.
- **Vai trò:** Tinh chỉnh từ `nano_stage2.pt` với tập 3.000 ảnh, duy trì 25% ảnh âm (background).
- **File cấu hình:** [3000_train_val/data.yaml](./nano_stage3/3000_train_val/data.yaml).

---

### 📌 Model: `models/nano/stage3/full/` (`nano_stage3_full.pt`)
- **Tên thư mục Dataset:** [dataset/nano_stage3/full](./nano_stage3/full/)
- **Vị trí:** `D:\Person Detection Model\dataset\nano_stage3\full`
- **Quy mô:** 5.539 ảnh (Train: 4.432 | Val: 1.107), gồm 3.330 ảnh có nhãn người, 2.209 ảnh nhãn rỗng và 18.814 khung người; 24 camera.
- **Vai trò:** Tinh chỉnh từ `nano_stage2.pt` với toàn bộ dữ liệu đã gán nhãn, giữ tỷ lệ ảnh âm (background) 39,9%.
- **File cấu hình:** `/kaggle/working/data.yaml` (chia `images/train` và `images/val` trong [dataset_full.zip](../kaggle_upload/dataset_full/dataset_full.zip)).

---

### 📌 Model: `models/large/` (`large_best.pt`)
- **Tập Dataset sử dụng:** Kết hợp cả 2 bộ dữ liệu:
  1. `dataset/nano_stage1_person_camera_40000` (Huấn luyện cơ sở)
  2. `dataset/nano_stage2_cctv_refine_2709` (Tinh chỉnh nâng cao High Recall v2 ở `imgsz=1280`)

---

### 📌 Tập Test chung: `dataset/universal_golden_test/`
- **Tên thư mục Dataset:** [dataset/universal_golden_test](./universal_golden_test/)
- **Vị trí:** `D:\Person Detection Model\dataset\universal_golden_test`
- **Quy mô:** 1.200 ảnh, gồm 948 ảnh có nhãn người, 252 ảnh nhãn rỗng và 4.980 khung người.
- **Vai trò:** So sánh nội bộ Stage 2 với Stage 3–500, Stage 3–1.000, Stage 3–3.000 và Stage 3–Full trên cùng phiên bản dữ liệu ngày 30/11/2026, với `conf=0,25`, `imgsz=640`, NMS IoU `0,70`; Precision, Recall và F1 được tính tại IoU ghép nhãn `0,50`.
- **File cấu hình:** [golden_test.yaml](./universal_golden_test/golden_test.yaml); kết quả từng model lưu tại `test/golden_1200/metrics.json` trong thư mục model.

---

## 2. CÁC TẬP DATASET CHUẨN BỊ CHO LẦN FINE-TUNE TIẾP THEO

- **`dataset/person_trainingv2/`**: Dữ liệu camera thực tế tại nhà máy Đông La, được gán nhãn trên Label Studio và dùng để chuẩn bị các tập Nano Stage 3 khởi tạo từ `nano_stage2.pt`.
- **`dataset/night_ir_cctv/`**: ~700 ảnh camera đêm/hồng ngoại ngoài trời.
