# Quy tắc nhờ trợ lý AI viết — Kiểm phiếu đồng ý Ô 2 (`TODO-1`)

- **Người thực hiện:** Bùi Văn Thịnh (`2A202604040`) · Nhóm `Nhom5anhdeptrai`
- **Quy tắc áp dụng:** Kiểm tra tính hợp lệ của phiếu đồng ý giữa `hoso/manifest.csv` và `hoso/phieu_dong_y.csv` (`thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le` trong `src/qc_hoso.py`).
- **Tuân thủ bảo mật (`RULES.md`):** Không dán ảnh mặt, video hay PII thật vào trợ lý AI; chỉ cung cấp schema bảng và các dòng mẫu đã giả danh hóa (`P901`, `C901`, `SYN-9001`).

---

## 1. Prompt gửi trợ lý AI (đủ 4 phần)

```text
Bạn hãy viết hàm Python `kiem_hoso_phieu(L, flag)` để kiểm tra phiếu đồng ý cho lô dữ liệu cabin theo đúng 4 phần sau:

1. Dữ liệu vào (đã nạp sẵn trong dict `L` từ CSV chuẩn UTF-8, đã giả danh hóa):
   - `L["manifest"]`: list[dict] đọc từ `hoso/manifest.csv`, gồm các cột:
     `file, person_id, scenario, camera, light, source, consent_id, ghi_chu`
     (ví dụ: `{"file": "cab_9901.mp4", "person_id": "P901", "source": "real", "consent_id": "C901", "ghi_chu": ""}`,
             `{"file": "syn_9001.png", "person_id": "SYN-9001", "source": "synth", "consent_id": "", "ghi_chu": ""}`).
   - `L["phieu"]`: dict ánh xạ `consent_id -> dict` đọc từ `hoso/phieu_dong_y.csv`, gồm các cột:
     `consent_id, person_id, phien_ban, muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi, nguoi_tick, trang_thai, ngay_rut`
     (6 cột tick nhận giá trị `"1"` hoặc `"0"`; `nguoi_tick` là `"nguoi_tham_gia"` hoặc khác; `trang_thai` là `"hieu_luc"` hoặc `"da_rut"`).

2. Quy tắc (bám sát guideline Ô 2 · Day 23 và bảng mã `docs/ma-quy-tac.md`, không tự suy diễn):
   - Chỉ kiểm các dòng dữ liệu thật (`source == "real"`). Dữ liệu mô phỏng/synthetic không có người thật nên không cần phiếu đồng ý (tuyệt đối không gắn cờ).
   - Nếu `consent_id` để trống -> gắn cờ mã `"thieu_phieu"`.
   - Nếu `consent_id` không có trong `L["phieu"]` -> gắn cờ mã `"phieu_khong_ton_tai"`.
   - Nếu `L["phieu"][consent_id]["person_id"] != r["person_id"]` -> gắn cờ mã `"phieu_sai_nguoi"`.
   - Nếu phiếu có `trang_thai == "da_rut"` (hoặc khác `"hieu_luc"`), hoặc thiếu bất kỳ ô nào trong 6 mục tick (`muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi` khác `"1"`), hoặc `nguoi_tick != "nguoi_tham_gia"` -> gắn cờ mã `"phieu_khong_hop_le"`.

3. Kết quả ra:
   - Gọi hàm có sẵn `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)` để ghi dòng vào `ket-qua/report_CAB-B01.csv` (7 cột `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`), trong đó:
     `phan = "hoso"`, `doi_tuong = r["file"]`, `vi_tri = "consent_id"`, `muc = "cao"`, `bai = "Ô 2"`.

4. Ràng buộc:
   - Chỉ dùng kiểu dữ liệu và thư viện chuẩn Python (không dùng thư viện ngoài, không đọc ảnh hay video).
   - Mỗi nhánh quy tắc kiểm tra gọn dưới 15 dòng lệnh, xử lý `.strip()` an toàn với khoảng trắng.
```

---

## 2. Bộ dữ liệu thử nghiệm trước khi tin (5 ca SAI cố ý + 5 ca ĐÚNG)

Bảng `phieu_dong_y` giả lập dùng chung cho bộ thử:

