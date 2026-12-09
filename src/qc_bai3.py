"""qc_bai3.py — Kiểm Bài 3 (Facial Landmark 50, face_points.csv): TODO-5 và tuỳ chọn (+) vị trí.

Phụ trách: Nguyễn Xuân Việt (2A202604045) · Nhom5anhdeptrai · Day 23.
Tách riêng mô-đun theo TEAM.md để tránh xung đột khi cả nhóm làm song song.
Quy ước: trái/phải tính THEO ẢNH (mattrai 14–21, longmaytrai 0–4 nằm bên trái ảnh).
"""
from collections import Counter, defaultdict

from cabin_chuan import SKELETON

NGUONG_NHAY_DIEM = 0.10          # (+) skeleton nhảy > 10% bề rộng mặt giữa hai frame liền nhau
TAT_CA_DIEM = set(range(50))


def _cac_frame(L, clip):
    return sorted({f for (c, f) in L["diem"] if c == clip})


def _cac_clip(L):
    return sorted({c for (c, _) in L["diem"]})


def _toa_do(L, clip, frame, chi_outside_0=False):
    """point_id -> (x, y) cho các điểm có toạ độ (tuỳ chọn: bỏ điểm Outside)."""
    out = {}
    for p in L["diem"].get((clip, frame), []):
        if p["x"] == "":
            continue
        if chi_outside_0 and p["outside"] != "0":
            continue
        out[int(p["point_id"])] = (float(p["x"]), float(p["y"]))
    return out


def _tb(toa_do, ids, chieu):
    """Trung bình toạ độ chiều (0 = x, 1 = y) của các điểm có trong ids; None nếu không có điểm nào."""
    vals = [toa_do[i][chieu] for i in ids if i in toa_do]
    return sum(vals) / len(vals) if vals else None


# =====================================================================
# TODO-5 — cấu trúc điểm Bài 3
# =====================================================================
def kiem_bai3_cau_truc(L, flag, gop_frame):
    """TODO-5: trùng point_id trong group, skeleton thiếu hẳn, Occluded + Outside, đảo trái/phải theo ảnh."""
    for clip in _cac_clip(L):
        trung = defaultdict(list)     # (group, point_id) -> frames
        trung_thieu = defaultdict(list)  # (group, point_id) -> frames có thiếu điểm trong group
        thieu_sk = defaultdict(list)  # skeleton -> frames
        occ_out = defaultdict(list)   # point_id -> frames
        dao = defaultdict(list)       # 'mat' | 'mong' -> frames

        for f in _cac_frame(L, clip):
            rows = L["diem"][(clip, f)]

            # 1. Point ID lặp trong cùng group
            dem = Counter((r["group"], int(r["point_id"])) for r in rows)
            for (g, p), n in dem.items():
                if n > 1:
                    trung[(g, p)].append(f)
            # 2. Group có điểm nhưng thiếu point_id nào trong 0–49
            for g in {r["group"] for r in rows}:
                co = {int(r["point_id"]) for r in rows if r["group"] == g}
                if co != TAT_CA_DIEM and co:
                    trung_thieu[g].append(f)

            # 3. Skeleton thiếu hẳn: không có dòng nào của bất kỳ điểm nào trong skeleton
            co_chung = {int(r["point_id"]) for r in rows}
            for sk, ids in SKELETON.items():
                if not co_chung & set(ids):
                    thieu_sk[sk].append(f)

            # 4. Occluded = 1 và Outside = 1 cùng lúc
            for r in rows:
                if r["occluded"] == "1" and r["outside"] == "1":
                    occ_out[int(r["point_id"])].append(f)

            # 5. Trái/phải theo ảnh: x trung bình bên trái phải nhỏ hơn bên phải
            toa = _toa_do(L, clip, f)
            mt, mp = _tb(toa, SKELETON["mattrai"], 0), _tb(toa, SKELETON["matphai"], 0)
            if mt is not None and mp is not None and mt >= mp:
                dao["mat"].append((f, mt, mp))
            lt, lp = _tb(toa, SKELETON["longmaytrai"], 0), _tb(toa, SKELETON["longmayphai"], 0)
            if lt is not None and lp is not None and lt >= lp:
                dao["mong"].append((f, lt, lp))

        for (g, p), frs in sorted(trung.items()):
            for a, b in gop_frame(frs):
                flag("dms", clip, f"{a}-{b}", "trung_point_id", "cao", "Bài 3",
                     f"group {g}: point_id {p} xuất hiện >1 lần")

        for g, frs in sorted(trung_thieu.items()):
            for a, b in gop_frame(frs):
                thieu = sorted(TAT_CA_DIEM - {int(r["point_id"]) for r in L["diem"][(clip, a)] if r["group"] == g})
                flag("dms", clip, f"{a}-{b}", "trung_point_id", "cao", "Bài 3",
                     f"group {g} thiếu point_id {thieu} (kiểm trùng/thiếu)")

        for sk, frs in sorted(thieu_sk.items()):
            for a, b in gop_frame(frs):
                flag("dms", clip, f"{a}-{b}", "thieu_skeleton", "cao", "Bài 3",
                     f"skeleton {sk} không có dòng điểm nào")

        for p, frs in sorted(occ_out.items()):
            for a, b in gop_frame(frs):
                flag("dms", clip, f"{a}-{b}", "occ_va_out", "cao", "Bài 3",
                     f"điểm {p} vừa Occluded=1 vừa Outside=1")

        for loai, ten in (("mat", "mattrai/matphai"), ("mong", "longmaytrai/longmayphai")):
            if not dao[loai]:
                continue
            bang = {f: (t, p) for f, t, p in dao[loai]}
            for a, b in gop_frame([f for f, _, _ in dao[loai]]):
                t = bang[a]
                flag("dms", clip, f"{a}-{b}", "dao_trai_phai", "cao", "Bài 3",
                     f"{ten}: x TB bên trái ({t[0]:.1f}) >= bên phải ({t[1]:.1f}) — đảo theo ảnh")


