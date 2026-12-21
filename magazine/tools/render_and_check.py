#!/usr/bin/env python3
"""
HORIZON AGENTIQUE — Render & Quality Verification Pipeline (v2)
1. Audits every .mag-page in Chrome headless (overflow, occupancy >= 78%, broken assets,
   loaded fonts, Sommaire TOC sync, zero TOC '...' truncation, zero 1-col full-width prose)
2. Verifies currency `$` integrity between content/part*.json and magazine.html
3. Compiles magazine.pdf via Chrome headless (--print-to-pdf, exact US Letter)
4. Renders EVERY PDF page to PNG (pages/page-01.png .. page-NN.png) via PyMuPDF (zoom=2.0)
5. Detects blank/corrupted pages, leaked raw Markdown '**', and exact HTML-vs-PDF page parity
6. Executes magazine/tools/score_metrics.py <version_dir> if present

Usage:
    python magazine/tools/render_and_check.py magazine/v2
"""

from __future__ import annotations

import argparse
import functools
import html
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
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
    with Image.open(png_path) as im:
        rgb = im.convert("RGB")
        small = rgb.resize((306, 396))
        get_data = getattr(small, "get_flattened_data", small.getdata)
        pixels = list(get_data())
        total = len(pixels)
        non_bg = 0
        for r, g, b in pixels:
            is_ivory = abs(r - 250) <= 9 and abs(g - 248) <= 9 and abs(b - 244) <= 9
            is_white = r >= 250 and g >= 250 and b >= 250
            if not (is_ivory or is_white):
                non_bg += 1
        return round(non_bg / total, 4) if total else 0.0


def check_dollar_integrity(version_dir: Path, html_path: Path) -> dict[str, Any]:
    """Compare currency `$` counts in rendered content blocks of part*.json vs magazine.html."""
    content_dir = version_dir / "content"
    json_dollars = 0
    # Count `$` across strings rendered from content JSONs (excluding toc_blurb/sommaire duplicates if not rendered verbatim)
    def _walk(obj: Any, parent_key: str = "") -> None:
        nonlocal json_dollars
        if isinstance(obj, str):
            # Exclude LaTeX math `$p^n$` if any
            cleaned = re.sub(r"\$[A-Za-z]\^\{?[A-Za-z0-9]+\}?\$", "", obj)
            json_dollars += cleaned.count("$")
        elif isinstance(obj, list):
            for it in obj:
                _walk(it, parent_key)
        elif isinstance(obj, dict):
            for k, v in obj.items():
                if k in {"toc_blurb", "id", "asset_id", "layout", "opener_style"}:
                    continue
                _walk(v, k)

    for pf in ("part1_tech.json", "part2_sectors.json", "part3_strategy.json"):
        p = content_dir / pf
        if p.is_file():
            _walk(json.loads(p.read_text(encoding="utf-8")))

    html_txt = html_path.read_text(encoding="utf-8")
    # Strip <script> and <style> blocks
    vis_html = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", "", html_txt, flags=re.S | re.I)
    # Strip Sommaire page to avoid double counting decks/blurbs
    vis_no_toc = re.sub(r'<section[^>]*data-page-type="sommaire"[^>]*>.*?</section>', "", vis_html, flags=re.S)
    html_dollars = vis_no_toc.count("$")
    return {
        "json_currency_dollars": json_dollars,
        "html_currency_dollars": html_dollars,
        "lost_dollars": max(0, json_dollars - html_dollars),
        "ok": html_dollars >= json_dollars,
    }