| `consent_id` | `person_id` | 6 cột tick (`muc_dich..don_vi`) | `nguoi_tick` | `trang_thai` | Ý nghĩa |
|---|---|---|---|---|---|
| `C901` | `P901` | `1,1,1,1,1,1` | `nguoi_tham_gia` | `hieu_luc` | Phiếu hợp lệ chuẩn |
| `C903` | `P903` | `1,1,1,1,1,1` | `nguoi_tham_gia` | `da_rut` | Người tham gia đã rút đồng ý |
| `C904` | `P904` | `1,1,1,0,1,1` (`rut_lai=0`) | `nhan_vien` | `hieu_luc` | Thiếu mục tick + nhân viên tick hộ |
| `C905` | `P905` | `1,1,1,1,1,1` | `nguoi_tham_gia` | `hieu_luc` | Phiếu hợp lệ chuẩn thứ hai |

### Bộ A — 5 dòng SAI cố ý (kỳ vọng: ra đủ **5 cờ**)

| Mã ca | `file` | `person_id` | `source` | `consent_id` | `ghi_chu` | Lỗi cố ý cài vào | Mã cờ kỳ vọng |
|---|---|---|---|---|---|---|---|
| `S-1` | `cab_s01.mp4` | `P901` | `real` | *(trống)* | `đồng ý miệng` | Clip thật không có mã phiếu | `thieu_phieu` |
| `S-2` | `cab_s02.mp4` | `P902` | `real` | `C999` | | Mã phiếu không tồn tại trong bảng phiếu | `phieu_khong_ton_tai` |
| `S-3` | `cab_s03.mp4` | `P902` | `real` | `C901` | | Clip của `P902` nhưng gắn nhầm phiếu `C901` của `P901` | `phieu_sai_nguoi` |
| `S-4` | `cab_s04.mp4` | `P903` | `real` | `C903` | | Phiếu `C903` đã rút đồng ý (`trang_thai=da_rut`) | `phieu_khong_hop_le` |
| `S-5` | `cab_s05.mp4` | `P904` | `real` | `C904` | | Phiếu `C904` thiếu tick `rut_lai=0` và `nguoi_tick=nhan_vien` | `phieu_khong_hop_le` |

### Bộ B — 5 dòng ĐÚNG (kỳ vọng: ra **0 cờ**)

| Mã ca | `file` | `person_id` | `source` | `consent_id` | `ghi_chu` | Đặc điểm kiểm chứng (gồm bẫy dễ cờ nhầm) | Mã cờ kỳ vọng |
|---|---|---|---|---|---|---|---|
| `D-1` | `cab_d01.mp4` | `P901` | `real` | `C901` | | Clip thật có phiếu `C901` khớp người, đủ 6 tick, tự nguyện, `hieu_luc` | *(0 cờ)* |
| `D-2` | `cab_d02.mp4` | `P901` | `real` | `C901` | | Clip thật thứ 2 của cùng `P901` dùng chung phiếu `C901` hợp lệ | *(0 cờ)* |
| `D-3` | `cab_d03.mp4` | `P905` | `real` | `C905` | `GPS tắt` | Clip thật đêm IR của `P905` có phiếu `C905` hợp lệ | *(0 cờ)* |
| `D-4` | `syn_d04.png` | `SYN-9001` | `synth` | *(trống)* | | **Bẫy:** ảnh `synth` để trống `consent_id` (hợp lệ theo guideline) | *(0 cờ)* |
| `D-5` | `syn_d05.png` | `SYN-9002` | `synth` | *(trống)* | | **Bẫy:** dữ liệu `synth` kịch bản DMS để trống `consent_id` | *(0 cờ)* |

---

## 3. Kết quả chạy thử và chỗ nhóm phải sửa code AI viết

### Lần thử 1 (bản nháp đầu tiên của AI — trước khi sửa)
Ở bản nháp đầu tiên, AI viết điều kiện bỏ qua synthetic là `if r["source"] == "synthetic": continue` và tách riêng hai lệnh `if` cho "thiếu tick" và "nhân viên tick hộ" (mỗi lỗi gọi `flag(...)` một lần).
- Chạy trên **Bộ A (5 ca SAI):** ra **6 cờ** (`S-5` bị sinh trùng 2 cờ `phieu_khong_hop_le` trên cùng một file `cab_s05.mp4`).
- Chạy trên **Bộ B (5 ca ĐÚNG):** ra **2 cờ nhầm** (`D-4`, `D-5` có `source="synth"` không khớp chuỗi `"synthetic"` nên bị báo nhầm `thieu_phieu`).

