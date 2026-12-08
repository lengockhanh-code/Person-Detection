# Kết quả đánh giá model

Bản tổng hợp tối giản. Số liệu nguồn và ảnh kết quả thực tế được giữ trong `metrics.json` và `images/`.

## Nano Stage 2 — tập người-test 330 ảnh, nhãn đã rà soát (13/11/2026)

Checkpoint `models/nano_vip_stage2/person_yolo26n_vip_vms_best.pt`, imgsz 640, dung lượng 5.452.613 byte. Đánh giá trên 330 ảnh, 5.261 khung người từ bản nhãn Label Studio sau sửa lỗi; không huấn luyện lại.

| Chỉ số | Kết quả |
|---|---:|
| Precision tại điểm F1 do Ultralytics chọn | 86,89% |
| Recall tại điểm F1 do Ultralytics chọn | 77,10% |
| mAP50 | 87,79% |
| mAP50–95 | 50,44% |
| Precision / Recall tại confidence 0,15 | 83,28% / 79,74% |
| TP / FP / FN tại confidence 0,15; IoU 0,5 | 4.195 / 842 / 1.066 |
| Precision / Recall tại confidence 0,25 | 90,41% / 73,50% |
| TP / FP / FN tại confidence 0,25; IoU 0,5 | 3.867 / 410 / 1.394 |

mAP50 vượt 80%; Recall chưa đạt 80% ở các điểm báo cáo. mAP tính từ đường Precision–Recall, không phải mAP riêng tại confidence 0,15 hoặc 0,25. Hai ngưỡng cố định được báo cáo để đối chiếu, chưa chọn ngưỡng triển khai bằng tập test này.

Nhãn được L hỗ trợ rồi rà các vùng nghi sai/thiếu, chưa được nghiệm thu độc lập. Tất cả ảnh đều có nhãn người, nên chưa đo chất lượng trên tập nền hoàn toàn không có người. Các số liệu này là kết quả theo phiên bản nhãn hiện tại.

Kết quả chi tiết và biểu đồ: [metrics.json](../evaluation/nguoi_tap_test_330/nano_stage2_640/metrics.json), [đường Precision–Recall](../evaluation/nguoi_tap_test_330/nano_stage2_640/BoxPR_curve.png). Bản nhãn đánh giá được lưu riêng trong `evaluation/nguoi_tap_test_330/reviewed_test/`.

Phân tích ảnh sai: [bằng chứng và phân nhóm lỗi](../evaluation/nguoi_tap_test_330/nano_stage2_640/error_analysis/PHAN_TICH_ANH_SAI.md). Đã xác nhận trong mẫu có bỏ sót người cúi/che khuất, nhận nhầm thiết bị inox và lỗi nhãn còn sót. Các FP/FN thống kê chưa thể quy toàn bộ cho model.

## YOLO26-L nền tảng

# Phân tích model person — test đã hoàn tất trên Kaggle

Checkpoint: `models/trained/person_yolo26l_best.pt` — SHA256 `8da559196f10ee719bbe5e1a382fcd40c0e2006e888afa50145d13a4a27b636d`.
2.000 ảnh test, 5.355 box GT; checkpoint và confidence 0,35 được chọn bằng validation. Không train lại, không sửa nhãn test.

| Chỉ số | Kết quả |
|---|---:|
| mAP50 test | 82.11% |
| mAP50–95 test | 55.48% |
| Precision tại confidence 0,35 / IoU 0,5 | 84.92% |
| Recall tại confidence 0,35 / IoU 0,5 | 74.02% |
| F1 tại confidence 0,35 | 79.10% |
| TP / FP / FN theo GT nguồn | 3964 / 704 / 1391 |
| Cặp GT/pred có 0,1 ≤ IoU < 0,5 | 222 |

222 cặp định vị chưa đạt vẫn nằm trong tổng FP và FN, không cộng lại. 56 dự đoán trùng theo GT; 426 FP ứng viên còn lại cần xem ảnh để phân biệt vật thể nhầm với người chưa có GT. 421 FN có một dự đoán khớp nhưng confidence dưới 0,35 trong cache tối thiểu 0,1; các nhóm chẩn đoán có thể giao nhau.

