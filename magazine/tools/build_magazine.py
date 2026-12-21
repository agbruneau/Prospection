#!/usr/bin/env python3
"""
HORIZON AGENTIQUE — Editorial Magazine Builder (HTML + CSS) — v2 Engine
Deterministic, kiosk-grade US Letter magazine generator with:
  - Two-pass Chrome headless exact-height measurement & zero-overflow auto-repair
  - Dynamic Programming balanced pagination (eliminating half-empty trailing pages)
  - 3 distinct dossier opener templates (hero-full, split-asymmetric, editorial-banner)
  - Zero full-width 1-column narrative prose (balanced 2-column / split rail everywhere)
  - Safe currency-preserving inline Markdown formatter + nowrap orphan/range guards
  - Automatic Sommaire page synchronization using complete toc_blurb entries

Usage:
    python magazine/tools/build_magazine.py magazine/v2
    python magazine/tools/build_magazine.py magazine/v2 --no-chrome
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
import shutil
import subprocess
import sys
import tempfile
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

# Exact US Letter at 96 DPI: 8.5in x 11in = 816px x 1056px
PAGE_W = 816
PAGE_H = 1056
BODY_W = 732        # 816 - 2*42px inline padding
COL_W = 354         # (732 - 24px gap) / 2
BODY_AVAIL_H = 930  # 1056 - top/bottom padding - running header - running footer
BODY_BUDGET_H = 908 # Safe packing ceiling inside 930px frame


# ---------------------------------------------------------------------------
# Text & Inline Formatting Helpers (Zero-$ Loss, Clean Math, Nowrap Guards)
# ---------------------------------------------------------------------------

def esc(text: Any) -> str:
    if text is None:
        return ""
    return html.escape(str(text), quote=True)


def _apply_to_text_nodes(html_str: str, fn: Callable[[str], str]) -> str:
    """Apply a regex/string transform ONLY to text outside HTML tags."""
    parts = re.split(r"(<[^>]+>)", html_str)
    for i in range(0, len(parts), 2):
        if parts[i]:
            parts[i] = fn(parts[i])
    return "".join(parts)


_NOWRAP_PATTERNS: list[re.Pattern[str]] = [
    # Autonomy / numeric ranges: L0–L5, L1–L2, L3–L4, (1–4), (5–8), (9–12), 2027–2031, 2001–2010
    re.compile(r"\bL[0-5]\s*[–\-]\s*L?[0-5]\b"),
    re.compile(r"\(\d+\s*[–\-]\s*\d+\)"),
    re.compile(r"\b(?:19|20)\d{2}\s*[–\-]\s*(?:19|20)\d{2}\b"),
    # Compound technical / regulatory codes: MCP-38, E-23, B-13, B-10, E-21, SR 26-2, 31-368, 11-348, C-27, C-36, 3LoD, T+1, 24/7
    re.compile(r"\b(?:MCP-38|BSIF\s+E-23|E-23|B-13|B-10|E-21|SR\s+26-2|31-368|11-348|C-27|C-36|T\+[01]|24/7|3LoD|COBOL/DB2|COBOL/CICS)\b"),
    # Short trailing pairs prone to orphans: jour 1, 1er mai 2027, 2 déc. 2027, 20 déc. 2026, (déc. 2026), (2025), (2026)
    re.compile(r"\bjour\s+1\b", flags=re.IGNORECASE),
    re.compile(r"\b(?:1er\s+mai\s+2027|2\s+déc\.\s+2027|11\s+oct\.\s+2027|20\s+déc\.\s+2026|9\s+nov\.\s+2026|20\s+nov\.\s+2026)\b"),
    re.compile(r"\((?:déc\.|nov\.|oct\.|avr\.|juill\.|juin|mai|mars|févr\.|janv\.)\s+202[4-9]\)"),
    re.compile(r"\(202[4-9]\)"),
]


def _protect_nowrap(text: str) -> str:
    # Protect comparator + number (e.g. "> 4,77", "< 100", "≥ 5", ">26") from breaking between operator and digit
    text = re.sub(r"(&gt;|&lt;|≥|≤|~)\s*(\d)", r"\1&nbsp;\2", text)
    # Non-breaking space before French high punctuation & numeric units
    text = text.replace(" :", "&nbsp;:").replace(" ;", "&nbsp;;")
    text = text.replace(" !", "&nbsp;!").replace(" ?", "&nbsp;?")
    text = text.replace("« ", "«&nbsp;").replace(" »", "&nbsp;»")
    text = re.sub(
        r"(\d)\s+(%|G\$|M\$|\$|CAD\b|US\b|ms\b|min\b|pts?\b|ans?\b|h\b|j\b|jours?\b|sem\.|mois\b)",
        r"\1&nbsp;\2",
        text,
    )
    # Apply nowrap spans on ranges/codes without nesting
    def _wrap_matches(s: str) -> str:
        for pat in _NOWRAP_PATTERNS:
            s = _apply_to_text_nodes(s, lambda chunk: pat.sub(lambda m: f'<span class="nw">{m.group(0)}</span>', chunk))
        return s

    return _wrap_matches(text)


def fmt_inline(text: Any) -> str:
    """
    Safely escape HTML and render editorial inline Markdown:
      - ***bold italic***, **bold** (including nested *italic*), *italic*
      - Inline math inside backticks (`p = 0,90`, `p^10`, `δ = 0,99`) -> clean italic math (no gray pill)
      - Short role tokens (`sub`, `act`) -> clean italic (no gray pill)
      - Technical identifiers (`gen_ai.agent.*`, `a2a.proto`) -> subtle monospace
      - NEVER strips currency `$` signs!
    """
    s = esc(text)

    # Stash backtick spans first so inner symbols are protected from bold/italic parsing
    code_stash: list[str] = []

    def _stash_code(m: re.Match[str]) -> str:
        inner = m.group(1).strip()
        # Math expressions inside backticks (p = 0,90, p^10, δ = 0,99, k = 10) -> clean typographic italic
        if re.match(r"^[pPkKrRnNδλ]\s*(?:[=<>≤≥≈]\s*[\d,.\-%]+|\^[A-Za-z0-9]+)$", inner):
            formatted = re.sub(r"\^([A-Za-z0-9]+)", r"<sup>\1</sup>", inner)
            code_stash.append(f'<span class="math-inline">{formatted}</span>')
        elif inner in {"sub", "act"}:
            code_stash.append(f'<em class="token-inline">{inner}</em>')
        else:
            code_stash.append(f'<code class="api-code">{inner}</code>')
        return f"\x00CODE{len(code_stash) - 1}\x00"

    s = re.sub(r"`([^`]+)`", _stash_code, s)

    # Protect literal single-star dot-wildcards like gen_ai.agent.*, mcp.*, a2a.* (NEVER touch closing .**)
    s = re.sub(r"([A-Za-z0-9_]\.)\*(?!\*)", "\\1\x00STAR\x00", s)

    # Bold+Italic (***text***) BEFORE bold and italic
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", s)
    # Bold (**text**) — allows nested *italic* inside bold
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    # Italic (*text*)
    s = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"<em>\1</em>", s)
    # Restore protected dot-wildcards
    s = s.replace("\x00STAR\x00", "*")

    # Explicit LaTeX superscript math ONLY (e.g., $p^n$, $p^{10}$) — NEVER touch currency $!
    s = re.sub(r"\$([A-Za-z])\^\{?([A-Za-z0-9]+)\}?(?!\d)\$", r'<span class="math-inline">\1<sup>\2</sup></span>', s)
    s = re.sub(r"\b([pP])\^([nNkK0-9]+)\b", r'<span class="math-inline">\1<sup>\2</sup></span>', s)

    # Apply French Canadian typographic spacing & nowrap orphan/range guards on text nodes ONLY
    s = _apply_to_text_nodes(s, _protect_nowrap)

    # Restore stashed code/math spans
    for idx, ch in enumerate(code_stash):
        s = s.replace(f"\x00CODE{idx}\x00", ch)
    return s


def word_count(text: Any) -> int:
    if not text:
        return 0
    return len(re.findall(r"\S+", str(text)))


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(text).lower()).strip("-")
    return s or "section"


def resolve_asset_rel(version_dir: Path, asset_id: str | None) -> tuple[str | None, str]:
    """Resolve an asset_id to a relative path from version_dir, plus asset kind ('img'|'svg'|'other')."""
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

    default_sub = "assets/charts" if ext == ".svg" else "assets/illustrations"
    return f"{default_sub}/{fname}", kind


def classify_verified_tag(tag: str | None) -> str:
    """Return semantic badge class ('verified' | 'prospective' | 'mixed') per style_guide.md."""
    if not tag:
        return "verified"
    low = tag.lower()
    has_v = any(k in low for k in ("vérifi", "verifi", "20 déc", "2026", "état de l'art"))
    has_p = any(k in low for k in ("prospect", "2027", "2031", "scénario", "horizon", "cible"))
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
        # Add narrow-letter drop-cap class for crisp kerning on I, U, P, À, É, L
        first_ch = str(text).lstrip()[:1].upper()
        narrow_cls = " lead-paragraph--narrow-cap" if first_ch in {"I", "Î", "J", "L", "U", "P"} else ""
        return f'<p class="lead-paragraph{narrow_cls}" data-block-type="lead_paragraph">{fmt_inline(text)}</p>'
    if btype == "subhead":
        return f'<h2 class="article-subhead" data-block-type="subhead">{fmt_inline(text)}</h2>'
    if btype in {"bullet_list", "list"}:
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
    variant = block.get("variant", "dark")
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
            f'<div class="stat-value">{fmt_inline(val)}</div>'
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

    num_cols: set[int] = set()
    if rows:
        for c_idx in range(len(headers)):
            col_vals = [str(r[c_idx]) for r in rows if isinstance(r, list) and c_idx < len(r)]
            if col_vals and sum(_cell_looks_numeric(v) for v in col_vals) >= max(1, int(0.6 * len(col_vals))):
                num_cols.add(c_idx)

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

    title_html = f'<div class="tc-head"><h3 class="tc-title">{fmt_inline(title)}</h3></div>' if title else ""
    foot_html = f'<div class="tc-foot">{fmt_inline(footnote)}</div>' if footnote else ""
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
            f'<div class="tl-marker"><span class="tl-dot"></span><span class="tl-date">{fmt_inline(date)}</span>{tag_html}</div>'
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
    dense_cls = " glossary-block--24" if len(items) >= 21 else ""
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
        f'<div class="glossary-block{dense_cls}" data-block-type="glossary" style="--gloss-cols:{cols}">'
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
# Editorial Units & 3 Distinct Article Openers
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
    col_height: float = 60.0  # height at single prose column width (354px)


def sidebar_fits_rail(block: dict[str, Any]) -> bool:
    if block.get("type") == "pullquote":
        return word_count(block.get("text")) <= 65
    if block.get("type") == "sidebar":
        w = word_count(block.get("body") or block.get("text"))
        bullets = normalize_list_items(block, ("bullets", "items", "points"))
        bw = sum(word_count(b if isinstance(b, str) else json.dumps(b, ensure_ascii=False)) for b in bullets)
        return (w + bw) <= 145 and len(bullets) <= 5
    return False


def build_article_units(
    article: dict[str, Any],
    version_dir: Path,
    fig_counter: FigureCounter,
) -> tuple[dict[str, Any] | None, list[FlowUnit]]:
    art_id = article.get("id", "article")
    raw_blocks = list(article.get("blocks") or [])
    lead_vis = article.get("lead_visual")

    hero_block: dict[str, Any] | None = None
    if isinstance(lead_vis, str) and lead_vis.strip():
        hero_block = {"type": "visual", "asset_id": lead_vis.strip(), "layout": "hero"}
    elif isinstance(lead_vis, dict) and lead_vis.get("asset_id"):
        hero_block = {**lead_vis, "type": "visual", "layout": "hero"}

    if hero_block and raw_blocks:
        hero_name = os.path.basename(str(hero_block["asset_id"]))
        deduped = []
        for b in raw_blocks:
            if b.get("type") == "visual" and os.path.basename(str(b.get("asset_id", ""))) == hero_name:
                if not hero_block.get("title") and b.get("title"):
                    hero_block["title"] = b["title"]
                if not hero_block.get("caption") and b.get("caption"):
                    hero_block["caption"] = b["caption"]
                continue
            deduped.append(b)
        raw_blocks = deduped
    elif not hero_block and raw_blocks:
        if raw_blocks[0].get("type") == "visual" and str(raw_blocks[0].get("asset_id", "")).startswith("art_"):
            hero_block = {**raw_blocks.pop(0), "layout": "hero"}

    units: list[FlowUnit] = []
    idx = 0
    rail_flip = 0
    u_counter = 0

    while idx < len(raw_blocks):
        b = raw_blocks[idx]
        btype = b.get("type", "paragraph")

        if btype in PROSE_TYPES:
            look = idx
            prose_run = []
            words_acc = 0
            while look < len(raw_blocks) and raw_blocks[look].get("type") in PROSE_TYPES and len(prose_run) < 3:
                nb = raw_blocks[look]
                nw = word_count(nb.get("text") or nb.get("body"))
                if prose_run and words_acc + nw > 220:
                    break
                prose_run.append(nb)
                words_acc += nw
                look += 1

            while prose_run and prose_run[-1].get("type") == "subhead":
                prose_run.pop()
                look -= 1

            prev_is_lone_lead = (
                len(units) >= 1
                and units[-1].kind == "prose_item"
                and (len(units) == 1 or units[-2].kind != "prose_item")
                and any(pb.get("type") == "lead_paragraph" for pb in units[-1].prose_blocks)
            )
            if (
                not prev_is_lone_lead
                and prose_run
                and words_acc >= 50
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

            if btype == "subhead" and idx + 1 < len(raw_blocks) and raw_blocks[idx + 1].get("type") in PROSE_TYPES:
                # If subhead + 2 short paragraphs directly introduce a visual, keep them glued together
                if (
                    idx + 3 < len(raw_blocks)
                    and raw_blocks[idx + 1].get("type") == "paragraph"
                    and raw_blocks[idx + 2].get("type") == "paragraph"
                    and raw_blocks[idx + 3].get("type") == "visual"
                    and (word_count(raw_blocks[idx + 1].get("text")) + word_count(raw_blocks[idx + 2].get("text"))) <= 135
                ):
                    trio = [b, raw_blocks[idx + 1], raw_blocks[idx + 2]]
                    u_counter += 1
                    units.append(
                        FlowUnit(
                            uid=f"{art_id}_u{u_counter}",
                            kind="prose_item",
                            prose_blocks=trio,
                            html="".join(render_prose_item(x) for x in trio),
                        )
                    )
                    idx += 3
                    continue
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

        if btype in RAIL_TYPES and sidebar_fits_rail(b):
            look = idx + 1
            prose_run = []
            words_acc = 0
            while look < len(raw_blocks) and raw_blocks[look].get("type") in PROSE_TYPES and len(prose_run) < 3:
                nb = raw_blocks[look]
                nw = word_count(nb.get("text") or nb.get("body"))
                if prose_run and words_acc + nw > 220:
                    break
                prose_run.append(nb)
                words_acc += nw
                look += 1
            while prose_run and prose_run[-1].get("type") == "subhead":
                prose_run.pop()
                look -= 1

            if prose_run and words_acc >= 50:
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


def resolve_opener_style(article: dict[str, Any], hero_block: dict[str, Any] | None) -> str:
    if not hero_block:
        return "typographic"
    explicit = str(article.get("opener_style") or "").strip().lower()
    if explicit in {"hero-full", "split-asymmetric", "editorial-banner"}:
        return explicit
    # Distinct sensible defaults across Partie II even if JSON omits opener_style
    aid = article.get("id", "")
    if aid == "gestion-patrimoine":
        return "split-asymmetric"
    if aid == "assurance-iard-reassurance":
        return "editorial-banner"
    return "hero-full"


def render_article_opener(
    article: dict[str, Any],
    hero_block: dict[str, Any] | None,
    version_dir: Path,
    fig_counter: FigureCounter,
) -> str:
    section = article.get("section") or "DOSSIER"
    kicker = article.get("kicker") or section
    title = article.get("title") or ""
    deck = article.get("deck") or ""
    reading_time = article.get("reading_time") or ""
    verified_tag = article.get("verified_tag") or ""
    v_cls = classify_verified_tag(verified_tag)
    style = resolve_opener_style(article, hero_block)

    meta_pills = []
    if verified_tag:
        if v_cls == "mixed":
            dot = '<span class="pill-dots" aria-hidden="true"><span class="pdot pdot--teal"></span><span class="pdot pdot--copper"></span></span>'
            bcls = "meta-pill meta-pill--mixed badge-dual"
        elif v_cls == "prospective":
            dot = '<span class="pdot pdot--copper" aria-hidden="true"></span>'
            bcls = "meta-pill meta-pill--prospective badge-prospective"
        else:
            dot = '<span class="pdot pdot--teal" aria-hidden="true"></span>'
            bcls = "meta-pill meta-pill--verified badge-verified"
        meta_pills.append(f'<span class="{bcls}">{dot}{esc(verified_tag)}</span>')
    if reading_time:
        meta_pills.append(f'<span class="meta-pill meta-pill--time">Lecture&nbsp;: {esc(reading_time)}</span>')

    meta_html = f'<div class="article-meta-bar">{"".join(meta_pills)}</div>' if meta_pills else ""
    deck_html = f'<p class="article-deck">{fmt_inline(deck)}</p>' if deck else ""

    # Template 2: Split-Asymmetric (Monocle editorial 2-col opener: artwork left + title/deck right)
    if style == "split-asymmetric" and hero_block:
        asset_id = hero_block.get("asset_id") or ""
        rel_path, _ = resolve_asset_rel(version_dir, asset_id)
        htitle = hero_block.get("title") or ""
        hcap = hero_block.get("caption") or ""
        cap_parts = []
        if htitle:
            cap_parts.append(f'<strong class="fig-title">{fmt_inline(htitle)}</strong>')
        if hcap:
            cap_parts.append(f' · <span class="fig-desc">{fmt_inline(hcap)}</span>' if htitle else fmt_inline(hcap))
        cap_html = f'<figcaption class="visual-caption">{"".join(cap_parts)}</figcaption>' if cap_parts else ""
        return (
            f'<div class="article-opener article-opener--split" data-opener-style="split-asymmetric">'
            f'<div class="opener-top-row">'
            f'<span class="article-kicker">{esc(kicker)}</span>'
            f'{meta_html}'
            f'</div>'
            f'<div class="opener-split-grid">'
            f'<div class="opener-split-copy">'
            f'<div class="opener-accent-bar" aria-hidden="true"></div>'
            f'<h1 class="article-title article-title--split">{fmt_inline(title)}</h1>'
            f'{deck_html}'
            f'</div>'
            f'<figure class="opener-split-media" data-block-type="visual" data-asset="{esc(os.path.basename(str(asset_id)))}">'
            f'<div class="opener-split-frame"><img src="{esc(rel_path)}" alt="{esc(htitle or title)}" loading="eager" decoding="sync"></div>'
            f'{cap_html}'
            f'</figure>'
            f'</div>'
            f'<hr class="opener-rule" aria-hidden="true">'
            f'</div>'
        )

    # Template 3: Editorial-Banner (Full-width dramatic artwork banner with dark scrim overlay for H1 + deck)
    if style == "editorial-banner" and hero_block:
        asset_id = hero_block.get("asset_id") or ""
        rel_path, _ = resolve_asset_rel(version_dir, asset_id)
        htitle = hero_block.get("title") or ""
        hcap = hero_block.get("caption") or ""
        cap_parts = []
        if htitle:
            cap_parts.append(f'<strong class="fig-title">{fmt_inline(htitle)}</strong>')
        if hcap:
            cap_parts.append(f' · <span class="fig-desc">{fmt_inline(hcap)}</span>' if htitle else fmt_inline(hcap))
        cap_html = f'<figcaption class="visual-caption">{"".join(cap_parts)}</figcaption>' if cap_parts else ""
        return (
            f'<div class="article-opener article-opener--banner" data-opener-style="editorial-banner">'
            f'<figure class="opener-banner-fig" data-block-type="visual" data-asset="{esc(os.path.basename(str(asset_id)))}">'
            f'<div class="opener-banner-box">'
            f'<img src="{esc(rel_path)}" alt="{esc(htitle or title)}" class="opener-banner-img" loading="eager" decoding="sync">'
            f'<div class="opener-banner-scrim" aria-hidden="true"></div>'
            f'<div class="opener-banner-content">'
            f'<div class="opener-banner-top">'
            f'<span class="banner-kicker">{esc(kicker)}</span>'
            f'{meta_html}'
            f'</div>'
            f'<div class="opener-banner-bottom">'
            f'<h1 class="article-title article-title--banner">{fmt_inline(title)}</h1>'
            f'<p class="article-deck article-deck--banner">{fmt_inline(deck)}</p>'
            f'</div>'
            f'</div>'
            f'</div>'
            f'{cap_html}'
            f'</figure>'
            f'</div>'
        )

    # Template 1 (hero-full) & typographic opener
    hero_html = render_visual(hero_block, version_dir, fig_counter, is_hero=True) if hero_block else ""
    return (
        f'<div class="article-opener article-opener--{style}" data-opener-style="{style}">'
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
    """
    Render a page's sequence of FlowUnits.
    STRICT v2 RULE: ZERO full-width 1-column narrative prose!
    All narrative prose runs flow in balanced 2-column magazine grids (`.prose-2col`),
    and when a short prose run (<= 2 paragraphs) starts with a subhead, the subhead
    cleanly spans both columns (`column-span: all`) so the prose beneath balances 50/50.
    """
    out: list[str] = []
    prose_buf: list[FlowUnit] = []

    def flush_prose() -> None:
        if not prose_buf:
            return
        flat_blocks = [b for u in prose_buf for b in u.prose_blocks]
        inner = "".join(u.html for u in prose_buf)
        para_count = sum(1 for b in flat_blocks if b.get("type", "paragraph") in {"lead_paragraph", "paragraph"})
        starts_subhead = bool(flat_blocks) and flat_blocks[0].get("type") == "subhead"
        cls = "prose-2col prose-2col--headspan" if (starts_subhead and para_count <= 2) else "prose-2col"
        out.append(f'<div class="{cls}">{inner}</div>')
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

def is_noel_theme(meta: dict[str, Any], version_dir: Path) -> bool:
    return str(meta.get("theme") or "").lower() == "noel" or "noel" in version_dir.name.lower()


def render_cover_page(meta: dict[str, Any], cover: dict[str, Any], version_dir: Path) -> str:
    noel = is_noel_theme(meta, version_dir)
    mag_title = meta.get("title") or "HORIZON AGENTIQUE"
    issue_line = meta.get("issue_line") or "HORS-SÉRIE • DÉCEMBRE 2026 • PROSPECTIVE 2027–2031"
    subtitle = meta.get("subtitle") or ""
    edition_note = meta.get("edition_note") or "Ancrage Canada / Québec & perspectives internationales • Données vérifiées au 20 décembre 2026"

    kicker = cover.get("kicker") or "DOSSIER SPÉCIAL"
    headline = cover.get("headline") or "Agents IA : la finance passe à l'action"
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

    barcode_label = "NOËL-2026 · QC/CA" if noel else "HS-2026-12 · QC/CA"
    barcode_svg = (
        '<svg class="cover-barcode ui-icon" viewBox="0 0 108 32" width="108" height="32" aria-hidden="true">'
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
        f'<text x="54" y="29.5" text-anchor="middle" font-family="JetBrains Mono, Consolas, monospace" '
        f'font-size="6.2" font-weight="600" fill="#0D1B2A" letter-spacing="1.2">{barcode_label}</text>'
        '</svg>'
    )

    if noel:
        masthead_ornament = (
            '<div class="cover-noel-ornament" aria-hidden="true">'
            '<span class="noel-line"></span>'
            '<svg class="noel-star-icon ui-icon" viewBox="0 0 24 24" width="16" height="16">'
            '<path d="M12 1 L13.8 8.6 L21 6 L15.4 10.8 L23 12 L15.4 13.2 L21 18 L13.8 15.4 L12 23 L10.2 15.4 L3 18 L8.6 13.2 L1 12 L8.6 10.8 L3 6 L10.2 8.6 Z" fill="#D4A24C"/>'
            '</svg>'
            '<span class="noel-line"></span>'
            '</div>'
        )
    else:
        masthead_ornament = '<div class="cover-masthead-rule" aria-hidden="true"></div>'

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
        {masthead_ornament}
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
    """Render synchronized Table of Contents page using exact page numbers & complete toc_blurb (zero '...')."""
    groups = [
        ("I", "Ouverture & Fondations technologiques", "part1_tech"),
        ("II", "Terrains sectoriels — Finance & Assurance", "part2_sectors"),
        ("III", "Gouvernance, Économie & Prospective 2031", "part3_strategy"),
    ]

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
            # Prefer bespoke complete toc_blurb; fall back to first complete sentence of deck (never mid-phrase '...')
            blurb = (a.get("toc_blurb") or "").strip()
            if not blurb:
                raw_deck = (a.get("deck") or "").strip()
                first_sent = re.split(r"(?<=[.!?])\s+", raw_deck)[0] if raw_deck else ""
                blurb = first_sent if len(first_sent) <= 115 else raw_deck
            vtag = a.get("verified_tag") or ""
            vcls = classify_verified_tag(vtag)
            dot = f'<span class="toc-dot toc-dot--{vcls}" title="{esc(vtag)}"></span>' if vtag else ""
            rows.append(
                f'<a class="toc-entry" href="#page-{pno_str}">'
                f'<span class="toc-folio">{pno_str}</span> '
                f'<span class="toc-info">'
                f'<span class="toc-kicker">{dot}{esc(kicker)}</span> '
                f'<span class="toc-art-title">{fmt_inline(atitle)}</span> '
                f'<span class="toc-art-deck">{fmt_inline(blurb)}</span>'
                f'</span>'
                f'</a>'
            )
        groups_html.append(
            f'<div class="toc-group">'
            f'<div class="toc-group-head"><span class="toc-roman">{numeral}</span><h2 class="toc-group-title">{esc(gtitle)}</h2></div>'
            f'<div class="toc-list">{"".join(rows)}</div>'
            f'</div>'
        )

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
    noel: bool = False,
) -> str:
    mag_title = meta.get("title") or "HORIZON AGENTIQUE"
    issue_line = meta.get("issue_line") or "HORS-SÉRIE • DÉCEMBRE 2026 • PROSPECTIVE 2027–2031"
    kicker = back_cover.get("kicker") or "SYNTHÈSE EXÉCUTIVE • À GARDER SUR VOTRE BUREAU"
    headline = back_cover.get("headline") or "Les 5 vérités de la finance agentique"
    intro = back_cover.get("intro") or back_cover.get("subhead") or ""
    truths = back_cover.get("truths") or back_cover.get("points") or []
    colophon = back_cover.get("colophon") or meta.get("edition_note") or ""
    holiday_greeting = back_cover.get("holiday_greeting") or ("Joyeuses Fêtes et excellente lecture — Cap sur 2027" if noel else "")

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

    if noel:
        deco_svg = (
            '<svg class="bc-geo ui-icon" viewBox="0 0 816 1056" preserveAspectRatio="none" aria-hidden="true">'
            '<line x1="48" y1="44" x2="768" y2="44" stroke="#D4A24C" stroke-opacity="0.42" stroke-width="1"/>'
            '<line x1="48" y1="1012" x2="768" y2="1012" stroke="#D4A24C" stroke-opacity="0.42" stroke-width="1"/>'
            # Refined geometric winter constellation & minimalist 8-point snowflake in upper-right corner (clear of header text)
            '<circle cx="704" cy="184" r="68" fill="none" stroke="#D4A24C" stroke-opacity="0.16" stroke-width="0.9"/>'
            '<circle cx="704" cy="184" r="40" fill="none" stroke="#19534B" stroke-opacity="0.45" stroke-width="1"/>'
            '<g stroke="#D4A24C" stroke-opacity="0.45" stroke-width="1" stroke-linecap="round">'
            '<line x1="704" y1="146" x2="704" y2="222"/><line x1="666" y1="184" x2="742" y2="184"/>'
            '<line x1="677" y1="157" x2="731" y2="211"/><line x1="731" y1="157" x2="677" y2="211"/>'
            '<polyline points="697,156 704,163 711,156" fill="none"/><polyline points="697,212 704,205 711,212" fill="none"/>'
            '<polyline points="676,177 683,184 676,191" fill="none"/><polyline points="732,177 725,184 732,191" fill="none"/>'
            '</g>'
            '<polygon points="704,174 706.8,181.2 714,184 706.8,186.8 704,194 701.2,186.8 694,184 701.2,181.2" fill="#D4A24C" fill-opacity="0.72"/>'
            # Subtle constellation companion stars
            '<line x1="606" y1="148" x2="666" y2="184" stroke="#D4A24C" stroke-opacity="0.16" stroke-width="0.7" stroke-dasharray="2 4"/>'
            '<line x1="638" y1="240" x2="704" y2="222" stroke="#D4A24C" stroke-opacity="0.16" stroke-width="0.7" stroke-dasharray="2 4"/>'
            '<polygon points="606,141 607.6,146.4 613,148 607.6,149.6 606,155 604.4,149.6 599,148 604.4,146.4" fill="#D4A24C" fill-opacity="0.58"/>'
            '<polygon points="638,234 639.4,238.6 644,240 639.4,241.4 638,246 636.6,241.4 632,240 636.6,238.6" fill="#D4A24C" fill-opacity="0.46"/>'
            '<circle cx="572" cy="176" r="1.8" fill="#D4A24C" fill-opacity="0.42"/>'
            '<circle cx="754" cy="248" r="2" fill="#A82A3B" fill-opacity="0.55"/>'
            '</svg>'
        )
    else:
        deco_svg = (
            '<svg class="bc-geo ui-icon" viewBox="0 0 816 1056" preserveAspectRatio="none" aria-hidden="true">'
            '<line x1="48" y1="44" x2="768" y2="44" stroke="#D4A24C" stroke-opacity="0.38" stroke-width="1"/>'
            '<line x1="48" y1="1012" x2="768" y2="1012" stroke="#D4A24C" stroke-opacity="0.38" stroke-width="1"/>'
            '<circle cx="710" cy="145" r="88" fill="none" stroke="#D4A24C" stroke-opacity="0.18" stroke-width="1"/>'
            '<circle cx="710" cy="145" r="54" fill="none" stroke="#1D6F78" stroke-opacity="0.30" stroke-width="1"/>'
            '<line x1="622" y1="145" x2="798" y2="145" stroke="#D4A24C" stroke-opacity="0.16" stroke-width="1"/>'
            '</svg>'
        )

    intro_html = f'<p class="bc-intro">{fmt_inline(intro)}</p>' if intro else ""
    greeting_html = (
        f'<div class="bc-holiday-greeting"><span class="bc-star" aria-hidden="true">✦</span> {fmt_inline(holiday_greeting)} <span class="bc-star" aria-hidden="true">✦</span></div>'
        if holiday_greeting
        else ""
    )
    stamp_html = 'NOËL 2026<br><span>ÉDITION DES FÊTES</span>' if noel else 'DÉC. 2026<br><span>ÉDITION SPÉCIALE</span>'
    anchor_sep = '<span class="bc-sep">✦</span>' if noel else '<span class="bc-sep">•</span>'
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
    {greeting_html}
    <div class="bc-anchor-strip">
      <span>ÉTAT DE L'ART VÉRIFIÉ ≤ 20 DÉC. 2026</span>
      {anchor_sep}
      <span>PROSPECTIVE 2027–2031</span>
      {anchor_sep}
      <span>CANADA · QUÉBEC · MONDE</span>
    </div>
    <footer class="bc-colophon">
      <div class="bc-colophon-rule"></div>
      <div class="bc-colophon-grid">
        <div class="bc-colophon-text">{fmt_inline(colophon)}</div>
        <div class="bc-colophon-stamp">{stamp_html}</div>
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
    if str(meta.get("theme") or "").lower() == "noel":
        label = 'Édition des Fêtes • Décembre 2026 <span class="rf-star" aria-hidden="true">✦</span> Prospective 2027–2031'
    else:
        label = 'Hors-Série Décembre 2026 • Prospective 2027–2031'
    return (
        f'<footer class="page-footer">'
        f'<span class="rf-meta">{label}</span>'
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


def run_chrome_dump_dom(url: str, timeout: int = 45, budget_ms: int = 7500) -> str:
    prof = _prepare_chrome_hyphen_profile()
    try:
        cmd = [
            CHROME_PATH,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-extensions",
        ]
        if prof is not None:
            cmd.append(f"--user-data-dir={prof.name}")
        cmd.extend([
            f"--virtual-time-budget={budget_ms}",
            "--dump-dom",
            url,
        ])
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        if res.returncode != 0 and not res.stdout:
            raise RuntimeError(f"Chrome --dump-dom failed ({res.returncode}): {res.stderr[:400]}")
        return res.stdout
    finally:
        if prof is not None:
            prof.cleanup()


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
<html lang="fr">
<head>
<meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;0,700;0,800;1,400&family=JetBrains+Mono:wght@500;600;700&family=Playfair+Display:ital,wght@0,600;0,700;0,800;1,600;1,700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{esc(css_rel)}">
<style>
body {{ background: #fff; margin: 0; padding: 0; }}
.m-full {{ inline-size: {BODY_W}px; display: flow-root; }}
.m-col  {{ inline-size: {COL_W}px; display: flow-root; }}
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
    if not Path(CHROME_PATH).is_file():
        return {"pages": [], "chrome_available": False}
    serve_root = version_dir.parent
    rel_url_path = f"{version_dir.name}/{html_name}?audit=1"
    with LocalStaticServer(serve_root) as srv:
        dom = run_chrome_dump_dom(f"http://127.0.0.1:{srv.port}/{rel_url_path}", budget_ms=9000)
    data = extract_json_script(dom, "audit-report")
    return data or {"pages": [], "error": "missing audit-report"}


# ---------------------------------------------------------------------------
# Height Estimation & DP Balanced Pagination (Zero Half-Empty Pages!)
# ---------------------------------------------------------------------------

def fallback_estimate_heights(units: list[FlowUnit]) -> None:
    for u in units:
        if u.kind == "prose_item":
            wc = sum(word_count(b.get("text") or b.get("body")) for b in u.prose_blocks)
            has_sub = any(b.get("type") == "subhead" for b in u.prose_blocks)
            lines_col = max(2, math.ceil(wc / 7.2))
            u.col_height = lines_col * 19.5 + (28 if has_sub else 10)
            u.est_height = u.col_height * 0.58
        elif u.kind == "split":
            pw = sum(word_count(b.get("text") or b.get("body")) for b in u.prose_blocks)
            rw = word_count((u.rail_block or {}).get("text") or (u.rail_block or {}).get("body"))
            u.est_height = max(pw * 2.0 + 30, rw * 2.6 + 80, 170)
        else:
            bt = u.block.get("type")
            if bt == "visual":
                u.est_height = 390
            elif bt == "stat_strip":
                u.est_height = 120
            elif bt == "table_card":
                u.est_height = 70 + len(u.block.get("rows") or []) * 32
            elif bt == "timeline":
                n = len(normalize_list_items(u.block, ("items", "events", "steps", "milestones", "horizons")))
                u.est_height = 175 if n <= 4 else 55 + n * 52
            elif bt == "takeaway_box":
                n = len(normalize_list_items(u.block, ("points", "items", "bullets")))
                u.est_height = 85 + math.ceil(n / 2) * 46
            elif bt == "glossary":
                n = len(normalize_list_items(u.block, ("items", "terms", "entries")))
                u.est_height = 50 + math.ceil(n / 3) * (66 if n >= 21 else 86)
            elif bt in {"cards", "card_grid", "scenarios", "roles"}:
                n = len(normalize_list_items(u.block, ("items", "cards", "entries")))
                u.est_height = 50 + math.ceil(n / 3) * 145
            else:
                u.est_height = 145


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


def estimate_sequence_height(units: list[FlowUnit], gap: float = 13.0) -> float:
    """Estimate total rendered height of a page's units with 2-col prose everywhere."""
    total = 0.0
    prose_run: list[FlowUnit] = []
    block_groups = 0

    def flush_prose() -> None:
        nonlocal total, block_groups
        if not prose_run:
            return
        block_groups += 1
        flat_blocks = [b for u in prose_run for b in u.prose_blocks]
        para_count = sum(1 for b in flat_blocks if b.get("type", "paragraph") in {"lead_paragraph", "paragraph"})
        starts_subhead = bool(flat_blocks) and flat_blocks[0].get("type") == "subhead"
        sum_col = sum(u.col_height for u in prose_run)
        if starts_subhead and para_count <= 2:
            # Subhead spans full width (~30px) + remaining paragraph(s) balanced in 2 cols
            h = 30.0 + max(24.0, math.ceil(max(0.0, sum_col - 30.0) / 2.0) + 14.0)
        else:
            max_col = max(u.col_height for u in prose_run)
            h = max(max_col * 0.72, math.ceil(sum_col / 2.0) + 18.0)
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
    density: str = ""  # "" | "page-snug" | "page-compact" | "page-airy"
    section_label: str = ""
    page_type: str = "article"


