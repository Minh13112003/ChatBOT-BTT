"""Ngôn ngữ cuộc chat. Câu trả lời đặt tour dùng mẫu cố định, giữ nguyên dữ liệu tour."""
import re
import unicodedata
from contextvars import ContextVar

NGON_NGU = ContextVar("ngon_ngu", default="vi")

# Từ thường gặp giúp phân biệt cả tiếng Việt không dấu và câu tiếng Anh ngắn.
_VI = set("toi minh em anh chi ban bo qua moi huong dan truoc do la ra xin chao cam on co khong ko kpo chua muon can di den du lich tham quan hoi tim xem dat chot ngay thang nam nguoi lon tre be gia trieu bao nhieu nao gi vay nha nhe a voi giup cho duoc roi the nao dang ky lich khoi hanh huy doi nga nhat han thai trung quoc viet nam".split())
_EN = set("i we you my our your am interested information details more good morning afternoon evening help assistance want would like need please can could do does is are have has any what where when how much many which would tell show find book booking travel trip visiting visit go to for from with in on about available availability price cost cheap budget days nights adults adult kids children child infant baby yes no thanks thank hello english cancel change confirm next start departure january february march april may june july august september october november december jan feb mar apr jun jul aug sep oct nov dec japan korea china russia thailand germany france italy spain egypt australia cambodia taiwan europe".split())


