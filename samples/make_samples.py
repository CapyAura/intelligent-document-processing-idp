"""Generate simulated forms for Textract.

Run: python samples/make_samples.py
Writes 30 files into samples/ and ground-truth.csv.

All form content is English. That keeps the corpus inside the language
groups AWS lists for both AnalyzeDocument Queries (Category 1) and
Forms (Category 2), so the same files can be used for the benchmark.

To add a form, append a dict to DATA. Each dict has "file", "format" and
"pages" (a list of pages). Each page is a list of blocks:
("h1", text), ("h2", text), ("p", text), ("kv", label, value),
("gap", px), ("sig", title).

The other 27 files are produced by build_docs() from the templates below.
The seed is fixed, so running the script again rebuilds the same files
and the same CSV.

Use invented data only. Do not put real personal documents here.
"""

import csv
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DPI = 150
W, H = 1240, 1754  # A4 at 150 dpi
MARGIN = 110
INK = (25, 25, 25)
PAPER = (252, 251, 248)
FONT_DIR = Path("C:/Windows/Fonts")
HERE = Path(__file__).parent

DATA = [
    {
        "file": "service-agreement-01.pdf",
        "pages": [
            [
                ("h1", "SERVICE AGREEMENT NO. 01/2026"),
                ("p", "This agreement is made on December 5, 2026 in Ho Chi Minh City "
                      "by and between:"),
                ("h2", "PARTY A (SERVICE RECIPIENT)"),
                ("kv", "Company name:", "MINH PHAT TRADING COMPANY LIMITED"),
                ("kv", "Tax ID:", "0312456789"),
                ("kv", "Address:", "128 Nguyen Thi Minh Khai Street, District 3, "
                                   "Ho Chi Minh City"),
                ("kv", "Authorized representative:", "Daniel Foster"),
                ("h2", "PARTY B (SERVICE PROVIDER)"),
                ("kv", "Company name:", "TIN THANH DIGITAL SOLUTIONS JOINT STOCK COMPANY"),
                ("kv", "Tax ID:", "0309876543"),
                ("kv", "Address:", "45 Le Van Viet Street, Thu Duc City, Ho Chi Minh City"),
                ("kv", "Authorized representative:", "Michael Chen"),
                ("h2", "ARTICLE 1. SCOPE OF SERVICES"),
                ("p", "Party B shall provide Party A with document digitization and "
                      "archiving services for an estimated volume of 12,000 pages "
                      "per month."),
                ("h2", "ARTICLE 2. CONTRACT VALUE AND PAYMENT TERMS"),
                ("kv", "Total contract value:", "USD 180,000"),
                ("kv", "Contract term:", "12 months from December 5, 2026"),
                ("kv", "Payment date:", "Day 25 of each month"),
                ("h2", "ARTICLE 3. COMMITMENTS OF THE PARTIES"),
                ("p", "Both parties agree to perform all terms set out in this "
                      "agreement. Any dispute shall first be resolved through "
                      "negotiation."),
                ("gap", 40),
                ("sig", "REPRESENTATIVE OF PARTY A"),
                ("sig", "REPRESENTATIVE OF PARTY B"),
            ]
        ],
    },
    {
        "file": "staff-id-replacement-01.jpg",
        "scan": True,
        "pages": [
            [
                ("h1", "APPLICATION FOR STAFF ID CARD REPLACEMENT"),
                ("p", "To: Human Resources Department"),
                ("kv", "Full name:", "Emily Carter"),
                ("kv", "Date of birth:", "03/12/1995"),
                ("kv", "ID number:", "079203001234"),
                ("kv", "Department:", "Faculty of Information Technology"),
                ("kv", "Position:", "Lecturer"),
                ("kv", "Phone number:", "0903 456 789"),
                ("h2", "REASON FOR APPLICATION"),
                ("p", "I lost my staff ID card on December 2, 2026 while traveling "
                      "between campuses. I respectfully request the University to "
                      "issue a replacement card."),
                ("h2", "ATTACHED DOCUMENTS"),
                ("p", "1. Loss report confirmed by the department."),
                ("p", "2. A valid 3x4 cm portrait photo."),
                ("gap", 50),
                ("kv", "Application date:", "12/07/2026"),
                ("sig", "Applicant"),
            ]
        ],
    },
    {
        "file": "lease-agreement-01.pdf",
        "pages": [
            [
                ("h1", "COMMERCIAL PREMISES LEASE AGREEMENT"),
                ("kv", "Contract number:", "MB-2026-0147"),
                ("kv", "Signing date:", "11/20/2026"),
                ("h2", "LESSOR"),
                ("kv", "Full name:", "Sophia Nguyen"),
                ("kv", "ID number:", "079188005678"),
                ("kv", "Address:", "220 Cach Mang Thang Tam Street, District 10, "
                                   "Ho Chi Minh City"),
                ("h2", "LESSEE"),
                ("kv", "Business name:", "BINH MINH COFFEE"),
                ("kv", "Tax ID:", "8123456789-001"),
                ("kv", "Authorized representative:", "David Tran"),
                ("h2", "ARTICLE 1. LEASED PREMISES"),
                ("p", "The lessor agrees to let the lessee use the ground floor at "
                      "the above address, with an area of 45 square meters, for a "
                      "lease term of 24 months."),
            ],
            [
                ("h2", "ARTICLE 2. RENT AND DEPOSIT"),
                ("kv", "Monthly rent:", "USD 2,200"),
                ("kv", "Deposit:", "USD 4,400"),
                ("kv", "Rent payment date:", "Day 5 of each month"),
                ("p", "The deposit shall be refunded after the lease term ends and "
                      "the lessee has returned the premises in their original "
                      "condition."),
                ("h2", "ARTICLE 3. LEASE TERM"),
                ("kv", "Start date:", "12/01/2026"),
                ("kv", "End date:", "11/30/2028"),
                ("p", "At least 60 days before expiration, both parties shall "
                      "negotiate an extension."),
            ],
            [
                ("h2", "ARTICLE 4. RIGHTS AND OBLIGATIONS OF THE LESSEE"),
                ("p", "The lessee shall equip the business premises at its own "
                      "expense and may not alter the structure of the building "
                      "without the lessor's written consent."),
                ("h2", "ARTICLE 5. TERMINATION"),
                ("p", "This agreement terminates if either party breaches its "
                      "obligations and fails to remedy the breach within 15 days "
                      "of receiving written notice."),
                ("gap", 60),
                ("sig", "LESSOR"),
                ("sig", "LESSEE"),
            ],
        ],
    },
]


LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Miller",
              "Davis", "Wilson", "Anderson", "Taylor", "Thomas", "Moore"]
MALE_NAMES = ["James", "Daniel", "Michael", "David", "Robert", "John",
              "William", "Richard", "Joseph", "Thomas", "Christopher", "Andrew"]
FEMALE_NAMES = ["Emily", "Sarah", "Jessica", "Ashley", "Olivia", "Sophia",
                "Emma", "Grace", "Chloe", "Hannah", "Laura", "Rachel"]
STREETS = ["Nguyen Thi Minh Khai", "Le Van Viet", "Cach Mang Thang Tam",
           "Dien Bien Phu", "Hai Ba Trung", "Vo Van Tan", "Nguyen Trai",
           "Ly Thuong Kiet", "Tran Hung Dao", "Phan Xich Long",
           "Nguyen Van Cu", "Bach Dang"]
DISTRICTS = ["District 1", "District 3", "District 5", "District 10",
             "Binh Thanh District", "Phu Nhuan District",
             "Tan Binh District", "Thu Duc City"]
COMPANIES = ["MINH PHAT TRADING", "TIN THANH DIGITAL SOLUTIONS",
             "HOA BINH CONSTRUCTION", "DONG DUONG LOGISTICS",
             "NAM VIET MECHANICAL", "AN KHANG FOODS",
             "HUNG VUONG LEGAL CONSULTING", "BLUE SEA TRAVEL",
             "DAI VIET TECHNOLOGY", "SAIGON PRINTING"]
BUSINESSES = ["BINH MINH COFFEE", "PHUONG NAM GROCERY", "AN TAM PHARMACY",
              "CO BA RESTAURANT", "KIM LONG JEWELRY", "THUY TIEN FABRIC SHOP"]
