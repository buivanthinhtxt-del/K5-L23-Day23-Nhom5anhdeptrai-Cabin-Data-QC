"""qc_oms.py — Kiểm OMS Bài 2 (mặt nạ dây an toàn, TODO-6), Bài 4 (pose 17 điểm, TODO-7)
và tuỳ chọn (+) OMS nâng cao.

Phụ trách: người nhận việc của Trần Thành Hùng (2A202603247) · Nhom5anhdeptrai · Day 23.
Tách riêng mô-đun theo TEAM.md để tránh xung đột khi cả nhóm làm song song.
Quy ước: trái/phải tính THEO ẢNH (L = số lẻ = bên trái ảnh); ghế theo so_do_ghe.json (camera trần).
"""
from itertools import combinations

from PIL import Image, ImageChops, ImageDraw

NGUONG_PHU_TRUNG = 0.30          # TODO-6: hai mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn
NGUONG_VISIBLE_POSE = 6          # TODO-7: dưới 6 điểm Visible mà không có UNCERTAIN_SCOPE
UNCERTAIN_SCOPE = "UNCERTAIN_SCOPE"
CO_TAY = (10, 11)
VAI = (6, 7)                     # 6 = vai_R, 7 = vai_L
HANG = (12, 13)                  # 12 = hang_R, 13 = hang_L


# =====================================================================
# Tiện ích
# =====================================================================
def _loai(L, a):
    return L["ten_lop"][a["category_id"]]


def _kich_thuoc_anh(L):
    return {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}


def _diem_visible(L, person_ann_id):
    """point -> (x, y) cho các điểm Visible (occluded=0, outside=0, có toạ độ)."""
    out = {}
    for p, r in L["pose"].get(person_ann_id, {}).items():
        if r["x"] == "" or r["occluded"] != "0" or r["outside"] != "0":
            continue
        out[p] = (float(r["x"]), float(r["y"]))
    return out


def _mat_na_anh(seg, w, h):
    """Vẽ polygon mặt nạ (segmentation COCO) ra ảnh nhị phân L: 255 = trong mặt nạ."""
    img = Image.new("L", (w, h), 0)
    if seg and seg[0]:
        s = seg[0]
        ImageDraw.Draw(img).polygon(list(zip(s[::2], s[1::2])), fill=255)
    return img


def _diem_trong_mat_na(img, xy):
    x, y = int(round(xy[0])), int(round(xy[1]))
    w, h = img.size
    return 0 <= x < w and 0 <= y < h and img.getpixel((x, y)) == 255


def _so_pixel(img):
    return img.histogram()[255]


def _ghe_chua(vung, x, y):
    for ghe, (x1, y1, x2, y2) in vung.items():
        if x1 <= x <= x2 and y1 <= y <= y2:
            return ghe
    return None


def _tam_box(a):
    x, y, w, h = a["bbox"]
    return x + w / 2, y + h / 2


def _trong_box(diem, box):
    x, y, w, h = box
    return x <= diem[0] <= x + w and y <= diem[1] <= y + h


