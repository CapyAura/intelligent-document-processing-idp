"""Sinh biểu mẫu mô phỏng cho Textract.

Chạy: python samples/make_samples.py
Xuất ra 30 file trong samples/ và bảng đáp án ground-truth.csv.

Thêm biểu mẫu mới: thêm một dict vào DATA. Mỗi dict có "file", "format",
"scan" (True để lưu JPEG cho giống bản scan) và "pages" (danh sách trang).
Mỗi trang là danh sách block: ("h1", text), ("h2", text), ("p", text),
("kv", nhãn, giá trị), ("gap", px), ("sig", chức danh).

27 file còn lại do build_docs() sinh từ DATA mẫu ở dưới, seed cố định nên
chạy lại cho ra đúng bộ file và CSV cũ.

Chỉ dùng dữ liệu tự bịa. Không đưa giấy tờ thật vào đây.
"""

import csv
import random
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


HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ", "Ngô", "Phan", "Trịnh"]
DEM_NAM = ["Văn", "Quốc", "Minh", "Hữu", "Đức", "Tuấn", "Thành", "Bảo", "Công"]
DEM_NU = ["Thị", "Ngọc", "Thu", "Kim", "Mai", "Thanh", "Hồng", "Diệu"]
TEN_NAM = ["An", "Bình", "Cường", "Dũng", "Hải", "Hưng", "Khánh", "Long", "Nam",
           "Phúc", "Sơn", "Tâm", "Trung", "Vinh", "Toàn"]
TEN_NU = ["Anh", "Chi", "Dung", "Hà", "Hằng", "Lan", "Linh", "Mai", "Nga", "Ngân",
          "Thảo", "Trang", "Yến", "Hương"]
DUONG = ["Nguyễn Thị Minh Khai", "Lê Văn Việt", "Cách Mạng Tháng Tám", "Điện Biên Phủ",
         "Hai Bà Trưng", "Võ Văn Tần", "Nguyễn Trãi", "Lý Thường Kiệt", "Trần Hưng Đạo",
         "Phan Xích Long", "Nguyễn Văn Cừ", "Bạch Đằng"]
QUAN = ["Quận 1", "Quận 3", "Quận 5", "Quận 10", "Quận Bình Thạnh", "Quận Phú Nhuận",
        "Quận Tân Bình", "TP. Thủ Đức"]
CONG_TY = ["THƯƠNG MẠI MINH PHÁT", "GIẢI PHÁP SỐ TÍN THÀNH", "XÂY DỰNG HÒA BÌNH",
           "VẬN TẢI ĐÔNG DƯƠNG", "CƠ KHÍ NAM VIỆT", "THỰC PHẨM AN KHANG",
           "TƯ VẤN LUẬT HÙNG VƯƠNG", "DU LỊCH BIỂN XANH", "CÔNG NGHỆ ĐẠI VIỆT",
           "IN ẤN SÀI GÒN"]
HO_KINH_DOANH = ["CÀ PHÊ BÌNH MINH", "TẠP HÓA PHƯƠNG NAM", "NHÀ THUỐC AN TÂM",
                 "QUÁN ĂN CÔ BA", "TIỆM VÀNG KIM LONG", "CỬA HÀNG VẢI THỦY TIÊN"]
DON_VI = ["Phòng Tổ chức - Hành chính", "Phòng Kế toán", "Phòng Kinh doanh",
          "Khoa Công nghệ Thông tin", "Trung tâm Đào tạo thường xuyên", "Phòng Kỹ thuật"]
KHOA = ["Công nghệ Thông tin", "Cơ khí Chế tạo máy", "Điện - Điện tử",
        "Kinh tế", "Ngoại ngữ", "Xây dựng"]


def ngay(rng, y1=2026, y2=2026):
    return f"{rng.randrange(1, 29):02d}/{rng.randrange(1, 13):02d}/{rng.randrange(y1, y2 + 1)}"


