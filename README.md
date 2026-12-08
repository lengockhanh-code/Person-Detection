# Phát hiện người cho VMS CCTV

Dự án YOLO26-L và YOLO26-Nano; một lớp `person = 0`. Cấu trúc thư mục được sắp xếp ngày 13/11/2026.

## Tài liệu bàn giao

- **PowerPoint duy nhất:** [Báo cáo tiến độ](slides/Bao_cao_tien_do_Phat_hien_nguoi_YOLO26L_Nano.pptx), 29 slide, văn phong báo cáo quản lý. Ghi chú thuyết trình đã nhúng trong file.
- **Kết quả Nano:** [Báo cáo đối chứng](reports/KET_QUA_DANH_GIA.md).
- **Kết quả L:** [Test nền tảng](reports/KET_QUA_DANH_GIA.md), [đối chứng fine-tune](reports/KET_QUA_DANH_GIA.md).

## Cấu trúc chính

| Thư mục | Nội dung |
|---|---|
| `slides/` | Một bản PowerPoint cuối; không giữ PDF hoặc ảnh preview |
| `person_camera_40000/` | Release 40.000 ảnh nền tảng; giữ nguyên đường dẫn để không phá manifest và pipeline |
| `data/cctv_refine_2709/` | Bộ CCTV 2.709 ảnh, tách biệt với VMS |
| `data/person_trainingv2/` | 1.064 ảnh gán nhãn có trợ giúp model (9.020 box người), chưa dùng cho lượt train nào trong repo |
| `data/source_annotations/wepdtof/` | Nhãn nguồn phục vụ đối chiếu và phục hồi bbox |
| `evaluation/vms_dongla/` | 1.971 ảnh VMS/Label Studio, chỉ dùng đánh giá; kèm ZIP xuất gốc |
| `models/` | Checkpoint các phiên bản L, Nano và pretrained |
| `notebooks/` | Notebook phân theo bản L, Nano, tiền xử lý và đánh giá |
| `training/` | Mã huấn luyện, thu kết quả, đánh giá và kiểm tra tổ chức thư mục |
| `reports/` | Chỉ số, kiểm tra dữ liệu và bằng chứng đánh giá |
| `archives/` | Công cụ, phiên chạy và tài liệu lịch sử chưa cần thao tác thường xuyên |

## Model chính

| Phiên bản | Checkpoint |
|---|---|
| L nền tảng | `models/trained/person_yolo26l_best.pt` |
| L fine-tune camera khó | `models/trained/ngytfd_yolov2/best.pt` |
| L 40k | `models/trained/person_yolo26l_40k_best.pt` |
| L refine lần 1 | `models/refined_cctv_10epochs/person_camera_refine_10epochs_best.pt` |
| L refine lần 2 | `models/refined_cctv_stage2/person_camera_refine_stage2_best.pt` |
| L High Recall v2 | `models/high_recall_1280/person_camera_high_recall_v2_best.pt` |
| Nano Stage 1 | `models/nano_40k_stage1/person_yolo26n_40k_stage1_best.pt` |
| Nano Stage 2 đã train | `models/nano_vip_stage2/person_yolo26n_vip_vms_best.pt` |

## Trạng thái dữ liệu và công việc tiếp theo

- Việc sắp xếp thư mục **không sửa nhãn hoặc huấn luyện lại model**.
- Bộ CCTV 2.709 giữ nhãn gốc; vẫn cần xử lý các bbox nhỏ bị lọc và xây lại split theo camera/clip. Chưa coi đây là release đã sửa nhãn hoàn chỉnh.
- VMS chỉ dùng đánh giá cho nhánh mới. Nano Stage 2 cũ từng sử dụng bộ VMS, nên kết quả trên bộ này không phải kiểm chứng độc lập cho model cũ.
- Mốc Recall và mAP50 trên 80% là mục tiêu; chưa được nghiệm thu trên VMS độc lập.
- Đo recall theo nhóm điều kiện bằng `training/evaluate_recall_slices.py`; kết quả ở `reports/recall_slices/nano_s2_640/`, kế hoạch tăng recall ở `reports/KE_HOACH_RECALL_90_NANO.md`.
- Bản ZIP backup Kaggle (`_kaggle_transfer/`, ~12,9 GB) đã xóa ngày 16/11/2026 để giảm dung lượng; dữ liệu gốc vẫn nguyên và tạo lại được bằng `training/package_kaggle_backups.py`.
- Mã tạo slide và bằng chứng trình bày được lưu tại `archives/presentation_sources/`; thư viện tạo slide có thể cài lại khi cần. Không chạy lại mã lịch sử trước khi kiểm tra các đường dẫn.
- Lịch sử chuyển thư mục, đối chiếu hash và đường dẫn mới nằm trong `reports/metrics.json`. Các đường dẫn cũ ghi trong báo cáo lịch sử là provenance, không bị sửa hàng loạt.