def _dp_balanced_partition(
    units: list[FlowUnit],
    opener_h: float,
    num_pages: int,
    max_page_h: float,
    gap: float = 13.0,
    scale: float = 1.0,
) -> list[list[FlowUnit]] | None:
    """
    Find an optimal contiguous partition of `units` into exactly `num_pages` pages
    such that every page height <= max_page_h and the MINIMUM page fill is maximized
    (eliminating greedy 95%/95%/51% imbalances in favor of 83%/82%/80%!).
    """
    n = len(units)
    if num_pages <= 0 or n < num_pages:
        return None

    # Precompute page heights h_seg(p_idx, i, j) for slice units[i:j]
    def seg_h(is_first: bool, i: int, j: int) -> float:
        base = (opener_h * scale + gap) if is_first else 0.0
        return base + estimate_sequence_height(units[i:j], gap=gap) * scale

    if num_pages == 1:
        h = seg_h(True, 0, n)
        return [list(units)] if h <= max_page_h else None

    # dp[k][j] = (best_score, prev_i) where best_score = (min_h, -variance_proxy)
    # Using small n (~6..24) and k (~2..4), exact DP runs in microseconds!
    INF_NEG = (-1e9, -1e9)
    dp: list[list[tuple[float, float]]] = [[INF_NEG] * (n + 1) for _ in range(num_pages + 1)]
    parent: list[list[int]] = [[-1] * (n + 1) for _ in range(num_pages + 1)]

    # Base case k = 1 (opener page: units[0:j])
    for j in range(1, n - num_pages + 2):
        h = seg_h(True, 0, j)
        if h <= max_page_h:
            dp[1][j] = (h, -abs(h - 815.0))
            parent[1][j] = 0

    for k in range(2, num_pages + 1):
        for j in range(k, n - (num_pages - k) + 1):
            best = INF_NEG
            best_i = -1
            for i in range(k - 1, j):
                if dp[k - 1][i] == INF_NEG:
                    continue
                h = seg_h(False, i, j)
                if h > max_page_h:
                    continue
                prev_min, prev_pen = dp[k - 1][i]
                cand = (min(prev_min, h), prev_pen - abs(h - 815.0))
                if cand > best:
                    best = cand
                    best_i = i
            dp[k][j] = best
            parent[k][j] = best_i

    if dp[num_pages][n] == INF_NEG:
        return None

    # Reconstruct slices
    slices: list[list[FlowUnit]] = []
    cur = n
    for k in range(num_pages, 0, -1):
        prev = parent[k][cur]
        slices.append(list(units[prev:cur]))
        cur = prev
    slices.reverse()
    return slices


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
    target_pages = int(article.get("target_pages") or 0)

    if not units:
        return [PagePlan(article=article, is_opener=True, opener_html=opener_html, units=[], section_label=section_label, page_type=page_type)]

    # 1-page articles (Édito, Carnet final): fit cleanly on 1 page
    if target_pages == 1:
        full_h = opener_h + 13.0 + estimate_sequence_height(units)
        if full_h <= BODY_AVAIL_H + 65:
            dens = "" if full_h <= BODY_BUDGET_H else ("page-snug" if full_h <= BODY_AVAIL_H + 22 else "page-compact")
            return [PagePlan(article=article, is_opener=True, opener_html=opener_html, units=list(units), density=dens, section_label=section_label, page_type=page_type)]

    # Try exact DP balanced partition starting from minimal feasible page count!
    total_raw = opener_h + 13.0 + estimate_sequence_height(units)
    min_k = max(1, math.ceil(total_raw / (BODY_AVAIL_H + 20.0)))
    if target_pages >= 2:
        cand_ks = sorted(set([target_pages, min_k, min_k + 1, target_pages + 1]))
    else:
        cand_ks = [min_k, min_k + 1, min_k + 2]

    chosen_slices: list[list[FlowUnit]] | None = None

    for k in cand_ks:
        if k > len(units):
            continue
        # First try standard normal spacing
        slices = _dp_balanced_partition(units, opener_h, k, max_page_h=budget_h, gap=13.0, scale=1.0)
        if slices is not None:
            chosen_slices = slices
            break
        # Next try gentle snug spacing (especially to stay on exact target_pages without spilling!)
        if k <= max(target_pages, min_k):
            slices_snug = _dp_balanced_partition(units, opener_h, k, max_page_h=BODY_AVAIL_H + 34.0, gap=9.5, scale=0.93)
            if slices_snug is not None:
                chosen_slices = slices_snug
                break
            # If target_pages explicitly set, allow compact density on tight pages (Chrome Pass 2 verifies 0 overflow)
            if target_pages >= 2 and k == target_pages:
                slices_cmp = _dp_balanced_partition(units, opener_h, k, max_page_h=BODY_AVAIL_H + 55.0, gap=8.0, scale=0.89)
                if slices_cmp is not None:
                    chosen_slices = slices_cmp
                    break

    if chosen_slices is not None:
        plans: list[PagePlan] = []
        for idx, sl in enumerate(chosen_slices):
            base = (opener_h + 13.0) if idx == 0 else 0.0
            raw_h = base + estimate_sequence_height(sl, gap=13.0)
            # Assign density PER PAGE so roomy pages keep full generous scale!
            if raw_h <= BODY_BUDGET_H:
                dens = ""
            elif raw_h <= BODY_AVAIL_H + 30.0:
                dens = "page-snug"
            else:
                dens = "page-compact"
            plans.append(
                PagePlan(
                    article=article,
                    is_opener=(idx == 0),
                    opener_html=opener_html if idx == 0 else "",
                    units=sl,
                    density=dens,
                    section_label=section_label,
                    page_type=page_type,
                )
            )
        return plans

    # Fallback greedy packer if a single huge block exceeds budget
    pages: list[PagePlan] = []
    cur_units: list[FlowUnit] = []
    is_first = True
    for u in units:
        base = (opener_h + 13.0) if is_first else 0.0
        if base + estimate_sequence_height(cur_units + [u]) <= budget_h or not cur_units:
            cur_units.append(u)
        else:
            pages.append(PagePlan(article=article, is_opener=is_first, opener_html=opener_html if is_first else "", units=cur_units, section_label=section_label, page_type=page_type))
            is_first = False
            cur_units = [u]
    if cur_units:
        pages.append(PagePlan(article=article, is_opener=is_first, opener_html=opener_html if is_first else "", units=cur_units, section_label=section_label, page_type=page_type))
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
    noel: bool = False,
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

    snow_btn = (
        '\n    <button type="button" class="nav-btn nav-btn--text nav-btn--snow" id="btn-snow" aria-pressed="true" title="Activer ou désactiver la neige d\'ambiance">❄ Neige</button>'
        if noel
        else ""
    )

    return f'''<nav class="screen-nav" aria-label="Navigation du magazine">
  <div class="screen-nav-brand">{esc(mag_title)}</div>
  <div class="screen-nav-pills">{"".join(nav_links)}</div>
  <div class="screen-nav-controls">
    <button type="button" class="nav-btn" id="btn-prev" title="Page précédente (←)">‹</button>
    <span class="nav-counter" id="nav-counter">P. 01 / {total_pages:02d}</span>
    <button type="button" class="nav-btn" id="btn-next" title="Page suivante (→)">›</button>
    <button type="button" class="nav-btn nav-btn--text" id="btn-spread" aria-pressed="false" title="Basculer vue simple / double page">Double page</button>{snow_btn}
    <button type="button" class="nav-btn nav-btn--accent" onclick="window.print()">PDF</button>
  </div>
</nav>'''


