#!/usr/bin/env python3
"""
Générateur déterministe de l'édition HTML de publication du rapport complet
(43 851 mots, 59 tableaux, 9 figures, 288 références, Annexes A–D).

Lit directement le fichier .docx source en lecture seule (aucune dépendance externe,
stdlib Python uniquement : zipfile + xml.etree.ElementTree), extrait les 9 figures
haute résolution vers publication/rapport/media/ et produit :
  - publication/rapport/rapport.html
  - publication/rapport/styles.css
  - publication/rapport/media/image1.png .. image9.png

Direction artistique jumelle du magazine HORIZON AGENTIQUE.
"""

from __future__ import annotations

import html
import json
import os
import re
import struct
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional, Tuple

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

ROOT_DIR = Path(__file__).resolve().parents[3]
SRC_DOCX = ROOT_DIR / "Interoperabilite_Automatisation_Agentique_Services_Financiers_2027_2031.docx"
OUT_DIR = ROOT_DIR / "publication" / "rapport"
MEDIA_DIR = OUT_DIR / "media"

VERIFIED_BADGES = {
    "[Fait vérifié ≤ 2026]",
    "[Fait vérifié]",
}
PROSPECTIVE_BADGES = {
    "[Prospective 2027–2031]",
    "[Projection 2027–2031]",
    "[Projection]",
    "[Projection prospective]",
}
TIER_BADGES = {
    "[Académique ArXiv]",
    "[Primaire réglementaire]",
    "[Standard officiel]",
    "[Primaire institutionnelle]",
    "[Étude institutionnelle]",
    "[Primaire législatif]",
    "[Académique revue/conférence]",
    "[Association sectorielle officielle]",
    "[Organisme international]",
    "[Standard officiel (Actuariat)]",
    "[Primaire jurisprudentiel]",
    "[Source primaire auteur]",
    "[Primaire]",
    "[Source officielle]",
}

CITE_GROUP_RE = re.compile(r"\[(\d{1,3}(?:\s*(?:,|–|-)\s*\d{1,3})*)\]")
MAX_REF_NUM = 288


def get_plain_text(el: ET.Element) -> str:
    parts: List[str] = []
    for sub in el.iter():
        if sub.tag == f"{W}t" and sub.text:
            parts.append(sub.text)
        elif sub.tag == f"{W}tab":
            parts.append("\t")
        elif sub.tag == f"{W}br":
            parts.append("\n")
    return "".join(parts)


def get_word_text(el: ET.Element) -> str:
    return "".join(t.text or "" for t in el.iter(f"{W}t"))


def slugify_heading(num: str, title: str) -> str:
    num_clean = num.strip().lower()
    if num_clean.startswith("annexe "):
        letter = num_clean.split()[-1]
        return f"sec-annexe-{letter}"
    if re.fullmatch(r"\d+", num_clean):
        return f"sec-ch{num_clean}"
    if re.fullmatch(r"\d+(?:\.\d+)+", num_clean):
        return "sec-" + num_clean.replace(".", "-")
    if title.strip().lower().startswith("référence"):
        return "sec-references"
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return f"sec-{slug[:42]}" if slug else "sec-item"


def slugify_table_caption(caption_text: str, seq_idx: int) -> str:
    m = re.match(r"Tableau\s+([A-Za-z0-9]+(?:\.\d+)?)", caption_text.strip())
    if m:
        key = m.group(1).lower().replace(".", "-")
        return f"tbl-{key}"
    return f"tbl-data-{seq_idx}"


def slugify_fig_caption(caption_text: str, seq_idx: int) -> str:
    m = re.match(r"Figure\s+(\d+)", caption_text.strip())
    if m:
        return f"fig-{m.group(1)}"
    return f"fig-{seq_idx}"


def extract_media(zf: zipfile.ZipFile) -> Dict[str, Tuple[int, int]]:
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    dims: Dict[str, Tuple[int, int]] = {}
    for name in sorted(zf.namelist()):
        if name.startswith("word/media/") and name.lower().endswith(".png"):
            fname = os.path.basename(name)
            raw = zf.read(name)
            (MEDIA_DIR / fname).write_bytes(raw)
            if raw[:8] == b"\x89PNG\r\n\x1a\n" and len(raw) >= 24:
                w, h = struct.unpack(">II", raw[16:24])
                dims[fname] = (w, h)
            else:
                dims[fname] = (1600, 900)
    return dims


def is_flag_on(rPr: Optional[ET.Element], tag_name: str) -> bool:
    if rPr is None:
        return False
    el = rPr.find(f"{W}{tag_name}")
    if el is None:
        return False
    val = el.get(f"{W}val")
    if val is None:
        return True
    return val.lower() not in ("0", "false", "none")


