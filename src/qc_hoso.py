"""qc_hoso.py — Kiểm chéo Hồ sơ gói dữ liệu cabin: Danh tính, TODO-1, TODO-2 và Danh tính nâng cao (+).

Phụ trách: Bùi Văn Thịnh (2A202604040) · Nhom5anhdeptrai · Day 23.
Tách riêng mô-đun theo TEAM.md để tránh xung đột khi cả nhóm làm song song.
"""
import re
from collections import Counter, defaultdict

CAC_MUC_TICK = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")

# Mẫu cơ bản: tên dạng Ho_Ten (ASCII Title_Case)
RE_TEN_CO_BAN = re.compile(r"[A-Z][a-z]+(?:_[A-Z][a-z]+)+")
RE_CHU_GPS = re.compile(r"\bgps\b", re.IGNORECASE)

# Tọa độ thập phân (lat, lon): kiểm thêm miền giá trị [-90, 90] và [-180, 180]
RE_TOA_DO = re.compile(r"(?<![\d.])([+-]?\d{1,2}\.\d{3,})\s*[,;/\s]\s*([+-]?\d{2,3}\.\d{3,})(?![\d.])")

# Họ phổ biến tiếng Việt (không dấu & có dấu) dùng cho nhận diện tên nâng cao
HO_PHO_BIEN_ASCII = (
    "nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly|"
    "dinh|trinh|luong|dao|doan|mai|truong|cao|lam|ha|ta|chau|tang|quach|ton|luu|vuong|kieu"
)
HO_PHO_BIEN_CO_DAU = (
    "Nguyễn|Trần|Lê|Phạm|Hoàng|Huỳnh|Phan|Vũ|Võ|Đặng|Bùi|Đỗ|Hồ|Ngô|Dương|Lý|"
    "Đinh|Trịnh|Lương|Đào|Đoàn|Mai|Trương|Cao|Lâm|Hà|Tạ|Châu|Tăng|Quách|Tôn|Lưu|Vương|Kiều"
)

# Tên nâng cao trong file/ghi_chu: dạng chữ thường/chấm/gạch nối (vd: tran.thi.binh_dms03.mp4)
# hoặc Họ Tên viết hoa có dấu trong ghi chú
RE_TEN_NANG_CAO_ID = re.compile(
    rf"(?:^|(?<=[^a-zA-Z0-9]))(?:{HO_PHO_BIEN_ASCII})(?:[._-][a-zA-Z]{{2,}}){{1,3}}(?=[._-]|$)",
    re.IGNORECASE,
)
RE_TEN_NANG_CAO_CO_DAU = re.compile(
    rf"\b(?:{HO_PHO_BIEN_CO_DAU})(?:\s+[A-ZÀ-Ỹ][a-zà-ỹ]+){{1,3}}\b"
)

# Biển số xe Việt Nam (vd: 30A-512.34, 51G-12345, 29B1-456.78)
RE_BIEN_SO = re.compile(r"\b\d{2}-?[A-Za-z]{1,2}\d?[-_\s]\d{3}(?:\.\d{2}|\d{1,2})\b")


def _tim_toa_do(text):
    """Trả về chuỗi tọa độ 'lat, lon' đầu tiên hợp lệ trong text, hoặc None."""
    for m in RE_TOA_DO.finditer(text):
        lat, lon = float(m.group(1)), float(m.group(2))
        if -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0:
            return m.group(0).strip()
    return None


def _vi_tri_cot(khop_file, khop_ghi_chu):
    if khop_file and khop_ghi_chu:
        return "file+ghi_chu"
    return "file" if khop_file else "ghi_chu"