### Chỗ nhóm đã sửa lại trong `src/qc_hoso.py`
1. **Đổi điều kiện lọc nguồn dữ liệu** từ `r["source"] == "synthetic"` sang `if r.get("source") != "real": continue` để khớp chính xác giá trị `"synth"` trong `manifest.csv` và loại bỏ hoàn toàn cờ nhầm trên ảnh synthetic.
2. **Gom mọi vi phạm trên cùng một phiếu** (`da_rut`, thiếu mục tick, `nguoi_tick != "nguoi_tham_gia"`) vào danh sách `ly_do` để chỉ phát **đúng 1 cờ `phieu_khong_hop_le`** cho mỗi dòng file vi phạm, đồng thời ghi đầy đủ tất cả lý do vào cột `chi_tiet` giúp người kiểm tra bảng `phieu_dong_y.csv` thấy ngay toàn bộ lỗi.

### Lần thử 2 (sau khi sửa — bản chính thức trong `src/qc_hoso.py`)

```python
CAC_MUC_TICK = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")

def kiem_hoso_phieu(L, flag):
    for r in L["manifest"]:
        if r.get("source") != "real":
            continue
        ten_file, pid, cid = r["file"], r.get("person_id", "").strip(), r.get("consent_id", "").strip()
        if not cid:
            flag("hoso", ten_file, "consent_id", "thieu_phieu", "cao", "Ô 2", f"clip thật ({pid}) thiếu consent_id")
            continue
        phieu = L["phieu"].get(cid)
        if phieu is None:
            flag("hoso", ten_file, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"consent_id={cid} không tồn tại")
            continue
        if phieu.get("person_id", "").strip() != pid:
            flag("hoso", ten_file, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2", f"clip {pid} gắn phiếu {cid}")
            continue
        ly_do = ([] if phieu.get("trang_thai", "").strip() == "hieu_luc" else [f"trang_thai={phieu.get('trang_thai','')}"])
        thieu = [k for k in CAC_MUC_TICK if phieu.get(k, "").strip() != "1"]
        if thieu: ly_do.append("thiếu tick " + ",".join(thieu))
        if phieu.get("nguoi_tick", "").strip() != "nguoi_tham_gia": ly_do.append(f"nguoi_tick={phieu.get('nguoi_tick','')}")
        if ly_do:
            flag("hoso", ten_file, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", "; ".join(ly_do))
```

- **Kết quả chạy thực tế trên bộ thử:**
  - **Bộ A (5 ca SAI):** Ra đúng **5/5 cờ** (`cab_s01.mp4 -> thieu_phieu`, `cab_s02.mp4 -> phieu_khong_ton_tai`, `cab_s03.mp4 -> phieu_sai_nguoi`, `cab_s04.mp4 -> phieu_khong_hop_le [da_rut]`, `cab_s05.mp4 -> phieu_khong_hop_le [thiếu tick rut_lai; nguoi_tick=nhan_vien]`).
  - **Bộ B (5 ca ĐÚNG):** Ra đúng **0/5 cờ** (không báo nhầm `syn_d04.png`, `syn_d05.png`).
- **Kết quả đối chiếu trên lô luyện `luyen/CAB-L01` (`cham_report.py`):** Bắt trọn **3/3 (100%)** lỗi phiếu trong đáp án (`CAB-L01-033 thieu_phieu`, `CAB-L01-034 phieu_da_rut`, `CAB-L01-035 phieu_thieu_muc`) và **0 cờ nhầm** trên ca bẫy `CAB-L01-039` (21 ảnh `syn_0001.png..syn_0021.png`).
- **Kết quả quét trên lô chấm `lo/CAB-B01`:** Phát hiện **17 cờ phiếu đồng ý** đều là lỗi thật 100% (`2` cờ `thieu_phieu`: `cab_2033.mp4`, `cab_2275.mp4`; `1` cờ `phieu_sai_nguoi`: `cab_2094.mp4`; `14` cờ `phieu_khong_hop_le` thuộc 3 phiếu `C021 da_rut`, `C026 rut_lai=0`, `C045 nguoi_tick=nhan_vien`), đã xác nhận vào `T-001..T-004`.

