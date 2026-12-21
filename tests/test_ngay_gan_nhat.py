"""Khách hỏi nơi + ngày cụ thể mà ngày đó không có tour: nêu lịch GẦN NHẤT của nơi đó kèm giá, và tour nơi khác đi đúng ngày đó
(chủ dự án yêu cầu 2026-12-17, sau khi chấm 206 câu Zalo/Facebook). Kèm các lỗi thật cùng đợt: "tháng 1 + 2", "Tết Tây lẫn Tết Ta",
"mùng 2 Tết", "tour Cam"."""
import unittest
from datetime import date
from unittest import mock

import main
import rag
from tests.test_tour_gan_dung import NenDuLieuGia, luot

HOM_NAY = date.today()
NAM = HOM_NAY.year + 1  # mọi ngày trong test là năm sau để luôn còn hạn


def d(md: str) -> str:
    return f"{NAM}-{md}"


HAN_1 = luot("han-1", "Du Lịch Hàn Quốc: Seoul - Nami", 5, d("01-01"), "Hàn Quốc", 19_990_000)
HAN_TET = luot("han-tet", "Du Lịch Hàn Quốc (Tết Âm Lịch): Seoul", 5, d("02-06"), "Hàn Quốc", 27_990_000)
NHAT_25 = luot("nhat-25", "Du Lịch Nhật Bản: Tokyo - Phú Sĩ", 6, d("01-25"), "Nhật Bản", 45_990_000)
DL_25 = luot("dl-25", "Du Lịch Đài Loan: Đài Bắc", 5, d("01-24"), "Đài Loan", 14_990_000)
THAI_6 = luot("thai-6", "Du Lịch Thái Lan (Tết Âm Lịch): Bangkok", 5, d("02-06"), "Thái Lan", 12_990_000)
THAI_8 = luot("thai-8", "Du Lịch Thái Lan (Tết Âm Lịch): Pattaya", 5, d("02-08"), "Thái Lan", 13_390_000)
DL_TET2 = luot("dl-tet2", "Du Lịch Đài Loan (Tết Âm Lịch)", 5, d("02-07"), "Đài Loan", 21_990_000)
DL_TAY = luot("dl-tay", "Du Lịch Đài Loan (Tết Dương Lịch)", 5, f"{HOM_NAY.year}-12-30", "Đài Loan", 15_990_000)
CPC = luot("cpc", "Du Lịch Campuchia: Phnom Penh - Bokor", 4, d("02-07"), "Campuchia", 6_990_000)
DU_LIEU = [HAN_1, HAN_TET, NHAT_25, DL_25, THAI_6, THAI_8, DL_TET2, DL_TAY, CPC]


class NenNgay(NenDuLieuGia):
    def setUp(self):
        gia = mock.Mock()
        gia.get.return_value = {"metadatas": [dict(m) for m in DU_LIEU]}
        gia.query.return_value = {"metadatas": [[dict(m) for m in DU_LIEU]]}
        p = mock.patch.object(rag, "_collection", gia)
        p.start()
        self.addCleanup(p.stop)
        # Tết Âm năm sau là 06/02 trong dữ liệu test, bất kể năm chạy test.
        p2 = mock.patch.dict(rag._MUNG_1_TET_AM, {NAM: date(NAM, 2, 6)})
        p2.start()
        self.addCleanup(p2.stop)