def tien(rng, lo, hi):
    return f"{rng.randrange(lo // 100000, hi // 100000) * 100000:,}".replace(",", ".") + " đồng"


def nguoi(rng):
    nu = rng.random() < 0.5
    ten = (f"{rng.choice(HO)} {rng.choice(DEM_NU if nu else DEM_NAM)} "
           f"{rng.choice(TEN_NU if nu else TEN_NAM)}")
    return {
        "ten": ten,
        "sinh": ngay(rng, 1975, 2005),
        "cccd": "079" + "".join(str(rng.randrange(10)) for _ in range(9)),
        "dc": f"{rng.randrange(1, 400)} {rng.choice(DUONG)}, {rng.choice(QUAN)}, TP. Hồ Chí Minh",
        "sdt": f"09{rng.randrange(10, 100)} {rng.randrange(100, 1000)} {rng.randrange(100, 1000)}",
    }


def cong_ty(rng, ho_kinh_doanh=False):
    if ho_kinh_doanh:
        ten = "HỘ KINH DOANH " + rng.choice(HO_KINH_DOANH)
        mst = f"{rng.randrange(1000000000, 9999999999)}-001"
    else:
        ten = rng.choice(["CÔNG TY TNHH ", "CÔNG TY CỔ PHẦN "]) + rng.choice(CONG_TY)
        mst = str(rng.randrange(1000000000, 9999999999))
    return {
        "ten": ten,
        "mst": mst,
        "dc": f"{rng.randrange(1, 400)} {rng.choice(DUONG)}, {rng.choice(QUAN)}, TP. Hồ Chí Minh",
        "dai_dien": nguoi(rng)["ten"],
    }


def khoi_cong_ty(title, r):
    return [("h2", title),
            ("kv", "Tên công ty:", r["ten"]),
            ("kv", "Mã số thuế:", r["mst"]),
            ("kv", "Địa chỉ:", r["dc"]),
            ("kv", "Người đại diện:", r["dai_dien"])]


def hd_dich_vu(rng):
    a, b = cong_ty(rng), cong_ty(rng)
    page = [
        ("h1", f"HỢP ĐỒNG CUNG CẤP DỊCH VỤ SỐ {rng.randrange(10, 99)}/2026/HĐ"),
        ("p", f"Hôm nay, ngày {ngay(rng)}, tại Thành phố Hồ Chí Minh, hai bên gồm:"),
        *khoi_cong_ty("BÊN A (BÊN THUÊ DỊCH VỤ)", a),
        *khoi_cong_ty("BÊN B (BÊN CUNG CẤP DỊCH VỤ)", b),
        ("h2", "ĐIỀU 1. NỘI DUNG DỊCH VỤ"),
        ("p", "Bên B cung cấp cho Bên A dịch vụ "
              f"{rng.choice(['số hoá hồ sơ', 'in ấn tài liệu', 'vệ sinh văn phòng', 'bảo trì máy tính', 'vận chuyển hàng hoá'])}, "
              f"khối lượng ước tính {rng.randrange(2, 40)}.000 đơn vị mỗi tháng."),
        ("h2", "ĐIỀU 2. GIÁ TRỊ HỢP ĐỒNG VÀ PHƯƠNG THỨC THANH TOÁN"),
        ("kv", "Tổng giá trị hợp đồng:", tien(rng, 50_000_000, 600_000_000)),
        ("kv", "Thời hạn hợp đồng:", f"{rng.choice([6, 12, 18, 24])} tháng, từ ngày {ngay(rng)}"),
        ("kv", "Ngày thanh toán:", f"Ngày {rng.randrange(1, 29)} hàng tháng"),
        ("h2", "ĐIỀU 3. CAM KẾT CỦA HAI BÊN"),
        ("p", "Hai bên cam kết thực hiện đúng các điều khoản đã thoả thuận. "
              "Mọi tranh chấp được giải quyết trước hết bằng thương lượng."),
        ("gap", 40),
        ("sig", "ĐẠI DIỆN BÊN A"),
        ("sig", "ĐẠI DIỆN BÊN B"),
    ]
    return "hop-dong-dich-vu", [page], False


