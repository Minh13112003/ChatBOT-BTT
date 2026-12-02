"""Báo cáo vận hành chatbot từ bảng chat_trace: nhánh trả lời, độ trễ, token, tỉ lệ AI lỗi, đánh giá của khách,
và danh sách câu cần rà (khách bấm 👎 hoặc AI nêu giá không có nguồn).

    python bao_cao_chat.py                 # 7 ngày gần nhất
    python bao_cao_chat.py --ngay 30
    python bao_cao_chat.py --xuat can_ra.json   # xuất câu cần rà, dạng giống tests/ragas_cases.json để bổ sung bộ test

Câu xuất ra chỉ có "question" + thông tin vết; phần "expect" phải người rà điền tay rồi mới đưa vào bộ test."""
import argparse
import json
import sqlite3
import sys

from config import DATABASE_PATH


def _phan_vi(so: list[int], p: float) -> int:
    if not so:
        return 0
    so = sorted(so)
    return so[min(len(so) - 1, int(len(so) * p))]


def bao_cao(conn: sqlite3.Connection, so_ngay: int) -> tuple[str, list[dict]]:
    moc = f"-{int(so_ngay)} days"
    dong = conn.execute(
        "SELECT id, created_at, kenh, nhanh, cau_hoi, ma_tour, model, token_vao, token_ra, ms, canh_bao, danh_gia, ghi_chu "
        "FROM chat_trace WHERE created_at >= datetime('now', ?) ORDER BY created_at", (moc,),
    ).fetchall()
    cot = ["id", "created_at", "kenh", "nhanh", "cau_hoi", "ma_tour", "model", "token_vao", "token_ra", "ms", "canh_bao", "danh_gia", "ghi_chu"]
    luot = [dict(zip(cot, d)) for d in dong]
    ra = [f"BÁO CÁO CHATBOT {so_ngay} NGÀY GẦN NHẤT: {len(luot)} lượt"]
    if not luot:
        return "\n".join(ra), []

    ra.append("\nTheo nhánh trả lời (số lượt | trung bình ms | p95 ms):")
    theo_nhanh: dict[str, list[int]] = {}
    for l in luot:
        theo_nhanh.setdefault(l["nhanh"], []).append(l["ms"] or 0)
    for nhanh, ms in sorted(theo_nhanh.items(), key=lambda x: -len(x[1])):
        ra.append(f"  {nhanh:<28} {len(ms):>5} | {sum(ms) // len(ms):>6} | {_phan_vi(ms, 0.95):>6}")

    so_ai = sum(len(v) for k, v in theo_nhanh.items() if k in ("ai", "ai_loi"))
    if so_ai:
        ra.append(f"\nAI lỗi / quá tải (khách nhận câu dự phòng): {len(theo_nhanh.get('ai_loi', []))}/{so_ai} "
                  f"({100 * len(theo_nhanh.get('ai_loi', [])) / so_ai:.1f}%)")
    vao = sum(l["token_vao"] or 0 for l in luot)
    ra_tk = sum(l["token_ra"] or 0 for l in luot)
    ra.append(f"Token: vào {vao:,} | ra {ra_tk:,}")

    tot = sum(1 for l in luot if l["danh_gia"] == 1)
    chua = [l for l in luot if l["danh_gia"] == -1]
    ra.append(f"Đánh giá của khách: 👍 {tot} | 👎 {len(chua)}")
    gia = [l for l in luot if (l["canh_bao"] or "").startswith("gia_khong_nguon")]
    ra.append(f"Câu AI nêu giá không có nguồn (đã bị bỏ): {len(gia)}")

    can_ra = chua + [l for l in gia if l not in chua]
    if can_ra:
        ra.append("\nCÂU CẦN RÀ:")
        for l in can_ra:
            ly_do = "👎" if l["danh_gia"] == -1 else ""
            if l["canh_bao"]:
                ly_do += (" " if ly_do else "") + l["canh_bao"]
            ra.append(f"- [{l['created_at']}] {l['kenh']} {l['nhanh']} ({ly_do}): {l['cau_hoi']}")
            if l["ma_tour"] and l["ma_tour"] != "[]":
                ra.append(f"    tour đã hiện: {l['ma_tour']}")
            if l["ghi_chu"]:
                ra.append(f"    khách ghi chú: {l['ghi_chu']}")
    xuat = [{"id": f"trace_{l['id'][:12]}", "question": l["cau_hoi"], "expect": {},
             "trace": {k: l[k] for k in ("created_at", "kenh", "nhanh", "ma_tour", "canh_bao", "danh_gia", "ghi_chu")}} for l in can_ra]
    return "\n".join(ra), xuat


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ngay", type=int, default=7)
    ap.add_argument("--xuat", help="file JSON để xuất câu cần rà")
    tham_so = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    conn = sqlite3.connect(f"file:{DATABASE_PATH}?mode=ro", uri=True)  # chỉ đọc, không bao giờ sửa database thật
    try:
        if not conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'chat_trace'").fetchone():
            print("Chưa có bảng chat_trace: khởi động lại server bản mới để tạo bảng rồi chạy lại.")
            return
        van_ban, xuat = bao_cao(conn, tham_so.ngay)
    finally:
        conn.close()
    print(van_ban)
    if tham_so.xuat:
        with open(tham_so.xuat, "w", encoding="utf-8") as f:
            json.dump(xuat, f, ensure_ascii=False, indent=2)
        print(f"\nĐã xuất {len(xuat)} câu cần rà vào {tham_so.xuat}")


if __name__ == "__main__":
    main()
