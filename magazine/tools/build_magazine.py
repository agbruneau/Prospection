#!/usr/bin/env python3
"""
HORIZON AGENTIQUE — Editorial Magazine Builder (HTML + CSS)
Deterministic, kiosk-grade US Letter magazine generator with two-pass Chrome
headless measurement, zero-overflow auto-repair, and automatic TOC page sync.

Usage:
    python magazine/tools/build_magazine.py magazine/v1
    python magazine/tools/build_magazine.py magazine/v1 --no-chrome
"""

from __future__ import annotations

import argparse
import functools
import html
import http.server
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

# Exact US Letter at 96 DPI: 8.5in x 11in = 816px x 1056px
PAGE_W = 816
PAGE_H = 1056
BODY_W = 720        # 816 - 2*48px inline padding (per style_guide.md)
BODY_AVAIL_H = 928  # 1056 - top/bottom padding - header - footer
BODY_BUDGET_H = 898 # Safe packing target leaving breathing room


# ---------------------------------------------------------------------------
# Text & Inline Formatting Helpers
# ---------------------------------------------------------------------------

def esc(text: Any) -> str:
    if text is None:
        return ""
    return html.escape(str(text), quote=True)


def fmt_inline(text: Any) -> str:
    """Safely escape HTML and render minimal inline Markdown (***bold-italic***, **bold**, *italic*, `code`)."""
    s = esc(text)
    # Code spans first (protect their inner characters from italic/bold parsing)
    code_stash: list[str] = []
    def _stash_code(m: re.Match[str]) -> str:
        code_stash.append(f"<code>{m.group(1)}</code>")
        return f"\x00CODE{len(code_stash) - 1}\x00"
    s = re.sub(r"`([^`]+)`", _stash_code, s)

    # Bold+Italic (***text***) BEFORE bold and italic
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", s)
    # Bold (**text**) — allows nested *italic* inside bold
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    # Italic (*text*)
    s = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"<em>\1</em>", s)
    # Clean inline math superscripts like $p^n$ or p^n
    s = re.sub(r"\$([A-Za-z])\^([A-Za-z0-9]+)\$", r"<em>\1</em><sup>\2</sup>", s)
    s = re.sub(r"\b([pP])\^([nNkK0-9]+)\b", r"<em>\1</em><sup>\2</sup>", s)
    # Strip leftover stray LaTeX $ delimiters around short math like $95\%$
    s = re.sub(r"\$([^$]{1,24})\$", lambda m: m.group(1).replace(r"\%", "%"), s)
    # Restore code spans
    for idx, ch in enumerate(code_stash):
        s = s.replace(f"\x00CODE{idx}\x00", ch)
    # French Canadian non-breaking spaces before high punctuation & numeric units
    s = s.replace(" :", "&nbsp;:").replace(" ;", "&nbsp;;")
    s = s.replace(" !", "&nbsp;!").replace(" ?", "&nbsp;?")
    s = s.replace("« ", "«&nbsp;").replace(" »", "&nbsp;»")
    s = re.sub(r"(\d)\s+(%|G\$|M\$|\$|ms\b|min\b|pts?\b|ans?\b|h\b|j\b|jours?\b)", r"\1&nbsp;\2", s)
    return s


def word_count(text: Any) -> int:
    if not text:
        return 0
    return len(re.findall(r"\S+", str(text)))


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(text).lower()).strip("-")
    return s or "section"


def resolve_asset_rel(version_dir: Path, asset_id: str | None) -> tuple[str | None, str]:
    """Resolve an asset_id to a relative path from version_dir, plus asset kind ('png'|'svg'|'other')."""
    if not asset_id:
        return None, "none"
    raw = str(asset_id).strip().replace("\\", "/")
    fname = os.path.basename(raw)
    ext = Path(fname).suffix.lower()
    kind = "svg" if ext == ".svg" else ("img" if ext in {".png", ".jpg", ".jpeg", ".webp"} else "other")

    candidates = [
        raw,
        f"assets/illustrations/{fname}",
        f"assets/charts/{fname}",
        f"assets/{fname}",
    ]
    for rel in candidates:
        if (version_dir / rel).is_file():
            return rel, kind

    # Fallback: check v1/assets if building v2/v3 that shares assets
    v1_dir = version_dir.parent / "v1"
    if v1_dir != version_dir:
        for rel in candidates:
            if (v1_dir / rel).is_file():
                return f"../v1/{rel}", kind

    # Default expected path even if asset not yet generated
    default_sub = "assets/charts" if ext == ".svg" else "assets/illustrations"
    return f"{default_sub}/{fname}", kind


def classify_verified_tag(tag: str | None) -> str:
    """Return semantic badge class ('verified' | 'prospective' | 'mixed') per style_guide.md."""
    if not tag:
        return "verified"
    low = tag.lower()
    has_v = any(k in low for k in ("vérifi", "verifi", "20 déc", "2026", "état de l'art"))
    has_p = any(k in low for k in ("prospect", "2027", "2031", "scénario", "horizon"))
    if has_v and has_p:
        return "mixed"
    if has_p:
        return "prospective"
    return "verified"


def classify_sidebar_tone(tag: str | None) -> str:
    if not tag:
        return "teal"
    low = tag.lower()
    if any(k in low for k in ("attention", "alerte", "risque", "piège", "mur", "sécur")):
        return "alert"
    if any(k in low for k in ("prospect", "2031", "horizon", "scénario", "action")):
        return "copper"
    if any(k in low for k in ("cas vécu", "terrain", "repère", "mode d'emploi", "source", "rôle")):
        return "navy"
    return "teal"


def normalize_list_items(block: dict[str, Any], keys: tuple[str, ...]) -> list[Any]:
    for k in keys:
        val = block.get(k)
        if isinstance(val, list) and val:
            return val
    return []


# ---------------------------------------------------------------------------
# Editorial Block Renderers
# ---------------------------------------------------------------------------

class FigureCounter:
    def __init__(self) -> None:
        self.count = 0

    def next(self) -> int:
        self.count += 1
        return self.count


def render_prose_item(block: dict[str, Any]) -> str:
    btype = block.get("type", "paragraph")
    text = block.get("text") or block.get("body") or ""
    if btype == "lead_paragraph":
        return f'<p class="lead-paragraph" data-block-type="lead_paragraph">{fmt_inline(text)}</p>'
    if btype == "subhead":
        return f'<h2 class="article-subhead" data-block-type="subhead">{fmt_inline(text)}</h2>'
    if btype == "bullet_list" or btype == "list":
        items = normalize_list_items(block, ("items", "bullets", "points"))
        lis = "".join(f"<li>{fmt_inline(it)}</li>" for it in items)
        title = block.get("title")
        t_html = f'<h3 class="list-title">{fmt_inline(title)}</h3>' if title else ""
        return f'<div class="prose-list" data-block-type="list">{t_html}<ul>{lis}</ul></div>'
    return f'<p class="body-paragraph" data-block-type="paragraph">{fmt_inline(text)}</p>'


def render_pullquote(block: dict[str, Any], in_rail: bool = False) -> str:
    text = block.get("text") or ""
    attr = block.get("attribution") or block.get("source") or ""
    cls = "pullquote pullquote--rail" if in_rail else "pullquote pullquote--band"
    attr_html = f'<footer class="pullquote-attr">— {fmt_inline(attr)}</footer>' if attr else ""
    return (
        f'<blockquote class="{cls}" data-block-type="pullquote">'
        f'<span class="pullquote-mark" aria-hidden="true">«</span>'
        f'<p class="pullquote-text">{fmt_inline(text)}</p>'
        f'{attr_html}'
        f'</blockquote>'
    )


def render_stat_strip(block: dict[str, Any]) -> str:
    items = normalize_list_items(block, ("items", "stats", "metrics"))
    if not items:
        return ""
    variant = block.get("variant", "dark")  # 'dark' (#0D1B2A) or 'light' (#F1ECE2)
    cls = f"stat-strip stat-strip--{variant}"
    cols = min(max(len(items), 2), 4)
    cards = []
    for it in items:
        if isinstance(it, dict):
            val = it.get("value") or it.get("number") or ""
            lbl = it.get("label") or it.get("text") or ""
            note = it.get("source_note") or it.get("note") or it.get("source") or ""
        else:
            val, lbl, note = str(it), "", ""
        note_html = f'<span class="stat-note">{fmt_inline(note)}</span>' if note else ""
        cards.append(
            f'<div class="stat-item">'
            f'<div class="stat-value">{esc(val)}</div>'
            f'<div class="stat-label">{fmt_inline(lbl)}</div>'
            f'{note_html}'
            f'</div>'
        )
    title = block.get("title")
    title_html = f'<div class="ss-kicker">{fmt_inline(title)}</div>' if title else ""
    return (
        f'<aside class="{cls}" data-block-type="stat_strip" style="--stat-cols:{cols}">'
        f'{title_html}'
        f'<div class="stat-grid">{"".join(cards)}</div>'
        f'</aside>'
    )


def render_sidebar(block: dict[str, Any], in_rail: bool = False) -> str:
    tag = block.get("tag") or "EN CLAIR"
    title = block.get("title") or ""
    body = block.get("body") or block.get("text") or ""
    bullets = normalize_list_items(block, ("bullets", "items", "points"))
    tone = classify_sidebar_tone(tag)
    mode = "sidebar--rail" if in_rail else "sidebar--band"
    body_html = f'<p class="sidebar-body">{fmt_inline(body)}</p>' if body else ""
    bullets_html = ""
    if bullets:
        lis = []
        for b in bullets:
            if isinstance(b, dict):
                bt = b.get("title") or b.get("label") or b.get("role") or ""
                bd = b.get("text") or b.get("body") or b.get("description") or ""
                lis.append(f'<li><strong>{fmt_inline(bt)}</strong> — {fmt_inline(bd)}</li>' if bt else f'<li>{fmt_inline(bd)}</li>')
            else:
                lis.append(f"<li>{fmt_inline(b)}</li>")
        # If band sidebar has >= 4 short bullets, lay them out cleanly in 2 columns
        ul_cls = "sidebar-list sidebar-list--2col" if (not in_rail and len(bullets) >= 4) else "sidebar-list"
        bullets_html = f'<ul class="{ul_cls}">{"".join(lis)}</ul>'
    tag_html = f'<div class="sidebar-tag">{esc(tag)}</div>' if tag else ""
    title_html = f'<h3 class="sidebar-title">{fmt_inline(title)}</h3>' if title else ""
    return (
        f'<aside class="sidebar sidebar--{tone} {mode}" data-block-type="sidebar">'
        f'{tag_html}{title_html}{body_html}{bullets_html}'
        f'</aside>'
    )


def render_visual(
    block: dict[str, Any],
    version_dir: Path,
    fig_counter: FigureCounter,
    is_hero: bool = False,
) -> str:
    asset_id = block.get("asset_id") or block.get("src") or block.get("file") or ""
    rel_path, kind = resolve_asset_rel(version_dir, asset_id)
    title = block.get("title") or ""
    caption = block.get("caption") or ""
    source = block.get("source") or block.get("source_note") or ""
    layout = block.get("layout") or ("hero" if is_hero else "full")

    fig_num = fig_counter.next() if not is_hero else None
    is_svg = (kind == "svg") or str(asset_id).lower().endswith(".svg")

    if is_hero:
        fig_cls = "mag-visual mag-visual--hero"
    elif is_svg:
        fig_cls = f"mag-visual mag-visual--svg mag-visual--{slugify(layout)}"
    else:
        fig_cls = f"mag-visual mag-visual--art mag-visual--{slugify(layout)}"

    alt_text = title or caption or f"Visuel éditorial {asset_id}"

    # Render image/SVG cleanly via <img> so assets load reliably across HTTP & PDF and satisfy static checks
    media_html = (
        f'<div class="visual-frame">'
        f'<img src="{esc(rel_path)}" alt="{esc(alt_text)}" class="visual-img" loading="eager" decoding="sync">'
        f'</div>'
    )

    cap_parts = []
    if fig_num is not None and (title or caption):
        cap_parts.append(f'<span class="fig-num">FIG.&nbsp;{fig_num} —</span>')
    if title:
        cap_parts.append(f'<strong class="fig-title">{fmt_inline(title)}</strong>')
    if caption:
        sep = " · " if title else ""
        cap_parts.append(f'<span class="fig-desc">{sep}{fmt_inline(caption)}</span>')
    if source:
        cap_parts.append(f' <span class="fig-source">({fmt_inline(source)})</span>')

    figcaption = f'<figcaption class="visual-caption">{"".join(cap_parts)}</figcaption>' if cap_parts else ""
    return (
        f'<figure class="{fig_cls}" data-block-type="visual" data-asset="{esc(os.path.basename(str(asset_id)))}">'
        f'{media_html}{figcaption}'
        f'</figure>'
    )


def _cell_looks_numeric(val: str) -> bool:
    s = val.strip()
    if not s:
        return False
    return bool(re.match(r"^[~≈<>±+\-–—]?\d[\d\s,.%$€£kKmMbB/–\-x×+]*$", s))


def render_table_card(block: dict[str, Any]) -> str:
    title = block.get("title") or ""
    headers = block.get("headers") or block.get("columns") or []
    rows = block.get("rows") or []
    footnote = block.get("footnote") or block.get("note") or block.get("source") or ""

    # Detect numeric columns for clean monospace right-alignment
    num_cols: set[int] = set()
    if rows:
        for c_idx in range(len(headers)):
            col_vals = [str(r[c_idx]) for r in rows if isinstance(r, list) and c_idx < len(r)]
            if col_vals and sum(_cell_looks_numeric(v) for v in col_vals) >= max(1, int(0.6 * len(col_vals))):
                num_cols.add(c_idx)

    # Dense table class if many rows or columns
    dense_cls = " table-card--dense" if (len(rows) >= 7 or len(headers) >= 5) else ""

    thead_cells = []
    for idx, h in enumerate(headers):
        al = ' class="num-col"' if idx in num_cols else ""
        thead_cells.append(f"<th{al}>{fmt_inline(h)}</th>")
    thead = f"<thead><tr>{''.join(thead_cells)}</tr></thead>" if headers else ""

    tbody_rows = []
    for r in rows:
        if isinstance(r, dict):
            cells_data = [r.get(h, "") for h in headers] if headers else list(r.values())
        else:
            cells_data = list(r)
        tds = []
        for idx, val in enumerate(cells_data):
            cls_parts = []
            if idx == 0:
                cls_parts.append("first-col")
            if idx in num_cols:
                cls_parts.append("num-col")
            cls_attr = f' class="{" ".join(cls_parts)}"' if cls_parts else ""
            tds.append(f"<td{cls_attr}>{fmt_inline(val)}</td>")
        tbody_rows.append(f"<tr>{''.join(tds)}</tr>")

    title_html = f'<div class="table-card-head"><h3 class="table-card-title">{fmt_inline(title)}</h3></div>' if title else ""
    foot_html = f'<div class="table-card-foot">{fmt_inline(footnote)}</div>' if footnote else ""
    return (
        f'<div class="table-card{dense_cls}" data-block-type="table_card">'
        f'{title_html}'
        f'<table class="editorial-table">{thead}<tbody>{"".join(tbody_rows)}</tbody></table>'
        f'{foot_html}'
        f'</div>'
    )


