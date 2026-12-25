"""Các lỗi tìm thấy khi test chatbot trên link thật ngày 25/12/2026."""
import unittest
from datetime import date, timedelta
from unittest import mock

import dat_tour
import main
import ngoai_pham_vi
import ngon_ngu
import rag


def ngay(n: int) -> str:
    return (date.today() + timedelta(days=n)).isoformat()


def luot(key, ten, noi, gia, n, loai="Trong Nước", so_ngay=3):
    return {"id": "l" + key, "tour_key": key, "ten": ten, "diem_den": noi, "gia": gia, "so_ngay": so_ngay, "ngay_khoi_hanh": ngay(n),
            "loai_hinh": loai, "so_cho_con": 10, "url": "", "anh": "", "the_loai": ""}


KHO = [
    luot("dn", "Du Lịch Tây Nguyên: Đắk Nông - Hồ Tà Đùng", "Lâm Đồng", 2_690_000, 20),
    luot("dl1", "Du Lịch Đà Lạt: Thác Đamb’ri", "Lâm Đồng", 3_790_000, 21),
    luot("dl2", "Du Lịch Đà Lạt (Xuân): Quê Garden", "Lâm Đồng", 4_990_000, 40),
    luot("hl", "Du Lịch Hà Nội - Ninh Bình - Hạ Long", "Hà Nội", 11_990_000, 22, so_ngay=4),
    luot("sp", "Du Lịch Hà Nội - Mộc Châu - Điện Biên - Sapa", "Hà Nội", 13_990_000, 23, so_ngay=6),
    luot("nt", "Du Lịch Nha Trang: Vinwonders", "Khánh Hòa", 4_990_000, 24),
    luot("vh", "Du Lịch Vĩnh Hy - Ninh Chữ: Biển Xanh", "Khánh Hòa", 5_990_000, 25),
    luot("pq", "Du Lịch Phú Quốc: Safari", "Kiên Giang", 7_590_000, 26),
    luot("ac", "Du Lịch Ai Cập - Jordan: Kim Tự Tháp", "Ai Cập", 90_000_000, 27, "Nước Ngoài", 9),
    luot("db", "Du Lịch Dubai - Abu Dhabi", "Dubai", 36_990_000, 28, "Nước Ngoài", 5),
    luot("nb", "Du Lịch Nhật Bản: Tokyo", "Nhật Bản", 47_990_000, 29, "Nước Ngoài", 6),
    luot("tl", "Du Lịch Thái Lan: Bangkok", "Thái Lan", 6_890_000, 30, "Nước Ngoài", 5),
]
THE = [{"tour_key": m["tour_key"], "ten": m["ten"], "id": m["id"]} for m in KHO]


class NenKho(unittest.TestCase):
    def setUp(self):
        gia = mock.Mock()
        gia.get.return_value = {"metadatas": [dict(m) for m in KHO]}
        gia.query.return_value = {"metadatas": [[dict(m) for m in KHO]]}
        kho = {}
        live = lambda key: {"name": next(m["ten"] for m in KHO if m["tour_key"] == key), "image": ""}
        dots = [{"key": f"d{i}", "date": ngay(20 + i * 7), "price": 3_000_000, "seats": 10, "code": f"M{i}"} for i in range(3)]
        for p in (mock.patch.object(rag, "_collection", gia), mock.patch.object(dat_tour, "_doc", lambda k: kho.get(k)),
                  mock.patch.object(dat_tour, "_ghi", lambda k, st: kho.__setitem__(k, st)),
                  mock.patch.object(dat_tour, "xoa_trang_thai", lambda k: kho.pop(k, None)),
                  mock.patch.object(dat_tour, "lay_tour_live", live), mock.patch.object(dat_tour, "cac_dot_khoi_hanh", lambda d: dots)):
            p.start()
            self.addCleanup(p.stop)
        self.kho = kho

    def tim(self, cau):
        return [t["tour_key"] for t in rag.tim_tour_lien_quan(cau)]

    def noi(self, cau, action=None):
        return dat_tour.xu_ly("web-1", "", cau, action)


