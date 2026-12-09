# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: **Bùi Văn Thịnh (`2A202604040`) — Nhóm `Nhom5anhdeptrai`**   Ngày: **09/12/2026**   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---:|---:|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest (`300` real, `54` synth) · 56 phiếu · 110 người · 354 dòng chia tập · 15 ô ma trận | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame · 11 sự kiện · 143.695 dòng điểm Bài 3 | 33 | 17 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn COCO (`97` person, `150` seatbelt, `10` child_seat, `7` item) · 96 bộ Pose 17 điểm | 23 | 12 |
| **Tổng cộng (`ket-qua/report_CAB-B01.csv`)** | **Toàn bộ lô `lo/CAB-B01`** | **85** | **55** |

> *Chi tiết phân bố 65 cờ theo mã quy tắc:*
> - **Hồ sơ (`29` cờ):** `phieu_khong_hop_le` (14), `synth_trong_test` (3), `o_thieu` (3, mức `tb`), `thieu_phieu` (2), `phieu_sai_nguoi` (1), `ro_ri_nguoi` (1), `danh_tinh_ten` (1), `danh_tinh_gps` (1), `danh_tinh_ten_nang_cao` (1), `danh_tinh_gps_nang_cao` (1), `danh_tinh_bien_so` (1).
> - **DMS & Bài 3 (`33` cờ):** `nhay_diem` (10, mức `tb`), `trung_point_id` (3), `lech_kich_ban` (3, mức `tb`), `su_kien_vs_frame` (2), `frame_thieu_su_kien` (2), `ear_vs_nhan` (2), `dao_trai_phai` (2), `end_nho_hon_start` (1), `su_kien_qua_ngan` (1), `gia_tri_khong_hop_le` (1), `chong_lan` (1), `thieu_skeleton` (1), `occ_va_out` (1), `mar_vs_nhan` (1, mức `tb`), `diem_ngoai_hop` (1), `thu_tu_doc` (1, mức `thap`).
> - **OMS (`23` cờ, `12` mức `cao`):** `ghe_tre_khong_tre` (5, `thap`), `thieu_mat_na` (3), `seat_theo_hong` (3, `tb`), `belt_khong_can_cu` (2, `tb`), `trung_ghe` (1), `tre_ghe_lai` (1), `thieu_thuoc_tinh` (1), `mat_na_trung` (1), `mat_na_phu_tay` (1), `pose_dao_lr` (1), `pose_occ_out` (1), `pose_thieu_scope` (1), `thieu_pose` (1), `ghe_tre_lech` (1, `tb`). Bài 2 & Bài 4 do `src/qc_oms.py` (TODO-6, TODO-7) và tuỳ chọn OMS nâng cao.

## 2. Người xem gì
- **Đã mở ảnh/video & đối chiếu bảng:** **35 nhóm cờ** ghi chi tiết trong `ket-qua/issue_list.csv` (cách chọn: **100% cờ OMS mức `cao`** [`12/12`: `O-001..O-012`, mở và xem từng ảnh bằng `xem.py`] + **8 mẫu đại diện đủ mọi loại lỗi Hồ sơ** [`T-001..T-008`, đại diện cho toàn bộ 29 cờ `hoso`] + **15 cờ DMS & Bài 3** phủ cả quy tắc bắt buộc lẫn nâng cao [`L-001..L-008`, `V-001..V-005`, `T-009..T-010`]).
- **Trong số 26 cờ đã mở:**
  - **24 lỗi thật (`loi_that`)**, **1 ca hợp lệ (`hop_le`: `T-010` — `cab_1006` đoạn `122-188` mặt ngửa `head=up` với camera `taplo`)**, và **1 ca lỗi dữ liệu cần xem thêm video gốc (`can_xem_them`: `V-004` — `cab_1006` đoạn `220-230` điểm 27 vừa `occluded=1` vừa `outside=1`)**.
  - **Precision ước lượng trên mẫu đã chốt:** `24 / 25 = 96,0%` *(hoặc `24 / 26 = 92,3%` nếu tính trên toàn bộ 26 dòng mở kiểm; lưu ý riêng cụm `nhay_diem` trên `cab_1002` có 8 cờ biên tại `f=30` và `f=61` là hệ quả phái sinh từ lỗi `dao_trai_phai` `30-60` ở `V-001`)*.
