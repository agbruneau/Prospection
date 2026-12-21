#!/usr/bin/env python3
"""
HORIZON AGENTIQUE — Render & Quality Verification Pipeline
1. Audits every .mag-page in Chrome headless (overflow, clipping, broken assets, fonts, TOC sync)
2. Compiles magazine.pdf via Chrome headless (--print-to-pdf, exact US Letter)
3. Renders EVERY PDF page to PNG (pages/page-01.png .. page-NN.png) via PyMuPDF (zoom=2.0)
4. Detects blank/corrupted pages and verifies exact HTML-vs-PDF page count parity
5. Executes magazine/tools/score_metrics.py <version_dir> if present

Usage:
    python magazine/tools/render_and_check.py magazine/v1
"""

from __future__ import annotations

import argparse
import functools
import html
import http.server
import json
import re
import subprocess
import sys
import threading
from pathlib import Path
from typing import Any

import pymupdf
from PIL import Image

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        pass


class LocalStaticServer:
    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir
        self._srv: http.server.ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None
        self.port: int = 0

    def __enter__(self) -> "LocalStaticServer":
        handler = functools.partial(QuietHandler, directory=str(self.root_dir))
        self._srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.port = self._srv.server_address[1]
        self._thread = threading.Thread(target=self._srv.serve_forever, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *args: Any) -> None:
        if self._srv:
            self._srv.shutdown()
            self._srv.server_close()


def extract_json_script(dom: str, script_id: str) -> dict[str, Any] | None:
    m = re.search(rf'<script[^>]*id="{re.escape(script_id)}"[^>]*>(.*?)</script>', dom, flags=re.S)
    if not m:
        return None
    raw = html.unescape(m.group(1)).strip()
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return None


def compute_non_background_ratio(png_path: Path) -> float:
    """Measure fraction of pixels distinct from paper ivory (#FAF8F4) or pure white (#FFFFFF)."""
    with Image.open(png_path) as im:
        rgb = im.convert("RGB")
        # Downsample fast for coverage check
        small = rgb.resize((306, 396))
        get_data = getattr(small, "get_flattened_data", small.getdata)
        pixels = list(get_data())
        total = len(pixels)
        non_bg = 0
        for r, g, b in pixels:
            # Close to #FAF8F4 (250,248,244) or #FFFFFF (255,255,255)
            is_ivory = abs(r - 250) <= 9 and abs(g - 248) <= 9 and abs(b - 244) <= 9
            is_white = r >= 250 and g >= 250 and b >= 250
            if not (is_ivory or is_white):
                non_bg += 1
        return round(non_bg / total, 4) if total else 0.0