class DatTourBangChu(NenKho):
    def test_ngay_dau_tien_khong_chon_nham_tour(self):
        self.assertEqual(len(self.noi("Mình muốn đặt tour Đà Lạt cho 2 người lớn 1 trẻ em")["choices"]), 3)
        self.assertNotIn("Đắk Nông", str(self.kho))
        dat_tour.ghi_tour_gan_nhat("web-1", [THE[0], THE[1]])  # chat thường vừa hiện thẻ Đắk Nông
        kq = self.noi("ngày đầu tiên đi")
        self.assertIn("chọn tour trước", kq["reply"])
        self.assertIn("tour:dl1", str(kq["choices"]))
        self.assertIn("Đà Lạt", self.noi("tour thứ nhất")["reply"])
        kq = self.noi("ngày đầu tiên")  # số người nói từ câu đầu, không hỏi lại
        self.assertIn("2 người lớn, 1 trẻ em", kq["reply"])

    def test_bao_so_nguoi_truoc_khi_chon_ngay(self):
        self.noi("", {"id": "tour:dl1"})
        self.assertIn("2 người lớn, 1 trẻ em", self.noi("2 người lớn và 1 bé 5 tuổi")["reply"])
        self.assertIn("chưa hợp lệ", self.noi("0 người")["reply"])
        self.assertIn("2 người lớn, 1 trẻ em", self.noi("", {"id": "dot:d1"})["reply"])

    def test_sua_so_nguoi_o_bang_tom_tat(self):
        self.noi("", {"id": "tour:dl1"}); self.noi("", {"id": "dot:d1"}); self.noi("2 người lớn 1 trẻ em")
        for cau, mong in (("đổi thành 3 người lớn", "3 người lớn, 1 trẻ em"), ("thêm 1 trẻ em", "3 người lớn, 2 trẻ em"),
                          ("bớt 1 người lớn", "2 người lớn, 2 trẻ em"), ("chỉ 2 người thôi", "Số khách: 2 người lớn")):
            self.assertIn(mong, self.noi(cau)["reply"], cau)
        self.noi("không đồng ý")
        self.assertIn("tóm tắt", self.noi("đặt tiếp")["reply"])


class NganSachNhom(NenKho):
    def test_chia_theo_so_nguoi(self):
        for cau, suat in (("Có 50 triệu cho 4 người đi đâu được?", 4), ("ngân sách 40tr cho 2 người lớn 1 trẻ em", 2.8),
                          ("50 triệu cho bốn người", 4), ("mỗi người 10 triệu, đi 4 người", None), ("tour dưới 10 triệu cho 4 người", None),
                          ("tour 10 triệu", None), ("có 20 triệu một người, nhà 4 người", None)):
            self.assertEqual(rag.so_nguoi_chia_ngan_sach(cau), suat, cau)

    def test_khong_goi_y_tour_vuot_tong_tien(self):
        gia = [t["gia"] for t in rag.tim_tour_lien_quan("Có 50 triệu cho 4 người đi đâu được?")]
        self.assertTrue(gia)
        self.assertLessEqual(max(gia), 12_500_000)