def kiem_hoso_danh_tinh_co_ban(L, flag):
    """Hồ sơ cơ bản (Ô 2): bắt tên dạng Ho_Ten và tọa độ có chữ GPS (bỏ qua 'GPS tắt')."""
    for r in L["manifest"]:
        ten_file = r.get("file", "")
        ghi_chu = r.get("ghi_chu", "")

        # 1. Tên cơ bản dạng Ho_Ten
        m_file = RE_TEN_CO_BAN.search(ten_file)
        m_note = RE_TEN_CO_BAN.search(ghi_chu)
        if m_file or m_note:
            mau = (m_file or m_note).group(0)
            vt = _vi_tri_cot(bool(m_file), bool(m_note))
            flag("hoso", ten_file, vt, "danh_tinh_ten", "cao", "Ô 2", f"lộ tên thật dạng Ho_Ten: {mau}")

        # 2. Tọa độ GPS cơ bản: có chữ GPS VÀ có tọa độ thực sự (tránh cờ nhầm 'GPS tắt')
        gps_file = bool(RE_CHU_GPS.search(ten_file) and _tim_toa_do(ten_file))
        gps_note = bool(RE_CHU_GPS.search(ghi_chu) and _tim_toa_do(ghi_chu))
        if gps_file or gps_note:
            td = _tim_toa_do(ghi_chu if gps_note else ten_file)
            vt = _vi_tri_cot(gps_file, gps_note)
            flag("hoso", ten_file, vt, "danh_tinh_gps", "cao", "Ô 2", f"lộ tọa độ GPS: {td}")


def kiem_hoso_phieu(L, flag):
    """TODO-1 (Ô 2): kiểm phiếu đồng ý cho các dòng source=real."""
    for r in L["manifest"]:
        if r.get("source") != "real":
            continue

        ten_file = r["file"]
        pid = r.get("person_id", "").strip()
        cid = r.get("consent_id", "").strip()

        if not cid:
            ghi_chu = r.get("ghi_chu", "").strip()
            ct = f"clip thật ({pid}) thiếu consent_id" + (f" (ghi chú: {ghi_chu})" if ghi_chu else "")
            flag("hoso", ten_file, "consent_id", "thieu_phieu", "cao", "Ô 2", ct)
            continue

        phieu = L["phieu"].get(cid)
        if phieu is None:
            flag(
                "hoso", ten_file, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                f"consent_id={cid} không tồn tại trong phieu_dong_y.csv",
            )
            continue

        if phieu.get("person_id", "").strip() != pid:
            flag(
                "hoso", ten_file, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                f"clip của {pid} nhưng gắn phiếu {cid} của {phieu.get('person_id', '')}",
            )
            continue

        ly_do = []
        if phieu.get("trang_thai", "").strip() == "da_rut":
            ngay_rut = phieu.get("ngay_rut", "").strip()
            ly_do.append(f"đã rút đồng ý" + (f" ({ngay_rut})" if ngay_rut else ""))
        elif phieu.get("trang_thai", "").strip() != "hieu_luc":
            ly_do.append(f"trang_thai={phieu.get('trang_thai', '')}")

        thieu_tick = [k for k in CAC_MUC_TICK if phieu.get(k, "").strip() != "1"]
        if thieu_tick:
            ly_do.append("thiếu tick " + ",".join(thieu_tick))

        nguoi_tick = phieu.get("nguoi_tick", "").strip()
        if nguoi_tick != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={nguoi_tick} (không phải tự nguyện)")

        if ly_do:
            flag(
                "hoso", ten_file, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                f"phiếu {cid} ({pid}): " + "; ".join(ly_do),
            )