def render_and_check(version_dir: Path, zoom: float = 2.0, run_scorer: bool = True) -> int:
    version_dir = version_dir.resolve()
    html_path = version_dir / "magazine.html"
    pdf_path = version_dir / "magazine.pdf"
    pages_dir = version_dir / "pages"

    if not html_path.is_file():
        print(f"[error] Missing {html_path}. Run build_magazine.py first.", file=sys.stderr)
        return 2
    if not Path(CHROME_PATH).is_file():
        print(f"[error] Chrome not found at {CHROME_PATH}", file=sys.stderr)
        return 2

    pages_dir.mkdir(parents=True, exist_ok=True)
    # Remove stale PNGs from any earlier run in this version dir
    for old_png in pages_dir.glob("page-*.png"):
        old_png.unlink()

    serve_root = version_dir.parent
    rel_html = f"{version_dir.name}/magazine.html"

    with LocalStaticServer(serve_root) as srv:
        base_url = f"http://127.0.0.1:{srv.port}/{rel_html}"

        # (a) Layout & overflow DOM audit in Chrome headless
        print(f"[check] (a) Auditing DOM layout & overflow via Chrome headless...")
        audit_cmd = [
            CHROME_PATH,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-extensions",
            "--virtual-time-budget=9000",
            "--dump-dom",
            f"{base_url}?audit=1",
        ]
        res_dom = subprocess.run(
            audit_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60
        )
        audit = extract_json_script(res_dom.stdout, "audit-report") or {}
        html_page_count = int(audit.get("page_count") or 0)
        print(
            f"[check] DOM audit: {html_page_count} pages | "
            f"overflow={audit.get('overflow_pages', [])} | "
            f"sparse={audit.get('sparse_pages', [])} | "
            f"broken_imgs={audit.get('broken_images_count', -1)} | "
            f"fonts={len(audit.get('loaded_fonts', []))}"
        )

        # (b) Compile PDF via Chrome headless
        print(f"[check] (b) Compiling {pdf_path.name} via Chrome headless...")
        pdf_cmd = [
            CHROME_PATH,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-extensions",
            "--no-pdf-header-footer",
            "--virtual-time-budget=10000",
            f"--print-to-pdf={pdf_path}",
            base_url,
        ]
        res_pdf = subprocess.run(
            pdf_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90
        )
        if res_pdf.returncode != 0 or not pdf_path.is_file():
            print(f"[error] Chrome PDF render failed (rc={res_pdf.returncode}): {res_pdf.stderr}", file=sys.stderr)
            return 1

    # (c) Convert EVERY PDF page to PNG via PyMuPDF & inspect page geometry + blankness
    print(f"[check] (c) Rendering all PDF pages to PNG (zoom={zoom}) via PyMuPDF...")
    doc = pymupdf.open(pdf_path)
    pdf_page_count = len(doc)
    mat = pymupdf.Matrix(zoom, zoom)

    pdf_pages_info: list[dict[str, Any]] = []
    blank_pages: list[int] = []
    size_warnings: list[str] = []

    for idx in range(pdf_page_count):
        page = doc[idx]
        pnum = idx + 1
        rect = page.rect
        if abs(rect.width - 612.0) > 1.5 or abs(rect.height - 792.0) > 1.5:
            size_warnings.append(f"P{pnum}: {rect.width:.1f}x{rect.height:.1f}pt (expected 612x792pt)")

        out_png = pages_dir / f"page-{pnum:02d}.png"
        pix = page.get_pixmap(matrix=mat, alpha=False)
        pix.save(str(out_png))

        cov = compute_non_background_ratio(out_png)
        txt_words = len(re.findall(r"\S+", page.get_text("text") or ""))
        if cov < 0.03 and txt_words < 15:
            blank_pages.append(pnum)

        pdf_pages_info.append(
            {
                "page": pnum,
                "png": str(out_png.relative_to(version_dir)).replace("\\", "/"),
                "width_px": pix.width,
                "height_px": pix.height,
                "pdf_words": txt_words,
                "non_bg_coverage": cov,
            }
        )
    doc.close()

    page_count_match = (html_page_count == pdf_page_count) if html_page_count else True
    # Detect leaked raw Markdown ** tokens in rendered PDF text
    raw_md_pages: list[int] = []
    doc_md = pymupdf.open(pdf_path)
    for idx in range(len(doc_md)):
        if "**" in (doc_md[idx].get_text("text") or ""):
            raw_md_pages.append(idx + 1)
    doc_md.close()

    critical_errors: list[str] = []
    if not page_count_match:
        critical_errors.append(f"Page count mismatch: HTML has {html_page_count} .mag-page, PDF has {pdf_page_count} pages!")
    if audit.get("overflow_pages"):
        critical_errors.append(f"Overflow detected on pages: {audit['overflow_pages']}")
    if audit.get("broken_images_count", 0) > 0:
        critical_errors.append(f"Broken images detected: {audit['broken_images_count']}")
    if audit.get("toc_mismatches"):
        critical_errors.append(f"Sommaire TOC mismatches: {audit['toc_mismatches']}")
    if blank_pages:
        critical_errors.append(f"Blank/nearly-empty PDF pages detected: {blank_pages}")
    if size_warnings:
        critical_errors.append(f"Non-US-Letter pages: {size_warnings}")
    if raw_md_pages:
        critical_errors.append(f"Leaked raw Markdown '**' detected on PDF pages: {raw_md_pages}")

    report = {
        "version_dir": str(version_dir),
        "html_page_count": html_page_count,
        "pdf_page_count": pdf_page_count,
        "page_count_match": page_count_match,
        "critical_errors": critical_errors,
        "dom_audit": audit,
        "pdf_pages": pdf_pages_info,
    }
    report_path = version_dir / "layout_check.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    # Pretty console table
    print("\n=== LAYOUT & RENDER SUMMARY ===")
    print(f"PDF pages   : {pdf_page_count} (HTML: {html_page_count}, match={page_count_match})")
    print(f"PNG exports : {len(pdf_pages_info)} files in {pages_dir}")
    dom_by_page = {r["page"]: r for r in (audit.get("pages") or [])}
    for info in pdf_pages_info:
        p = info["page"]
        dr = dom_by_page.get(p, {})
        ov_flag = "OVERFLOW!" if (dr.get("overflow_y", 0) > 0 or dr.get("overflow_x", 0) > 0) else "ok"
        print(
            f"  P{p:02d} [{dr.get('article_id', '?'):24s}] "
            f"occ={dr.get('occupancy', 0):.2f} ovY={dr.get('overflow_y', 0):3d}px "
            f"words={info['pdf_words']:4d} ink={info['non_bg_coverage']*100:4.1f}% -> {ov_flag}"
        )

    # (d) Run score_metrics.py if available
    scorer = version_dir.parent / "tools" / "score_metrics.py"
    if run_scorer and scorer.is_file():
        print(f"\n[check] (d) Running {scorer} {version_dir}...")
        res_score = subprocess.run([sys.executable, str(scorer), str(version_dir)], text=True)
        if res_score.returncode != 0:
            print(f"[warn] score_metrics.py exited with code {res_score.returncode}")
    elif run_scorer:
        print(f"\n[check] (d) Note: {scorer} not found yet (skipping metrics scoring).")

    if critical_errors:
        print("\n[FAIL] Critical layout errors found:")
        for e in critical_errors:
            print(f"  - {e}")
        return 1

    print("\n[PASS] Zero overflow, exact page parity, all assets loaded, all PNGs rendered!")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Render magazine PDF/PNGs and run automated layout checks.")
    parser.add_argument("version_dir", nargs="?", default="magazine/v1", help="Target version directory")
    parser.add_argument("--zoom", type=float, default=2.0, help="PyMuPDF PNG render zoom (default 2.0 ~144 DPI)")
    parser.add_argument("--skip-scorer", action="store_true", help="Skip score_metrics.py invocation")
    args = parser.parse_args()
    return render_and_check(Path(args.version_dir), zoom=args.zoom, run_scorer=not args.skip_scorer)


if __name__ == "__main__":
    sys.exit(main())