class ReportBuilder:
    def __init__(self, docx_path: Path) -> None:
        self.docx_path = docx_path
        self.rels: Dict[str, Tuple[str, str]] = {}
        self.media_dims: Dict[str, Tuple[int, int]] = {}
        self.cite_counts: Dict[int, int] = {}
        self.first_cite_id: Dict[int, str] = {}
        self.toc_entries: List[Dict[str, str]] = []
        self.heading_id_by_key: Dict[str, str] = {}
        self.table_id_by_key: Dict[str, str] = {}
        self.fig_id_by_key: Dict[str, str] = {}
        self.table_seq = 0
        self.data_table_seq = 0
        self.fig_seq = 0
        self.src_words_body = 0
        self.src_words_tables = 0
        self.src_words_toc = 0

    def linkify_citations(self, escaped_text: str) -> str:
        def repl(m: re.Match) -> str:
            inner = m.group(1)
            nums = [int(x) for x in re.findall(r"\d+", inner)]
            if not nums or not all(1 <= n <= MAX_REF_NUM for n in nums):
                return m.group(0)
            parts = re.split(r"(\d+)", inner)
            out: List[str] = ["["]
            for part in parts:
                if part.isdigit():
                    n = int(part)
                    self.cite_counts[n] = self.cite_counts.get(n, 0) + 1
                    cid = f"cite-{n}-{self.cite_counts[n]}"
                    if n not in self.first_cite_id:
                        self.first_cite_id[n] = cid
                    out.append(
                        f'<a href="#ref-{n}" class="cite-link" data-ref="{n}" id="{cid}" '
                        f'title="Voir la référence [{n}]">{n}</a>'
                    )
                else:
                    out.append(part)
            out.append("]")
            return "".join(out)

        return CITE_GROUP_RE.sub(repl, escaped_text)

    def render_run(
        self,
        r_el: ET.Element,
        *,
        enable_cites: bool = True,
        strip_leading_bullet: bool = False,
        is_equation: bool = False,
        is_reference: bool = False,
    ) -> Tuple[str, bool]:
        """Render a single <w:r> element to HTML. Returns (html_str, stripped_bullet_flag)."""
        rPr = r_el.find(f"{W}rPr")
        bold = is_flag_on(rPr, "b")
        italic = is_flag_on(rPr, "i")
        vert = None
        font_name = ""
        if rPr is not None:
            va = rPr.find(f"{W}vertAlign")
            if va is not None:
                vert = va.get(f"{W}val")
            rf = rPr.find(f"{W}rFonts")
            if rf is not None:
                font_name = (rf.get(f"{W}ascii") or rf.get(f"{W}hAnsi") or "").lower()

        raw_parts: List[str] = []
        for ch in r_el:
            if ch.tag == f"{W}t" and ch.text:
                raw_parts.append(ch.text)
            elif ch.tag == f"{W}tab":
                raw_parts.append(" ")
            elif ch.tag == f"{W}br":
                raw_parts.append("\n")

        raw = "".join(raw_parts)
        did_strip = False
        if strip_leading_bullet and raw:
            stripped = re.sub(r"^\s*•\s*", "", raw, count=1)
            if stripped != raw:
                raw = stripped
                did_strip = True

        if not raw:
            return "", did_strip

        # Preserve leading/trailing spaces cleanly around badges
        trimmed = raw.strip()
        lead_sp = raw[: len(raw) - len(raw.lstrip())]
        trail_sp = raw[len(raw.rstrip()) :]

        if not is_equation:
            if trimmed in VERIFIED_BADGES:
                return (
                    f'{html.escape(lead_sp)}<span class="ep-badge ep-badge--verified">{html.escape(trimmed)}</span>{html.escape(trail_sp)}',
                    did_strip,
                )
            if trimmed in PROSPECTIVE_BADGES:
                return (
                    f'{html.escape(lead_sp)}<span class="ep-badge ep-badge--prospective">{html.escape(trimmed)}</span>{html.escape(trail_sp)}',
                    did_strip,
                )
            if is_reference and trimmed in TIER_BADGES:
                return (
                    f'{html.escape(lead_sp)}<span class="ref-tier-badge">{html.escape(trimmed)}</span>{html.escape(trail_sp)}',
                    did_strip,
                )

        escaped = html.escape(raw).replace("\n", "<br>")
        if enable_cites and not is_equation and not is_reference:
            escaped = self.linkify_citations(escaped)

        is_mono = ("consolas" in font_name or "courier" in font_name) and not is_equation and len(trimmed) > 0
        # Avoid wrapping long metadata lines in <code>
        if is_mono and len(trimmed) <= 68 and not trimmed.startswith("Catégories") and not trimmed.startswith("État de l'art"):
            escaped = f'<code class="inline-code">{escaped}</code>'

        if vert == "superscript":
            escaped = f"<sup>{escaped}</sup>"
        elif vert == "subscript":
            escaped = f"<sub>{escaped}</sub>"

        if italic:
            escaped = f"<em>{escaped}</em>"
        if bold:
            escaped = f"<strong>{escaped}</strong>"

        return escaped, did_strip

    def render_para_inline(
        self,
        p_el: ET.Element,
        *,
        enable_cites: bool = True,
        strip_leading_bullet: bool = False,
        is_equation: bool = False,
        is_reference: bool = False,
    ) -> str:
        out: List[str] = []
        bullet_pending = strip_leading_bullet
        for ch in p_el:
            if ch.tag == f"{W}r":
                frag, did_strip = self.render_run(
                    ch,
                    enable_cites=enable_cites,
                    strip_leading_bullet=bullet_pending,
                    is_equation=is_equation,
                    is_reference=is_reference,
                )
                if did_strip:
                    bullet_pending = False
                elif frag.strip():
                    bullet_pending = False
                out.append(frag)
            elif ch.tag == f"{W}hyperlink":
                rid = ch.get(f"{R}id")
                is_external = bool(rid and rid in self.rels)
                inner_parts = []
                for sub_r in ch.findall(f"{W}r"):
                    f_html, _ = self.render_run(
                        sub_r,
                        enable_cites=(enable_cites and not is_external),
                        strip_leading_bullet=False,
                        is_equation=is_equation,
                        is_reference=is_reference,
                    )
                    inner_parts.append(f_html)
                inner_html = "".join(inner_parts)
                if is_external:
                    _, target = self.rels[rid]
                    safe_url = html.escape(target, quote=True)
                    out.append(
                        f'<a href="{safe_url}" class="ext-link" target="_blank" rel="noopener noreferrer">{inner_html}</a>'
                    )
                else:
                    out.append(inner_html)
        return "".join(out)

    def parse_heading_parts(self, p_el: ET.Element) -> Tuple[str, str]:
        """Extract (number_label, title_text) from Titre1/2/3 paragraphs."""
        runs_text: List[str] = []
        for ch in p_el:
            if ch.tag == f"{W}r":
                for sub in ch:
                    if sub.tag == f"{W}t" and sub.text:
                        runs_text.append(sub.text)
                    elif sub.tag == f"{W}tab":
                        runs_text.append("\t")
        joined = "".join(runs_text)
        segments = [s.strip() for s in joined.split("\t") if s.strip()]
        if len(segments) >= 2:
            return segments[0], " ".join(segments[1:])
        if len(segments) == 1:
            return "", segments[0]
        return "", get_word_text(p_el).strip()

    def parse_toc_entry(self, p_el: ET.Element) -> Tuple[str, str]:
        """Extract (prefix/num, title) from Word TOC/LOT/LOF entry, omitting stale page digits."""
        parts: List[str] = []
        for sub in p_el.iter():
            if sub.tag == f"{W}t" and sub.text:
                parts.append(sub.text)
            elif sub.tag == f"{W}tab":
                parts.append("\t")
        segs = [s.strip() for s in "".join(parts).split("\t") if s.strip()]
        # Last segment is typically the Word page number (digits)
        if len(segs) >= 2 and re.fullmatch(r"\d+", segs[-1]):
            segs = segs[:-1]
        if len(segs) >= 2:
            return segs[0], " ".join(segs[1:])
        if len(segs) == 1:
            txt = segs[0]
            m = re.match(r"^((?:Tableau|Figure)\s+[A-Za-z0-9]+(?:\.\d+)?)\s*:\s*(.*)$", txt)
            if m:
                return m.group(1), m.group(2)
            return "", txt
        return "", ""

    def classify_table(self, tbl_el: ET.Element, body_idx: int) -> str:
        rows = tbl_el.findall(f"{W}tr")
        if body_idx == 1 and len(rows) == 1 and len(rows[0].findall(f"{W}tc")) == 1:
            return "hero_title"
        if len(rows) == 1:
            tcs = rows[0].findall(f"{W}tc")
            if len(tcs) == 2:
                right_txt = get_word_text(tcs[1]).strip()
                if re.fullmatch(r"\(\d+\.\d+\)", right_txt):
                    return "equation"
            if len(tcs) == 1:
                return "callout"
        return "data"

    def render_callout_table(self, tbl_el: ET.Element, t_num: int) -> str:
        tc = tbl_el.find(f"{W}tr/{W}tc")
        assert tc is not None
        bdr = tc.find(f"{W}tcPr/{W}tcBorders")
        lb = ""
        if bdr is not None and bdr.find(f"{W}left") is not None:
            lb = (bdr.find(f"{W}left").get(f"{W}color") or "").upper()
        if lb == "9A5B13":
            variant = "copper"
            tag_label = "POINT DE VIGILANCE"
        elif lb == "0F6268":
            variant = "teal"
            tag_label = "PERSPECTIVE & REPÈRE"
        else:
            variant = "navy"
            tag_label = "NOTE ANALYTIQUE"

        ps = tc.findall(f"{W}p")
        inner_blocks: List[str] = []
        bullet_buf: List[str] = []

        def flush_bullets() -> None:
            if bullet_buf:
                inner_blocks.append('<ul class="callout-list">' + "".join(bullet_buf) + "</ul>")
                bullet_buf.clear()

        for idx, p in enumerate(ps):
            plain = get_word_text(p).strip()
            if not plain:
                continue
            if idx == 0:
                flush_bullets()
                # Check if title starts with "Discipline probatoire", "Définition", etc.
                title_html = self.render_para_inline(p, enable_cites=True)
                inner_blocks.append(f'<div class="callout-head"><span class="callout-tag">{tag_label}</span><p class="callout-title">{title_html}</p></div>')
            elif plain.startswith("•"):
                li_html = self.render_para_inline(p, enable_cites=True, strip_leading_bullet=True)
                bullet_buf.append(f"<li>{li_html}</li>")
            else:
                flush_bullets()
                p_html = self.render_para_inline(p, enable_cites=True)
                inner_blocks.append(f'<p class="callout-p">{p_html}</p>')
        flush_bullets()

        return (
            f'<aside class="callout callout--{variant}">'
            f'<table class="callout-table" data-docx-table="{t_num}" role="presentation">'
            f'<tbody><tr><td>{"".join(inner_blocks)}</td></tr></tbody>'
            f"</table></aside>"
        )

    def render_equation_table(self, tbl_el: ET.Element, t_num: int) -> str:
        tcs = tbl_el.findall(f"{W}tr/{W}tc")
        formula_ps = [self.render_para_inline(p, enable_cites=False, is_equation=True) for p in tcs[0].findall(f"{W}p")]
        num_ps = [self.render_para_inline(p, enable_cites=False, is_equation=True) for p in tcs[1].findall(f"{W}p")]
        formula_html = " ".join(x for x in formula_ps if x.strip())
        num_html = " ".join(x for x in num_ps if x.strip())
        eq_id = re.sub(r"[^0-9]+", "-", get_word_text(tcs[1]).strip()).strip("-")
        return (
            f'<div class="equation-block" id="eq-{eq_id}">'
            f'<table class="equation-table" data-docx-table="{t_num}" role="presentation">'
            f'<tbody><tr>'
            f'<td class="eq-formula">{formula_html}</td>'
            f'<td class="eq-num">{num_html}</td>'
            f"</tr></tbody></table></div>"
        )

    def render_data_table(self, tbl_el: ET.Element, t_num: int, caption_html: Optional[str], caption_plain: str) -> str:
        self.data_table_seq += 1
        tbl_id = slugify_table_caption(caption_plain, self.data_table_seq)
        cap_id = f"{tbl_id}-cap"
        rows = tbl_el.findall(f"{W}tr")
        if not rows:
            return ""

        def render_cell_content(tc_el: ET.Element) -> str:
            ps = tc_el.findall(f"{W}p")
            rendered = [self.render_para_inline(p, enable_cites=True) for p in ps]
            rendered = [r for r in rendered if r.strip()]
            if len(rendered) <= 1:
                return rendered[0] if rendered else ""
            return "".join(f'<span class="cell-line">{r}</span>' for r in rendered)

        header_cells = rows[0].findall(f"{W}tc")
        thead_tds = "".join(f'<th scope="col">{render_cell_content(tc)}</th>' for tc in header_cells)

        body_rows_html: List[str] = []
        for r_el in rows[1:]:
            tcs = r_el.findall(f"{W}tc")
            cells_html = []
            for c_idx, tc in enumerate(tcs):
                cls = ' class="col-first"' if c_idx == 0 else ""
                cells_html.append(f"<td{cls}>{render_cell_content(tc)}</td>")
            body_rows_html.append("<tr>" + "".join(cells_html) + "</tr>")

        dense_cls = " data-table--dense" if (len(header_cells) >= 6 or len(rows) > 20) else ""
        tall_cls = " table-wrapper--tall" if len(rows) > 16 else ""

        cap_block = ""
        aria_attr = f'aria-label="Tableau {self.data_table_seq}"'
        if caption_html:
            cap_block = f'<div class="table-caption" id="{cap_id}">{caption_html}</div>'
            aria_attr = f'aria-labelledby="{cap_id}"'

        return (
            f'<figure class="table-figure" id="{tbl_id}">'
            f"{cap_block}"
            f'<div class="table-wrapper{tall_cls}" tabindex="0" role="region" {aria_attr}>'
            f'<table class="data-table{dense_cls}" data-docx-table="{t_num}">'
            f"<thead><tr>{thead_tds}</tr></thead>"
            f'<tbody>{"".join(body_rows_html)}</tbody>'
            f"</table></div></figure>"
        )

    def build(self) -> Dict[str, int]:
        with zipfile.ZipFile(self.docx_path) as zf:
            self.media_dims = extract_media(zf)
            doc_xml = ET.fromstring(zf.read("word/document.xml"))
            rels_xml = ET.fromstring(zf.read("word/_rels/document.xml.rels"))

        for rel in rels_xml:
            self.rels[rel.get("Id", "")] = (
                (rel.get("Type") or "").split("/")[-1],
                rel.get("Target") or "",
            )

        body = doc_xml.find(f"{W}body")
        assert body is not None
        children = list(body)

        # Pre-pass: map all headings, tables, and figures to stable IDs for front-index links
        pre_data_tbl = 0
        pre_fig = 0
        for idx, el in enumerate(children):
            if el.tag == f"{W}p":
                ps = el.find(f"{W}pPr/{W}pStyle")
                sid = ps.get(f"{W}val") if ps is not None else "Normal"
                if sid in ("Titre1", "Titre2", "Titre3"):
                    num, title = self.parse_heading_parts(el)
                    hid = slugify_heading(num, title)
                    key = (num or title).strip().lower()
                    self.heading_id_by_key[key] = hid
                    self.toc_entries.append({
                        "level": sid[-1],
                        "num": num,
                        "title": title,
                        "id": hid,
                    })
                elif sid == "Lgende":
                    plain = get_word_text(el).strip()
                    if plain.startswith("Tableau "):
                        pre_data_tbl += 1
                        tid = slugify_table_caption(plain, pre_data_tbl)
                        m = re.match(r"^(Tableau\s+[A-Za-z0-9]+(?:\.\d+)?)", plain)
                        if m:
                            self.table_id_by_key[m.group(1).lower()] = tid
                    elif plain.startswith("Figure "):
                        pre_fig += 1
                        fid = slugify_fig_caption(plain, pre_fig)
                        m = re.match(r"^(Figure\s+\d+)", plain)
                        if m:
                            self.fig_id_by_key[m.group(1).lower()] = fid

        # Source word counts (excluding sectPr)
        toc_styles = {"ArxivFrontHeading", "TM1", "TM2", "TM3", "Tabledesillustrations"}
        for idx, el in enumerate(children):
            if el.tag == f"{W}p":
                ps = el.find(f"{W}pPr/{W}pStyle")
                sid = ps.get(f"{W}val") if ps is not None else "Normal"
                wc = len(get_word_text(el).split())
                if sid in toc_styles or (15 <= idx <= 164):
                    self.src_words_toc += wc
                else:
                    self.src_words_body += wc
            elif el.tag == f"{W}tbl":
                for tc in el.findall(f".//{W}tc"):
                    self.src_words_tables += len(get_word_text(tc).split())

        # Render front matter (body[0..14])
        hero_html = self._build_hero_and_abstract(children[:15])

        # Render front index (body[15..164]: TOC, List of Tables, List of Figures)
        front_index_html = self._build_front_index(children[15:165])

        # Render main report body (body[165:])
        body_sections_html = self._build_main_body(children[165:], start_body_idx=165)

        # Build sidebar TOC HTML
        sidebar_toc_html = self._build_sidebar_toc()

        # Assemble full HTML document
        full_html = self._assemble_html(hero_html, front_index_html, body_sections_html, sidebar_toc_html)

        OUT_DIR.mkdir(parents=True, exist_ok=True)
        (OUT_DIR / "styles.css").write_text(BUILD_CSS(), encoding="utf-8")
        (OUT_DIR / "rapport.html").write_text(full_html, encoding="utf-8")

        # Word parity verification on generated HTML
        # Strip <script>, <style>, <nav>, <aside class="toc-sidebar">, <dialog> to measure article text
        article_m = re.search(r'<article[^>]*id="report-article"[^>]*>(.*?)</article>', full_html, re.S)
        assert article_m is not None
        article_html = article_m.group(1)
        # Remove UI-only chrome inside article to measure exact content word parity
        article_clean = re.sub(r'<div class="hero-actions">.*?</div>', " ", article_html, flags=re.S)
        article_clean = re.sub(r'<footer class="report-colophon">.*?</footer>', " ", article_clean, flags=re.S)
        article_clean = re.sub(r'<span class="fig-zoom-badge">.*?</span>', " ", article_clean, flags=re.S)
        article_clean = re.sub(r'<a [^>]*class="ref-backlink"[^>]*>.*?</a>', " ", article_clean, flags=re.S)
        article_clean = re.sub(r'<span class="callout-tag">.*?</span>', " ", article_clean, flags=re.S)
        article_clean = re.sub(r'<span class="chapter-kicker">.*?</span>', " ", article_clean, flags=re.S)
        article_clean = re.sub(r'<span class="abstract-kicker">.*?</span>', " ", article_clean, flags=re.S)
        article_clean = re.sub(r'<span class="index-(?:kicker|count)">.*?</span>', " ", article_clean, flags=re.S)
        article_clean = re.sub(r'<span class="sr-only">.*?</span>', " ", article_clean, flags=re.S)
        # Replace block-level boundaries with spaces, inline tags with empty string
        article_clean = re.sub(r"</?(?:p|div|li|td|th|tr|h[1-6]|section|header|footer|aside|figure|figcaption|summary|details|br)\b[^>]*>", " ", article_clean)
        article_clean = re.sub(r"<[^>]+>", "", article_clean)
        article_text = html.unescape(article_clean)
        html_total_words = len(article_text.split())

        # Count tables, figures, refs, headings in HTML
        tbl_count = len(re.findall(r"<table\b", article_html))
        data_tbl_count = len(re.findall(r'class="data-table\b', article_html))
        fig_count = len(re.findall(r'class="report-figure"', article_html))
        ref_count = len(re.findall(r'class="ref-item"', article_html))

        stats = {
            "docx_words_substantive_paras": self.src_words_body,
            "docx_words_tables": self.src_words_tables,
            "docx_words_substantive_total": self.src_words_body + self.src_words_tables,
            "docx_words_toc_lot_lof": self.src_words_toc,
            "docx_words_grand_total": self.src_words_body + self.src_words_tables + self.src_words_toc,
            "html_article_words": html_total_words,
            "tables_total": tbl_count,
            "tables_data": data_tbl_count,
            "figures": fig_count,
            "references": ref_count,
            "toc_headings": len(self.toc_entries),
            "citation_links_created": sum(self.cite_counts.values()),
            "unique_refs_cited": len(self.cite_counts),
        }

        # Strict assertions
        assert tbl_count == 59, f"Expected 59 tables, got {tbl_count}"
        assert fig_count == 9, f"Expected 9 figures, got {fig_count}"
        assert ref_count == 288, f"Expected 288 references, got {ref_count}"
        ratio = html_total_words / stats["docx_words_grand_total"]
        assert ratio >= 0.99, f"Word parity drop detected: {html_total_words} vs {stats['docx_words_grand_total']} ({ratio:.4f})"

        return stats

    def _build_hero_and_abstract(self, front_els: List[ET.Element]) -> str:
        # 0: kicker, 1: T01 title table, 2: subtitle, 3: authors, 4: institution, 5: date, 6: categories,
        # 7: epistemic strip, 8: "Résumé", 9-10: abstract paras, 11: keywords, 12: empty, 13: T02 callout, 14: empty
        kicker_html = self.render_para_inline(front_els[0], enable_cites=False)
        kicker_html = re.sub(r"(ARXIV)\s+(DÉCEMBRE)", r"\1 • \2", kicker_html)
        # T01
        self.table_seq += 1
        t01_p = front_els[1].find(f"{W}tr/{W}tc/{W}p")
        title_html = self.render_para_inline(t01_p, enable_cites=False) if t01_p is not None else ""
        subtitle_html = self.render_para_inline(front_els[2], enable_cites=False)
        authors_html = self.render_para_inline(front_els[3], enable_cites=False)
        inst_html = self.render_para_inline(front_els[4], enable_cites=False)
        date_html = self.render_para_inline(front_els[5], enable_cites=False)
        cats_html = self.render_para_inline(front_els[6], enable_cites=False)
        epistemic_html = self.render_para_inline(front_els[7], enable_cites=False)

        resume_heading = self.render_para_inline(front_els[8], enable_cites=False)
        abs_p1 = self.render_para_inline(front_els[9], enable_cites=True)
        abs_p2 = self.render_para_inline(front_els[10], enable_cites=True)
        kw_html = self.render_para_inline(front_els[11], enable_cites=False)

        # T02 callout
        self.table_seq += 1
        callout_t02 = self.render_callout_table(front_els[13], self.table_seq)

        return f"""
<header class="report-hero" id="top">
  <div class="hero-top-band">
    <div class="hero-kicker">{kicker_html}</div>
    <table class="hero-title-table" data-docx-table="1" role="presentation">
      <tbody><tr><td><h1 class="report-title">{title_html}</h1></td></tr></tbody>
    </table>
    <p class="report-subtitle">{subtitle_html}</p>
    <div class="hero-meta-grid">
      <p class="hero-authors">{authors_html}</p>
      <p class="hero-institution">{inst_html}</p>
      <p class="hero-date">{date_html}</p>
      <p class="hero-categories">{cats_html}</p>
    </div>
    <div class="hero-epistemic-bar">
      <span class="ep-dot ep-dot--teal" aria-hidden="true"></span>
      <span>{epistemic_html}</span>
      <span class="ep-dot ep-dot--copper" aria-hidden="true"></span>
    </div>
    <div class="hero-actions">
      <a href="rapport.pdf" class="hero-btn hero-btn--gold">Télécharger le PDF de publication</a>
      <a href="Interoperabilite_Automatisation_Agentique_Services_Financiers_2027_2031.docx" class="hero-btn hero-btn--ghost">Word révisé (.docx)</a>
      <a href="../magazine/magazine.html" class="hero-btn hero-btn--copper">Lire le Magazine HORIZON AGENTIQUE</a>
      <a href="../index.html" class="hero-btn hero-btn--ghost">Portail de publication</a>
    </div>
  </div>
  <section class="abstract-card" aria-labelledby="abstract-title">
    <div class="abstract-header">
      <span class="abstract-kicker">SYNTHÈSE EXÉCUTIVE</span>
      <h2 id="abstract-title" class="abstract-title">{resume_heading}</h2>
    </div>
    <div class="abstract-body">
      <p class="body-p">{abs_p1}</p>
      <p class="body-p">{abs_p2}</p>
    </div>
    <p class="abstract-keywords">{kw_html}</p>
  </section>
  {callout_t02}
</header>
"""

    def _build_front_index(self, els: List[ET.Element]) -> str:
        sections: Dict[str, List[Tuple[str, str, str, str]]] = {
            "toc": [],
            "lot": [],
            "lof": [],
        }
        section_titles: Dict[str, str] = {
            "toc": "Table des matières",
            "lot": "Liste des tableaux",
            "lof": "Liste des figures",
        }
        cur = "toc"
        for el in els:
            if el.tag != f"{W}p":
                continue
            ps = el.find(f"{W}pPr/{W}pStyle")
            sid = ps.get(f"{W}val") if ps is not None else "Normal"
            plain = get_word_text(el).strip()
            if not plain:
                continue
            if sid == "ArxivFrontHeading":
                low = plain.lower()
                if "tableau" in low:
                    cur = "lot"
                    section_titles["lot"] = plain
                elif "figure" in low:
                    cur = "lof"
                    section_titles["lof"] = plain
                else:
                    cur = "toc"
                    section_titles["toc"] = plain
                continue
            num, title = self.parse_toc_entry(el)
            if not num and not title:
                continue
            if cur == "toc":
                lvl = sid[-1] if sid in ("TM1", "TM2", "TM3") else "1"
                key = (num or title).strip().lower()
                target_id = self.heading_id_by_key.get(key, "")
                if not target_id and title.lower().startswith("référence"):
                    target_id = "sec-references"
                sections["toc"].append((lvl, num, title, target_id))
            elif cur == "lot":
                target_id = self.table_id_by_key.get(num.lower(), "")
                sections["lot"].append(("1", num, title, target_id))
            elif cur == "lof":
                target_id = self.fig_id_by_key.get(num.lower(), "")
                sections["lof"].append(("1", num, title, target_id))

        def render_index_list(items: List[Tuple[str, str, str, str]], kind: str) -> str:
            lis = []
            for lvl, num, title, tid in items:
                href = f"#{tid}" if tid else "#top"
                num_span = f'<span class="idx-num">{html.escape(num)}</span> ' if num else ""
                lis.append(
                    f'<li class="idx-item idx-lvl-{lvl}"><a href="{href}">{num_span}'
                    f'<span class="idx-title">{html.escape(title)}</span></a></li>'
                )
            return f'<ul class="idx-list idx-list--{kind}">{"".join(lis)}</ul>'

        return f"""
<section class="front-index" id="front-index" aria-label="Index complets de la monographie">
  <details class="index-panel" open>
    <summary class="index-summary">
      <span class="index-kicker">REPÈRES</span>
      <span class="index-heading">{html.escape(section_titles["toc"])}</span>
      <span class="index-count">{len(sections["toc"])} entrées</span>
    </summary>
    <div class="index-body">{render_index_list(sections["toc"], "toc")}</div>
  </details>
  <details class="index-panel" open>
    <summary class="index-summary">
      <span class="index-kicker">DONNÉES</span>
      <span class="index-heading">{html.escape(section_titles["lot"])}</span>
      <span class="index-count">{len(sections["lot"])} tableaux</span>
    </summary>
    <div class="index-body">{render_index_list(sections["lot"], "lot")}</div>
  </details>
  <details class="index-panel" open>
    <summary class="index-summary">
      <span class="index-kicker">SCHÉMAS</span>
      <span class="index-heading">{html.escape(section_titles["lof"])}</span>
      <span class="index-count">{len(sections["lof"])} figures</span>
    </summary>
    <div class="index-body">{render_index_list(sections["lof"], "lof")}</div>
  </details>
</section>
"""

    def _build_main_body(self, els: List[ET.Element], start_body_idx: int) -> str:
        out: List[str] = []
        in_section = False
        in_references = False
        ref_list_open = False
        bullet_buf: List[str] = []
        pending_tbl_caption: Optional[Tuple[str, str]] = None

        def flush_bullets() -> None:
            if bullet_buf:
                out.append('<ul class="report-list">' + "".join(bullet_buf) + "</ul>")
                bullet_buf.clear()

        def close_ref_list() -> None:
            nonlocal ref_list_open
            if ref_list_open:
                out.append("</ol>")
                ref_list_open = False

        i = 0
        n = len(els)
        while i < n:
            el = els[i]
            abs_idx = start_body_idx + i

            if el.tag == f"{W}sectPr":
                i += 1
                continue

            if el.tag == f"{W}tbl":
                flush_bullets()
                close_ref_list()
                self.table_seq += 1
                kind = self.classify_table(el, abs_idx)
                if kind == "equation":
                    out.append(self.render_equation_table(el, self.table_seq))
                elif kind == "callout":
                    out.append(self.render_callout_table(el, self.table_seq))
                else:
                    cap_html, cap_plain = pending_tbl_caption if pending_tbl_caption else (None, "")
                    pending_tbl_caption = None
                    out.append(self.render_data_table(el, self.table_seq, cap_html, cap_plain))
                i += 1
                continue

            if el.tag != f"{W}p":
                i += 1
                continue

            ps = el.find(f"{W}pPr/{W}pStyle")
            sid = ps.get(f"{W}val") if ps is not None else "Normal"

            # Check for embedded image
            blips = el.findall(f".//{A}blip")
            if blips:
                flush_bullets()
                close_ref_list()
                rid = blips[0].get(f"{R}embed", "")
                _, target = self.rels.get(rid, ("", ""))
                fname = os.path.basename(target)
                w, h = self.media_dims.get(fname, (1600, 900))
                self.fig_seq += 1
                cap_html = ""
                cap_plain = f"Figure {self.fig_seq}"
                # Look ahead for immediately following Lgende paragraph
                if i + 1 < n and els[i + 1].tag == f"{W}p":
                    nxt_ps = els[i + 1].find(f"{W}pPr/{W}pStyle")
                    nxt_sid = nxt_ps.get(f"{W}val") if nxt_ps is not None else ""
                    if nxt_sid == "Lgende":
                        cap_plain = get_word_text(els[i + 1]).strip()
                        cap_html = self.render_para_inline(els[i + 1], enable_cites=True)
                        i += 1
                fid = slugify_fig_caption(cap_plain, self.fig_seq)
                short_title_m = re.match(r"^(Figure\s+\d+)\s*:\s*(.*)$", cap_plain)
                fig_label = short_title_m.group(1) if short_title_m else f"Figure {self.fig_seq}"
                alt_text = html.escape(cap_plain[:260], quote=True)
                cap_attr = html.escape(cap_plain, quote=True)
                out.append(
                    f'<figure class="report-figure" id="{fid}">'
                    f'<button type="button" class="fig-zoom-btn" '
                    f'data-lightbox-src="media/{html.escape(fname, quote=True)}" '
                    f'data-lightbox-title="{html.escape(fig_label, quote=True)}" '
                    f'data-lightbox-caption="{cap_attr}" '
                    f'aria-label="Agrandir {html.escape(fig_label, quote=True)}">'
                    f'<img src="media/{html.escape(fname, quote=True)}" alt="{alt_text}" '
                    f'width="{w}" height="{h}" loading="lazy" decoding="async" class="report-fig-img">'
                    f'<span class="fig-zoom-badge">Agrandir &#x2922;</span>'
                    f"</button>"
                    f'<figcaption class="fig-caption">{cap_html}</figcaption>'
                    f"</figure>"
                )
                i += 1
                continue

            plain = get_word_text(el).strip()
            if not plain:
                i += 1
                continue

            # Headings
            if sid == "Titre1":
                flush_bullets()
                close_ref_list()
                if in_section:
                    out.append("</section>")
                num, title = self.parse_heading_parts(el)
                hid = slugify_heading(num, title)
                in_references = title.strip().lower().startswith("référence")
                in_section = True
                if num.lower().startswith("annexe "):
                    badge = f'<span class="chapter-kicker">{html.escape(num.upper())}</span>'
                    num_span = f'<span class="sr-only">{html.escape(num)} — </span>'
                    sec_cls = "report-chapter report-chapter--annex"
                elif in_references:
                    badge = '<span class="chapter-kicker">BIBLIOGRAPHIE PRIMAIRE • 288 SOURCES VÉRIFIÉES</span>'
                    num_span = ""
                    sec_cls = "report-chapter report-chapter--refs"
                else:
                    badge = f'<span class="chapter-kicker">CHAPITRE {html.escape(num)}</span>'
                    num_span = f'<span class="sec-num">{html.escape(num)}</span>'
                    sec_cls = "report-chapter"

                out.append(
                    f'<section class="{sec_cls}" id="{hid}" data-toc-id="{hid}">'
                    f'<header class="chapter-header">{badge}'
                    f'<h2 class="chapter-title">{num_span}<span class="sec-text">{html.escape(title)}</span></h2>'
                    f"</header>"
                )
                i += 1
                continue

            if sid == "Titre2":
                flush_bullets()
                close_ref_list()
                num, title = self.parse_heading_parts(el)
                hid = slugify_heading(num, title)
                num_span = f'<span class="sec-num">{html.escape(num)}</span>' if num else ""
                out.append(
                    f'<h3 class="section-title" id="{hid}" data-toc-id="{hid}">'
                    f'{num_span}<span class="sec-text">{html.escape(title)}</span></h3>'
                )
                i += 1
                continue

            if sid == "Titre3":
                flush_bullets()
                close_ref_list()
                num, title = self.parse_heading_parts(el)
                hid = slugify_heading(num, title)
                num_span = f'<span class="sec-num">{html.escape(num)}</span>' if num else ""
                out.append(
                    f'<h4 class="subsection-title" id="{hid}" data-toc-id="{hid}">'
                    f'{num_span}<span class="sec-text">{html.escape(title)}</span></h4>'
                )
                i += 1
                continue

            # Table caption preceding a data table
            if sid == "Lgende":
                flush_bullets()
                close_ref_list()
                cap_html = self.render_para_inline(el, enable_cites=True)
                if i + 1 < n and els[i + 1].tag == f"{W}tbl":
                    pending_tbl_caption = (cap_html, plain)
                else:
                    out.append(f'<p class="standalone-caption">{cap_html}</p>')
                i += 1
                continue

            # References entries
            if in_references:
                m_ref = re.match(r"^\[(\d+)\]\s*", plain)
                if m_ref:
                    if not ref_list_open:
                        out.append('<ol class="ref-list">')
                        ref_list_open = True
                    rnum = int(m_ref.group(1))
                    # Render runs skipping leading "[N]" token into its own styled span
                    rendered_runs = self._render_reference_item(el, rnum)
                    first_back = self.first_cite_id.get(rnum, "")
                    back_html = (
                        f' <a href="#{first_back}" class="ref-backlink" data-ref-back="{rnum}" '
                        f'title="Retour à la citation dans le texte" aria-label="Retour au texte pour [{rnum}]">↩</a>'
                        if first_back
                        else ""
                    )
                    out.append(
                        f'<li id="ref-{rnum}" class="ref-item" value="{rnum}">'
                        f'<span class="ref-num">[{rnum}]</span>'
                        f'<span class="ref-content">{rendered_runs}{back_html}</span>'
                        f"</li>"
                    )
                    i += 1
                    continue
                else:
                    close_ref_list()
                    p_html = self.render_para_inline(el, enable_cites=True)
                    out.append(f'<aside class="ref-note"><p class="body-p">{p_html}</p></aside>')
                    i += 1
                    continue

            # Bullet paragraphs
            if plain.startswith("•"):
                li_html = self.render_para_inline(el, enable_cites=True, strip_leading_bullet=True)
                bullet_buf.append(f'<li class="body-li">{li_html}</li>')
                i += 1
                continue

            # Regular body paragraph
            flush_bullets()
            p_html = self.render_para_inline(el, enable_cites=True)
            out.append(f'<p class="body-p">{p_html}</p>')
            i += 1

        flush_bullets()
        close_ref_list()
        if in_section:
            out.append("</section>")

        return "\n".join(out)

    def _render_reference_item(self, p_el: ET.Element, rnum: int) -> str:
        prefix = f"[{rnum}]"
        out: List[str] = []
        stripped_prefix = False
        for ch in p_el:
            if ch.tag == f"{W}r":
                if not stripped_prefix:
                    txt = get_word_text(ch)
                    if txt.strip() == prefix:
                        stripped_prefix = True
                        continue
                    if txt.startswith(prefix):
                        # Remove prefix from first text node copy
                        frag, _ = self.render_run(ch, enable_cites=False, is_reference=True)
                        frag = frag.replace(html.escape(prefix), "", 1)
                        stripped_prefix = True
                        out.append(frag)
                        continue
                frag, _ = self.render_run(ch, enable_cites=False, is_reference=True)
                # Drop standalone leading tab space right after [N]
                if stripped_prefix and not out and frag.strip() == "":
                    continue
                out.append(frag)
            elif ch.tag == f"{W}hyperlink":
                rid = ch.get(f"{R}id")
                inner = "".join(
                    self.render_run(sr, enable_cites=False, is_reference=True)[0]
                    for sr in ch.findall(f"{W}r")
                )
                if rid and rid in self.rels:
                    _, target = self.rels[rid]
                    out.append(
                        f'<a href="{html.escape(target, quote=True)}" class="ext-link ref-url" '
                        f'target="_blank" rel="noopener noreferrer">{inner}</a>'
                    )
                else:
                    out.append(inner)
        return "".join(out).lstrip()

    def _build_sidebar_toc(self) -> str:
        # Group Titre1 with nested Titre2/Titre3
        groups: List[Tuple[Dict[str, str], List[Dict[str, str]]]] = []
        for entry in self.toc_entries:
            if entry["level"] == "1":
                groups.append((entry, []))
            elif groups:
                groups[-1][1].append(entry)

        parts: List[str] = ['<ul class="toc-root">']
        for ch, subs in groups:
            num = ch["num"]
            label = f"{num}. {ch['title']}" if re.fullmatch(r"\d+", num) else (f"{num} — {ch['title']}" if num else ch["title"])
            if subs:
                sub_lis = []
                for s in subs:
                    s_cls = "toc-l2" if s["level"] == "2" else "toc-l3"
                    s_num = f'<span class="toc-num">{html.escape(s["num"])}</span> ' if s["num"] else ""
                    sub_lis.append(
                        f'<li class="{s_cls}"><a href="#{s["id"]}" class="toc-link" data-target="{s["id"]}">'
                        f'{s_num}{html.escape(s["title"])}</a></li>'
                    )
                parts.append(
                    f'<li class="toc-group">'
                    f'<div class="toc-ch-row">'
                    f'<a href="#{ch["id"]}" class="toc-link toc-link--ch" data-target="{ch["id"]}">{html.escape(label)}</a>'
                    f'<button type="button" class="toc-expand-btn" aria-expanded="false" aria-label="Déplier {html.escape(label, quote=True)}">&#x25BE;</button>'
                    f"</div>"
                    f'<ul class="toc-sub" hidden>{"".join(sub_lis)}</ul>'
                    f"</li>"
                )
            else:
                parts.append(
                    f'<li class="toc-group">'
                    f'<div class="toc-ch-row">'
                    f'<a href="#{ch["id"]}" class="toc-link toc-link--ch" data-target="{ch["id"]}">{html.escape(label)}</a>'
                    f"</div></li>"
                )
        parts.append("</ul>")
        return "".join(parts)

    def _assemble_html(self, hero_html: str, front_index_html: str, body_html: str, sidebar_toc_html: str) -> str:
        return f"""<!DOCTYPE html>
<html lang="fr" data-theme="ivory" data-font="md">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Interopérabilité et Automatisation Agentique (2027–2031) — Monographie complète | HORIZON AGENTIQUE</title>
  <meta name="description" content="Rapport de recherche complet (43 851 mots, 288 sources primaires vérifiées, 59 tableaux, 9 figures) sur l'interopérabilité et l'automatisation agentique dans les services financiers et l'assurance (2027–2031).">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='12' fill='%230D1B2A'/%3E%3Crect x='4' y='4' width='56' height='56' rx='9' fill='none' stroke='%23D4A24C' stroke-width='2.5'/%3E%3Ctext x='32' y='43' text-anchor='middle' font-family='Georgia,serif' font-weight='700' font-size='30' fill='%23FAF8F4'%3EHA%3C/text%3E%3C/svg%3E">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;500;600;700&family=Playfair+Display:ital,wght@0,600;0,700;0,800;1,600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <a class="skip-link" href="#report-article">Aller au contenu principal</a>

  <header class="pub-header" id="pub-header">
    <div class="pub-header-inner">
      <div class="pub-header-left">
        <button type="button" class="toc-toggle-btn" id="btn-toc-toggle" aria-controls="toc-sidebar" aria-expanded="false" aria-label="Afficher ou masquer la table des matières">
          <span class="toc-toggle-icon" aria-hidden="true">&#9776;</span>
          <span class="toc-toggle-label">Sommaire</span>
        </button>
        <a href="../index.html" class="pub-brand">
          <span class="pub-brand-main">HORIZON AGENTIQUE</span>
          <span class="pub-brand-sub">MONOGRAPHIE</span>
        </a>
      </div>

      <nav class="pub-nav" aria-label="Liens de la publication">
        <a href="../index.html" class="pub-nav-link">Portail</a>
        <a href="../magazine/magazine.html" class="pub-nav-link">Magazine HTML</a>
        <a href="../magazine/magazine.pdf" class="pub-nav-link">Magazine PDF</a>
        <a href="rapport.pdf" class="pub-nav-link pub-nav-link--accent">Rapport PDF</a>
        <a href="Interoperabilite_Automatisation_Agentique_Services_Financiers_2027_2031.docx" class="pub-nav-link">Word (.docx)</a>
      </nav>

      <div class="pub-controls" aria-label="Confort de lecture">
        <div class="font-control" role="group" aria-label="Taille du texte">
          <button type="button" class="ctrl-btn" data-font-size="sm" aria-pressed="false" title="Texte compact">A-</button>
          <button type="button" class="ctrl-btn is-active" data-font-size="md" aria-pressed="true" title="Taille standard">A</button>
          <button type="button" class="ctrl-btn" data-font-size="lg" aria-pressed="false" title="Texte agrandi">A+</button>
        </div>
        <button type="button" class="ctrl-btn ctrl-btn--theme" id="btn-theme" aria-pressed="false" title="Basculer entre fond papier ivoire et blanc clair">Ivoire</button>
      </div>
    </div>
    <div class="reading-progress-track" aria-hidden="true">
      <div class="reading-progress-bar" id="reading-progress"></div>
    </div>
  </header>

  <div class="toc-backdrop" id="toc-backdrop" hidden></div>

  <div class="pub-shell">
    <aside class="toc-sidebar" id="toc-sidebar" aria-label="Table des matières et recherche">
      <div class="toc-sidebar-head">
        <div class="toc-head-row">
          <span class="toc-head-title">Table des matières</span>
          <button type="button" class="toc-close-btn" id="btn-toc-close" aria-label="Fermer la table des matières">&#x2715;</button>
        </div>
        <div class="search-box" role="search">
          <label for="report-search" class="sr-only">Rechercher dans le rapport</label>
          <input type="search" id="report-search" class="search-input" placeholder="Rechercher dans le rapport…" autocomplete="off">
          <div class="search-controls" id="search-controls" hidden>
            <span class="search-count" id="search-count" aria-live="polite">0 / 0</span>
            <button type="button" class="search-nav-btn" id="btn-search-prev" title="Résultat précédent (Maj+Entrée)" aria-label="Résultat précédent">&#x25B2;</button>
            <button type="button" class="search-nav-btn" id="btn-search-next" title="Résultat suivant (Entrée)" aria-label="Résultat suivant">&#x25BC;</button>
            <button type="button" class="search-nav-btn" id="btn-search-clear" title="Effacer la recherche" aria-label="Effacer la recherche">&#x2715;</button>
          </div>
        </div>
        <div class="toc-quick-links">
          <a href="#front-index">Index &amp; Tableaux</a>
          <a href="#sec-references">288 Références</a>
          <a href="#sec-annexe-a">Annexes A–D</a>
        </div>
      </div>
      <nav class="toc-nav" id="toc-nav" aria-label="Chapitres et sections">
        {sidebar_toc_html}
      </nav>
    </aside>

    <main class="report-main">
      <article class="report-article" id="report-article">
        {hero_html}
        {front_index_html}
        <div class="report-body" id="report-body">
          {body_html}
        </div>
        <footer class="report-colophon">
          <div class="colophon-brand">HORIZON AGENTIQUE • MONOGRAPHIE COMPLÈTE</div>
          <p class="colophon-meta">État de l'art vérifié au 20 décembre 2026 • Prospective 2027–2031 • 288 sources primaires (dont 83 prépublications arXiv) • Ancrage Canada / Québec &amp; perspectives internationales.</p>
          <div class="colophon-links">
            <a href="../index.html">Portail de publication</a>
            <a href="../magazine/magazine.html">Magazine HTML</a>
            <a href="../magazine/magazine.pdf">Magazine PDF</a>
            <a href="rapport.pdf">Rapport PDF</a>
            <a href="Interoperabilite_Automatisation_Agentique_Services_Financiers_2027_2031.docx">Word révisé (.docx)</a>
          </div>
        </footer>
      </article>
    </main>
  </div>

  <button type="button" class="btn-top" id="btn-top" aria-label="Revenir en haut de la page" title="Haut de page" hidden>&#x2191; Haut</button>

  <dialog id="figure-lightbox" class="lightbox-dialog" closedby="any" aria-labelledby="lightbox-title">
    <div class="lightbox-shell">
      <header class="lightbox-header">
        <h1 id="lightbox-title" class="lightbox-title">Aperçu de la figure</h1>
        <div class="lightbox-tools">
          <button type="button" class="lb-btn" id="lb-prev" aria-label="Figure précédente" title="Figure précédente (←)">&#x2039; Préc.</button>
          <button type="button" class="lb-btn" id="lb-next" aria-label="Figure suivante" title="Figure suivante (→)">Suiv. &#x203A;</button>
          <button type="button" class="lb-btn" id="lb-zoom" aria-pressed="false" title="Basculer zoom 100 % / ajusté">Zoom 100 %</button>
          <form method="dialog" class="lb-close-form">
            <button type="submit" class="lb-btn lb-btn--close" autofocus aria-label="Fermer l'aperçu de la figure">&#x2715; Fermer</button>
          </form>
        </div>
      </header>
      <div class="lightbox-stage" id="lightbox-stage">
        <img id="lightbox-img" src="" alt="" class="lightbox-img">
      </div>
      <p id="lightbox-caption" class="lightbox-caption"></p>
    </div>
  </dialog>

  <script>
  (() => {{
    'use strict';

    // 1. Reading progress bar & Back-to-top
    const progressBar = document.getElementById('reading-progress');
    const btnTop = document.getElementById('btn-top');
    let rafPending = false;
    function updateScrollUI() {{
      rafPending = false;
      const scrollTop = window.scrollY || document.documentElement.scrollTop || 0;
      const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      const pct = Math.min(100, Math.max(0, (scrollTop / maxScroll) * 100));
      if (progressBar) progressBar.style.width = pct.toFixed(2) + '%';
      if (btnTop) btnTop.hidden = scrollTop < 420;
    }}
    window.addEventListener('scroll', () => {{
      if (!rafPending) {{
        rafPending = true;
        requestAnimationFrame(updateScrollUI);
      }}
    }}, {{ passive: true }});
    updateScrollUI();
    if (btnTop) {{
      btnTop.addEventListener('click', () => window.scrollTo({{ top: 0, behavior: 'smooth' }}));
    }}

    // 2. Reading comfort controls (font size & ivory/crisp-light theme)
    const root = document.documentElement;
    const fontBtns = [...document.querySelectorAll('[data-font-size]')];
    const themeBtn = document.getElementById('btn-theme');
    function safeGet(k) {{ try {{ return localStorage.getItem(k); }} catch (e) {{ return null; }} }}
    function safeSet(k, v) {{ try {{ localStorage.setItem(k, v); }} catch (e) {{}} }}

    function applyFontSize(sz) {{
      if (!['sm', 'md', 'lg'].includes(sz)) sz = 'md';
      root.setAttribute('data-font', sz);
      fontBtns.forEach(b => {{
        const active = b.dataset.fontSize === sz;
        b.classList.toggle('is-active', active);
        b.setAttribute('aria-pressed', active ? 'true' : 'false');
      }});
      safeSet('ha_report_font', sz);
    }}
    function applyTheme(th) {{
      if (!['ivory', 'light'].includes(th)) th = 'ivory';
      root.setAttribute('data-theme', th);
      if (themeBtn) {{
        const isLight = th === 'light';
        themeBtn.textContent = isLight ? 'Clair' : 'Ivoire';
        themeBtn.setAttribute('aria-pressed', isLight ? 'true' : 'false');
        themeBtn.classList.toggle('is-active', isLight);
      }}
      safeSet('ha_report_theme', th);
    }}
    fontBtns.forEach(b => b.addEventListener('click', () => applyFontSize(b.dataset.fontSize)));
    if (themeBtn) {{
      themeBtn.addEventListener('click', () => {{
        const next = root.getAttribute('data-theme') === 'light' ? 'ivory' : 'light';
        applyTheme(next);
      }});
    }}
    applyFontSize(safeGet('ha_report_font') || 'md');
    applyTheme(safeGet('ha_report_theme') || 'ivory');

    // 3. Collapsible sidebar TOC (mobile/tablet drawer + desktop section expanders)
    const tocSidebar = document.getElementById('toc-sidebar');
    const tocBackdrop = document.getElementById('toc-backdrop');
    const btnTocToggle = document.getElementById('btn-toc-toggle');
    const btnTocClose = document.getElementById('btn-toc-close');

    function setTocOpen(open) {{
      if (!tocSidebar) return;
      tocSidebar.classList.toggle('is-open', open);
      if (tocBackdrop) tocBackdrop.hidden = !open;
      if (btnTocToggle) btnTocToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    }}
    if (btnTocToggle) btnTocToggle.addEventListener('click', () => setTocOpen(!tocSidebar.classList.contains('is-open')));
    if (btnTocClose) btnTocClose.addEventListener('click', () => setTocOpen(false));
    if (tocBackdrop) tocBackdrop.addEventListener('click', () => setTocOpen(false));

    document.querySelectorAll('.toc-expand-btn').forEach(btn => {{
      btn.addEventListener('click', () => {{
        const group = btn.closest('.toc-group');
        const sub = group ? group.querySelector('.toc-sub') : null;
        if (!sub) return;
        const expanded = btn.getAttribute('aria-expanded') === 'true';
        btn.setAttribute('aria-expanded', expanded ? 'false' : 'true');
        sub.hidden = expanded;
      }});
    }});

    // Close mobile drawer when clicking a TOC link
    document.querySelectorAll('.toc-link, .toc-quick-links a').forEach(a => {{
      a.addEventListener('click', () => {{
        if (window.innerWidth < 1120) setTocOpen(false);
      }});
    }});

    // 4. Scrollspy for TOC
    const tocLinks = [...document.querySelectorAll('.toc-link')];
    const tocLinkById = new Map(tocLinks.map(a => [a.dataset.target, a]));
    const headings = [...document.querySelectorAll('#report-body [data-toc-id]')];
    let currentActiveId = '';

    function setActiveToc(id) {{
      if (!id || id === currentActiveId) return;
      currentActiveId = id;
      tocLinks.forEach(a => a.classList.remove('is-active'));
      const activeLink = tocLinkById.get(id);
      if (activeLink) {{
        activeLink.classList.add('is-active');
        // Auto-expand parent chapter group so active subsection is visible
        const group = activeLink.closest('.toc-group');
        if (group) {{
          const sub = group.querySelector('.toc-sub');
          const expBtn = group.querySelector('.toc-expand-btn');
          if (sub && sub.hidden) {{
            sub.hidden = false;
            if (expBtn) expBtn.setAttribute('aria-expanded', 'true');
          }}
        }}
        const navBox = document.getElementById('toc-nav');
        if (navBox && navBox.scrollHeight > navBox.clientHeight) {{
          const lr = activeLink.getBoundingClientRect();
          const nr = navBox.getBoundingClientRect();
          if (lr.top < nr.top + 24 || lr.bottom > nr.bottom - 24) {{
            activeLink.scrollIntoView({{ block: 'nearest' }});
          }}
        }}
      }}
    }}

    if ('IntersectionObserver' in window && headings.length) {{
      const visibleSet = new Set();
      const io = new IntersectionObserver(entries => {{
        for (const e of entries) {{
          const id = e.target.getAttribute('data-toc-id');
          if (e.isIntersecting) visibleSet.add(id);
          else visibleSet.delete(id);
        }}
        if (visibleSet.size > 0) {{
          for (const h of headings) {{
            const id = h.getAttribute('data-toc-id');
            if (visibleSet.has(id)) {{ setActiveToc(id); break; }}
          }}
        }} else {{
          // Fallback: last heading above viewport top
          let last = headings[0].getAttribute('data-toc-id');
          for (const h of headings) {{
            if (h.getBoundingClientRect().top <= 110) last = h.getAttribute('data-toc-id');
            else break;
          }}
          setActiveToc(last);
        }}
      }}, {{ rootMargin: '-72px 0px -65% 0px', threshold: 0 }});
      headings.forEach(h => io.observe(h));
    }}

    // 5. Citation jump + dynamic back-link & brief highlight
    const lastOriginByRef = new Map();
    function flashElement(el) {{
      if (!el) return;
      el.classList.remove('is-target-flash');
      void el.offsetWidth;
      el.classList.add('is-target-flash');
      setTimeout(() => el.classList.remove('is-target-flash'), 2200);
    }}
    document.addEventListener('click', (ev) => {{
      const cite = ev.target && ev.target.closest ? ev.target.closest('a.cite-link') : null;
      if (cite) {{
        const refNum = cite.dataset.ref;
        if (refNum && cite.id) {{
          lastOriginByRef.set(refNum, cite.id);
          const back = document.querySelector(`.ref-backlink[data-ref-back="${{refNum}}"]`);
          if (back) back.setAttribute('href', '#' + cite.id);
        }}
        const target = document.getElementById('ref-' + refNum);
        if (target) setTimeout(() => flashElement(target), 60);
        return;
      }}
      const back = ev.target && ev.target.closest ? ev.target.closest('a.ref-backlink') : null;
      if (back) {{
        const refNum = back.dataset.refBack;
        const originId = (refNum && lastOriginByRef.get(refNum)) || (back.getAttribute('href') || '').slice(1);
        const target = originId ? document.getElementById(originId) : null;
        if (target) {{
          ev.preventDefault();
          target.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
          flashElement(target.closest('p, li, td, figcaption') || target);
        }}
      }}
    }});

    // 6. Native <dialog> Lightbox for the 9 figures (Modern Web Guidance)
    const lightbox = document.getElementById('figure-lightbox');
    const lbImg = document.getElementById('lightbox-img');
    const lbTitle = document.getElementById('lightbox-title');
    const lbCaption = document.getElementById('lightbox-caption');
    const lbZoom = document.getElementById('lb-zoom');
    const lbStage = document.getElementById('lightbox-stage');
    const lbPrev = document.getElementById('lb-prev');
    const lbNext = document.getElementById('lb-next');
    const figBtns = [...document.querySelectorAll('.fig-zoom-btn')];
    let currentFigIdx = -1;

    function showLightboxAt(idx) {{
      if (!lightbox || idx < 0 || idx >= figBtns.length) return;
      currentFigIdx = idx;
      const btn = figBtns[idx];
      lbImg.src = btn.dataset.lightboxSrc || '';
      lbImg.alt = btn.dataset.lightboxCaption || '';
      lbTitle.textContent = btn.dataset.lightboxTitle || 'Figure';
      lbCaption.textContent = btn.dataset.lightboxCaption || '';
      if (lbStage) lbStage.classList.remove('is-zoomed');
      if (lbZoom) {{
        lbZoom.setAttribute('aria-pressed', 'false');
        lbZoom.textContent = 'Zoom 100 %';
      }}
      if (lbPrev) lbPrev.disabled = (idx === 0);
      if (lbNext) lbNext.disabled = (idx === figBtns.length - 1);
      if (!lightbox.open) lightbox.showModal();
    }}

    figBtns.forEach((btn, idx) => {{
      btn.addEventListener('click', () => showLightboxAt(idx));
    }});
    if (lbPrev) lbPrev.addEventListener('click', () => showLightboxAt(currentFigIdx - 1));
    if (lbNext) lbNext.addEventListener('click', () => showLightboxAt(currentFigIdx + 1));
    if (lbZoom && lbStage) {{
      lbZoom.addEventListener('click', () => {{
        const zoomed = lbStage.classList.toggle('is-zoomed');
        lbZoom.setAttribute('aria-pressed', zoomed ? 'true' : 'false');
        lbZoom.textContent = zoomed ? 'Ajuster' : 'Zoom 100 %';
      }});
    }}
    if (lightbox) {{
      lightbox.addEventListener('close', () => {{ lightbox.returnValue = ''; }});
      lightbox.addEventListener('keydown', (e) => {{
        if (e.key === 'ArrowLeft' && currentFigIdx > 0) {{ e.preventDefault(); showLightboxAt(currentFigIdx - 1); }}
        else if (e.key === 'ArrowRight' && currentFigIdx < figBtns.length - 1) {{ e.preventDefault(); showLightboxAt(currentFigIdx + 1); }}
      }});
      // Mandatory fallback for browsers without native <dialog closedby="any">
      if (!('closedBy' in HTMLDialogElement.prototype)) {{
        const outside = (e, d) => {{
          const r = d.getBoundingClientRect();
          return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
        }};
        let pressedOutside = false;
        lightbox.addEventListener('pointerdown', (e) => {{ pressedOutside = outside(e, lightbox); }});
        lightbox.addEventListener('pointerup', (e) => {{ if (pressedOutside && outside(e, lightbox)) lightbox.close(); }});
      }}
    }}

    // 7. Quick full-text search with highlight & navigation
    const searchInput = document.getElementById('report-search');
    const searchControls = document.getElementById('search-controls');
    const searchCount = document.getElementById('search-count');
    const btnSearchPrev = document.getElementById('btn-search-prev');
    const btnSearchNext = document.getElementById('btn-search-next');
    const btnSearchClear = document.getElementById('btn-search-clear');
    const reportBody = document.getElementById('report-article');
    let searchHits = [];
    let currentHitIdx = -1;
    let searchTimer = null;

    function clearSearchHighlights() {{
      const marks = reportBody ? [...reportBody.querySelectorAll('mark.search-hit')] : [];
      for (const m of marks) {{
        const parent = m.parentNode;
        if (!parent) continue;
        parent.replaceChild(document.createTextNode(m.textContent || ''), m);
        parent.normalize();
      }}
      searchHits = [];
      currentHitIdx = -1;
    }}

    function focusHit(idx) {{
      if (!searchHits.length) return;
      if (currentHitIdx >= 0 && searchHits[currentHitIdx]) {{
        searchHits[currentHitIdx].classList.remove('is-current');
      }}
      currentHitIdx = ((idx % searchHits.length) + searchHits.length) % searchHits.length;
      const el = searchHits[currentHitIdx];
      // If inside a closed <details>, open it
      const det = el.closest('details');
      if (det && !det.open) det.open = true;
      el.classList.add('is-current');
      el.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
      if (searchCount) searchCount.textContent = `${{currentHitIdx + 1}} / ${{searchHits.length}}`;
    }}

    function runSearch(query) {{
      clearSearchHighlights();
      const q = (query || '').trim();
      if (q.length < 2) {{
        if (searchControls) searchControls.hidden = true;
        return;
      }}
      const qLower = q.toLowerCase();
      const walker = document.createTreeWalker(reportBody, NodeFilter.SHOW_TEXT, {{
        acceptNode(node) {{
          if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
          const p = node.parentElement;
          if (!p) return NodeFilter.FILTER_REJECT;
          if (p.closest('script, style, .hero-actions, .fig-zoom-badge, .ref-backlink')) return NodeFilter.FILTER_REJECT;
          return node.nodeValue.toLowerCase().includes(qLower) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
        }}
      }});
      const nodes = [];
      while (walker.nextNode()) nodes.push(walker.currentNode);

      const MAX_HITS = 400;
      for (const node of nodes) {{
        if (searchHits.length >= MAX_HITS) break;
        const text = node.nodeValue;
        const lower = text.toLowerCase();
        const frag = document.createDocumentFragment();
        let lastPos = 0;
        let pos = lower.indexOf(qLower, lastPos);
        while (pos !== -1 && searchHits.length < MAX_HITS) {{
          if (pos > lastPos) frag.appendChild(document.createTextNode(text.slice(lastPos, pos)));
          const mark = document.createElement('mark');
          mark.className = 'search-hit';
          mark.textContent = text.slice(pos, pos + q.length);
          frag.appendChild(mark);
          searchHits.push(mark);
          lastPos = pos + q.length;
          pos = lower.indexOf(qLower, lastPos);
        }}
        if (lastPos < text.length) frag.appendChild(document.createTextNode(text.slice(lastPos)));
        node.parentNode.replaceChild(frag, node);
      }}

      if (searchControls) searchControls.hidden = false;
      if (searchHits.length > 0) {{
        focusHit(0);
      }} else {{
        if (searchCount) searchCount.textContent = '0 / 0';
      }}
    }}

    if (searchInput) {{
      searchInput.addEventListener('input', () => {{
        clearTimeout(searchTimer);
        searchTimer = setTimeout(() => runSearch(searchInput.value), 180);
      }});
      searchInput.addEventListener('keydown', (e) => {{
        if (e.key === 'Enter') {{
          e.preventDefault();
          if (!searchHits.length && searchInput.value.trim().length >= 2) runSearch(searchInput.value);
          else if (searchHits.length) focusHit(currentHitIdx + (e.shiftKey ? -1 : 1));
        }} else if (e.key === 'Escape') {{
          searchInput.value = '';
          clearSearchHighlights();
          if (searchControls) searchControls.hidden = true;
        }}
      }});
    }}
    if (btnSearchNext) btnSearchNext.addEventListener('click', () => focusHit(currentHitIdx + 1));
    if (btnSearchPrev) btnSearchPrev.addEventListener('click', () => focusHit(currentHitIdx - 1));
    if (btnSearchClear) btnSearchClear.addEventListener('click', () => {{
      if (searchInput) searchInput.value = '';
      clearSearchHighlights();
      if (searchControls) searchControls.hidden = true;
      if (searchInput) searchInput.focus();
    }});
  }})();
  </script>
</body>
</html>
"""