def nhan_dien(text: str) -> str | None:
    text = unicodedata.normalize("NFC", text).lower().strip()
    co_dau = bool(re.search(r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]", text))
    khong_dau = "".join(c for c in unicodedata.normalize("NFD", text.replace("đ", "d")) if not unicodedata.combining(c))
    tu = re.findall(r"[a-z]+", khong_dau)
    if not tu:
        return None
    vi = sum(t in _VI for t in tu)
    # Không đếm các từ có dấu như “đó” thành từ tiếng Anh “do”.
    en = sum(t in _EN for t in re.findall(r"\b[a-z]+\b", text))
    if en > vi and (not co_dau or en >= 2):
        return "en"
    if vi > en or co_dau:
        return "vi"
    return None


def chao_hai_thu_tieng(text: str) -> bool:
    return bool(re.fullmatch(r"hi[!.?\s]*", text.strip(), re.IGNORECASE))


CHAO_HAI_THU_TIENG = ("Xin chào! Mình là bttAI của BenThanh Tourist. Bạn muốn tư vấn tour nào ạ?\n\n"
                     "Hello! I'm bttAI from BenThanh Tourist. Which tour would you like help with?")


def en() -> bool:
    return NGON_NGU.get() == "en"


def tr(vi: str, tieng_anh: str) -> str:
    return tieng_anh if en() else vi


# Chuyển các điều kiện thường gặp sang từ khoá RAG/luồng đặt tour đã hỗ trợ.
# Tên riêng tiếng Anh cũng được đối chiếu bằng ALIAS_DIEM_DEN hiện có.
_CUM_TU = {
    "north korea": "Triều Tiên", "south korea": "Hàn Quốc", "china": "Trung Quốc",
    "taiwan": "Đài Loan", "germany": "Đức", "italy": "Ý", "spain": "Tây Ban Nha",
    "united kingdom": "Anh", "united states": "Hoa Kỳ", "australia": "Úc",
    "egypt": "Ai Cập", "south africa": "Nam Phi", "cambodia": "Campuchia",
    "japan": "Nhật Bản", "korea": "Hàn Quốc", "thailand": "Thái Lan", "russia": "Nga",
    "france": "Pháp", "maldives": "Maldives", "vietnam": "Việt Nam", "europe": "Châu Âu",
    "how much": "bao nhiêu", "how many": "bao nhiêu", "how long": "bao lâu", "how to": "cách", "how can i book": "cách đặt", "how do i book": "cách đặt",
    "do you have any": "có", "do you have a": "có", "do you have": "có", "are there any": "có", "is there a": "có", "i want to book": "tôi muốn đặt",
    "i would like to book": "tôi muốn đặt", "book this tour": "đặt tour này", "book a tour": "đặt tour",
    "book tour": "đặt tour", "book the tour": "đặt tour", "book": "đặt", "reserve a tour": "đặt tour", "continue booking": "đặt tiếp",
    "cancel booking": "huỷ đặt tour", "cancel tour": "huỷ tour", "change departure date": "đổi ngày khởi hành",
    "change date": "đổi ngày", "change number of people": "đổi số người", "change the number of people": "đổi số người", "not agree": "không đồng ý",
    "i agree": "đồng ý", "i confirm": "đồng ý", "yes": "đồng ý", "no": "không", "confirm": "đồng ý",
    "show me": "cho xem", "i want to see": "xem", "any tours": "có tour", "show more tours": "còn tour nào không", "more tours": "còn tour nào không", "i want a tour": "tôi muốn đi tour", "find me": "tìm", "recommend": "gợi ý", "suggest": "gợi ý",
    "tour to": "tour đi", "tours to": "tour đi", "this tour": "tour này", "other tours": "tour khác",
    "tours": "tour", "trip": "tour", "departure date": "ngày khởi hành", "departure": "khởi hành",
    "domestic": "trong nước", "international": "nước ngoài", "beach": "biển", "holiday": "dịp lễ",
    "new year": "Tết Dương lịch", "lunar new year": "Tết Âm lịch", "christmas": "Noel",
    "adults": "người lớn", "adult": "người lớn", "children": "trẻ em", "child": "trẻ em",
    "kids": "trẻ em", "kid": "trẻ em", "infants": "em bé", "infant": "em bé", "babies": "em bé", "baby": "em bé",
    "people": "người", "persons": "người", "guests": "khách", "person": "người",
    "days": "ngày", "day": "ngày", "nights": "đêm", "night": "đêm", "million": "triệu", "under": "dưới",
    "budget": "ngân sách", "price": "giá", "cost": "giá", "cheaper": "rẻ hơn", "cheapest": "rẻ nhất",
    "hotline": "hotline", "staff": "nhân viên", "agent": "nhân viên", "talk to": "gặp", "speak to": "gặp",
    "cancellation policy": "chính sách huỷ tour", "cancellation fee": "phí huỷ tour", "cancellation": "huỷ tour",
    "deposit": "đặt cọc", "refund": "hoàn tiền", "payment": "thanh toán", "included": "bao gồm",
    "flights": "vé máy bay", "flight": "vé máy bay", "hotel": "khách sạn", "available": "còn chỗ",
    "january": "tháng 1", "february": "tháng 2", "march": "tháng 3", "april": "tháng 4", "in may": "tháng 5",
    "june": "tháng 6", "july": "tháng 7", "august": "tháng 8", "september": "tháng 9", "october": "tháng 10",
    "november": "tháng 11", "december": "tháng 12", "please": "", "hello": "xin chào", "thank you": "cảm ơn", "thanks": "cảm ơn",
}
_MAU = re.compile(r"\b(?:" + "|".join(map(re.escape, sorted(_CUM_TU, key=len, reverse=True))) + r")\b", re.IGNORECASE)


_THANG_EN = {ten: i for i, ten in enumerate(("january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"), 1)}
_THANG_EN.update({ten[:3]: i for ten, i in list(_THANG_EN.items())})
_TEN_THANG = "|".join(sorted(_THANG_EN, key=len, reverse=True))
_NGAY_TRUOC_THANG = re.compile(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+({_TEN_THANG})\b", re.IGNORECASE)
_THANG_TRUOC_NGAY = re.compile(rf"\b({_TEN_THANG})\s+(\d{{1,2}})(?:st|nd|rd|th)?\b", re.IGNORECASE)


_DIEM_DEN_EN = {"Triều Tiên": "North Korea", "Hàn Quốc": "South Korea", "Trung Quốc": "China", "Đài Loan": "Taiwan",
                "Nhật Bản": "Japan", "Thái Lan": "Thailand", "Nga": "Russia", "Liên bang Nga": "Russia", "Pháp": "France",
                "Đức": "Germany", "Ý": "Italy", "Tây Ban Nha": "Spain", "Anh": "United Kingdom", "Hoa Kỳ": "United States",
                "Úc": "Australia", "Ai Cập": "Egypt", "Nam Phi": "South Africa", "Campuchia": "Cambodia", "Châu Âu": "Europe"}


def ten_diem_den_en(noi: str) -> str:
    return _DIEM_DEN_EN.get(noi.strip(), noi.strip())


def chuan_hoa_cau_hoi(text: str) -> str:
    text = re.sub(r"(?<=\d)-(?=(?:days?|nights?)\b)", " ", text, flags=re.IGNORECASE)
    text = _NGAY_TRUOC_THANG.sub(lambda m: f"ngày {m[1]} tháng {_THANG_EN[m[2].lower()]}", text)
    text = _THANG_TRUOC_NGAY.sub(lambda m: f"ngày {m[2]} tháng {_THANG_EN[m[1].lower()]}", text)
    return _MAU.sub(lambda m: _CUM_TU[m.group().lower()], text).strip()


def lich_su_rag(lich_su: list[dict]) -> list[dict]:
    return [{**m, "content": chuan_hoa_cau_hoi(m["content"])} if m.get("role") == "user" and nhan_dien(m["content"]) == "en" else m for m in lich_su]