def build_snow_layer() -> str:
    """Deterministic ultra-lightweight CSS snow particles strictly behind the pages (z-index: 0, zero text nodes)."""
    flakes: list[str] = []
    # Deterministic distribution concentrated mostly along left/right backdrop margins around pages
    specs = [
        (3, 14, 0, 3.2, 0.48), (7, 19, -5, 2.4, 0.36), (11, 16, -11, 4.0, 0.42),
        (15, 22, -3, 2.6, 0.34), (19, 17, -8, 3.5, 0.40), (24, 21, -14, 2.2, 0.30),
        (29, 18, -6, 2.8, 0.28), (36, 23, -12, 2.2, 0.25), (44, 20, -4, 2.4, 0.25),
        (52, 24, -15, 2.6, 0.25), (61, 19, -9, 2.4, 0.26), (69, 22, -2, 2.8, 0.28),
        (75, 17, -10, 3.2, 0.35), (80, 21, -6, 2.5, 0.38), (84, 15, -13, 3.8, 0.44),
        (88, 20, -4, 2.6, 0.40), (92, 16, -9, 3.4, 0.46), (96, 18, -14, 2.8, 0.44),
        (5, 25, -17, 2.2, 0.34), (13, 27, -20, 3.0, 0.36), (21, 24, -16, 2.2, 0.32),
        (78, 26, -18, 2.8, 0.34), (86, 23, -21, 3.2, 0.38), (94, 25, -11, 2.4, 0.40),
    ]
    for idx, (left_pct, dur_s, delay_s, sz_px, op) in enumerate(specs):
        gold_cls = " sf--gold" if (idx % 5 == 0) else ""
        flakes.append(
            f'<i class="sf{gold_cls}" style="--x:{left_pct}%;--d:{dur_s}s;--dl:{delay_s}s;--s:{sz_px}px;--o:{op}"></i>'
        )
    return f'<div class="snow-layer" id="snow-layer" aria-hidden="true">{"".join(flakes)}</div>'


