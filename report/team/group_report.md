# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nhóm Nhom5anhdeptrai (phần tổng hợp do Bùi Văn Thịnh phụ trách)   Ngày: 09/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Số liệu lấy từ `ket-qua/report_CAB-B01.csv` (78 cờ), sinh bằng `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv`. Danh sách issue: [`ket-qua/issue_list.csv`](../../ket-qua/issue_list.csv) (39 dòng).

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest (300 real, 54 synthetic), 56 phiếu, 110 người | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame, 11 sự kiện, 143.695 dòng điểm Bài 3 | 33 | 17 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn, 1.632 dòng pose | 16 | 9 |
| **Tổng** | | **78** | **52** |

Trên lô luyện CAB-L01, script đạt recall bắt buộc 100% (26/26) và precision bắt buộc 100% (`cham_report.py`: 40/40 điểm script, điểm cộng recall 5/5). Máy quét chỉ đặt câu hỏi, người xem ảnh mới quyết.

## 2. Người xem gì
- Đã mở ảnh/video/bảng: **35 cờ** (cách chọn: tất cả 9 cờ OMS mức cao + 5 cờ OMS khác (4 nâng cao, 1 `mat_na_trung`); DMS 13 cờ trải đủ 8 clip, gồm EAR, sự kiện, MAR và Bài 3; hồ sơ 8 cờ gồm phiếu, danh tính, chia tập, ma trận). Chi tiết ở `ket-qua/issue_list.csv`, ảnh ở `ket-qua/issue/`. File này có 39 dòng: 35 dòng là cờ của report hiện tại, 4 dòng còn lại (`H-014`, `H-016`…`H-018`) là ghế trẻ em trống hợp lệ mà bản script cũ đã cờ, giữ làm mẫu đối chứng nên không tính vào precision.
- Trong số đã mở: **34 lỗi thật**, 0 hợp lệ, 1 chưa chốt (`V-004`, điểm 27 Occluded + Outside cần xem video)  ->  precision ước lượng = 34/35 ≈ **97%**. Mẫu thiên về cờ mức cao nên con số này cao hơn precision toàn lô; cờ mức tb/thấp chưa mở hết (xem mục 3).
- Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ): **13 mục** (10 ảnh OMS `oms_0001, 0006, 0010, 0013, 0018, 0022, 0029, 0035, 0037, 0039` trong 26 ảnh không có cờ, gồm 4 ghế trẻ em trống `H-014`, `H-016`…`H-018`; 3 frame DMS `cab_1002` f300, `cab_1006` f300, `cab_1008` f40), thấy **0 lỗi** -> ước lượng lỗi lọt ≈ 0/13. Mẫu quá nhỏ, chưa đủ để nói lô không còn lỗi lọt. Hồ sơ chưa có mẫu kiểm tay ngoài cờ (script quét 100% dòng nhưng người chưa đối chiếu ngẫu nhiên).
- Hai mẫu hợp lệ đối chứng đã tìm thấy: `oms_0022` (cánh tay bắt ngang dây, mặt nạ có khoảng cắt quanh tay nên `mat_na_phu_tay` không cờ) và `oms_0029` (người bị che đã ghi `UNCERTAIN_SCOPE` nên `pose_thieu_scope` không cờ).

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được: box lỏng hoặc lệch khỏi người; người hoặc ghế trẻ em thiếu hẳn nhãn khi không còn dấu vết nào khác; đường biên mặt nạ dây vẽ sai hình nhưng không phủ tay hay trùng; điểm pose sai vị trí mà vẫn đúng thứ tự trái/phải; ghế trẻ em có nhãn trẻ nhưng thực tế trống; nội dung video lộ mặt người đi đường hoặc biển số trong khung hình (script chỉ đọc metadata); tên/biển số viết theo kiểu hiếm ngoài mẫu đã dựng; nhãn DMS sai nhưng tự nhất quán với sự kiện.
- Quy tắc còn báo nhầm nhiều:
  - `nhay_diem` (10 cờ mức tb trên B01; trên lô luyện 9/10 là nhầm): cả khuôn mặt dịch chuyển ở biên đoạn lỗi nên bị tính là điểm nhảy. Định sửa: bỏ cờ nằm sát biên đoạn đã có cờ khác.
  - `lech_kich_ban` (3 cờ B01; 2 nhầm trên lô luyện): đếm tổng số sự kiện nên bắt lẫn ca đã có cờ gốc. Định sửa: chỉ giữ khi không có cờ đoạn cùng clip.
  - `ghe_tre_khong_tre` **đã sửa**: bản cũ cờ cả 5 ghế trẻ em không có nhãn person (mức thấp). Mở cả 5 ảnh: 4 ghế trống hợp lệ (`H-014`, `H-016`…`H-018`), 1 **lỗi thật** (`H-015`, ảnh 36: trẻ trong ghế S3 không có box person). Nhãn không phân biệt được hai ca này (ca lỗi thật cũng không có person/item chồng lên), nên script nay đo độ lệch chuẩn độ sáng trong lòng ghế: trống ≈ 3, có trẻ ≈ 23–27, ngưỡng 10. Chỉ còn cờ ảnh 36 (mức tb); trên lô luyện vẫn bắt `thieu_tre`, hết 2 cờ nhầm ghế trống. Rủi ro: ngưỡng đo trên ảnh mô phỏng, ảnh thật (đồ chơi, chăn trong ghế) có thể cờ nhầm, cần đo lại.
  - `thieu_mat_na` bỏ qua người có `occluded=True` (dây bị che): có thể bỏ lọt ca thiếu mặt nạ thật ở người bị che một phần.