def render_timeline(block: dict[str, Any]) -> str:
    title = block.get("title") or ""
    items = normalize_list_items(block, ("items", "events", "steps", "milestones", "horizons"))
    if not items:
        return ""
    horizontal = len(items) <= 4
    cls = "timeline timeline--horiz" if horizontal else "timeline timeline--vert"
    nodes = []
    for it in items:
        if isinstance(it, dict):
            date = it.get("date") or it.get("period") or it.get("year") or it.get("horizon") or ""
            label = it.get("title") or it.get("label") or it.get("event") or ""
            desc = it.get("description") or it.get("text") or it.get("detail") or it.get("body") or ""
            tag = it.get("tag") or it.get("region") or it.get("status") or ""
        else:
            date, label, desc, tag = "", str(it), "", ""
        tag_html = f'<span class="tl-tag">{esc(tag)}</span>' if tag else ""
        nodes.append(
            f'<div class="tl-item">'
            f'<div class="tl-marker"><span class="tl-dot"></span><span class="tl-date">{esc(date)}</span>{tag_html}</div>'
            f'<div class="tl-content">'
            f'<div class="tl-label">{fmt_inline(label)}</div>'
            f'<p class="tl-desc">{fmt_inline(desc)}</p>'
            f'</div>'
            f'</div>'
        )
    title_html = f'<h3 class="timeline-title">{fmt_inline(title)}</h3>' if title else ""
    return (
        f'<div class="{cls}" data-block-type="timeline" style="--tl-count:{len(items)}">'
        f'{title_html}'
        f'<div class="tl-track">{"".join(nodes)}</div>'
        f'</div>'
    )


def render_takeaway_box(block: dict[str, Any], in_rail: bool = False) -> str:
    title = block.get("title") or "À retenir"
    points = normalize_list_items(block, ("points", "items", "bullets"))
    body = block.get("body") or block.get("text") or ""
    mode = "takeaway-box--rail" if in_rail else "takeaway-box--band"
    lis = []
    for idx, pt in enumerate(points, 1):
        if isinstance(pt, dict):
            lbl = pt.get("title") or pt.get("label") or ""
            txt = pt.get("text") or pt.get("body") or ""
            content = f"<strong>{fmt_inline(lbl)}</strong> — {fmt_inline(txt)}" if lbl else fmt_inline(txt)
        else:
            content = fmt_inline(pt)
        lis.append(f'<li><span class="tk-num">{idx:02d}</span><span class="tk-pt">{content}</span></li>')
    body_html = f'<p class="tk-intro">{fmt_inline(body)}</p>' if body else ""
    ul_cls = "tk-list tk-list--2col" if (not in_rail and len(points) >= 4) else "tk-list"
    return (
        f'<aside class="takeaway-box {mode}" data-block-type="takeaway_box">'
        f'<div class="tk-head"><span class="tk-badge">SYNTHÈSE</span><h3 class="tk-title">{fmt_inline(title)}</h3></div>'
        f'{body_html}'
        f'<ol class="{ul_cls}">{"".join(lis)}</ol>'
        f'</aside>'
    )


def render_cards(block: dict[str, Any]) -> str:
    title = block.get("title") or ""
    items = normalize_list_items(block, ("items", "cards", "entries"))
    if not items:
        return ""
    cols = 3 if (len(items) in {3, 6, 9, 12}) else 2
    cards_html = []
    for it in items:
        if isinstance(it, dict):
            tag = it.get("tag") or it.get("kicker") or it.get("role") or it.get("horizon") or ""
            ctitle = it.get("title") or it.get("name") or it.get("term") or ""
            body = it.get("body") or it.get("text") or it.get("description") or it.get("definition") or ""
            meta = it.get("meta") or it.get("metric") or it.get("impact") or ""
        else:
            tag, ctitle, body, meta = "", "", str(it), ""
        tag_html = f'<div class="ed-card-tag">{esc(tag)}</div>' if tag else ""
        title_c = f'<h4 class="ed-card-title">{fmt_inline(ctitle)}</h4>' if ctitle else ""
        meta_html = f'<div class="ed-card-meta">{fmt_inline(meta)}</div>' if meta else ""
        cards_html.append(
            f'<div class="ed-card">{tag_html}{title_c}<p class="ed-card-body">{fmt_inline(body)}</p>{meta_html}</div>'
        )
    hdr = f'<h3 class="cards-section-title">{fmt_inline(title)}</h3>' if title else ""
    return (
        f'<div class="ed-cards-wrap" data-block-type="cards" style="--card-cols:{cols}">'
        f'{hdr}<div class="ed-cards-grid">{"".join(cards_html)}</div>'
        f'</div>'
    )


def render_glossary(block: dict[str, Any]) -> str:
    title = block.get("title") or ""
    items = normalize_list_items(block, ("items", "terms", "entries"))
    if not items:
        return ""
    cols = 3 if len(items) >= 14 else 2
    entries = []
    for it in items:
        if isinstance(it, dict):
            term = it.get("term") or it.get("title") or it.get("name") or ""
            defn = it.get("definition") or it.get("text") or it.get("body") or ""
        elif isinstance(it, list) and len(it) >= 2:
            term, defn = str(it[0]), str(it[1])
        else:
            term, defn = "", str(it)
        entries.append(
            f'<div class="gloss-entry">'
            f'<dt class="gloss-term">{fmt_inline(term)}</dt>'
            f'<dd class="gloss-def">{fmt_inline(defn)}</dd>'
            f'</div>'
        )
    hdr = f'<h3 class="gloss-title">{fmt_inline(title)}</h3>' if title else ""
    return (
        f'<div class="glossary-block" data-block-type="glossary" style="--gloss-cols:{cols}">'
        f'{hdr}<dl class="glossary-grid">{"".join(entries)}</dl>'
        f'</div>'
    )


def render_any_band(block: dict[str, Any], version_dir: Path, fig_counter: FigureCounter) -> str:
    btype = block.get("type", "paragraph")
    if btype == "stat_strip":
        return render_stat_strip(block)
    if btype == "visual":
        return render_visual(block, version_dir, fig_counter, is_hero=False)
    if btype == "table_card":
        # Auto-upgrade 2-column 12+ row glossary tables into crisp lexicon grids!
        rows = block.get("rows") or []
        headers = block.get("headers") or []
        title_low = str(block.get("title") or "").lower()
        if len(headers) == 2 and len(rows) >= 12 and ("glossaire" in title_low or "mots clés" in title_low or "lexique" in title_low):
            return render_glossary({
                "title": block.get("title"),
                "items": [{"term": r[0], "definition": r[1]} for r in rows if len(r) >= 2],
            })
        return render_table_card(block)
    if btype == "timeline":
        return render_timeline(block)
    if btype == "takeaway_box":
        return render_takeaway_box(block, in_rail=False)
    if btype == "sidebar":
        return render_sidebar(block, in_rail=False)
    if btype == "pullquote":
        return render_pullquote(block, in_rail=False)
    if btype == "glossary":
        return render_glossary(block)
    if btype in {"cards", "card_grid", "scenarios", "roles"}:
        return render_cards(block)
    return render_prose_item(block)


# ---------------------------------------------------------------------------
# Editorial Units & Layout Composition
# ---------------------------------------------------------------------------

PROSE_TYPES = {"lead_paragraph", "paragraph", "subhead", "list", "bullet_list"}
RAIL_TYPES = {"sidebar", "pullquote"}


@dataclass
class FlowUnit:
    uid: str
    kind: str  # "prose_item" | "band" | "split"
    html: str = ""
    block: dict[str, Any] = field(default_factory=dict)
    prose_blocks: list[dict[str, Any]] = field(default_factory=list)
    rail_block: dict[str, Any] | None = None
    rail_side: str = "right"
    est_height: float = 100.0
    col_height: float = 60.0  # height at single prose column width (348px)
    can_keep_with_next: bool = False


def sidebar_fits_rail(block: dict[str, Any]) -> bool:
    if block.get("type") == "pullquote":
        return word_count(block.get("text")) <= 65
    if block.get("type") == "sidebar":
        w = word_count(block.get("body") or block.get("text"))
        bullets = normalize_list_items(block, ("bullets", "items", "points"))
        bw = sum(word_count(b if isinstance(b, str) else json.dumps(b, ensure_ascii=False)) for b in bullets)
        return (w + bw) <= 135 and len(bullets) <= 5
    return False


def build_article_units(
    article: dict[str, Any],
    version_dir: Path,
    fig_counter: FigureCounter,
) -> tuple[dict[str, Any] | None, list[FlowUnit]]:
    """
    Separate optional hero lead_visual from body blocks and compose rich editorial units
    (grouping subhead+paragraph so subheads never orphan, and pairing eligible sidebars/pullquotes
    with adjacent prose into asymmetric magazine spreads).
    """
    art_id = article.get("id", "article")
    raw_blocks = list(article.get("blocks") or [])
    lead_vis = article.get("lead_visual")

    # Normalize lead_visual into a visual block dict if provided
    hero_block: dict[str, Any] | None = None
    if isinstance(lead_vis, str) and lead_vis.strip():
        hero_block = {"type": "visual", "asset_id": lead_vis.strip(), "layout": "hero"}
    elif isinstance(lead_vis, dict) and lead_vis.get("asset_id"):
        hero_block = {**lead_vis, "type": "visual", "layout": "hero"}

    # Deduplicate if the exact same hero asset also appears as first visual block
    if hero_block and raw_blocks:
        hero_name = os.path.basename(str(hero_block["asset_id"]))
        deduped = []
        for b in raw_blocks:
            if b.get("type") == "visual" and os.path.basename(str(b.get("asset_id", ""))) == hero_name:
                # Copy title/caption onto hero_block if hero lacked them
                if not hero_block.get("title") and b.get("title"):
                    hero_block["title"] = b["title"]
                if not hero_block.get("caption") and b.get("caption"):
                    hero_block["caption"] = b["caption"]
                continue
            deduped.append(b)
        raw_blocks = deduped
    elif not hero_block and raw_blocks:
        # If first block (or second block right after lead_paragraph) is an art_*.png illustration,
        # promote it to hero visual for true magazine opening impact!
        if raw_blocks[0].get("type") == "visual" and str(raw_blocks[0].get("asset_id", "")).startswith("art_"):
            hero_block = {**raw_blocks.pop(0), "layout": "hero"}

    units: list[FlowUnit] = []
    idx = 0
    rail_flip = 0
    u_counter = 0

    while idx < len(raw_blocks):
        b = raw_blocks[idx]
        btype = b.get("type", "paragraph")

        # Check for asymmetric split opportunity:
        # Case A: rail block preceded by 1..2 prose blocks already emitted? Better: lookahead!
        # Lookahead: if we see 1..3 prose blocks immediately followed by a rail-eligible sidebar/pullquote
        # (and not starting with a band), pair 2..3 prose blocks alongside the rail!
        if btype in PROSE_TYPES:
            # Look ahead up to 3 prose blocks to see if a rail-eligible block follows right after
            look = idx
            prose_run = []
            words_acc = 0
            while look < len(raw_blocks) and raw_blocks[look].get("type") in PROSE_TYPES and len(prose_run) < 3:
                nb = raw_blocks[look]
                nw = word_count(nb.get("text") or nb.get("body"))
                if prose_run and words_acc + nw > 210:
                    break
                prose_run.append(nb)
                words_acc += nw
                look += 1

            # Don't leave a dangling subhead at the end of prose_run
            while prose_run and prose_run[-1].get("type") == "subhead":
                prose_run.pop()
                look -= 1

            # Don't leave a lone lead_paragraph stranded in 1-col right before a split!
            prev_is_lone_lead = (
                len(units) >= 1
                and units[-1].kind == "prose_item"
                and (len(units) == 1 or units[-2].kind != "prose_item")
                and any(pb.get("type") == "lead_paragraph" for pb in units[-1].prose_blocks)
            )
            if (
                not prev_is_lone_lead
                and prose_run
                and words_acc >= 55
                and look < len(raw_blocks)
                and raw_blocks[look].get("type") in RAIL_TYPES
                and sidebar_fits_rail(raw_blocks[look])
            ):
                rail_b = raw_blocks[look]
                side = "right" if (rail_flip % 2 == 0) else "left"
                rail_flip += 1
                u_counter += 1
                units.append(
                    FlowUnit(
                        uid=f"{art_id}_u{u_counter}",
                        kind="split",
                        prose_blocks=prose_run,
                        rail_block=rail_b,
                        rail_side=side,
                        html=render_split_unit(prose_run, rail_b, side),
                    )
                )
                idx = look + 1
                continue

            # Otherwise emit atomic prose unit (gluing subhead + next paragraph so subhead never orphans!)
            if btype == "subhead" and idx + 1 < len(raw_blocks) and raw_blocks[idx + 1].get("type") in PROSE_TYPES:
                pair = [b, raw_blocks[idx + 1]]
                u_counter += 1
                units.append(
                    FlowUnit(
                        uid=f"{art_id}_u{u_counter}",
                        kind="prose_item",
                        prose_blocks=pair,
                        html="".join(render_prose_item(x) for x in pair),
                    )
                )
                idx += 2
                continue

            u_counter += 1
            units.append(
                FlowUnit(
                    uid=f"{art_id}_u{u_counter}",
                    kind="prose_item",
                    prose_blocks=[b],
                    html=render_prose_item(b),
                )
            )
            idx += 1
            continue

        # Case B: rail-eligible block followed immediately by 1..3 prose blocks
        if btype in RAIL_TYPES and sidebar_fits_rail(b):
            look = idx + 1
            prose_run = []
            words_acc = 0
            while look < len(raw_blocks) and raw_blocks[look].get("type") in PROSE_TYPES and len(prose_run) < 3:
                nb = raw_blocks[look]
                nw = word_count(nb.get("text") or nb.get("body"))
                if prose_run and words_acc + nw > 210:
                    break
                prose_run.append(nb)
                words_acc += nw
                look += 1
            while prose_run and prose_run[-1].get("type") == "subhead":
                prose_run.pop()
                look -= 1

            if prose_run and words_acc >= 55:
                side = "right" if (rail_flip % 2 == 0) else "left"
                rail_flip += 1
                u_counter += 1
                units.append(
                    FlowUnit(
                        uid=f"{art_id}_u{u_counter}",
                        kind="split",
                        prose_blocks=prose_run,
                        rail_block=b,
                        rail_side=side,
                        html=render_split_unit(prose_run, b, side),
                    )
                )
                idx = look
                continue

        # Default: full-width band
        u_counter += 1
        units.append(
            FlowUnit(
                uid=f"{art_id}_u{u_counter}",
                kind="band",
                block=b,
                html=render_any_band(b, version_dir, fig_counter),
            )
        )
        idx += 1

    return hero_block, units