## Điểm yếu được đo

- Người cao dưới 32 px khi ảnh được scale theo cạnh dài 960: TP 61/306, recall **19.93%**. Dưới 16 px: 0/32; 16–32 px: 61/274; 32–64 px: 274/652; 64–128 px: 570/889; từ 128 px: 3.059/3.508.
- Cảnh có từ 10 người: recall **54,17%** (715/1.320 GT). Đây là phân nhóm theo ảnh, không chứng minh mật độ là nguyên nhân độc lập với kích thước và che khuất.
- Đã xem cảnh phòng học có nhiều đầu người nhỏ bị che khuất, cảnh ngược sáng và cảnh trang phục hóa trang: nhiều người không được phát hiện đúng ở ngưỡng cố định.
- Có FP thật trên hành lý, mũ bảo hiểm/túi xe đạp, bù nhìn và hình con rồng. Các ảnh âm tính có dự đoán: 11/183 theo nhãn nguồn; tỷ lệ này không phải số báo động giả/giờ camera.
- Các box TP có IoU trung vị khoảng 0,88. Vẫn có 222 cặp định vị chưa đạt; cần phân biệt box model chưa khít với GT sai/không thống nhất.

## Vấn đề nhãn phát hiện khi rà ảnh

- `2124a2f7e1d17baa`: một box person ôm cả nhóm người. Nhiều dự đoán đúng từng người bị đánh FP.
- `0404bea3ac7150ca`: một box GT nằm trên vùng trụ/nền của ảnh giày; cần rà vị trí và quy tắc ảnh chỉ lộ bộ phận cơ thể.
- Có ảnh chỉ lộ tay/chân, ảnh phản chiếu, vùng người trong xe rất nhỏ và vùng hình in cần rà. Các trường hợp chưa chắc chắn được ghi riêng; không tự sửa bằng dự đoán model.

Đã xem trực tiếp **20 ảnh test được chọn** ở độ phân giải đầy đủ. Đây không phải chứng nhận rà thủ công toàn bộ 2.000 ảnh. Số liệu ở trên giữ nguyên theo GT nguồn, có thể bị ảnh hưởng bởi các vấn đề annotation.

## Hướng xử lý tiếp

1. Chuẩn hóa nhãn: một box cho một người vật lý; cách ly box nhóm, box sai vùng và ca tay/chân/hình in/phản chiếu còn mơ hồ. Giữ bản test hiện tại cố định và tạo phiên bản nhãn mới có lịch sử nếu cần sửa.
2. Bổ sung ảnh camera có người nhỏ/xa, đầu/vai bị che khuất, ngược sáng và trang phục làm việc; hard negatives thật gồm đồ treo, hành lý, mũ/bảo hộ và hình người giả.
3. Thử ROI/crop/tiling để người nhỏ có nhiều pixel hơn; đo đổi chác tốc độ/recall trên validation và video camera riêng. Không chỉ tăng model hoặc hạ confidence rồi kỳ vọng hết FN/FP.
4. Lịch sử 45 epoch có mAP validation cao nhất ở epoch cuối. mAP50–95 val 55,77% và test 55,48% khá gần nhau; chưa có cơ sở quy toàn bộ lỗi cho overfit.

Mở `review.html` để lọc FN / FP ứng viên / box lệch; đọc `manual_visual_review.csv` để xem nhận xét thực tế từng ảnh. Các CSV đầy đủ chứa kết quả của toàn bộ 2.000 ảnh test.


## YOLO26-L fine-tune camera khó

# So sánh hai model person trên cùng tập test

Hai checkpoint cố định; cùng Ultralytics 8.4.203, imgsz 1280, batch 4, confidence 0,35, IoU khớp 0,5, NMS IoU 0,7, max_det 300. mAP dùng confidence 0,001. Không train hoặc chọn ngưỡng bằng test.

