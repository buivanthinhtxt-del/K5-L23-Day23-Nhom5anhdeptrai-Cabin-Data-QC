"""qc_oms.py — Kiểm OMS: TODO-6 (Bài 2, mặt nạ dây), TODO-7 (Bài 4, pose) và tuỳ chọn (+) OMS nâng cao.

Phụ trách: Trần Thành Hùng (2A202603247) · Nhom5anhdeptrai · Day 23 (nhóm làm hộ khi bạn vắng).
Quy ước: seatbelt = lớp COCO 'seatbelt' (part diagonal | lap, attributes.seat); pose lấy từ pose_points.csv
(L = trái ảnh = số lẻ); vùng ghế lấy từ so_do_ghe.json của chính lô (không nhớ theo Day 22).
"""
import os

import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import MOC_DAU, NGUONG_POSE_VISIBLE

NGUONG_MASK_TRUNG = 0.30          # hai mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn
# Lòng ghế trẻ em trống là mảng xám phẳng (std độ sáng ≈ 3); có trẻ thì có đầu/thân/tay (std ≈ 23–27).
# Đo trên cả CAB-L01 và CAB-B01; 10 nằm xa cả hai nhóm.
NGUONG_STD_GHE_CO_NGUOI = 10
UNCERTAIN = "UNCERTAIN_SCOPE"


def _persons(L):
    ten = L["ten_lop"]
    return {i: [a for a in anns if ten[a["category_id"]] == "person"] for i, anns in L["anh"].items()}


def _belts(L, anns):
    return [a for a in anns if L["ten_lop"][a["category_id"]] == "seatbelt"]


def _mask(a, w, h):
    """Polygon COCO -> mảng bool h×w (pixel nằm trong mặt nạ)."""
    img = Image.new("1", (w, h), 0)
    d = ImageDraw.Draw(img)
    for ring in a.get("segmentation") or []:
        d.polygon([(ring[i], ring[i + 1]) for i in range(0, len(ring) - 1, 2)], fill=1)
    return np.array(img, dtype=bool)


def _kich_thuoc(L):
    return {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}


def _thay_duoc(p):
    """Điểm pose nhìn thấy: có toạ độ, không Occluded, không Outside."""
    return p["x"] != "" and p["occluded"] == "0" and p["outside"] == "0"


def _xy(p):
    return (float(p["x"]), float(p["y"])) if p is not None and p["x"] != "" else None


# =====================================================================
# TODO-6 — Bài 2: mặt nạ dây an toàn
# =====================================================================
def kiem_oms_mat_na(L, flag):
    """thieu_mat_na: belt=fastened mà ghế không có mặt nạ diagonal.
    mat_na_phu_tay: cổ tay Visible (pose 10, 11) nằm trong mặt nạ diagonal của ghế đó.
    mat_na_trung: hai mặt nạ cùng ảnh trùng > 30% diện tích mặt nạ nhỏ hơn."""
    kt = _kich_thuoc(L)
    for img, anns in L["anh"].items():
        w, h = kt[img]
        belts = _belts(L, anns)
        mask = {b["id"]: _mask(b, w, h) for b in belts}
        for p in _persons(L)[img]:
            at = p.get("attributes", {})
            seat = at.get("seat")
            cheo = [b for b in belts if b["attributes"].get("part") == "diagonal" and b["attributes"].get("seat") == seat]
            # ponytail: person occluded=True bị bỏ qua (dây bị che thì thiếu mặt nạ là bình thường; belt_khong_can_cu lo ca đó)
            if at.get("belt") == "fastened" and not cheo and not at.get("occluded"):
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"{seat} belt=fastened nhưng không có mặt nạ dây chéo (diagonal)")
            for b in cheo:
                tay = []
                for k in (10, 11):
                    xy = _xy(L["pose"].get(p["id"], {}).get(k))
                    pt = L["pose"].get(p["id"], {}).get(k)
                    if xy and _thay_duoc(pt) and 0 <= int(xy[1]) < h and 0 <= int(xy[0]) < w and mask[b["id"]][int(xy[1]), int(xy[0])]:
                        tay.append(k)
                if tay:
                    flag("oms", img, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"mặt nạ diagonal {seat} phủ cổ tay Visible (pose {','.join(map(str, tay))}) — chỉ tô pixel nhìn thấy")
        for i, a in enumerate(belts):
            for b in belts[i + 1:]:
                nho = min(mask[a["id"]].sum(), mask[b["id"]].sum())
                chung = (mask[a["id"]] & mask[b["id"]]).sum()
                if nho and chung / nho > NGUONG_MASK_TRUNG:
                    flag("oms", img, f"ann={a['id']};{b['id']}", "mat_na_trung", "tb", "Bài 2",
                         f"hai mặt nạ trùng {chung / nho:.0%} diện tích mặt nạ nhỏ hơn")


