# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: Nhom5anhdeptrai
- Level/lớp: L2 - Ca chiều (class-b)
- URL fork public: https://github.com/buivanthinhtxt-del/K5-L23-Day23-Nhom5anhdeptrai-Cabin-Data-QC

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202604040 | Bùi Văn Thịnh | Setup repo, tích hợp `src/kiem_cabin.py`; **TODO-1** & **TODO-2** (`hoso`, bỏ `hoso_thieu_phieu_co_ban`); *(+)* `tuychon_danh_tinh_nang_cao`; xác nhận 4–5 cờ `hoso` vào `issue_list.csv`; soát fork & nộp | Phạm Phú Nguyên Hưng |
| 2A202604058 | Trần Nguyễn Phi Long | **TODO-3** (sự kiện ↔ frame, ngoài `GIA_TRI`, `chong_lan`) & **TODO-4** (EAR theo clip); *(+)* `tuychon_dms_mar_kich_ban`; mở `xem.py` xác nhận 4–5 cờ DMS vào `issue_list.csv` | Nguyễn Xuân Việt |
| 2A202604045 | Nguyễn Xuân Việt | **TODO-5** (Bài 3 Facial Landmark 50); *(+)* `tuychon_bai3_vi_tri`; mở `xem.py` xác nhận 4–5 cờ Bài 3 / DMS vào `issue_list.csv` | Trần Thành Hùng |
| 2A202603247 | Trần Thành Hùng | **TODO-6** (mặt nạ dây Bài 2) & **TODO-7** (Pose Bài 4); *(+)* `tuychon_oms_nang_cao`; mở `xem.py` xác nhận **toàn bộ cờ OMS mức `cao`** + mẫu OMS vào `ket-qua/issue/` & `issue_list.csv` | Bùi Văn Thịnh |
| 2A202604062 | Phạm Phú Nguyên Hưng | Test `luyen/CAB-L01` với `cham_report.py` (mục tiêu Recall ≥ 85%, Precision ≥ 75%); kiểm mẫu ngoài cờ; viết `ket-qua/prompt_ai.md` (5 sai + 5 đúng); tổng hợp **Ô 4** (`report/team/group_report.md`) & quyết định lô | Trần Nguyễn Phi Long |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Bùi Văn Thịnh (chính), cả nhóm code phần TODO | `src/kiem_cabin.py`, `src/qc_*.py` |
| Đối chiếu cờ DMS, OMS và hồ sơ | Trần Thành Hùng (OMS cao), Long & Việt (DMS/Bài 3), Thịnh (Hồ sơ) | `ket-qua/issue_list.csv`, `ket-qua/issue/` |
| Tổng hợp Ô 4 và quyết định lô | Phạm Phú Nguyên Hưng | `report/team/group_report.md`, `ket-qua/prompt_ai.md` |
| Soát fork và hồ sơ nộp | Bùi Văn Thịnh | `TEAM.md`, `ket-qua/report_CAB-B01.csv`, `report/team/<MSSV>_<HoTen>.md` |

> **Lưu ý làm song song:** Mỗi người có thể làm trên nhánh riêng hoặc viết code vào module riêng (`src/qc_hoso.py`, `src/qc_dms.py`, `src/qc_bai3.py`, `src/qc_oms.py`) và file `ket-qua/issue_<ten>.csv` để tránh conflict khi push. Mỗi thành viên tự tạo `report/team/<MSSV>_<HoTen>.md` và tự nộp URL fork + file Ô 5 (`local/tu_cham_<MSSV>.csv`) lên LMS.