| Tập test | Model | mAP50 | mAP50–95 | Precision | Recall | F1 | TP / FP / FN |
|---|---|---:|---:|---:|---:|---:|---|
| Bộ cũ: 2.000 ảnh | Cũ | 82.20% | 53.08% | 82.85% | 74.44% | 78.42% | 3986 / 825 / 1369 |
| Bộ cũ: 2.000 ảnh | Fine-tune | 78.28% | 50.72% | 81.56% | 70.85% | 75.83% | 3794 / 858 / 1561 |
| Camera khó: 1.009 ảnh | Cũ | 76.09% | 47.04% | 93.85% | 57.37% | 71.21% | 9282 / 608 / 6898 |
| Camera khó: 1.009 ảnh | Fine-tune | 81.70% | 53.73% | 88.91% | 68.83% | 77.59% | 11136 / 1389 / 5044 |

Bộ cũ: 2.000 ảnh: Δ mAP50–95 = -2.35 điểm %, Δ recall = -3.59 điểm %, FP +33, FN +192.

Camera khó: 1.009 ảnh: Δ mAP50–95 = +6.69 điểm %, Δ recall = +11.46 điểm %, FP +781, FN -1854.

Hai bộ test có phân phối khác nhau, vì vậy kết luận được tách theo bộ. Số liệu ảnh tĩnh theo nhãn nguồn; chưa phải số báo động giả/giờ camera. Confidence 0,35 là ngưỡng chung đã dùng cho model cũ, chưa tối ưu riêng cho model fine-tune.

## YOLO26-Nano

# Kết quả kiểm tra YOLO26n Stage 2

Kaggle `ldnghiu/train-person-nano-vip-stage2-640`: COMPLETE, đủ 50/50 epochs. Model `models/nano_vip_stage2/person_yolo26n_vip_vms_best.pt`: 5,452,613 byte (<6 MB), một lớp person, imgsz=640, đã load và inference thành công.

## Chỉ số từ results.csv

- Best theo mAP50–95/fitness: epoch 34; Precision 89.76%; Recall 77.40%; mAP50 86.63%; mAP50–95 56.44%.
- Epoch cuối 50: Precision 90,71%; Recall 76,46%; mAP50 85,84%; mAP50–95 55,79%.
- Peak mAP50 tại epoch 35: 87,15%; không đồng nhất với best.pt. Checkpoint đã strip epoch=-1; train_metrics trong checkpoint khớp hàng epoch 34.

## Test đối chứng

154/3.981 ảnh test 40k trùng hash chính xác với nguồn dữ liệu Stage 2. Đã loại tất cả 154 ảnh (cả nguồn train/val) khỏi benchmark chính, giữ 3.827 ảnh. Chưa loại mọi frame gần nhau/near-duplicate giữa các nguồn. Kết quả test đủ 3.981 ảnh được lưu riêng, không dùng làm kết luận chính.

| Tập đánh giá / model | Precision | Recall | mAP50 | mAP50–95 |
|---|---:|---:|---:|---:|
| stage1_clean_test | 83.64% | 61.15% | 71.95% | 43.65% |
| stage2_clean_test | 82.66% | 65.71% | 75.11% | 43.86% |
| stage1_cctv_val | 84.50% | 68.60% | 78.32% | 49.85% |
| stage2_cctv_val | 90.10% | 77.31% | 86.75% | 56.58% |

P/R trong bảng trên do Ultralytics chọn tại điểm F1; bảng sau là đếm thực ở confidence cố định, IoU khớp ≥0.5, một-một:

| Model / conf trên 3.827 ảnh | TP | FP | FN | Precision | Recall | Ảnh âm có FP |
|---|---:|---:|---:|---:|---:|---:|
| stage1_clean_test / 0.15 | 15524 | 7812 | 7349 | 66.52% | 67.87% | 17/132 |
| stage1_clean_test / 0.25 | 14304 | 3379 | 8569 | 80.89% | 62.54% | 10/132 |
| stage2_clean_test / 0.15 | 16872 | 9853 | 6001 | 63.13% | 73.76% | 6/132 |
| stage2_clean_test / 0.25 | 15675 | 4530 | 7198 | 77.58% | 68.53% | 3/132 |

## Nhóm khó và quyết định

- small_at_640: 291 ảnh, Recall conf=0.25 từ 56.25% → 49.70%.
- occluded: 1264 ảnh, Recall conf=0.25 từ 71.67% → 64.59%.

