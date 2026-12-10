# Báo cáo cá nhân · Day 23

- **MSSV:** `2A202604040`
- **Họ và tên:** Bùi Văn Thịnh
- **Tên nhóm:** `Nhom5anhdeptrai` (L2 - Ca chiều / class-b)

## Phần việc và bằng chứng

Theo phân công tại `TEAM.md`, em đảm nhận vai trò **Nhóm trưởng** (setup fork, phân công song song theo module, tích hợp & soát hồ sơ nộp) và trực tiếp phụ trách toàn bộ cụm kiểm chéo **Hồ sơ gói dữ liệu cabin (`hoso`)** tại module `src/qc_hoso.py` (đấu nối vào `src/kiem_cabin.py` và loại bỏ lời gọi `hoso_thieu_phieu_co_ban` ngây thơ trong `main()`):

1. **TODO-1 — Kiểm tra phiếu đồng ý thực chất (`kiem_hoso_phieu`):**
   - Chỉ yêu cầu phiếu với dữ liệu thật (`source == "real"`), không cờ nhầm các dòng `source == "synth"`.
   - Đối chiếu chéo `manifest.csv` với `phieu_dong_y.csv` theo đúng bảng mã quy tắc: thiếu mã phiếu (`thieu_phieu`), mã phiếu không tồn tại (`phieu_khong_ton_tai`), gắn nhầm phiếu của người khác (`phieu_sai_nguoi`), và phiếu không hợp lệ (`phieu_khong_hop_le`: `trang_thai == "da_rut"`, thiếu bất kỳ ô nào trong 6 mục tick `muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi`, hoặc `nguoi_tick != "nguoi_tham_gia"`).
2. **TODO-2 — Kiểm tra chia tập & ma trận phủ (`kiem_hoso_chia_tap_ma_tran`):**
   - Đối chiếu `chia_tap.csv` với `manifest.csv`: bắt ảnh/clip `synth` lọt vào tập `test` (`synth_trong_test`) và một `person_id` xuất hiện ở nhiều tập `train`/`test` gây rò rỉ dữ liệu (`ro_ri_nguoi`).
   - Kết nối `manifest.csv` (`source == "real"`) với `nguoi_tham_gia.csv` để đếm ma trận `(phu_kien × light)` so với ngưỡng `muc_tieu_moi_o` trong `muc_tieu.json`, gắn cờ các ô thiếu (`o_thieu`).
3. **Danh tính cơ bản & Tuỳ chọn (+) Danh tính nâng cao (`kiem_hoso_danh_tinh_co_ban`, `kiem_hoso_danh_tinh_nang_cao`):**
   - Tách rõ `danh_tinh_ten` (mẫu `Ho_Ten` cơ bản) và `danh_tinh_gps` (có từ khoá `GPS` **kèm** tọa độ thập phân hợp lệ `lat ∈ [-90, 90], lon ∈ [-180, 180]`), nhờ đó loại bỏ hoàn toàn lỗi cờ nhầm trên ghi chú `"GPS tắt"` / `"GPS tắt khi thu"`.
   - Mở rộng 3 quy tắc điểm cộng (+): `danh_tinh_ten_nang_cao` (bắt họ phổ biến tiếng Việt viết thường ngăn bằng dấu chấm/gạch như `tran.thi.binh_dms03.mp4` hoặc tên tiếng Việt có dấu), `danh_tinh_gps_nang_cao` (tọa độ thập phân không kèm chữ `GPS` như `21.0131, 105.7768`), và `danh_tinh_bien_so` (biển số xe Việt Nam như `30A-512.34`).
