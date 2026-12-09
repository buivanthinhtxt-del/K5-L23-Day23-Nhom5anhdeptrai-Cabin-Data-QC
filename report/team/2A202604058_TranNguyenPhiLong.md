# Báo cáo cá nhân · Day 23

- **MSSV:** `2A202604058`
- **Họ và tên:** Trần Nguyễn Phi Long
- **Tên nhóm:** `Nhom5anhdeptrai` (L2 - Ca chiều / class-b)

## Phần việc và bằng chứng

Theo phân công tại `TEAM.md`, em phụ trách toàn bộ cụm kiểm chéo **DMS** (tách module riêng tại `src/qc_dms.py` và đấu nối vào 3 hàm tương ứng trong `src/kiem_cabin.py` để tránh xung đột với các thành viên còn lại):

1. **TODO-3 — Đối chiếu hai chiều `events.csv` ↔ `frames.csv`, nhãn ngoài `GIA_TRI` và sự kiện chồng lấn (`kiem_dms_su_kien_vs_frame`):**
   - Kiểm tra nhãn ngoài `GIA_TRI` (`gia_tri_khong_hop_le`), hai sự kiện cùng loại chồng lấn (`chong_lan`), chiều sự kiện → frame (`su_kien_vs_frame`: `eyes_closed` không chứa `eye=open`; `yawn`/`phone` có ≥ 50% frame khớp), và chiều frame → sự kiện (`frame_thieu_su_kien` bằng `runs()` theo ngưỡng `SO_FRAME_TOI_THIEU`: 16/30/30 frame, phủ ≥ 50%).
   - Xử lý biên tránh false positive: bỏ qua sự kiện đã đảo `start/end`, quá ngắn hoặc trùng chồng lấn khi kiểm chiều sự kiện → frame (tránh cờ nhầm `su_kien_vs_frame` trên ca chớp mắt `cab_9004 48-53`, `cab_1005 141-146` và ca chồng lấn `cab_1007 156-194`); chuẩn hoá `(min, max)` khi kiểm độ phủ để không cờ nhầm `frame_thieu_su_kien` trên sự kiện bị gõ đảo (`cab_9003`, `cab_1002`).
2. **TODO-4 — Đối chiếu EAR theo ngưỡng từng clip (`kiem_dms_ear`):**
   - Tính mức mắt mở bằng trung vị `EAR` trên các frame `eye=open` của **chính clip đó** (riêng từng mắt `mattrai`, `matphai`), gắn cờ `ear_vs_nhan` khi `eye=open` mà `EAR < 45%` mức mở liên tục ≥ 5 frame, sau đó gộp hai mắt nếu cùng rơi trên một đoạn để tránh nhân đôi cờ nhưng vẫn ghi rõ là tụt 1 mắt hay cả 2 mắt trong `chi_tiet`.
3. **Tuỳ chọn (+) — MAR & đối chiếu số sự kiện với `kich_ban.csv` (`kiem_dms_mar_kich_ban`):**
   - `mar_vs_nhan`: gắn cờ đoạn ≥ 10 frame có `MAR >= 0.50` nhưng `mouth != yawn` (ngưỡng 0.50 tách sạch nói chuyện `MAR <= 0.30` khỏi ngáp thật `MAR >= 0.58`).
   - `lech_kich_ban`: đối chiếu số sự kiện theo từng loại trong `events.csv` với cột `su_kien_ky_vong` của `kich_ban.csv` (cờ cấp clip, `vi_tri` để trống).
4. **Kết quả chấm thử & xác nhận cờ trên `CAB-B01`:**
   - Trên lô luyện `luyen/CAB-L01` (`cham_report.py`): bắt **5/5 (100%)** lỗi bắt buộc thuộc cụm DMS (`ngap_lech`, `nham_khong_su_kien`, `nhan_mat_sai`, `end_nho_hon_start`, `su_kien_qua_ngan`), **0 cờ nhầm** trên ca bẫy đeo kính (`CAB-L01-005`, `cab_9002`, trung vị EAR mở ~0.216) và ca khẩu trang (`CAB-L01-012`, `cab_9004`).
   - Trên lô chấm `lo/CAB-B01`: mở ảnh/frame và biểu đồ bằng `src/xem.py`, xác nhận **8 issue DMS** (`L-001` đến `L-008`) kèm ảnh bằng chứng tại `ket-qua/issue_long.csv` và `ket-qua/issue/dms_*.png`.
   - **Mẫu hợp lệ đối chứng cho phần (+) MAR:** `cab_1005` (kịch bản `DMS-05`: nói chuyện, `ket-qua/issue/dms_cab_1005_ear.png`) có hai đoạn `mouth=talk` kéo dài nhưng `MAR` chỉ đạt tối đa `0.295 < 0.50` nên không bị cờ nhầm, trong khi `cab_1008` (`124-175`, `L-008`) đạt `MAR TB=0.91`, `max=1.09` và hình ảnh `f=145` xác nhận ngáp thật bị bỏ sót.

## Điều rút ra

- **Ca tiêu biểu "cờ đúng nhưng sửa khác chỗ" (`L-001`, `cab_1003` đoạn `154-171`, cờ `ear_vs_nhan`):**
  - Nếu chỉ đọc cờ `ear_vs_nhan` mà tự động đổi `eye=open` thành `eye=closed`, dữ liệu sẽ bị sửa sai nghiêm trọng.
  - Khi xem `chi_tiet` của script thấy chỉ **1 mắt (`mattrai`)** tụt EAR (`TB=0.040 < 0.094`) còn `matphai` giữ nguyên mức mở (`~0.218`). Mở ảnh `ket-qua/issue/dms_cab_1003_f160.png` xác nhận ngay: người lái đang mở mắt bình thường nhưng có **đốm lóa trắng trên gọng kính trái**, kéo toàn bộ điểm Bài 3 `mattrai` (14–21) bẹp thành đường ngang.
  - So sánh trực tiếp với `L-002` (`cab_1004` đoạn `92-109`, `ket-qua/issue/dms_cab_1004_f100.png`): cùng mã cờ `ear_vs_nhan`, nhưng **cả hai mắt** cùng tụt EAR (`~0.053–0.063`) và ảnh cho thấy mắt nhắm thật → ca này mới sửa nhãn `eye=closed`, còn `cab_1003` phải giữ `eye=open` và sửa tọa độ điểm Bài 3.
- **Giới hạn của quy tắc & phần có thể bỏ lọt:**
  - `mar_vs_nhan` dùng ngưỡng cứng `0.50` hiệu quả với người mở miệng ngáp rõ, nhưng có thể bỏ lọt ngáp che miệng/khẩu trang (`mouth=occluded`, không có điểm môi) hoặc ngáp nhẹ mở miệng hẹp; ngược lại có thể cờ nhầm nếu người cười lớn hoặc hát kéo dài ≥ 10 frame — do đó mọi cờ `mar_vs_nhan` đều phải kiểm lại bằng `xem.py` trước khi sửa nhãn.
  - `lech_kich_ban` chỉ đếm tổng số sự kiện cấp clip, nên không phát hiện được ca đủ số lượng nhưng đặt sai vị trí thời gian (như `cab_1001` có đủ 2 sự kiện `yawn` nhưng sự kiện thứ 2 bị lệch +60 frame — phải dựa vào `su_kien_vs_frame` và `frame_thieu_su_kien` ở TODO-3 mới bắt được).
