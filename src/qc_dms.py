"""qc_dms.py — Kiểm chéo DMS: TODO-3, TODO-4 và Tuỳ chọn (+) MAR / kịch bản.

Phụ trách: Trần Nguyễn Phi Long (2A202604058) · Nhom5anhdeptrai · Day 23.
Tách riêng mô-đun theo TEAM.md để tránh xung đột khi cả nhóm làm song song.
"""
import os
import statistics
from collections import Counter, defaultdict

from cabin_chuan import GIA_TRI, SO_FRAME_TOI_THIEU, ear_mat, mar, runs


EAR_TY_LE_NGUONG = 0.45
EAR_SO_FRAME_TOI_THIEU = 5

# Miệng nói chuyện (talk) trên dữ liệu cabin thường có MAR <= 0.30,
# trong khi ngáp thật (yawn) có MAR >= 0.58. Ngưỡng 0.50 tách biệt sạch hai nhóm.
MAR_NGUONG_NGAP = 0.50
MAR_SO_FRAME_TOI_THIEU = 10


def kiem_dms_su_kien_vs_frame(L, flag, gop_frame):
    """TODO-3 (DMS): đối chiếu 2 chiều events.csv <-> frames.csv + ngoài GIA_TRI + chồng lấn."""
    for clip, frs in L["frames"].items():
        if not frs:
            continue
        frame_map = {int(fr["frame"]): fr for fr in frs}

        # 1. Nhãn từng frame nằm ngoài tập GIA_TRI (VD: bỏ trống hoặc sai tên nhãn)
        for col, hop_le in GIA_TRI.items():
            sai_frames = [int(fr["frame"]) for fr in frs if fr.get(col, "") not in hop_le]
            for a, b in gop_frame(sai_frames):
                gia_tri_sai = sorted({repr(frame_map[f].get(col, "")) for f in range(a, b + 1) if f in frame_map})
                flag(
                    "dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS",
                    f"cột {col} có giá trị ngoài GIA_TRI: {', '.join(gia_tri_sai)} ({b - a + 1} frame)",
                )

        evs = L["events"].get(clip, [])

        # 2. Hai sự kiện cùng loại chồng lấn nhau
        by_type = defaultdict(list)
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s or t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue
            by_type[ten].append((s, t, e["row"], e))

        overlapping_rows = set()
        for ten, ds in by_type.items():
            ds.sort(key=lambda item: (item[0], item[1], int(item[2])))
            prev_end = None
            prev_row = None
            for s, t, row_id, _ in ds:
                if prev_end is not None and s <= prev_end:
                    ov_end = min(t, prev_end)
                    flag(
                        "dms", clip, f"{s}-{ov_end}", "chong_lan", "cao", "DMS",
                        f"sự kiện {ten} dòng {prev_row} và {row_id} chồng lấn trên {s}-{ov_end}",
                    )
                    overlapping_rows.add(row_id)
                    prev_end = max(prev_end, t)
                else:
                    prev_end = t
                    prev_row = row_id

        # 3a. Chiều sự kiện -> nhãn frame
        # Bỏ qua sự kiện đảo start/end, quá ngắn (đã cờ ở dms_bang_su_kien) và sự kiện trùng chồng lấn.
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s or t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue
            if e["row"] in overlapping_rows:
                continue
            seg_frs = [frame_map[f] for f in range(s, t + 1) if f in frame_map]
            if not seg_frs:
                continue

            if ten == "eyes_closed":
                open_frames = [int(fr["frame"]) for fr in seg_frs if fr["eye"] == "open"]
                for a, b in gop_frame(open_frames):
                    flag(
                        "dms", clip, f"{a}-{b}", "su_kien_vs_frame", "cao", "DMS",
                        f"sự kiện eyes_closed ({s}-{t}, dòng {e['row']}) chứa {b - a + 1} frame eye=open",
                    )
            elif ten in ("yawn", "phone"):
                col, muc_tieu = ("mouth", "yawn") if ten == "yawn" else ("gaze", "phone")
                khop = sum(1 for fr in seg_frs if fr[col] == muc_tieu)
                if khop * 2 < len(seg_frs):
                    flag(
                        "dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                        f"sự kiện {ten} (dòng {e['row']}) chỉ có {khop}/{len(seg_frs)} frame {col}={muc_tieu} (< 50%)",
                    )

        # 3b. Chiều nhãn frame -> sự kiện (dùng runs() theo cabin_chuan)
        # Khi đối chiếu độ phủ, chuẩn hoá (min, max) cho sự kiện gõ đảo để không cờ nhầm thiếu sự kiện.
        khoang_su_kien = defaultdict(list)
        for e in evs:
            es, ee = sorted((int(e["start"]), int(e["end"])))
            khoang_su_kien[e["event"]].append((es, ee))

        for col, gia_tri, ten_sk in (
            ("eye", "closed", "eyes_closed"),
            ("mouth", "yawn", "yawn"),
            ("gaze", "phone", "phone"),
        ):
            min_len = SO_FRAME_TOI_THIEU[ten_sk]
            for rs, re_idx in runs([fr[col] == gia_tri for fr in frs]):
                if re_idx - rs + 1 < min_len:
                    continue
                f_start = int(frs[rs]["frame"])
                f_end = int(frs[re_idx]["frame"])
                run_len = f_end - f_start + 1
                co_phu = any(
                    max(0, min(f_end, ee) - max(f_start, es) + 1) * 2 >= run_len
                    for es, ee in khoang_su_kien.get(ten_sk, ())
                )
                if not co_phu:
                    flag(
                        "dms", clip, f"{f_start}-{f_end}", "frame_thieu_su_kien", "cao", "DMS",
                        f"{col}={gia_tri} liên tục {run_len} frame (>= {min_len}) nhưng thiếu sự kiện {ten_sk} phủ >= 50%",
                    )