DEPARTMENTS = ["Human Resources Department", "Accounting Department",
               "Sales Department", "Faculty of Information Technology",
               "Continuing Education Center", "Engineering Department"]
FACULTIES = ["Information Technology", "Mechanical Engineering",
             "Electrical and Electronics Engineering", "Economics",
             "Foreign Languages", "Civil Engineering"]


def date_str(rng, y1=2026, y2=2026):
    return f"{rng.randrange(1, 13):02d}/{rng.randrange(1, 29):02d}/{rng.randrange(y1, y2 + 1)}"


def money(rng, lo, hi):
    return f"USD {rng.randrange(lo // 1000, hi // 1000) * 1000:,}"


def person(rng):
    female = rng.random() < 0.5
    name = (f"{rng.choice(FEMALE_NAMES if female else MALE_NAMES)} "
            f"{rng.choice(LAST_NAMES)}")
    return {
        "name": name,
        "dob": date_str(rng, 1975, 2005),
        "id_number": "079" + "".join(str(rng.randrange(10)) for _ in range(9)),
        "address": (f"{rng.randrange(1, 400)} {rng.choice(STREETS)}, "
                    f"{rng.choice(DISTRICTS)}, Ho Chi Minh City"),
        "phone": (f"09{rng.randrange(10, 100)} {rng.randrange(100, 1000)} "
                  f"{rng.randrange(100, 1000)}"),
    }


def company(rng, sole_proprietor=False):
    if sole_proprietor:
        name = rng.choice(BUSINESSES)
        tax_id = f"{rng.randrange(1000000000, 9999999999)}-001"
    else:
        name = f"{rng.choice(COMPANIES)} {rng.choice(['COMPANY LIMITED', 'JOINT STOCK COMPANY'])}"
        tax_id = str(rng.randrange(1000000000, 9999999999))
    return {
        "name": name,
        "tax_id": tax_id,
        "address": (f"{rng.randrange(1, 400)} {rng.choice(STREETS)}, "
                    f"{rng.choice(DISTRICTS)}, Ho Chi Minh City"),
        "representative": person(rng)["name"],
    }


def company_block(title, r):
    return [("h2", title),
            ("kv", "Company name:", r["name"]),
            ("kv", "Tax ID:", r["tax_id"]),
            ("kv", "Address:", r["address"]),
            ("kv", "Authorized representative:", r["representative"])]


def service_contract(rng):
    a, b = company(rng), company(rng)
    page = [
        ("h1", f"SERVICE AGREEMENT NO. {rng.randrange(10, 99)}/2026"),
        ("p", f"This agreement is made on {date_str(rng)} in Ho Chi Minh City "
              "by and between:"),
        *company_block("PARTY A (SERVICE RECIPIENT)", a),
        *company_block("PARTY B (SERVICE PROVIDER)", b),
        ("h2", "ARTICLE 1. SCOPE OF SERVICES"),
        ("p", "Party B shall provide Party A with "
              f"{rng.choice(['document digitization', 'printing services', 'office cleaning', 'computer maintenance', 'freight transportation'])} "
              f"services for an estimated volume of {rng.randrange(2, 40)},000 units per month."),
        ("h2", "ARTICLE 2. CONTRACT VALUE AND PAYMENT TERMS"),
        ("kv", "Total contract value:", money(rng, 5_000, 60_000)),
        ("kv", "Contract term:", f"{rng.choice([6, 12, 18, 24])} months from {date_str(rng)}"),
        ("kv", "Payment date:", f"Day {rng.randrange(1, 29)} of each month"),
        ("h2", "ARTICLE 3. COMMITMENTS OF THE PARTIES"),
        ("p", "Both parties agree to perform all terms set out in this agreement. "
              "Any dispute shall first be resolved through negotiation."),
        ("gap", 40),
        ("sig", "REPRESENTATIVE OF PARTY A"),
        ("sig", "REPRESENTATIVE OF PARTY B"),
    ]
    return "service-contract", [page], False


