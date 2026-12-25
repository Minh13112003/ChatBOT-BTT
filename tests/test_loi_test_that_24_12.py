"""Các lỗi tìm thấy khi test chatbot thật bằng trình duyệt ngày 24/12/2026."""
import unittest
from datetime import date, timedelta
from unittest import mock

import dat_tour
import main
import rag
from tests.helpers import NenTest


def ngay(n: int) -> str:
    return (date.today() + timedelta(days=n)).isoformat()


def luot(ma, key, ten, noi, gia, n, loai="Nước Ngoài"):
    return {"id": ma, "tour_key": key, "ten": ten, "diem_den": noi, "gia": gia, "so_ngay": 5, "ngay_khoi_hanh": ngay(n),
            "loai_hinh": loai, "so_cho_con": 10, "url": "", "anh": ""}


KHO = [
    luot("a1", "ka", "Du Lịch Nhật Bản: Tokyo", "Nhật Bản", 30_000_000, 20),
    luot("a2", "ka", "Du Lịch Nhật Bản: Tokyo", "Nhật Bản", 25_000_000, 60),
    luot("b1", "kb", "Du Lịch Nhật Bản: Osaka", "Nhật Bản", 40_000_000, 30),
    luot("c1", "kc", "Du Lịch Trung Quốc: Bắc Kinh", "Trung Quốc", 20_000_000, 15),
    luot("d1", "kd", "Du Lịch Đắk Nông - Buôn Ma Thuột", "Lâm Đồng", 4_000_000, 10, "Trong Nước"),
    luot("d2", "ke", "Du Lịch Đà Lạt - Cầu Đất", "Lâm Đồng", 4_500_000, 12, "Trong Nước"),
]
THE = [{"tour_key": "ka", "ten": KHO[0]["ten"], "id": "a1"}, {"tour_key": "kb", "ten": KHO[2]["ten"], "id": "b1"}]


class YDinhDatTour(unittest.TestCase):
    def test_tu_van_tour_cau_dat_khong_mo_dat_tour(self):
        for cau in ("Mình quan tâm tour “Du Lịch Đà Lạt - Cầu Đất”, tư vấn thêm giúp mình", "tour Cầu Đất giá bao nhiêu", "tour cau dat co gi vui"):
            self.assertFalse(dat_tour.hoi_dat_tour(cau), cau)

    def test_muon_dat_that_van_nhan(self):
        for cau in ("Tôi muốn đặt tour “Du Lịch Đà Lạt - Cầu Đất”", "đặt tour Cầu Đất", "dat tour cau dat", "đặt tour này"):
            self.assertTrue(dat_tour.hoi_dat_tour(cau), cau)


class HoiThongTinCongTy(unittest.TestCase):
    def test_hoi_dia_chi_hotline(self):
        for cau in ("Công ty mình địa chỉ ở đâu, số hotline bao nhiêu?", "công ty anh có chi nhánh Hà Nội không"):
            self.assertIsNone(rag.can_nhan_vien_som(cau, True), cau)

    def test_khach_doan_van_bao_nhan_vien(self):
        for cau in ("Công ty mình muốn đi Đà Nẵng", "Công ty em ở địa chỉ quận 1 cần tour cho đoàn", "Công ty tôi cần báo giá, gọi số điện thoại này"):
            self.assertEqual(rag.can_nhan_vien_som(cau, True), "DOANH_NGHIEP", cau)


class SoDienThoai(unittest.TestCase):
    def test_so_gia_bi_tu_choi(self):
        for so in ("0000000000", "0999999999", "0123456789", "09000"):
            self.assertIsNone(main._MAU_SDT_VN.match(so), so)
        for so in ("0900000101", "0832666000", "+84832666000", "84352108999"):
            self.assertIsNotNone(main._MAU_SDT_VN.match(so), so)