def hd_lao_dong(rng):
    cty, nv = cong_ty(rng), nguoi(rng)
    p1 = [
        ("h1", "HỢP ĐỒNG LAO ĐỘNG"),
        ("kv", "Số hợp đồng:", f"LĐ-{rng.randrange(100, 999)}/2026"),
        ("kv", "Ngày ký:", ngay(rng)),
        *khoi_cong_ty("BÊN SỬ DỤNG LAO ĐỘNG", cty),
        ("h2", "NGƯỜI LAO ĐỘNG"),
        ("kv", "Họ và tên:", nv["ten"]),
        ("kv", "Ngày sinh:", nv["sinh"]),
        ("kv", "Số CCCD:", nv["cccd"]),
        ("kv", "Địa chỉ thường trú:", nv["dc"]),
        ("kv", "Điện thoại:", nv["sdt"]),
    ]
    p2 = [
        ("h2", "ĐIỀU 1. CÔNG VIỆC VÀ ĐỊA ĐIỂM LÀM VIỆC"),
        ("kv", "Chức danh:", rng.choice(["Nhân viên kế toán", "Nhân viên kinh doanh",
                                         "Kỹ thuật viên", "Thủ kho", "Lái xe",
                                         "Nhân viên hành chính"])),
        ("kv", "Địa điểm làm việc:", cty["dc"]),
        ("h2", "ĐIỀU 2. THỜI HẠN VÀ MỨC LƯƠNG"),
        ("kv", "Loại hợp đồng:", rng.choice(["Xác định thời hạn 12 tháng",
                                             "Xác định thời hạn 24 tháng",
                                             "Không xác định thời hạn"])),
        ("kv", "Ngày bắt đầu làm việc:", ngay(rng)),
        ("kv", "Mức lương mỗi tháng:", tien(rng, 8_000_000, 40_000_000)),
        ("kv", "Ngày trả lương:", f"Ngày {rng.randrange(1, 11)} hàng tháng"),
        ("kv", "Thời gian thử việc:", f"{rng.choice([30, 60])} ngày"),
        ("h2", "ĐIỀU 3. NGHĨA VỤ CỦA NGƯỜI LAO ĐỘNG"),
        ("p", "Hoàn thành công việc theo đúng chức danh, chấp hành nội quy lao động "
              "và các quy định an toàn của bên sử dụng lao động."),
        ("gap", 50),
        ("sig", "BÊN SỬ DỤNG LAO ĐỘNG"),
        ("sig", "NGƯỜI LAO ĐỘNG"),
    ]
    return "hop-dong-lao-dong", [p1, p2], False


def hd_thue_mat_bang(rng):
    cho_thue, thue = nguoi(rng), cong_ty(rng, ho_kinh_doanh=True)
    p1 = [
        ("h1", "HỢP ĐỒNG THUÊ MẶT BẰNG KINH DOANH"),
        ("kv", "Số hợp đồng:", f"MB-2026-{rng.randrange(100, 999):04d}"),
        ("kv", "Ngày ký:", ngay(rng)),
        ("h2", "BÊN CHO THUÊ"),
        ("kv", "Họ và tên:", cho_thue["ten"]),
        ("kv", "Số CCCD:", cho_thue["cccd"]),
        ("kv", "Địa chỉ:", cho_thue["dc"]),
        ("h2", "BÊN THUÊ"),
        ("kv", "Tên hộ kinh doanh:", thue["ten"]),
        ("kv", "Mã số thuế:", thue["mst"]),
        ("kv", "Người đại diện:", thue["dai_dien"]),
        ("kv", "Địa chỉ:", thue["dc"]),
        ("h2", "ĐIỀU 1. TÀI SẢN THUÊ"),
        ("p", "Bên cho thuê đồng ý cho bên thuê sử dụng mặt bằng tại địa chỉ trên, "
              f"diện tích {rng.randrange(20, 120)} mét vuông, thời gian thuê "
              f"{rng.choice([12, 24, 36])} tháng."),
    ]
    p2 = [
        ("h2", "ĐIỀU 2. GIÁ THUÊ VÀ ĐẶT CỌC"),
        ("kv", "Tiền thuê mỗi tháng:", tien(rng, 8_000_000, 60_000_000)),
        ("kv", "Tiền đặt cọc:", tien(rng, 20_000_000, 150_000_000)),
        ("kv", "Ngày trả tiền thuê:", f"Ngày {rng.randrange(1, 11)} hàng tháng"),
        ("h2", "ĐIỀU 3. THỜI HẠN HỢP ĐỒNG"),
        ("kv", "Bắt đầu:", ngay(rng)),
        ("kv", "Kết thúc:", ngay(rng, 2027, 2029)),
        ("p", "Trước khi hết hạn 60 ngày, hai bên thương lượng việc gia hạn hợp đồng."),
        ("gap", 60),
        ("sig", "BÊN CHO THUÊ"),
        ("sig", "BÊN THUÊ"),
    ]
    return "hop-dong-thue-mat-bang", [p1, p2], False