def render_split_unit(prose_blocks: list[dict[str, Any]], rail_block: dict[str, Any], side: str) -> str:
    prose_html = "".join(render_prose_item(p) for p in prose_blocks)
    if rail_block.get("type") == "pullquote":
        rail_html = render_pullquote(rail_block, in_rail=True)
    else:
        rail_html = render_sidebar(rail_block, in_rail=True)
    cls = f"editorial-split editorial-split--rail-{side}"
    if side == "left":
        return f'<div class="{cls}"><div class="split-rail">{rail_html}</div><div class="split-main">{prose_html}</div></div>'
    return f'<div class="{cls}"><div class="split-main">{prose_html}</div><div class="split-rail">{rail_html}</div></div>'


def render_article_opener(
    article: dict[str, Any],
    hero_block: dict[str, Any] | None,
    version_dir: Path,
    fig_counter: FigureCounter,
    compact_header: bool = False,
) -> str:
    section = article.get("section") or "DOSSIER"
    kicker = article.get("kicker") or section
    title = article.get("title") or ""
    deck = article.get("deck") or ""
    reading_time = article.get("reading_time") or ""
    verified_tag = article.get("verified_tag") or ""
    v_cls = classify_verified_tag(verified_tag)

    meta_pills = []
    if verified_tag:
        meta_pills.append(f'<span class="meta-pill meta-pill--{v_cls}">{esc(verified_tag)}</span>')
    if reading_time:
        meta_pills.append(f'<span class="meta-pill meta-pill--time">Lecture&nbsp;: {esc(reading_time)}</span>')

    meta_html = f'<div class="article-meta-bar">{"".join(meta_pills)}</div>' if meta_pills else ""
    deck_html = f'<p class="article-deck">{fmt_inline(deck)}</p>' if deck else ""
    hero_html = render_visual(hero_block, version_dir, fig_counter, is_hero=True) if hero_block else ""
    hdr_cls = "article-opener article-opener--compact" if compact_header else "article-opener"

    return (
        f'<div class="{hdr_cls}">'
        f'<div class="opener-top-row">'
        f'<span class="article-kicker">{esc(kicker)}</span>'
        f'{meta_html}'
        f'</div>'
        f'<h1 class="article-title">{fmt_inline(title)}</h1>'
        f'{deck_html}'
        f'<hr class="opener-rule" aria-hidden="true">'
        f'{hero_html}'
        f'</div>'
    )


def render_flow_sequence(units: list[FlowUnit]) -> str:
    """Render a page's sequence of FlowUnits, wrapping contiguous prose_items in a balanced 2-col grid."""
    out: list[str] = []
    prose_buf: list[FlowUnit] = []

    def flush_prose() -> None:
        if not prose_buf:
            return
        total_words = sum(
            sum(word_count(b.get("text") or b.get("body")) for b in u.prose_blocks)
            for u in prose_buf
        )
        inner = "".join(u.html for u in prose_buf)
        # Only use 2-column prose when there are >= 2 actual paragraphs (or >= 115 words)
        # so a subhead + 1 short paragraph never leaves an ugly 1-line orphan in column 2!
        para_count = sum(
            1 for u in prose_buf for b in u.prose_blocks
            if b.get("type", "paragraph") in {"lead_paragraph", "paragraph"}
        )
        if para_count >= 2 or total_words >= 115:
            out.append(f'<div class="prose-2col">{inner}</div>')
        else:
            out.append(f'<div class="prose-1col">{inner}</div>')
        prose_buf.clear()

    for u in units:
        if u.kind == "prose_item":
            prose_buf.append(u)
        else:
            flush_prose()
            out.append(u.html)
    flush_prose()
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Special Page Renderers: Cover, Sommaire, Back Cover
# ---------------------------------------------------------------------------

def render_cover_page(meta: dict[str, Any], cover: dict[str, Any], version_dir: Path) -> str:
    mag_title = meta.get("title") or "HORIZON AGENTIQUE"
    issue_line = meta.get("issue_line") or "HORS-SÉRIE • DÉCEMBRE 2026 • PROSPECTIVE 2027–2031"
    subtitle = meta.get("subtitle") or ""
    edition_note = meta.get("edition_note") or "Ancrage Canada / Québec • Données vérifiées au 20 décembre 2026"

    kicker = cover.get("kicker") or "DOSSIER SPÉCIAL"
    headline = cover.get("headline") or "La finance à l'ère des systèmes autonomes"
    subhead = cover.get("subhead") or subtitle
    asset_id = cover.get("asset_id") or "cover_hero.png"
    rel_img, _ = resolve_asset_rel(version_dir, asset_id)
    coverlines = cover.get("coverlines") or []

    cl_html = []
    for cl in coverlines[:4]:
        if isinstance(cl, dict):
            tag = cl.get("tag") or ""
            txt = cl.get("text") or ""
        else:
            tag, txt = "DOSSIER", str(cl)
        cl_html.append(
            f'<div class="coverline-card">'
            f'<span class="coverline-tag">{esc(tag)}</span>'
            f'<p class="coverline-text">{fmt_inline(txt)}</p>'
            f'</div>'
        )

    # Subtle stylized barcode SVG (editorial magazine authenticity, zero clutter)
    barcode_svg = (
        '<svg class="cover-barcode" viewBox="0 0 108 32" width="108" height="32" aria-hidden="true">'
        '<rect x="0" y="0" width="108" height="32" rx="2" fill="rgba(250,248,244,0.92)"/>'
        '<g fill="#0D1B2A">'
        '<rect x="6" y="4" width="2" height="19"/><rect x="10" y="4" width="1" height="19"/>'
        '<rect x="13" y="4" width="3" height="19"/><rect x="18" y="4" width="1" height="19"/>'
        '<rect x="21" y="4" width="2" height="19"/><rect x="25" y="4" width="4" height="19"/>'
        '<rect x="31" y="4" width="1" height="19"/><rect x="34" y="4" width="2" height="19"/>'
        '<rect x="38" y="4" width="3" height="19"/><rect x="43" y="4" width="1" height="19"/>'
        '<rect x="46" y="4" width="2" height="19"/><rect x="50" y="4" width="1" height="19"/>'
        '<rect x="53" y="4" width="3" height="19"/><rect x="58" y="4" width="2" height="19"/>'
        '<rect x="62" y="4" width="1" height="19"/><rect x="65" y="4" width="4" height="19"/>'
        '<rect x="71" y="4" width="1" height="19"/><rect x="74" y="4" width="2" height="19"/>'
        '<rect x="78" y="4" width="3" height="19"/><rect x="83" y="4" width="1" height="19"/>'
        '<rect x="86" y="4" width="2" height="19"/><rect x="90" y="4" width="3" height="19"/>'
        '<rect x="95" y="4" width="1" height="19"/><rect x="99" y="4" width="2" height="19"/>'
        '</g>'
        '<text x="54" y="29.5" text-anchor="middle" font-family="JetBrains Mono, Consolas, monospace" '
        'font-size="6.2" font-weight="600" fill="#0D1B2A" letter-spacing="1.2">HS-2026-12 · QC/CA</text>'
        '</svg>'
    )

    return f'''<section class="mag-page page-cover" id="page-01" data-page="1" data-article-id="cover" data-page-type="cover">
  <img src="{esc(rel_img)}" alt="Couverture {esc(mag_title)}" class="cover-bg-img" loading="eager" decoding="sync">
  <div class="cover-scrim" aria-hidden="true"></div>
  <div class="cover-content">
    <header class="cover-top">
      <div class="cover-issue-strip">
        <span class="cover-issue-line">{esc(issue_line)}</span>
        <span class="cover-edition-pill">CANADA · QUÉBEC · MONDE</span>
      </div>
      <div class="cover-masthead-wrap">
        <div class="cover-masthead">{esc(mag_title)}</div>
        <div class="cover-masthead-rule" aria-hidden="true"></div>
        <div class="cover-masthead-sub">{fmt_inline(subtitle)}</div>
      </div>
    </header>
    <div class="cover-spacer"></div>
    <div class="cover-bottom">
      <div class="cover-hero-text">
        <div class="cover-kicker">{esc(kicker)}</div>
        <h1 class="cover-headline">{fmt_inline(headline)}</h1>
        <p class="cover-subhead">{fmt_inline(subhead)}</p>
      </div>
      <div class="coverlines-grid">
        {"".join(cl_html)}
      </div>
      <footer class="cover-foot">
        <div class="cover-provenance">{fmt_inline(edition_note)}</div>
        {barcode_svg}
      </footer>
    </div>
  </div>
</section>'''


def render_sommaire_page(
    page_num: int,
    sommaire_article: dict[str, Any] | None,
    all_articles: list[dict[str, Any]],
    page_map: dict[str, int],
    meta: dict[str, Any],
    total_pages: int,
) -> str:
    """Render synchronized Table of Contents page using exact final page numbers."""
    # Group articles by major magazine part
    groups = [
        ("I", "Ouverture & Fondations technologiques", "part1_tech"),
        ("II", "Terrains sectoriels — Finance & Assurance", "part2_sectors"),
        ("III", "Gouvernance, Économie & Prospective 2031", "part3_strategy"),
    ]

    # Collect optional extra teaser/sidebar blocks from the sommaire article JSON
    sidebars = []
    lead_note = ""
    if sommaire_article:
        lead_note = sommaire_article.get("deck") or ""
        for b in sommaire_article.get("blocks") or []:
            bt = b.get("type")
            if bt == "sidebar":
                sidebars.append(render_sidebar(b, in_rail=True))
            elif bt == "takeaway_box":
                sidebars.append(render_takeaway_box(b, in_rail=True))
            elif bt == "lead_paragraph" and not lead_note:
                lead_note = b.get("text") or ""

    groups_html = []
    for numeral, gtitle, part_key in groups:
        part_arts = [
            a for a in all_articles
            if a.get("_part") == part_key and a.get("id") not in {"cover", "sommaire"}
        ]
        if not part_arts:
            continue
        rows = []
        for a in part_arts:
            aid = a.get("id", "")
            pno = page_map.get(aid, 0)
            pno_str = f"{pno:02d}" if pno else "--"
            kicker = a.get("kicker") or a.get("section") or ""
            atitle = a.get("title") or ""
            adeck = a.get("deck") or ""
            # Concise single-line teaser for crisp Sommaire fit
            if len(adeck) > 96:
                adeck = adeck[:93].rsplit(" ", 1)[0] + "…"
            vtag = a.get("verified_tag") or ""
            vcls = classify_verified_tag(vtag)
            dot = f'<span class="toc-dot toc-dot--{vcls}" title="{esc(vtag)}"></span>' if vtag else ""
            rows.append(
                f'<a class="toc-entry" href="#page-{pno_str}">'
                f'<span class="toc-folio">{pno_str}</span>'
                f'<span class="toc-info">'
                f'<span class="toc-kicker">{dot}{esc(kicker)}</span>'
                f'<span class="toc-art-title">{fmt_inline(atitle)}</span>'
                f'<span class="toc-art-deck">{fmt_inline(adeck)}</span>'
                f'</span>'
                f'</a>'
            )
        groups_html.append(
            f'<div class="toc-group">'
            f'<div class="toc-group-head"><span class="toc-roman">{numeral}</span><h2 class="toc-group-title">{esc(gtitle)}</h2></div>'
            f'<div class="toc-list">{"".join(rows)}</div>'
            f'</div>'
        )

    # Include back cover reference in group III footer note
    bc_page = page_map.get("back_cover", total_pages)
    groups_html.append(
        f'<div class="toc-back-ref">'
        f'<a href="#page-{bc_page:02d}"><span class="toc-folio-sm">{bc_page:02d}</span> '
        f'<strong>Quatrième de couverture</strong> — Les 5 vérités à garder sur votre bureau &amp; colophon</a>'
        f'</div>'
    )

    rail_content = "".join(sidebars[:2])
    if not rail_content:
        rail_content = (
            '<aside class="sidebar sidebar--navy sidebar--rail" data-block-type="sidebar">'
            '<div class="sidebar-tag">PARCOURS DE LECTURE</div>'
            '<h3 class="sidebar-title">Comment lire ce hors-série</h3>'
            '<ul class="sidebar-list">'
            '<li><strong>Direction générale</strong> — Édito, Économie FinOps et Scénarios 2031.</li>'
            '<li><strong>Technologie &amp; Architecture</strong> — Taxonomie L0–L5 et Dossier Protocoles.</li>'
            '<li><strong>Risques &amp; Conformité</strong> — Réglementation 1er mai 2027 et Défense 6 couches.</li>'
            '<li><strong>Lignes d\'affaires</strong> — Banque, Patrimoine, Vie/Collectif et IARD.</li>'
            '</ul></aside>'
        )

    # Legend box explaining the semantic color boundary (verified vs prospective)
    legend_box = (
        '<div class="toc-legend">'
        '<div class="toc-legend-title">Repères probatoires</div>'
        '<div class="toc-legend-row"><span class="toc-dot toc-dot--verified"></span><span>État de l\'art vérifié ≤ 20 déc. 2026</span></div>'
        '<div class="toc-legend-row"><span class="toc-dot toc-dot--prospective"></span><span>Prospective &amp; scénarios 2027–2031</span></div>'
        '<div class="toc-legend-row"><span class="toc-dot toc-dot--mixed"></span><span>Double lecture vérifié + prospectif</span></div>'
        '</div>'
    )

    header_html = render_running_header(meta, "SOMMAIRE")
    footer_html = render_running_footer(meta, page_num)

    return f'''<section class="mag-page page-interior page-sommaire" id="page-{page_num:02d}" data-page="{page_num}" data-article-id="sommaire" data-page-type="sommaire">
  {header_html}
  <div class="page-body">
    <div class="sommaire-banner">
      <div class="sommaire-kicker">NUMÉRO HORS-SÉRIE • {total_pages} PAGES</div>
      <h1 class="sommaire-title">Sommaire</h1>
      {f'<p class="sommaire-deck">{fmt_inline(lead_note)}</p>' if lead_note else ''}
    </div>
    <div class="sommaire-grid">
      <div class="sommaire-main">
        {"".join(groups_html)}
      </div>
      <div class="sommaire-rail">
        {rail_content}
        {legend_box}
      </div>
    </div>
  </div>
  {footer_html}
</section>'''


