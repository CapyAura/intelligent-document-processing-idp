"""Sinh biểu mẫu mô phỏng cho Textract.

Chạy: python samples/make_samples.py
Xuất ra 3 file trong samples/ và bảng đáp án ground-truth.csv.

Thêm biểu mẫu mới: thêm một dict vào DATA. Mỗi dict có "file", "format",
"scan" (True để lưu JPEG cho giống bản scan) và "pages" (danh sách trang).
Mỗi trang là danh sách block: ("h1", text), ("h2", text), ("p", text),
("kv", nhãn, giá trị), ("gap", px), ("sig", chức danh).

Chỉ dùng dữ liệu tự bịa. Không đưa giấy tờ thật vào đây.
"""

import csv
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DPI = 150
W, H = 1240, 1754  # A4 tại 150 dpi
MARGIN = 110
INK = (25, 25, 25)
PAPER = (252, 251, 248)
FONT_DIR = Path("C:/Windows/Fonts")
HERE = Path(__file__).parent

DATA = [
    {
        "file": "hop-dong-01.pdf",
        "pages": [
            [
                ("h1", "HỢP ĐỒNG CUNG CẤP DỊCH VỤ SỐ 01/2026/HĐ"),
                ("p", "Hôm nay, ngày 05 tháng 12 năm 2026, tại Thành phố Hồ Chí Minh, "
                      "hai bên gồm:"),
                ("h2", "BÊN A (BÊN THUÊ DỊCH VỤ)"),
                ("kv", "Tên công ty:", "CÔNG TY TNHH THƯƠNG MẠI MINH PHÁT"),
                ("kv", "Mã số thuế:", "0312456789"),
                ("kv", "Địa chỉ:", "128 Nguyễn Thị Minh Khai, Quận 3, TP. Hồ Chí Minh"),
                ("kv", "Người đại diện:", "Trần Quốc Hưng"),
                ("h2", "BÊN B (BÊN CUNG CẤP DỊCH VỤ)"),
                ("kv", "Tên công ty:", "CÔNG TY CỔ PHẦN GIẢI PHÁP SỐ TÍN THÀNH"),
                ("kv", "Mã số thuế:", "0309876543"),
                ("kv", "Địa chỉ:", "45 Lê Văn Việt, TP. Thủ Đức, TP. Hồ Chí Minh"),
                ("kv", "Người đại diện:", "Lê Thị Mai Hương"),
                ("h2", "ĐIỀU 1. NỘI DUNG DỊCH VỤ"),
                ("p", "Bên B cung cấp cho Bên A dịch vụ số hoá và lưu trữ hồ sơ giấy tờ, "
                      "số lượng ước tính 12.000 trang mỗi tháng."),
                ("h2", "ĐIỀU 2. GIÁ TRỊ HỢP ĐỒNG VÀ PHƯƠNG THỨC THANH TOÁN"),
                ("kv", "Tổng giá trị hợp đồng:", "180.000.000 đồng"),
                ("kv", "Thời hạn hợp đồng:", "12 tháng, từ ngày 05/12/2026"),
                ("kv", "Ngày thanh toán:", "Ngày 25 hàng tháng"),
                ("h2", "ĐIỀU 3. CAM KẾT CỦA HAI BÊN"),
                ("p", "Hai bên cam kết thực hiện đúng các điều khoản đã thoả thuận. "
                      "Mọi tranh chấp được giải quyết trước hết bằng thương lượng."),
                ("gap", 40),
                ("sig", "ĐẠI DIỆN BÊN A"),
                ("sig", "ĐẠI DIỆN BÊN B"),
            ]
        ],
    },
    {
        "file": "don-de-nghi-01.jpg",
        "scan": True,
        "pages": [
            [
                ("h1", "ĐƠN ĐỀ NGHỊ CẤP LẠI THẺ CÁN BỘ"),
                ("p", "Kính gửi: Phòng Tổ chức - Hành chính"),
                ("kv", "Họ và tên:", "Nguyễn Văn An"),
                ("kv", "Ngày sinh:", "12/03/1995"),
                ("kv", "Số CCCD:", "079203001234"),
                ("kv", "Đơn vị công tác:", "Khoa Công nghệ Thông tin"),
                ("kv", "Chức vụ:", "Giảng viên"),
                ("kv", "Số điện thoại:", "0903 456 789"),
                ("h2", "LÝ DO ĐỀ NGHỊ"),
                ("p", "Tôi làm mất thẻ cán bộ vào ngày 02/12/2026 trong lúc di chuyển "
                      "giữa hai cơ sở. Nay tôi làm đơn này đề nghị Nhà trường cấp lại thẻ."),
                ("h2", "HỒ SƠ KÈM THEO"),
                ("p", "1. Đơn trình báo mất thẻ có xác nhận của đơn vị."),
                ("p", "2. Ảnh thẻ 3x4 còn thời hạn sử dụng."),
                ("gap", 50),
                ("kv", "Ngày đề nghị:", "07/12/2026"),
                ("sig", "Người làm đơn"),
            ]
        ],
    },
    {
        "file": "hop-dong-thue-mat-bang-01.pdf",
        "pages": [
            [
                ("h1", "HỢP ĐỒNG THUÊ MẶT BẰNG KINH DOANH"),
                ("kv", "Số hợp đồng:", "MB-2026-0147"),
                ("kv", "Ngày ký:", "20/11/2026"),
                ("h2", "BÊN CHO THUÊ"),
                ("kv", "Họ và tên:", "Phạm Thị Kim Ngân"),
                ("kv", "Số CCCD:", "079188005678"),
                ("kv", "Địa chỉ:", "220 Cách Mạng Tháng Tám, Quận 10, TP. Hồ Chí Minh"),
                ("h2", "BÊN THUÊ"),
                ("kv", "Tên hộ kinh doanh:", "HỘ KINH DOANH CÀ PHÊ BÌNH MINH"),
                ("kv", "Mã số thuế:", "8123456789-001"),
                ("kv", "Người đại diện:", "Đỗ Văn Toàn"),
                ("h2", "ĐIỀU 1. TÀI SẢN THUÊ"),
                ("p", "Bên cho thuê đồng ý cho bên thuê sử dụng mặt bằng tầng trệt tại địa chỉ "
                      "trên, diện tích 45 mét vuông, thời gian thuê 24 tháng."),
            ],
            [
                ("h2", "ĐIỀU 2. GIÁ THUÊ VÀ ĐẶT CỌC"),
                ("kv", "Tiền thuê mỗi tháng:", "22.000.000 đồng"),
                ("kv", "Tiền đặt cọc:", "44.000.000 đồng"),
                ("kv", "Ngày trả tiền thuê:", "Ngày 05 hàng tháng"),
                ("p", "Tiền đặt cọc được trả lại sau khi hết hạn hợp đồng và bên thuê đã "
                      "bàn giao mặt bằng nguyên trạng."),
                ("h2", "ĐIỀU 3. THỜI HẠN HỢP ĐỒNG"),
                ("kv", "Bắt đầu:", "01/12/2026"),
                ("kv", "Kết thúc:", "30/11/2028"),
                ("p", "Trước khi hết hạn 60 ngày, hai bên thương lượng việc gia hạn."),
            ],
            [
                ("h2", "ĐIỀU 4. QUYỀN VÀ NGHĨA VỤ CỦA BÊN THUÊ"),
                ("p", "Bên thuê tự trang bị cơ sở vật chất kinh doanh, không được tự ý sửa "
                      "kết cấu công trình khi chưa có văn bản đồng ý của bên cho thuê."),
                ("h2", "ĐIỀU 5. CHẤM DỨT HỢP ĐỒNG"),
                ("p", "Hợp đồng chấm dứt khi một bên vi phạm nghĩa vụ đã thoả thuận mà không "
                      "khắc phục trong 15 ngày kể từ khi nhận thông báo bằng văn bản."),
                ("gap", 60),
                ("sig", "BÊN CHO THUÊ"),
                ("sig", "BÊN THUÊ"),
            ],
        ],
    },
]