# =====================================================================
# TODO-6 — mặt nạ dây an toàn (Bài 2)
# =====================================================================
def kiem_oms_mat_na(L, flag):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal -> thieu_mat_na;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo cùng ghế -> mat_na_phu_tay;
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn -> mat_na_trung.
    """
    ten_anh = _kich_thuoc_anh(L)
    for img_id, anns in L["anh"].items():
        w, h = ten_anh[img_id]
        nguoi = [a for a in anns if _loai(L, a) == "person"]
        mat_na = [a for a in anns if _loai(L, a) == "seatbelt"]
        cheo = [m for m in mat_na if m.get("attributes", {}).get("part") == "diagonal"]
        anh_mn = {m["id"]: _mat_na_anh(m["segmentation"], w, h) for m in mat_na}

        # 1 & 2: theo từng người
        for p in nguoi:
            at = p.get("attributes", {})
            ghe = at.get("seat")
            cung_ghe = [m for m in cheo if m.get("attributes", {}).get("seat") == ghe]
            if at.get("belt") == "fastened" and not cung_ghe:
                flag("oms", img_id, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"ghế {ghe} belt=fastened nhưng không có mặt nạ diagonal")
            diem = _diem_visible(L, p["id"])
            for m in cung_ghe:
                if any(c in diem and _diem_trong_mat_na(anh_mn[m["id"]], diem[c]) for c in CO_TAY):
                    flag("oms", img_id, f"ann={p['id']};{m['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"cổ tay Visible nằm trong mặt nạ diagonal #{m['id']} (ghế {ghe})")
                    break

        # 3: hai mặt nạ trùng nhau
        for a, b in combinations(mat_na, 2):
            aa, ab = anh_mn[a["id"]], anh_mn[b["id"]]
            sa, sb = _so_pixel(aa), _so_pixel(ab)
            if min(sa, sb) == 0:
                continue
            giao = _so_pixel(ImageChops.darker(aa, ab))
            if giao / min(sa, sb) > NGUONG_PHU_TRUNG:
                flag("oms", img_id, f"ann={a['id']};{b['id']}", "mat_na_trung", "cao", "Bài 2",
                     f"mặt nạ #{a['id']} và #{b['id']} trùng {giao / min(sa, sb):.0%} diện tích mặt nạ nhỏ")


# =====================================================================
# TODO-7 — pose 17 điểm (Bài 4)
# =====================================================================
def kiem_oms_pose(L, flag):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào -> thieu_pose;
    - điểm vừa occluded=1 vừa outside=1 -> pose_occ_out;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE -> pose_thieu_scope;
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12) -> pose_dao_lr. KHÔNG kiểm cổ tay (khoanh tay hợp lệ).
    """
    for img_id, anns in L["anh"].items():
        for p in (a for a in anns if _loai(L, a) == "person"):
            rows = L["pose"].get(p["id"], {})
            if not rows:
                flag("oms", img_id, f"ann={p['id']}", "thieu_pose", "cao", "Bài 4",
                     "person không có skeleton 17 điểm nào")
                continue

            occ_out = sorted(k for k, r in rows.items() if r["occluded"] == "1" and r["outside"] == "1")
            if occ_out:
                flag("oms", img_id, f"ann={p['id']}", "pose_occ_out", "cao", "Bài 4",
                     f"điểm {occ_out} vừa Occluded=1 vừa Outside=1")

            scope = {r["scope"] for r in rows.values()}
            nhin_thay = len(_diem_visible(L, p["id"]))
            if nhin_thay < NGUONG_VISIBLE_POSE and UNCERTAIN_SCOPE not in scope:
                flag("oms", img_id, f"ann={p['id']}", "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ {nhin_thay}/17 điểm Visible mà không ghi {UNCERTAIN_SCOPE}")

            diem = _diem_visible(L, p["id"])
            dao = []
            if 6 in diem and 7 in diem and diem[7][0] >= diem[6][0]:
                dao.append("vai")
            if 12 in diem and 13 in diem and diem[13][0] >= diem[12][0]:
                dao.append("hong")
            if dao:
                flag("oms", img_id, f"ann={p['id']}", "pose_dao_lr", "cao", "Bài 4",
                     f"{' và '.join(dao)} đảo L/R: số lẻ (L) phải nằm bên trái ảnh")


# =====================================================================
# (+) OMS nâng cao
# =====================================================================
def kiem_oms_nang_cao(L, flag):
    """(+) seat theo hông; belt=fastened mà hai vai không Visible; person trong child_seat khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    vung = L["vung_ghe"]
    for img_id, anns in L["anh"].items():
        nguoi = [a for a in anns if _loai(L, a) == "person"]
        ghe_tre = [a for a in anns if _loai(L, a) == "child_seat"]

        for p in nguoi:
            at = p.get("attributes", {})
            diem = _diem_visible(L, p["id"])

            if HANG[0] in diem and HANG[1] in diem:
                hx = (diem[HANG[0]][0] + diem[HANG[1]][0]) / 2
                hy = (diem[HANG[0]][1] + diem[HANG[1]][1]) / 2
                ghe_hong = _ghe_chua(vung, hx, hy)
                if ghe_hong and ghe_hong != at.get("seat"):
                    flag("oms", img_id, f"ann={p['id']}", "seat_theo_hong", "tb", "Bài 4 × Bài 1 (+)",
                         f"seat ghi {at.get('seat')} nhưng hông nằm trong {ghe_hong}")

            if at.get("belt") == "fastened" and not any(v in diem for v in VAI):
                flag("oms", img_id, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1 (+)",
                     "belt=fastened nhưng cả hai vai không Visible, không có căn cứ")

        for cs in ghe_tre:
            ghe_cs = cs.get("attributes", {}).get("seat")
            trong = [p for p in nguoi if _trong_box(_tam_box(p), cs["bbox"])]
            if not trong:
                flag("oms", img_id, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "Bài 1 (+)",
                     f"child_seat {ghe_cs} không có person nào: ghế trống hay thiếu nhãn trẻ (mở ảnh)")
            for p in trong:
                ghe_p = p.get("attributes", {}).get("seat")
                if ghe_p != ghe_cs:
                    flag("oms", img_id, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "tb", "Bài 1 (+)",
                         f"person trong child_seat {ghe_cs} nhưng seat ghi {ghe_p}")