# =====================================================================
# (+) Vị trí Bài 3
# =====================================================================
def kiem_bai3_vi_tri(L, flag, gop_frame):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame; thứ tự dọc mắt < mũi < miệng (mức thấp)."""
    for clip in _cac_clip(L):
        hop = {int(fr["frame"]): fr for fr in L["frames"].get(clip, [])}
        ngoai_hop = defaultdict(list)   # point_id -> frames
        nhay = defaultdict(list)        # skeleton -> frames
        thu_tu = []                     # frames vi phạm thứ tự dọc

        frs = _cac_frame(L, clip)
        for f in frs:
            box = hop.get(f)
            toa = _toa_do(L, clip, f, chi_outside_0=True)
            if box and box["face_x1"] != "":
                x1, y1 = float(box["face_x1"]), float(box["face_y1"])
                x2, y2 = float(box["face_x2"]), float(box["face_y2"])
                # 1. Điểm Visible/không Outside nằm ngoài hộp mặt
                for p, (x, y) in toa.items():
                    if not (x1 <= x <= x2 and y1 <= y <= y2):
                        ngoai_hop[p].append(f)
                # 3. Thứ tự dọc: mắt (14–29) < mũi (10–13) < miệng (30–49)  (y tăng xuống dưới)
                mat = _tb(toa, range(14, 30), 1)
                mui = _tb(toa, SKELETON["songmui"], 1)
                mieng = _tb(toa, range(30, 50), 1)
                if None not in (mat, mui, mieng) and not (mat < mui < mieng):
                    thu_tu.append(f)

            # 2. Skeleton nhảy: điểm tương ứng giữa frame f-1 và f (liền nhau)
            if box and box["face_x1"] != "" and (f - 1) in hop and f - 1 in frs:
                bw = float(box["face_x2"]) - float(box["face_x1"])
                truoc = _toa_do(L, clip, f - 1, chi_outside_0=True)
                for sk, ids in SKELETON.items():
                    chung = [i for i in ids if i in toa and i in truoc]
                    if not chung:
                        continue
                    # Dịch chuyển TRUNG BÌNH của skeleton (không phải điểm xa nhất) để một điểm
                    # bị che/chớp mắt không làm cả skeleton bị cờ nhầm
                    lech = sum(((toa[i][0] - truoc[i][0]) ** 2 + (toa[i][1] - truoc[i][1]) ** 2) ** 0.5
                               for i in chung) / len(chung)
                    if bw > 0 and lech > NGUONG_NHAY_DIEM * bw:
                        nhay[sk].append(f)

        for p, frs_p in sorted(ngoai_hop.items()):
            for a, b in gop_frame(frs_p):
                flag("dms", clip, f"{a}-{b}", "diem_ngoai_hop", "tb", "Bài 3 (+)",
                     f"điểm {p} nằm ngoài hộp mặt (frame {a}-{b})")

        for sk, frs_s in sorted(nhay.items()):
            for a, b in gop_frame(frs_s):
                flag("dms", clip, f"{a}-{b}", "nhay_diem", "tb", "Bài 3 (+)",
                     f"skeleton {sk} nhảy > {NGUONG_NHAY_DIEM:.0%} bề rộng mặt trong {b - a + 1} frame")

        for a, b in gop_frame(thu_tu):
            flag("dms", clip, f"{a}-{b}", "thu_tu_doc", "thap", "Bài 3 (+)",
                 "mắt không nằm trên mũi/miệng (mức thấp: mặt ngửa với camera là hợp lệ)")