def render_back_cover_page(
    page_num: int,
    meta: dict[str, Any],
    back_cover: dict[str, Any],
) -> str:
    mag_title = meta.get("title") or "HORIZON AGENTIQUE"
    issue_line = meta.get("issue_line") or "HORS-SÉRIE • DÉCEMBRE 2026 • PROSPECTIVE 2027–2031"
    kicker = back_cover.get("kicker") or "SYNTHÈSE EXÉCUTIVE • À GARDER SUR VOTRE BUREAU"
    headline = back_cover.get("headline") or "Les 5 vérités de la finance agentique"
    intro = back_cover.get("intro") or back_cover.get("subhead") or ""
    truths = back_cover.get("truths") or back_cover.get("points") or []
    colophon = back_cover.get("colophon") or meta.get("edition_note") or ""

    truth_cards = []
    for idx, t in enumerate(truths[:6], 1):
        if isinstance(t, dict):
            tt = t.get("title") or t.get("label") or ""
            tb = t.get("text") or t.get("body") or ""
            inner = f'<strong class="bc-truth-title">{fmt_inline(tt)}</strong><p class="bc-truth-body">{fmt_inline(tb)}</p>' if tt else f'<p class="bc-truth-body">{fmt_inline(tb)}</p>'
        else:
            inner = f'<p class="bc-truth-body">{fmt_inline(t)}</p>'
        truth_cards.append(
            f'<div class="bc-truth-item">'
            f'<div class="bc-truth-num">{idx:02d}</div>'
            f'<div class="bc-truth-copy">{inner}</div>'
            f'</div>'
        )

    # Geometric architectural motif in subtle gold lines
    deco_svg = (
        '<svg class="bc-geo ui-icon" viewBox="0 0 816 1056" preserveAspectRatio="none" aria-hidden="true">'
        '<line x1="48" y1="48" x2="768" y2="48" stroke="#D4A24C" stroke-opacity="0.35" stroke-width="1"/>'
        '<line x1="48" y1="1008" x2="768" y2="1008" stroke="#D4A24C" stroke-opacity="0.35" stroke-width="1"/>'
        '<circle cx="710" cy="145" r="88" fill="none" stroke="#D4A24C" stroke-opacity="0.16" stroke-width="1"/>'
        '<circle cx="710" cy="145" r="54" fill="none" stroke="#1D6F78" stroke-opacity="0.28" stroke-width="1"/>'
        '<line x1="622" y1="145" x2="798" y2="145" stroke="#D4A24C" stroke-opacity="0.14" stroke-width="1"/>'
        '</svg>'
    )

    intro_html = f'<p class="bc-intro">{fmt_inline(intro)}</p>' if intro else ""
    return f'''<section class="mag-page page-back-cover" id="page-{page_num:02d}" data-page="{page_num}" data-article-id="back_cover" data-page-type="back_cover">
  {deco_svg}
  <div class="bc-inner">
    <div class="bc-top">
      <div class="bc-brand-row">
        <span class="bc-wordmark">{esc(mag_title)}</span>
        <span class="bc-issue">{esc(issue_line)}</span>
      </div>
      <div class="bc-kicker">{esc(kicker)}</div>
      <h1 class="bc-headline">{fmt_inline(headline)}</h1>
      {intro_html}
    </div>
    <div class="bc-truths">
      {"".join(truth_cards)}
    </div>
    <footer class="bc-colophon">
      <div class="bc-colophon-rule"></div>
      <div class="bc-colophon-grid">
        <div class="bc-colophon-text">{fmt_inline(colophon)}</div>
        <div class="bc-colophon-stamp">DÉC. 2026<br><span>ÉDITION SPÉCIALE</span></div>
      </div>
    </footer>
  </div>
</section>'''


def render_running_header(meta: dict[str, Any], section_label: str) -> str:
    mag_title = meta.get("title") or "HORIZON AGENTIQUE"
    return (
        f'<header class="page-header">'
        f'<span class="rh-brand">{esc(mag_title)}</span>'
        f'<span class="rh-section">{esc(section_label)}</span>'
        f'</header>'
    )


def render_running_footer(meta: dict[str, Any], page_num: int) -> str:
    return (
        f'<footer class="page-footer">'
        f'<span class="rf-meta">Hors-Série Décembre 2026 • Prospective 2027–2031</span>'
        f'<span class="rf-folio">{page_num:02d}</span>'
        f'</footer>'
    )


# ---------------------------------------------------------------------------
# Chrome Headless Measurement & Audit Infrastructure
# ---------------------------------------------------------------------------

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