def font(size: int, bold: bool = False):
    name = "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(str(FONT_DIR / name), size)


def wrap(draw, text: str, f, width: int):
    """Bẻ dòng theo bề rộng thật của font."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=f) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def render_page(blocks) -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    inner = W - MARGIN * 2
    y = MARGIN

    i = 0
    while i < len(blocks):
        block = blocks[i]
        kind = block[0]
        if kind == "h1":
            f = font(34, True)
            for line in wrap(draw, block[1], f, inner):
                draw.text((MARGIN, y), line, font=f, fill=INK)
                y += 46
            y += 18
        elif kind == "h2":
            f = font(24, True)
            y += 8
            draw.text((MARGIN, y), block[1], font=f, fill=INK)
            y += 40
        elif kind == "p":
            f = font(21)
            for line in wrap(draw, block[1], f, inner):
                draw.text((MARGIN, y), line, font=f, fill=INK)
                y += 33
            y += 10
        elif kind == "kv":
            f = font(21)
            label, value = block[1], block[2]
            draw.text((MARGIN, y), label, font=f, fill=INK)
            x = MARGIN + int(draw.textlength(label + " ", font=f))
            for n, line in enumerate(wrap(draw, value, f, W - MARGIN - x)):
                draw.text((x if n == 0 else MARGIN, y), line, font=f, fill=INK)
                y += 33
        elif kind == "gap":
            y += block[1]
        elif kind == "sig":
            # các block sig liền nhau vẽ cùng một hàng, chia đều bề ngang
            run = []
            while i < len(blocks) and blocks[i][0] == "sig":
                run.append(blocks[i][1])
                i += 1
            cell = inner // len(run)
            f, sub_f = font(21, True), font(18)
            sub = "(Ký, ghi rõ họ tên)"
            for n, title in enumerate(run):
                x = MARGIN + n * cell
                draw.text((x + (cell - draw.textlength(title, font=f)) // 2, y),
                          title, font=f, fill=INK)
                draw.text((x + (cell - draw.textlength(sub, font=sub_f)) // 2, y + 34),
                          sub, font=sub_f, fill=(90, 90, 90))
            y += 100
            continue
        else:
            raise ValueError(f"block lạ: {kind}")
        i += 1

    if y > H - MARGIN // 2:
        raise ValueError(f"trang bị tràn ({y} > {H - MARGIN // 2}), giảm nội dung")
    return img


def ground_truth(doc):
    """Lấy cặp nhãn/giá trị trong mọi trang làm đáp án đúng."""
    rows = []
    for page_no, page in enumerate(doc["pages"], start=1):
        for block in page:
            if block[0] == "kv":
                field = block[1].rstrip(":").strip().lower().replace(" ", "_")
                rows.append((doc["file"], page_no, field, block[2]))
    return rows


def main():
    truth = []
    for doc in DATA:
        pages = [render_page(p) for p in doc["pages"]]
        out = HERE / doc["file"]
        if doc.get("scan"):
            pages[0].save(out, "JPEG", quality=88)
        elif len(pages) == 1:
            pages[0].save(out, "PDF", resolution=DPI)
        else:
            pages[0].save(out, "PDF", resolution=DPI,
                          save_all=True, append_images=pages[1:])
        truth += ground_truth(doc)
        print(f"{out.name}: {len(pages)} pages")

    csv_path = HERE / "ground-truth.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["file", "page", "field", "value"])
        writer.writerows(truth)
    print(f"{csv_path.name}: {len(truth)} rows")


if __name__ == "__main__":
    main()
