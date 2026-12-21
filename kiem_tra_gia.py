"""Chặn AI bịa số tiền: mọi số tiền trong câu AI trả lời phải truy được về dữ liệu thật (giá trên thẻ tour, chính sách tour,
tin nhân viên, câu khách gõ). Câu nào nêu số tiền không có nguồn thì bỏ câu đó; bỏ hết thì main.py dùng câu dự phòng.

Cho phép: đúng giá (hoặc làm tròn đúng theo cách viết: "16 triệu" cho 15.990.000đ, "15,99 triệu"), giá nhân số khách
(2 người x 15.990.000đ), chênh lệch / tổng 2 tour, và ngưỡng tròn kiểu "dưới 10 triệu", "trên 20 triệu" (mô tả khoảng giá)."""
import re
import unicodedata

_SO_TIEN_NHO_NHAT = 10_000  # nhỏ hơn thì không phải giá tour / phụ phí
_SO_KHACH_TOI_DA = 20

_MAU_TIEN = re.compile(
    # 15.990.000đ, 15,990,000 VNĐ, 15990000 đồng
    r"(?P<dong>\d{1,3}(?:[.,]\d{3})+|\d{5,})\s*(?:đ|vnđ|vnd|đồng)(?!\w)"
    # VND 15,990,000 hoặc số tiền đầy đủ không ghi đơn vị.
    r"|\bvnd\s*(?P<dong_truoc>\d{1,3}(?:[.,]\d{3})+|\d{5,})(?![\d.,]\d)"
    r"|(?<![\d.,])(?P<dong_tran>\d{1,3}(?:[.,]\d{3}){2,})(?![\d.,]\d)"
    # 15,99 triệu, 16tr, 15tr9, 15 triệu 990 nghìn
    r"|(?P<trieu>\d+(?:[.,]\d{1,3})?)\s*(?:triệu|trieu|tr|củ|million)(?:(?P<le_dinh>\d{1,3})(?!\d)|\s+(?P<le_nghin>\d{1,3})\s*(?:nghìn|ngàn|k)(?!\w))?(?!\w)"
    # 500k, 500 nghìn
    r"|(?P<nghin>\d{1,3})\s*(?:nghìn|ngàn|k|thousand)(?!\w)",
    re.IGNORECASE,
)
_MAU_SO_SANH = re.compile(r"(?:dưới|trên|hơn|chưa tới|chưa đến|không quá|tối đa|ngân sách|vượt|under|below|over|above|up to|budget)\s*(?:mức\s*)?$", re.IGNORECASE)
_TRIEU = 1_000_000


def _so(chu: str) -> float:
    return float(chu.replace(",", "."))


def trich_so_tien(text: str) -> list[tuple[int, int, int, int]]:
    """[(số tiền, sai số chấp nhận, vị trí đầu, vị trí cuối)] theo cách viết: viết đủ đồng thì phải khớp đúng, viết theo triệu
    thì được làm tròn tới chữ số cuối cùng đã viết."""
    text = unicodedata.normalize("NFC", text or "")
    kq = []
    for m in _MAU_TIEN.finditer(text):
        if m.group("dong") or m.group("dong_truoc") or m.group("dong_tran"):
            gia_tri, sai_so = int(re.sub(r"[.,]", "", m.group("dong") or m.group("dong_truoc") or m.group("dong_tran"))), 0
        elif m.group("trieu"):
            phan = m.group("trieu")
            so_le = len(re.split(r"[.,]", phan)[1]) if re.search(r"[.,]", phan) else 0
            gia_tri = _so(phan) * _TRIEU
            if m.group("le_dinh"):  # 15tr9 = 15,9 triệu; 15tr990 = 15,99 triệu
                le = m.group("le_dinh")
                gia_tri += int(le) * _TRIEU / 10 ** len(le)
                so_le = len(le)
            elif m.group("le_nghin"):
                gia_tri += int(m.group("le_nghin")) * 1000
                so_le = 3
            gia_tri, sai_so = round(gia_tri), _TRIEU // 2 // 10 ** so_le
        else:
            gia_tri, sai_so = int(m.group("nghin")) * 1000, 500
        if gia_tri >= _SO_TIEN_NHO_NHAT:
            kq.append((gia_tri, sai_so, m.start(), m.end()))
    return kq


def _nguon_hop_le(tours: list[dict], nguon_khac: list[str]) -> set[int]:
    gia_tour = sorted({int(t["gia"]) for t in tours if isinstance(t.get("gia"), (int, float)) and t["gia"] > 0})
    hop_le = {g * k for g in gia_tour for k in range(1, _SO_KHACH_TOI_DA + 1)}
    for i, a in enumerate(gia_tour):
        for b in gia_tour[i + 1:]:
            hop_le |= {b - a, a + b}
    for text in nguon_khac:
        hop_le |= {g for g, _, _, _ in trich_so_tien(text)}
    return hop_le


def _co_nguon(gia_tri: int, sai_so: int, hop_le: set[int], truoc: str) -> bool:
    if any(abs(gia_tri - g) <= sai_so for g in hop_le):
        return True
    # "Các tour dưới 10 triệu": ngưỡng tròn mô tả khoảng giá, không phải giá của một tour cụ thể.
    return gia_tri % _TRIEU == 0 and bool(_MAU_SO_SANH.search(truoc))


_MAU_CHIA_CAU = re.compile(r"(?<=[!?…])\s+|(?<=\.)(?!\d)\s+")


def loc_gia_bia(reply: str, tours: list[dict], nguon_khac: list[str]) -> tuple[str, list[int]]:
    """Trả (câu trả lời đã bỏ các câu có số tiền không nguồn, danh sách số tiền bị bỏ). Không có số tiền lạ thì trả nguyên văn."""
    if not reply:
        return reply, []
    hop_le = None
    bia: list[int] = []
    dong_giu = []
    for dong in reply.split("\n"):
        cau_giu = []
        for cau in _MAU_CHIA_CAU.split(dong):
            so_tien = trich_so_tien(cau)
            if so_tien and hop_le is None:
                hop_le = _nguon_hop_le(tours, nguon_khac)
            la = [g for g, sai_so, dau, _ in so_tien if not _co_nguon(g, sai_so, hop_le, cau[max(0, dau - 25):dau])]
            if la:
                bia += la
            else:
                cau_giu.append(cau)
        if cau_giu or not dong.strip():
            dong_giu.append(" ".join(cau_giu))
    if not bia:
        return reply, []
    return re.sub(r"\n{3,}", "\n\n", "\n".join(dong_giu)).strip(), bia