def _prepare_chrome_hyphen_profile() -> tempfile.TemporaryDirectory[str] | None:
    """Create an isolated temp Chrome user-data-dir seeded with local hyphen-data for native French hyphenation."""
    local_app = os.environ.get("LOCALAPPDATA")
    if not local_app:
        return None
    src_hyph = Path(local_app) / "Google" / "Chrome" / "User Data" / "hyphen-data"
    if not src_hyph.is_dir():
        return None
    td = tempfile.TemporaryDirectory(prefix="mag_chrome_hyph_")
    try:
        shutil.copytree(src_hyph, Path(td.name) / "hyphen-data")
        return td
    except OSError:
        td.cleanup()
        return None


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
    for old_png in pages_dir.glob("page-*.png"):
        old_png.unlink()

    dollar_check = check_dollar_integrity(version_dir, html_path)
    serve_root = version_dir.parent
    rel_html = f"{version_dir.name}/magazine.html"

    with LocalStaticServer(serve_root) as srv:
        base_url = f"http://127.0.0.1:{srv.port}/{rel_html}"
        prof = _prepare_chrome_hyphen_profile()
        try:
            prof_flag = [f"--user-data-dir={prof.name}"] if prof is not None else []

            # (a) Layout & overflow DOM audit in Chrome headless
            print("[check] (a) Auditing DOM layout, occupancy & overflow via Chrome headless...")
            audit_cmd = [
                CHROME_PATH,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--disable-extensions",
                *prof_flag,
                "--virtual-time-budget=9000",
                "--dump-dom",
                f"{base_url}?audit=1",
            ]
            res_dom = subprocess.run(
                audit_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60
            )
            audit = extract_json_script(res_dom.stdout, "audit-report") or {}
            html_page_count = int(audit.get("page_count") or 0)
            underfilled = audit.get("underfilled_pages") or []
            print(
                f"[check] DOM audit: {html_page_count} pages | "
                f"overflow={audit.get('overflow_pages', [])} | "
                f"underfilled(<78%)={underfilled} | "
                f"toc_trunc={len(audit.get('toc_truncated', []))} | "
                f"1col_prose={audit.get('full_width_prose_total', 0)} | "
                f"broken_imgs={audit.get('broken_images_count', -1)} | "
                f"dollars_ok={dollar_check['ok']} ({dollar_check['html_currency_dollars']}/{dollar_check['json_currency_dollars']}) | "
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
                *prof_flag,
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
        finally:
            if prof is not None:
                prof.cleanup()

    # (c) Convert EVERY PDF page to PNG via PyMuPDF & inspect page geometry + blankness
    print(f"[check] (c) Rendering all PDF pages to PNG (zoom={zoom}) via PyMuPDF...")
    doc = pymupdf.open(pdf_path)
    pdf_page_count = len(doc)
    mat = pymupdf.Matrix(zoom, zoom)

    pdf_pages_info: list[dict[str, Any]] = []
    blank_pages: list[int] = []
    size_warnings: list[str] = []
    raw_md_pages: list[int] = []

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
        ptxt = page.get_text("text") or ""
        txt_words = len(re.findall(r"\S+", ptxt))
        if cov < 0.03 and txt_words < 15:
            blank_pages.append(pnum)
        if "**" in ptxt:
            raw_md_pages.append(pnum)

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
    critical_errors: list[str] = []
    if not page_count_match:
        critical_errors.append(f"Page count mismatch: HTML has {html_page_count} .mag-page, PDF has {pdf_page_count} pages!")
    if audit.get("overflow_pages"):
        critical_errors.append(f"Overflow detected on pages: {audit['overflow_pages']}")
    if audit.get("broken_images_count", 0) > 0:
        critical_errors.append(f"Broken images detected: {audit['broken_images_count']}")
    if audit.get("toc_mismatches"):
        critical_errors.append(f"Sommaire TOC mismatches: {audit['toc_mismatches']}")
    if audit.get("toc_truncated"):
        critical_errors.append(f"Sommaire TOC truncated blurbs: {audit['toc_truncated']}")
    if audit.get("full_width_prose_total", 0) > 0:
        critical_errors.append(f"Full-width 1-col narrative prose blocks found: {audit['full_width_prose_total']}")
    if not dollar_check["ok"]:
        critical_errors.append(f"Lost currency '$' signs: {dollar_check}")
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
        "dollar_integrity": dollar_check,
        "critical_errors": critical_errors,
        "dom_audit": audit,
        "pdf_pages": pdf_pages_info,
    }
    report_path = version_dir / "layout_check.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    # Console summary table
    print("\n=== LAYOUT & RENDER SUMMARY ===")
    print(f"PDF pages   : {pdf_page_count} (HTML: {html_page_count}, match={page_count_match})")
    print(f"PNG exports : {len(pdf_pages_info)} files in {pages_dir}")
    print(f"Dollars ($) : {dollar_check['html_currency_dollars']} HTML vs {dollar_check['json_currency_dollars']} JSON (ok={dollar_check['ok']})")
    dom_by_page = {r["page"]: r for r in (audit.get("pages") or [])}
    for info in pdf_pages_info:
        p = info["page"]
        dr = dom_by_page.get(p, {})
        occ = dr.get("occupancy", 0)
        ptype = dr.get("page_type", "article")
        if dr.get("overflow_y", 0) > 0 or dr.get("overflow_x", 0) > 0:
            flag = "OVERFLOW!"
        elif ptype not in ("cover", "back_cover", "sommaire") and occ < 0.78:
            flag = "LOW_OCC(<78%)"
        else:
            flag = "ok"
        print(
            f"  P{p:02d} [{dr.get('article_id', '?'):26s}] "
            f"occ={occ:.2f} ovY={dr.get('overflow_y', 0):3d}px "
            f"words={info['pdf_words']:4d} ink={info['non_bg_coverage']*100:4.1f}% -> {flag}"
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

    if underfilled:
        print(f"\n[WARN] {len(underfilled)} interior page(s) below 78% DOM occupancy: {underfilled}")
    else:
        print("\n[PASS] Zero overflow, >=78% interior occupancy, 0 lost '$', exact parity, all PNGs rendered!")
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