class TimTour(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(rag, "tat_ca_luot_con_han", return_value=KHO)
        p.start(); self.addCleanup(p.stop)

    def test_hoi_noi_bat_ky_khong_giu_diem_den_cu(self):
        tet = luot("t1", "kt", "Du Lịch Trung Quốc (Tết Âm Lịch 2027): Thượng Hải", "Thượng Hải", 34_000_000, 40)
        han = luot("t2", "kh", "Du Lịch Hàn Quốc (Tết Âm Lịch 2027): Seoul", "Hàn Quốc", 30_000_000, 40)
        ls = [{"role": "user", "content": "Tour Trung Quốc có không?"}]
        with mock.patch.object(rag, "tat_ca_luot_con_han", return_value=KHO + [tet, han]):
            gd: dict = {}
            keys = {t["tour_key"] for t in rag.tim_tour_lien_quan("Tết này đi đâu đẹp?", lich_su=ls, goi_y_gan_dung=gd)}
            self.assertEqual((keys, gd), ({"kt", "kh"}, {}))
            # Câu nối tiếp thật sự: vẫn là Trung Quốc, và thấy tour Tết có điểm đến ghi là Thượng Hải.
            keys = {t["tour_key"] for t in rag.tim_tour_lien_quan("dịp Tết có không?", lich_su=ls, goi_y_gan_dung=gd)}
            self.assertEqual((keys, gd), ({"kt"}, {}))

    def test_con_cho_nao_khong_la_hoi_noi(self):
        self.assertFalse(rag.hoi_noi_bat_ky("tháng 12 còn chỗ nào không"))
        self.assertTrue(rag.hoi_noi_bat_ky("tháng 3 nên đi nước nào"))

    def test_tour_da_lat_dung_truoc(self):
        self.assertEqual([t["tour_key"] for t in rag.tim_tour_lien_quan("Tour Đà Lạt")], ["ke"])  # 25/12: bỏ hẳn tour cùng tỉnh không đi Đà Lạt

    def test_the_khong_phai_luot_gan_nhat(self):
        self.assertTrue(rag.khong_phai_luot_gan_nhat(main.chuan_hoa_the_tour(KHO[1])))
        self.assertFalse(rag.khong_phai_luot_gan_nhat(main.chuan_hoa_the_tour(KHO[0])))


class ChiVaoThe(NenTest):
    def setUp(self):
        super().setUp()
        p = mock.patch.object(rag, "tat_ca_luot_con_han", return_value=KHO)
        p.start(); self.addCleanup(p.stop)
        dat_tour.ghi_tour_gan_nhat("s1", THE)

    def chi(self, cau):
        ds, thu_tu = dat_tour.tour_khach_chi("s1", cau)
        return [t["key"] for t in ds], thu_tu

    def test_so_thu_tu(self):
        self.assertEqual(self.chi("Tour đầu tiên giá bao nhiêu?"), (["ka"], True))
        self.assertEqual(self.chi("tour thứ hai thì sao"), (["kb"], True))
        self.assertEqual(self.chi("how much is the second tour"), (["kb"], True))
        self.assertEqual(self.chi("tour đó có ngày nào"), (["ka", "kb"], False))
        self.assertEqual(rag.trich_loai_hinh("Tháng 3 nên đi nước nào?"), "Nước Ngoài")
        for cau in ("Lần đầu tiên đi nước ngoài cần gì?", "khởi hành thứ hai được không", "tour cuối năm có gì"):
            self.assertEqual(self.chi(cau), ([], False), cau)

    def test_tu_van_them_dung_tour_trong_ngoac(self):
        self.assertEqual(self.chi("Mình quan tâm tour “Du Lịch Nhật Bản: Osaka”, tư vấn thêm giúp mình"), (["kb"], True))
        self.assertEqual(self.chi("Mình quan tâm tour “Du Lịch Nhật Bản: Khác”"), ([], False))

    def test_hoi_tour_dau_roi_van_hoi_duoc_tour_hai(self):
        dat_tour.ghi_tour_gan_nhat("s1", THE[:1], giu_danh_sach=True)
        self.assertEqual(self.chi("tour đó đi mấy ngày"), (["ka"], False))
        self.assertEqual(self.chi("còn tour thứ hai?"), (["kb"], True))
        self.assertEqual(dat_tour._tim_ung_vien("đặt tour thứ hai", dat_tour._doc("s1"))[0]["key"], "kb")

    def test_lay_dung_luot_da_hien(self):
        self.assertEqual([m["id"] for m in rag.luot_cua_tour("ka", "a2")], ["a2"])
        self.assertEqual([m["id"] for m in rag.luot_cua_tour("ka", "het-han")], ["a1"])


if __name__ == "__main__":
    unittest.main()