- Cờ mức tb và thấp chưa mở: `thu_tu_doc` (1 cờ `cab_1006` 122-188) và phần lớn `nhay_diem`.

## 4. Quyết định lô: Rework (không Release)
- Quyết định: **Rework toàn lô CAB-B01, không gửi khách.** Giữ riêng (Hold) 17 clip dính vấn đề đồng ý cho tới khi có phiếu hợp lệ; xóa 5 clip của P021.
- Lý do (dẫn mã issue):
  - Đồng ý và pháp lý: `T-003` (P021 đã rút đồng ý ngày 01/12/2026, 5 clip vẫn trong lô, phải xóa kèm nhãn), `T-004` (C045 tick hộ bởi nhân viên, 4 clip; C026 thiếu ô `rut_lai`, 5 clip), `T-001` (cab_2033, cab_2275 không có phiếu), `T-002` (cab_2094 gắn phiếu của người khác). Tổng 17 trên 300 clip thật.
  - Danh tính: `T-005` (tên thật trong tên file), `T-006` (tọa độ và biển số trong ghi chú).
  - Chia tập và phủ: `T-007` (P002 vừa train vừa test, 3 ảnh synthetic ở test), `T-008` (ô khẩu trang thiếu: `nang_gat` 0/10, `dem_ir` 7/10, `ham` 8/10).
  - DMS: 12 lỗi thật `L-001`…`L-008`, `V-001`…`V-003`, `V-005` (nhãn mắt sai, sự kiện lệch hoặc thiếu, điểm Bài 3 đảo trái/phải, trùng điểm, thiếu skeleton).
  - OMS: 14 lỗi thật `H-001`…`H-013`, `H-015` (trùng ghế, trẻ ở ghế lái, thiếu mặt nạ, mặt nạ phủ tay, pose đảo L/R, thiếu pose, trẻ trong ghế trẻ em thiếu nhãn).
- Việc phải xong trước khi gửi khách:
  1. Xóa dữ liệu P021 và lập biên bản; thu phiếu hợp lệ cho P045, P026, cab_2033, cab_2275 hoặc loại clip; sửa `consent_id` cab_2094.
  2. Đổi tên file và xóa tọa độ, biển số khỏi metadata (`T-005`, `T-006`).
  3. Sửa chia tập P002, đưa 3 ảnh synthetic về train; thu bổ sung tối thiểu 15 clip thật cho 3 ô khẩu trang.
  4. Sửa nhãn DMS và điểm Bài 3 theo `L-001`…`V-005`; chốt `V-004` sau khi xem video.
  5. Sửa nhãn OMS theo `H-001`…`H-013`, `H-015` (gán person child cho trẻ ở ảnh 36); mở nốt các cờ mức tb và thấp còn lại ở mục 3.
  6. Chạy lại `kiem_cabin.py` trên lô đã sửa và xem lại mẫu ngoài cờ (nên mở nhiều hơn 13 mục) trước khi quyết định Release.
