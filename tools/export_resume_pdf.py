#!/usr/bin/env python3
"""Export resume HTML to edge-to-edge A4 PDF using Playwright (zero margins)."""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path("/Users/faizankhaliq/Documents/Github/portfolio")
HTML = ROOT / "tools" / "resume-modern.html"
OUT_PRIMARY = Path("/Users/faizankhaliq/Documents/Portfolio/Faizan_Khaliq_Resume_2026_Client.pdf")
OUT_COPY = ROOT / "Faizan_Khaliq_Resume_2026_Client.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def main() -> None:
    from playwright.sync_api import sync_playwright

    if not HTML.exists():
        raise SystemExit(f"Missing HTML: {HTML}")
    OUT_PRIMARY.parent.mkdir(parents=True, exist_ok=True)

    url = HTML.resolve().as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME if Path(CHROME).exists() else None,
            headless=True,
        )
        page = browser.new_page()
        page.goto(url, wait_until="networkidle", timeout=60000)
        # Let web fonts settle
        page.wait_for_timeout(1200)
        page.pdf(
            path=str(OUT_PRIMARY),
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
        )
        browser.close()

    shutil.copy2(OUT_PRIMARY, OUT_COPY)
    print(f"Created: {OUT_PRIMARY}")
    print(f"Copy:    {OUT_COPY}")
    print(f"Size:    {OUT_PRIMARY.stat().st_size:,} bytes")

    from pypdf import PdfReader

    r = PdfReader(str(OUT_PRIMARY))
    print(f"Pages:   {len(r.pages)}")
    box = r.pages[0].mediabox
    print(f"MediaBox: {float(box.width):.1f} x {float(box.height):.1f} pts")


if __name__ == "__main__":
    main()