4. **Kết quả chấm thử & xác nhận cờ trên `CAB-B01`:**
   - Trên lô luyện `luyen/CAB-L01` (`cham_report.py`): đạt **11/11 (100%)** lỗi `hoso` bắt buộc (`ten_that`, `gps`, `thieu_phieu`, `phieu_da_rut`, `phieu_thieu_muc`, `synth_trong_test` ×2, `ro_ri_nguoi`, `o_thieu` ×3) và **0 cờ nhầm** trên hai bẫy hợp lệ (`CAB-L01-032` ghi chú `"GPS tắt"` và `CAB-L01-039` 21 ảnh `syn_*` để trống `consent_id`).
   - Trên lô chấm `lo/CAB-B01`: phát hiện **29 cờ `hoso`** (bao gồm đủ 3 cờ điểm cộng danh tính nâng cao: `tran.thi.binh_dms03.mp4`, `cab_2078.mp4`, `cab_2276.mp4`; cùng mẫu đối chứng hợp lệ `cab_2019.mp4` ghi `"GPS tắt khi thu"` không bị cờ). Đã tra cứu trực tiếp các bảng CSV và ghi **8 dòng xác nhận chi tiết (`T-001` đến `T-008`)** tại `ket-qua/issue_thinh.csv`.

5. **Phần việc nhận từ Phạm Phú Nguyên Hưng (đã rời nhóm):**
   - Test `luyen/CAB-L01` với `cham_report.py`: bắt buộc precision **100%**, recall **100%** (26/26), điểm script 40/40, vượt mục tiêu Recall ≥ 85% và Precision ≥ 75%.
   - Viết `ket-qua/prompt_ai.md` (prompt, 5 ca sai, 5 ca đúng, kết quả thử).
   - Kiểm mẫu ngoài cờ và tổng hợp Ô 4 (`report/team/group_report.md`), gồm quyết định lô Rework.

## Điều rút ra

- **Cùng là cờ phiếu đồng ý nhưng hướng xử lý pháp lý hoàn toàn khác nhau (`T-002`, `T-003`, `T-004`):**
  - Khi script báo `phieu_khong_hop_le`, người kiểm không được xử lý đồng loạt một kiểu mà phải mở `phieu_dong_y.csv` xem cột chi tiết:
    - Với `C021` (`P021`, `T-003`): `trang_thai = da_rut` từ `2026-12-01` → bắt buộc **xoá hoàn toàn** cả 5 clip thật, nhãn và thông tin chia tập, lập log xoá và báo ngay cho team model.
    - Với `C045` (`P045`, `nguoi_tick = nhan_vien`, `T-004`), `C026` (`P026`, `rut_lai = 0`) hoặc `cab_2033.mp4` (`thieu_phieu`, ghi chú `"phiếu gửi sau"`, `T-001`) → chỉ **tạm giữ (quarantine)** không đưa vào train/release cho tới khi người tham gia tự tay ký/tick lại phiếu hợp lệ.
    - Với `cab_2094.mp4` (`phieu_sai_nguoi`, `T-002`): mở đồng thời `manifest.csv` và `phieu_dong_y.csv` mới thấy người trong clip là `P002` (vốn đã có phiếu hợp lệ `C002`), chỉ do nhập nhầm mã `C001` của `P001` — đồng thời chính `P002` cũng đang bị chia tách `train=1, test=5` (`T-007`), nên cần sửa mã phiếu và gom tập của `P002` trong cùng một lượt rework.
- **Hiệu ứng dây chuyền sang ma trận phủ (`T-008`) và giới hạn phần có thể bỏ lọt:**
  - Script đếm `o_thieu` trên toàn bộ 300 dòng `source=real` đã thấy thiếu 3 ô thuộc nhóm `khau_trang` (`nang_gat`: 0/10, `dem_ir`: 7/10, `ham`: 8/10). Tuy nhiên khi kết hợp với kết quả kiểm phiếu ở Ô 2, `P045` (cũng thuộc nhóm `phu_kien = khau_trang`) có 4 clip bị tạm giữ do `nguoi_tick = nhan_vien`, làm số lượng clip `khau_trang` **sạch, dùng được ngay** thực tế còn thiếu sâu hơn con số thô của riêng hàm `o_thieu`.
  - Về giới hạn nhận diện danh tính (PII): regex trên `manifest.csv` bắt tốt họ tên phổ biến, tọa độ thập phân và biển số trong `file`/`ghi_chu`, nhưng có thể bỏ lọt họ hiếm/biệt danh viết liền không dấu ngăn cách, địa chỉ văn bản (tên đường/số nhà không kèm tọa độ), hoặc biển số/khuôn mặt người đi đường lọt trực tiếp trong khung hình video mà metadata không ghi.

