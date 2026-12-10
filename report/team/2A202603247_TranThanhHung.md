# Báo cáo cá nhân · Day 23

- **MSSV:** `2A202603247`
- **Họ và tên:** Trần Thành Hùng
- **Tên nhóm:** `Nhom5anhdeptrai` (L2 - Ca chiều / class-b)

## Phần việc và bằng chứng

Theo `TEAM.md`, phần của bạn gồm **TODO-6** (Bài 2, mặt nạ dây an toàn), **TODO-7** (Bài 4, pose 17 điểm) và tuỳ chọn **(+) OMS nâng cao**, cộng với xác nhận toàn bộ cờ OMS mức `cao` trên CAB-B01. Code nằm trong module riêng `src/qc_oms.py`, đấu nối vào `todo6_bai2_mat_na`, `todo7_bai4_pose` và `tuychon_oms_nang_cao` trong `src/kiem_cabin.py`.

1. **TODO-6 — mặt nạ dây (`kiem_oms_mat_na`):** vẽ polygon COCO ra ảnh nhị phân bằng `PIL.ImageDraw.polygon`, so pixel bằng numpy.
   - `thieu_mat_na`: person `belt=fastened` mà cùng ghế không có mặt nạ `diagonal`. Bỏ qua người `occluded=True` vì dây bị che thì thiếu mặt nạ là bình thường.
   - `mat_na_phu_tay`: cổ tay Visible (pose 10, 11: có toạ độ, không Occluded, không Outside) nằm trong mặt nạ `diagonal` của đúng ghế.
   - `mat_na_trung`: hai mặt nạ cùng ảnh trùng hơn 30% diện tích mặt nạ nhỏ hơn.
2. **TODO-7 — pose (`kiem_oms_pose`):** `thieu_pose` (person không có skeleton), `pose_occ_out` (một điểm vừa Occluded vừa Outside), `pose_thieu_scope` (dưới 6 điểm Visible, còn mốc đầu 1–5, mà scope khác `UNCERTAIN_SCOPE`), `pose_dao_lr` (x(7) phải nhỏ hơn x(6) và x(13) nhỏ hơn x(12)). Không kiểm cổ tay: khoanh tay là hợp lệ. Vai và háng đảo trên cùng một người gộp thành một cờ.
3. **(+) OMS nâng cao (`kiem_oms_nang_cao`):** `seat_theo_hong` (trung điểm pose 12–13 nằm trong vùng ghế nào của `so_do_ghe.json`), `belt_khong_can_cu` (`fastened` mà hai vai không Visible), `ghe_tre_lech` (person nằm trong box `child_seat` nhưng khác seat), `ghe_tre_khong_tre` (ghế trẻ em không có nhãn person nhưng lòng ghế có hình người: std độ sáng > 10, mức tb).
4. **Kết quả chấm thử:**
   - Lô luyện `luyen/CAB-L01` (`cham_report.py`): trước khi có `qc_oms.py` bỏ lọt 4 lỗi OMS bắt buộc (`mask_phu_tay`, `pose_dao_lr`, `pose_thieu_scope`, `that_day_khong_mask`), recall bắt buộc 84,6%, 33/40 điểm. Sau khi có: recall bắt buộc **100% (26/26)**, precision **100%**, **40/40 điểm**; điểm cộng recall 5/5.
   - Lô chấm `lo/CAB-B01`: 16 cờ OMS, trong đó **9 cờ mức cao**. Đã mở ảnh bằng `src/xem.py oms` cho cả 9 cờ, kèm 5 cờ OMS nâng cao và 4 ghế trẻ em trống làm đối chứng (bản cũ có cờ, bản sửa không cờ). Kết quả ở `ket-qua/issue_hung.csv` (`H-001`…`H-018`), ảnh ở `ket-qua/issue/oms_*.png`; 14 lỗi thật, 4 hợp lệ.

| Mã | Ảnh | Quy tắc | Kết luận |
|---|---|---|---|
| H-001 | 3 | `trung_ghe` | Lỗi thật: #18 ngồi S4 nhưng ghi S5 |
| H-002 | 9 | `tre_ghe_lai` | Lỗi thật: người lái bị ghi `child` |
| H-003 | 12 | `thieu_thuoc_tinh` | Lỗi thật: thiếu `belt` dù thấy rõ dây |
| H-004 | 17 | `thieu_mat_na` | Lỗi thật: thiếu mặt nạ diagonal S2 |
| H-005 | 21 | `mat_na_phu_tay` | Lỗi thật: mặt nạ tô cả cổ tay phải |
| H-006 | 23 | `pose_dao_lr` | Lỗi thật: đánh số L/R ngược cả người |
| H-007 | 26 | `pose_occ_out` | Lỗi thật: điểm 14 chỉ nên là Occluded |
| H-008 | 28 | `pose_thieu_scope` | Lỗi thật: 5/17 điểm, thiếu `UNCERTAIN_SCOPE` |
| H-009 | 31 | `thieu_pose` | Lỗi thật: #206 không có skeleton |
| H-015 | 36 | `ghe_tre_khong_tre` (tb) | Lỗi thật: trẻ trong ghế trẻ em S3 không có box person |

## Điều rút ra

- **Cờ đúng nhưng sửa khác chỗ: `pose_occ_out` (`H-007`).** Script báo điểm 14 của #180 vừa Occluded vừa Outside. Không phải xóa điểm: ảnh `oms_0026` cho thấy điểm nằm trong khung ảnh, bị lưng ghế phía trước che, nên chỉ bỏ cờ Outside, giữ Occluded. Nếu sửa theo cờ bằng cách đánh Outside thì mất toạ độ và sai nghĩa.
- **Hai mẫu hợp lệ không được cờ nhầm.** `oms_0022`: cánh tay bắt ngang dây chéo, mặt nạ có khoảng cắt quanh tay nên `mat_na_phu_tay` không cờ (đúng). Khoanh tay (cổ tay chéo nhau) trên lô luyện (`CAB-L01-024`) không bị `pose_dao_lr` cờ vì quy tắc không kiểm cổ tay.
- **Cờ nhầm ban đầu và cách xử lý.** Lần chạy đầu `thieu_mat_na` cờ nhầm 2 người trên lô luyện: một người bị gán nhầm ghế (mặt nạ nằm ở ghế khác) và một người bị che ngực (`belt` lẽ ra là `unknown`). Cả hai đều là lỗi đã có cờ gốc riêng (`seat_theo_hong`, `belt_khong_can_cu`). Nhóm cho `thieu_mat_na` bỏ qua người `occluded=True`; cả hai ca hết cờ nhầm và recall không giảm trên lô luyện.
- **Giới hạn.** `thieu_mat_na` bỏ qua người bị che nên có thể lọt ca thiếu mặt nạ thật ở người bị che một phần. `ghe_tre_khong_tre` bản cũ cờ cả 5 ghế trẻ em không nhãn; mở ảnh thấy 4 ghế trống, 1 trẻ thiếu nhãn (`H-015`). Nhãn không phân biệt được hai ca, nên đã sửa script nhìn lòng ghế (std độ sáng > 10). Nay chỉ cờ ảnh 36; ngưỡng đo trên ảnh mô phỏng, cần đo lại với ảnh thật. Script không thấy được mặt nạ vẽ sai hình mà không phủ tay hay trùng nhau.