def BUILD_CSS() -> str:
    return """/* ==========================================================================
   HORIZON AGENTIQUE — Feuille de style de la Monographie complète (HTML)
   Direction artistique jumelle du magazine HORIZON AGENTIQUE
   ========================================================================== */

:root {
  --ink-navy: #0D1B2A;
  --ink-navy-soft: #182C42;
  --paper-ivory: #FAF8F4;
  --paper-card: #FFFFFF;
  --sand-warm: #F1ECE2;
  --sand-tint: #F6F2EA;
  --copper-vermilion: #C84B31;
  --copper-tint: #FBF0EC;
  --copper-dark: #9E341F;
  --gold-champagne: #D4A24C;
  --teal-slate: #1D6F78;
  --teal-tint: #E8F3F4;
  --teal-dark: #134E55;
  --text-anthracite: #1F242D;
  --muted-slate: #5A6472;
  --rule-hairline: #DDD5C7;

  --surface-page: var(--paper-ivory);
  --surface-sidebar: #F4EFE6;
  --surface-elevated: #FFFFFF;

  --font-serif: 'Playfair Display', Georgia, 'Times New Roman', serif;
  --font-sans: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
  --font-mono: 'JetBrains Mono', Consolas, 'Courier New', monospace;

  --header-h: 58px;
  --sidebar-w: 304px;
  --reader-scale: 1;
}

html[data-theme="light"] {
  --surface-page: #FFFFFF;
  --surface-sidebar: #F7F8FA;
  --surface-elevated: #FFFFFF;
  --sand-tint: #F8F9FB;
}

html[data-font="sm"] { --reader-scale: 0.93; }
html[data-font="md"] { --reader-scale: 1; }
html[data-font="lg"] { --reader-scale: 1.12; }

*, *::before, *::after {
  box-sizing: border-box;
}

html {
  scroll-behavior: smooth;
  font-size: 16px;
}

body {
  margin: 0;
  background: var(--surface-page);
  color: var(--text-anthracite);
  font-family: var(--font-sans);
  line-height: 1.65;
  overflow-x: clip;
  -webkit-font-smoothing: antialiased;
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

.skip-link {
  position: fixed;
  top: -100px;
  left: 1rem;
  z-index: 2000;
  background: var(--ink-navy);
  color: var(--paper-ivory);
  padding: 0.6rem 1rem;
  border-radius: 6px;
  font-weight: 600;
  text-decoration: none;
}
.skip-link:focus {
  top: 0.75rem;
}

/* ---------- Fixed Publication Header ---------- */
.pub-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  background: var(--ink-navy);
  color: var(--paper-ivory);
  border-bottom: 1px solid rgba(212, 162, 76, 0.35);
  box-shadow: 0 2px 12px rgba(13, 27, 42, 0.22);
}

.pub-header-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  min-block-size: var(--header-h);
  padding: 0.45rem 1.1rem;
  max-inline-size: 1600px;
  margin-inline: auto;
}

.pub-header-left {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  min-inline-size: 0;
}

.pub-brand {
  display: inline-flex;
  align-items: baseline;
  gap: 0.5rem;
  text-decoration: none;
  color: var(--paper-ivory);
  white-space: nowrap;
}

.pub-brand-main {
  font-family: var(--font-serif);
  font-weight: 800;
  font-size: 1.05rem;
  letter-spacing: 0.06em;
}

.pub-brand-sub {
  font-family: var(--font-mono);
  font-size: 0.68rem;
  font-weight: 600;
  letter-spacing: 0.12em;
  color: var(--gold-champagne);
  border-left: 1px solid rgba(250, 248, 244, 0.28);
  padding-left: 0.5rem;
}

.toc-toggle-btn {
  display: none;
  align-items: center;
  gap: 0.35rem;
  background: rgba(250, 248, 244, 0.1);
  color: var(--paper-ivory);
  border: 1px solid rgba(250, 248, 244, 0.25);
  border-radius: 6px;
  padding: 0.35rem 0.65rem;
  font-family: var(--font-sans);
  font-size: 0.82rem;
  font-weight: 600;
  cursor: pointer;
}
.toc-toggle-btn:hover {
  background: rgba(250, 248, 244, 0.2);
}

.pub-nav {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.35rem;
}

.pub-nav-link {
  color: rgba(250, 248, 244, 0.88);
  text-decoration: none;
  font-size: 0.78rem;
  font-weight: 500;
  padding: 0.32rem 0.62rem;
  border-radius: 5px;
  border: 1px solid transparent;
  transition: background 0.15s, color 0.15s, border-color 0.15s;
  white-space: nowrap;
}
.pub-nav-link:hover, .pub-nav-link:focus-visible {
  background: rgba(250, 248, 244, 0.12);
  color: #FFFFFF;
}
.pub-nav-link--accent {
  background: var(--copper-vermilion);
  color: #FFFFFF;
  font-weight: 600;
}
.pub-nav-link--accent:hover, .pub-nav-link--accent:focus-visible {
  background: #B03D25;
  color: #FFFFFF;
}

.pub-controls {
  display: flex;
  align-items: center;
  gap: 0.45rem;
}

.font-control {
  display: inline-flex;
  border: 1px solid rgba(250, 248, 244, 0.25);
  border-radius: 6px;
  overflow: hidden;
}

.ctrl-btn {
  background: transparent;
  color: rgba(250, 248, 244, 0.85);
  border: none;
  padding: 0.28rem 0.5rem;
  font-family: var(--font-sans);
  font-size: 0.76rem;
  font-weight: 600;
  cursor: pointer;
}
.ctrl-btn:hover {
  background: rgba(250, 248, 244, 0.14);
  color: #FFFFFF;
}
.ctrl-btn.is-active {
  background: var(--gold-champagne);
  color: var(--ink-navy);
}
.ctrl-btn--theme {
  border: 1px solid rgba(250, 248, 244, 0.25);
  border-radius: 6px;
  padding: 0.28rem 0.6rem;
}

.reading-progress-track {
  height: 3px;
  background: rgba(250, 248, 244, 0.12);
  width: 100%;
}
.reading-progress-bar {
  height: 100%;
  width: 0%;
  background: linear-gradient(90deg, var(--copper-vermilion), var(--gold-champagne));
  transition: width 0.08s linear;
}

/* ---------- Shell Layout (Fixed Sidebar + Main Reading Column) ---------- */
.pub-shell {
  padding-top: calc(var(--header-h) + 3px);
  display: flex;
  min-block-size: 100vh;
}

.toc-sidebar {
  position: fixed;
  top: calc(var(--header-h) + 3px);
  left: 0;
  bottom: 0;
  width: var(--sidebar-w);
  background: var(--surface-sidebar);
  border-right: 1px solid var(--rule-hairline);
  display: flex;
  flex-direction: column;
  z-index: 900;
}

.toc-sidebar-head {
  padding: 0.9rem 0.95rem 0.75rem;
  border-bottom: 1px solid var(--rule-hairline);
  background: var(--surface-sidebar);
}

.toc-head-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0.6rem;
}

.toc-head-title {
  font-family: var(--font-sans);
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--copper-vermilion);
}

.toc-close-btn {
  display: none;
  background: transparent;
  border: 1px solid var(--rule-hairline);
  border-radius: 4px;
  color: var(--ink-navy);
  padding: 0.18rem 0.45rem;
  font-size: 0.85rem;
  cursor: pointer;
}

.search-box {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}

.search-input {
  width: 100%;
  padding: 0.48rem 0.7rem;
  border: 1px solid #C8BEB0;
  border-radius: 6px;
  background: var(--surface-elevated);
  color: var(--text-anthracite);
  font-family: var(--font-sans);
  font-size: 0.84rem;
}
.search-input:focus {
  outline: 2px solid var(--teal-slate);
  outline-offset: 1px;
  border-color: var(--teal-slate);
}

.search-controls {
  display: flex;
  align-items: center;
  gap: 0.3rem;
  font-size: 0.76rem;
}
.search-controls[hidden] {
  display: none;
}

.search-count {
  font-family: var(--font-mono);
  font-size: 0.74rem;
  color: var(--ink-navy);
  font-weight: 600;
  margin-right: auto;
}

.search-nav-btn {
  background: var(--surface-elevated);
  border: 1px solid var(--rule-hairline);
  border-radius: 4px;
  color: var(--ink-navy);
  padding: 0.16rem 0.44rem;
  font-size: 0.72rem;
  cursor: pointer;
}
.search-nav-btn:hover {
  background: var(--sand-warm);
}

.toc-quick-links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
  margin-top: 0.65rem;
}
.toc-quick-links a {
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--teal-dark);
  background: var(--teal-tint);
  border: 1px solid rgba(29, 111, 120, 0.28);
  padding: 0.18rem 0.48rem;
  border-radius: 999px;
  text-decoration: none;
}
.toc-quick-links a:hover {
  background: var(--teal-slate);
  color: #FFFFFF;
}

.toc-nav {
  flex: 1;
  overflow-y: auto;
  padding: 0.6rem 0.65rem 1.5rem;
}

.toc-root, .toc-sub {
  list-style: none;
  margin: 0;
  padding: 0;
}

.toc-group {
  margin-bottom: 0.25rem;
}

.toc-ch-row {
  display: flex;
  align-items: flex-start;
  gap: 0.2rem;
}

.toc-link {
  display: block;
  flex: 1;
  text-decoration: none;
  color: var(--text-anthracite);
  font-size: 0.8rem;
  line-height: 1.35;
  padding: 0.32rem 0.45rem;
  border-radius: 5px;
  border-left: 2.5px solid transparent;
  text-align: left;
  hyphens: none;
}
.toc-link--ch {
  font-weight: 600;
  color: var(--ink-navy);
}
.toc-link:hover {
  background: rgba(13, 27, 42, 0.06);
}
.toc-link.is-active {
  background: rgba(29, 111, 120, 0.12);
  border-left-color: var(--copper-vermilion);
  color: var(--ink-navy);
  font-weight: 700;
}

.toc-expand-btn {
  background: transparent;
  border: none;
  color: var(--muted-slate);
  padding: 0.28rem 0.35rem;
  font-size: 0.78rem;
  cursor: pointer;
  border-radius: 4px;
  transition: transform 0.15s;
}
.toc-expand-btn[aria-expanded="true"] {
  transform: rotate(180deg);
  color: var(--ink-navy);
}

.toc-sub {
  padding-left: 0.75rem;
  margin-top: 0.15rem;
  border-left: 1px solid var(--rule-hairline);
  margin-left: 0.55rem;
}
.toc-l2 .toc-link {
  font-size: 0.76rem;
  color: #364152;
}
.toc-l3 .toc-link {
  font-size: 0.73rem;
  padding-left: 0.9rem;
  color: var(--muted-slate);
}
.toc-num {
  font-family: var(--font-mono);
  font-size: 0.71rem;
  color: var(--teal-slate);
  font-weight: 600;
}

.toc-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(13, 27, 42, 0.55);
  z-index: 880;
}
.toc-backdrop[hidden] {
  display: none;
}

/* ---------- Main Article Column ---------- */
.report-main {
  flex: 1;
  margin-left: var(--sidebar-w);
  min-inline-size: 0;
  padding: 2rem clamp(1.25rem, 3.2vw, 3.25rem) 4.5rem;
}

.report-article {
  max-inline-size: 920px;
  margin-inline: auto;
  font-size: calc(1rem * var(--reader-scale));
}

/* Scroll margin for all anchored elements */
[id] {
  scroll-margin-top: calc(var(--header-h) + 22px);
}

/* ---------- Editorial Hero & Abstract ---------- */
.report-hero {
  margin-bottom: 2.5rem;
}

.hero-top-band {
  background: linear-gradient(155deg, #0D1B2A 0%, #14283E 70%, #1B374C 100%);
  color: var(--paper-ivory);
  border-radius: 12px;
  padding: clamp(1.6rem, 3vw, 2.75rem);
  border-top: 4px solid var(--gold-champagne);
  box-shadow: 0 12px 32px rgba(13, 27, 42, 0.14);
  margin-bottom: 1.75rem;
}

.hero-kicker {
  font-family: var(--font-mono);
  font-size: 0.74rem;
  font-weight: 600;
  letter-spacing: 0.11em;
  text-transform: uppercase;
  color: var(--gold-champagne);
  margin-bottom: 0.95rem;
  text-align: left;
}

.hero-title-table {
  width: 100%;
  border-collapse: collapse;
  margin: 0 0 1rem;
}
.hero-title-table td {
  padding: 0;
  border: none;
  text-align: left;
  hyphens: none;
}

.report-title {
  font-family: var(--font-serif);
  font-size: clamp(1.65rem, 1.15rem + 1.8vw, 2.5rem);
  font-weight: 800;
  line-height: 1.16;
  color: #FAF8F4;
  margin: 0;
  text-align: left;
  text-wrap: balance;
  hyphens: none;
}

.report-subtitle {
  font-size: 1.05rem;
  line-height: 1.48;
  color: rgba(250, 248, 244, 0.9);
  margin: 0 0 1.25rem;
  padding-bottom: 1.1rem;
  border-bottom: 1px solid rgba(250, 248, 244, 0.18);
  text-align: left;
  hyphens: none;
}

.hero-meta-grid {
  display: grid;
  gap: 0.4rem;
  font-size: 0.85rem;
  color: rgba(250, 248, 244, 0.82);
  margin-bottom: 1.1rem;
}
.hero-meta-grid p {
  margin: 0;
  text-align: left;
  hyphens: none;
}
.hero-authors {
  font-weight: 600;
  color: #FFFFFF;
}
.hero-categories {
  font-family: var(--font-mono);
  font-size: 0.76rem;
  color: rgba(212, 162, 76, 0.92);
}

.hero-epistemic-bar {
  display: inline-flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.55rem;
  background: rgba(250, 248, 244, 0.08);
  border: 1px solid rgba(250, 248, 244, 0.18);
  border-radius: 999px;
  padding: 0.35rem 0.9rem;
  font-family: var(--font-mono);
  font-size: 0.76rem;
  color: var(--paper-ivory);
  margin-bottom: 1.35rem;
}
.ep-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
}
.ep-dot--teal { background: #3BB3BF; }
.ep-dot--copper { background: var(--copper-vermilion); }

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.6rem;
}
.hero-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  text-decoration: none;
  font-size: 0.84rem;
  font-weight: 600;
  padding: 0.56rem 1rem;
  border-radius: 7px;
  transition: transform 0.12s, background 0.15s;
}
.hero-btn:hover { transform: translateY(-1px); }
.hero-btn--gold {
  background: var(--gold-champagne);
  color: var(--ink-navy);
}
.hero-btn--gold:hover { background: #E1B35E; }
.hero-btn--copper {
  background: var(--copper-vermilion);
  color: #FFFFFF;
}
.hero-btn--copper:hover { background: #B03D25; }
.hero-btn--ghost {
  background: rgba(250, 248, 244, 0.1);
  color: var(--paper-ivory);
  border: 1px solid rgba(250, 248, 244, 0.28);
}
.hero-btn--ghost:hover { background: rgba(250, 248, 244, 0.2); }

.abstract-card {
  background: var(--surface-elevated);
  border: 1px solid var(--rule-hairline);
  border-top: 3px solid var(--teal-slate);
  border-radius: 10px;
  padding: 1.5rem 1.75rem;
  margin-bottom: 1.5rem;
  box-shadow: 0 3px 12px rgba(13, 27, 42, 0.04);
}
.abstract-kicker {
  display: block;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.13em;
  color: var(--teal-slate);
  margin-bottom: 0.2rem;
}
.abstract-title {
  font-family: var(--font-serif);
  font-size: 1.35rem;
  color: var(--ink-navy);
  margin: 0 0 0.85rem;
  text-align: left;
  hyphens: none;
}
.abstract-keywords {
  margin: 1rem 0 0;
  padding-top: 0.85rem;
  border-top: 1px solid var(--rule-hairline);
  font-size: 0.85rem;
  color: var(--muted-slate);
  text-align: left;
  hyphens: none;
}

/* ---------- Front Index Panels ---------- */
.front-index {
  display: grid;
  gap: 0.9rem;
  margin-bottom: 2.75rem;
}
.index-panel {
  background: var(--surface-elevated);
  border: 1px solid var(--rule-hairline);
  border-radius: 9px;
  overflow: hidden;
}
.index-summary {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  padding: 0.85rem 1.15rem;
  background: var(--sand-warm);
  cursor: pointer;
  list-style: none;
  font-weight: 600;
  color: var(--ink-navy);
}
.index-summary::-webkit-details-marker { display: none; }
.index-summary::after {
  content: "▾";
  margin-left: 0.4rem;
  color: var(--muted-slate);
  transition: transform 0.15s;
}
.index-panel[open] > .index-summary::after {
  transform: rotate(180deg);
}
.index-kicker {
  font-family: var(--font-mono);
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  color: var(--copper-vermilion);
}
.index-heading {
  font-family: var(--font-serif);
  font-size: 1.05rem;
  color: var(--ink-navy);
}
.index-count {
  margin-left: auto;
  font-family: var(--font-mono);
  font-size: 0.74rem;
  color: var(--muted-slate);
}
.index-body {
  padding: 0.9rem 1.25rem 1.1rem;
  max-block-size: 360px;
  overflow-y: auto;
}
.idx-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.3rem;
}
.idx-item a {
  display: block;
  text-decoration: none;
  color: var(--text-anthracite);
  font-size: 0.84rem;
  line-height: 1.4;
  padding: 0.2rem 0.35rem;
  border-radius: 4px;
  text-align: left;
  hyphens: none;
}
.idx-item a:hover {
  background: var(--sand-tint);
  color: var(--ink-navy);
}
.idx-lvl-1 a { font-weight: 600; color: var(--ink-navy); }
.idx-lvl-2 { padding-left: 1.15rem; }
.idx-lvl-3 { padding-left: 2.25rem; }
.idx-lvl-3 a { font-size: 0.8rem; color: var(--muted-slate); }
.idx-num {
  font-family: var(--font-mono);
  font-weight: 600;
  color: var(--teal-slate);
  font-size: 0.8em;
}

/* ---------- Chapters, Headings & Justified Body Prose ---------- */
.report-chapter {
  margin-bottom: 3.5rem;
  padding-top: 0.5rem;
}

.chapter-header {
  border-top: 3px solid var(--ink-navy);
  padding-top: 1.15rem;
  margin-bottom: 1.45rem;
}

.chapter-kicker {
  display: inline-block;
  font-family: var(--font-mono);
  font-size: 0.74rem;
  font-weight: 700;
  letter-spacing: 0.13em;
  color: var(--copper-vermilion);
  margin-bottom: 0.35rem;
}

.chapter-title {
  font-family: var(--font-serif);
  font-size: clamp(1.5rem, 1.15rem + 1.1vw, 2.05rem);
  font-weight: 700;
  line-height: 1.2;
  color: var(--ink-navy);
  margin: 0;
  display: flex;
  align-items: baseline;
  gap: 0.65rem;
  text-align: left;
  text-wrap: balance;
  hyphens: none;
}

.chapter-title .sec-num {
  font-family: var(--font-mono);
  font-size: 0.78em;
  font-weight: 700;
  color: var(--copper-vermilion);
  flex-shrink: 0;
}

.section-title {
  font-family: var(--font-serif);
  font-size: clamp(1.22rem, 1.05rem + 0.55vw, 1.48rem);
  font-weight: 700;
  line-height: 1.26;
  color: var(--ink-navy);
  margin: 2.25rem 0 0.85rem;
  padding-bottom: 0.35rem;
  border-bottom: 1px solid var(--rule-hairline);
  display: flex;
  align-items: baseline;
  gap: 0.55rem;
  text-align: left;
  text-wrap: balance;
  hyphens: none;
}

.section-title .sec-num {
  font-family: var(--font-mono);
  font-size: 0.82em;
  color: var(--teal-slate);
  flex-shrink: 0;
}

.subsection-title {
  font-family: var(--font-sans);
  font-size: 1.06rem;
  font-weight: 700;
  line-height: 1.34;
  color: var(--ink-navy);
  margin: 1.65rem 0 0.65rem;
  display: flex;
  align-items: baseline;
  gap: 0.5rem;
  text-align: left;
  text-wrap: balance;
  hyphens: none;
}

.subsection-title .sec-num {
  font-family: var(--font-mono);
  font-size: 0.86em;
  color: var(--copper-vermilion);
  flex-shrink: 0;
}

/* Justified body prose with native French hyphenation */
.body-p,
.body-li {
  text-align: justify;
  text-justify: inter-word;
  hyphens: auto;
  -webkit-hyphens: auto;
  hyphenate-limit-chars: 6 3 2;
  text-wrap: pretty;
  overflow-wrap: break-word;
}

.body-p {
  margin: 0 0 1.05rem;
}

.report-list {
  margin: 0.45rem 0 1.25rem;
  padding-left: 1.4rem;
}

.body-li {
  margin-bottom: 0.55rem;
  padding-left: 0.2rem;
}
.body-li::marker {
  color: var(--copper-vermilion);
}

/* Inline typography & epistemic pills */
.inline-code {
  font-family: var(--font-mono);
  font-size: 0.86em;
  background: var(--sand-tint);
  border: 1px solid rgba(221, 213, 199, 0.85);
  border-radius: 4px;
  padding: 0.05em 0.34em;
  color: var(--ink-navy);
  hyphens: none;
}

.ep-badge {
  display: inline-block;
  font-family: var(--font-sans);
  font-size: 0.78em;
  font-weight: 600;
  line-height: 1.3;
  padding: 0.08em 0.46em;
  border-radius: 4px;
  vertical-align: baseline;
  hyphens: none;
}
.ep-badge--verified {
  background: var(--teal-tint);
  color: var(--teal-dark);
  border: 1px solid rgba(29, 111, 120, 0.35);
}
.ep-badge--prospective {
  background: var(--copper-tint);
  color: var(--copper-dark);
  border: 1px solid rgba(200, 75, 49, 0.35);
}

.ref-tier-badge {
  display: inline-block;
  font-family: var(--font-mono);
  font-size: 0.78em;
  font-weight: 600;
  background: var(--sand-warm);
  color: var(--ink-navy);
  border-radius: 4px;
  padding: 0.05em 0.4em;
  margin-inline: 0.15rem;
}

.cite-link {
  color: var(--teal-dark);
  font-family: var(--font-mono);
  font-size: 0.88em;
  font-weight: 600;
  text-decoration: none;
  border-bottom: 1px dotted rgba(29, 111, 120, 0.55);
  padding: 0 0.06em;
}
.cite-link:hover, .cite-link:focus-visible {
  color: var(--copper-vermilion);
  border-bottom-color: var(--copper-vermilion);
  background: rgba(200, 75, 49, 0.08);
  border-radius: 3px;
}

.ext-link {
  color: var(--teal-dark);
  text-decoration: underline;
  text-underline-offset: 2px;
  text-decoration-color: rgba(29, 111, 120, 0.45);
  overflow-wrap: anywhere;
}
.ext-link:hover {
  color: var(--copper-vermilion);
  text-decoration-color: var(--copper-vermilion);
}

/* ---------- Callout Boxes (17 encadrés) ---------- */
.callout {
  margin: 1.55rem 0;
  border-radius: 8px;
  border: 1px solid var(--rule-hairline);
  border-left-width: 4px;
  padding: 1.1rem 1.35rem;
}
.callout--navy {
  background: var(--sand-warm);
  border-left-color: var(--ink-navy);
}
.callout--teal {
  background: #EDF5F5;
  border-left-color: var(--teal-slate);
}
.callout--copper {
  background: var(--copper-tint);
  border-left-color: var(--copper-vermilion);
}

.callout-table {
  width: 100%;
  border-collapse: collapse;
}
.callout-table td {
  padding: 0;
  border: none;
  text-align: left;
  hyphens: none;
}

.callout-head {
  margin-bottom: 0.55rem;
}
.callout-tag {
  display: inline-block;
  font-family: var(--font-mono);
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  color: var(--muted-slate);
  margin-bottom: 0.2rem;
}
.callout--copper .callout-tag { color: var(--copper-dark); }
.callout--teal .callout-tag { color: var(--teal-dark); }

.callout-title {
  font-family: var(--font-serif);
  font-size: 1.06rem;
  font-weight: 700;
  color: var(--ink-navy);
  margin: 0;
  text-align: left;
  hyphens: none;
}

.callout-p {
  margin: 0.45rem 0 0;
  font-size: 0.93rem;
  line-height: 1.58;
  text-align: left;
  hyphens: none;
}

.callout-list {
  margin: 0.55rem 0 0;
  padding-left: 1.25rem;
  font-size: 0.92rem;
  line-height: 1.55;
}
.callout-list li {
  margin-bottom: 0.4rem;
  text-align: left;
  hyphens: none;
}

/* ---------- Display Equations (8 équations) ---------- */
.equation-block {
  margin: 1.4rem 0;
  background: var(--sand-tint);
  border: 1px solid var(--rule-hairline);
  border-left: 3px solid var(--teal-slate);
  border-radius: 7px;
  padding: 0.9rem 1.2rem;
  overflow-x: auto;
}
.equation-table {
  width: 100%;
  border-collapse: collapse;
}
.equation-table td {
  border: none;
  padding: 0.15rem 0.35rem;
  hyphens: none;
}
.eq-formula {
  text-align: center;
  font-family: 'Cambria Math', 'STIX Two Math', Georgia, serif;
  font-size: 1.08rem;
  color: var(--ink-navy);
  line-height: 1.5;
}
.eq-num {
  text-align: right;
  font-family: var(--font-mono);
  font-size: 0.86rem;
  font-weight: 600;
  color: var(--muted-slate);
  white-space: nowrap;
  width: 4.5rem;
}

/* ---------- Responsive Data Tables (33 tableaux de données) ---------- */
.table-figure {
  margin: 1.85rem 0 2.15rem;
}
.table-caption, .standalone-caption {
  font-size: 0.88rem;
  line-height: 1.45;
  color: var(--ink-navy);
  font-weight: 600;
  margin: 0 0 0.55rem;
  text-align: left;
  hyphens: none;
}
.table-wrapper {
  overflow-x: auto;
  max-inline-size: 100%;
  border: 1px solid var(--rule-hairline);
  border-radius: 8px;
  background: var(--surface-elevated);
  box-shadow: 0 2px 10px rgba(13, 27, 42, 0.04);
}
.table-wrapper:focus-visible {
  outline: 2px solid var(--teal-slate);
  outline-offset: 2px;
}
.table-wrapper--tall {
  max-block-size: min(620px, 78vh);
  overflow-y: auto;
}

.data-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  font-size: 0.85rem;
  line-height: 1.45;
}
.data-table--dense {
  font-size: 0.8rem;
}
.data-table thead {
  position: sticky;
  inset-block-start: 0;
  z-index: 2;
}
.data-table th {
  background: var(--ink-navy);
  color: var(--paper-ivory);
  font-weight: 600;
  text-align: left;
  text-wrap: balance;
  hyphens: none;
  padding: 0.65rem 0.78rem;
  border-bottom: 2px solid var(--gold-champagne);
  border-right: 1px solid rgba(250, 248, 244, 0.14);
  vertical-align: bottom;
}
.data-table th:last-child {
  border-right: none;
}
.data-table th .cite-link {
  color: var(--gold-champagne);
  border-bottom-color: rgba(212, 162, 76, 0.55);
}
.data-table th .cite-link:hover,
.data-table th .cite-link:focus-visible {
  color: #FFFFFF;
  border-bottom-color: #FFFFFF;
  background: rgba(212, 162, 76, 0.22);
}
.data-table th .ext-link {
  color: #9FE0E6;
}
.data-table th .inline-code {
  background: rgba(250, 248, 244, 0.14);
  color: #FAF8F4;
  border-color: rgba(250, 248, 244, 0.28);
}
.data-table th .ep-badge--verified {
  background: rgba(59, 179, 191, 0.22);
  color: #D9F1F3;
  border-color: rgba(59, 179, 191, 0.5);
}
.data-table th .ep-badge--prospective {
  background: rgba(200, 75, 49, 0.28);
  color: #FCE2DA;
  border-color: rgba(200, 75, 49, 0.55);
}
.data-table td {
  padding: 0.58rem 0.78rem;
  border-bottom: 1px solid var(--rule-hairline);
  border-right: 1px solid rgba(221, 213, 199, 0.6);
  vertical-align: top;
  text-align: left;
  hyphens: none;
  overflow-wrap: break-word;
  color: var(--text-anthracite);
}
.data-table td:last-child {
  border-right: none;
}
.data-table tbody tr:nth-child(even) td {
  background: var(--sand-tint);
}
.data-table tbody tr:hover td {
  background: rgba(29, 111, 120, 0.06);
}
.data-table td.col-first {
  font-weight: 600;
  color: var(--ink-navy);
}
.cell-line {
  display: block;
}
.cell-line + .cell-line {
  margin-top: 0.3rem;
}

/* ---------- Figures & Lightbox Trigger (9 figures) ---------- */
.report-figure {
  margin: 2rem 0 2.25rem;
  background: var(--surface-elevated);
  border: 1px solid var(--rule-hairline);
  border-radius: 10px;
  padding: 0.9rem;
  box-shadow: 0 3px 14px rgba(13, 27, 42, 0.05);
}

.fig-zoom-btn {
  display: block;
  position: relative;
  width: 100%;
  padding: 0;
  border: 1px solid rgba(221, 213, 199, 0.75);
  border-radius: 6px;
  background: #FFFFFF;
  overflow: hidden;
  cursor: zoom-in;
}
.fig-zoom-btn:focus-visible {
  outline: 3px solid var(--teal-slate);
  outline-offset: 2px;
}

.report-fig-img {
  display: block;
  width: 100%;
  height: auto;
  transition: transform 0.2s ease;
}
.fig-zoom-btn:hover .report-fig-img {
  transform: scale(1.01);
}

.fig-zoom-badge {
  position: absolute;
  right: 0.65rem;
  bottom: 0.65rem;
  background: rgba(13, 27, 42, 0.86);
  color: var(--paper-ivory);
  font-family: var(--font-sans);
  font-size: 0.74rem;
  font-weight: 600;
  padding: 0.28rem 0.62rem;
  border-radius: 999px;
  border: 1px solid rgba(212, 162, 76, 0.5);
  pointer-events: none;
}

.fig-caption {
  margin-top: 0.8rem;
  font-size: 0.85rem;
  line-height: 1.5;
  color: var(--muted-slate);
  text-align: left;
  hyphens: none;
}

/* ---------- Native <dialog> Lightbox (Modern Web Guidance) ---------- */
dialog.lightbox-dialog {
  border: none;
  border-radius: 12px;
  padding: 0;
  background: var(--ink-navy);
  color: var(--paper-ivory);
  max-inline-size: min(94vw, 1380px);
  max-block-size: 92vh;
  width: min(94vw, 1380px);
  box-shadow: 0 24px 64px rgba(0, 0, 0, 0.55);
  overflow: hidden;
}
dialog.lightbox-dialog[open] {
  display: flex;
  flex-direction: column;
}
dialog:modal {
  overscroll-behavior: contain;
}
dialog::backdrop {
  overflow: hidden;
  overscroll-behavior: contain;
  background: rgba(13, 27, 42, 0.82);
  backdrop-filter: blur(4px);
}

.lightbox-shell {
  display: flex;
  flex-direction: column;
  max-block-size: 92vh;
}
.lightbox-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.6rem;
  padding: 0.75rem 1.1rem;
  border-bottom: 1px solid rgba(250, 248, 244, 0.16);
}
.lightbox-title {
  font-family: var(--font-serif);
  font-size: 1.05rem;
  margin: 0;
  color: var(--gold-champagne);
  text-align: left;
  hyphens: none;
}
.lightbox-tools {
  display: flex;
  align-items: center;
  gap: 0.4rem;
}
.lb-close-form {
  margin: 0;
}
.lb-btn {
  background: rgba(250, 248, 244, 0.12);
  color: var(--paper-ivory);
  border: 1px solid rgba(250, 248, 244, 0.25);
  border-radius: 6px;
  padding: 0.34rem 0.68rem;
  font-family: var(--font-sans);
  font-size: 0.78rem;
  font-weight: 600;
  cursor: pointer;
}
.lb-btn:hover:not(:disabled) {
  background: rgba(250, 248, 244, 0.24);
}
.lb-btn:disabled {
  opacity: 0.38;
  cursor: not-allowed;
}
.lb-btn--close {
  background: var(--copper-vermilion);
  border-color: var(--copper-vermilion);
  color: #FFFFFF;
}
.lb-btn--close:hover {
  background: #B03D25;
}

.lightbox-stage {
  flex: 1;
  overflow: auto;
  background: #FFFFFF;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
  min-block-size: 260px;
}
.lightbox-img {
  max-inline-size: 100%;
  max-block-size: 72vh;
  width: auto;
  height: auto;
  display: block;
}
.lightbox-stage.is-zoomed {
  align-items: flex-start;
  justify-content: flex-start;
}
.lightbox-stage.is-zoomed .lightbox-img {
  max-inline-size: none;
  max-block-size: none;
  width: 140%;
}

.lightbox-caption {
  margin: 0;
  padding: 0.75rem 1.1rem;
  font-size: 0.84rem;
  line-height: 1.45;
  color: rgba(250, 248, 244, 0.9);
  border-top: 1px solid rgba(250, 248, 244, 0.16);
  text-align: left;
  hyphens: none;
}

/* ---------- 288 References ---------- */
.ref-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.55rem;
}
.ref-item {
  display: grid;
  grid-template-columns: 3.4rem 1fr;
  gap: 0.5rem;
  align-items: baseline;
  font-size: 0.84rem;
  line-height: 1.5;
  padding: 0.45rem 0.65rem;
  border-radius: 6px;
  border-bottom: 1px solid rgba(221, 213, 199, 0.55);
  text-align: left;
  hyphens: none;
}
.ref-item:target,
.is-target-flash {
  background: rgba(212, 162, 76, 0.24) !important;
  outline: 1.5px solid var(--gold-champagne);
  transition: background 0.4s ease;
}
.ref-num {
  font-family: var(--font-mono);
  font-weight: 700;
  font-size: 0.8rem;
  color: var(--copper-vermilion);
}
.ref-content {
  min-inline-size: 0;
  overflow-wrap: anywhere;
  text-align: left;
  hyphens: none;
}
.ref-backlink {
  display: inline-block;
  margin-left: 0.35rem;
  font-size: 0.85em;
  font-weight: 700;
  text-decoration: none;
  color: var(--teal-dark);
  background: var(--teal-tint);
  border-radius: 4px;
  padding: 0.02rem 0.35rem;
}
.ref-backlink:hover {
  background: var(--teal-slate);
  color: #FFFFFF;
}
.ref-note {
  margin-top: 1.5rem;
  background: var(--sand-warm);
  border-left: 3px solid var(--teal-slate);
  border-radius: 6px;
  padding: 0.9rem 1.15rem;
  font-size: 0.88rem;
}
.ref-note p { margin: 0; }

/* ---------- Search Highlight ---------- */
mark.search-hit {
  background: #FDE68A;
  color: var(--ink-navy);
  padding: 0 0.1em;
  border-radius: 2px;
}
mark.search-hit.is-current {
  background: var(--copper-vermilion);
  color: #FFFFFF;
  outline: 2px solid var(--gold-champagne);
}

/* ---------- Colophon & Back-to-top ---------- */
.report-colophon {
  margin-top: 3.5rem;
  padding-top: 1.6rem;
  border-top: 2px solid var(--ink-navy);
  text-align: left;
}
.colophon-brand {
  font-family: var(--font-serif);
  font-weight: 800;
  letter-spacing: 0.06em;
  color: var(--ink-navy);
  margin-bottom: 0.4rem;
}
.colophon-meta {
  font-size: 0.85rem;
  color: var(--muted-slate);
  margin: 0 0 0.85rem;
  text-align: left;
  hyphens: none;
}
.colophon-links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  font-size: 0.84rem;
}
.colophon-links a {
  color: var(--teal-dark);
  font-weight: 600;
  text-decoration: none;
}
.colophon-links a:hover {
  color: var(--copper-vermilion);
  text-decoration: underline;
}

.btn-top {
  position: fixed;
  right: 1.35rem;
  bottom: 1.35rem;
  z-index: 850;
  background: var(--ink-navy);
  color: var(--paper-ivory);
  border: 1px solid var(--gold-champagne);
  border-radius: 999px;
  padding: 0.52rem 0.95rem;
  font-family: var(--font-sans);
  font-size: 0.8rem;
  font-weight: 600;
  box-shadow: 0 6px 18px rgba(13, 27, 42, 0.25);
  cursor: pointer;
}
.btn-top:hover {
  background: var(--copper-vermilion);
  border-color: var(--copper-vermilion);
}
.btn-top[hidden] {
  display: none;
}

/* ---------- Responsive Breakpoints (1280px, 1120px, 800px, mobile) ---------- */
@media (max-width: 1240px) {
  :root { --sidebar-w: 274px; }
  .pub-brand-sub { display: none; }
}

@media (max-width: 1119px) {
  .toc-toggle-btn { display: inline-flex; }
  .toc-close-btn { display: inline-block; }
  .toc-sidebar {
    transform: translateX(-105%);
    transition: transform 0.22s ease;
    width: min(330px, 86vw);
    box-shadow: 8px 0 28px rgba(13, 27, 42, 0.28);
  }
  .toc-sidebar.is-open {
    transform: translateX(0);
  }
  .report-main {
    margin-left: 0;
  }
}

@media (max-width: 860px) {
  .pub-header-inner {
    flex-wrap: wrap;
    padding: 0.45rem 0.75rem;
    gap: 0.45rem;
  }
  .pub-nav {
    order: 3;
    width: 100%;
    overflow-x: auto;
    flex-wrap: nowrap;
    padding-bottom: 0.15rem;
  }
  :root { --header-h: 92px; }
  .report-main {
    padding: 1.25rem 0.95rem 3.5rem;
  }
  .ref-item {
    grid-template-columns: 2.8rem 1fr;
    padding: 0.4rem 0.35rem;
  }
}

/* ---------- Print Stylesheet ---------- */
@media print {
  .pub-header,
  .toc-sidebar,
  .toc-backdrop,
  .btn-top,
  .hero-actions,
  .fig-zoom-badge,
  .ref-backlink,
  dialog.lightbox-dialog {
    display: none !important;
  }

  body {
    background: #FFFFFF !important;
    color: #000000 !important;
    font-size: 10.5pt;
    line-height: 1.48;
  }

  .pub-shell {
    padding-top: 0 !important;
    display: block !important;
  }

  .report-main {
    margin-left: 0 !important;
    padding: 0 !important;
  }

  .report-article {
    max-inline-size: none !important;
  }

  .hero-top-band {
    background: #FFFFFF !important;
    color: #0D1B2A !important;
    border: 1.5pt solid #0D1B2A !important;
    box-shadow: none !important;
  }
  .report-title, .report-subtitle, .hero-meta-grid, .hero-authors, .hero-epistemic-bar {
    color: #0D1B2A !important;
  }

  .table-wrapper, .table-wrapper--tall {
    overflow: visible !important;
    max-block-size: none !important;
    box-shadow: none !important;
  }
  .data-table thead {
    position: static !important;
    display: table-header-group;
  }
  .data-table tr {
    break-inside: avoid;
  }

  .report-figure,
  .callout,
  .equation-block {
    break-inside: avoid;
    box-shadow: none !important;
  }

  h2, h3, h4, .table-caption {
    break-after: avoid;
  }

  .index-body {
    max-block-size: none !important;
    overflow: visible !important;
  }
}
"""


def main() -> int:
    if not SRC_DOCX.exists():
        print(f"ERROR: Source DOCX not found: {SRC_DOCX}", file=sys.stderr)
        return 1
    builder = ReportBuilder(SRC_DOCX)
    stats = builder.build()
    print(json.dumps(stats, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