def employment_contract(rng):
    cty, nv = company(rng), person(rng)
    p1 = [
        ("h1", "EMPLOYMENT AGREEMENT"),
        ("kv", "Contract number:", f"LD-{rng.randrange(100, 999)}/2026"),
        ("kv", "Signing date:", date_str(rng)),
        *company_block("EMPLOYER", cty),
        ("h2", "EMPLOYEE"),
        ("kv", "Full name:", nv["name"]),
        ("kv", "Date of birth:", nv["dob"]),
        ("kv", "ID number:", nv["id_number"]),
        ("kv", "Permanent address:", nv["address"]),
        ("kv", "Phone:", nv["phone"]),
    ]
    p2 = [
        ("h2", "ARTICLE 1. JOB TITLE AND WORKPLACE"),
        ("kv", "Job title:", rng.choice(["Accountant", "Sales Executive", "Technician",
                                         "Warehouse Keeper", "Driver",
                                         "Administrative Officer"])),
        ("kv", "Workplace:", cty["address"]),
        ("h2", "ARTICLE 2. TERM AND SALARY"),
        ("kv", "Contract type:", rng.choice(["Fixed term of 12 months",
                                             "Fixed term of 24 months",
                                             "Indefinite term"])),
        ("kv", "Start date:", date_str(rng)),
        ("kv", "Monthly salary:", money(rng, 800, 4_000)),
        ("kv", "Salary payment date:", f"Day {rng.randrange(1, 11)} of each month"),
        ("kv", "Probation period:", f"{rng.choice([30, 60])} days"),
        ("h2", "ARTICLE 3. EMPLOYEE OBLIGATIONS"),
        ("p", "The employee shall complete the assigned work, follow the internal "
              "labour rules and comply with the employer's safety regulations."),
        ("gap", 50),
        ("sig", "EMPLOYER"),
        ("sig", "EMPLOYEE"),
    ]
    return "employment-contract", [p1, p2], False


def lease_agreement(rng):
    lessor, lessee = person(rng), company(rng, sole_proprietor=True)
    p1 = [
        ("h1", "COMMERCIAL PREMISES LEASE AGREEMENT"),
        ("kv", "Contract number:", f"MB-2026-{rng.randrange(100, 999):04d}"),
        ("kv", "Signing date:", date_str(rng)),
        ("h2", "LESSOR"),
        ("kv", "Full name:", lessor["name"]),
        ("kv", "ID number:", lessor["id_number"]),
        ("kv", "Address:", lessor["address"]),
        ("h2", "LESSEE"),
        ("kv", "Business name:", lessee["name"]),
        ("kv", "Tax ID:", lessee["tax_id"]),
        ("kv", "Authorized representative:", lessee["representative"]),
        ("kv", "Address:", lessee["address"]),
        ("h2", "ARTICLE 1. LEASED PREMISES"),
        ("p", "The lessor agrees to let the lessee use the premises at the above "
              f"address, with an area of {rng.randrange(20, 120)} square meters, "
              f"for a lease term of {rng.choice([12, 24, 36])} months."),
    ]
    p2 = [
        ("h2", "ARTICLE 2. RENT AND DEPOSIT"),
        ("kv", "Monthly rent:", money(rng, 800, 6_000)),
        ("kv", "Deposit:", money(rng, 2_000, 15_000)),
        ("kv", "Rent payment date:", f"Day {rng.randrange(1, 11)} of each month"),
        ("h2", "ARTICLE 3. LEASE TERM"),
        ("kv", "Start date:", date_str(rng)),
        ("kv", "End date:", date_str(rng, 2027, 2029)),
        ("p", "At least 60 days before expiration, both parties shall negotiate "
              "an extension."),
        ("gap", 60),
        ("sig", "LESSOR"),
        ("sig", "LESSEE"),
    ]
    return "lease-agreement", [p1, p2], False


