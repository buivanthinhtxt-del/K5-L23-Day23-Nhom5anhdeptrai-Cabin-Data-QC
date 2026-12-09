# Nhờ trợ lý AI viết một quy tắc kiểm — Day 23 · chặng 4

Quy tắc chọn: **Bài 4 · pose đảo L/R** (mã `pose_dao_lr`). Code do trợ lý AI viết từ prompt dưới đây, nằm ở
[`src/luat_ai.py`](../src/luat_ai.py); bộ thử 5 sai + 5 đúng ở [`tests/test_luat_ai.py`](../tests/test_luat_ai.py).
Chỉ dán tên cột và vài số toạ độ tự dựng, không dán ảnh hay video.

## Prompt (đủ bốn phần)

> **1. Dữ liệu vào.** `oms/pose_points.csv`, các cột `image_id, person_ann_id, point, x, y, occluded, outside, scope`.
> `point` đánh số 1–17, toạ độ x, y tính bằng pixel trên ảnh 1280×800. Điểm Outside để trống x, y.
> Hàm nhận `diem`: dict `point -> (x, y)` của một người, chỉ gồm điểm có toạ độ.
>
> **2. Quy tắc (chép từ guideline Day 22 và README Day 23, không tự đoán).** Trái/phải tính THEO ẢNH: L = bên trái ảnh = số lẻ,
> R = bên phải ảnh = số chẵn. Vai: 7 là L, 6 là R. Háng: 13 là L, 12 là R. Đúng khi x(7) < x(6) và x(13) < x(12).
> KHÔNG kiểm cổ tay (10, 11): người khoanh tay là hợp lệ. Thiếu điểm nào thì bỏ qua cặp đó.
>
> **3. Kết quả ra.** Trả list tên cặp bị đảo (`"vai"`, `"hong"`), list rỗng nếu đúng. Từ list đó nhóm ghi một dòng
> report với `phan=oms`, `doi_tuong=image_id`, `vi_tri=ann=<person_ann_id>`, `quy_tac=pose_dao_lr`, `muc=cao`, `bai=Bài 4`.
>
> **4. Ràng buộc.** Chỉ thư viện chuẩn, dưới 15 dòng, không đọc ảnh hay video, không sửa dữ liệu.

## Kết quả thử

Chạy `python -m pytest -q tests/test_luat_ai.py`: **2 passed**. Cả bộ `tests/`: 10 passed.

**5 ca SAI cố ý → ra đủ 5 cờ** (dữ liệu tự dựng, người ngồi thẳng với vai x=200/400, háng x=240/360):

| Ca | Cách làm sai | Kết quả |
| --- | --- | --- |
| S1 | đổi chỗ x của vai 6 và 7 | cờ `vai` |
| S2 | đổi chỗ x của háng 12 và 13 | cờ `hong` |
| S3 | đảo cả vai và háng (giống ann=160 thật) | cờ `vai`, `hong` |
| S4 | x(7) bằng x(6), không nhỏ hơn | cờ `vai` |
| S5 | háng 13 lệch sang phải của 12 | cờ `hong` |

**5 ca ĐÚNG → 0 cờ:**

| Ca | Mô tả | Kết quả |
| --- | --- | --- |
| D1 | ngồi thẳng, đủ điểm | 0 cờ |
| D2 | khoanh tay: cổ tay 10 ở trái, 11 ở phải (bắt chéo) | 0 cờ (đúng, không kiểm cổ tay) |
| D3 | háng Outside, không có toạ độ | 0 cờ |
| D4 | nghiêng người sang phải nhưng thứ tự vẫn đúng | 0 cờ |
| D5 | thiếu vai, háng đúng | 0 cờ |

**Thử thêm trên dữ liệu lô thật** (đọc `pose_points.csv`, chưa mở ảnh trong bước này):

- `luyen/CAB-L01`: 32 người, cờ đúng một người là ann=54, khớp đáp án `CAB-L01-023`. Ann=63 (khoanh tay, `CAB-L01-024` hợp lệ) không bị cờ.
- `lo/CAB-B01`: 96 người, cờ đúng một người là ann=160. Đã mở ảnh `oms_0023` xác nhận đảo thật, ghi ở issue `H-006`.

## Chỗ phải sửa code AI viết

- Bản đầu của hàm chạy đúng cả 10 ca và cả hai lô, nên không phải sửa logic.
- Phần phải tự quyết là ranh giới: **thiếu điểm thì bỏ qua cặp đó** (ca D3, D5). Nếu cờ cả khi thiếu điểm thì mọi người bị che hông đều bị cờ nhầm.
- Prompt phải ghi rõ "không kiểm cổ tay" (phần 2). Nếu thiếu dòng này, một quy tắc L/R tự suy ra rất dễ thêm điều kiện x(11) < x(10) và cờ nhầm mọi ca khoanh tay (như ann=63). Dòng này lấy từ README, nhóm không để AI đoán.
- Giới hạn: quy tắc chỉ so vai và háng. Người nghiêng mạnh đến mức vai trùng x vẫn bị cờ (ca S4); khi đó người kiểm mở ảnh rồi quyết, không sửa hàng loạt.
- Bản trong `src/qc_oms.py` (`kiem_oms_pose`) dùng cùng quy tắc, thêm bước ghi report và gộp vai/háng thành một cờ cho mỗi người.
