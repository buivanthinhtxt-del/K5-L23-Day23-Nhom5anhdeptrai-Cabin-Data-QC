"""Thử quy tắc luat_ai.pose_dao_lr: 5 ca SAI phải ra cờ, 5 ca ĐÚNG phải ra 0 cờ (dữ liệu tự dựng, không có người thật)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from luat_ai import pose_dao_lr

# Ca chuẩn: người ngồi thẳng, L (lẻ) bên trái ảnh nên x nhỏ hơn R (chẵn).
CHUAN = {6: (400, 500), 7: (200, 500), 12: (360, 700), 13: (240, 700), 10: (300, 600), 11: (310, 600)}


def doi(diem, a, b):
    """Đổi chỗ x của hai điểm (mô phỏng gán nhầm số điểm)."""
    d = dict(diem)
    d[a], d[b] = (diem[b][0], diem[a][1]), (diem[a][0], diem[b][1])
    return d


SAI = {
    "S1 đảo vai": doi(CHUAN, 6, 7),
    "S2 đảo háng": doi(CHUAN, 12, 13),
    "S3 đảo cả vai và háng": doi(doi(CHUAN, 6, 7), 12, 13),
    "S4 vai trùng x (không nhỏ hơn)": {**CHUAN, 7: (400, 500)},
    "S5 háng L lệch sang phải": {**CHUAN, 13: (500, 700)},
}
DUNG = {
    "D1 ngồi thẳng": CHUAN,
    "D2 khoanh tay (cổ tay 10, 11 bắt chéo)": {**CHUAN, 10: (210, 600), 11: (390, 600)},
    "D3 thiếu háng (Outside, không có toạ độ)": {k: v for k, v in CHUAN.items() if k not in (12, 13)},
    "D4 nghiêng người nhưng vẫn đúng thứ tự": {6: (700, 520), 7: (520, 480), 12: (690, 700), 13: (560, 690)},
    "D5 thiếu vai, háng đúng": {k: v for k, v in CHUAN.items() if k not in (6, 7)},
}


class LuatAi(unittest.TestCase):
    def test_5_ca_sai_ra_5_co(self):
        ket_qua = {ten: pose_dao_lr(d) for ten, d in SAI.items()}
        self.assertTrue(all(ket_qua.values()), ket_qua)
        self.assertEqual(sum(bool(v) for v in ket_qua.values()), 5)

    def test_5_ca_dung_ra_0_co(self):
        ket_qua = {ten: pose_dao_lr(d) for ten, d in DUNG.items()}
        self.assertEqual({k: v for k, v in ket_qua.items() if v}, {})


if __name__ == "__main__":
    unittest.main()
