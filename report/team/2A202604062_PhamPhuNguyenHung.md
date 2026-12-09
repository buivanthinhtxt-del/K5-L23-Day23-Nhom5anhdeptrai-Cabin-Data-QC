# Báo cáo cá nhân · Day 23

- **MSSV:** `2A202604062`
- **Họ và tên:** Phạm Phú Nguyên Hưng
- **Tên nhóm:** `Nhom5anhdeptrai` (L2 - Ca chiều / class-b)

## Phần việc và bằng chứng

Theo `TEAM.md`, phần của bạn gồm: chạy `luyen/CAB-L01` với `cham_report.py`, kiểm mẫu ngoài cờ, viết `ket-qua/prompt_ai.md` và tổng hợp Ô 4 kèm quyết định lô.

1. **Chạy lô luyện** bằng `python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv` rồi `python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv`. Với đủ TODO-1…7 và các quy tắc nhóm, kết quả: recall bắt buộc **100% (26/26)**, precision bắt buộc **100%**, **40/40 điểm script**; điểm cộng recall 5/5. Ca hợp lệ duy nhất bị cờ là `CAB-L01-029` (ghế trẻ em trống), thuộc nhóm điểm cộng.
2. **Prompt nhờ AI (`ket-qua/prompt_ai.md`):** quy tắc `pose_dao_lr` (Bài 4), prompt đủ bốn phần, code ở `src/luat_ai.py`, bộ thử ở `tests/test_luat_ai.py`: 5 ca sai ra đủ 5 cờ, 5 ca đúng ra 0 cờ (kể cả khoanh tay), cả bộ `tests/` 10 passed. Thử thêm trên lô thật: lô luyện chỉ cờ ann=54 (đúng đáp án), lô chấm chỉ cờ ann=160.
3. **Kiểm mẫu ngoài cờ:** mở 6 ảnh OMS không có cờ (`oms_0001, 0006, 0013, 0022, 0029, 0035`) và 3 frame DMS không có cờ (`cab_1002` f300, `cab_1006` f300, `cab_1008` f40), không thấy lỗi. Có 2 mẫu hợp lệ đối chứng: `oms_0022` (tay bắt ngang dây, mặt nạ có khoảng cắt) và `oms_0029` (người bị che đã ghi `UNCERTAIN_SCOPE`).
4. **Ô 4 và quyết định lô (`report/team/group_report.md`):** số liệu lấy từ `ket-qua/report_CAB-B01.csv` (82 cờ: hồ sơ 29, DMS 33, OMS 20; 52 cờ mức cao) và `ket-qua/issue_list.csv` (35 issue: 33 lỗi thật, 1 hợp lệ, 1 chưa chốt). Quyết định: **Rework toàn lô**, giữ riêng 17 clip dính vấn đề đồng ý, xóa 5 clip P021 đã rút đồng ý.

## Điều rút ra

- **Precision ước lượng dễ bị thổi phồng.** 33/35 ≈ 94% chỉ tính trên các cờ đã mở, mà nhóm ưu tiên mở cờ mức cao. Cờ `nhay_diem` (10 cờ) không được mở nhiều, và trên lô luyện 9/10 cờ này là nhầm. Vì vậy trong Ô 4 nhóm ghi rõ con số này cao hơn precision toàn lô và liệt kê quy tắc còn báo nhầm nhiều.
- **Mẫu 9 mục ngoài cờ chưa đủ kết luận.** Không thấy lỗi trong 9 mục chỉ cho biết ước lượng lỗi lọt gần 0 với mẫu rất nhỏ; hồ sơ (`hoso`) chưa có mẫu kiểm tay ngoài cờ. Trước khi Release phải mở thêm mẫu.
- **Quyết định Rework thay vì Hold toàn lô.** Lỗi nặng nhất (phiếu rút, tick hộ, thiếu phiếu) khoanh được vào 17 trên 300 clip thật nên chỉ giữ riêng các clip đó; phần còn lại sửa nhãn rồi chạy lại script. Đây là cách phân biệt lỗi sửa được với lỗi phải loại dữ liệu.