class TimDungTour(NenKho):
    def test_vung_va_dia_danh_cu_the(self):
        self.assertEqual(self.tim("tour tay bac"), ["sp"])
        self.assertEqual(self.tim("thế còn đi Hạ Long?"), ["hl"])
        self.assertEqual(self.tim("tour Đà Lạt"), ["dl1", "dl2"])
        self.assertEqual(set(self.tim("tour Hà Nội")), {"hl", "sp"})

    def test_noi_khong_muon_di(self):
        kq = self.tim("Tour biển nhưng không phải Phú Quốc và Nha Trang")
        self.assertIn("vh", kq)
        self.assertFalse({"pq", "nt"} & set(kq))
        self.assertFalse({"tl", "dn", "nt"} & set(self.tim("Không thích Thái Lan, còn nước nào khác?")))
        self.assertEqual(rag.trich_diem_den_bi_loai("không đi Thái Lan, đi Nhật Bản"), {"Thái Lan"})

    def test_khong_kem_the_khong_lien_quan(self):
        for cau in ("Tour tháng 13", "Tour mắc quá, bớt chút đi", "Có tour đi Sao Hoả không?"):
            self.assertEqual(self.tim(cau), [], cau)
        self.assertEqual(ngoai_pham_vi.phan_loai("Tổng thống Mỹ là ai?"), "CHINH_TRI")
        self.assertIsNone(ngoai_pham_vi.phan_loai("tour Mỹ có thăm nhà tổng thống không"))

    def test_ngay_khong_co(self):
        for cau, mong in (("ngày 30/2 được không?", "ngày 30/2"), ("tháng 13", "tháng 13"), ("đi 31/4", "ngày 31/4"),
                          ("ngày 29/2", None), ("tháng 12", None), ("đi 20/1", None), ("ngày 20 tháng 12", None), ("tháng 2/2027", None)):
            self.assertEqual(rag.thoi_gian_khong_ton_tai(cau), mong, cau)

    def test_tour_tuong_tu(self):
        self.assertTrue(rag.hoi_tuong_tu("vậy có tour nào gần giống không?"))
        kq = [t["tour_key"] for t in rag.tour_tuong_tu("ac")]
        self.assertEqual(kq[0], "db")
        self.assertNotIn("ac", kq)


class TourDangBan(NenKho):
    def test_hoi_dac_diem(self):
        for cau in ("Khách sạn mấy sao?", "giá sao", "bay hãng nào vậy", "còn chỗ không"):
            self.assertTrue(rag.hoi_dac_diem_tour_dang_xem(cau), cau)
        for cau in ("tour Nhật giá bao nhiêu", "tour nào còn chỗ", "tháng 3 giá sao", "gợi ý tour có khách sạn 5 sao"):
            self.assertFalse(rag.hoi_dac_diem_tour_dang_xem(cau), cau)

    def test_so_sanh_theo_thu_tu(self):
        dat_tour.ghi_tour_gan_nhat("web-1", THE[:4])
        for cau in ("So sánh tour đầu tiên với tour thứ hai giúp mình", "so sánh tour 1 và tour 2", "so sánh 2 tour đầu"):
            self.assertEqual([t["key"] for t in dat_tour.tour_khach_chi("web-1", cau)[0]], ["dn", "dl1"], cau)


class CauChu(unittest.TestCase):
    def test_khong_chao_lai(self):
        self.assertEqual(main.chuot_cau_ai("Chào bạn, với điểm đến Sapa...", True), "Với điểm đến Sapa...")
        self.assertEqual(main.chuot_cau_ai("Chào bạn, mình là...", False), "Chào bạn, mình là...")

    def test_bo_cau_chi_co_mot_tour(self):
        bo = main.bo_cau_chi_co_mot_tour
        self.assertEqual(bo("Hiện danh sách chỉ có 1 chương trình tour, đó là hành trình Hokkaido 7 ngày 6 đêm bạn nhé."), "Hành trình Hokkaido 7 ngày 6 đêm bạn nhé.")
        self.assertEqual(bo("Mình đang có chỉ bao gồm 1 tour. Tour giá 47.990.000đ, đi 7 ngày."), "Tour giá 47.990.000đ, đi 7 ngày.")
        self.assertEqual(bo("Tour chỉ có 1 đợt."), "Tour chỉ có 1 đợt.")  # bỏ hết thì giữ nguyên

    def test_cau_bi_cat_khong_ket_bang_hai_cham(self):
        import llm_gemini
        self.assertEqual(llm_gemini._cat_ve_cau_tron_ven("Có 4 tour như sau:\n\n- Tour Hà Nội - Sa"), "Có 4 tour như sau.")

    def test_khach_tieng_anh(self):
        the = ngon_ngu.NGON_NGU.set("en")
        try:
            self.assertNotIn("Gặp nhân viên", main.chuot_cau_ai('send a message "Gặp nhân viên" for help', False))
            self.assertIn("huỷ", ngon_ngu.chuan_hoa_cau_hoi("What is your cancellation policy?"))
        finally:
            ngon_ngu.NGON_NGU.reset(the)


if __name__ == "__main__":
    unittest.main()
