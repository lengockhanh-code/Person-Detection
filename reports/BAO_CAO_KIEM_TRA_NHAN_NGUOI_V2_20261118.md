# Kiểm tra nhãn bộ `người-trainingv2` (Label Studio project 34)

Ngày kiểm tra: 18/11/2026 · Nguồn: Label Studio `http://192.168.1.171:8085/projects/34` (export qua API, không dùng file nhãn local)

## 1. Phạm vi

| Hạng mục | Số lượng |
|---|---|
| Task trong project | 7.295 |
| Task có annotation | 7.295 (0 task bỏ trống hoàn toàn) |
| Box `person` | 23.998 |
| Ảnh không có box nào | 2.188 (30%) |
| Task đã review trước đây | 5.467 (`protected_ids.json`) |
| Task mới sau đợt review | 1.828 (id 16594–19903) |
| Box không có `score` model | 313 |

## 2. Cách kiểm tra

1. Export toàn bộ annotation qua API Label Studio.
2. Kiểm tra hình học/định dạng từng box (tràn biên, box suy biến, trùng lặp, lồng nhau, xoay, sai class, box bè ngang, box score thấp).
3. Chạy model độc lập `models/nano_vip_stage2/person_yolo26n_vip_vms_best.pt` (CPU, imgsz 416, conf 0.05) trên cả 7.295 ảnh, ghép detection ↔ box nhãn bằng IoU:
   - detection conf ≥ 0.5 **không** khớp box nào (IoU < 0.2) → nghi **sót người**
   - box nhãn **không** khớp detection nào (IoU < 0.05) → nghi **bắt nhầm vật thể**
   - khớp nhưng IoU 0.05–0.45 → nghi **box lệch / không khít**
4. Soi trực tiếp bằng mắt 40+ ảnh trong các nhóm nghi vấn để xác định tỉ lệ đúng/sai thực tế.

## 3. Phần KHÔNG có lỗi

- Không có box tràn biên ảnh, box suy biến (w/h ≈ 0), box trùng lặp (IoU > 0.7), box lồng nhau, box xoay.
- 100% region là `rectanglelabels` với label `person` — không có class lạ.
- Không có task thiếu annotation, không có annotation rỗng kiểu "đã tick hoàn thành mà không có gì".
- Box nhìn chung **khít**: tỉ lệ diện tích nhãn/model trên 17.997 box khớp tốt có trung vị 0,80 (nhãn còn khít hơn box model) → không có vấn đề box phình to diện rộng.
- Trong 2.188 ảnh 0 box, 2.015 ảnh không có detection nào ≥ 0,3 và mẫu soi trực tiếp đều là khung trống thật (phòng ăn, kho, hành lang) → phần lớn ảnh "0 box" là nhãn đúng.

## 4. Lỗi phát hiện được

### A. Sót người — 1.250 ảnh (17% dataset)

| Loại | Số ảnh | old (đã review) | new (chưa review) |
|---|---|---|---|
| Ảnh **0 box** nhưng có người | 71 | 28 | 43 |
| Ảnh **đã có box** nhưng thiếu người | 1.179 | 1.111 | 68 |

Độ tin cậy của detection bị sót: ≥0,7 → 230 ảnh; 0,6–0,7 → 511; 0,5–0,6 → 509.

Kiểm chứng bằng mắt:
- 18 ảnh nhóm "0 box": **11 ảnh đúng là có người bị bỏ sót**, 4 ảnh người chỉ nằm ở rìa khung, 2 ảnh model bắt nhầm (bàn/ghế) → tỉ lệ đúng khoảng 60–80%.
- 12 ảnh nhóm "thiếu người": **10 ảnh thiếu người thật**, 1 trùng box, 1 nghi ngờ → tỉ lệ đúng khoảng 80%.

Ảnh xác nhận bằng mắt (mở `?task=<id>` trong Label Studio):
`12536, 17773, 18878, 18590, 18187, 12468, 12608, 12605, 10096, 10121, 10074, 12272, 9728, 13799, 12218, 13702, 12674, 13782, 11959, 11902, 14810, 9663`

### B. Box bắt nhầm vật thể — 3.665 box (15% tổng box)

Box nhãn không có người trùng khớp theo model:

| Dải score của box | Số box |
|---|---|
| < 0,2 | 1.106 |
| 0,2 – 0,35 | 1.450 |
| ≥ 0,35 | 984 |
| không có score (nhập tay/import) | 125 |