# =====================================================================
# TODO-7 — Bài 4: pose 17 điểm
# =====================================================================
def kiem_oms_pose(L, flag):
    """thieu_pose, pose_occ_out, pose_thieu_scope, pose_dao_lr (không kiểm cổ tay: khoanh tay hợp lệ)."""
    for img, ps in _persons(L).items():
        for a in ps:
            pose = L["pose"].get(a["id"])
            doi = f"ann={a['id']}"
            if not pose:
                flag("oms", img, doi, "thieu_pose", "cao", "Bài 4", "person không có skeleton pose nào")
                continue
            hai = sorted(k for k, r in pose.items() if r["occluded"] == "1" and r["outside"] == "1")
            if hai:
                flag("oms", img, doi, "pose_occ_out", "cao", "Bài 4", f"điểm {hai} vừa Occluded vừa Outside")
            thay = [k for k, r in pose.items() if _thay_duoc(r)]
            scope = {r["scope"] for r in pose.values()}
            if len(thay) < NGUONG_POSE_VISIBLE and any(k in MOC_DAU for k in thay) and UNCERTAIN not in scope:
                flag("oms", img, doi, "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ {len(thay)}/17 điểm Visible mà scope không phải {UNCERTAIN}")
            dao = []
            for (l, r_), ten in (((7, 6), "vai"), ((13, 12), "hông")):
                xl, xr = _xy(pose.get(l)), _xy(pose.get(r_))
                if xl and xr and not xl[0] < xr[0]:
                    dao.append(f"{ten}: x({l})={xl[0]:.0f} không nhỏ hơn x({r_})={xr[0]:.0f}")
            if dao:
                flag("oms", img, doi, "pose_dao_lr", "cao", "Bài 4", "đảo L/R (L phải ở trái ảnh) — " + "; ".join(dao))


# =====================================================================
# (+) OMS nâng cao
# =====================================================================
def _ghe_chua(vung, xy):
    for s, (x1, y1, x2, y2) in vung.items():
        if x1 <= xy[0] <= x2 and y1 <= xy[1] <= y2:
            return s
    return None


def _long_ghe_co_nguoi(L, img, bbox):
    """Ảnh trong lòng ghế (bỏ 20% trên/dưới, 25% hai bên để tránh viền ghế) có hình người không."""
    ten_file = next(i["file_name"] for i in L["coco"]["images"] if i["id"] == img)
    g = np.asarray(Image.open(os.path.join(L["lo"], "oms", "anh", ten_file)).convert("L"), dtype=float)
    x, y, w, h = bbox
    long_ghe = g[int(y + h * .2):int(y + h * .8), int(x + w * .25):int(x + w * .75)]
    return long_ghe.size > 0 and long_ghe.std() > NGUONG_STD_GHE_CO_NGUOI


def kiem_oms_nang_cao(L, flag):
    """seat_theo_hong, belt_khong_can_cu, ghe_tre_lech, ghe_tre_khong_tre (mức thấp, phải mở ảnh)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        persons = _persons(L)[img]
        for a in persons:
            at, pose = a.get("attributes", {}), L["pose"].get(a["id"], {})
            hong = [xy for xy in (_xy(pose.get(12)), _xy(pose.get(13))) if xy]
            if hong:
                tam = (sum(p[0] for p in hong) / len(hong), sum(p[1] for p in hong) / len(hong))
                ghe = _ghe_chua(L["vung_ghe"], tam)
                if ghe and at.get("seat") and ghe != at["seat"]:
                    flag("oms", img, f"ann={a['id']}", "seat_theo_hong", "tb", "Bài 1 × Bài 4 (+)",
                         f"hông ở vùng {ghe} nhưng seat={at['seat']} (seat tính theo hông)")
            vai = [pose.get(k) for k in (6, 7)]
            if at.get("belt") == "fastened" and pose and not any(p is not None and _thay_duoc(p) for p in vai):
                flag("oms", img, f"ann={a['id']}", "belt_khong_can_cu", "tb", "Bài 1 (+)",
                     "belt=fastened nhưng hai vai không Visible — phải là unknown nếu không thấy dây")
        for cs in (a for a in anns if ten[a["category_id"]] == "child_seat"):
            x, y, w, h = cs["bbox"]
            seat = cs.get("attributes", {}).get("seat")
            trong = [p for p in persons if x <= p["bbox"][0] + p["bbox"][2] / 2 <= x + w
                     and y <= p["bbox"][1] + p["bbox"][3] / 2 <= y + h]
            for p in trong:
                if p.get("attributes", {}).get("seat") != seat:
                    flag("oms", img, f"ann={cs['id']};{p['id']}", "ghe_tre_lech", "tb", "Bài 1 (+)",
                         f"person nằm trong child_seat {seat} nhưng seat={p.get('attributes', {}).get('seat')}")
            # Không có nhãn person: ghế trống (hợp lệ) hay trẻ thiếu nhãn? Nhãn không phân biệt được -> nhìn lòng ghế.
            if (not trong and not any(p.get("attributes", {}).get("seat") == seat for p in persons)
                    and _long_ghe_co_nguoi(L, img, cs["bbox"])):
                flag("oms", img, f"ann={cs['id']}", "ghe_tre_khong_tre", "tb", "Bài 1 (+)",
                     f"child_seat {seat} có hình người trong lòng ghế nhưng không có box person: nghi thiếu nhãn trẻ (mở ảnh)")
