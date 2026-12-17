"""Dong goi Lambda thanh zip phang: python src/backend/build.py -> build/handler.zip

zip gom handler.py, query_parser.py, query-config.json (khong gom test).
Thu muc build/ da nam trong .gitignore.
"""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(__file__).resolve().parent
OUT = ROOT / "build" / "handler.zip"

FILES = {
    SRC / "handler.py": "handler.py",
    SRC / "query_parser.py": "query_parser.py",
    ROOT / "config" / "query-config.json": "query-config.json",
}


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zf:
        for src, arcname in FILES.items():
            zf.write(src, arcname)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