Kiểm chứng bằng mắt 8 box score < 0,3: **6 box sai rõ** (kệ inox, mặt sàn, thùng nhựa, cột cửa), 2 box đúng (người đứng xa/mờ). 4 box không có score được soi: **4/4 sai** (thùng nhựa xanh, kệ, xe đẩy) → nhóm 313 box không score nên soát lại toàn bộ.

Ảnh có box sai đã xác nhận: `19504, 12653, 14749, 13416, 14415, 12638, 18905, 15221, 18051, 15237`
Ảnh có box không-score nhưng đúng: `9096, 9111, 9120, 9124`

### C. Box lệch / không khít cục bộ — 2.336 box

Box khớp người nhưng IoU với model chỉ 0,05–0,45 (thường lệch nửa thân hoặc bao cả 2 người). Mức ưu tiên thấp hơn A và B, nhưng ảnh hưởng trực tiếp chất lượng train.

### D. Box bè ngang bất thường — 532 box

Box có chiều rộng > 1,15 × chiều cao (người đứng thường cao gấp 2–4 lần rộng). Phần lớn là người ngồi/cúi nên hợp lệ, nhưng nên soát nhanh.

## 5. Nhóm task mới (1.828 task, id 16594–19903)

Đây là phần rủi ro nhất:
- 1.313/1.828 ảnh **không có box nào** (72%), trong đó 43 ảnh có người theo model.
- Log review nội bộ (`review_post5467/review_status.json`) ghi: mới review 302 ảnh, sửa 71 ảnh, **còn 1.531 ảnh chưa review** → khớp với phát hiện ở trên.

## 6. Tệp kết quả

- `reports/kiem_tra_nhan_nguoi_v2/A_anh_sot_nguoi.csv` — 1.250 ảnh nghi sót người, kèm số người sót, conf, kích thước box, link task.
- `reports/kiem_tra_nhan_nguoi_v2/B_box_nghi_sai_vat_the.csv` — 3.665 box nghi sai vật thể (task, score, kích thước).
- `reports/kiem_tra_nhan_nguoi_v2/images_summary.csv` — cả 7.295 ảnh kèm cờ lỗi và `verdict` (A / A2 / B / C / sạch).
- `scratch/ls_check/sheets/` — bảng ảnh đối chiếu (xanh = box nhãn, vàng = detection model) dùng để soi nhanh.

## 7. Giới hạn của lần kiểm tra

- Model đối chiếu là nano 5 MB chạy CPU ở 416 px — yếu hơn model production. Vì vậy:
  - một phần "sót người" là model tự bắt nhầm (bàn, ghế, cột);
  - một phần "box sai vật thể" thực ra là người mờ/xa mà model bỏ sót.
- Danh sách nên dùng như **hàng đợi review**, không phải kết luận cuối. Đã soi mắt 40+ ảnh, chưa soi hết 1.250 + 3.665 mục.
- Để chốt chính xác nên chạy lại model high-recall 1280 trên đúng các ảnh trong CSV rồi review người thật.

## 8. Thứ tự xử lý đề xuất

1. 71 ảnh 0 box có người (nhanh, sai rõ nhất).
2. 1.531 ảnh mới chưa review + 68 ảnh thiếu người trong nhóm mới.
3. 313 box không có score và 2.556 box score < 0,35 (nhóm bắt nhầm vật thể).
4. 1.111 ảnh cũ thiếu người (ưu tiên cảnh đông người: `Chia đồ 1`, `Sơ chế + rửa`, `Chìa đồ 2`).
5. 2.336 box lệch và 532 box bè ngang.


## 9. Đã sửa trực tiếp trên Label Studio (18/11/2026)

Cách làm: export lại trạng thái mới nhất (giữ 10 ảnh bạn vừa sửa tay, không đụng vào), sao lưu toàn bộ nhãn, rồi sửa bằng API.

