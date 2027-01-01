"""Dung bao cao cuoi ky tu nguon Markdown: qmd -> HTML (Quarto) -> PDF (Chromium).

Nguon noi dung la docs/final-report/final-report.md. Script sinh final-report.qmd
(YAML header cho Quarto), render final-report.html bang Quarto, dua muc luc vao
sau bang thong tin dau bao cao, roi in HTML ra final-report.pdf bang Playwright
(Chromium/Edge). Chay: python -X utf8 docs/final-report/build_report.py
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MD = HERE / "final-report.md"
QMD = HERE / "final-report.qmd"
HTML = HERE / "final-report.html"
PDF = HERE / "final-report.pdf"
CSS = HERE / "report.css"

QUARTO_CANDIDATES = [
    shutil.which("quarto"),
    str(Path.home() / "AppData/Local/Programs/Quarto/bin/quarto.exe"),
    r"C:\Program Files\Quarto\bin\quarto.exe",
]

FOOTER_TEMPLATE = (
    '<div style="font-size:8px; width:100%; text-align:center; color:#555;">'
    'Trang <span class="pageNumber"></span> / <span class="totalPages"></span></div>'
)


def build_qmd() -> None:
    text = MD.read_text(encoding="utf-8")
    first_line, _, body = text.partition("\n")
    if not first_line.startswith("# "):
        raise SystemExit("Dong dau final-report.md phai la tieu de bac 1 (# ...)")
    title = first_line[2:].strip()
    body = body.lstrip("\n")
    front = (
        "---\n"
        f"title: {json.dumps(title, ensure_ascii=False)}\n"
        "lang: vi\n"
        "crossref: false\n"
        "format:\n"
        "  html:\n"
        "    toc: true\n"
        '    toc-title: "Mục lục"\n'
        "    toc-location: body\n"
        "    toc-depth: 3\n"
        "    number-sections: false\n"
        "    theme: cosmo\n"
        "    css: report.css\n"
        "    embed-resources: true\n"
        "    fig-align: center\n"
        "    code-overflow: wrap\n"
        "---\n\n"
    )
    # Escape any literal '$' or '<' left in the title. The title has ':',
    # so quote it as JSON (valid YAML double-quoted scalar).
    QMD.write_text(front + body, encoding="utf-8")
    print(f"qmd: {QMD} ({QMD.stat().st_size} bytes)")


def find_quarto() -> str:
    for candidate in QUARTO_CANDIDATES:
        if candidate and Path(candidate).exists():
            return candidate
    raise SystemExit("Khong tim thay quarto")


def render_html() -> None:
    quarto = find_quarto()
    result = subprocess.run(
        [quarto, "render", QMD.name, "--to", "html"],
        cwd=HERE,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        sys.stderr.write(result.stdout)
        sys.stderr.write(result.stderr)
        raise SystemExit("quarto render that bai")
    if not HTML.exists():
        raise SystemExit(f"Khong thay {HTML}")
    print(f"html: {HTML} ({HTML.stat().st_size} bytes)")


def move_toc_after_header_table() -> None:
    """Quarto dat muc luc ngay truoc noi dung, tuc la truoc bang thong tin.
    Chuyen nav#TOC ra sau bang dau tien (bang thong tin bao cao) de trang 1 la
    tieu de + bang thong tin, trang 2 la muc luc."""
    html = HTML.read_text(encoding="utf-8")
    start = html.find('<nav id="TOC"')
    if start == -1:
        raise SystemExit("Khong tim thay nav#TOC trong html")
    end = html.find("</nav>", start)
    if end == -1:
        raise SystemExit("Khong tim thay </nav> cua TOC")
    end += len("</nav>")
    toc = html[start:end]
    rest = html[:start] + html[end:]
    table_end = rest.find("</table>")
    if table_end == -1:
        raise SystemExit("Khong tim thay bang thong tin trong html")
    insert = table_end + len("</table>")
    HTML.write_text(rest[:insert] + "\n" + toc + rest[insert:], encoding="utf-8")
    print("da dua muc luc ra sau bang thong tin")


def launch_chromium(pw):
    """Thu Edge, roi Chrome, roi ban Chromium trong cache cua Playwright.
    Khong goi launch() khong tham so truoc vi ban Playwright cai kem co the
    lech phien ban voi browser trong cache va lam driver dong lai."""
    errors = []
    for kwargs in ({"channel": "msedge"}, {"channel": "chrome"}):
        try:
            return pw.chromium.launch(**kwargs)
        except Exception as exc:  # noqa: BLE001 - thu lan luot cac trinh duyet
            errors.append(f"{kwargs}: {exc}".splitlines()[0])
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright"
    for exe in sorted(base.glob("chromium-*/chrome-win64/chrome.exe"), reverse=True) + sorted(
        base.glob("chromium-*/chrome-win/chrome.exe"), reverse=True
    ):
        try:
            return pw.chromium.launch(executable_path=str(exe))
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{exe}: {exc}".splitlines()[0])
    raise SystemExit("Khong mo duoc Chromium/Edge:\n" + "\n".join(errors))


def render_pdf() -> int:
    from playwright.sync_api import sync_playwright
    from pypdf import PdfReader

    with sync_playwright() as pw:
        browser = launch_chromium(pw)
        page = browser.new_page()
        page.goto(HTML.as_uri(), wait_until="load")
        page.evaluate(
            "() => Promise.all(Array.from(document.images).map(img => img.complete"
            " ? null : new Promise(r => { img.onload = img.onerror = r; })))"
        )
        page.evaluate("() => document.fonts.ready")
        broken = page.evaluate(
            "() => Array.from(document.images).filter(i => !i.naturalWidth).length"
        )
        if broken:
            raise SystemExit(f"Co {broken} anh khong doc duoc trong html")
        page.emulate_media(media="print")
        page.pdf(
            path=str(PDF),
            format="A4",
            print_background=True,
            display_header_footer=True,
            header_template="<div></div>",
            footer_template=FOOTER_TEMPLATE,
            margin={"top": "13mm", "bottom": "15mm", "left": "12mm", "right": "12mm"},
        )
        browser.close()
    pages = len(PdfReader(str(PDF)).pages)
    print(f"pdf: {PDF} ({PDF.stat().st_size} bytes, {pages} trang)")
    return pages


def main() -> None:
    build_qmd()
    render_html()
    move_toc_after_header_table()
    pages = render_pdf()
    if not 15 <= pages <= 30:
        print(f"CANH BAO: so trang {pages} nam ngoai khoang 15-30")


if __name__ == "__main__":
    main()