INTERACTIVE_AND_AUDIT_JS = r'''<script id="audit-report" type="application/json"></script>
<script>
(function() {
  const pages = [...document.querySelectorAll('.mag-page')];
  const nav = document.querySelector('.screen-nav');
  const counter = document.getElementById('nav-counter');
  const prevBtn = document.getElementById('btn-prev');
  const nextBtn = document.getElementById('btn-next');
  const spreadBtn = document.getElementById('btn-spread');
  const snowBtn = document.getElementById('btn-snow');
  let activeIdx = 0;
  let ignoreIOUntil = 0;

  // Build magazine spread groups: [0] cover, [1,2], [3,4], ..., [27], [28] back_cover
  const spreadGroups = [];
  for (let i = 0; i < pages.length; ) {
    const pt = pages[i].dataset.pageType || 'article';
    if (pt === 'cover' || pt === 'back_cover') {
      spreadGroups.push([i]);
      i += 1;
    } else if (i + 1 < pages.length && !['cover', 'back_cover'].includes(pages[i + 1].dataset.pageType || 'article')) {
      spreadGroups.push([i, i + 1]);
      i += 2;
    } else {
      spreadGroups.push([i]);
      i += 1;
    }
  }

  function pad2(n) { return String(n).padStart(2, '0'); }
  function isSpread() { return document.body.classList.contains('view-spread'); }

  function findSpreadGroupIndex(pageIdx) {
    for (let g = 0; g < spreadGroups.length; g++) {
      if (spreadGroups[g].includes(pageIdx)) return g;
    }
    return 0;
  }

  function updateCounter(idx) {
    activeIdx = Math.max(0, Math.min(pages.length - 1, idx));
    if (!counter) return;
    const total = pad2(pages.length);
    if (isSpread()) {
      const grp = spreadGroups[findSpreadGroupIndex(activeIdx)] || [activeIdx];
      if (grp.length === 2) {
        counter.textContent = `P. ${pad2(grp[0] + 1)}–${pad2(grp[1] + 1)} / ${total}`;
      } else {
        counter.textContent = `P. ${pad2(grp[0] + 1)} / ${total}`;
      }
    } else {
      counter.textContent = `P. ${pad2(activeIdx + 1)} / ${total}`;
    }
  }

  function updateStageScale() {
    const vw = document.documentElement.clientWidth || window.innerWidth || 1280;
    const availSpread = Math.max(320, vw - 48);
    const spreadScale = Math.min(1, +(availSpread / 1636).toFixed(4));
    const availSingle = Math.max(300, vw - 36);
    const singleScale = Math.min(1, +(availSingle / 816).toFixed(4));
    document.documentElement.style.setProperty('--spread-scale', String(spreadScale));
    document.documentElement.style.setProperty('--single-scale', String(singleScale));
    if (nav) {
      const nh = Math.ceil(nav.getBoundingClientRect().height);
      if (nh > 0) document.documentElement.style.setProperty('--nav-h', `${nh}px`);
    }
  }

  function scrollToPage(idx) {
    const el = pages[idx];
    if (!el) return;
    updateStageScale();
    const navH = nav ? Math.ceil(nav.getBoundingClientRect().height) : 48;
    const targetTop = Math.max(0, Math.round(window.scrollY + el.getBoundingClientRect().top - navH - 14));
    ignoreIOUntil = performance.now() + 200;
    updateCounter(idx);
    window.scrollTo({ top: targetTop, behavior: 'instant' });
  }

  function setSpreadMode(enable, preserveScroll) {
    const keepIdx = activeIdx;
    document.body.classList.toggle('view-spread', enable);
    if (spreadBtn) {
      spreadBtn.setAttribute('aria-pressed', enable ? 'true' : 'false');
      spreadBtn.classList.toggle('nav-btn--active', enable);
      spreadBtn.textContent = enable ? 'Page simple' : 'Double page';
    }
    updateStageScale();
    const targetIdx = enable ? spreadGroups[findSpreadGroupIndex(keepIdx)][0] : keepIdx;
    updateCounter(targetIdx);
    if (preserveScroll && pages[targetIdx]) {
      scrollToPage(targetIdx);
    }
  }

  function goStep(delta) {
    if (!pages.length) return;
    if (isSpread()) {
      const gIdx = findSpreadGroupIndex(activeIdx);
      const nextG = Math.max(0, Math.min(spreadGroups.length - 1, gIdx + delta));
      scrollToPage(spreadGroups[nextG][0]);
    } else {
      const nextIdx = Math.max(0, Math.min(pages.length - 1, activeIdx + delta));
      scrollToPage(nextIdx);
    }
  }

  updateStageScale();
  window.addEventListener('resize', updateStageScale, { passive: true });

  if ('IntersectionObserver' in window && pages.length) {
    const io = new IntersectionObserver((entries) => {
      if (performance.now() < ignoreIOUntil) return;
      let best = null;
      for (const e of entries) {
        if (e.isIntersecting && (!best || e.intersectionRatio > best.intersectionRatio)) best = e;
      }
      if (best) updateCounter(pages.indexOf(best.target));
    }, { threshold: [0.2, 0.5] });
    pages.forEach(p => io.observe(p));
  }

  if (prevBtn) prevBtn.addEventListener('click', () => goStep(-1));
  if (nextBtn) nextBtn.addEventListener('click', () => goStep(1));
  if (spreadBtn) spreadBtn.addEventListener('click', () => setSpreadMode(!isSpread(), true));

  // Optional holiday snow toggle (#btn-snow) — honors prefers-reduced-motion
  if (snowBtn) {
    const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const setSnow = (on) => {
      document.body.classList.toggle('snow-on', on);
      document.body.classList.toggle('snow-off', !on);
      snowBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
      snowBtn.classList.toggle('nav-btn--active', on);
    };
    setSnow(!reduced);
    snowBtn.addEventListener('click', () => setSnow(!document.body.classList.contains('snow-on')));
  }

  // Intercept internal #page-NN anchor clicks (nav pills & Sommaire links) for exact zoom-aware scrolling
  document.addEventListener('click', (ev) => {
    const a = ev.target && ev.target.closest ? ev.target.closest('a[href^="#page-"]') : null;
    if (!a) return;
    const targetEl = document.querySelector(a.getAttribute('href'));
    const idx = targetEl ? pages.indexOf(targetEl) : -1;
    if (idx >= 0) {
      ev.preventDefault();
      const destIdx = isSpread() ? spreadGroups[findSpreadGroupIndex(idx)][0] : idx;
      scrollToPage(destIdx);
      try { history.replaceState(null, '', a.getAttribute('href')); } catch (e) {}
    }
  });

  document.addEventListener('keydown', (ev) => {
    const tag = (ev.target && ev.target.tagName) || '';
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
    if (ev.key === 'ArrowLeft') { ev.preventDefault(); goStep(-1); }
    else if (ev.key === 'ArrowRight') { ev.preventDefault(); goStep(1); }
  });

  // Support ?view=spread (and optional ?page=NN or #page-NN) on initial load
  const qs = new URLSearchParams(window.location.search);
  const reqPage = parseInt(qs.get('page') || '0', 10);
  if (qs.get('view') === 'spread') {
    setSpreadMode(true, false);
  }
  function applyInitialScroll() {
    updateStageScale();
    if (reqPage >= 1 && reqPage <= pages.length) {
      const dest = isSpread() ? spreadGroups[findSpreadGroupIndex(reqPage - 1)][0] : (reqPage - 1);
      scrollToPage(dest);
    } else if (window.location.hash && /^#page-\d+$/.test(window.location.hash)) {
      const hEl = document.querySelector(window.location.hash);
      const idx = hEl ? pages.indexOf(hEl) : -1;
      if (idx >= 0) {
        const dest = isSpread() ? spreadGroups[findSpreadGroupIndex(idx)][0] : idx;
        scrollToPage(dest);
      }
    }
  }
  applyInitialScroll();
  window.addEventListener('load', applyInitialScroll);

  // Automated layout audit mode (triggered only via ?audit=1 in Chrome headless)
  if (qs.get('audit') === '1') {
    (async function runAudit() {
      try { await document.fonts.ready; } catch (e) {}
      const imgs = [...document.querySelectorAll('img')];
      await Promise.all(imgs.map(img => img.complete ? Promise.resolve() : new Promise(r => { img.onload = r; img.onerror = r; })));
      applyInitialScroll();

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
        const fullWidthProse = p.querySelectorAll('.prose-1col').length;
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
          full_width_prose_blocks: fullWidthProse,
          broken_imgs: broken
        });
      }

      const tocMismatches = [];
      const tocTruncated = [];
      for (const link of document.querySelectorAll('.toc-entry')) {
        const href = link.getAttribute('href') || '';
        const folio = (link.querySelector('.toc-folio') || {}).textContent || '';
        const deckEl = link.querySelector('.toc-art-deck');
        const deckTxt = deckEl ? deckEl.textContent.trim() : '';
        if (deckTxt.endsWith('...') || deckTxt.endsWith('…')) {
          tocTruncated.push({ folio, deckTxt });
        }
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
        underfilled_pages: pageReports.filter(r => !['cover', 'back_cover', 'sommaire'].includes(r.page_type) && r.occupancy < 0.78).map(r => ({ page: r.page, occupancy: r.occupancy })),
        sparse_pages: pageReports.filter(r => !['cover', 'back_cover', 'sommaire'].includes(r.page_type) && r.occupancy < 0.35).map(r => r.page),
        full_width_prose_total: pageReports.reduce((a, r) => a + r.full_width_prose_blocks, 0),
        toc_mismatches: tocMismatches,
        toc_truncated: tocTruncated,
        viewport: {
          inner_width: window.innerWidth,
          client_width: document.documentElement.clientWidth,
          scroll_width: document.documentElement.scrollWidth,
          scroll_y: Math.round(window.scrollY),
          horizontal_overflow: document.documentElement.scrollWidth > window.innerWidth,
          view_spread: isSpread(),
          spread_scale: getComputedStyle(document.documentElement).getPropertyValue('--spread-scale').trim(),
          nav_counter: counter ? counter.textContent : ''
        },
        pages: pageReports
      };
      document.getElementById('audit-report').textContent = JSON.stringify(report);
    })();
  }
})();
</script>'''