def run_chrome_dump_dom(url: str, timeout: int = 45, budget_ms: int = 7000) -> str:
    cmd = [
        CHROME_PATH,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--disable-extensions",
        f"--virtual-time-budget={budget_ms}",
        "--dump-dom",
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if res.returncode != 0 and not res.stdout:
        raise RuntimeError(f"Chrome --dump-dom failed ({res.returncode}): {res.stderr[:400]}")
    return res.stdout


def extract_json_script(dom: str, script_id: str) -> dict[str, Any] | None:
    pattern = rf'<script[^>]*id="{re.escape(script_id)}"[^>]*>(.*?)</script>'
    m = re.search(pattern, dom, flags=re.S)
    if not m:
        return None
    raw = html.unescape(m.group(1)).strip()
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return None


def measure_units_in_chrome(
    version_dir: Path,
    css_rel: str,
    openers: dict[str, str],
    all_units: list[FlowUnit],
) -> dict[str, float]:
    """
    Render every article opener and FlowUnit into a single temporary measurement HTML page
    at exact US Letter interior column widths (720px full & 348px single-column prose),
    then extract exact rendered heights from Chrome headless after fonts & images load.
    """
    if not Path(CHROME_PATH).is_file():
        return {}

    samples: list[str] = []
    for aid, oh in openers.items():
        samples.append(f'<div class="m-box m-full" data-mid="opener:{esc(aid)}">{oh}</div>')
    for u in all_units:
        if u.kind == "prose_item":
            samples.append(f'<div class="m-box m-col" data-mid="col:{esc(u.uid)}">{u.html}</div>')
            samples.append(f'<div class="m-box m-full" data-mid="full:{esc(u.uid)}">{u.html}</div>')
        else:
            samples.append(f'<div class="m-box m-full" data-mid="full:{esc(u.uid)}">{u.html}</div>')

    measure_html = f'''<!DOCTYPE html>
<html lang="fr-CA">
<head>
<meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;0,700;0,800;1,400&family=JetBrains+Mono:wght@500;600;700&family=Playfair+Display:ital,wght@0,600;0,700;0,800;1,600;1,700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{esc(css_rel)}">
<style>
body {{ background: #fff; margin: 0; padding: 0; }}
.m-full {{ inline-size: {BODY_W}px; display: flow-root; }}
.m-col  {{ inline-size: 348px; display: flow-root; }}
</style>
</head>
<body>
<div id="stage">
{"".join(samples)}
</div>
<script id="measure-out" type="application/json"></script>
<script>
(async function() {{
  try {{ await document.fonts.ready; }} catch (e) {{}}
  const imgs = [...document.querySelectorAll('img')];
  await Promise.all(imgs.map(img => img.complete ? Promise.resolve() : new Promise(r => {{ img.onload = r; img.onerror = r; }})));
  const out = {{}};
  for (const el of document.querySelectorAll('[data-mid]')) {{
    out[el.dataset.mid] = Math.ceil(el.getBoundingClientRect().height);
  }}
  document.getElementById('measure-out').textContent = JSON.stringify(out);
}})();
</script>
</body>
</html>'''

    tmp_file = version_dir / "_measure_tmp.html"
    try:
        tmp_file.write_text(measure_html, encoding="utf-8")
        # Serve from magazine/ parent so ../v1/assets works too
        serve_root = version_dir.parent
        rel_url_path = f"{version_dir.name}/{tmp_file.name}"
        with LocalStaticServer(serve_root) as srv:
            dom = run_chrome_dump_dom(f"http://127.0.0.1:{srv.port}/{rel_url_path}", budget_ms=8000)
        data = extract_json_script(dom, "measure-out")
        return {k: float(v) for k, v in (data or {}).items()}
    finally:
        if tmp_file.exists():
            try:
                tmp_file.unlink()
            except OSError:
                pass


def audit_rendered_pages_in_chrome(version_dir: Path, html_name: str = "magazine.html") -> dict[str, Any]:
    """Run Chrome headless on magazine.html?audit=1 and return exact per-page overflow & occupancy metrics."""
    if not Path(CHROME_PATH).is_file():
        return {"pages": [], "chrome_available": False}
    serve_root = version_dir.parent
    rel_url_path = f"{version_dir.name}/{html_name}?audit=1"
    with LocalStaticServer(serve_root) as srv:
        dom = run_chrome_dump_dom(f"http://127.0.0.1:{srv.port}/{rel_url_path}", budget_ms=9000)
    data = extract_json_script(dom, "audit-report")
    return data or {"pages": [], "error": "missing audit-report"}


# ---------------------------------------------------------------------------
# Height Estimation & Deterministic Editorial Pagination
# ---------------------------------------------------------------------------

def fallback_estimate_heights(units: list[FlowUnit]) -> None:
    for u in units:
        if u.kind == "prose_item":
            wc = sum(word_count(b.get("text") or b.get("body")) for b in u.prose_blocks)
            has_sub = any(b.get("type") == "subhead" for b in u.prose_blocks)
            lines_col = max(2, math.ceil(wc / 7.5))
            u.col_height = lines_col * 18.5 + (28 if has_sub else 10)
            u.est_height = u.col_height * 0.6
        elif u.kind == "split":
            pw = sum(word_count(b.get("text") or b.get("body")) for b in u.prose_blocks)
            rw = word_count((u.rail_block or {}).get("text") or (u.rail_block or {}).get("body"))
            u.est_height = max(pw * 1.9 + 30, rw * 2.5 + 75, 165)
        else:
            bt = u.block.get("type")
            if bt == "visual":
                u.est_height = 375
            elif bt == "stat_strip":
                u.est_height = 115
            elif bt == "table_card":
                u.est_height = 68 + len(u.block.get("rows") or []) * 30
            elif bt == "timeline":
                n = len(normalize_list_items(u.block, ("items", "events", "steps", "milestones", "horizons")))
                u.est_height = 165 if n <= 4 else 55 + n * 52
            elif bt == "takeaway_box":
                n = len(normalize_list_items(u.block, ("points", "items", "bullets")))
                u.est_height = 80 + math.ceil(n / 2) * 44
            elif bt == "glossary":
                n = len(normalize_list_items(u.block, ("items", "terms", "entries")))
                u.est_height = 50 + math.ceil(n / 3) * 86
            elif bt in {"cards", "card_grid", "scenarios", "roles"}:
                n = len(normalize_list_items(u.block, ("items", "cards", "entries")))
                u.est_height = 50 + math.ceil(n / 3) * 140
            else:
                u.est_height = 140


def apply_measured_heights(units: list[FlowUnit], measurements: dict[str, float]) -> None:
    fallback_estimate_heights(units)
    for u in units:
        if u.kind == "prose_item":
            cm = measurements.get(f"col:{u.uid}")
            fm = measurements.get(f"full:{u.uid}")
            if cm:
                u.col_height = cm + 8.0
            if fm:
                u.est_height = fm + 10.0
        else:
            fm = measurements.get(f"full:{u.uid}")
            if fm:
                u.est_height = fm + 14.0


def estimate_sequence_height(units: list[FlowUnit], gap: float = 12.0) -> float:
    """Estimate total rendered height of a page's unit list including balanced 2-column prose groups."""
    total = 0.0
    prose_run: list[FlowUnit] = []
    block_groups = 0

    def flush_prose() -> None:
        nonlocal total, block_groups
        if not prose_run:
            return
        block_groups += 1
        para_count = sum(
            1 for u in prose_run for b in u.prose_blocks
            if b.get("type", "paragraph") in {"lead_paragraph", "paragraph"}
        )
        total_words = sum(
            sum(word_count(b.get("text") or b.get("body")) for b in u.prose_blocks)
            for u in prose_run
        )
        if para_count >= 2 or total_words >= 115:
            sum_col = sum(u.col_height for u in prose_run)
            max_col = max(u.col_height for u in prose_run)
            # CSS column-fill: balance splits roughly in half + slight cushion for line-break asymmetry
            h = max(max_col, math.ceil(sum_col / 2.0) + 20.0)
        else:
            h = sum(u.est_height for u in prose_run)
        total += h
        prose_run.clear()

    for u in units:
        if u.kind == "prose_item":
            prose_run.append(u)
        else:
            flush_prose()
            block_groups += 1
            total += u.est_height
    flush_prose()

    if block_groups > 1:
        total += (block_groups - 1) * gap
    return total


@dataclass
class PagePlan:
    article: dict[str, Any]
    is_opener: bool
    opener_html: str
    units: list[FlowUnit]
    density: str = ""  # "" | "page-snug" | "page-compact"
    section_label: str = ""
    page_type: str = "article"


def paginate_single_article(
    article: dict[str, Any],
    opener_html: str,
    opener_h: float,
    units: list[FlowUnit],
    budget_h: float = BODY_BUDGET_H,
) -> list[PagePlan]:
    art_id = article.get("id", "")
    section_label = article.get("section") or article.get("kicker") or "DOSSIER"
    page_type = "edito" if art_id == "edito" else ("glossary" if art_id == "carnet-final" else "article")

    if not units:
        return [PagePlan(article=article, is_opener=True, opener_html=opener_html, units=[], section_label=section_label, page_type=page_type)]

    # Special case: single-page targets like Édito — try fitting on 1 page if within compact tolerance
    target_pages = int(article.get("target_pages") or 0)
    if target_pages == 1:
        full_h = opener_h + 14.0 + estimate_sequence_height(units)
        if full_h <= BODY_AVAIL_H + 55:
            dens = "" if full_h <= BODY_BUDGET_H else ("page-snug" if full_h <= BODY_AVAIL_H + 15 else "page-compact")
            return [PagePlan(article=article, is_opener=True, opener_html=opener_html, units=list(units), density=dens, section_label=section_label, page_type=page_type)]

    # Greedy sequential packing with exact sequence height recalculation
    pages: list[PagePlan] = []
    cur_units: list[FlowUnit] = []
    is_first = True

    def cur_base_h() -> float:
        return (opener_h + 14.0) if is_first else 0.0

    for u in units:
        candidate = cur_units + [u]
        h = cur_base_h() + estimate_sequence_height(candidate)
        if h <= budget_h or not cur_units:
            cur_units.append(u)
        else:
            pages.append(
                PagePlan(
                    article=article,
                    is_opener=is_first,
                    opener_html=opener_html if is_first else "",
                    units=cur_units,
                    section_label=section_label,
                    page_type=page_type,
                )
            )
            is_first = False
            cur_units = [u]

    if cur_units:
        pages.append(
            PagePlan(
                article=article,
                is_opener=is_first,
                opener_html=opener_html if is_first else "",
                units=cur_units,
                section_label=section_label,
                page_type=page_type,
            )
        )

    # If greedy packing exceeded target_pages by 1, try clean balanced packing into target_pages
    # using gentle snug spacing (Pass 2 Chrome audit guarantees zero overflow and will re-split if needed!)
    if target_pages >= 2 and len(pages) == target_pages + 1:
        snug_budget = BODY_AVAIL_H + 34.0
        cand_pages: list[PagePlan] = []
        c_units: list[FlowUnit] = []
        c_first = True
        for u in units:
            base = (opener_h * 0.96 + 10.0) if c_first else 0.0
            h_est = base + estimate_sequence_height(c_units + [u], gap=9.0) * 0.94
            if h_est <= snug_budget or not c_units:
                c_units.append(u)
            else:
                cand_pages.append(
                    PagePlan(
                        article=article,
                        is_opener=c_first,
                        opener_html=opener_html if c_first else "",
                        units=c_units,
                        density="page-snug",
                        section_label=section_label,
                        page_type=page_type,
                    )
                )
                c_first = False
                c_units = [u]
        if c_units:
            cand_pages.append(
                PagePlan(
                    article=article,
                    is_opener=c_first,
                    opener_html=opener_html if c_first else "",
                    units=c_units,
                    density="page-snug",
                    section_label=section_label,
                    page_type=page_type,
                )
            )
        if len(cand_pages) <= target_pages:
            pages = cand_pages

    # Anti-sparse-last-page balancing:
    # If the final page is sparse (< 320px) and there are >= 2 pages, rebalance items from page[-2] to page[-1]
    if len(pages) >= 2:
        last_h = estimate_sequence_height(pages[-1].units)
        if last_h < 320:
            # First check if a tiny overflow can merge back into page[-2] with compact density
            prev_base = (opener_h + 14.0) if pages[-2].is_opener else 0.0
            merged_units = pages[-2].units + pages[-1].units
            merged_h = prev_base + estimate_sequence_height(merged_units)
            if merged_h <= BODY_AVAIL_H + 45:
                pages[-2].units = merged_units
                pages[-2].density = "page-snug" if merged_h <= BODY_AVAIL_H + 10 else "page-compact"
                pages.pop()
            else:
                # Rebalance split between pages[-2] and pages[-1] so both have balanced visual density
                while len(pages[-2].units) > 2:
                    moved = pages[-2].units[-1]
                    cand_prev = pages[-2].units[:-1]
                    cand_last = [moved] + pages[-1].units
                    h_prev = prev_base + estimate_sequence_height(cand_prev)
                    h_last = estimate_sequence_height(cand_last)
                    cur_diff = abs((prev_base + estimate_sequence_height(pages[-2].units)) - estimate_sequence_height(pages[-1].units))
                    new_diff = abs(h_prev - h_last)
                    if h_last <= budget_h - 15 and h_prev >= 380 and new_diff < cur_diff:
                        pages[-2].units = cand_prev
                        pages[-1].units = cand_last
                    else:
                        break

    return pages


# ---------------------------------------------------------------------------
# Full HTML + CSS Assembly
# ---------------------------------------------------------------------------

def render_interior_page(plan: PagePlan, page_num: int, meta: dict[str, Any]) -> str:
    art_id = plan.article.get("id", "article")
    sec_slug = slugify(plan.section_label)
    header_html = render_running_header(meta, plan.section_label)
    footer_html = render_running_footer(meta, page_num)
    body_parts = []
    if plan.is_opener and plan.opener_html:
        body_parts.append(plan.opener_html)
    body_parts.append(render_flow_sequence(plan.units))

    cls_list = ["mag-page", "page-interior", f"section--{sec_slug}"]
    if plan.page_type == "edito":
        cls_list.append("page-edito")
    elif plan.page_type == "glossary":
        cls_list.append("page-glossary")
    if plan.is_opener:
        cls_list.append("page-opener")
    if plan.density:
        cls_list.append(plan.density)

    return f'''<section class="{" ".join(cls_list)}" id="page-{page_num:02d}" data-page="{page_num}" data-article-id="{esc(art_id)}" data-page-type="{esc(plan.page_type)}">
  {header_html}
  <div class="page-body">
    {"".join(body_parts)}
  </div>
  {footer_html}
</section>'''


def build_screen_nav(
    meta: dict[str, Any],
    all_articles: list[dict[str, Any]],
    page_map: dict[str, int],
    total_pages: int,
) -> str:
    mag_title = meta.get("title") or "HORIZON AGENTIQUE"
    nav_links = ['<a href="#page-01" class="nav-pill">Couverture</a>']
    short_labels = {
        "edito": "Édito",
        "sommaire": "Sommaire",
        "ouverture-autonomie": "Autonomie L0–L5",
        "dossier-technologie": "Protocoles",
        "banque-temps-reel": "Banque",
        "gestion-patrimoine": "Patrimoine",
        "assurance-personnes": "Vie & Collectif",
        "assurance-iard-reassurance": "IARD",
        "reglementation-securite": "Réglementation",
        "economie-finops-metiers": "FinOps",
        "prospective-2031": "2031",
        "carnet-final": "Glossaire",
    }
    for a in all_articles:
        aid = a.get("id", "")
        if aid in page_map:
            lbl = short_labels.get(aid) or (a.get("section") or aid)[:14]
            pno = page_map[aid]
            nav_links.append(f'<a href="#page-{pno:02d}" class="nav-pill">{esc(lbl)}</a>')

    return f'''<nav class="screen-nav" aria-label="Navigation du magazine">
  <div class="screen-nav-brand">{esc(mag_title)}</div>
  <div class="screen-nav-pills">{"".join(nav_links)}</div>
  <div class="screen-nav-controls">
    <button type="button" class="nav-btn" id="btn-prev" title="Page précédente">‹</button>
    <span class="nav-counter" id="nav-counter">P. 01 / {total_pages:02d}</span>
    <button type="button" class="nav-btn" id="btn-next" title="Page suivante">›</button>
    <button type="button" class="nav-btn nav-btn--text" id="btn-spread" title="Basculer vue simple / double page">Double page</button>
    <button type="button" class="nav-btn nav-btn--accent" onclick="window.print()">PDF</button>
  </div>
</nav>'''


INTERACTIVE_AND_AUDIT_JS = r'''<script id="audit-report" type="application/json"></script>
<script>
(function() {
  const pages = [...document.querySelectorAll('.mag-page')];
  const counter = document.getElementById('nav-counter');
  let activeIdx = 0;

  function pad2(n) { return String(n).padStart(2, '0'); }
  function updateCounter(idx) {
    activeIdx = Math.max(0, Math.min(pages.length - 1, idx));
    if (counter) counter.textContent = `P. ${pad2(activeIdx + 1)} / ${pad2(pages.length)}`;
  }

  if ('IntersectionObserver' in window && pages.length) {
    const io = new IntersectionObserver((entries) => {
      let best = null;
      for (const e of entries) {
        if (e.isIntersecting && (!best || e.intersectionRatio > best.intersectionRatio)) best = e;
      }
      if (best) updateCounter(pages.indexOf(best.target));
    }, { threshold: [0.25, 0.55] });
    pages.forEach(p => io.observe(p));
  }

  const prevBtn = document.getElementById('btn-prev');
  const nextBtn = document.getElementById('btn-next');
  const spreadBtn = document.getElementById('btn-spread');
  if (prevBtn) prevBtn.addEventListener('click', () => {
    const target = pages[Math.max(0, activeIdx - 1)];
    if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
  if (nextBtn) nextBtn.addEventListener('click', () => {
    const target = pages[Math.min(pages.length - 1, activeIdx + 1)];
    if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
  if (spreadBtn) spreadBtn.addEventListener('click', () => {
    document.body.classList.toggle('view-spread');
    spreadBtn.textContent = document.body.classList.contains('view-spread') ? 'Page simple' : 'Double page';
  });

  // Automated layout audit mode (triggered only via ?audit=1 in Chrome headless)
  if (new URLSearchParams(window.location.search).get('audit') === '1') {
    (async function runAudit() {
      try { await document.fonts.ready; } catch (e) {}
      const imgs = [...document.querySelectorAll('img')];
      await Promise.all(imgs.map(img => img.complete ? Promise.resolve() : new Promise(r => { img.onload = r; img.onerror = r; })));

      const loadedFonts = [...document.fonts].filter(f => f.status === 'loaded').map(f => `${f.family}:${f.weight}`);
      const pageReports = [];
      let totalBrokenImgs = 0;

      for (const p of pages) {
        const pRect = p.getBoundingClientRect();
        const body = p.querySelector('.page-body');
        const ptype = p.dataset.pageType || 'article';
        const pnum = parseInt(p.dataset.page || '0', 10);
        const aid = p.dataset.articleId || '';

        let overflowY = Math.max(0, Math.ceil(p.scrollHeight - p.clientHeight - 1));
        let overflowX = Math.max(0, Math.ceil(p.scrollWidth - p.clientWidth - 1));
        let availH = Math.round(pRect.height);
        let usedH = Math.round(pRect.height);
        let maxChildOverflowY = 0;

        if (body) {
          const bRect = body.getBoundingClientRect();
          availH = Math.round(bRect.height);
          const bOvY = Math.max(0, Math.ceil(body.scrollHeight - body.clientHeight - 1));
          const bOvX = Math.max(0, Math.ceil(body.scrollWidth - body.clientWidth - 1));
          overflowY = Math.max(overflowY, bOvY);
          overflowX = Math.max(overflowX, bOvX);

          let maxBottom = bRect.top;
          for (const child of body.children) {
            const cr = child.getBoundingClientRect();
            if (cr.bottom > maxBottom) maxBottom = cr.bottom;
            const ov = Math.ceil(cr.bottom - bRect.bottom - 1);
            if (ov > maxChildOverflowY) maxChildOverflowY = ov;
            const ovr = Math.ceil(cr.right - bRect.right - 2);
            if (ovr > overflowX) overflowX = ovr;
          }
          overflowY = Math.max(overflowY, maxChildOverflowY);
          usedH = Math.max(0, Math.round(maxBottom - bRect.top));
        }

        const pImgs = [...p.querySelectorAll('img')];
        const broken = pImgs.filter(i => !i.complete || i.naturalWidth === 0).map(i => i.getAttribute('src'));
        totalBrokenImgs += broken.length;

        const words = (p.innerText || '').trim().split(/\s+/).filter(Boolean).length;
        pageReports.push({
          page: pnum,
          article_id: aid,
          page_type: ptype,
          overflow_y: overflowY,
          overflow_x: overflowX,
          used_h: usedH,
          avail_h: availH,
          occupancy: availH > 0 ? +(usedH / availH).toFixed(3) : 1.0,
          words: words,
          broken_imgs: broken
        });
      }

      // Verify Sommaire TOC links match actual article start pages
      const tocMismatches = [];
      const artStartMap = {};
      for (const r of pageReports) {
        if (r.article_id && !(r.article_id in artStartMap)) artStartMap[r.article_id] = r.page;
      }
      for (const link of document.querySelectorAll('.toc-entry')) {
        const href = link.getAttribute('href') || '';
        const folio = (link.querySelector('.toc-folio') || {}).textContent || '';
        const m = href.match(/#page-(\d+)/);
        if (m && parseInt(m[1], 10) !== parseInt(folio, 10)) {
          tocMismatches.push({ href, folio });
        }
      }

      const report = {
        page_count: pages.length,
        loaded_fonts: [...new Set(loadedFonts)],
        broken_images_count: totalBrokenImgs,
        overflow_pages: pageReports.filter(r => r.overflow_y > 0 || r.overflow_x > 0).map(r => r.page),
        sparse_pages: pageReports.filter(r => !['cover', 'back_cover', 'sommaire'].includes(r.page_type) && r.occupancy < 0.35).map(r => r.page),
        toc_mismatches: tocMismatches,
        pages: pageReports
      };
      document.getElementById('audit-report').textContent = JSON.stringify(report);
    })();
  }
})();
</script>'''


STYLES_CSS = r'''/* ==========================================================================
   HORIZON AGENTIQUE — Editorial Stylesheet
   US Letter (8.5in x 11in / 816px x 1056px) • Print + Interactive Screen
   Palette & hierarchy aligned with magazine/design/style_guide.md
   Modern CSS practices: logical properties, text-wrap balance/pretty, grid/subgrid.
   ========================================================================== */

:root {
  /* Official Palette */
  --ink-navy: #0D1B2A;
  --paper-ivory: #FAF8F4;
  --sand-warm: #F1ECE2;
  --sand-zebra: #F6F2EA;
  --copper-vermilion: #C84B31;
  --gold-champagne: #D4A24C;
  --teal-slate: #1D6F78;
  --teal-tint: #E7F2F3;
  --teal-dark: #144E55;
  --alert-tint: #FBF0EC;
  --text-anthracite: #1F242D;
  --text-deck: #3A4351;
  --muted-slate: #5A6472;
  --rule-hairline: #DDD5C7;

  /* Typography */
  --font-serif: 'Playfair Display', 'Sitka Display', Georgia, serif;
  --font-sans: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
  --font-mono: 'JetBrains Mono', 'Consolas', monospace;

  /* Page geometry */
  --page-w: 8.5in;
  --page-h: 11in;
  --page-pad-inline: 48px;
  --page-pad-top: 28px;
  --page-pad-bottom: 26px;
  --flow-gap: 12px;
}

*, *::before, *::after {
  box-sizing: border-box;
}

html {
  font-size: 16px;
  scroll-behavior: smooth;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}

body {
  margin: 0;
  font-family: var(--font-sans);
  color: var(--text-anthracite);
  background: #232830;
  line-height: 1.48;
  text-align: start;
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
}

img, svg {
  display: block;
  max-inline-size: 100%;
}

/* ==========================================================================
   Screen Navigation Shell (Hidden in Print)
   ========================================================================== */

.screen-nav {
  position: sticky;
  inset-block-start: 0;
  z-index: 100;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding-block: 10px;
  padding-inline: 20px;
  background: rgba(13, 27, 42, 0.96);
  backdrop-filter: blur(8px);
  border-block-end: 1px solid rgba(212, 162, 76, 0.35);
  color: var(--paper-ivory);
}

.screen-nav-brand {
  font-family: var(--font-serif);
  font-size: 0.95rem;
  font-weight: 800;
  letter-spacing: 0.08em;
  white-space: nowrap;
  color: var(--paper-ivory);
}

.screen-nav-pills {
  display: flex;
  flex-wrap: wrap;
  flex-wrap: balance;
  gap: 4px;
  justify-content: center;
  min-inline-size: 0;
}

.nav-pill {
  font-size: 0.7rem;
  font-weight: 600;
  color: rgba(250, 248, 244, 0.84);
  text-decoration: none;
  padding-block: 4px;
  padding-inline: 8px;
  border-radius: 3px;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.nav-pill:hover {
  background: rgba(212, 162, 76, 0.2);
  color: #fff;
}

.screen-nav-controls {
  display: flex;
  align-items: center;
  gap: 6px;
  white-space: nowrap;
}

.nav-counter {
  font-family: var(--font-mono);
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--gold-champagne);
  padding-inline: 6px;
}

.nav-btn {
  appearance: none;
  border: 1px solid rgba(250, 248, 244, 0.22);
  background: rgba(250, 248, 244, 0.08);
  color: var(--paper-ivory);
  font-family: var(--font-sans);
  font-size: 0.78rem;
  font-weight: 600;
  padding-block: 4px;
  padding-inline: 9px;
  border-radius: 3px;
  cursor: pointer;
}

.nav-btn:hover {
  background: rgba(250, 248, 244, 0.18);
}

.nav-btn--text {
  font-size: 0.7rem;
}

.nav-btn--accent {
  background: var(--copper-vermilion);
  border-color: var(--copper-vermilion);
  color: #fff;
  font-size: 0.7rem;
}

.nav-btn--accent:hover {
  background: #b03d25;
}

/* Screen Magazine Stage */
.magazine-stage {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 28px;
  padding-block: 30px 56px;
  padding-inline: 20px;
}

body.view-spread .magazine-stage {
  display: grid;
  grid-template-columns: repeat(2, var(--page-w));
  justify-content: center;
  column-gap: 6px;
  row-gap: 32px;
}

body.view-spread .page-cover,
body.view-spread .page-back-cover {
  grid-column: 1 / -1;
  justify-self: center;
}

/* ==========================================================================
   US Letter Page Container
   ========================================================================== */

.mag-page {
  position: relative;
  inline-size: var(--page-w);
  block-size: var(--page-h);
  background: var(--paper-ivory);
  color: var(--text-anthracite);
  box-shadow: 0 20px 48px rgba(0, 0, 0, 0.42), 0 2px 6px rgba(0, 0, 0, 0.2);
  break-after: page;
  page-break-after: always;
  break-inside: avoid;
  scroll-margin-top: 64px;
}

.mag-page:last-of-type {
  break-after: auto;
  page-break-after: auto;
}

.page-interior {
  display: flex;
  flex-direction: column;
  padding-block: var(--page-pad-top) var(--page-pad-bottom);
  padding-inline: var(--page-pad-inline);
}

/* Running Header & Footer */
.page-header {
  flex: 0 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding-block-end: 7px;
  margin-block-end: 13px;
  border-block-end: 0.75px solid var(--rule-hairline);
  font-size: 0.56rem;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
}

.rh-brand {
  color: var(--muted-slate);
}

.rh-section {
  color: var(--copper-vermilion);
  font-weight: 700;
}

.page-footer {
  flex: 0 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding-block-start: 7px;
  margin-block-start: 11px;
  border-block-start: 0.75px solid var(--rule-hairline);
  font-size: 0.56rem;
  color: var(--muted-slate);
  letter-spacing: 0.04em;
}

.rf-folio {
  font-family: var(--font-mono);
  font-size: 0.68rem;
  font-weight: 700;
  color: var(--ink-navy);
  font-variant-numeric: tabular-nums;
}

.page-body {
  flex: 1 1 auto;
  min-block-size: 0;
  display: flex;
  flex-direction: column;
  gap: var(--flow-gap);
}

/* Subtle density modifiers used only when Chrome telemetry requires fine trimming */
.page-snug {
  --flow-gap: 9px;
}
.page-snug .visual-frame img {
  max-block-size: 344px;
}
.page-snug .mag-visual--hero .visual-frame img {
  max-block-size: 242px;
}
.page-snug .article-title {
  font-size: 1.82rem;
}

.page-compact {
  --flow-gap: 7px;
}
.page-compact .body-paragraph,
.page-compact .lead-paragraph {
  font-size: 0.725rem;
  line-height: 1.43;
}
.page-compact .visual-frame img {
  max-block-size: 312px;
}
.page-compact .mag-visual--hero .visual-frame img {
  max-block-size: 222px;
}
.page-compact .article-title {
  font-size: 1.72rem;
}
.page-compact .article-deck {
  font-size: 0.83rem;
}
.page-compact .editorial-table td,
.page-compact .editorial-table th {
  padding-block: 4px;
}

/* ==========================================================================
   Page 1: Full-Bleed Magazine Cover
   ========================================================================== */

.page-cover {
  padding: 0;
  background: var(--ink-navy);
  overflow: clip;
  color: var(--paper-ivory);
}

.cover-bg-img {
  position: absolute;
  inset: 0;
  inline-size: 100%;
  block-size: 100%;
  object-fit: cover;
  object-position: center;
}

.cover-scrim {
  position: absolute;
  inset: 0;
  background:
    linear-gradient(
      to bottom,
      rgba(13, 27, 42, 0.55) 0%,
      rgba(13, 27, 42, 0.18) 18%,
      rgba(13, 27, 42, 0.0) 34%,
      rgba(13, 27, 42, 0.04) 54%,
      rgba(13, 27, 42, 0.72) 72%,
      rgba(13, 27, 42, 0.94) 86%,
      rgba(13, 27, 42, 0.97) 100%
    ),
    radial-gradient(ellipse at 14% 72%, rgba(13, 27, 42, 0.78) 0%, rgba(13, 27, 42, 0.35) 45%, transparent 72%);
}

.cover-content {
  position: relative;
  z-index: 2;
  inline-size: 100%;
  block-size: 100%;
  display: flex;
  flex-direction: column;
  padding-block: 32px 28px;
  padding-inline: 44px;
}

.cover-issue-strip {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-block-end: 10px;
  border-block-end: 1px solid rgba(212, 162, 76, 0.55);
  font-size: 0.62rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--gold-champagne);
}

.cover-edition-pill {
  color: rgba(250, 248, 244, 0.88);
  font-weight: 600;
  letter-spacing: 0.1em;
}

.cover-masthead-wrap {
  margin-block-start: 14px;
  text-align: center;
}

.cover-masthead {
  font-family: var(--font-serif);
  font-size: 3.45rem;
  font-weight: 800;
  line-height: 0.96;
  letter-spacing: 0.065em;
  text-transform: uppercase;
  color: var(--paper-ivory);
  text-shadow: 0 3px 18px rgba(0, 0, 0, 0.55);
}

.cover-masthead-rule {
  inline-size: 112px;
  block-size: 2.5px;
  background: var(--gold-champagne);
  margin-block: 11px 9px;
  margin-inline: auto;
}

.cover-masthead-sub {
  font-size: 0.76rem;
  font-weight: 500;
  letter-spacing: 0.03em;
  color: rgba(250, 248, 244, 0.9);
  max-inline-size: 560px;
  margin-inline: auto;
  text-wrap: balance;
}

.cover-spacer {
  flex: 1 1 auto;
}

.cover-bottom {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.cover-hero-text {
  max-inline-size: 620px;
}

.cover-kicker {
  display: inline-block;
  background: var(--copper-vermilion);
  color: #fff;
  font-size: 0.64rem;
  font-weight: 700;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  padding-block: 4px;
  padding-inline: 10px;
  margin-block-end: 10px;
}

.cover-headline {
  margin: 0 0 10px 0;
  font-family: var(--font-serif);
  font-size: 2.55rem;
  font-weight: 700;
  line-height: 1.07;
  color: #fff;
  text-wrap: balance;
  text-shadow: 0 2px 14px rgba(0, 0, 0, 0.5);
}

.cover-subhead {
  margin: 0;
  font-size: 0.93rem;
  font-weight: 400;
  line-height: 1.44;
  color: rgba(250, 248, 244, 0.92);
  max-inline-size: 580px;
  text-wrap: pretty;
}

.coverlines-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px 20px;
  padding-block: 14px;
  border-block-start: 1px solid rgba(250, 248, 244, 0.24);
  border-block-end: 1px solid rgba(250, 248, 244, 0.2);
}

.coverline-card {
  border-inline-start: 2.5px solid var(--gold-champagne);
  padding-inline-start: 11px;
}

.coverline-tag {
  display: block;
  font-size: 0.58rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--gold-champagne);
  margin-block-end: 3px;
}

.coverline-text {
  margin: 0;
  font-size: 0.77rem;
  font-weight: 500;
  line-height: 1.36;
  color: var(--paper-ivory);
  text-wrap: pretty;
}

.cover-foot {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}

.cover-provenance {
  font-size: 0.65rem;
  font-weight: 500;
  color: rgba(250, 248, 244, 0.82);
  letter-spacing: 0.02em;
}

.cover-barcode {
  flex: 0 0 auto;
}

/* Lining numerals on all Playfair Display serif headings & titles */
.cover-masthead,
.cover-headline,
.sommaire-title,
.toc-art-title,
.article-title,
.article-subhead,
.sidebar-title,
.table-card-title,
.timeline-title,
.tk-title,
.cards-section-title,
.gloss-title,
.ed-card-title,
.bc-headline,
.pullquote-text {
  font-variant-numeric: lining-nums;
}

/* ==========================================================================
   Sommaire (Table of Contents)
   ========================================================================== */

.sommaire-banner {
  border-block-end: 2px solid var(--ink-navy);
  padding-block-end: 7px;
  margin-block-end: 0;
}

.sommaire-kicker {
  font-size: 0.58rem;
  font-weight: 700;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  color: var(--copper-vermilion);
  margin-block-end: 2px;
}

.sommaire-title {
  margin: 0;
  font-family: var(--font-serif);
  font-size: 1.72rem;
  font-weight: 800;
  line-height: 1.04;
  color: var(--ink-navy);
}

.sommaire-deck {
  margin: 4px 0 0 0;
  font-size: 0.74rem;
  color: var(--text-deck);
  line-height: 1.36;
}

.sommaire-grid {
  display: grid;
  grid-template-columns: 1.85fr 1fr;
  gap: 20px;
  align-items: start;
  flex: 1 1 auto;
}

.sommaire-main {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.toc-group-head {
  display: flex;
  align-items: baseline;
  gap: 7px;
  border-block-end: 1px solid var(--rule-hairline);
  padding-block-end: 3px;
  margin-block-end: 4px;
}

.toc-roman {
  font-family: var(--font-serif);
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--copper-vermilion);
}

.toc-group-title {
  margin: 0;
  font-family: var(--font-sans);
  font-size: 0.63rem;
  font-weight: 800;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--ink-navy);
}

.toc-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.toc-entry {
  display: grid;
  grid-template-columns: 28px 1fr;
  gap: 8px;
  align-items: start;
  text-decoration: none;
  color: inherit;
  padding-block: 1px;
}

.toc-entry:hover .toc-art-title {
  color: var(--copper-vermilion);
}

.toc-folio {
  font-family: var(--font-mono);
  font-size: 0.98rem;
  font-weight: 700;
  line-height: 1.15;
  color: var(--copper-vermilion);
  font-variant-numeric: tabular-nums;
}

.toc-info {
  display: flex;
  flex-direction: column;
  min-inline-size: 0;
}

.toc-kicker {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 0.52rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--muted-slate);
  line-height: 1.2;
}

.toc-art-title {
  font-family: var(--font-serif);
  font-size: 0.81rem;
  font-weight: 700;
  line-height: 1.18;
  color: var(--ink-navy);
  margin-block: 1px;
}

.toc-art-deck {
  font-size: 0.625rem;
  line-height: 1.3;
  color: var(--muted-slate);
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  line-clamp: 1;
  overflow: clip;
}

.toc-dot {
  display: inline-block;
  inline-size: 6px;
  block-size: 6px;
  border-radius: 50%;
  flex: 0 0 auto;
}
.toc-dot--verified { background: var(--teal-slate); }
.toc-dot--prospective { background: var(--copper-vermilion); }
.toc-dot--mixed { background: linear-gradient(90deg, var(--teal-slate) 50%, var(--copper-vermilion) 50%); }

.toc-back-ref {
  margin-block-start: 1px;
  padding-block-start: 5px;
  border-block-start: 1px solid var(--rule-hairline);
  font-size: 0.66rem;
}

.toc-back-ref a {
  color: var(--ink-navy);
  text-decoration: none;
}

.toc-folio-sm {
  font-family: var(--font-mono);
  font-weight: 700;
  color: var(--copper-vermilion);
  margin-inline-end: 6px;
}

.sommaire-rail {
  display: flex;
  flex-direction: column;
  gap: 9px;
}

.sommaire-rail .sidebar {
  padding-block: 8px 9px;
  padding-inline: 11px;
}

.sommaire-rail .sidebar-title {
  font-size: 0.84rem;
  margin-block-end: 4px;
}

.sommaire-rail .sidebar-body,
.sommaire-rail .sidebar-list {
  font-size: 0.63rem;
  line-height: 1.35;
}

.sommaire-rail .sidebar-list li {
  margin-block-end: 3px;
}

.toc-legend {
  background: var(--paper-ivory);
  border: 1px solid var(--rule-hairline);
  padding: 8px 10px;
}

.toc-legend-title {
  font-size: 0.56rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  color: var(--ink-navy);
  margin-block-end: 5px;
}

.toc-legend-row {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.61rem;
  color: var(--text-deck);
  margin-block-end: 3px;
}

/* ==========================================================================
   Article Opener Header
   ========================================================================== */

.article-opener {
  display: flex;
  flex-direction: column;
}

.opener-top-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-block-end: 6px;
}

.article-kicker {
  font-size: 0.62rem;
  font-weight: 800;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--copper-vermilion);
}

.article-meta-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  align-items: center;
}

.meta-pill {
  font-size: 0.58rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  padding-block: 2.5px;
  padding-inline: 8px;
  border-radius: 2px;
  white-space: nowrap;
}

.meta-pill--verified {
  background: var(--teal-tint);
  color: var(--teal-dark);
  border: 0.75px solid rgba(29, 111, 120, 0.35);
}

.meta-pill--prospective {
  background: var(--alert-tint);
  color: #8f2f1b;
  border: 0.75px solid rgba(200, 75, 49, 0.35);
}

.meta-pill--mixed {
  background: var(--sand-warm);
  color: var(--ink-navy);
  border: 0.75px solid var(--gold-champagne);
}

.meta-pill--time {
  background: transparent;
  color: var(--muted-slate);
  border: 0.75px solid var(--rule-hairline);
}

.article-title {
  margin: 0 0 7px 0;
  font-family: var(--font-serif);
  font-size: 1.92rem;
  font-weight: 700;
  line-height: 1.1;
  color: var(--ink-navy);
  text-wrap: balance;
}

.article-deck {
  margin: 0 0 10px 0;
  font-size: 0.875rem;
  font-weight: 400;
  line-height: 1.44;
  color: var(--text-deck);
  text-wrap: pretty;
}

.opener-rule {
  border: 0;
  margin: 0 0 10px 0;
  inline-size: 100%;
  block-size: 2px;
  background: linear-gradient(90deg, var(--copper-vermilion) 0%, var(--copper-vermilion) 72px, var(--rule-hairline) 72px, var(--rule-hairline) 100%);
}

/* ==========================================================================
   Prose Flow & Typography
   ========================================================================== */

.prose-2col {
  column-count: 2;
  column-gap: 24px;
  column-fill: balance;
  column-rule: 0.75px solid rgba(221, 213, 199, 0.58);
}

.prose-1col {
  max-inline-size: 72ch;
}

.lead-paragraph,
.body-paragraph {
  margin: 0 0 8.5px 0;
  font-size: 0.755rem;
  line-height: 1.48;
  color: var(--text-anthracite);
  text-wrap: pretty;
  overflow-wrap: break-word;
  orphans: 3;
  widows: 3;
}

.lead-paragraph {
  font-size: 0.785rem;
  font-weight: 450;
  color: var(--ink-navy);
  display: flow-root;
}

.lead-paragraph::first-letter {
  font-family: var(--font-serif);
  font-size: 2.85rem;
  font-weight: 700;
  line-height: 0.82;
  color: var(--copper-vermilion);
  float: inline-start;
  margin-inline-end: 8px;
  margin-block-start: 3px;
}

.prose-2col > :last-child,
.split-main > :last-child {
  margin-block-end: 0;
}

.article-subhead {
  margin: 11px 0 5px 0;
  font-family: var(--font-serif);
  font-size: 0.99rem;
  font-weight: 700;
  line-height: 1.22;
  color: var(--ink-navy);
  text-wrap: balance;
  break-after: avoid;
  page-break-after: avoid;
}

.prose-2col > .article-subhead:first-child,
.split-main > .article-subhead:first-child {
  margin-block-start: 0;
}

.prose-list {
  margin: 0 0 8px 0;
  break-inside: avoid;
}

.prose-list .list-title {
  margin: 0 0 4px 0;
  font-size: 0.78rem;
  font-weight: 700;
  color: var(--ink-navy);
}

.prose-list ul {
  margin: 0;
  padding-inline-start: 16px;
  font-size: 0.74rem;
  line-height: 1.44;
}

.prose-list li {
  margin-block-end: 3.5px;
  text-wrap: pretty;
}

code {
  font-family: var(--font-mono);
  font-size: 0.9em;
  background: var(--sand-warm);
  padding-inline: 3px;
  border-radius: 2px;
}

/* ==========================================================================
   Asymmetric Split Spread (Prose + Editorial Rail)
   ========================================================================== */

.editorial-split {
  display: grid;
  gap: 20px;
  align-items: start;
}

.editorial-split--rail-right {
  grid-template-columns: 1.72fr 1fr;
}

.editorial-split--rail-left {
  grid-template-columns: 1fr 1.72fr;
}

.split-main,
.split-rail {
  min-inline-size: 0;
}

/* ==========================================================================
   Editorial Components: Pullquote, Stat Strip, Sidebar, Visual, Table, Timeline, Takeaway
   ========================================================================== */

/* Pullquote */
.pullquote {
  margin: 0;
  position: relative;
  border-inline-start: 3.5px solid var(--copper-vermilion);
  padding-block: 6px 6px;
  padding-inline: 14px 6px;
  break-inside: avoid;
}

.pullquote--band {
  background: linear-gradient(90deg, rgba(241, 236, 226, 0.55) 0%, transparent 100%);
  padding-block: 10px;
  padding-inline: 18px 14px;
}

.pullquote-mark {
  font-family: var(--font-serif);
  font-size: 1.8rem;
  line-height: 0.6;
  color: var(--copper-vermilion);
  opacity: 0.65;
  display: block;
  margin-block-end: 4px;
}

.pullquote-text {
  margin: 0;
  font-family: var(--font-serif);
  font-size: 0.98rem;
  font-weight: 600;
  font-style: italic;
  line-height: 1.32;
  color: var(--ink-navy);
  text-wrap: balance;
}

.pullquote-attr {
  margin-block-start: 6px;
  font-family: var(--font-sans);
  font-size: 0.6rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--muted-slate);
}

/* Stat Strip */
.stat-strip {
  padding-block: 12px 13px;
  padding-inline: 16px;
  border-radius: 3px;
  break-inside: avoid;
}

.stat-strip--dark {
  background: var(--ink-navy);
  color: var(--paper-ivory);
  border-block-start: 3px solid var(--gold-champagne);
}

.stat-strip--light {
  background: var(--sand-warm);
  color: var(--ink-navy);
  border-block-start: 2.5px solid var(--ink-navy);
}

.ss-kicker {
  font-size: 0.58rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--gold-champagne);
  margin-block-end: 8px;
}

.stat-strip--light .ss-kicker {
  color: var(--copper-vermilion);
}

.stat-grid {
  display: grid;
  grid-template-columns: repeat(var(--stat-cols, 4), 1fr);
  gap: 14px;
}

.stat-item {
  min-inline-size: 0;
  border-inline-start: 1px solid rgba(250, 248, 244, 0.18);
  padding-inline-start: 11px;
}

.stat-strip--light .stat-item {
  border-inline-start-color: var(--rule-hairline);
}

.stat-item:first-child {
  border-inline-start: none;
  padding-inline-start: 0;
}

.stat-value {
  font-family: var(--font-mono);
  font-size: 1.2rem;
  font-weight: 700;
  line-height: 1.12;
  color: var(--gold-champagne);
  font-variant-numeric: tabular-nums;
  margin-block-end: 4px;
  text-wrap: balance;
}

.stat-strip--light .stat-value {
  color: var(--copper-vermilion);
}

.stat-label {
  font-size: 0.67rem;
  font-weight: 500;
  line-height: 1.32;
  color: rgba(250, 248, 244, 0.94);
}

.stat-strip--light .stat-label {
  color: var(--text-anthracite);
}

.stat-note {
  display: block;
  margin-block-start: 3px;
  font-size: 0.56rem;
  color: rgba(250, 248, 244, 0.64);
}

.stat-strip--light .stat-note {
  color: var(--muted-slate);
}

/* Sidebar */
.sidebar {
  background: var(--sand-warm);
  border-block-start: 3px solid var(--teal-slate);
  padding-block: 11px 12px;
  padding-inline: 13px;
  border-radius: 0 0 3px 3px;
  break-inside: avoid;
}

.sidebar--alert {
  background: var(--alert-tint);
  border-block-start-color: var(--copper-vermilion);
}

.sidebar--copper {
  border-block-start-color: var(--copper-vermilion);
}

.sidebar--navy {
  border-block-start-color: var(--ink-navy);
}

.sidebar-tag {
  display: inline-block;
  font-size: 0.56rem;
  font-weight: 800;
  letter-spacing: 0.13em;
  text-transform: uppercase;
  color: var(--teal-dark);
  margin-block-end: 4px;
}

.sidebar--alert .sidebar-tag,
.sidebar--copper .sidebar-tag {
  color: var(--copper-vermilion);
}

.sidebar--navy .sidebar-tag {
  color: var(--ink-navy);
}

.sidebar-title {
  margin: 0 0 6px 0;
  font-family: var(--font-serif);
  font-size: 0.93rem;
  font-weight: 700;
  line-height: 1.22;
  color: var(--ink-navy);
  text-wrap: balance;
}

.sidebar-body {
  margin: 0 0 6px 0;
  font-size: 0.69rem;
  line-height: 1.42;
  color: var(--text-anthracite);
  text-wrap: pretty;
}

.sidebar-body:last-child {
  margin-block-end: 0;
}

.sidebar-list {
  margin: 0;
  padding-inline-start: 15px;
  font-size: 0.68rem;
  line-height: 1.4;
  color: var(--text-anthracite);
}

.sidebar-list--2col {
  column-count: 2;
  column-gap: 18px;
}

.sidebar-list li {
  margin-block-end: 4px;
  text-wrap: pretty;
}

.sidebar-list li:last-child {
  margin-block-end: 0;
}

/* Visuals (Illustrations & SVG Infographics) */
.mag-visual {
  margin: 0;
  break-inside: avoid;
}

.visual-frame {
  border-radius: 3px;
  overflow: clip;
  border: 0.75px solid var(--rule-hairline);
  background: var(--paper-ivory);
}

.mag-visual--hero .visual-frame {
  border: none;
  box-shadow: 0 4px 16px rgba(13, 27, 42, 0.12);
}

.mag-visual--hero .visual-frame img {
  inline-size: 100%;
  aspect-ratio: 16 / 9;
  max-block-size: 268px;
  object-fit: cover;
}

.mag-visual--svg .visual-frame {
  background: transparent;
  border: none;
  padding: 0;
}

.mag-visual--svg .visual-frame img {
  inline-size: 100%;
  block-size: auto;
  max-block-size: 382px;
  object-fit: contain;
  margin-inline: auto;
}

.mag-visual--art .visual-frame img {
  inline-size: 100%;
  aspect-ratio: 16 / 9;
  max-block-size: 265px;
  object-fit: cover;
}

.visual-caption {
  margin-block-start: 6px;
  font-size: 0.64rem;
  line-height: 1.35;
  color: var(--muted-slate);
}

.fig-num {
  font-family: var(--font-mono);
  font-weight: 700;
  color: var(--copper-vermilion);
  margin-inline-end: 4px;
}

.fig-title {
  color: var(--ink-navy);
  font-weight: 700;
}

.fig-source {
  font-style: italic;
}

/* Table Card */
.table-card {
  border: 0.75px solid var(--rule-hairline);
  border-block-start: 2.5px solid var(--ink-navy);
  background: var(--paper-ivory);
  border-radius: 0 0 3px 3px;
  break-inside: avoid;
}

.table-card-head {
  background: var(--sand-warm);
  padding-block: 7px;
  padding-inline: 11px;
  border-block-end: 0.75px solid var(--rule-hairline);
}

.table-card-title {
  margin: 0;
  font-family: var(--font-serif);
  font-size: 0.88rem;
  font-weight: 700;
  color: var(--ink-navy);
  text-wrap: balance;
}

.editorial-table {
  inline-size: 100%;
  border-collapse: collapse;
  font-size: 0.66rem;
  line-height: 1.36;
}

.editorial-table thead th {
  background: var(--ink-navy);
  color: var(--paper-ivory);
  font-weight: 700;
  font-size: 0.6rem;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  text-align: start;
  padding-block: 6px;
  padding-inline: 8px;
  text-wrap: balance;
}

.editorial-table tbody td {
  padding-block: 5.5px;
  padding-inline: 8px;
  border-block-end: 0.5px solid var(--rule-hairline);
  vertical-align: top;
  overflow-wrap: break-word;
}

.editorial-table tbody tr:nth-child(even) {
  background: var(--sand-zebra);
}

.editorial-table tbody tr:last-child td {
  border-block-end: none;
}

.editorial-table .first-col {
  font-weight: 600;
  color: var(--ink-navy);
}

.editorial-table .num-col {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  text-align: end;
  white-space: nowrap;
}

.table-card--dense .editorial-table {
  font-size: 0.625rem;
  line-height: 1.32;
}
.table-card--dense .editorial-table td,
.table-card--dense .editorial-table th {
  padding-block: 4px;
  padding-inline: 6.5px;
}

.table-card-foot {
  padding-block: 5px;
  padding-inline: 10px;
  font-size: 0.57rem;
  color: var(--muted-slate);
  border-block-start: 0.5px solid var(--rule-hairline);
  background: var(--sand-zebra);
}

/* Timeline */
.timeline {
  background: var(--sand-warm);
  border-block-start: 2.5px solid var(--teal-slate);
  padding: 11px 13px;
  border-radius: 0 0 3px 3px;
  break-inside: avoid;
}

.timeline-title {
  margin: 0 0 9px 0;
  font-family: var(--font-serif);
  font-size: 0.9rem;
  font-weight: 700;
  color: var(--ink-navy);
}

.timeline--horiz .tl-track {
  display: grid;
  grid-template-columns: repeat(var(--tl-count, 3), 1fr);
  gap: 12px;
  position: relative;
}

.timeline--horiz .tl-item {
  border-block-start: 2px solid var(--rule-hairline);
  padding-block-start: 8px;
  position: relative;
}

.timeline--vert .tl-track {
  display: flex;
  flex-direction: column;
  gap: 7px;
  border-inline-start: 2px solid var(--rule-hairline);
  padding-inline-start: 12px;
}

.tl-marker {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-block-end: 3px;
}

.tl-dot {
  inline-size: 7px;
  block-size: 7px;
  border-radius: 50%;
  background: var(--copper-vermilion);
  flex: 0 0 auto;
}

.tl-date {
  font-family: var(--font-mono);
  font-size: 0.65rem;
  font-weight: 700;
  color: var(--copper-vermilion);
}

.tl-tag {
  font-size: 0.53rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  background: var(--paper-ivory);
  color: var(--teal-dark);
  padding: 1px 5px;
  border-radius: 2px;
}

.tl-label {
  font-size: 0.72rem;
  font-weight: 700;
  color: var(--ink-navy);
  margin-block-end: 2px;
}

.tl-desc {
  margin: 0;
  font-size: 0.65rem;
  line-height: 1.36;
  color: var(--text-anthracite);
}

/* Takeaway Box */
.takeaway-box {
  background: var(--ink-navy);
  color: var(--paper-ivory);
  border-inline-start: 4px solid var(--gold-champagne);
  padding-block: 11px 12px;
  padding-inline: 15px;
  border-radius: 0 3px 3px 0;
  break-inside: avoid;
}

.tk-head {
  display: flex;
  align-items: baseline;
  gap: 9px;
  margin-block-end: 7px;
}

.tk-badge {
  font-family: var(--font-mono);
  font-size: 0.55rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  color: var(--ink-navy);
  background: var(--gold-champagne);
  padding: 1.5px 6px;
  border-radius: 2px;
}

.tk-title {
  margin: 0;
  font-family: var(--font-serif);
  font-size: 0.92rem;
  font-weight: 700;
  color: var(--paper-ivory);
}

.tk-intro {
  margin: 0 0 6px 0;
  font-size: 0.68rem;
  color: rgba(250, 248, 244, 0.85);
}

.tk-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 5px 16px;
}

.tk-list--2col {
  grid-template-columns: repeat(2, 1fr);
}

.tk-list li {
  display: grid;
  grid-template-columns: 20px 1fr;
  gap: 6px;
  align-items: baseline;
  font-size: 0.68rem;
  line-height: 1.38;
  color: rgba(250, 248, 244, 0.94);
}

.tk-num {
  font-family: var(--font-mono);
  font-size: 0.65rem;
  font-weight: 700;
  color: var(--gold-champagne);
}

/* Editorial Cards Grid */
.cards-section-title,
.gloss-title {
  margin: 0 0 7px 0;
  font-family: var(--font-serif);
  font-size: 0.95rem;
  font-weight: 700;
  color: var(--ink-navy);
}

.ed-cards-grid {
  display: grid;
  grid-template-columns: repeat(var(--card-cols, 3), 1fr);
  gap: 10px;
}

.ed-card {
  background: var(--sand-warm);
  border-block-start: 2.5px solid var(--ink-navy);
  padding: 9px 10px;
  border-radius: 0 0 3px 3px;
  break-inside: avoid;
}

.ed-card-tag {
  font-size: 0.54rem;
  font-weight: 800;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--copper-vermilion);
  margin-block-end: 3px;
}

.ed-card-title {
  margin: 0 0 4px 0;
  font-family: var(--font-serif);
  font-size: 0.83rem;
  font-weight: 700;
  color: var(--ink-navy);
}

.ed-card-body {
  margin: 0;
  font-size: 0.66rem;
  line-height: 1.38;
  color: var(--text-anthracite);
}

.ed-card-meta {
  margin-block-start: 5px;
  font-family: var(--font-mono);
  font-size: 0.6rem;
  font-weight: 600;
  color: var(--teal-dark);
}

/* Glossary Grid */
.glossary-grid {
  margin: 0;
  display: grid;
  grid-template-columns: repeat(var(--gloss-cols, 3), 1fr);
  gap: 8px 14px;
}

.gloss-entry {
  border-block-start: 0.75px solid var(--rule-hairline);
  padding-block-start: 5px;
  break-inside: avoid;
}

.gloss-term {
  font-family: var(--font-sans);
  font-size: 0.68rem;
  font-weight: 800;
  color: var(--ink-navy);
  margin-block-end: 2px;
}

.gloss-def {
  margin: 0;
  font-size: 0.625rem;
  line-height: 1.34;
  color: var(--text-deck);
  text-wrap: pretty;
}

/* ==========================================================================
   Back Cover (4e de couverture)
   ========================================================================== */

.page-back-cover {
  background: var(--ink-navy);
  color: var(--paper-ivory);
  padding: 0;
  overflow: clip;
}

.bc-geo {
  position: absolute;
  inset: 0;
  inline-size: 100%;
  block-size: 100%;
  pointer-events: none;
}

.bc-inner {
  position: relative;
  z-index: 2;
  inline-size: 100%;
  block-size: 100%;
  display: flex;
  flex-direction: column;
  padding-block: 68px 62px;
  padding-inline: 58px;
}

.bc-brand-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-block-end: 34px;
}

.bc-wordmark {
  font-family: var(--font-serif);
  font-size: 1.05rem;
  font-weight: 800;
  letter-spacing: 0.12em;
  color: var(--paper-ivory);
}

.bc-issue {
  font-size: 0.6rem;
  font-weight: 600;
  letter-spacing: 0.12em;
  color: var(--gold-champagne);
}

.bc-kicker {
  font-size: 0.64rem;
  font-weight: 700;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--copper-vermilion);
  margin-block-end: 10px;
}

.bc-headline {
  margin: 0 0 14px 0;
  font-family: var(--font-serif);
  font-size: 2.35rem;
  font-weight: 700;
  line-height: 1.1;
  color: #fff;
  max-inline-size: 580px;
  text-wrap: balance;
}

.bc-top::after {
  content: "";
  display: block;
  inline-size: 84px;
  block-size: 2.5px;
  background: var(--gold-champagne);
  margin-block-start: 16px;
}

.bc-intro {
  margin: 0;
  font-size: 0.86rem;
  line-height: 1.48;
  color: rgba(250, 248, 244, 0.84);
  max-inline-size: 560px;
}

.bc-truths {
  display: flex;
  flex-direction: column;
  gap: 15px;
  margin-block: 34px 24px;
}

.bc-colophon {
  margin-block-start: auto;
}

.bc-truth-item {
  display: grid;
  grid-template-columns: 44px 1fr;
  gap: 14px;
  align-items: start;
  padding-block: 11px;
  padding-inline: 14px;
  background: rgba(250, 248, 244, 0.05);
  border-inline-start: 3px solid var(--gold-champagne);
  border-radius: 0 3px 3px 0;
}

.bc-truth-num {
  font-family: var(--font-mono);
  font-size: 1.35rem;
  font-weight: 700;
  line-height: 1;
  color: var(--gold-champagne);
}

.bc-truth-title {
  display: block;
  font-family: var(--font-serif);
  font-size: 0.94rem;
  color: #fff;
  margin-block-end: 3px;
}

.bc-truth-body {
  margin: 0;
  font-size: 0.78rem;
  line-height: 1.46;
  color: rgba(250, 248, 244, 0.92);
}

.bc-colophon-rule {
  inline-size: 72px;
  block-size: 2px;
  background: var(--gold-champagne);
  margin-block-end: 12px;
}

.bc-colophon-grid {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 24px;
}

.bc-colophon-text {
  font-size: 0.67rem;
  line-height: 1.48;
  color: rgba(250, 248, 244, 0.76);
  max-inline-size: 520px;
}

.bc-colophon-stamp {
  font-family: var(--font-mono);
  font-size: 0.76rem;
  font-weight: 700;
  text-align: end;
  color: var(--gold-champagne);
  white-space: nowrap;
}

.bc-colophon-stamp span {
  font-size: 0.56rem;
  letter-spacing: 0.12em;
  color: rgba(250, 248, 244, 0.7);
}

/* ==========================================================================
   Print Media — Pixel-Exact US Letter PDF Output
   ========================================================================== */

@page {
  size: 8.5in 11in;
  margin: 0;
}

@media print {
  html, body {
    margin: 0 !important;
    padding: 0 !important;
    background: var(--paper-ivory) !important;
  }

  .screen-nav {
    display: none !important;
  }

  .magazine-stage,
  body.view-spread .magazine-stage {
    display: block !important;
    padding: 0 !important;
    margin: 0 !important;
    gap: 0 !important;
  }

  .mag-page {
    margin: 0 !important;
    box-shadow: none !important;
    border: none !important;
    inline-size: 8.5in !important;
    block-size: 11in !important;
  }
}
'''


# ---------------------------------------------------------------------------
# Main Build Orchestrator (with Two-Pass Chrome Auto-Repair)
# ---------------------------------------------------------------------------

def load_content_parts(version_dir: Path) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    content_dir = version_dir / "content"
    part_files = ["part1_tech.json", "part2_sectors.json", "part3_strategy.json"]
    parts_data: dict[str, dict[str, Any]] = {}
    for pf in part_files:
        p = content_dir / pf
        if not p.is_file():
            raise FileNotFoundError(f"Missing content file: {p}")
        parts_data[pf] = json.loads(p.read_text(encoding="utf-8"))

    p1 = parts_data["part1_tech.json"]
    p2 = parts_data["part2_sectors.json"]
    p3 = parts_data["part3_strategy.json"]

    meta = p1.get("magazine_meta") or {
        "title": "HORIZON AGENTIQUE",
        "subtitle": "Interopérabilité et automatisation agentique dans les services financiers et l'assurance",
        "issue_line": "HORS-SÉRIE • DÉCEMBRE 2026 • PROSPECTIVE 2027–2031",
        "edition_note": "Ancrage Canada / Québec & perspectives internationales • Données vérifiées au 20 décembre 2026",
    }
    cover = p1.get("cover") or {}
    back_cover = p3.get("back_cover") or {}

    all_articles: list[dict[str, Any]] = []
    for part_key, pdata in [("part1_tech", p1), ("part2_sectors", p2), ("part3_strategy", p3)]:
        for art in pdata.get("articles") or []:
            if art.get("id") == "cover":
                if not cover:
                    cover = art
                continue
            if art.get("id") == "back_cover":
                if not back_cover:
                    back_cover = art
                continue
            art_copy = dict(art)
            art_copy["_part"] = part_key
            all_articles.append(art_copy)

    return meta, cover, all_articles, back_cover


def assemble_html_document(
    meta: dict[str, Any],
    cover: dict[str, Any],
    sommaire_article: dict[str, Any] | None,
    all_articles: list[dict[str, Any]],
    interior_plans: list[PagePlan],
    back_cover: dict[str, Any],
    version_dir: Path,
) -> tuple[str, dict[str, int], int]:
    """
    Assemble complete HTML document with exact synchronized page numbers:
      P1: Cover
      P2: Édito (or first interior plan if edito present)
      P3: Sommaire (inserted right after Édito, or P2 if no Édito)
      P4..PN-1: All remaining interior article pages
      PN: Back Cover
    """
    edito_plans = [p for p in interior_plans if p.article.get("id") == "edito"]
    other_plans = [p for p in interior_plans if p.article.get("id") != "edito"]

    # Calculate exact final page map before rendering Sommaire!
    page_map: dict[str, int] = {"cover": 1}
    cur_p = 2
    for ep in edito_plans:
        aid = ep.article.get("id", "edito")
        if aid not in page_map:
            page_map[aid] = cur_p
        cur_p += 1

    sommaire_p = cur_p
    page_map["sommaire"] = sommaire_p
    cur_p += 1

    for op in other_plans:
        aid = op.article.get("id", "")
        if aid and aid not in page_map:
            page_map[aid] = cur_p
        cur_p += 1

    back_cover_p = cur_p
    page_map["back_cover"] = back_cover_p
    total_pages = back_cover_p

    # Render pages in exact order
    rendered_pages: list[str] = [render_cover_page(meta, cover, version_dir)]
    p_cursor = 2
    for ep in edito_plans:
        rendered_pages.append(render_interior_page(ep, p_cursor, meta))
        p_cursor += 1

    rendered_pages.append(
        render_sommaire_page(sommaire_p, sommaire_article, all_articles, page_map, meta, total_pages)
    )
    p_cursor += 1

    for op in other_plans:
        rendered_pages.append(render_interior_page(op, p_cursor, meta))
        p_cursor += 1

    rendered_pages.append(render_back_cover_page(back_cover_p, meta, back_cover))

    nav_html = build_screen_nav(meta, all_articles, page_map, total_pages)
    doc_title = f"{meta.get('title', 'HORIZON AGENTIQUE')} — {meta.get('issue_line', 'Hors-Série')}"

    full_html = f'''<!DOCTYPE html>
<html lang="fr-CA">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(doc_title)}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;0,700;0,800;1,400&family=JetBrains+Mono:wght@500;600;700&family=Playfair+Display:ital,wght@0,600;0,700;0,800;1,600;1,700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  {nav_html}
  <main class="magazine-stage" id="magazine-stage">
    {"".join(rendered_pages)}
  </main>
  {INTERACTIVE_AND_AUDIT_JS}
</body>
</html>
'''
    return full_html, page_map, total_pages


def repair_overflow_plans(
    interior_plans: list[PagePlan],
    audit: dict[str, Any],
    edito_count: int,
) -> bool:
    """
    Inspect Chrome audit results and repair any overflowing interior page by either
    tightening density slightly (for <=32px spills) or cleanly flowing the trailing unit
    onto the next page of the same article. Returns True if any change was made.
    """
    changed = False
    # Build mapping from 1-based page number -> index in interior_plans
    # Order of pages: P1 cover, P2..(1+edito_count) edito, P(2+edito_count) sommaire, rest other_plans, last back_cover
    edito_plans = [p for p in interior_plans if p.article.get("id") == "edito"]
    other_plans = [p for p in interior_plans if p.article.get("id") != "edito"]

    page_to_plan: dict[int, tuple[list[PagePlan], int]] = {}
    p_idx = 2
    for i in range(len(edito_plans)):
        page_to_plan[p_idx] = (edito_plans, i)
        p_idx += 1
    p_idx += 1  # Sommaire
    for i in range(len(other_plans)):
        page_to_plan[p_idx] = (other_plans, i)
        p_idx += 1

    # Process overflowing pages from back to front so index insertions don't shift earlier entries
    overflow_entries = [r for r in (audit.get("pages") or []) if r.get("overflow_y", 0) > 0]
    for r in reversed(overflow_entries):
        pnum = r["page"]
        ov = r["overflow_y"]
        if pnum not in page_to_plan:
            continue
        plan_list, idx = page_to_plan[pnum]
        plan = plan_list[idx]

        # Tier 1: gentle density adjustment for small spills
        if ov <= 30 and plan.density == "":
            plan.density = "page-snug"
            changed = True
            continue
        if ov <= 42 and plan.density in {"", "page-snug"}:
            plan.density = "page-compact"
            changed = True
            continue

        # Tier 2: push last unit(s) to next page of the same article (or create continuation page)
        if len(plan.units) > 1:
            popped = plan.units.pop()
            # If next plan belongs to the same article and is not an opener, prepend to it; else insert a new page
            if idx + 1 < len(plan_list) and plan_list[idx + 1].article.get("id") == plan.article.get("id"):
                plan_list[idx + 1].units.insert(0, popped)
            else:
                new_plan = PagePlan(
                    article=plan.article,
                    is_opener=False,
                    opener_html="",
                    units=[popped],
                    section_label=plan.section_label,
                    page_type=plan.page_type,
                )
                plan_list.insert(idx + 1, new_plan)
            changed = True
        elif plan.density != "page-compact":
            plan.density = "page-compact"
            changed = True

    if changed:
        interior_plans[:] = edito_plans + other_plans
    return changed


def build_magazine(version_dir: Path, use_chrome: bool = True) -> dict[str, Any]:
    version_dir = version_dir.resolve()
    css_path = version_dir / "styles.css"
    html_path = version_dir / "magazine.html"

    # Write deterministic stylesheet first
    css_path.write_text(STYLES_CSS, encoding="utf-8")

    meta, cover, all_articles, back_cover = load_content_parts(version_dir)
    sommaire_article = next((a for a in all_articles if a.get("id") == "sommaire"), None)
    body_articles = [a for a in all_articles if a.get("id") != "sommaire"]

    fig_counter = FigureCounter()
    openers_html: dict[str, str] = {}
    article_units: dict[str, list[FlowUnit]] = {}
    all_units: list[FlowUnit] = []

    for art in body_articles:
        aid = art.get("id") or slugify(art.get("title", "article"))
        art["id"] = aid
        hero_block, units = build_article_units(art, version_dir, fig_counter)
        oh = render_article_opener(art, hero_block, version_dir, fig_counter)
        openers_html[aid] = oh
        article_units[aid] = units
        all_units.extend(units)

    # Pass 1: Real Chrome block measurement
    measurements: dict[str, float] = {}
    if use_chrome and Path(CHROME_PATH).is_file():
        print("[build] Pass 1: measuring exact block heights in Chrome headless...")
        measurements = measure_units_in_chrome(version_dir, "styles.css", openers_html, all_units)
        print(f"[build] Measured {len(measurements)} layout elements.")
    else:
        print("[build] Using calibrated heuristic heights (--no-chrome).")

    apply_measured_heights(all_units, measurements)

    # Paginate each article
    interior_plans: list[PagePlan] = []
    for art in body_articles:
        aid = art["id"]
        opener_h = measurements.get(f"opener:{aid}", 280.0 if art.get("lead_visual") else 135.0)
        plans = paginate_single_article(art, openers_html[aid], opener_h, article_units[aid])
        interior_plans.extend(plans)

    # Assemble initial HTML with synced Sommaire
    full_html, page_map, total_pages = assemble_html_document(
        meta, cover, sommaire_article, all_articles, interior_plans, back_cover, version_dir
    )
    html_path.write_text(full_html, encoding="utf-8")

    # Pass 2: Iterative Chrome full-page verification & zero-overflow auto-repair
    final_audit: dict[str, Any] = {}
    if use_chrome and Path(CHROME_PATH).is_file():
        for attempt in range(1, 5):
            print(f"[build] Pass 2.{attempt}: auditing {total_pages} assembled pages in Chrome...")
            final_audit = audit_rendered_pages_in_chrome(version_dir, "magazine.html")
            ov_pages = final_audit.get("overflow_pages") or []
            if not ov_pages:
                print(f"[build] ZERO overflow confirmed across all {total_pages} pages!")
                break
            print(f"[build] Overflow detected on pages {ov_pages}; repairing layout...")
            edito_count = sum(1 for p in interior_plans if p.article.get("id") == "edito")
            if not repair_overflow_plans(interior_plans, final_audit, edito_count):
                print("[build] No further automatic repair possible; stopping loop.")
                break
            full_html, page_map, total_pages = assemble_html_document(
                meta, cover, sommaire_article, all_articles, interior_plans, back_cover, version_dir
            )
            html_path.write_text(full_html, encoding="utf-8")

    summary = {
        "version_dir": str(version_dir),
        "total_pages": total_pages,
        "page_map": page_map,
        "overflow_pages": final_audit.get("overflow_pages", []),
        "sparse_pages": final_audit.get("sparse_pages", []),
        "broken_images_count": final_audit.get("broken_images_count", 0),
    }
    (version_dir / "pagination_manifest.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"[build] Done: {html_path} ({total_pages} pages). Page map: {page_map}")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Build HORIZON AGENTIQUE magazine HTML/CSS.")
    parser.add_argument("version_dir", nargs="?", default="magazine/v1", help="Target version directory (e.g. magazine/v1)")
    parser.add_argument("--no-chrome", action="store_true", help="Skip Chrome headless measurement & auto-repair")
    args = parser.parse_args()

    build_magazine(Path(args.version_dir), use_chrome=not args.no_chrome)
    return 0


if __name__ == "__main__":
    sys.exit(main())