- **Thêm người bị sót:** ứng viên do model 416px bắt (conf ≥ 0,5) phải được model 640px xác nhận lại (khớp IoU ≥ 0,3, conf ≥ 0,45). Kết quả: **1.063 box thêm**.
- **Xoá box không phải người:** chỉ xoá khi model không thấy người ở cả 416px (IoU < 0,05) và 1280px/640px (IoU < 0,10), đồng thời box có score thiếu hoặc < 0,35. Kết quả: **2.558 box xoá**.
- **Phục hồi ca xoá nhầm:** chạy lại 1280px trên 2.043 ảnh có box bị xoá, đưa lại **77 box** và bù **59 box** cho ảnh bị mất hết box mà vẫn có người.
- Tổng: **2.730 annotation** được ghi lại, 0 lỗi; 24.045 → 22.686 box.

Kiểm tra lại bằng cách chạy model độc lập trên toàn bộ 7.295 ảnh sau khi sửa:

| Chỉ số | Trước | Sau |
|---|---|---|
| Box trong project | 23.998 | 22.686 |
| Detection conf ≥ 0,5 không có box (thiếu người) | 1.655 (1.250 ảnh) | 574 (529 ảnh) |
| Box không khớp detection (nghi sai vật thể) | 3.665 | 1.216 |
| ... trong đó score thấp/không score | 2.686 | 206 |
| Ảnh 0 box mà model thấy người | 71 | 41 |

Chi tiết từng box đã sửa: FIX_da_them_nguoi_bi_sot.csv, FIX_da_xoa_box_sai.csv.
Bản sao lưu nhãn trước khi sửa: ls34_backup_truoc_khi_sua.json (dùng để hoàn tác nếu cần).

Chưa xử lý: 2.336 box lệch/khít chưa chuẩn và 532 box bè ngang — box tay vốn khít hơn box model nên không tự thay, cần review tay.

## 10. Soi mắt thủ công nhóm "sót người" (18/11/2026, tiếp mục 9)

Mục 9 mới chỉ dựa vào model. Đợt này soi **từng ảnh cắt zoom** quanh vùng nghi (box mục tô đỏ, detection khác tô vàng): 55 bảng × 20 ảnh cho nhóm "ảnh đã có box nhưng thiếu người" (1.088 ca) và 5 bảng cho nhóm "ảnh 0 box" (96 ca).

### Kết quả quan trọng: phần lớn "sót người" là báo nhầm có hệ thống

| Nguồn báo nhầm | Mô tả | Xử lý |
|---|---|---|
| Xe đẩy inox + khay nhựa | Camera "Sơ chế + rửa", conf 0,45–0,70, cùng một vị trí | loại |
| Tấm bảng trắng dựng tường | Camera "Phòng chờ 1", box cao gấp 2–3 lần rộng | loại |
| Cửa trượt trắng + tay nắm đỏ | Hành lang, box cao, cùng vị trí | loại |
| Cây quạt đứng trên chồng khay | Camera bếp | loại |
| Bếp nướng inox có ống dây | Camera bếp nướng, hàng trăm ca | loại |
| Bình nước xanh, thang nhôm xanh, ghế nhựa xếp chồng, khăn xanh phủ xe đẩy | Nhiều camera | loại |
| Người trong poster/ảnh treo tường | Không phải người thật trong cảnh | loại |

Ngược lại, ở các camera có người thật (bếp, chia đồ, kho, hành lang có người đi lại, bàn ăn đêm) tỉ lệ box đỏ đúng người rất cao; các ca người nằm/ngồi sàn, người cúi rửa, người bê thùng đều được giữ.

### Đã ghi vào Label Studio

- **629 box người** xác nhận bằng mắt trên **550 task** (ghi qua API, 0 lỗi; 8 box bị bỏ vì trùng box đã có).
- Toạ độ box lấy lại bằng model 960px (khớp nhất với box đã soi), không dùng toạ độ thô 416px.
- Tổng box trong project: **23.307** (trước đợt soi mắt: 22.686); số annotation hỏng: 0; task mất annotation: 0.
- Danh sách từng box: `SOI_MAT_da_them_nguoi.csv` (task, conf, kích thước, link task).

### Còn lại (chưa soi mắt)

| Nhóm | Số mục | Ghi chú |
|---|---|---|
| Box không khớp detection nào (nghi không phải người) | 1.216 | cần soi để xoá |
| Box bè ngang (w > 1,15h) | 477 | cần soi để tách/giữ |
| Box lệch / không khít | 2.365 | cần soi để nắn lại |

Ba nhóm này cần thêm ~170 bảng ảnh nữa; sẽ làm tiếp theo cùng cách (cắt zoom + box đỏ từng mục) trước khi coi bộ dữ liệu là "siêu sạch".