def sale_contract(rng):
    seller, buyer = company(rng), company(rng)
    p1 = [
        ("h1", "GOODS SALE AGREEMENT"),
        ("kv", "Contract number:", f"MBHH-{rng.randrange(10, 99)}/2026"),
        ("kv", "Signing date:", date_str(rng)),
        *company_block("SELLER", seller),
        *company_block("BUYER", buyer),
        ("h2", "ARTICLE 1. GOODS"),
        ("p", f"The seller shall deliver {rng.randrange(100, 5_000)} units of goods "
              "to the buyer according to the list attached to this agreement."),
    ]
    p2 = [
        ("h2", "ARTICLE 2. VALUE AND PAYMENT"),
        ("kv", "Total goods value:", money(rng, 3_000, 90_000)),
        ("kv", "Delivery date:", date_str(rng)),
        ("kv", "Delivery address:", buyer["address"]),
        ("kv", "Payment method:", rng.choice(["Bank transfer within 30 days",
                                              "Cash on delivery",
                                              "50% advance bank transfer"])),
        ("h2", "ARTICLE 3. RESPONSIBILITIES OF THE PARTIES"),
        ("p", "The seller is responsible for the quality of the goods. The buyer "
              "shall pay on time as agreed. Defective goods may be exchanged "
              "within 7 days of delivery."),
        ("gap", 50),
        ("sig", "SELLER"),
        ("sig", "BUYER"),
    ]
    return "sale-contract", [p1, p2], False


def leave_application(rng):
    p = person(rng)
    page = [
        ("h1", "LEAVE APPLICATION"),
        ("p", "To: Board of Directors and Human Resources Department"),
        ("kv", "Full name:", p["name"]),
        ("kv", "Date of birth:", p["dob"]),
        ("kv", "Department:", rng.choice(DEPARTMENTS)),
        ("kv", "Position:", rng.choice(["Employee", "Specialist", "Team Leader",
                                        "Accountant"])),
        ("kv", "Phone number:", p["phone"]),
        ("h2", "REQUEST DETAILS"),
        ("kv", "Leave start date:", date_str(rng)),
        ("kv", "Number of leave days:", f"{rng.randrange(1, 8)} days"),
        ("kv", "Reason:", rng.choice(["Family matters", "Scheduled medical appointment",
                                      "Annual leave", "Traveling home to handle paperwork"])),
        ("p", "I confirm that I have handed over my work to a replacement during "
              "my absence."),
        ("gap", 40),
        ("kv", "Application date:", date_str(rng)),
        ("sig", "Applicant"),
    ]
    return "leave-application", [page], rng.random() < 0.4


def staff_id_replacement(rng):
    p = person(rng)
    page = [
        ("h1", "APPLICATION FOR STAFF ID CARD REPLACEMENT"),
        ("p", "To: Human Resources Department"),
        ("kv", "Full name:", p["name"]),
        ("kv", "Date of birth:", p["dob"]),
        ("kv", "ID number:", p["id_number"]),
        ("kv", "Department:", rng.choice(DEPARTMENTS)),
        ("kv", "Position:", rng.choice(["Lecturer", "Employee", "Specialist"])),
        ("kv", "Phone number:", p["phone"]),
        ("h2", "REASON FOR APPLICATION"),
        ("p", f"I lost my staff ID card on {date_str(rng)}. I respectfully request "
              "the University to issue a replacement card."),
        ("h2", "ATTACHED DOCUMENTS"),
        ("p", "1. Loss report confirmed by the department."),
        ("p", "2. A valid 3x4 cm portrait photo."),
        ("gap", 50),
        ("kv", "Application date:", date_str(rng)),
        ("sig", "Applicant"),
    ]
    return "staff-id-replacement", [page], rng.random() < 0.5


def student_confirmation(rng):
    p = person(rng)
    page = [
        ("h1", "STUDENT STATUS CONFIRMATION"),
        ("kv", "Full name:", p["name"]),
        ("kv", "Date of birth:", p["dob"]),
        ("kv", "Student ID:", f"24{rng.randrange(100000, 999999)}"),
        ("kv", "Class:", f"{rng.choice(['CLCO', 'CTKM', 'CKOT', 'DTVT'])}{rng.randrange(1, 5)}"),
        ("kv", "Faculty:", rng.choice(FACULTIES)),
        ("kv", "Academic year:", f"20{rng.randrange(16, 24)}-20{rng.randrange(24, 28)}"),
        ("h2", "CONFIRMATION"),
        ("p", "The University confirms that the above-named student is enrolled "
              f"full-time in semester {rng.choice(['1', '2'])} of the 2026-2027 "
              "academic year."),
        ("p", "This confirmation is issued for the student to apply for military "
              "service deferment and student loan procedures."),
        ("gap", 60),
        ("kv", "Issue date:", date_str(rng)),
        ("sig", "Head of Academic Affairs Office"),
    ]
    return "student-confirmation", [page], rng.random() < 0.3