STYLES_CSS = r'''/* ==========================================================================
   HORIZON AGENTIQUE — Editorial Stylesheet (v2)
   US Letter (8.5in x 11in / 816px x 1056px) • Print + Interactive Screen
   Palette & hierarchy aligned with magazine/design/style_guide.md
   Modern CSS practices: logical properties, text-wrap balance/pretty, CSS Grid.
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
  --holiday-garnet: #A82A3B;
  --holiday-pine: #19534B;

  /* Typography */
  --font-serif: 'Playfair Display', 'Sitka Display', Georgia, serif;
  --font-sans: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
  --font-mono: 'JetBrains Mono', 'Consolas', monospace;

  /* Page geometry */
  --page-w: 8.5in;
  --page-h: 11in;
  --page-pad-inline: 42px;
  --page-pad-top: 27px;
  --page-pad-bottom: 25px;
  --flow-gap: 13px;
}

*, *::before, *::after {
  box-sizing: border-box;
}

html {
  font-size: 16px;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}

body {
  margin: 0;
  font-family: var(--font-sans);
  color: var(--text-anthracite);
  background: #232830;
  line-height: 1.49;
  text-align: start;
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
}

img, svg {
  display: block;
  max-inline-size: 100%;
}

.nw {
  white-space: nowrap;
}

.math-inline {
  font-family: var(--font-serif);
  font-style: italic;
  font-variant-numeric: lining-nums;
  white-space: nowrap;
  color: var(--ink-navy);
}

.token-inline {
  font-style: italic;
  color: var(--ink-navy);
}

.api-code {
  font-family: var(--font-mono);
  font-size: 0.88em;
  color: var(--teal-dark);
  background: rgba(241, 236, 226, 0.7);
  padding-inline: 2.5px;
  border-radius: 2px;
}

/* ==========================================================================
   Screen Navigation Shell (Hidden in Print)
   ========================================================================== */

.screen-nav {
  position: fixed;
  inset-block-start: 0;
  inset-inline: 0;
  z-index: 100;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding-block: 8px;
  padding-inline: 16px;
  background: rgba(13, 27, 42, 0.96);
  backdrop-filter: blur(8px);
  border-block-end: 1px solid rgba(212, 162, 76, 0.35);
  color: var(--paper-ivory);
}

.screen-nav-brand {
  font-family: var(--font-serif);
  font-size: 0.82rem;
  font-weight: 800;
  letter-spacing: 0.06em;
  white-space: nowrap;
  color: var(--paper-ivory);
}

.screen-nav-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 1.5px;
  justify-content: center;
  min-inline-size: 0;
}

.nav-pill {
  font-size: 0.64rem;
  font-weight: 600;
  color: rgba(250, 248, 244, 0.84);
  text-decoration: none;
  padding-block: 3.5px;
  padding-inline: 5px;
  border-radius: 3px;
  white-space: nowrap;
  transition: background-color 0.15s ease, color 0.15s ease;
}

@media (max-width: 1120px) {
  .screen-nav {
    flex-wrap: wrap;
    row-gap: 6px;
    padding-inline: 12px;
  }
  .screen-nav-pills {
    order: 3;
    flex-basis: 100%;
    justify-content: flex-start;
  }
}

.nav-pill:hover {
  background: rgba(212, 162, 76, 0.2);
  color: #fff;
}

.screen-nav-controls {
  display: flex;
  align-items: center;
  gap: 5px;
  white-space: nowrap;
}

.nav-counter {
  font-family: var(--font-mono);
  font-size: 0.7rem;
  font-weight: 600;
  color: var(--gold-champagne);
  padding-inline: 4px;
}

.nav-btn {
  appearance: none;
  border: 1px solid rgba(250, 248, 244, 0.22);
  background: rgba(250, 248, 244, 0.08);
  color: var(--paper-ivory);
  font-family: var(--font-sans);
  font-size: 0.76rem;
  font-weight: 600;
  padding-block: 4px;
  padding-inline: 7.5px;
  border-radius: 3px;
  cursor: pointer;
}

.nav-btn:hover {
  background: rgba(250, 248, 244, 0.18);
}

.nav-btn--text {
  font-size: 0.7rem;
}

.nav-btn--active,
.nav-btn[aria-pressed="true"] {
  background: rgba(212, 162, 76, 0.24);
  border-color: var(--gold-champagne);
  color: var(--gold-champagne);
}

.nav-btn--snow[aria-pressed="true"] {
  background: rgba(168, 42, 59, 0.36);
  border-color: rgba(212, 162, 76, 0.85);
  color: var(--paper-ivory);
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

/* Screen Magazine Stage (Responsive Single-Page & Double-Page Spread) */
.magazine-stage {
  position: relative;
  z-index: 2;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 28px;
  padding-block: calc(var(--nav-h, 48px) / var(--single-scale, 1) + 22px) 56px;
  padding-inline: 16px;
  zoom: var(--single-scale, 1);
}

body.view-spread .magazine-stage {
  display: grid;
  grid-template-columns: repeat(2, var(--page-w));
  justify-content: center;
  column-gap: 2px;
  row-gap: 32px;
  padding-block: calc(var(--nav-h, 48px) / var(--spread-scale, 1) + 22px) 56px;
  padding-inline: 20px;
  zoom: var(--spread-scale, 1);
}

body.view-spread .page-cover,
body.view-spread .page-back-cover {
  grid-column: 1 / -1;
  justify-self: center;
}

/* Open-magazine central spine shading in Double-Page Spread mode */
body.view-spread .mag-page:nth-child(even):not(.page-cover):not(.page-back-cover) {
  box-shadow: -12px 20px 44px rgba(0, 0, 0, 0.38), 0 2px 6px rgba(0, 0, 0, 0.2);
}

body.view-spread .mag-page:nth-child(odd):not(.page-cover):not(.page-back-cover) {
  box-shadow: 12px 20px 44px rgba(0, 0, 0, 0.38), 0 2px 6px rgba(0, 0, 0, 0.2);
}

body.view-spread .mag-page:nth-child(even):not(.page-cover):not(.page-back-cover)::after {
  content: "";
  position: absolute;
  inset: 0 0 0 auto;
  inline-size: 28px;
  background: linear-gradient(to left, rgba(13, 27, 42, 0.17) 0%, rgba(13, 27, 42, 0.05) 42%, transparent 100%);
  pointer-events: none;
  z-index: 5;
}

body.view-spread .mag-page:nth-child(odd):not(.page-cover):not(.page-back-cover)::after {
  content: "";
  position: absolute;
  inset: 0 auto 0 0;
  inline-size: 24px;
  background: linear-gradient(to right, rgba(13, 27, 42, 0.12) 0%, rgba(13, 27, 42, 0.03) 42%, transparent 100%);
  pointer-events: none;
  z-index: 5;
}

/* ==========================================================================
   US Letter Page Container
   ========================================================================== */

.mag-page {
  position: relative;
  z-index: 2;
  inline-size: var(--page-w);
  block-size: var(--page-h);
  background: var(--paper-ivory);
  color: var(--text-anthracite);
  box-shadow: 0 20px 48px rgba(0, 0, 0, 0.42), 0 2px 6px rgba(0, 0, 0, 0.2);
  break-after: page;
  page-break-after: always;
  break-inside: avoid;
  scroll-margin-top: calc(var(--nav-h, 52px) + 14px);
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

/* Gentle density modifiers (applied only when Chrome telemetry requires fine balancing) */
.page-snug {
  --flow-gap: 9.5px;
}
.page-snug .body-paragraph {
  font-size: 0.765rem;
  line-height: 1.46;
}
.page-snug .lead-paragraph {
  font-size: 0.795rem;
  line-height: 1.46;
}
.page-snug .mag-visual--svg .visual-frame img {
  max-block-size: 356px;
}
.page-snug .mag-visual--hero .visual-frame img {
  max-block-size: 238px;
}
.page-snug .article-title {
  font-size: 1.82rem;
}

.page-compact {
  --flow-gap: 7.5px;
}
.page-compact .body-paragraph,
.page-compact .lead-paragraph {
  font-size: 0.735rem;
  line-height: 1.43;
}
.page-compact .mag-visual--svg .visual-frame img {
  max-block-size: 326px;
}
.page-compact .mag-visual--hero .visual-frame img {
  max-block-size: 218px;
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

/* Clean bottom-card anchoring without creating hollow middle gaps */
.page-balanced {
  --flow-gap: 17px;
}
.page-balanced .page-body > :last-child:is(.stat-strip, .takeaway-box, .pullquote--band, .timeline, .sidebar--band, .ed-cards-wrap) {
  margin-block-start: auto;
}

/* Lining numerals on all Playfair Display serif headings & titles */
.cover-masthead,
.cover-headline,
.sommaire-title,
.toc-art-title,
.article-title,
.article-subhead,
.sidebar-title,
.tc-title,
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
   Page 1: Full-Bleed Magazine Cover (Refined Framing + WCAG AAA Scrim)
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
    radial-gradient(ellipse 78% 54% at 22% 72%, rgba(13, 27, 42, 0.86) 0%, rgba(13, 27, 42, 0.45) 56%, rgba(13, 27, 42, 0) 100%),
    linear-gradient(180deg, rgba(13, 27, 42, 0.72) 0%, rgba(13, 27, 42, 0.08) 26%, rgba(13, 27, 42, 0.12) 55%, rgba(13, 27, 42, 0.90) 86%, rgba(13, 27, 42, 0.97) 100%);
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
  color: rgba(250, 248, 244, 0.92);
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
  text-shadow: 0 2px 18px rgba(13, 27, 42, 0.85), 0 1px 4px rgba(0, 0, 0, 0.7);
}

.cover-subhead {
  margin: 0;
  font-size: 0.93rem;
  font-weight: 400;
  line-height: 1.44;
  color: rgba(250, 248, 244, 0.95);
  max-inline-size: 580px;
  text-wrap: pretty;
  text-shadow: 0 1px 8px rgba(13, 27, 42, 0.75);
}

.coverlines-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px 20px;
  padding-block: 14px;
  border-block-start: 1px solid rgba(250, 248, 244, 0.26);
  border-block-end: 1px solid rgba(250, 248, 244, 0.22);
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
  color: rgba(250, 248, 244, 0.84);
  letter-spacing: 0.02em;
}

.cover-barcode {
  flex: 0 0 auto;
}

/* ==========================================================================
   Sommaire (Table of Contents — Zero Mechanical Truncation)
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
  grid-template-columns: 1.88fr 1fr;
  gap: 20px;
  align-items: start;
  flex: 1 1 auto;
}

.sommaire-main {
  display: flex;
  flex-direction: column;
  gap: 9px;
}

.toc-group-head {
  display: flex;
  align-items: baseline;
  gap: 7px;
  border-block-end: 1px solid var(--rule-hairline);
  padding-block-end: 3px;
  margin-block-end: 5px;
}

.toc-roman {
  font-family: var(--font-serif);
  font-size: 0.82rem;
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
  gap: 5px;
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
  font-size: 0.82rem;
  font-weight: 700;
  line-height: 1.18;
  color: var(--ink-navy);
  margin-block: 1px;
}

.toc-art-deck {
  font-size: 0.635rem;
  line-height: 1.32;
  color: var(--muted-slate);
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
  margin-block-start: 2px;
  padding-block-start: 6px;
  border-block-start: 1px solid var(--rule-hairline);
  font-size: 0.67rem;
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
  gap: 10px;
}

.sommaire-rail .sidebar {
  padding-block: 9px 10px;
  padding-inline: 11px;
}

.sommaire-rail .sidebar-title {
  font-size: 0.85rem;
  margin-block-end: 4px;
}

.sommaire-rail .sidebar-body,
.sommaire-rail .sidebar-list {
  font-size: 0.64rem;
  line-height: 1.36;
}

.sommaire-rail .sidebar-list li {
  margin-block-end: 3.5px;
}

.toc-legend {
  background: var(--paper-ivory);
  border: 1px solid var(--rule-hairline);
  padding: 9px 11px;
}

.toc-legend-title {
  font-size: 0.56rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  color: var(--ink-navy);
  margin-block-end: 6px;
}

.toc-legend-row {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.62rem;
  color: var(--text-deck);
  margin-block-end: 3.5px;
}

/* ==========================================================================
   Article Openers (3 Distinct Templates: hero-full, split-asymmetric, editorial-banner)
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
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 0.58rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  padding-block: 2.5px;
  padding-inline: 8px;
  border-radius: 2px;
  white-space: nowrap;
}

.meta-pill--verified {
  background: #E8F3F4;
  color: #134E55;
  border: 0.75px solid var(--teal-slate);
}

.meta-pill--prospective {
  background: var(--alert-tint);
  color: #9E341F;
  border: 0.75px solid var(--copper-vermilion);
}

/* Bicolor sarcelle / cuivre badge aligned with Édito & style_guide.md §7.3 */
.meta-pill--mixed {
  background: linear-gradient(90deg, #E8F3F4 0 50%, #FBF0EC 50% 100%);
  color: var(--ink-navy);
  border: 0.75px solid #B8C5C8;
  border-inline-start: 3px solid var(--teal-slate);
  border-inline-end: 3px solid var(--copper-vermilion);
}

.pill-dots {
  display: inline-flex;
  align-items: center;
  gap: 2.5px;
  flex: 0 0 auto;
}

.pdot {
  display: inline-block;
  inline-size: 5.5px;
  block-size: 5.5px;
  border-radius: 50%;
  flex: 0 0 auto;
}
.pdot--teal { background: var(--teal-slate); }
.pdot--copper { background: var(--copper-vermilion); }

.meta-pill--time {
  background: transparent;
  color: var(--muted-slate);
  border: 0.75px solid var(--rule-hairline);
}

.article-title {
  margin: 0 0 7px 0;
  font-family: var(--font-serif);
  font-size: 1.94rem;
  font-weight: 700;
  line-height: 1.1;
  color: var(--ink-navy);
  text-wrap: balance;
}

.article-deck {
  margin: 0 0 10px 0;
  font-size: 0.89rem;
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

/* Template 2: Split-Asymmetric Opener (Monocle style, 47/53 per style_guide.md §7.2) */
.opener-split-grid {
  display: grid;
  grid-template-columns: 47fr 53fr;
  grid-template-areas: "media copy";
  gap: 18px;
  align-items: stretch;
  margin-block-end: 10px;
}

.opener-split-media {
  grid-area: media;
  margin: 0;
  display: flex;
  flex-direction: column;
}

.opener-split-frame {
  border-radius: 3px;
  overflow: clip;
  box-shadow: 0 4px 16px rgba(13, 27, 42, 0.14);
}

.opener-split-frame img {
  inline-size: 100%;
  block-size: 286px;
  object-fit: cover;
  object-position: 38% 50%;
}

.opener-split-copy {
  grid-area: copy;
  display: flex;
  flex-direction: column;
  justify-content: center;
  background: var(--sand-warm);
  padding: 16px 18px;
  border-inline-start: 3.5px solid var(--copper-vermilion);
  border-radius: 0 3px 3px 0;
}

.opener-accent-bar {
  inline-size: 36px;
  block-size: 2px;
  background: var(--teal-slate);
  margin-block-end: 10px;
}

.article-title--split {
  font-size: 1.72rem;
  line-height: 1.1;
  margin-block-end: 9px;
}

.opener-split-copy .article-deck {
  margin-block-end: 0;
  font-size: 0.84rem;
  line-height: 1.44;
}

/* Template 3: Editorial-Banner Opener (Dramatic full-width artwork + dark overlay) */
.opener-banner-fig {
  margin: 0;
}

.opener-banner-box {
  position: relative;
  inline-size: 100%;
  block-size: 372px;
  border-radius: 3px;
  border-block-start: 3px solid var(--ink-navy);
  overflow: clip;
  background: var(--ink-navy);
  box-shadow: 0 5px 18px rgba(13, 27, 42, 0.18);
}

.opener-banner-img {
  position: absolute;
  inset: 0;
  inline-size: 100%;
  block-size: 100%;
  object-fit: cover;
  object-position: 50% 42%;
}

.opener-banner-scrim {
  position: absolute;
  inset: 0;
  background:
    linear-gradient(
      to bottom,
      rgba(13, 27, 42, 0.62) 0%,
      rgba(13, 27, 42, 0.08) 28%,
      rgba(13, 27, 42, 0.34) 52%,
      rgba(13, 27, 42, 0.90) 78%,
      rgba(13, 27, 42, 0.96) 100%
    );
}

.opener-banner-content {
  position: relative;
  z-index: 2;
  inline-size: 100%;
  block-size: 100%;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 15px 20px 18px 20px;
}

.opener-banner-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.banner-kicker {
  display: inline-block;
  background: var(--copper-vermilion);
  color: #fff;
  font-size: 0.6rem;
  font-weight: 800;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  padding: 3px 9px;
}

.opener-banner-top .meta-pill--time {
  background: rgba(13, 27, 42, 0.68);
  color: rgba(250, 248, 244, 0.9);
  border-color: rgba(250, 248, 244, 0.28);
}

.opener-banner-bottom {
  max-inline-size: 640px;
}

.article-title--banner {
  color: #fff;
  font-size: 1.9rem;
  line-height: 1.09;
  margin-block-end: 6px;
  text-shadow: 0 2px 12px rgba(0, 0, 0, 0.55);
}

.article-deck--banner {
  color: rgba(250, 248, 244, 0.94);
  font-size: 0.83rem;
  line-height: 1.4;
  margin-block-end: 0;
}

/* ==========================================================================
   Prose Flow & Typography (2-Column Editorial Standard Everywhere)
   ========================================================================== */

.prose-2col {
  column-count: 2;
  column-gap: 24px;
  column-fill: balance;
  column-rule: 0.75px solid rgba(221, 213, 199, 0.6);
}

.prose-2col--headspan > .article-subhead:first-child {
  column-span: all;
  margin-block: 0 6px;
}

.lead-paragraph,
.body-paragraph {
  margin: 0 0 8.5px 0;
  font-size: 0.768rem;
  line-height: 1.48;
  color: var(--text-anthracite);
  text-align: justify;
  text-justify: inter-word;
  hyphens: auto;
  -webkit-hyphens: auto;
  hyphenate-limit-chars: 6 3 2;
  overflow-wrap: break-word;
  orphans: 3;
  widows: 3;
}

.lead-paragraph {
  font-size: 0.798rem;
  font-weight: 450;
  color: var(--ink-navy);
  display: flow-root;
}

.lead-paragraph::first-letter {
  font-family: var(--font-serif);
  font-size: 2.75rem;
  font-weight: 700;
  line-height: 0.84;
  color: var(--copper-vermilion);
  float: inline-start;
  margin-inline-end: 4.5px;
  margin-block-start: 2.5px;
}

.lead-paragraph--narrow-cap::first-letter {
  margin-inline-end: 2.5px;
}

.prose-2col > :last-child,
.split-main > :last-child {
  margin-block-end: 0;
}

.article-subhead {
  margin: 11px 0 5px 0;
  font-family: var(--font-serif);
  font-size: 1.02rem;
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
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--ink-navy);
}

.prose-list ul {
  margin: 0;
  padding-inline-start: 16px;
  font-size: 0.76rem;
  line-height: 1.45;
}

.prose-list li {
  margin-block-end: 4px;
  text-align: justify;
  text-justify: inter-word;
  hyphens: auto;
  -webkit-hyphens: auto;
  hyphenate-limit-chars: 6 3 2;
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
  grid-template-columns: 1.68fr 1fr;
}

.editorial-split--rail-left {
  grid-template-columns: 1fr 1.68fr;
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
  padding-block: 6px;
  padding-inline: 14px 6px;
  break-inside: avoid;
}

.pullquote--band {
  background: linear-gradient(90deg, rgba(241, 236, 226, 0.58) 0%, transparent 100%);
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
  font-size: 1.0rem;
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
  padding-block: 13px 14px;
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
  font-size: 0.68rem;
  font-weight: 500;
  line-height: 1.33;
  color: rgba(250, 248, 244, 0.94);
  text-wrap: pretty;
}

.stat-strip--light .stat-label {
  color: var(--text-anthracite);
}

.stat-note {
  display: block;
  margin-block-start: 3.5px;
  font-size: 0.57rem;
  color: rgba(250, 248, 244, 0.66);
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
  font-size: 0.95rem;
  font-weight: 700;
  line-height: 1.22;
  color: var(--ink-navy);
  text-wrap: balance;
}

.sidebar-body {
  margin: 0 0 6px 0;
  font-size: 0.695rem;
  line-height: 1.42;
  color: var(--text-anthracite);
  text-align: justify;
  text-justify: inter-word;
  hyphens: auto;
  -webkit-hyphens: auto;
  hyphenate-limit-chars: 6 3 2;
}

.sidebar-body:last-child {
  margin-block-end: 0;
}

.sidebar-list {
  margin: 0;
  padding-inline-start: 15px;
  font-size: 0.685rem;
  line-height: 1.4;
  color: var(--text-anthracite);
}

.sidebar-list--2col {
  column-count: 2;
  column-gap: 32px;
}

.sidebar-list li {
  margin-block-end: 4.5px;
  text-align: justify;
  text-justify: inter-word;
  hyphens: auto;
  -webkit-hyphens: auto;
  hyphenate-limit-chars: 6 3 2;
}

/* Keep narrow rail & 2-col sidebar bullet lists and Sommaire sidebars ragged-right to prevent rivers & gutter bullet collision */
.sidebar--rail .sidebar-list li,
.sidebar-list--2col li,
.sommaire-rail .sidebar-body,
.sommaire-rail .sidebar-list li {
  text-align: start;
  hyphens: none;
  -webkit-hyphens: none;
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
  max-block-size: 272px;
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
  max-block-size: 404px;
  object-fit: contain;
  margin-inline: auto;
}

.mag-visual--art .visual-frame img {
  inline-size: 100%;
  aspect-ratio: 16 / 9;
  max-block-size: 256px;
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

.tc-head {
  background: var(--sand-warm);
  padding-block: 7px;
  padding-inline: 11px;
  border-block-end: 0.75px solid var(--rule-hairline);
}

.tc-title {
  margin: 0;
  font-family: var(--font-serif);
  font-size: 0.9rem;
  font-weight: 700;
  color: var(--ink-navy);
  text-wrap: balance;
}

.editorial-table {
  inline-size: 100%;
  border-collapse: collapse;
  font-size: 0.67rem;
  line-height: 1.37;
}

.editorial-table thead th {
  background: var(--ink-navy);
  color: var(--paper-ivory);
  font-weight: 700;
  font-size: 0.61rem;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  text-align: start;
  padding-block: 6.5px;
  padding-inline: 8px;
  text-wrap: balance;
}

.editorial-table tbody td {
  padding-block: 6px;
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
  font-size: 0.64rem;
  line-height: 1.34;
}
.table-card--dense .editorial-table td,
.table-card--dense .editorial-table th {
  padding-block: 4.5px;
  padding-inline: 7px;
}

.tc-foot {
  padding-block: 5.5px;
  padding-inline: 10px;
  font-size: 0.58rem;
  color: var(--muted-slate);
  border-block-start: 0.5px solid var(--rule-hairline);
  background: var(--sand-zebra);
}

/* Timeline */
.timeline {
  background: var(--sand-warm);
  border-block-start: 2.5px solid var(--teal-slate);
  padding: 12px 14px;
  border-radius: 0 0 3px 3px;
  break-inside: avoid;
}

.timeline-title {
  margin: 0 0 9px 0;
  font-family: var(--font-serif);
  font-size: 0.92rem;
  font-weight: 700;
  color: var(--ink-navy);
}

.timeline--horiz .tl-track {
  display: grid;
  grid-template-columns: repeat(var(--tl-count, 3), 1fr);
  gap: 13px;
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
  margin-block-end: 3.5px;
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
  font-size: 0.66rem;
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
  font-size: 0.74rem;
  font-weight: 700;
  color: var(--ink-navy);
  margin-block-end: 2.5px;
}

.tl-desc {
  margin: 0;
  font-size: 0.67rem;
  line-height: 1.38;
  color: var(--text-anthracite);
}

/* Takeaway Box */
.takeaway-box {
  background: var(--ink-navy);
  color: var(--paper-ivory);
  border-inline-start: 4px solid var(--gold-champagne);
  padding-block: 12px 13px;
  padding-inline: 16px;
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
  font-size: 0.94rem;
  font-weight: 700;
  color: var(--paper-ivory);
}

.tk-intro {
  margin: 0 0 6px 0;
  font-size: 0.7rem;
  color: rgba(250, 248, 244, 0.85);
  text-align: justify;
  text-justify: inter-word;
  hyphens: auto;
  -webkit-hyphens: auto;
  hyphenate-limit-chars: 6 3 2;
}

.tk-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 5.5px 16px;
}

.tk-list--2col {
  grid-template-columns: repeat(2, 1fr);
}

.tk-list li {
  display: grid;
  grid-template-columns: 20px 1fr;
  gap: 6px;
  align-items: baseline;
  font-size: 0.7rem;
  line-height: 1.4;
  color: rgba(250, 248, 244, 0.94);
}

.tk-pt {
  text-align: justify;
  text-justify: inter-word;
  hyphens: auto;
  -webkit-hyphens: auto;
  hyphenate-limit-chars: 6 3 2;
}

.tk-num {
  font-family: var(--font-mono);
  font-size: 0.66rem;
  font-weight: 700;
  color: var(--gold-champagne);
}

/* Editorial Cards Grid */
.cards-section-title,
.gloss-title {
  margin: 0 0 7px 0;
  font-family: var(--font-serif);
  font-size: 0.96rem;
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
  padding: 9.5px 10.5px;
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
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--ink-navy);
}

.ed-card-body {
  margin: 0;
  font-size: 0.68rem;
  line-height: 1.39;
  color: var(--text-anthracite);
}

.ed-card-meta {
  margin-block-start: 5px;
  font-family: var(--font-mono);
  font-size: 0.6rem;
  font-weight: 600;
  color: var(--teal-dark);
}

/* Glossary Grid (Adapts smoothly from 18 to 24+ entries) */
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

/* 3-column glossary definitions stay ragged-right to avoid rivers in narrow ~230px tracks */
.gloss-def {
  margin: 0;
  font-size: 0.625rem;
  line-height: 1.34;
  color: var(--text-deck);
  text-align: start;
  text-wrap: pretty;
  hyphens: none;
  -webkit-hyphens: none;
}

.glossary-block--24 .glossary-grid {
  gap: 5.5px 13px;
}
.glossary-block--24 .gloss-entry {
  padding-block-start: 3.5px;
}
.glossary-block--24 .gloss-term {
  font-size: 0.645rem;
  margin-block-end: 1.5px;
}
.glossary-block--24 .gloss-def {
  font-size: 0.595rem;
  line-height: 1.29;
}

/* ==========================================================================
   Back Cover (4e de couverture — Vertically Anchored)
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
  padding-block: 64px 58px;
  padding-inline: 58px;
}

.bc-brand-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-block-end: 30px;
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
  font-size: 2.38rem;
  font-weight: 700;
  line-height: 1.1;
  color: #fff;
  max-inline-size: 580px;
  text-wrap: balance;
}

.bc-top::after {
  content: "";
  display: block;
  inline-size: 88px;
  block-size: 2.5px;
  background: var(--gold-champagne);
  margin-block-start: 16px;
}

.bc-intro {
  margin: 0;
  font-size: 0.88rem;
  line-height: 1.5;
  color: rgba(250, 248, 244, 0.86);
  max-inline-size: 580px;
}

.bc-truths {
  display: flex;
  flex-direction: column;
  gap: 17px;
  margin-block: 34px 28px;
}

.bc-truth-item {
  display: grid;
  grid-template-columns: 44px 1fr;
  gap: 14px;
  align-items: start;
  padding-block: 14px;
  padding-inline: 16px;
  background: rgba(250, 248, 244, 0.055);
  border-inline-start: 3px solid var(--gold-champagne);
  border-radius: 0 3px 3px 0;
}

.bc-truth-num {
  font-family: var(--font-mono);
  font-size: 1.38rem;
  font-weight: 700;
  line-height: 1;
  color: var(--gold-champagne);
}

.bc-truth-title {
  display: block;
  font-family: var(--font-serif);
  font-size: 0.96rem;
  color: #fff;
  margin-block-end: 3px;
}

.bc-truth-body {
  margin: 0;
  font-size: 0.81rem;
  line-height: 1.48;
  color: rgba(250, 248, 244, 0.93);
  text-align: justify;
  text-justify: inter-word;
  hyphens: auto;
  -webkit-hyphens: auto;
  hyphenate-limit-chars: 6 3 2;
}

.bc-anchor-strip {
  margin-block-start: auto;
  margin-block-end: 20px;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 12px;
  padding-block: 9px;
  border-block: 1px solid rgba(212, 162, 76, 0.25);
  font-family: var(--font-mono);
  font-size: 0.6rem;
  font-weight: 600;
  letter-spacing: 0.14em;
  color: rgba(212, 162, 76, 0.9);
}

.bc-sep {
  color: var(--copper-vermilion);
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
  font-size: 0.68rem;
  line-height: 1.5;
  color: rgba(250, 248, 244, 0.78);
  max-inline-size: 530px;
  text-align: justify;
  text-justify: inter-word;
  hyphens: auto;
  -webkit-hyphens: auto;
  hyphenate-limit-chars: 6 3 2;
}

.bc-colophon-stamp {
  font-family: var(--font-mono);
  font-size: 0.78rem;
  font-weight: 700;
  text-align: end;
  color: var(--gold-champagne);
  white-space: nowrap;
}

.bc-colophon-stamp span {
  font-size: 0.56rem;
  letter-spacing: 0.12em;
  color: rgba(250, 248, 244, 0.72);
}

/* ==========================================================================
   Holiday Edition Subtle Touches (body.theme-noel — refined, zero kitsch)
   ========================================================================== */

body.theme-noel .cover-kicker {
  background: var(--holiday-garnet);
  border-inline-start: 3px solid var(--gold-champagne);
}

body.theme-noel .page-edito .page-header {
  border-block-end-color: rgba(168, 42, 59, 0.36);
}

.cover-noel-ornament {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 11px;
  margin-block: 10px 9px;
}

.cover-noel-ornament .noel-line {
  display: block;
  inline-size: 44px;
  block-size: 1.25px;
  background: linear-gradient(90deg, transparent, var(--gold-champagne), transparent);
}

.noel-star-icon {
  flex: 0 0 auto;
  filter: drop-shadow(0 0 6px rgba(212, 162, 76, 0.45));
}

.rf-star {
  color: var(--gold-champagne);
  font-size: 0.72rem;
  margin-inline: 4px;
  vertical-align: -0.05em;
}

body.theme-noel .bc-kicker {
  color: var(--gold-champagne);
}

.bc-holiday-greeting {
  margin-block-start: auto;
  margin-block-end: 12px;
  text-align: center;
  font-family: var(--font-serif);
  font-style: italic;
  font-size: 0.92rem;
  color: var(--gold-champagne);
  letter-spacing: 0.02em;
}

.bc-star {
  color: var(--holiday-garnet);
  font-style: normal;
  font-size: 0.78rem;
  margin-inline: 6px;
}

body.theme-noel .bc-anchor-strip {
  margin-block-start: 0;
  background: rgba(25, 83, 75, 0.24);
  border-color: rgba(212, 162, 76, 0.35);
  border-inline-start: 3px solid var(--holiday-pine);
  border-inline-end: 3px solid var(--holiday-garnet);
}

/* Ambient Screen-Only Snow Backdrop (strictly behind pages, zero impact on text) */
.snow-layer {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  overflow: clip;
  opacity: 1;
  transition: opacity 0.35s ease;
}

body.snow-off .snow-layer {
  opacity: 0;
  visibility: hidden;
}

.snow-layer .sf {
  position: absolute;
  inset-block-start: -12px;
  inset-inline-start: var(--x, 10%);
  inline-size: var(--s, 3px);
  block-size: var(--s, 3px);
  border-radius: 50%;
  background: rgba(250, 248, 244, 0.85);
  opacity: var(--o, 0.35);
  will-change: transform;
  animation: noel-snow-drift var(--d, 18s) linear var(--dl, 0s) infinite;
}

.snow-layer .sf--gold {
  background: rgba(212, 162, 76, 0.78);
}

@keyframes noel-snow-drift {
  0% {
    transform: translate3d(0, -16px, 0);
  }
  50% {
    transform: translate3d(12px, 52vh, 0);
  }
  100% {
    transform: translate3d(-8px, 104vh, 0);
  }
}

@media (prefers-reduced-motion: reduce) {
  .snow-layer,
  .snow-layer .sf {
    display: none !important;
    animation: none !important;
  }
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

  .screen-nav,
  .snow-layer,
  #btn-snow {
    display: none !important;
  }

  .magazine-stage,
  body.view-spread .magazine-stage {
    display: block !important;
    padding: 0 !important;
    margin: 0 !important;
    gap: 0 !important;
    zoom: 1 !important;
  }

  .mag-page {
    margin: 0 !important;
    box-shadow: none !important;
    border: none !important;
    inline-size: 8.5in !important;
    block-size: 11in !important;
  }

  .mag-page::after {
    display: none !important;
  }
}
'''