def kiem_dms_ear(L, flag, gop_frame, diem_dung_duoc):
    """TODO-4 (DMS × Bài 3): đối chiếu EAR theo ngưỡng riêng từng clip (45% trung vị lúc mắt mở)."""
    for clip, frs in L["frames"].items():
        if not frs:
            continue
        frame_map = {int(fr["frame"]): fr for fr in frs}
        diem_theo_frame = {int(fr["frame"]): diem_dung_duoc(L, clip, int(fr["frame"])) for fr in frs}

        doan_theo_mat = []
        for mat in ("mattrai", "matphai"):
            ear_map = {}
            open_vals = []
            for fidx, d in diem_theo_frame.items():
                val = ear_mat(d, mat)
                if val is not None:
                    ear_map[fidx] = val
                    if frame_map[fidx]["eye"] == "open":
                        open_vals.append(val)
            if not open_vals:
                continue

            med_open = statistics.median(open_vals)
            nguong = EAR_TY_LE_NGUONG * med_open
            thap_frames = [
                fidx for fidx, val in ear_map.items()
                if frame_map[fidx]["eye"] == "open" and val < nguong
            ]
            for a, b in gop_frame(thap_frames):
                if b - a + 1 >= EAR_SO_FRAME_TOI_THIEU:
                    mean_ear = statistics.mean(ear_map[f] for f in range(a, b + 1) if f in ear_map)
                    doan_theo_mat.append((a, b, mat, mean_ear, med_open, nguong))

        # Gộp hai đoạn giao nhau giữa mattrai và matphai thành 1 cờ rõ ràng
        doan_theo_mat.sort(key=lambda item: (item[0], item[1], item[2]))
        merged = []
        for item in doan_theo_mat:
            a, b, mat, mean_ear, med_open, nguong = item
            if merged and a <= merged[-1]["b"]:
                cur = merged[-1]
                cur["a"] = min(cur["a"], a)
                cur["b"] = max(cur["b"], b)
                cur["eyes"].append((mat, mean_ear, med_open, nguong))
            else:
                merged.append({"a": a, "b": b, "eyes": [(mat, mean_ear, med_open, nguong)]})

        for seg in merged:
            mo_ta_mat = "; ".join(
                f"{m}: EAR TB={me:.3f} < 45% mở ({ng:.3f}, med={med:.3f})"
                for m, me, med, ng in seg["eyes"]
            )
            ghi_chu = "cả 2 mắt (nghi nhãn eye sai)" if len(seg["eyes"]) == 2 else "chỉ 1 mắt (nghi lỗi điểm/loá kính)"
            flag(
                "dms", clip, f"{seg['a']}-{seg['b']}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                f"eye=open nhưng EAR tụt sâu ({ghi_chu}) — {mo_ta_mat}",
            )