def hd_mua_ban(rng):
    ban, mua = cong_ty(rng), cong_ty(rng)
    p1 = [
        ("h1", "HỢP ĐỒNG MUA BÁN HÀNG HOÁ"),
        ("kv", "Số hợp đồng:", f"MBHH-{rng.randrange(10, 99)}/2026"),
        ("kv", "Ngày ký:", ngay(rng)),
        *khoi_cong_ty("BÊN BÁN", ban),
        *khoi_cong_ty("BÊN MUA", mua),
        ("h2", "ĐIỀU 1. HÀNG HOÁ"),
        ("p", f"Bên bán giao cho bên mua {rng.randrange(100, 5000)} đơn vị hàng hoá theo "
              "danh mục đính kèm hợp đồng này."),
    ]
    p2 = [
        ("h2", "ĐIỀU 2. GIÁ TRỊ VÀ THANH TOÁN"),
        ("kv", "Tổng giá trị hàng hoá:", tien(rng, 30_000_000, 900_000_000)),
        ("kv", "Ngày giao hàng:", ngay(rng)),
        ("kv", "Địa điểm giao hàng:", mua["dc"]),
        ("kv", "Phương thức thanh toán:", rng.choice(["Chuyển khoản trong 30 ngày",
                                                      "Tiền mặt khi nhận hàng",
                                                      "Chuyển khoản trước 50%"])),
        ("h2", "ĐIỀU 3. TRÁCH NHIỆM HAI BÊN"),
        ("p", "Bên bán chịu trách nhiệm về chất lượng hàng hoá. Bên mua thanh toán "
              "đúng hạn đã thoả thuận. Hàng lỗi được đổi trong 7 ngày kể từ khi nhận."),
        ("gap", 50),
        ("sig", "BÊN BÁN"),
        ("sig", "BÊN MUA"),
    ]
    return "hop-dong-mua-ban", [p1, p2], False


def don_nghi_phep(rng):
    p = nguoi(rng)
    page = [
        ("h1", "ĐƠN XIN NGHỈ PHÉP"),
        ("p", "Kính gửi: Ban Giám đốc và Phòng Tổ chức - Hành chính"),
        ("kv", "Họ và tên:", p["ten"]),
        ("kv", "Ngày sinh:", p["sinh"]),
        ("kv", "Đơn vị công tác:", rng.choice(DON_VI)),
        ("kv", "Chức vụ:", rng.choice(["Nhân viên", "Chuyên viên", "Tổ trưởng", "Kế toán viên"])),
        ("kv", "Số điện thoại:", p["sdt"]),
        ("h2", "NỘI DUNG ĐỀ NGHỊ"),
        ("kv", "Nghỉ từ ngày:", ngay(rng)),
        ("kv", "Số ngày nghỉ:", f"{rng.randrange(1, 8)} ngày"),
        ("kv", "Lý do:", rng.choice(["Việc gia đình", "Khám bệnh theo hẹn",
                                     "Nghỉ phép năm", "Về quê giải quyết giấy tờ"])),
        ("p", "Tôi xin cam đoan đã bàn giao công việc cho người phụ trách thay thế "
              "trong thời gian nghỉ."),
        ("gap", 40),
        ("kv", "Ngày làm đơn:", ngay(rng)),
        ("sig", "Người làm đơn"),
    ]
    return "don-nghi-phep", [page], rng.random() < 0.4


