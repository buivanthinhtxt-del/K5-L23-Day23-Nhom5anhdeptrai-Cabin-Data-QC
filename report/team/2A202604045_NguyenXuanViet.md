# Báo cáo cá nhân · Day 23

- **MSSV:** `2A202604045`
- **Họ và tên:** Nguyễn Xuân Việt
- **Tên nhóm:** `Nhom5anhdeptrai` (L2 - Ca chiều / class-b)

## Phần việc và bằng chứng

Theo phân công tại `TEAM.md`, em phụ trách **TODO-5 (Bài 3, Facial Landmark 50)** và tuỳ chọn **(+) `tuychon_bai3_vi_tri`**, đồng thời xác nhận 4–5 cờ Bài 3/DMS trên lô chấm. Code nằm trong module riêng `src/qc_bai3.py`, được đấu nối vào `todo5_bai3_cau_truc` và `tuychon_bai3_vi_tri` trong `src/kiem_cabin.py`.

1. **TODO-5 — cấu trúc điểm Bài 3 (`kiem_bai3_cau_truc`):**
   - `trung_point_id`: cùng một `point_id` xuất hiện > 1 lần trong một group, hoặc group thiếu điểm trong 0–49 (ghi rõ danh sách điểm thiếu trong `chi_tiet`).
   - `thieu_skeleton`: một skeleton không có dòng điểm nào trong frame.
   - `occ_va_out`: điểm vừa `occluded=1` vừa `outside=1`.
   - `dao_trai_phai`: trung bình x của `mattrai` (14–21) ≥ `matphai` (22–29), hoặc `longmaytrai` (0–4) ≥ `longmayphai` (5–9). Trái/phải tính theo ảnh.
   - Các frame liền nhau được gộp bằng `gop_frame()` để báo theo đoạn `a-b`.
2. **(+) Vị trí Bài 3 (`kiem_bai3_vi_tri`):**
   - `diem_ngoai_hop` (mức `tb`): điểm không Outside nằm ngoài hộp mặt `face_x1..face_y2` của frame.
   - `nhay_diem` (mức `tb`): dịch chuyển trung bình của một skeleton giữa hai frame liền nhau > 10% bề rộng mặt. Ban đầu em dùng điểm xa nhất, nhưng nhiễu hơn nên đã đổi sang trung bình.
   - `thu_tu_doc` (mức `thap`): mắt (14–29) phải nằm trên mũi (10–13) và mũi trên miệng (30–49). Đây là câu hỏi mức thấp vì mặt ngửa với camera táp-lô có thể hợp lệ.
3. **Kết quả chấm thử trên lô luyện `luyen/CAB-L01`** (`cham_report.py`):
   - Lỗi bắt buộc Bài 3: bắt **3/3** (`CAB-L01-004` đảo trái/phải, `CAB-L01-007` trùng point, `CAB-L01-008` Occluded+Outside).
   - Điểm cộng Bài 3: bắt **2/2** (`CAB-L01-002` nhảy điểm, `CAB-L01-011` điểm ngoài hộp). Không có điểm cộng nào của `thu_tu_doc` trong đáp án.
   - Toàn lô luyện, chạy lại trên bản repo hiện tại (commit `f527fed`, đã ghép đủ TODO-1…7): precision bắt buộc **100%**, recall bắt buộc **100% (26/26)**, 40/40 điểm script. Lúc em mới chỉ có phần Bài 3 (trước khi ghép `hoso` và `oms`), kết quả là precision 38,9%, recall 53,8% (14/26); số này không còn là kết quả hiện tại.
   - Điểm cộng toàn lô: recall 5/5 ở bản cuối, precision 26,3%. Lý do precision thấp chủ yếu là 9 cờ `nhay_diem` nhầm, phần lớn quanh frame 160 và 191 của `cab_9002`.
4. **Xác nhận cờ trên lô chấm `lo/CAB-B01`:** chạy `kiem_cabin.py` (bản cuối ghép đủ TODO-1…7 ra 82 cờ), chọn 5 cờ Bài 3/DMS và mở từng frame bằng `src/xem.py dms`. Kết quả ghi trong `ket-qua/issue_viet.csv`, ảnh bằng chứng ở `ket-qua/issue/dms_cab_1002_f45.png`, `dms_cab_1005_f205.png`, `dms_cab_1006_f50.png`, `dms_cab_1006_f225.png`, `dms_cab_1007_f90.png`.

| Mã | Clip / đoạn | Quy tắc | Kết luận |
|---|---|---|---|
| V-001 | `cab_1002` 30–60 | `dao_trai_phai` | Lỗi thật: nhóm xanh (`mattrai`, `longmaytrai`) nằm bên phải ảnh |
| V-002 | `cab_1005` 200–209 | `trung_point_id` | Lỗi thật theo bảng: hai dòng point 20, thiếu 21. Ảnh không đọc được vì các điểm mí chồng nhau |
| V-003 | `cab_1006` 20–80 | `thieu_skeleton` | Lỗi thật: không có điểm 5–9 (`longmayphai`) ở phía phải ảnh |
| V-004 | `cab_1006` 220–230 | `occ_va_out` | Chưa quyết: điểm 27 ghi cả Occluded và Outside, nhưng ảnh không thấy vật che ở mắt phải |
| V-005 | `cab_1007` 90 | `diem_ngoai_hop` | Lỗi thật: điểm 11 nằm lơ lửng ngoài khuôn mặt |

## Điều rút ra

- **Cờ đúng nhưng cần đọc kỹ về trái/phải.** `V-001` (`cab_1002`) báo hai cờ `dao_trai_phai` trên cùng đoạn 30–60: một cho mắt/mí, một cho `longmay`. Cả hai đều đúng về hiện tượng, nên chỉ cần đổi lại Point ID theo ảnh một lần. Nếu đổi theo từng cờ thì sẽ đổi hai lần và làm sai lại dữ liệu.
- **Có cờ chỉ đúng về dữ liệu, không đúng về hình.** `V-002` và `V-004` không thể kết luận chỉ bằng mắt. `V-004` là ví dụ rõ nhất: script báo điểm 27 vừa bị che vừa nằm ngoài, nhưng ảnh không có vật che ở đúng chỗ đó. Em không tự chọn trạng thái cho điểm này mà để người phụ trách xem video rồi chốt.
- **Biên đoạn gây nhiễu cho cờ nhảy điểm.** Ở `cab_9002` và `cab_1002`, cả khuôn mặt dịch chuyển trong một frame ở đúng biên đoạn lỗi (160, 191). Đây là dữ liệu có thật nhưng không phải lỗi một điểm. Nếu muốn giảm cờ nhầm, cần thêm điều kiện loại các cờ nằm sát biên đoạn đã có cờ khác. Em chưa làm điều này vì chưa đủ mẫu để chắc chắn.
- **Chưa kiểm được `thu_tu_doc`.** Script báo 1 cờ mức thấp trên `CAB-B01`, nhưng em chưa mở ảnh để xác nhận, nên không đưa vào báo cáo như một bằng chứng.
- **Có thể bỏ lọt.** Điểm bị che bởi vật thể lớn (như ví dụ `cab_1006` f50, nơi một vật trắng che phía trái) có thể làm trung bình x lệch và cho kết quả đảo trái/phải sai. Em chưa kiểm tra riêng trường hợp này.