def _phan_tich_ky_vong(chuoi):
    """Phân tích cột su_kien_ky_vong trong kich_ban.csv (VD: 'eyes_closed=1;yawn=1' hoặc '-')."""
    chuoi = (chuoi or "").strip()
    if not chuoi or chuoi == "-":
        return {}
    kq = {}
    for muc in chuoi.split(";"):
        muc = muc.strip()
        if not muc or "=" not in muc:
            continue
        ten, so = muc.split("=", 1)
        kq[ten.strip()] = int(so.strip())
    return kq


def kiem_dms_mar_kich_ban(L, flag, gop_frame, diem_dung_duoc):
    """(+) MAR cao >= 10 frame nhưng mouth != yawn; số sự kiện lệch kich_ban.csv (cờ cấp clip)."""
    # 1. MAR đối chiếu nhãn mouth
    for clip, frs in L["frames"].items():
        if not frs:
            continue
        mar_map = {}
        cao_frames = []
        for fr in frs:
            fidx = int(fr["frame"])
            val = mar(diem_dung_duoc(L, clip, fidx))
            if val is None:
                continue
            mar_map[fidx] = val
            if fr["mouth"] != "yawn" and val >= MAR_NGUONG_NGAP:
                cao_frames.append(fidx)

        for a, b in gop_frame(cao_frames):
            if b - a + 1 >= MAR_SO_FRAME_TOI_THIEU:
                vals = [mar_map[f] for f in range(a, b + 1) if f in mar_map]
                flag(
                    "dms", clip, f"{a}-{b}", "mar_vs_nhan", "tb", "DMS × Bài 3 (+)",
                    f"MAR >= {MAR_NGUONG_NGAP:.2f} liên tục {b - a + 1} frame "
                    f"(TB={statistics.mean(vals):.2f}, max={max(vals):.2f}) nhưng mouth != yawn",
                )

    # 2. Số sự kiện theo kich_ban.csv vs events.csv (cờ cấp clip -> vi_tri để trống)
    clip_to_scenario = {}
    for r in L["manifest"]:
        stem = os.path.splitext(r["file"])[0]
        if stem in L["frames"]:
            clip_to_scenario[stem] = r["scenario"]

    for clip in sorted(L["frames"].keys()):
        sc = clip_to_scenario.get(clip)
        if not sc or sc not in L["kich_ban"]:
            continue
        ky_vong = _phan_tich_ky_vong(L["kich_ban"][sc].get("su_kien_ky_vong", ""))
        thuc_te = dict(Counter(e["event"] for e in L["events"].get(clip, [])))
        if ky_vong != thuc_te:
            kv_s = ";".join(f"{k}={v}" for k, v in sorted(ky_vong.items())) or "0"
            tt_s = ";".join(f"{k}={v}" for k, v in sorted(thuc_te.items())) or "0"
            flag(
                "dms", clip, "", "lech_kich_ban", "tb", "DMS (+)",
                f"kịch bản {sc} kỳ vọng [{kv_s}] nhưng events.csv có [{tt_s}]",
            )