def kiem_hoso_chia_tap_ma_tran(L, flag):
    """TODO-2 (Ô 1, Ô 3): kiểm chia_tap.csv và ma trận phủ (phu_kien × light)."""
    tap_theo_nguoi = defaultdict(list)
    dem_ma_tran = Counter()

    for r in L["manifest"]:
        ten_file = r["file"]
        pid = r.get("person_id", "").strip()
        source = r.get("source", "").strip()
        split = L["chia_tap"].get(ten_file, "").strip()

        # a1) Dữ liệu synthetic không được nằm ở tập test
        if source != "real" and split == "test":
            flag(
                "hoso", ten_file, "split", "synth_trong_test", "cao", "Ô 3",
                f"dữ liệu {source} nằm trong tập test",
            )

        if pid and split:
            tap_theo_nguoi[pid].append((ten_file, split))

        # b) Đếm clip THẬT cho ma trận phủ
        if source == "real":
            nguoi = L["nguoi"].get(pid)
            if nguoi:
                pk = nguoi.get("phu_kien", "").strip()
                light = r.get("light", "").strip()
                dem_ma_tran[(pk, light)] += 1

    # a2) Một person_id không được xuất hiện ở nhiều tập (train/test)
    for pid, ds in sorted(tap_theo_nguoi.items()):
        cac_tap = Counter(sp for _, sp in ds)
        if len(cac_tap) > 1:
            mo_ta_tap = ", ".join(f"{sp}={n}" for sp, n in sorted(cac_tap.items()))
            mau_file = ", ".join(f"{fn}({sp})" for fn, sp in ds[:4])
            flag(
                "hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                f"{pid} nằm ở nhiều tập ({mo_ta_tap}): {mau_file}",
            )

    # b) Kiểm các ô thiếu so với muc_tieu_moi_o
    mt = L["muc_tieu"]
    nguong = int(mt["muc_tieu_moi_o"])
    for pk in mt["hang"]:
        for light in mt["cot"]:
            so_clip = dem_ma_tran[(pk, light)]
            if so_clip < nguong:
                flag(
                    "hoso", "ma_tran", f"{pk}|{light}", "o_thieu", "tb", "Ô 1",
                    f"ô {pk} × {light}: {so_clip} clip thật < mục tiêu {nguong}",
                )


def kiem_hoso_danh_tinh_nang_cao(L, flag):
    """Tuỳ chọn (+) Danh tính nâng cao (Ô 2): tên chữ thường/họ phổ biến, tọa độ không chữ GPS, biển số."""
    for r in L["manifest"]:
        ten_file = r.get("file", "")
        ghi_chu = r.get("ghi_chu", "")
        goc_file = ten_file.rsplit(".", 1)[0]

        # 1. Tên nâng cao (chỉ cờ khi chưa thuộc mẫu Ho_Ten cơ bản)
        co_ban_file = bool(RE_TEN_CO_BAN.search(ten_file))
        co_ban_note = bool(RE_TEN_CO_BAN.search(ghi_chu))

        nc_file = None if co_ban_file else RE_TEN_NANG_CAO_ID.search(goc_file)
        nc_note = None if co_ban_note else (
            RE_TEN_NANG_CAO_ID.search(ghi_chu) or RE_TEN_NANG_CAO_CO_DAU.search(ghi_chu)
        )
        if nc_file or nc_note:
            mau = (nc_file or nc_note).group(0)
            vt = _vi_tri_cot(bool(nc_file), bool(nc_note))
            flag(
                "hoso", ten_file, vt, "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                f"lộ họ tên trong metadata: {mau}",
            )

        # 2. Tọa độ không có chữ GPS (chỉ cờ khi cột đó chưa bị bắt bởi danh_tinh_gps cơ bản)
        td_file = _tim_toa_do(ten_file) if not RE_CHU_GPS.search(ten_file) else None
        td_note = _tim_toa_do(ghi_chu) if not RE_CHU_GPS.search(ghi_chu) else None
        if td_file or td_note:
            td = td_note or td_file
            vt = _vi_tri_cot(bool(td_file), bool(td_note))
            flag(
                "hoso", ten_file, vt, "danh_tinh_gps_nang_cao", "cao", "Ô 2",
                f"lộ tọa độ không kèm chữ GPS: {td}",
            )

        # 3. Biển số xe
        bs_file = RE_BIEN_SO.search(ten_file)
        bs_note = RE_BIEN_SO.search(ghi_chu)
        if bs_file or bs_note:
            mau = (bs_note or bs_file).group(0)
            vt = _vi_tri_cot(bool(bs_file), bool(bs_note))
            flag(
                "hoso", ten_file, vt, "danh_tinh_bien_so", "cao", "Ô 2",
                f"lộ biển số xe: {mau}",
            )