- **Mẫu kiểm tay ngoài cờ (ảnh/clip/dòng KHÔNG bị gắn cờ):** Đã kiểm ngẫu nhiên **10 mục sạch cờ**, gồm:
  - 4 dòng Hồ sơ (`cab_1001.mp4`, `cab_2019.mp4` có ghi chú bẫy `"GPS tắt khi thu"`, `cab_2100.mp4`, `syn_0004.png`) — đối chiếu `manifest.csv`, `phieu_dong_y.csv` (phiếu `hieu_luc`, đủ tick), `nguoi_tham_gia.csv` và `chia_tap.csv`; **chưa xem video**. `cab_2019` không có toạ độ GPS nên không phải lỗi lộ vị trí;
  - 3 đoạn frame DMS (`cab_1001 f=40`, `cab_1003 f=50`, `cab_1005 f=60`) mở bằng `src/xem.py`: nhãn `eye`/`mouth` khớp hình (f=50 mắt nhắm, f=60 đang nói);
  - 3 ảnh OMS (`oms_0001`, `oms_0002`, `oms_0004`) mở bằng `src/xem.py`: dây an toàn, mặt nạ, nhãn ghế khớp hình.
  - **Kết quả mẫu ngoài cờ:** Thấy **0 lỗi** trên 10 mục này. Đây là kiểm tra trên 10 mẫu, không phải thống kê, nên không dùng để ước lượng tỷ lệ lỗi lọt.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script hiện chưa thấy được:**
  1. *Quy tắc OMS Bài 2 & Bài 4:* đã tích hợp `qc_oms.py` (TODO-6, TODO-7, tuỳ chọn nâng cao). Trên lô luyện: mọi lỗi OMS bắt buộc đều bắt được (recall 100%). Còn rủi ro: cờ `thieu_mat_na` có thể là hệ quả của seat sai (`O-012`); `pose_dao_lr` chỉ bắt vai/hông nên cần kiểm cả skeleton khi sửa (`O-007`).
  2. *Lỗi ngữ nghĩa thị giác ngoài quy tắc hình học:* Bounding box `person`/`child_seat`/`item` vẽ lỏng hoặc lệch nhẹ biên, đối tượng `item` bỏ sót chưa vẽ box nào, khuôn mặt/biển số xuất hiện trực tiếp trên pixel ảnh mà không ghi trong `manifest.csv`, hoặc người lái ngáp khi đeo khẩu trang (`mouth=occluded`, không có điểm môi để tính `MAR`).
