"""luat_ai.py — quy tắc do trợ lý AI viết theo prompt trong ket-qua/prompt_ai.md (Day 23 · chặng 4).

Quy tắc: pose Bài 4, L = trái ảnh = số lẻ. Vai (6 R, 7 L) và háng (12 R, 13 L) phải có x(L) < x(R).
Không kiểm cổ tay (10, 11): khoanh tay là hợp lệ. Chỉ dùng thư viện chuẩn, không đọc ảnh/video.
"""


def pose_dao_lr(diem):
    """diem: dict point_id (1-17) -> (x, y) chỉ gồm điểm có toạ độ. Trả list cặp bị đảo, [] nếu đúng."""
    loi = []
    for l, r, ten in ((7, 6, "vai"), (13, 12, "hong")):
        if l in diem and r in diem and not diem[l][0] < diem[r][0]:
            loi.append(ten)
    return loi