class DocThoiGian(unittest.TestCase):
    def test_nhieu_thang(self):
        self.assertEqual(rag.trich_cac_thang_khoi_hanh("báo giá + lịch tháng 1 + 2"), [1, 2])
        self.assertEqual(rag.trich_cac_thang_khoi_hanh("tháng 1 và tháng 2"), [1, 2])
        self.assertEqual(rag.trich_cac_thang_khoi_hanh("tour tháng 1-3"), [1, 2, 3])
        self.assertEqual(rag.trich_cac_thang_khoi_hanh("tháng 12 2 người"), [12])
        self.assertEqual(rag.trich_cac_thang_khoi_hanh("tháng 3 - 4 ngày"), [3])

    def test_hai_dip_tet(self):
        dip = rag.trich_dip_le("Tư vấn mình tour dịp Tết Tây lẫn tết Ta với")
        self.assertEqual(dip.mo_ta, "vào dịp Tết Dương lịch và Tết Âm lịch")
        self.assertEqual(rag.trich_dip_le("tour Tết Âm lịch").mo_ta, "vào dịp Tết Âm lịch")

    def test_mung_tet(self):
        with mock.patch.dict(rag._MUNG_1_TET_AM, {NAM: date(NAM, 2, 6)}):
            self.assertEqual(rag.cac_ngay_mung_tet("tour Cam đi Bokor ngày mùng 2 tết"), [date(NAM, 2, 7)])
        self.assertEqual(rag.cac_ngay_mung_tet("mùng 1 tháng 5"), [])

    def test_hai_ngay(self):
        self.assertEqual(len(rag.cac_ngay_cu_the("đi 1/2 và 3/2")), 2)

    def test_viet_tat_cam(self):
        self.assertIn("tour Campuchia", rag.mo_rong_viet_tat("cty có tour Cam đi Bokor"))
        self.assertNotIn("Campuchia", rag.mo_rong_viet_tat("cam kết hoàn tiền"))
        self.assertEqual(rag.mo_rong_viet_tat("tour Cam Ranh 3 ngày"), "tour Cam Ranh 3 ngày")

    def test_viet_tat_sing(self):
        self.assertEqual(rag.mo_rong_viet_tat("Trung Quốc và Sing ạ"), "Trung Quốc và Singapore ạ")
        self.assertEqual(rag.mo_rong_viet_tat("tour Singapore"), "tour Singapore")

    def test_sau_tet_khong_phai_dip_tet(self):
        self.assertTrue(rag.noi_lech_quanh_dip("tour Hà Lan và Áo sau Tết nhé"))
        self.assertTrue(rag.noi_lech_quanh_dip("trước tết âm tầm 10 ngày"))
        self.assertFalse(rag.noi_lech_quanh_dip("tour dịp Tết"))


class LichGanNhat(NenNgay):
    def test_ngay_khong_co_lay_lich_gan_nhat_khong_phai_som_nhat(self):
        dung, goi_y = self.tim("tour Hàn Quốc đi ngày 25/1")
        self.assertEqual(dung, [])
        self.assertEqual(self.ids(goi_y)[0], "han-tet", "06/02 gần 25/01 hơn 01/01")
        self.assertEqual(goi_y["da_noi"], ["vào ngày 25/01"])

    def test_goi_y_tour_noi_khac_cung_ngay(self):
        _, goi_y = self.tim("tour Hàn Quốc đi ngày 25/1")
        self.assertEqual([t["id"] for t in goi_y["cung_thoi_gian"]][:1], ["nhat-25"])
        self.assertNotIn("han-1", [t["id"] for t in goi_y["cung_thoi_gian"]])

    def test_mung_2_tet(self):
        _, goi_y = self.tim("tour Thái Lan mùng 2 tết")
        self.assertEqual(self.ids(goi_y)[0], "thai-8", "hoà khoảng cách thì ưu tiên lượt sau ngày khách hỏi")
        self.assertIn("dl-tet2", [t["id"] for t in goi_y["cung_thoi_gian"]])

    def test_nhieu_thang_lay_du(self):
        dung, _ = self.tim("A cần lịch đi Hàn Quốc tháng 1 + 2")
        self.assertEqual(sorted(t["id"] for t in dung), ["han-1", "han-tet"])

    def test_hai_dip_tet_lay_du(self):
        dung, _ = self.tim("Tư vấn mình tour Đài Loan dịp Tết Tây lẫn tết Ta với")
        self.assertEqual({t["id"] for t in dung}, {"dl-tay", "dl-tet2"})