Các tag là proxy ở cấp ảnh: đếm toàn bộ người trong ảnh có tag; chưa phải Recall riêng từng bbox người nhỏ/che khuất. Chưa có benchmark gán tay riêng cho cúi người/ngược sáng hoặc từng loại xe máy/ghế/bình gas.

Stage 2 tăng điểm tổng và giảm báo nhầm trên ảnh hoàn toàn âm, nhưng giảm Recall ở một số nhóm cũ và tăng tổng FP trên ảnh có người. Có dấu hiệu đánh đổi kiến thức giữa miền dữ liệu; chưa thể xác nhận cơ chế catastrophic forgetting chỉ bằng các chỉ số này. Không thay đồng loạt Stage 1 trong VMS.

Đã chuẩn bị `next_training_overrides.yaml` bật freeze=10, lr0=0.001, cos_lr=True cho nhánh thử tiếp, kết hợp replay dữ liệu 40k và split camera/clip riêng. Chưa gửi hoặc khởi chạy lượt train mới. Với kiến trúc hiện tại freeze=10 đóng băng module 0..9; module backbone 10 (C2PSA) vẫn train. Nếu muốn khóa toàn backbone cần xác minh freeze=11.

## Kiểm tra dữ liệu và training

- Train: 3978 ảnh, 1713 nhãn rỗng (43.06%); val: 702 ảnh, 293 nhãn rỗng (41,74%). Log Kaggle khớp các số này và ghi tạo mới 0 nhãn rỗng. Chưa xác minh thủ công mọi ảnh rỗng thật sự không có người. Tỷ lệ ảnh rỗng đầu vào không phải tỷ lệ ảnh âm sau Mosaic/MixUp.
- 702 ảnh val là split random theo ảnh của lượt train, được ánh xạ từ danh sách Kaggle sang dữ liệu local. Chưa độc lập theo camera/clip; không dùng làm bằng chứng tổng quát hóa camera mới.
- Best epoch 34; train loss tiếp tục giảm nhưng Recall/mAP cuối thấp hơn peak, đặc biệt sau close_mosaic ở epoch 40. Đó là dấu hiệu plateau/suy giảm cuối lượt, chưa đủ để kết luận overfit nặng. Dùng best.pt thay last.pt.
- Kaggle Ultralytics 8.4.211; local 8.4.210, Torch CPU. Mọi đối chứng local cùng môi trường và tham số. Thời gian CPU ghi trong JSON là batch=8, không phải độ trễ VMS thực tế.
- erasing=0.4 trong args không chứng minh detection có Cutout; nguồn local chỉ áp dụng RandomErasing trong classification. Chưa thêm crop, pseudo-label hoặc distillation vào lượt đã hoàn tất. Teacher chỉ nên đề xuất nhãn để rà lại, giữ test ngoài pipeline tạo nhãn.
- Chưa đo false alarm/camera-giờ hoặc video sự kiện; chưa triển khai model vào VMS.

## Artifacts

`comparison.json`, `clean_proxy_groups.json`, `dataset_audit.json`, `source_overlap.json`, danh sách clean test và val, metrics/TP-FP-FN theo ảnh cùng đồ thị/ảnh dự đoán nằm trong thư mục báo cáo này. Model, gói tất cả checkpoints, results.csv, args và log đầy đủ nằm trong `models/nano_vip_stage2`. Tải ảnh dataset đã dừng sớm; thư mục combined_cctv_dataset/images là bản tải một phần và không dùng làm dataset test.


## Tra cứu sau dọn dẹp

Các đường dẫn cũ trong phần báo cáo trên là provenance của thí nghiệm. Tài liệu gốc trung gian đã được loại bỏ; số liệu đầy đủ nằm trong `metrics.json`. Ảnh minh chứng nằm trong `images/`; file PowerPoint duy nhất nằm trong `../slides/`.

Đã dừng công việc tải dataset theo yêu cầu. Dữ liệu local được giữ nguyên. Bản PowerPoint cuối gồm 29 slide, có ảnh inference thực tế của hai model trên ba ảnh bếp ăn Đông La; metadata nằm trong metrics.json.