def don_cap_lai_the(rng):
    p = nguoi(rng)
    page = [
        ("h1", "ĐƠN ĐỀ NGHỊ CẤP LẠI THẺ CÁN BỘ"),
        ("p", "Kính gửi: Phòng Tổ chức - Hành chính"),
        ("kv", "Họ và tên:", p["ten"]),
        ("kv", "Ngày sinh:", p["sinh"]),
        ("kv", "Số CCCD:", p["cccd"]),
        ("kv", "Đơn vị công tác:", rng.choice(DON_VI)),
        ("kv", "Chức vụ:", rng.choice(["Giảng viên", "Nhân viên", "Chuyên viên"])),
        ("kv", "Số điện thoại:", p["sdt"]),
        ("h2", "LÝ DO ĐỀ NGHỊ"),
        ("p", f"Tôi làm mất thẻ cán bộ vào ngày {ngay(rng)}. Nay tôi làm đơn này "
              "đề nghị Nhà trường cấp lại thẻ."),
        ("h2", "HỒ SƠ KÈM THEO"),
        ("p", "1. Đơn trình báo mất thẻ có xác nhận của đơn vị."),
        ("p", "2. Ảnh thẻ 3x4 còn thời hạn sử dụng."),
        ("gap", 50),
        ("kv", "Ngày đề nghị:", ngay(rng)),
        ("sig", "Người làm đơn"),
    ]
    return "don-cap-lai-the", [page], rng.random() < 0.5


def don_xac_nhan_sinh_vien(rng):
    p = nguoi(rng)
    page = [
        ("h1", "GIẤY XÁC NHẬN SINH VIÊN"),
        ("kv", "Họ và tên:", p["ten"]),
        ("kv", "Ngày sinh:", p["sinh"]),
        ("kv", "Mã số sinh viên:", f"24{rng.randrange(100000, 999999)}"),
        ("kv", "Lớp:", f"{rng.choice(['CLCO', 'CTKM', 'CKOT', 'DTVT'])}{rng.randrange(1, 5)}"),
        ("kv", "Khoa:", rng.choice(KHOA)),
        ("kv", "Khoá học:", f"20{rng.randrange(16, 24)}-20{rng.randrange(24, 28)}"),
        ("h2", "NỘI DUNG XÁC NHẬN"),
        ("p", "Nhà trường xác nhận sinh viên có tên trên đang theo học hệ đại học "
              f"chính quy trong học kỳ {rng.choice(['1', '2'])} năm học 2026-2027."),
        ("p", "Giấy xác nhận này được cấp để sinh viên làm thủ tục tạm hoãn nghĩa vụ "
              "quân sự và vay vốn học tập."),
        ("gap", 60),
        ("kv", "Ngày cấp:", ngay(rng)),
        ("sig", "Trưởng phòng Đào tạo"),
    ]
    return "don-xac-nhan-sinh-vien", [page], rng.random() < 0.3