class CauTraLoi(NenNgay):
    def test_zalo_facebook(self):
        _, goi_y = self.tim("tour Hàn Quốc đi ngày 25/1")
        cau = main.tra_loi_gan_dung(goi_y, mang_xa_hoi=True)
        self.assertTrue(cau.startswith("Dạ tour Hàn Quốc bên em chưa có lịch khởi hành vào ngày 25/01 ạ."), cau)
        self.assertIn(f"Lịch gần nhất là ngày 06/02/{NAM}, giá khoảng 28 triệu/khách", cau)
        self.assertIn("Nhật Bản (25/01, khoảng 46 triệu)", cau)
        self.assertIn("Anh/Chị cân nhắc đi ngày 06/02", cau)
        self.assertNotIn("gặp nhân viên", cau.lower())

    def test_web(self):
        _, goi_y = self.tim("tour Hàn Quốc đi ngày 25/1")
        cau = main.tra_loi_gan_dung(goi_y)
        self.assertIn(f"Lịch gần nhất là ngày 06/02/{NAM}: “Du Lịch Hàn Quốc (Tết Âm Lịch): Seoul”, giá 27.990.000 đ/khách.", cau)
        self.assertIn("“Du Lịch Nhật Bản: Tokyo - Phú Sĩ” (khởi hành 25/01", cau)

    def test_noi_khong_co_tour_goi_y_cung_ngay(self):
        with mock.patch.dict(rag._MUNG_1_TET_AM, {NAM: date(NAM, 2, 6)}):
            cung = rag.tour_khac_cung_thoi_gian(rag.bo_loc_thoi_gian("tour Xẻo Quýt mùng 2 tết"), None,
                                                khoang=rag.khoang_ngay_khach_hoi("tour Xẻo Quýt mùng 2 tết"))
            cau = main.tra_loi_noi_khong_co_tour("Xẻo Quýt", True, cung, rag.mo_ta_thoi_gian("tour Xẻo Quýt mùng 2 tết"))
        self.assertTrue(cau.startswith("Dạ hiện bên em chưa có tour đi Xẻo Quýt ạ. Mùng 2 Tết (07/02) bên em có tour"), cau)
        self.assertNotIn("gặp nhân viên", cau.lower())


class KhachGuiSo(unittest.TestCase):
    def test_bo_cau_xin_so(self):
        cau = ("Dạ chào Anh/Chị, em đã nhận được thông tin số điện thoại của mình rồi ạ.\n\nTour Đài Loan khởi hành 07/02. "
               "Anh/Chị vui lòng để lại số điện thoại giúp em, nhân viên sẽ gọi ạ.")
        self.assertEqual(main.bo_cau_xin_so(cau), "Tour Đài Loan khởi hành 07/02.")
        self.assertIsNone(main.bo_cau_xin_so("Anh/Chị để lại số điện thoại giúp em ạ."))

    def test_khach_gui_so_khong_tra_danh_sach_hotline(self):
        from fastapi import BackgroundTasks
        import admin_chat
        with mock.patch.object(main, "tim_tour_lien_quan", return_value=[]), \
                mock.patch.object(main, "hoi_gemini", return_value="Dạ em gửi lịch trình ạ.") as ai, \
                mock.patch.object(main, "ghi_chu_nhan_vien", return_value=None), \
                mock.patch.object(main, "kiem_tra_rate_limit", return_value=None), \
                mock.patch.object(admin_chat, "inbound", return_value={"action": "BOT"}):
            res = main._xu_ly_chat(main.ChatRequest(message="Cho em lịch trình tour Đài Loan mùng 2. 0901234567 số đt của em đây ạ", conversation_id="5f0c8a51-2b7e-4c1a-9d3e-7a6b5c4d3e21"),
                                   BackgroundTasks(), "u-sdt", None, "WEB", "u-sdt", {"name": "A"})
        self.assertNotIn("1900 6668", res["reply"])
        ai.assert_called_once()


if __name__ == "__main__":
    unittest.main()