- **Quy tắc còn báo nhầm hoặc báo dư cần lưu ý khi hậu kiểm:**
  1. `nhay_diem` (Bài 3 `+`): phát sinh **8 cờ phụ** tại đúng hai frame biên `f=30` và `f=61` của `cab_1002` do đoạn `30-60` bị hoán đổi ID mắt/lông mày trái–phải (`V-001`), khiến tọa độ nhảy vọt tại ranh giới đảo nhãn. *Hướng cải tiến:* loại trừ các frame nằm sát biên đoạn đã bị cờ `dao_trai_phai`.
  2. `thu_tu_doc` (Bài 3 `+`, mức `thap`): báo cờ trên `cab_1006` (`122-188`, `T-010`) khi người lái ngửa mặt (`head=up`) trước camera `taplo` đặt thấp. *Hướng cải tiến:* kết hợp đọc cột `camera == "taplo"` và `head == "up"` để hạ cờ hoặc chỉ giữ mức gợi ý kiểm tay.

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định:** **REWORK (kèm HOLD khẩn cấp đối với các clip vi phạm pháp lý/đồng ý ở Ô 2 — tuyệt đối KHÔNG Release lô `CAB-B01` ở trạng thái hiện tại).**
- **Lý do (dẫn mã issue đã xác nhận):**
  1. **Vi phạm pháp lý & quyền riêng tư nghiêm trọng (mức chặn cứng — Blocker):**
     - Có **5 clip của `P021` đã rút đồng ý (`C021`, `trang_thai=da_rut`)** vẫn nằm trong gói dữ liệu và tập `train` (`T-003`); **2 clip thật không có phiếu đồng ý** (`T-001`: `cab_2033.mp4`, `cab_2275.mp4`); **9 clip dùng phiếu không hợp lệ** do nhân viên tick hộ (`C045`, 4 clip) hoặc thiếu tick mục `rut_lai` (`C026`, 5 clip) (`T-004`); và **1 clip gắn nhầm phiếu người khác** (`T-002`: `cab_2094.mp4`).
     - **Lộ PII trực tiếp trong tên file và ghi chú metadata:** họ tên thật (`T-005`: `tran.thi.binh_dms03.mp4`, `Nguyen_Van_An_ngap.mp4`), tọa độ GPS thực địa và biển số xe `30A-512.34` (`T-006`: `cab_2078.mp4`, `cab_2252.mp4`, `cab_2276.mp4`).
  2. **Sai lệch cấu trúc tập đánh giá & thiếu độ phủ (Ô 1, Ô 3):** Rò rỉ cùng một người `P002` sang cả `train` lẫn `test`, đồng thời để lọt **3 ảnh `synth` vào tập `test`** làm sai lệch kết quả benchmark (`T-007`); thiếu hụt dữ liệu thật ở **3 ô ma trận `khau_trang`** (`T-008`, đặc biệt `khau_trang|nang_gat` = `0/10`).
  3. **Lỗi nhãn cốt lõi ở cả DMS, Bài 3 và OMS:**
     - *DMS:* Lệch thời gian sự kiện ngáp +60 frame (`L-003`), bỏ sót sự kiện `eyes_closed` 48 frame (`L-004`) và `yawn` 52 frame (`L-008`), sự kiện chồng lấn (`L-006`) và gán sự kiện cho chớp mắt 6 frame (`L-007`), gán nhầm `eye=open` khi mắt nhắm thật (`L-002`) và bỏ trống `gaze` (`L-005`).
     - *Bài 3:* Bẹp điểm mắt trái do lóa kính (`L-001`), đảo trái/phải mắt & lông mày (`V-001`), trùng/thiếu `point_id` và thiếu cả cụm `longmayphai` (`V-002`, `V-003`), bật đồng thời `occluded + outside` (`V-004`), điểm rơi ra ngoài hộp mặt / trượt khỏi môi (`V-005`, `T-009`).
     - *OMS:* Gán trùng ghế `S5` cho người ngồi `S4` (`O-001`), gán tài xế người lớn ở `S1` thành `age=child` (`O-002`), bỏ sót thuộc tính `belt` (`O-003`); thiếu mặt nạ dây chéo (`O-004`, `O-012` do seat sai), hai mặt nạ lap trùng (`O-005`), mặt nạ phủ cổ tay phải (`O-006`), đảo L/R cả skeleton (`O-007`), điểm vừa occluded vừa outside (`O-008`), thiếu scope (`O-009`), thiếu pose (`O-010`); `O-011` (belt=fastened S5 không có căn cứ, không thấy dây); `O-008` (điểm 14 bị che nhưng ghi outside=1).
- **Việc phải xong trước khi gửi khách / bàn giao team model:**
  1. **Xử lý pháp lý & khử PII ngay lập tức:** Xóa vĩnh viễn 5 clip + nhãn của `P021` (`T-003`) và lập biên bản xóa; cách ly (quarantine) 11 clip thiếu phiếu/phiếu lỗi (`T-001`, `T-004`) tới khi ký lại phiếu tự nguyện hợp lệ; sửa mã phiếu `cab_2094.mp4` về `C002` (`T-002`); đổi tên 2 file lộ tên thật và xóa sạch tọa độ/biển số khỏi `manifest.csv` & `chia_tap.csv` (`T-005`, `T-006`).
  2. **Sửa chia tập & bù ma trận phủ:** Đưa `syn_0001..0003.png` từ `test` về `train`, gom toàn bộ 6 clip của `P002` về cùng một tập (`T-007`), và thu bổ sung tối thiểu 15 clip thật cho 3 ô `khau_trang` đang thiếu (`T-008`, cộng bù thêm số clip `khau_trang` của `P045` đang tạm giữ).
  3. **Rework nhãn DMS/Bài 3/OMS & chạy vòng QC lần 2:** Sửa các nhãn sự kiện/frame DMS (`L-002..L-008`) và điểm landmark Bài 3 (`L-001`, `V-001..V-005`, `T-009`, giữ nguyên `T-010`); sửa 12 nhãn OMS mức cao (`O-001..O-012`), chạy lại `qc_oms.py` trên 40 ảnh OMS rồi quét lại toàn bộ lô xác nhận sạch cờ mức `cao` trước khi chuyển sang **Release**.
