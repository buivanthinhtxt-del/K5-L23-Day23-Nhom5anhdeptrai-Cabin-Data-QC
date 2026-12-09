# Báo cáo cá nhân · Day 23

- **MSSV:** `2A202604040`
- **Họ và tên:** Bùi Văn Thịnh
- **Tên nhóm:** `Nhom5anhdeptrai` (L2 - Ca chiều / class-b — nhóm 4 thành viên)

## Phần việc và bằng chứng

Theo phân công cập nhật tại `TEAM.md` (nhóm 4 thành viên), em đảm nhận vai trò **Nhóm trưởng** (setup fork, tổ chức làm song song theo module, tích hợp `src/kiem_cabin.py`, chạy sinh `ket-qua/report_CAB-B01.csv`, gộp `ket-qua/issue_list.csv`), trực tiếp phụ trách toàn bộ cụm **Hồ sơ (`src/qc_hoso.py`)**, đồng thời thực hiện luôn phần **Quy tắc nhờ AI (`ket-qua/prompt_ai.md`)**, **kiểm mẫu ngoài cờ** và **Tổng hợp Ô 4 & quyết định lô (`report/team/group_report.md`)**:

1. **TODO-1 & TODO-2 — Kiểm tra phiếu đồng ý, chia tập và ma trận phủ (`src/qc_hoso.py`):**
   - `kiem_hoso_phieu` (`TODO-1`, thay thế `hoso_thieu_phieu_co_ban` trong `main()`): chỉ kiểm `source == "real"`, tách đúng 4 mã `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le` (`da_rut`, thiếu 1/6 mục tick, `nguoi_tick != "nguoi_tham_gia"`).
   - `kiem_hoso_chia_tap_ma_tran` (`TODO-2`): bắt ảnh `synth` lọt vào `test` (`synth_trong_test`), một `person_id` nằm ở cả `train` và `test` (`ro_ri_nguoi`), và đếm clip thật theo `(phu_kien × light)` phát hiện các ô thiếu (`o_thieu`).
2. **Danh tính cơ bản & Tuỳ chọn (+) Danh tính nâng cao (`kiem_hoso_danh_tinh_co_ban`, `kiem_hoso_danh_tinh_nang_cao`):**
   - Tách `danh_tinh_ten` và `danh_tinh_gps` (chỉ cờ khi chữ `GPS` đi kèm tọa độ hợp lệ, loại bỏ hoàn toàn cờ nhầm trên `"GPS tắt"` / `"GPS tắt khi thu"`).
   - Bổ sung 3 quy tắc điểm cộng (+): `danh_tinh_ten_nang_cao` (`tran.thi.binh_dms03.mp4`), `danh_tinh_gps_nang_cao` (`cab_2078.mp4` tọa độ không kèm chữ `GPS`), và `danh_tinh_bien_so` (`cab_2276.mp4` biển số `30A-512.34`).
   - Kết quả trên `luyen/CAB-L01`: bắt **11/11 (100%)** lỗi `hoso` bắt buộc với **0 cờ nhầm**; tích hợp cùng `qc_dms.py` và `qc_bai3.py` đạt **Precision bắt buộc = 100,0%**, **Recall bắt buộc = 84,6% (22/26)**.
3. **Quy tắc nhờ AI (`ket-qua/prompt_ai.md`):**
   - Xây dựng prompt chuẩn 4 phần (dữ liệu vào đã giả danh hóa, quy tắc guideline Ô 2, định dạng 7 cột đầu ra, ràng buộc thư viện chuẩn < 15 dòng/nhánh), chạy kiểm chứng trên **5 ca SAI cố ý (`5/5` cờ)** và **5 ca ĐÚNG (`0/5` cờ)**, ghi rõ 2 lỗi ở bản nháp đầu của AI (`source="synthetic"` vs `"synth"` và cờ trùng trên cùng phiếu) cùng cách hiệu chỉnh.
4. **Xác nhận cờ trên `lo/CAB-B01`, kiểm mẫu ngoài cờ & Tổng hợp Ô 4 (`report/team/group_report.md`):**
   - Trực tiếp kiểm và lập **13 dòng issue** (`T-001..T-010` và `O-001..O-003` tại `ket-qua/issue_thinh.csv`), trong đó có đủ **3/3 cờ OMS mức `cao`** hiện có (`ket-qua/issue/oms_0003.png`, `oms_0009.png`, `oms_0012.png`) và ca đối chứng **`hop_le`** (`T-010`, `cab_1006 122-188` mặt ngửa `head=up` với camera `taplo`, `ket-qua/issue/dms_cab_1006_f150.png`).
   - Gộp toàn nhóm thành **26 issue đã xác nhận** tại `ket-qua/issue_list.csv`, kiểm ngẫu nhiên **10 mục ngoài cờ** (4 dòng hồ sơ, 3 frame DMS, 3 ảnh OMS `oms_0001, 0002, 0004`), tổng hợp đầy đủ bảng thống kê 65 cờ, phân tích rủi ro bỏ lọt và lập quyết định **Rework / Hold** lô `CAB-B01` tại `report/team/group_report.md`.

## Điều rút ra

- **Cùng nhóm cờ nhưng quyết định xử lý khác hẳn nhau — phải đối chiếu dữ liệu gốc trước khi hành động:**
  - Ở phần **Hồ sơ (`T-001..T-004`)**: cùng liên quan cột `consent_id`, nhưng `C021` (`P021`, `trang_thai=da_rut`, `T-003`) bắt buộc **xóa vĩnh viễn** 5 clip + nhãn và báo team model; `C045` (`nguoi_tick=nhan_vien`, `T-004`), `C026` (`rut_lai=0`) và `cab_2033.mp4` (`thieu_phieu`, `T-001`) thì **tạm giữ (quarantine)** chờ ký lại phiếu tự nguyện; còn `cab_2094.mp4` (`phieu_sai_nguoi`, `T-002`) thực chất là lỗi nhập nhầm `C001` thay vì `C002` của `P002` (người cũng đồng thời bị rò rỉ `train/test` ở `T-007`).
  - Ở phần **Bài 3 (`T-009` vs `T-010`)**: `T-009` (`cab_1001 f=180`, `nhay_diem`) mở ảnh thấy cụm điểm `moingoai` trượt hẳn khỏi miệng nên là **`loi_that`** phải kéo lại điểm; ngược lại `T-010` (`cab_1006 f=150`, `thu_tu_doc`) mở ảnh kết hợp `manifest.csv` (`camera=taplo`, `head=up`) xác nhận người lái ngửa đầu nhìn từ camera thấp khiến mũi cao hơn mắt trên ảnh 2D — đây là ngoại lệ **`hop_le`**, tuyệt đối giữ nguyên.
- **Tác động dây chuyền và giới hạn phần có thể bỏ lọt:**
  - Ma trận phủ (`T-008`) đếm thô đã thiếu 3 ô `khau_trang` (`nang_gat` 0/10, `dem_ir` 7/10, `ham` 8/10), nhưng khi trừ tiếp 4 clip của `P045` (cũng đeo `khau_trang`) đang bị tạm giữ vì lỗi phiếu `C045`, lượng dữ liệu thật hợp lệ còn thiếu sâu hơn — chứng tỏ QC các ô trong hồ sơ phải được đọc liên thông chứ không tách rời.