# ---------------------------------------------------------------------------
# Main Build Orchestrator (Two-Pass Chrome Measurement + Auto-Repair)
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
    edito_plans = [p for p in interior_plans if p.article.get("id") == "edito"]
    other_plans = [p for p in interior_plans if p.article.get("id") != "edito"]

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

    noel = is_noel_theme(meta, version_dir)
    if noel:
        meta = dict(meta)
        meta["theme"] = "noel"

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

    rendered_pages.append(render_back_cover_page(back_cover_p, meta, back_cover, noel=noel))

    nav_html = build_screen_nav(meta, all_articles, page_map, total_pages, noel=noel)
    snow_html = f"\n  {build_snow_layer()}" if noel else ""
    body_cls = ' class="theme-noel snow-on"' if noel else ""
    doc_title = f"{meta.get('title', 'HORIZON AGENTIQUE')} — {meta.get('issue_line', 'Hors-Série')}"

    full_html = f'''<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(doc_title)}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;0,700;0,800;1,400&family=JetBrains+Mono:wght@500;600;700&family=Playfair+Display:ital,wght@0,600;0,700;0,800;1,600;1,700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="styles.css">
</head>
<body{body_cls}>{snow_html}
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
) -> bool:
    """Repair any overflowing interior page via density step or clean flow push."""
    changed = False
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

    overflow_entries = [r for r in (audit.get("pages") or []) if r.get("overflow_y", 0) > 0]
    for r in reversed(overflow_entries):
        pnum = r["page"]
        ov = r["overflow_y"]
        if pnum not in page_to_plan:
            continue
        plan_list, idx = page_to_plan[pnum]
        plan = plan_list[idx]

        if ov <= 36 and plan.density in {"", "page-balanced"}:
            plan.density = "page-snug"
            changed = True
            continue
        if ov <= 52 and plan.density in {"", "page-balanced", "page-snug"}:
            plan.density = "page-compact"
            changed = True
            continue

        if len(plan.units) > 1:
            popped = plan.units.pop()
            if idx + 1 < len(plan_list) and plan_list[idx + 1].article.get("id") == plan.article.get("id"):
                plan_list[idx + 1].units.insert(0, popped)
            else:
                plan_list.insert(
                    idx + 1,
                    PagePlan(
                        article=plan.article,
                        is_opener=False,
                        opener_html="",
                        units=[popped],
                        section_label=plan.section_label,
                        page_type=plan.page_type,
                    ),
                )
            changed = True
        elif plan.density != "page-compact":
            plan.density = "page-compact"
            changed = True

    if changed:
        interior_plans[:] = edito_plans + other_plans
    return changed


def apply_vertical_balance_pass(
    interior_plans: list[PagePlan],
    audit: dict[str, Any],
) -> bool:
    """
    For any interior page with 0 overflow, >= 3 distinct top-level flow blocks,
    and occupancy in [0.74, 0.88), apply gentle `.page-balanced` rhythm so the
    bottom block anchors crisply above the running footer (no awkward bottom void).
    """
    changed = False
    edito_plans = [p for p in interior_plans if p.article.get("id") == "edito"]
    other_plans = [p for p in interior_plans if p.article.get("id") != "edito"]

    page_to_plan: dict[int, PagePlan] = {}
    p_idx = 2
    for ep in edito_plans:
        page_to_plan[p_idx] = ep
        p_idx += 1
    p_idx += 1
    for op in other_plans:
        page_to_plan[p_idx] = op
        p_idx += 1

    for r in audit.get("pages") or []:
        pnum = r.get("page", 0)
        if pnum not in page_to_plan:
            continue
        plan = page_to_plan[pnum]
        occ = float(r.get("occupancy", 1.0))
        if r.get("overflow_y", 0) == 0 and "page-balanced" not in plan.density and 0.64 <= occ < 0.88 and len(plan.units) >= 2:
            plan.density = f"{plan.density} page-balanced".strip()
            changed = True

    return changed


def build_magazine(version_dir: Path, use_chrome: bool = True) -> dict[str, Any]:
    version_dir = version_dir.resolve()
    css_path = version_dir / "styles.css"
    html_path = version_dir / "magazine.html"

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

    measurements: dict[str, float] = {}
    if use_chrome and Path(CHROME_PATH).is_file():
        print("[build] Pass 1: measuring exact block heights in Chrome headless...")
        measurements = measure_units_in_chrome(version_dir, "styles.css", openers_html, all_units)
        print(f"[build] Measured {len(measurements)} layout elements.")
    else:
        print("[build] Using calibrated heuristic heights (--no-chrome).")

    apply_measured_heights(all_units, measurements)

    interior_plans: list[PagePlan] = []
    for art in body_articles:
        aid = art["id"]
        opener_h = measurements.get(f"opener:{aid}", 280.0 if art.get("lead_visual") else 135.0)
        plans = paginate_single_article(art, openers_html[aid], opener_h, article_units[aid])
        interior_plans.extend(plans)

    full_html, page_map, total_pages = assemble_html_document(
        meta, cover, sommaire_article, all_articles, interior_plans, back_cover, version_dir
    )
    html_path.write_text(full_html, encoding="utf-8")

    final_audit: dict[str, Any] = {}
    if use_chrome and Path(CHROME_PATH).is_file():
        for attempt in range(1, 6):
            print(f"[build] Pass 2.{attempt}: auditing {total_pages} assembled pages in Chrome...")
            final_audit = audit_rendered_pages_in_chrome(version_dir, "magazine.html")
            ov_pages = final_audit.get("overflow_pages") or []
            if not ov_pages:
                print(f"[build] ZERO overflow confirmed across all {total_pages} pages!")
                break
            print(f"[build] Overflow detected on pages {ov_pages}; repairing layout...")
            if not repair_overflow_plans(interior_plans, final_audit):
                print("[build] No further automatic repair possible; stopping loop.")
                break
            full_html, page_map, total_pages = assemble_html_document(
                meta, cover, sommaire_article, all_articles, interior_plans, back_cover, version_dir
            )
            html_path.write_text(full_html, encoding="utf-8")

        # Pass 3: subtle vertical rhythm anchoring on 72–87% pages (re-verified for zero overflow!)
        if not (final_audit.get("overflow_pages") or []) and apply_vertical_balance_pass(interior_plans, final_audit):
            full_html, page_map, total_pages = assemble_html_document(
                meta, cover, sommaire_article, all_articles, interior_plans, back_cover, version_dir
            )
            html_path.write_text(full_html, encoding="utf-8")
            print("[build] Pass 3: verifying vertical balance pass in Chrome...")
            final_audit = audit_rendered_pages_in_chrome(version_dir, "magazine.html")

    summary = {
        "version_dir": str(version_dir),
        "total_pages": total_pages,
        "page_map": page_map,
        "overflow_pages": final_audit.get("overflow_pages", []),
        "underfilled_pages": final_audit.get("underfilled_pages", []),
        "sparse_pages": final_audit.get("sparse_pages", []),
        "broken_images_count": final_audit.get("broken_images_count", 0),
        "toc_truncated": final_audit.get("toc_truncated", []),
    }
    (version_dir / "pagination_manifest.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"[build] Done: {html_path} ({total_pages} pages). Page map: {page_map}")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Build HORIZON AGENTIQUE magazine HTML/CSS.")
    parser.add_argument("version_dir", nargs="?", default="magazine/v1", help="Target version directory (e.g. magazine/v2)")
    parser.add_argument("--no-chrome", action="store_true", help="Skip Chrome headless measurement & auto-repair")
    args = parser.parse_args()

    build_magazine(Path(args.version_dir), use_chrome=not args.no_chrome)
    return 0


if __name__ == "__main__":
    sys.exit(main())