def payment_request(rng):
    p = person(rng)
    p1 = [
        ("h1", "PAYMENT REQUEST"),
        ("kv", "Voucher number:", f"TT-2026-{rng.randrange(100, 999)}"),
        ("kv", "Date prepared:", date_str(rng)),
        ("h2", "REQUESTER"),
        ("kv", "Full name:", p["name"]),
        ("kv", "Department:", rng.choice(DEPARTMENTS)),
        ("kv", "Account number:", f"{rng.randrange(1000000000, 9999999999)}"),
        ("h2", "PAYMENT DETAILS"),
        ("kv", "Description:", rng.choice(["November business travel expenses",
                                           "Office supplies purchase",
                                           "Client entertainment expenses",
                                           "Office electricity payment"])),
        ("kv", "Amount:", money(rng, 50, 5_000)),
        ("kv", "Payment method:", rng.choice(["Bank transfer", "Cash"])),
        ("p", "Original supporting documents are attached with approval signatures."),
        ("gap", 50),
        ("sig", "Requester"),
        ("sig", "Chief Accountant"),
    ]
    return "payment-request", [p1], rng.random() < 0.3


def transfer_request(rng):
    p = person(rng)
    page = [
        ("h1", "TRANSFER APPLICATION"),
        ("p", "To: Board of Directors"),
        ("kv", "Full name:", p["name"]),
        ("kv", "Date of birth:", p["dob"]),
        ("kv", "ID number:", p["id_number"]),
        ("kv", "Current department:", rng.choice(DEPARTMENTS)),
        ("kv", "Current position:", rng.choice(["Employee", "Specialist", "Team Leader"])),
        ("kv", "Requested department:", rng.choice(DEPARTMENTS)),
        ("kv", "Start date:", date_str(rng)),
        ("h2", "REASON"),
        ("p", rng.choice(["Personal preference aligned with my professional training.",
                          "Family circumstances require me to work closer to home.",
                          "I would like to take on a new role."])),
        ("p", "I confirm that I will hand over all work and documents before the "
              "transfer date."),
        ("gap", 50),
        ("kv", "Application date:", date_str(rng)),
        ("sig", "Applicant"),
    ]
    return "transfer-request", [page], rng.random() < 0.4


# (file prefix, generator, first number). lease-agreement starts at 2 because
# lease-agreement-01.pdf is written by hand in DATA above. staff-id-replacement
# also starts at 2 because staff-id-replacement-01.jpg is in DATA.
TEMPLATES = [
    ("service-contract", service_contract, 1),
    ("employment-contract", employment_contract, 1),
    ("lease-agreement", lease_agreement, 2),
    ("sale-contract", sale_contract, 1),
    ("leave-application", leave_application, 1),
    ("staff-id-replacement", staff_id_replacement, 2),
    ("student-confirmation", student_confirmation, 1),
    ("payment-request", payment_request, 1),
    ("transfer-request", transfer_request, 1),
]


def build_docs():
    """Generate the other 27 forms, three variants each. Fixed seed."""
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
    """Break lines by the real font width."""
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
            # consecutive sig blocks are drawn on one row, split evenly
            run = []
            while i < len(blocks) and blocks[i][0] == "sig":
                run.append(blocks[i][1])
                i += 1
            cell = inner // len(run)
            f, sub_f = font(21, True), font(18)
            sub = "(Sign and print full name)"
            for n, title in enumerate(run):
                x = MARGIN + n * cell
                draw.text((x + (cell - draw.textlength(title, font=f)) // 2, y),
                          title, font=f, fill=INK)
                draw.text((x + (cell - draw.textlength(sub, font=sub_f)) // 2, y + 34),
                          sub, font=sub_f, fill=(90, 90, 90))
            y += 100
            continue
        else:
            raise ValueError(f"unknown block: {kind}")
        i += 1

    if y > H - MARGIN // 2:
        raise ValueError(f"page overflow ({y} > {H - MARGIN // 2}), shorten the content")
    return img


def ground_truth(doc):
    """Use every label/value pair on every page as the expected answer."""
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