def don_thanh_toan(rng):
    p = nguoi(rng)
    p1 = [
        ("h1", "GIẤY ĐỀ NGHỊ THANH TOÁN"),
        ("kv", "Số phiếu:", f"TT-2026-{rng.randrange(100, 999)}"),
        ("kv", "Ngày lập:", ngay(rng)),
        ("h2", "NGƯỜI ĐỀ NGHỊ"),
        ("kv", "Họ và tên:", p["ten"]),
        ("kv", "Đơn vị công tác:", rng.choice(DON_VI)),
        ("kv", "Số tài khoản:", f"{rng.randrange(1000000000, 9999999999)}"),
        ("h2", "NỘI DUNG THANH TOÁN"),
        ("kv", "Nội dung:", rng.choice(["Công tác phí tháng 11",
                                        "Mua văn phòng phẩm",
                                        "Chi phí tiếp khách",
                                        "Thanh toán tiền điện văn phòng"])),
        ("kv", "Số tiền:", tien(rng, 500_000, 50_000_000)),
        ("kv", "Hình thức thanh toán:", rng.choice(["Chuyển khoản", "Tiền mặt"])),
        ("p", "Kèm theo chứng từ gốc đã được ký duyệt."),
        ("gap", 50),
        ("sig", "Người đề nghị"),
        ("sig", "Kế toán trưởng"),
    ]
    return "don-thanh-toan", [p1], rng.random() < 0.3


def don_chuyen_cong_tac(rng):
    p = nguoi(rng)
    page = [
        ("h1", "ĐƠN XIN CHUYỂN CÔNG TÁC"),
        ("p", "Kính gửi: Ban Giám đốc Công ty"),
        ("kv", "Họ và tên:", p["ten"]),
        ("kv", "Ngày sinh:", p["sinh"]),
        ("kv", "Số CCCD:", p["cccd"]),
        ("kv", "Đơn vị hiện tại:", rng.choice(DON_VI)),
        ("kv", "Chức vụ hiện tại:", rng.choice(["Nhân viên", "Chuyên viên", "Tổ trưởng"])),
        ("kv", "Đơn vị đề nghị chuyển đến:", rng.choice(DON_VI)),
        ("kv", "Ngày bắt đầu:", ngay(rng)),
        ("h2", "LÝ DO"),
        ("p", rng.choice(["Nguyện vọng cá nhân phù hợp với chuyên môn được đào tạo.",
                          "Hoàn cảnh gia đình cần làm việc gần nơi cư trú.",
                          "Muốn thử sức ở vị trí công việc mới."])),
        ("p", "Tôi cam kết bàn giao đầy đủ công việc và hồ sơ trước ngày chuyển."),
        ("gap", 50),
        ("kv", "Ngày làm đơn:", ngay(rng)),
        ("sig", "Người làm đơn"),
    ]
    return "don-chuyen-cong-tac", [page], rng.random() < 0.4


# (tiền tố tên file, hàm sinh, số bắt đầu). thue-mat-bang bắt đầu từ 2 vì
# hop-dong-thue-mat-bang-01.pdf viết tay trong DATA ở trên.
TEMPLATES = [
    ("hop-dong-dich-vu", hd_dich_vu, 1),
    ("hop-dong-lao-dong", hd_lao_dong, 1),
    ("hop-dong-thue-mat-bang", hd_thue_mat_bang, 2),
    ("hop-dong-mua-ban", hd_mua_ban, 1),
    ("don-nghi-phep", don_nghi_phep, 1),
    ("don-cap-lai-the", don_cap_lai_the, 1),
    ("don-xac-nhan-sinh-vien", don_xac_nhan_sinh_vien, 1),
    ("don-thanh-toan", don_thanh_toan, 1),
    ("don-chuyen-cong-tac", don_chuyen_cong_tac, 1),
]


def build_docs():
    """Sinh 27 biểu mẫu còn lại, mỗi mẫu 3 bản. Seed cố định để chạy lại ra y hệt."""
    rng = random.Random(20261211)
    docs = []
    for prefix, maker, start in TEMPLATES:
        for n in range(start, start + 3):
            name, pages, scan = maker(rng)
            ext = "jpg" if scan else "pdf"
            docs.append({"file": f"{name}-{n:02d}.{ext}", "pages": pages, "scan": scan})
    return docs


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
    for doc in DATA + build_docs():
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
