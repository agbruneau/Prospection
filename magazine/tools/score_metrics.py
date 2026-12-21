#!/usr/bin/env python3
"""
score_metrics.py — Métrologie automatisée du magazine HORIZON AGENTIQUE.

Usage:
    python magazine/tools/score_metrics.py magazine/v1

Analyse `magazine.html` et `magazine.pdf` (via PyMuPDF) dans le dossier cible
et produit `metrics.json` et `metrics.md` conformément à `magazine/METRICS.md`.
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import pymupdf
from PIL import Image


# ---------------------------------------------------------------------------
# 1. Analyse linguistique française (phrases, mots, syllabes, Kandel-Moles)
# ---------------------------------------------------------------------------

FR_ABBREV_RE = re.compile(
    r"\b("
    r"p\.\s*ex|ex|art|al|règl|regl|déc|dec|janv|févr|fevr|avr|juill|juil|"
    r"sept|oct|nov|fig|tab|ch|cf|etc|vs|dr|mr|mme|mlle|m|st|ste|inc|ltée|ltd|"
    r"c\.-à-d|n°|no|vol|éd|ed|env|env\.|j\.p|u\.s|é\.-u|r\.-u|s\.a|s\.e"
    r")\.",
    flags=re.IGNORECASE,
)

# Versions (v1.0, v2.15.0), URLs, décimales (14.5), sigles pointés
VERSION_OR_NUM_DOT_RE = re.compile(r"(?<=\d)\.(?=\d)|(?<=v\d)\.(?=\d)", flags=re.IGNORECASE)
URL_RE = re.compile(r"https?://\S+|www\.\S+", flags=re.IGNORECASE)
WORD_TOKEN_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]+(?:[-'][A-Za-zÀ-ÖØ-öø-ÿ]+)*")
VOWELS = "aeiouyàâäéèêëîïôöùûüÿœæ"
SPLIT_ACCENT_VOWELS = "éèêëïü"


def count_words(text: str) -> int:
    """Compte les mots lexicaux (inclut nombres autonomes et sigles)."""
    tokens = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+(?:[’'][A-Za-zÀ-ÖØ-öø-ÿ]+)?", text)
    return len(tokens)


def split_french_sentences(text: str) -> list[str]:
    """Découpe un texte français en phrases en protégeant les abréviations courantes."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []

    # Protéger URLs, décimales, abréviations, points de suspension internes
    masked = URL_RE.sub(lambda m: m.group(0).replace(".", "∯"), cleaned)
    masked = VERSION_OR_NUM_DOT_RE.sub("∯", masked)
    masked = FR_ABBREV_RE.sub(lambda m: m.group(0).replace(".", "∯"), masked)
    # Initiales isolées (ex. "J. Smith" ou "F. Scott")
    masked = re.sub(r"\b([A-ZÀ-ÖØ-Þ])\.(?=\s+[A-ZÀ-ÖØ-Þ])", r"\1∯", masked)
    # Points de suspension suivis d'une minuscule -> pause intra-phrase
    masked = re.sub(r"(?:\.{3}|…)(?=\s+[a-zà-öø-ÿ])", "∯", masked)

    raw_parts = re.split(
        r"(?<=[.!?…»\"])\s+(?=[A-ZÀ-ÖØ-ÞŒ0-9«\"(\[—–])|(?<=[.!?…])\s+$",
        masked,
    )
    sentences: list[str] = []
    for part in raw_parts:
        s = part.replace("∯", ".").strip()
        if count_words(s) >= 2:
            sentences.append(s)
    return sentences


def count_french_syllables(word: str) -> int:
    """Estime le nombre de syllabes prononcées d'un mot français (Kandel-Moles)."""
    w = re.sub(r"[^A-Za-zÀ-ÖØ-öø-ÿ]", "", word)
    if not w:
        return 0

    # Sigles entièrement en majuscules (ex. MCP, A2A, BSIF, AMF, DORA, IA, IARD)
    if w.isupper() and 2 <= len(w) <= 6:
        low = w.lower()
        has_vowel = any(c in VOWELS for c in low)
        if not has_vowel:
            return len(w)  # ex. MCP -> 3, BMS -> 3, MRM -> 3
        # Sigles prononcés lettre par lettre très courants en finance/tech
        if w in {"IA", "UE", "US", "AMF", "API", "LLM", "RAG", "ROI", "KYC", "KYB", "KYP",
                 "AML", "LBC", "CAT", "COB", "EHR", "APS", "ITR", "RTR", "FDX", "TI", "TIC",
                 "E&O", "CEO", "CTO", "CRO", "CCO", "CISO", "PDF", "SVG", "PNG", "HTML", "CSS"}:
            return len(w)
        # Sinon compter comme mot prononçable (DORA=2, BSIF=2, BIAN=2, ACORD=2, CSIO=2, FINOPS=2)

    low = w.lower()
    if len(low) <= 2:
        return 1

    # Retirer le 'u' muet après q ou g devant voyelle (banque -> banqe, guerre -> gerre)
    low = re.sub(r"([qg])u(?=[aeiouyàâäéèêëîïôöùûüÿœæ])", r"\1", low)
    # Retirer le 'y' semi-voyelle encadré de voyelles (payer -> pa-er)
    low = re.sub(r"(?<=[aeiouàâäéèêëîïôöùûü])y(?=[aeiouàâäéèêëîïôöùûü])", "x", low)

    # Découper en groupes vocaliques, en séparant les hiatus accentués (cré-a-tion, ré-a-li-té, gé-o)
    clusters = 0
    in_vowel = False
    prev_char = ""
    for ch in low:
        if ch in VOWELS:
            if not in_vowel:
                clusters += 1
                in_vowel = True
            else:
                # Hiatus explicite sur voyelle accentuée suivie/précédée d'une autre voyelle
                # sauf 'ée', 'ées', 'ie', 'ue' finaux traités comme 1 noyau
                if (prev_char in SPLIT_ACCENT_VOWELS and ch != "e") or (ch in "ëïü"):
                    clusters += 1
                elif prev_char == "o" and ch == "o":
                    clusters += 1
                elif prev_char == "a" and ch in "éèê":
                    clusters += 1
            prev_char = ch
        else:
            in_vowel = False
            prev_char = ch

    # 'e' muet final (-e, -es, -ent verbal) sur mots polysyllabiques
    if clusters > 1:
        if low.endswith("e") and not low.endswith(("ée", "ie", "ue", "oe")):
            clusters -= 1
        elif low.endswith("es") and not low.endswith(("ées", "ies", "ues", "oes")):
            clusters -= 1
        elif low.endswith("ent") and len(low) >= 6 and not low.endswith(("ment", "cent", "gent", "dent", "sent", "vent", "tent", "rent")):
            clusters -= 1

    return max(1, clusters)


def compute_kandel_moles(sentences: list[str]) -> dict[str, Any]:
    """Calcule ASL, syllabes/100 mots et score français Kandel-Moles (1958)."""
    if not sentences:
        return {
            "sentence_count": 0,
            "word_count": 0,
            "syllable_count": 0,
            "avg_sentence_words": 0.0,
            "syllables_per_100_words": 0.0,
            "kandel_moles_score": 0.0,
            "sentences_gt_30_words": 0,
            "pct_sentences_gt_30_words": 0.0,
        }

    sent_lengths: list[int] = []
    total_lex_words = 0
    total_syllables = 0

    for s in sentences:
        wc = count_words(s)
        sent_lengths.append(wc)
        for token in WORD_TOKEN_RE.findall(s):
            # Séparer élisions (l'agent -> l + agent) uniquement si syllabe séparée?
            # En français oral, l'agent = 2 syllabes (la-gent), donc on traite les segments
            # séparés par tiret comme sous-mots et l'élision comme 1 mot sans syllabe ajoutée.
            subparts = [sp for sp in token.split("-") if sp]
            for sp in subparts:
                # Si apostrophe (ex. l'agent), retirer le préfixe élidé d'une lettre (l', d', n', s', c', j', qu')
                core = re.sub(r"^(?:[cdjlmnst]|qu)['’]", "", sp, flags=re.IGNORECASE)
                if not core:
                    core = sp
                total_lex_words += 1
                total_syllables += count_french_syllables(core)

    total_words = sum(sent_lengths)
    asl = total_words / len(sent_lengths)
    syl_100 = (total_syllables / total_lex_words) * 100.0 if total_lex_words else 0.0
    km = 207.0 - (1.015 * asl) - (0.736 * syl_100)
    gt_30 = sum(1 for n in sent_lengths if n > 30)

    return {
        "sentence_count": len(sent_lengths),
        "word_count": total_words,
        "syllable_count": total_syllables,
        "avg_sentence_words": round(asl, 2),
        "syllables_per_100_words": round(syl_100, 2),
        "kandel_moles_score": round(km, 2),
        "sentences_gt_30_words": gt_30,
        "pct_sentences_gt_30_words": round((gt_30 / len(sent_lengths)) * 100.0, 1),
    }


# ---------------------------------------------------------------------------
# 1b. Diagnostic de densité d'acronymes nus par paragraphe narratif (v2)
# ---------------------------------------------------------------------------

BARE_ACRONYM_RE = re.compile(
    r"\b(?:"
    r"[A-Z]{2,}(?:[&/\-][A-Z0-9]{1,})*(?:\d+[a-z]?)?s?"
    r"|[A-Z]\d[A-Z]"
    r"|\d[A-Z][a-z][A-Z]"
    r"|(?:eBPF|gRPC|mTLS|pKYC|vLEI|LDEx|CDex|PDex|NGDS|CPhAPCS|CDAnet|OAuth|FinOps|SupTech|AgentOps|MLOps|DevSecOps|CaMeL|VoP|FiDA|SaaS)"
    r")\b"
)

ACRONYM_IGNORE = {
    # Chiffres romains, devises/unités courantes, sigles usuels de langue courante, marques bancaires
    "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X",
    "CAD", "US", "USD", "AUD", "EUR",
    "IA", "UE", "CA", "RH", "TI", "PME", "TV", "PDF", "URL", "HTML", "CSS", "OK",
    "RBC", "BMO", "BNC", "BNY", "UBS", "AXA", "IBM", "AWS", "CCC", "SAP", "FIS", "CIBC", "TD",
    "AI", "EN", "DE", "LE", "LA", "ET", "OU", "UN", "AU", "DU", "CE", "SE", "NE", "ON", "SI", "IL", "NO",
    "T1", "T2", "T3", "T4", "Q1", "Q2", "Q3", "Q4",
    "P1", "P2", "P3", "H1", "H2", "H3", "C1", "C2", "C3", "C4", "C5", "C6",
    "L0", "L1", "L2", "L3", "L4", "L5", "P50", "P95", "FIG", "VP",
}


def find_bare_acronyms_in_paragraph(text: str) -> list[str]:
    """
    Identifie les sigles techniques/réglementaires « nus » (sans explication locale
    entre parenthèses ou par incise) dans un paragraphe narratif.
    """
    bare: list[str] = []
    seen: set[str] = set()
    for m in BARE_ACRONYM_RE.finditer(text):
        tok = m.group(0)
        if tok in ACRONYM_IGNORE:
            continue
        # Ignorer les parenthèses courtes de glose (<= 2 sigles dans la parenthèse)
        # ex. « analyse d'impact (FRIA) » ou « (BSIF E-23) » -> expliqué dans le contexte immédiat
        left_open = text.rfind("(", max(0, m.start() - 35), m.start())
        right_close = text.find(")", m.end(), min(len(text), m.end() + 35))
        in_short_gloss = False
        if left_open != -1 and right_close != -1 and ")" not in text[left_open:m.start()] and "(" not in text[m.end():right_close]:
            paren_inner = text[left_open + 1:right_close]
            acrs_in_paren = [x for x in BARE_ACRONYM_RE.findall(paren_inner) if x not in ACRONYM_IGNORE]
            # Si <= 2 sigles dans la parenthèse et qu'il y a au moins un mot explicatif avant '('
            if len(acrs_in_paren) <= 2 and left_open >= 4:
                in_short_gloss = True

        # Ou suivi directement d'une parenthèse explicative (> 6 car. de prose) ou incise « — ... »
        ctx_after = text[m.end():min(len(text), m.end() + 45)]
        followed_by_gloss = bool(
            re.match(r"^\s*\([^)]{6,}\)", ctx_after)
            or re.match(r"^\s*[—–]\s*[a-zà-öø-ÿ]{3,}", ctx_after)
        )
        if in_short_gloss or followed_by_gloss:
            continue
        if tok not in seen:
            seen.add(tok)
            bare.append(tok)
    return bare


# ---------------------------------------------------------------------------
# 2. Parseur HTML éditorial (paragraphes, murs de texte, ancrages, actifs)
# ---------------------------------------------------------------------------

SKIP_TAGS = {"script", "style", "noscript", "template", "nav", "head"}
VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img",
    "input", "link", "meta", "param", "source", "track", "wbr",
}
SKIP_CLASS_TOKENS = (
    "mag-nav", "screen-nav", "nav-bar", "navbar", "toolbar", "no-print",
    "running-header", "running-footer", "page-header", "page-footer",
    "folio", "masthead-bar", "barcode", "screen-only",
)
NON_NARRATIVE_P_CLASSES = (
    "caption", "kicker", "meta", "footnote", "source", "tag", "badge",
    "stat-value", "stat-label", "stat-note", "folio", "running",
    "coverline", "colophon", "toc-", "issue-line", "edition-note",
    "reading-time", "verified-tag", "attribution", "eyebrow", "label",
)
NON_NARRATIVE_CONTAINERS = {"table", "thead", "tbody", "tfoot", "figure", "figcaption", "header", "footer", "nav", "svg"}
HEADING_OR_BREAK_TAGS = {"h1", "h2", "h3", "h4", "blockquote", "aside", "figure", "table", "hr", "svg", "img"}


def _class_tokens(attrs_dict: dict[str, str]) -> set[str]:
    cls = attrs_dict.get("class", "")
    return {c.strip().lower() for c in cls.split() if c.strip()}


def _has_any_substring(tokens: set[str], needles: tuple[str, ...]) -> bool:
    for tok in tokens:
        for nd in needles:
            if nd in tok:
                return True
    return False


@dataclass
class NarrativeParagraph:
    page_index: int
    words: int
    classes: list[str]
    text: str


@dataclass
class AnchorInventory:
    pullquotes: int = 0
    stat_strips: int = 0
    sidebars: int = 0
    takeaway_boxes: int = 0
    timelines: int = 0
    tables: int = 0
    illustrations: int = 0
    svgs: int = 0

    def as_dict(self) -> dict[str, int]:
        d = {
            "pullquotes": self.pullquotes,
            "stat_strips": self.stat_strips,
            "sidebars": self.sidebars,
            "takeaway_boxes": self.takeaway_boxes,
            "timelines": self.timelines,
            "tables": self.tables,
            "illustrations": self.illustrations,
            "svgs": self.svgs,
        }
        d["total_anchors"] = sum(d.values())
        d["distinct_anchor_types"] = sum(1 for k, v in d.items() if k not in ("total_anchors", "distinct_anchor_types") and v > 0)
        return d


class MagazineHTMLAnalyzer(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, set[str], dict[str, str]]] = []
        self.skip_depth: int = 0
        self.svg_depth: int = 0
        self.page_count_html: int = 0
        self.current_page: int = 0

        # Texte global visible (hors nav/script/style)
        self.all_visible_chunks: list[str] = []

        # Collecte des paragraphes narratifs et suivi des respirations
        self.in_p: bool = False
        self.p_is_narrative: bool = False
        self.p_classes: list[str] = []
        self.p_chunks: list[str] = []
        self.narrative_paragraphs: list[NarrativeParagraph] = []

        # Flux d'événements pour détecter les blocs narratifs continus > 180 mots sans respiration
        # Chaque élément: ("p", page_idx, words, preview) ou ("break", reason)
        self.prose_stream: list[tuple[str, Any, Any, Any]] = []

        # Ancrages
        self.anchors = AnchorInventory()
        self._table_card_depth: int = 0
        self._figure_depth: int = 0
        self._inside_counted_anchor_depth: int = 0

        # Actifs & SVG inline
        self.asset_refs: list[dict[str, str]] = []
        self.inline_svgs: list[dict[str, Any]] = []
        self.css_urls: list[str] = []
        self._in_style_tag: bool = False
        self._style_chunks: list[str] = []

        # Sommaire — détection des troncatures '...' / '…'
        self.sommaire_found: bool = False
        self._sommaire_depth: int = 0
        self._in_toc_item: bool = False
        self._toc_item_depth: int = 0
        self._toc_item_chunks: list[str] = []
        self.sommaire_entries: list[str] = []

    def _in_non_narrative_container(self) -> bool:
        for tag, cls, _ in self.stack:
            if tag in NON_NARRATIVE_CONTAINERS:
                return True
            if _has_any_substring(cls, ("cover-page", "back-cover", "toc-page", "sommaire", "stat-strip", "stat_strip", "table-card", "table_card")):
                return True
        return False

    def _is_inside_page_cover_or_toc(self) -> bool:
        for _, cls, _ in self.stack:
            if _has_any_substring(cls, ("page-cover", "cover-page", "is-cover", "mag-cover", "page-toc", "toc-page", "sommaire-page", "back-cover")):
                return True
        return False

    def _register_break(self, reason: str) -> None:
        if not self.prose_stream or self.prose_stream[-1][0] != "break":
            self.prose_stream.append(("break", reason, self.current_page, ""))

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        ad = {k.lower(): (v or "") for k, v in attrs}
        cls = _class_tokens(ad)

        if t == "style":
            self._in_style_tag = True
            self._style_chunks = []

        # Collecter CSS inline style="background-image: url(...)"
        style_attr = ad.get("style", "")
        if "url(" in style_attr:
            for m in re.finditer(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)", style_attr):
                self.css_urls.append(m.group(1).strip())

        if self.skip_depth > 0:
            if t not in VOID_TAGS:
                self.skip_depth += 1
            return

        if t in SKIP_TAGS or _has_any_substring(cls, SKIP_CLASS_TOKENS):
            if t not in VOID_TAGS:
                self.skip_depth = 1
            return

        # Détecter début d'une page magazine
        if "mag-page" in cls or "magazine-page" in cls or ad.get("data-page"):
            self.page_count_html += 1
            self.current_page = self.page_count_html
            self._register_break("page")
            if (
                ad.get("data-article-id", "").lower() == "sommaire"
                or ad.get("data-page-type", "").lower() == "sommaire"
                or _has_any_substring(cls, ("page-sommaire", "toc-page", "sommaire-page"))
            ):
                self.sommaire_found = True
                self._sommaire_depth = len(self.stack) + 1

        if t not in VOID_TAGS:
            self.stack.append((t, cls, ad))

        # Capturer les entrées textuelles du Sommaire (pour détecter '...' / '…')
        if self._sommaire_depth > 0 and not self._in_toc_item:
            if _has_any_substring(cls, ("toc-art-deck", "toc-blurb", "toc-desc", "toc-art-title", "toc-summary")):
                self._in_toc_item = True
                self._toc_item_depth = len(self.stack)
                self._toc_item_chunks = []

        # Suivi SVG inline
        if t == "svg":
            self.svg_depth += 1
            if self.svg_depth == 1:
                vb = ad.get("viewbox", "")
                w_attr = ad.get("width", "")
                h_attr = ad.get("height", "")
                is_chart = self._is_substantial_svg(vb, w_attr, h_attr, cls)
                self.inline_svgs.append({
                    "page": self.current_page,
                    "viewBox": vb,
                    "width": w_attr,
                    "height": h_attr,
                    "is_infographic": is_chart,
                })
                if is_chart:
                    self.anchors.svgs += 1
                    self._register_break("svg")
            return

        if self.svg_depth > 0:
            return

        # Actifs externes : <img>, <object>, <embed>
        if t == "img":
            src = ad.get("src", "").strip()
            if src:
                self.asset_refs.append({"tag": "img", "src": src, "alt": ad.get("alt", ""), "page": str(self.current_page)})
                low_src = src.lower()
                if not _has_any_substring(cls, ("icon", "logo-mini", "barcode")):
                    if low_src.endswith(".svg"):
                        self.anchors.svgs += 1
                        self._register_break("svg_img")
                    else:
                        self.anchors.illustrations += 1
                        self._register_break("img")
        elif t == "object" and ad.get("data"):
            src = ad["data"].strip()
            self.asset_refs.append({"tag": "object", "src": src, "alt": "", "page": str(self.current_page)})
            if src.lower().endswith(".svg"):
                self.anchors.svgs += 1
                self._register_break("svg_obj")
        elif t == "embed" and ad.get("src"):
            src = ad["src"].strip()
            self.asset_refs.append({"tag": "embed", "src": src, "alt": "", "page": str(self.current_page)})

        # Détection des ancrages éditoriaux (sans double comptage)
        if t == "blockquote" or _has_any_substring(cls, ("pullquote", "pull-quote", "exergue")):
            if not any(tg == "blockquote" or _has_any_substring(c, ("pullquote", "pull-quote", "exergue")) for tg, c, _ in self.stack[:-1]):
                self.anchors.pullquotes += 1
                self._register_break("pullquote")
        elif _has_any_substring(cls, ("stat-strip", "stat_strip", "kpi-strip", "stats-strip", "stat-band", "chiffres-strip")):
            self.anchors.stat_strips += 1
            self._register_break("stat_strip")
        elif _has_any_substring(cls, ("takeaway", "a-retenir", "takeaway-box", "takeaway_box")):
            self.anchors.takeaway_boxes += 1
            self._register_break("takeaway")
        elif _has_any_substring(cls, ("timeline", "frise", "chronologie")):
            if not any(_has_any_substring(c, ("timeline", "frise", "chronologie")) for _, c, _ in self.stack[:-1]):
                self.anchors.timelines += 1
                self._register_break("timeline")
        elif t == "aside" or _has_any_substring(cls, ("sidebar", "encadre", "callout-box")):
            if not any(tg == "aside" or _has_any_substring(c, ("sidebar", "encadre", "callout-box")) for tg, c, _ in self.stack[:-1]):
                self.anchors.sidebars += 1
                self._register_break("sidebar")
        elif _has_any_substring(cls, ("table-card", "table_card")):
            self._table_card_depth += 1
            if self._table_card_depth == 1:
                self.anchors.tables += 1
                self._register_break("table")
        elif t == "table":
            if self._table_card_depth == 0:
                self.anchors.tables += 1
                self._register_break("table")
        elif t in {"h1", "h2", "h3", "h4"} or _has_any_substring(cls, ("subhead", "intertitre", "article-title", "section-title")):
            self._register_break("heading")

        # Début de paragraphe
        if t == "p":
            self.in_p = True
            self.p_chunks = []
            self.p_classes = sorted(cls)
            is_non_narr_class = _has_any_substring(cls, NON_NARRATIVE_P_CLASSES)
            is_in_non_narr = self._in_non_narrative_container() or self._is_inside_page_cover_or_toc()
            self.p_is_narrative = (not is_non_narr_class) and (not is_in_non_narr)

    def _is_substantial_svg(self, vb: str, w_attr: str, h_attr: str, cls: set[str]) -> bool:
        if _has_any_substring(cls, ("icon", "ui-icon", "nav-icon", "barcode")):
            return False
        nums = [float(x) for x in re.findall(r"[-+]?\d*\.?\d+", vb)]
        if len(nums) == 4 and (nums[2] >= 160 or nums[3] >= 120):
            return True
        try:
            w = float(re.sub(r"[^\d.]", "", w_attr) or 0)
            h = float(re.sub(r"[^\d.]", "", h_attr) or 0)
            if w >= 160 or h >= 120:
                return True
        except ValueError:
            pass
        return _has_any_substring(cls, ("chart", "infographic", "diagram", "visual"))

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "style" and self._in_style_tag:
            self._in_style_tag = False
            css_text = "".join(self._style_chunks)
            for m in re.finditer(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)", css_text):
                self.css_urls.append(m.group(1).strip())

        if self.skip_depth > 0:
            if t not in VOID_TAGS:
                self.skip_depth -= 1
            return

        if t in VOID_TAGS:
            return

        if t == "svg" and self.svg_depth > 0:
            self.svg_depth -= 1
            if self.stack and self.stack[-1][0] == "svg":
                self.stack.pop()
            return

        if self.svg_depth > 0:
            return

        if t == "p" and self.in_p:
            text = re.sub(r"\s+", " ", "".join(self.p_chunks)).strip()
            wc = count_words(text)
            if self.p_is_narrative and wc >= 10:
                # Vérifier si ce paragraphe est à l'intérieur d'un encadré/pullquote/takeaway
                in_box = any(
                    tg in ("aside", "blockquote")
                    or _has_any_substring(c, ("sidebar", "encadre", "pullquote", "takeaway", "timeline"))
                    for tg, c, _ in self.stack[:-1]
                )
                if not in_box:
                    self.narrative_paragraphs.append(
                        NarrativeParagraph(
                            page_index=self.current_page,
                            words=wc,
                            classes=self.p_classes,
                            text=text,
                        )
                    )
                    self.prose_stream.append(("p", self.current_page, wc, text[:90]))
            self.in_p = False
            self.p_is_narrative = False
            self.p_chunks = []

        # Dépiler
        for idx in range(len(self.stack) - 1, -1, -1):
            st_tag, st_cls, _ = self.stack[idx]
            if st_tag == t:
                if self._in_toc_item and len(self.stack) <= self._toc_item_depth:
                    entry_txt = re.sub(r"\s+", " ", "".join(self._toc_item_chunks)).strip()
                    if entry_txt:
                        self.sommaire_entries.append(entry_txt)
                    self._in_toc_item = False
                    self._toc_item_depth = 0
                    self._toc_item_chunks = []
                if _has_any_substring(st_cls, ("table-card", "table_card")) and self._table_card_depth > 0:
                    self._table_card_depth -= 1
                del self.stack[idx:]
                if self._sommaire_depth > 0 and len(self.stack) < self._sommaire_depth:
                    self._sommaire_depth = 0
                break

    def handle_data(self, data: str) -> None:
        if self._in_style_tag:
            self._style_chunks.append(data)
            return
        if self.skip_depth > 0 or self.svg_depth > 0:
            return
        if data.strip():
            self.all_visible_chunks.append(data)
        if self.in_p:
            self.p_chunks.append(data)
        if self._in_toc_item:
            self._toc_item_chunks.append(data)


def analyze_html(html_path: Path) -> dict[str, Any]:
    html_text = html_path.read_text(encoding="utf-8")
    parser = MagazineHTMLAnalyzer()
    parser.feed(html_text)

    # Extraire également les url(...) depuis styles.css s'il existe à côté
    styles_css = html_path.parent / "styles.css"
    if styles_css.exists():
        css_txt = styles_css.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)", css_txt):
            parser.css_urls.append(m.group(1).strip())

    # Métriques paragraphes narratifs
    paras = parser.narrative_paragraphs
    p_word_counts = [p.words for p in paras]
    avg_p_words = round(sum(p_word_counts) / len(p_word_counts), 2) if p_word_counts else 0.0
    max_p_words = max(p_word_counts) if p_word_counts else 0
    single_p_walls = [
        {"page": p.page_index, "words": p.words, "preview": p.text[:100]}
        for p in paras if p.words > 180
    ]

    # Détection des blocs narratifs continus > 180 mots sans respiration
    uninterrupted_walls: list[dict[str, Any]] = []
    run_words = 0
    run_paras = 0
    run_page = 0
    run_preview = ""
    for kind, p_idx, wc, prev in parser.prose_stream:
        if kind == "p":
            if run_words == 0:
                run_page = p_idx
                run_preview = prev
            run_words += wc
            run_paras += 1
        else:
            if run_words > 180:
                uninterrupted_walls.append({
                    "page": run_page,
                    "words": run_words,
                    "paragraphs": run_paras,
                    "preview": run_preview,
                })
            run_words = 0
            run_paras = 0
    if run_words > 180:
        uninterrupted_walls.append({
            "page": run_page,
            "words": run_words,
            "paragraphs": run_paras,
            "preview": run_preview,
        })

    # Lisibilité (phrases + Kandel-Moles) sur le texte narratif
    narrative_sentences: list[str] = []
    for p in paras:
        narrative_sentences.extend(split_french_sentences(p.text))
    readability = compute_kandel_moles(narrative_sentences)

    # Contrôle v2 (c) — Diagnostic de densité d'acronymes nus par paragraphe narratif (> 5 signalés)
    bare_acronym_threshold = 5
    flagged_acronym_paras: list[dict[str, Any]] = []
    all_distinct_bare: set[str] = set()
    max_bare_in_para = 0
    for p in paras:
        bare = find_bare_acronyms_in_paragraph(p.text)
        all_distinct_bare.update(bare)
        if len(bare) > max_bare_in_para:
            max_bare_in_para = len(bare)
        if len(bare) > bare_acronym_threshold:
            flagged_acronym_paras.append({
                "page": p.page_index,
                "count": len(bare),
                "acronyms": bare,
                "preview": p.text[:110],
            })
    bare_acronyms_report = {
        "threshold_per_paragraph": bare_acronym_threshold,
        "paragraphs_analyzed": len(paras),
        "flagged_paragraphs_count": len(flagged_acronym_paras),
        "max_bare_acronyms_in_paragraph": max_bare_in_para,
        "total_bare_acronyms_distinct": len(all_distinct_bare),
        "flagged_paragraphs": flagged_acronym_paras,
        "passed": len(flagged_acronym_paras) == 0,
    }

    # Contrôle v2 (b) — Détection de troncature '...' ou '…' dans le Sommaire
    toc_entries = list(parser.sommaire_entries)
    if parser.sommaire_found and not toc_entries:
        # Secours si un gabarit utilise d'autres noms de classes dans la section Sommaire
        m_som = re.search(
            r"<section\b[^>]*(?:sommaire|toc-page)[^>]*>(.*?)</section>",
            html_text,
            flags=re.S | re.I,
        )
        if m_som:
            som_body = re.sub(r"<(header|footer)\b[^>]*>.*?</\1>", "", m_som.group(1), flags=re.S | re.I)
            for m_ent in re.finditer(r"<(?:a|li|p|span)\b[^>]*>(.*?)</(?:a|li|p|span)>", som_body, flags=re.S | re.I):
                txt = html_lib.unescape(re.sub(r"<[^>]+>", " ", m_ent.group(1)))
                txt = re.sub(r"\s+", " ", txt).strip()
                if len(txt) >= 12:
                    toc_entries.append(txt)

    truncated_toc: list[str] = []
    seen_trunc: set[str] = set()
    for ent in toc_entries:
        if re.search(r"(?:\.\.\.|…)\s*$", ent):
            if ent not in seen_trunc:
                seen_trunc.add(ent)
                truncated_toc.append(ent)

    sommaire_truncation_report = {
        "sommaire_found": parser.sommaire_found,
        "entries_checked": len(toc_entries),
        "truncated_entries_count": len(truncated_toc),
        "truncated_entries": truncated_toc,
        "passed": len(truncated_toc) == 0,
    }

    # Validation intégrale des actifs locaux (images raster + SVG)
    base_dir = html_path.parent
    checked_paths: set[str] = set()
    assets_report: list[dict[str, Any]] = []
    missing_assets: list[str] = []
    broken_assets: list[dict[str, str]] = []

    all_refs = list(parser.asset_refs)
    for u in parser.css_urls:
        if not u.startswith(("http://", "https://", "data:", "#")):
            all_refs.append({"tag": "css_url", "src": u, "alt": "", "page": "css"})

    for ref in all_refs:
        raw_src = ref["src"]
        if raw_src.startswith(("http://", "https://", "data:", "#")):
            continue
        clean_rel = unquote(raw_src.split("?")[0].split("#")[0])
        if clean_rel in checked_paths:
            continue
        checked_paths.add(clean_rel)

        # Résoudre le chemin (gérer file:/// ou chemin relatif)
        if clean_rel.lower().startswith("file:///"):
            resolved = Path(clean_rel[8:])
        else:
            resolved = (base_dir / clean_rel).resolve()

        ext = resolved.suffix.lower()
        if ext in {".woff", ".woff2", ".ttf", ".otf", ".eot"}:
            # Police locale
            exists = resolved.exists()
            assets_report.append({"src": raw_src, "type": "font", "exists": exists, "valid": exists})
            if not exists:
                missing_assets.append(raw_src)
            continue

        if not resolved.exists():
            missing_assets.append(raw_src)
            assets_report.append({"src": raw_src, "type": ext.lstrip(".") or "unknown", "exists": False, "valid": False})
            continue

        if ext == ".svg":
            try:
                svg_bytes = resolved.read_bytes()
                root = ET.fromstring(svg_bytes)
                tag_clean = root.tag.split("}")[-1].lower()
                vb = root.attrib.get("viewBox") or root.attrib.get("viewbox") or ""
                if tag_clean != "svg":
                    raise ValueError(f"Racine XML inattendue : {tag_clean}")
                valid = True
                warnings = []
                if not vb:
                    warnings.append("viewBox manquant")
                assets_report.append({
                    "src": raw_src,
                    "type": "svg",
                    "exists": True,
                    "valid": valid,
                    "bytes": len(svg_bytes),
                    "viewBox": vb,
                    "warnings": warnings,
                })
            except Exception as exc:
                broken_assets.append({"src": raw_src, "error": str(exc)})
                assets_report.append({"src": raw_src, "type": "svg", "exists": True, "valid": False, "error": str(exc)})
        else:
            try:
                with Image.open(resolved) as im:
                    im.verify()
                with Image.open(resolved) as im2:
                    w, h = im2.size
                    fmt = im2.format
                assets_report.append({
                    "src": raw_src,
                    "type": (fmt or ext.lstrip(".")).lower(),
                    "exists": True,
                    "valid": True,
                    "width": w,
                    "height": h,
                    "bytes": resolved.stat().st_size,
                })
            except Exception as exc:
                broken_assets.append({"src": raw_src, "error": str(exc)})
                assets_report.append({"src": raw_src, "type": "image", "exists": True, "valid": False, "error": str(exc)})

    inline_svg_missing_vb = [s for s in parser.inline_svgs if s["is_infographic"] and not s["viewBox"]]

    total_words_html = count_words(" ".join(parser.all_visible_chunks))

    return {
        "html_exists": True,
        "page_count_html": parser.page_count_html,
        "total_words_html": total_words_html,
        "narrative_paragraphs": {
            "count": len(paras),
            "total_words": sum(p_word_counts),
            "avg_words": avg_p_words,
            "max_words": max_p_words,
            "single_paragraphs_gt_180": single_p_walls,
            "uninterrupted_text_walls_gt_180": uninterrupted_walls,
        },
        "readability": readability,
        "bare_acronyms": bare_acronyms_report,
        "sommaire_truncation": sommaire_truncation_report,
        "anchors": parser.anchors.as_dict(),
        "assets": {
            "total_checked": len(assets_report),
            "missing_count": len(missing_assets),
            "broken_count": len(broken_assets),
            "missing": missing_assets,
            "broken": broken_assets,
            "inline_svgs_count": len(parser.inline_svgs),
            "inline_infographic_svgs_missing_viewbox": len(inline_svg_missing_vb),
            "all_valid": (len(missing_assets) == 0 and len(broken_assets) == 0 and len(inline_svg_missing_vb) == 0),
            "details": assets_report,
        },
    }


# ---------------------------------------------------------------------------
# 3. Analyse PDF via PyMuPDF (pages, mots/page, pages vides, débordements, blanc)
# ---------------------------------------------------------------------------

def _estimate_open_whitespace_pct(page: pymupdf.Page) -> float:
    """
    Estime le blanc tournant éditorial (% de la surface de page non occupée par
    des blocs de texte, images ou encadrés) sur une grille discrète 80 x 104.
    """
    pw, ph = page.rect.width, page.rect.height
    if pw <= 0 or ph <= 0:
        return 0.0

    gw, gh = 80, 104
    grid = bytearray(gw * gh)

    def mark_rect(x0: float, y0: float, x1: float, y1: float) -> None:
        ix0 = max(0, min(gw, int((x0 / pw) * gw)))
        ix1 = max(0, min(gw, math.ceil((x1 / pw) * gw)))
        iy0 = max(0, min(gh, int((y0 / ph) * gh)))
        iy1 = max(0, min(gh, math.ceil((y1 / ph) * gh)))
        for y in range(iy0, iy1):
            row_off = y * gw
            for x in range(ix0, ix1):
                grid[row_off + x] = 1

    # Blocs texte (niveau lignes pour ne pas surestimer les colonnes)
    td = page.get_text("dict")
    for b in td.get("blocks", []):
        btype = b.get("type", 0)
        if btype == 0:
            for ln in b.get("lines", []):
                x0, y0, x1, y1 = ln["bbox"]
                mark_rect(x0, y0, x1, y1)
        elif btype == 1:
            x0, y0, x1, y1 = b["bbox"]
            # Ignorer un fond pleine page (>90% de la page)
            area_ratio = ((x1 - x0) * (y1 - y0)) / (pw * ph)
            if area_ratio < 0.90:
                mark_rect(x0, y0, x1, y1)

    # Encadrés / graphiques vectoriels significatifs (hors fond pleine page)
    for dr in page.get_drawings():
        r = dr.get("rect")
        if r is None:
            continue
        area_ratio = (r.width * r.height) / (pw * ph)
        if 0.002 <= area_ratio < 0.85:
            mark_rect(r.x0, r.y0, r.x1, r.y1)

    occupied = sum(grid)
    open_pct = (1.0 - (occupied / (gw * gh))) * 100.0
    return round(open_pct, 1)


def analyze_pdf(pdf_path: Path) -> dict[str, Any]:
    doc = pymupdf.open(pdf_path)
    pages_info: list[dict[str, Any]] = []
    sparse_pages: list[dict[str, Any]] = []
    overflow_pages: list[dict[str, Any]] = []
    non_letter_pages: list[int] = []
    interior_whitespace: list[float] = []

    total_pages = len(doc)
    total_words_pdf = 0

    for idx in range(total_pages):
        page = doc[idx]
        pnum = idx + 1
        pw, ph = round(page.rect.width, 1), round(page.rect.height, 1)
        is_us_letter = (abs(pw - 612.0) <= 3.0 and abs(ph - 792.0) <= 3.0)
        if not is_us_letter:
            non_letter_pages.append(pnum)

        words_list = page.get_text("words")
        wc = len(words_list)
        total_words_pdf += wc
        text_full = page.get_text("text")

        # Couverture visuelle maximale d'une image ou d'un visuel sur la page
        img_infos = page.get_image_info(xrefs=True)
        max_img_cov = 0.0
        for im in img_infos:
            bbox = im.get("bbox", (0, 0, 0, 0))
            cov = max(0.0, (bbox[2] - bbox[0]) * (bbox[3] - bbox[1])) / (pw * ph)
            max_img_cov = max(max_img_cov, cov)

        drawings_count = len(page.get_drawings())
        is_cover = (pnum == 1)
        is_full_visual = (max_img_cov >= 0.50)

        # Pages trop vides : < 40 mots hors couverture / visuel plein
        is_sparse = (wc < 40) and (not is_cover) and (not is_full_visual)
        if is_sparse:
            sparse_pages.append({"page": pnum, "words": wc, "max_image_coverage": round(max_img_cov, 2)})

        # Détection de texte débordant hors cadre de page
        clipped_blocks: list[dict[str, Any]] = []
        for blk in page.get_text("blocks"):
            x0, y0, x1, y1, btxt = blk[0], blk[1], blk[2], blk[3], str(blk[4]).strip()
            if not btxt:
                continue
            if x0 < -2.0 or y0 < -2.0 or x1 > pw + 2.0 or y1 > ph + 2.0:
                clipped_blocks.append({
                    "bbox": [round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)],
                    "preview": re.sub(r"\s+", " ", btxt)[:80],
                })
        if clipped_blocks:
            overflow_pages.append({"page": pnum, "clipped_blocks_count": len(clipped_blocks), "samples": clipped_blocks[:3]})

        open_ws = _estimate_open_whitespace_pct(page)
        if not is_cover and pnum < total_pages:
            interior_whitespace.append(open_ws)

        pages_info.append({
            "page": pnum,
            "width_pt": pw,
            "height_pt": ph,
            "is_us_letter": is_us_letter,
            "words": wc,
            "chars": len(text_full.strip()),
            "images_count": len(img_infos),
            "max_image_coverage": round(max_img_cov, 3),
            "drawings_count": drawings_count,
            "open_whitespace_pct": open_ws,
            "is_cover_or_full_visual": is_cover or is_full_visual,
            "is_sparse": is_sparse,
            "clipped_text_blocks": len(clipped_blocks),
        })

    doc.close()

    avg_words_per_page = round(total_words_pdf / total_pages, 1) if total_pages else 0.0
    avg_open_ws = round(sum(interior_whitespace) / len(interior_whitespace), 1) if interior_whitespace else 0.0

    return {
        "pdf_exists": True,
        "page_count_pdf": total_pages,
        "total_words_pdf": total_words_pdf,
        "avg_words_per_page": avg_words_per_page,
        "non_letter_pages": non_letter_pages,
        "sparse_pages_count": len(sparse_pages),
        "sparse_pages": sparse_pages,
        "overflow_pages_count": len(overflow_pages),
        "overflow_pages": overflow_pages,
        "avg_interior_open_whitespace_pct": avg_open_ws,
        "pages": pages_info,
    }


# ---------------------------------------------------------------------------
# 3b. Contrôles v2 complémentaires : intégrité '$' & occupation DOM (< 78 %)
# ---------------------------------------------------------------------------

CURRENCY_NUM_PART = r"(?:[0-9]{1,3}(?:[ \u00a0\u202f][0-9]{3})+|[0-9]+)(?:[,.][0-9]+)?"
CURRENCY_EXPR_RE = re.compile(
    rf"(?:{CURRENCY_NUM_PART}(?:[ \u00a0\u202f]?(?:[GMk]|milliards?|millions?|billions?))?[ \u00a0\u202f]*\$|\$[ \u00a0\u202f]*{CURRENCY_NUM_PART})"
)
BLOCK_HTML_TAG_RE = re.compile(
    r"</?(?:div|p|li|ul|ol|td|th|tr|table|thead|tbody|h[1-6]|section|article|header|footer|aside|figcaption|figure|blockquote|br|hr)\b[^>]*>",
    flags=re.I,
)
LATEX_MATH_DOLLAR_RE = re.compile(r"\$(?=[^$]*(?:[\\^_]|\\[a-zA-Z]+))[^$]{1,80}\$")
SKIP_JSON_KEYS = {
    "id", "asset_id", "layout", "type", "part", "section",
    "opener_style", "target_pages", "toc_group", "theme", "color", "variant",
}


def _norm_currency(expr: str) -> str:
    s = re.sub(r"[ \t\u00a0\u202f]+", " ", expr).strip()
    # Normaliser espace optionnelle avant '$' lorsqu'il suit G/M/k (ex. '2,4 G$' vs '2,4 G $')
    s = re.sub(r"([GMk])\s+\$", r"\1$", s)
    return s


def check_dollar_integrity(version_dir: Path, html_path: Path) -> dict[str, Any]:
    """
    Contrôle v2 (a) : vérifie qu'aucun signe monétaire '$' présent dans
    `content/part*.json` n'a disparu lors du rendu dans `magazine.html`.
    """
    content_dir = version_dir / "content"
    json_files = sorted(content_dir.glob("part*.json")) if content_dir.exists() else []
    if not json_files or not html_path.exists():
        return {
            "checked": False,
            "reason": "content/part*.json ou magazine.html absent",
            "json_files": [f.name for f in json_files],
            "json_dollar_count": 0,
            "html_dollar_count": 0,
            "lost_dollar_count": 0,
            "lost_expressions": [],
            "passed": True,
        }

    json_exprs: Counter[str] = Counter()
    json_raw_dollar_total = 0

    def walk(obj: Any) -> None:
        nonlocal json_raw_dollar_total
        if isinstance(obj, str):
            # Exclure d'éventuelles formules LaTeX légitimes contenant \, ^, _
            clean = LATEX_MATH_DOLLAR_RE.sub("", obj)
            clean = re.sub(r"\*+", "", clean)
            json_raw_dollar_total += clean.count("$")
            for m in CURRENCY_EXPR_RE.finditer(clean):
                json_exprs[_norm_currency(m.group(0))] += 1
        elif isinstance(obj, dict):
            for k, v in obj.items():
                if k in SKIP_JSON_KEYS:
                    continue
                walk(v)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)

    for jf in json_files:
        try:
            data = json.loads(jf.read_text(encoding="utf-8"))
            walk(data)
        except Exception:
            continue

    html_raw = html_path.read_text(encoding="utf-8")
    # Supprimer blocs non visibles / SVG / nav
    html_clean = re.sub(r"<(style|script|svg|nav)\b[^>]*>.*?</\1>", "\n", html_raw, flags=re.S | re.I)
    # Retirer les balises inline sans insérer d'espace pour préserver « 9,2 G$ » même si balisé
    html_clean = re.sub(r"</?(?:strong|em|b|i|span|code|a|mark|small|sup|sub|u)\b[^>]*>", "", html_clean, flags=re.I)
    # Séparer les frontières de blocs par '\n' afin de ne jamais fusionner deux nombres adjacents (ex. '2026</div><div>157 G$')
    html_clean = BLOCK_HTML_TAG_RE.sub("\n", html_clean)
    html_text = html_lib.unescape(re.sub(r"<[^>]+>", " ", html_clean))
    html_text_norm = re.sub(r"[ \t\u00a0\u202f]+", " ", html_text)

    html_raw_dollar_total = html_text_norm.count("$")
    html_exprs: Counter[str] = Counter()
    for m in CURRENCY_EXPR_RE.finditer(html_text_norm):
        html_exprs[_norm_currency(m.group(0))] += 1

    lost_expressions: list[dict[str, Any]] = []
    lost_from_exprs = 0
    for expr, jcnt in sorted(json_exprs.items()):
        hcnt = html_exprs.get(expr, 0)
        if hcnt < jcnt:
            delta = jcnt - hcnt
            lost_from_exprs += delta
            lost_expressions.append({
                "expression": expr,
                "json_count": jcnt,
                "html_count": hcnt,
                "missing_delta": delta,
            })

    lost_total = max(lost_from_exprs, max(0, json_raw_dollar_total - html_raw_dollar_total))
    return {
        "checked": True,
        "json_files": [f.name for f in json_files],
        "json_dollar_count": json_raw_dollar_total,
        "html_dollar_count": html_raw_dollar_total,
        "lost_dollar_count": lost_total,
        "lost_expressions": lost_expressions,
        "passed": lost_total == 0,
    }


def check_dom_occupancy(version_dir: Path, threshold_pct: float = 78.0) -> dict[str, Any]:
    """
    Contrôle v2 (d) : vérifie l'occupation DOM minimale par page intérieure
    (< 78 % signalé) si `layout_check.json` est présent dans `version_dir`.
    """
    lc_path = version_dir / "layout_check.json"
    if not lc_path.exists():
        return {
            "layout_check_present": False,
            "threshold_pct": threshold_pct,
            "interior_pages_checked": 0,
            "min_interior_occupancy_pct": None,
            "avg_interior_occupancy_pct": None,
            "underfilled_pages_count": 0,
            "critically_underfilled_lt_65_count": 0,
            "underfilled_pages": [],
            "passed": True,
        }

    try:
        lc = json.loads(lc_path.read_text(encoding="utf-8"))
        pages = lc.get("dom_audit", {}).get("pages", [])
    except Exception as exc:
        return {
            "layout_check_present": True,
            "error": str(exc),
            "threshold_pct": threshold_pct,
            "interior_pages_checked": 0,
            "underfilled_pages_count": 0,
            "critically_underfilled_lt_65_count": 0,
            "underfilled_pages": [],
            "passed": False,
        }

    interior_occ: list[float] = []
    underfilled: list[dict[str, Any]] = []
    crit_under_65 = 0

    for pg in pages:
        pnum = int(pg.get("page", 0))
        ptype = str(pg.get("page_type", "")).lower()
        aid = str(pg.get("article_id", "")).lower()
        if pnum == 1 or ptype in ("cover", "back_cover") or aid in ("cover", "back_cover"):
            continue
        occ_raw = pg.get("occupancy")
        if occ_raw is None:
            avail = float(pg.get("avail_h", 0) or 0)
            used = float(pg.get("used_h", 0) or 0)
            occ_pct = round((used / avail) * 100.0, 1) if avail > 0 else 0.0
        else:
            occ_f = float(occ_raw)
            occ_pct = round(occ_f * 100.0, 1) if occ_f <= 1.05 else round(occ_f, 1)

        interior_occ.append(occ_pct)
        if occ_pct < threshold_pct:
            if occ_pct < 65.0:
                crit_under_65 += 1
            underfilled.append({
                "page": pnum,
                "article_id": pg.get("article_id", ""),
                "page_type": pg.get("page_type", ""),
                "occupancy_pct": occ_pct,
                "used_h": pg.get("used_h"),
                "avail_h": pg.get("avail_h"),
            })

    return {
        "layout_check_present": True,
        "threshold_pct": threshold_pct,
        "interior_pages_checked": len(interior_occ),
        "min_interior_occupancy_pct": min(interior_occ) if interior_occ else None,
        "avg_interior_occupancy_pct": round(sum(interior_occ) / len(interior_occ), 1) if interior_occ else None,
        "underfilled_pages_count": len(underfilled),
        "critically_underfilled_lt_65_count": crit_under_65,
        "underfilled_pages": underfilled,
        "passed": len(underfilled) == 0,
    }


# ---------------------------------------------------------------------------
# 4. Calcul des sous-scores automatisés (conformément à METRICS.md)
# ---------------------------------------------------------------------------

def _score_sentence_length(asl: float, pct_gt_30: float) -> float:
    """Barème 1.1 (0,8 pt) : cible 14-20 mots."""
    if asl <= 0:
        return 0.0
    if 14.0 <= asl <= 20.0:
        score = 0.80
    elif 12.0 <= asl < 14.0 or 20.0 < asl <= 22.0:
        score = 0.60
    elif 22.0 < asl <= 25.0 or 10.0 <= asl < 12.0:
        score = 0.40
    else:
        score = 0.20
    if pct_gt_30 > 20.0:
        score = max(0.20, score - 0.15)
    return round(score, 2)


def _score_kandel_moles(km: float) -> float:
    """Barème 1.2 (0,8 pt) : cible >= 50."""
    if km >= 50.0:
        return 0.80
    if km >= 45.0:
        return 0.60
    if km >= 40.0:
        return 0.45
    return 0.25


def _score_paragraph_length(avg_p: float) -> float:
    """Barème 1.3 (0,7 pt) : cible <= 75 mots."""
    if avg_p <= 0:
        return 0.0
    if 30.0 <= avg_p <= 75.0:
        return 0.70
    if 75.0 < avg_p <= 90.0 or 20.0 <= avg_p < 30.0:
        return 0.50
    if 90.0 < avg_p <= 105.0:
        return 0.35
    return 0.20


def _score_text_walls(single_walls: int, continuous_walls: int) -> float:
    """Barème 1.4 (0,7 pt) : cible 0 bloc narratif > 180 mots sans respiration."""
    if single_walls == 0 and continuous_walls == 0:
        return 0.70
    if single_walls == 0 and continuous_walls <= 2:
        return 0.55
    if single_walls == 1 or continuous_walls <= 4:
        return 0.40
    return 0.20


def _score_anchor_density(density: float) -> float:
    """Barème 2.1 (1,0 pt) : cible >= 1,2 ancrage / page."""
    if density >= 1.2:
        return 1.00
    if density >= 1.0:
        return 0.80
    if density >= 0.8:
        return 0.60
    return 0.35


def _score_format_variety(distinct_types: int) -> float:
    """Barème 2.2 (0,8 pt) : cible >= 7 types d'ancrages/formats."""
    if distinct_types >= 7:
        return 0.80
    if distinct_types >= 5:
        return 0.60
    if distinct_types >= 3:
        return 0.40
    return 0.20


def compute_scores(
    html_data: dict[str, Any],
    pdf_data: dict[str, Any],
    v2_checks: dict[str, Any] | None = None,
) -> dict[str, Any]:
    page_count = pdf_data.get("page_count_pdf") or html_data.get("page_count_html") or 0
    anchors = html_data.get("anchors", {})
    total_anchors = anchors.get("total_anchors", 0)
    anchors_per_page = round(total_anchors / page_count, 2) if page_count > 0 else 0.0

    read = html_data.get("readability", {})
    np_data = html_data.get("narrative_paragraphs", {})
    v2 = v2_checks or {}

    # Axe 1 — Lisibilité (automatisé = 3,0 / 3,5 pts ; 0,5 pt acronymes = revue éditoriale)
    s_11 = _score_sentence_length(read.get("avg_sentence_words", 0.0), read.get("pct_sentences_gt_30_words", 0.0))
    s_12 = _score_kandel_moles(read.get("kandel_moles_score", 0.0))
    s_13 = _score_paragraph_length(np_data.get("avg_words", 0.0))
    s_14 = _score_text_walls(
        len(np_data.get("single_paragraphs_gt_180", [])),
        len(np_data.get("uninterrupted_text_walls_gt_180", [])),
    )
    axis1_auto = round(s_11 + s_12 + s_13 + s_14, 2)

    # Axe 2 — Rétention (automatisé = 1,8 / 3,5 pts ; 1,7 pt accroches + exactitude = revue éditoriale)
    s_21 = _score_anchor_density(anchors_per_page)
    s_22 = _score_format_variety(anchors.get("distinct_anchor_types", 0))
    axis2_auto = round(s_21 + s_22, 2)

    # Axe 3 — Finition technique PDF/HTML (automatisé = 0,8 / 3,0 pts ; 2,2 pts couverture/DA/visuels = inspection PNG)
    assets_ok = html_data.get("assets", {}).get("all_valid", False)
    sparse_cnt = pdf_data.get("sparse_pages_count", 0)
    overflow_cnt = pdf_data.get("overflow_pages_count", 0)
    non_letter = len(pdf_data.get("non_letter_pages", []))
    html_pages = html_data.get("page_count_html", 0)
    pdf_pages = pdf_data.get("page_count_pdf", 0)
    page_sync_ok = (html_pages == 0 or pdf_pages == 0 or html_pages == pdf_pages)

    dollar_chk = v2.get("dollar_integrity", {})
    toc_chk = v2.get("sommaire_truncation", html_data.get("sommaire_truncation", {}))
    dom_chk = v2.get("dom_occupancy", {})

    dollar_failed = bool(dollar_chk.get("checked") and not dollar_chk.get("passed", True))
    toc_failed = bool(toc_chk.get("sommaire_found") and not toc_chk.get("passed", True))
    dom_under = int(dom_chk.get("underfilled_pages_count", 0) or 0)
    dom_crit_65 = int(dom_chk.get("critically_underfilled_lt_65_count", 0) or 0)

    s_34 = 0.80
    if not assets_ok:
        s_34 -= 0.40
    if overflow_cnt > 0:
        s_34 -= 0.30
    if sparse_cnt > 0:
        s_34 -= min(0.30, 0.15 * sparse_cnt)
    if non_letter > 0:
        s_34 -= 0.10
    if not page_sync_ok:
        s_34 -= 0.15
    if dollar_failed:
        s_34 -= 0.35
    if toc_failed:
        s_34 -= 0.15
    if dom_crit_65 > 0:
        s_34 -= 0.20
    elif dom_under > 0:
        s_34 -= 0.10
    s_34 = round(max(0.0, s_34), 2)

    # Drapeaux de plafonnement automatisés (règle <= 8,0/10)
    cap_triggers: list[str] = []
    if not assets_ok:
        cap_triggers.append("Actif(s) image/SVG manquant(s) ou corrompu(s)")
    if overflow_cnt > 0:
        cap_triggers.append(f"Débordement/texte hors cadre détecté sur {overflow_cnt} page(s) PDF")
    if sparse_cnt > 0:
        cap_triggers.append(f"{sparse_cnt} page(s) quasi vide(s) (< 40 mots hors couverture/visuel plein)")
    if not page_sync_ok:
        cap_triggers.append(f"Désynchronisation nb pages HTML ({html_pages}) vs PDF ({pdf_pages})")
    if dollar_failed:
        cap_triggers.append(
            f"Intégrité des signes '$' compromise : {dollar_chk.get('lost_dollar_count', 0)} signe(s) perdu(s) entre content/*.json et magazine.html"
        )
    if toc_failed:
        cap_triggers.append(
            f"Sommaire tronqué : {toc_chk.get('truncated_entries_count', 0)} résumé(s) terminé(s) par '...' / '…'"
        )
    if dom_crit_65 > 0:
        cap_triggers.append(
            f"{dom_crit_65} page(s) intérieure(s) à moitié vide(s) (< 65 % d'occupation DOM)"
        )

    # Note automatisée projetée sur 10 (en supposant plein score sur la portion manuelle à vérifier)
    auto_measured_max = 3.0 + 1.8 + 0.8  # 5,6 pts automatisés
    auto_measured_got = round(axis1_auto + axis2_auto + s_34, 2)
    auto_ratio_10 = round((auto_measured_got / auto_measured_max) * 10.0, 2)
    capped_auto_10 = min(auto_ratio_10, 8.0) if cap_triggers else auto_ratio_10

    return {
        "page_count_reference": page_count,
        "anchors_per_page": anchors_per_page,
        "axis1_readability_auto": {
            "score": axis1_auto,
            "max_auto": 3.0,
            "max_total_axis": 3.5,
            "breakdown": {
                "1.1_sentence_length": s_11,
                "1.2_kandel_moles": s_12,
                "1.3_paragraph_length": s_13,
                "1.4_text_walls": s_14,
                "1.5_acronyms_manual_max": 0.5,
            },
        },
        "axis2_retention_auto": {
            "score": axis2_auto,
            "max_auto": 1.8,
            "max_total_axis": 3.5,
            "breakdown": {
                "2.1_anchor_density": s_21,
                "2.2_format_variety": s_22,
                "2.3_hooks_manual_max": 0.7,
                "2.4_factual_accuracy_manual_max": 1.0,
            },
        },
        "axis3_visual_auto": {
            "score": s_34,
            "max_auto": 0.8,
            "max_total_axis": 3.0,
            "breakdown": {
                "3.1_cover_manual_max": 0.7,
                "3.2_art_direction_manual_max": 0.7,
                "3.3_custom_visuals_manual_max": 0.8,
                "3.4_technical_finish_auto": s_34,
            },
        },
        "automated_subtotal": {"score": auto_measured_got, "max": auto_measured_max},
        "automated_index_on_10": auto_ratio_10,
        "automated_index_after_caps_on_10": capped_auto_10,
        "cap_triggered": len(cap_triggers) > 0,
        "cap_triggers": cap_triggers,
    }


# ---------------------------------------------------------------------------
# 5. Génération du rapport Markdown (metrics.md)
# ---------------------------------------------------------------------------

def render_markdown_report(report: dict[str, Any]) -> str:
    vdir = report["version_dir"]
    html_d = report["html"]
    pdf_d = report["pdf"]
    sc = report["scores"]
    read = html_d.get("readability", {})
    np_d = html_d.get("narrative_paragraphs", {})
    anc = html_d.get("anchors", {})
    ast = html_d.get("assets", {})

    def badge(ok: bool) -> str:
        return "OK" if ok else "À CORRIGER"

    lines = [
        f"# Rapport de métriques — `{vdir}`",
        "",
        f"- **Pages PDF / HTML** : {pdf_d.get('page_count_pdf', 'N/A')} PDF / {html_d.get('page_count_html', 'N/A')} HTML",
        f"- **Mots totaux** : {pdf_d.get('total_words_pdf', 'N/A')} (PDF, moy. {pdf_d.get('avg_words_per_page', 0)} mots/page) · {html_d.get('total_words_html', 'N/A')} (HTML visible)",
        f"- **Score automatisé brut** : **{sc['automated_subtotal']['score']} / {sc['automated_subtotal']['max']}** (indice **{sc['automated_index_on_10']} / 10** ; après plafonnements : **{sc['automated_index_after_caps_on_10']} / 10**)",
        f"- **Plafonnement automatique actif** : **{'OUI — ' + ' ; '.join(sc['cap_triggers']) if sc['cap_triggered'] else 'NON (0 blocage technique)'}**",
        "",
        "## 1. Lisibilité (Axe 1 — portion automatisée : "
        f"{sc['axis1_readability_auto']['score']} / {sc['axis1_readability_auto']['max_auto']} pts)",
        "",
        "| Indicateur | Mesure | Cible (`METRICS.md`) | Statut |",
        "| --- | :---: | :---: | :---: |",
        f"| Longueur moyenne des phrases | **{read.get('avg_sentence_words', 0)} mots** ({read.get('sentence_count', 0)} phrases ; {read.get('pct_sentences_gt_30_words', 0)} % > 30 mots) | 14–20 mots | {badge(14.0 <= read.get('avg_sentence_words', 0) <= 20.0)} |",
        f"| Score Kandel-Moles français | **{read.get('kandel_moles_score', 0)}** ({read.get('syllables_per_100_words', 0)} syl./100 mots) | ≥ 50 | {badge(read.get('kandel_moles_score', 0) >= 50.0)} |",
        f"| Longueur moyenne des paragraphes | **{np_d.get('avg_words', 0)} mots** (max {np_d.get('max_words', 0)} ; {np_d.get('count', 0)} paragraphes) | ≤ 75 mots | {badge(0 < np_d.get('avg_words', 0) <= 75.0)} |",
        f"| Paragraphes uniques > 180 mots | **{len(np_d.get('single_paragraphs_gt_180', []))}** | 0 | {badge(len(np_d.get('single_paragraphs_gt_180', [])) == 0)} |",
        f"| Blocs narratifs continus > 180 mots sans respiration | **{len(np_d.get('uninterrupted_text_walls_gt_180', []))}** | 0 | {badge(len(np_d.get('uninterrupted_text_walls_gt_180', [])) == 0)} |",
        "",
    ]

    if np_d.get("uninterrupted_text_walls_gt_180"):
        lines.append("**Murs de texte détectés (> 180 mots sans respiration) :**")
        for w in np_d["uninterrupted_text_walls_gt_180"][:10]:
            lines.append(f"- Page {w['page']} : {w['words']} mots ({w['paragraphs']} paragraphes) — « {w['preview']}… »")
        lines.append("")

    lines.extend([
        "## 2. Rétention et ancrages (Axe 2 — portion automatisée : "
        f"{sc['axis2_retention_auto']['score']} / {sc['axis2_retention_auto']['max_auto']} pts)",
        "",
        "| Type d'ancrage | Nombre |",
        "| --- | :---: |",
        f"| Exergues (`pullquote`) | {anc.get('pullquotes', 0)} |",
        f"| Bandeaux chiffres-chocs (`stat_strip`) | {anc.get('stat_strips', 0)} |",
        f"| Encadrés (`sidebar`) | {anc.get('sidebars', 0)} |",
        f"| Boîtes À retenir (`takeaway_box`) | {anc.get('takeaway_boxes', 0)} |",
        f"| Frises / chronologies (`timeline`) | {anc.get('timelines', 0)} |",
        f"| Tableaux synthétiques (`table_card`) | {anc.get('tables', 0)} |",
        f"| Illustrations (`PNG/JPG`) | {anc.get('illustrations', 0)} |",
        f"| Infographies vectorielles (`SVG`) | {anc.get('svgs', 0)} |",
        f"| **Total ancrages** | **{anc.get('total_anchors', 0)}** ({anc.get('distinct_anchor_types', 0)} catégories distinctes) |",
        f"| **Densité d'ancrages / page** | **{sc['anchors_per_page']} / page** (cible ≥ 1,2 — {badge(sc['anchors_per_page'] >= 1.2)}) |",
        "",
        "## 3. Finition PDF/HTML et actifs (Axe 3 — portion automatisée : "
        f"{sc['axis3_visual_auto']['score']} / {sc['axis3_visual_auto']['max_auto']} pts)",
        "",
        "| Contrôle technique | Résultat | Cible | Statut |",
        "| --- | :---: | :---: | :---: |",
        f"| Synchronisation pages HTML vs PDF | {html_d.get('page_count_html', 0)} vs {pdf_d.get('page_count_pdf', 0)} | Identique | {badge(html_d.get('page_count_html', 0) == pdf_d.get('page_count_pdf', 0))} |",
        f"| Format US Letter (612 × 792 pt) | {len(pdf_d.get('non_letter_pages', []))} page(s) hors format | 0 | {badge(len(pdf_d.get('non_letter_pages', [])) == 0)} |",
        f"| Débordements / texte hors cadre PDF | {pdf_d.get('overflow_pages_count', 0)} page(s) | 0 | {badge(pdf_d.get('overflow_pages_count', 0) == 0)} |",
        f"| Pages quasi vides (< 40 mots hors couverture/visuel plein) | {pdf_d.get('sparse_pages_count', 0)} page(s) | 0 | {badge(pdf_d.get('sparse_pages_count', 0) == 0)} |",
        f"| Blanc tournant moyen (pages intérieures) | {pdf_d.get('avg_interior_open_whitespace_pct', 0)} % | 25–35 % | {badge(20.0 <= pdf_d.get('avg_interior_open_whitespace_pct', 0) <= 45.0)} |",
        f"| Actifs images/SVG chargés et valides | {ast.get('total_checked', 0)} vérifiés ({ast.get('missing_count', 0)} manquants, {ast.get('broken_count', 0)} brisés) | 100 % valides | {badge(ast.get('all_valid', False))} |",
        "",
    ])

    if pdf_d.get("sparse_pages"):
        lines.append("**Pages quasi vides détectées :**")
        for sp in pdf_d["sparse_pages"]:
            lines.append(f"- Page {sp['page']} : {sp['words']} mots (couverture image max : {int(sp['max_image_coverage']*100)} %)")
        lines.append("")

    if pdf_d.get("overflow_pages"):
        lines.append("**Débordements PDF détectés :**")
        for ov in pdf_d["overflow_pages"]:
            lines.append(f"- Page {ov['page']} : {ov['clipped_blocks_count']} bloc(s) hors cadre")
        lines.append("")

    if ast.get("missing") or ast.get("broken"):
        lines.append("**Actifs manquants ou brisés :**")
        for m in ast.get("missing", []):
            lines.append(f"- Manquant : `{m}`")
        for b in ast.get("broken", []):
            lines.append(f"- Brisé : `{b['src']}` ({b['error']})")
        lines.append("")

    # Section 4 — Contrôles qualité v2 (intégrité $, Sommaire, acronymes nus, occupation DOM)
    v2 = report.get("v2_checks", {})
    if v2:
        dol = v2.get("dollar_integrity", {})
        toc = v2.get("sommaire_truncation", {})
        acr = v2.get("bare_acronyms", {})
        dom = v2.get("dom_occupancy", {})

        dol_val = (
            f"{dol.get('lost_dollar_count', 0)} perdu(s) ({dol.get('json_dollar_count', 0)} JSON → {dol.get('html_dollar_count', 0)} HTML)"
            if dol.get("checked")
            else "Non vérifié (pas de `content/part*.json`)"
        )
        toc_val = (
            f"{toc.get('truncated_entries_count', 0)} / {toc.get('entries_checked', 0)} entrée(s) tronquée(s)"
            if toc.get("sommaire_found")
            else "Sommaire non détecté"
        )
        acr_val = (
            f"{acr.get('flagged_paragraphs_count', 0)} paragraphe(s) > {acr.get('threshold_per_paragraph', 5)} sigles nus "
            f"(max {acr.get('max_bare_acronyms_in_paragraph', 0)} ; {acr.get('total_bare_acronyms_distinct', 0)} distincts)"
        )
        dom_val = (
            f"{dom.get('underfilled_pages_count', 0)} page(s) < {dom.get('threshold_pct', 78.0):.0f} % "
            f"(min {dom.get('min_interior_occupancy_pct')} %, moy. {dom.get('avg_interior_occupancy_pct')} %)"
            if dom.get("layout_check_present")
            else "Non vérifié (`layout_check.json` absent)"
        )

        lines.extend([
            "## 4. Contrôles qualité automatisés (`v2`)",
            "",
            "| Contrôle `v2` | Mesure | Cible | Statut |",
            "| --- | :---: | :---: | :---: |",
            f"| (a) Intégrité des signes `$` (JSON → HTML) | {dol_val} | 0 `$` perdu | {badge(dol.get('passed', True))} |",
            f"| (b) Troncature `...` / `…` au Sommaire | {toc_val} | 0 troncature | {badge(toc.get('passed', True))} |",
            f"| (c) Densité d'acronymes nus par paragraphe narratif | {acr_val} | 0 paragraphe > 5 nus | {badge(acr.get('passed', True))} |",
            f"| (d) Occupation DOM minimale (pages intérieures) | {dom_val} | 0 page < 78 % | {badge(dom.get('passed', True))} |",
            "",
        ])

        if dol.get("lost_expressions"):
            lines.append("**Expressions monétaires `$` perdues ou sous-représentées dans `magazine.html` :**")
            for le in dol["lost_expressions"]:
                lines.append(f"- `{le['expression']}` : {le['json_count']} dans JSON vs {le['html_count']} dans HTML (Δ −{le['missing_delta']})")
            lines.append("")

        if toc.get("truncated_entries"):
            lines.append("**Entrées tronquées détectées au Sommaire :**")
            for te in toc["truncated_entries"][:15]:
                lines.append(f"- « {te} »")
            lines.append("")

        if acr.get("flagged_paragraphs"):
            lines.append("**Paragraphes narratifs dépassant 5 sigles nus :**")
            for fp in acr["flagged_paragraphs"][:15]:
                lines.append(f"- Page {fp['page']:02d} ({fp['count']} sigles nus : `{', '.join(fp['acronyms'])}`) — « {fp['preview']}… »")
            lines.append("")

        if dom.get("underfilled_pages"):
            lines.append("**Pages intérieures sous le seuil d'occupation DOM de 78 % (`layout_check.json`) :**")
            for up in dom["underfilled_pages"]:
                lines.append(f"- Page {up['page']:02d} (`{up['article_id']}`) : **{up['occupancy_pct']} %** ({up.get('used_h')}/{up.get('avail_h')} px)")
            lines.append("")

    if pdf_d.get("pages"):
        lines.extend([
            "## 5. Distribution page par page (PDF)",
            "",
            "| Page | Mots | Images | Dessins | Blanc tournant est. | Remarque |",
            "| :---: | :---: | :---: | :---: | :---: | --- |",
        ])
        for p in pdf_d["pages"]:
            rem = []
            if p["page"] == 1:
                rem.append("Couverture")
            elif p["is_cover_or_full_visual"]:
                rem.append("Visuel plein")
            if p["is_sparse"]:
                rem.append("SPARSE (<40 mots)")
            if p["clipped_text_blocks"] > 0:
                rem.append(f"OVERFLOW ({p['clipped_text_blocks']})")
            lines.append(
                f"| {p['page']:02d} | {p['words']} | {p['images_count']} | {p['drawings_count']} | {p['open_whitespace_pct']} % | {', '.join(rem) or '—'} |"
            )
        lines.append("")

    lines.append(
        "> *Rappel : ce rapport couvre les critères automatisables (`5,6 / 10`). "
        "La note officielle finale intègre l'évaluation éditoriale (acronymes, accroches, exactitude factuelle) "
        "et l'inspection visuelle directe des PNG (couverture, direction artistique, lisibilité des SVG).*"
    )
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# 6. Point d'entrée CLI
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Calcule les métriques qualité d'une version du magazine.")
    ap.add_argument("version_dir", help="Dossier de version contenant magazine.html et magazine.pdf (ex. magazine/v1)")
    ap.add_argument("--html", default=None, help="Chemin optionnel vers magazine.html")
    ap.add_argument("--pdf", default=None, help="Chemin optionnel vers magazine.pdf")
    ap.add_argument("--out-dir", default=None, help="Dossier de sortie optionnel pour metrics.json/md (défaut: version_dir)")
    args = ap.parse_args(argv)

    vdir = Path(args.version_dir).resolve()
    if not vdir.exists():
        print(f"Erreur : dossier introuvable : {vdir}", file=sys.stderr)
        return 2

    out_dir = Path(args.out_dir).resolve() if args.out_dir else vdir
    out_dir.mkdir(parents=True, exist_ok=True)

    html_path = Path(args.html).resolve() if args.html else vdir / "magazine.html"
    pdf_path = Path(args.pdf).resolve() if args.pdf else vdir / "magazine.pdf"

    warnings: list[str] = []
    if html_path.exists():
        html_data = analyze_html(html_path)
    else:
        warnings.append(f"Fichier HTML introuvable : {html_path}")
        html_data = {
            "html_exists": False,
            "page_count_html": 0,
            "total_words_html": 0,
            "narrative_paragraphs": {},
            "readability": {},
            "bare_acronyms": {"threshold_per_paragraph": 5, "paragraphs_analyzed": 0, "flagged_paragraphs_count": 0, "flagged_paragraphs": [], "passed": True},
            "sommaire_truncation": {"sommaire_found": False, "entries_checked": 0, "truncated_entries_count": 0, "truncated_entries": [], "passed": True},
            "anchors": {},
            "assets": {"all_valid": False},
        }

    if pdf_path.exists():
        pdf_data = analyze_pdf(pdf_path)
    else:
        warnings.append(f"Fichier PDF introuvable : {pdf_path}")
        pdf_data = {"pdf_exists": False, "page_count_pdf": 0, "total_words_pdf": 0, "sparse_pages_count": 0, "overflow_pages_count": 0, "non_letter_pages": [], "pages": []}

    # Contrôles automatisés v2
    dollar_check = check_dollar_integrity(vdir, html_path)
    dom_occ_check = check_dom_occupancy(vdir, threshold_pct=78.0)
    sommaire_check = html_data.get("sommaire_truncation", {"sommaire_found": False, "truncated_entries_count": 0, "passed": True})
    bare_acronyms_check = html_data.get("bare_acronyms", {"flagged_paragraphs_count": 0, "passed": True})

    if dollar_check.get("checked") and not dollar_check.get("passed"):
        warnings.append(f"Signes '$' perdus entre content/part*.json et magazine.html : {dollar_check['lost_dollar_count']}")
    if sommaire_check.get("sommaire_found") and not sommaire_check.get("passed"):
        warnings.append(f"Troncatures détectées au Sommaire : {sommaire_check['truncated_entries_count']} entrée(s)")
    if not bare_acronyms_check.get("passed", True):
        warnings.append(f"Densité d'acronymes nus (> 5/paragraphe) : {bare_acronyms_check['flagged_paragraphs_count']} paragraphe(s) signalé(s)")
    if dom_occ_check.get("layout_check_present") and not dom_occ_check.get("passed", True):
        warnings.append(f"Occupation DOM intérieure < 78 % : {dom_occ_check['underfilled_pages_count']} page(s) signalée(s)")

    v2_checks = {
        "dollar_integrity": dollar_check,
        "sommaire_truncation": sommaire_check,
        "bare_acronyms": bare_acronyms_check,
        "dom_occupancy": dom_occ_check,
    }

    scores = compute_scores(html_data, pdf_data, v2_checks=v2_checks)
    report = {
        "version_dir": str(vdir),
        "warnings": warnings,
        "scores": scores,
        "v2_checks": v2_checks,
        "html": html_data,
        "pdf": pdf_data,
    }

    out_json = out_dir / "metrics.json"
    out_md = out_dir / "metrics.md"
    out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    out_md.write_text(render_markdown_report(report), encoding="utf-8")

    # Résumé console concis
    read = html_data.get("readability", {})
    np_d = html_data.get("narrative_paragraphs", {})
    print(f"=== score_metrics.py : {vdir.name} ===")
    print(f"Pages : {pdf_data.get('page_count_pdf', 0)} PDF / {html_data.get('page_count_html', 0)} HTML | Mots PDF : {pdf_data.get('total_words_pdf', 0)}")
    print(f"Lisibilité : {read.get('avg_sentence_words', 0)} mots/phrase | Kandel-Moles = {read.get('kandel_moles_score', 0)} | Moy. paragraphe = {np_d.get('avg_words', 0)} mots | Murs >180m = {len(np_d.get('uninterrupted_text_walls_gt_180', []))}")
    print(f"Ancrages : {html_data.get('anchors', {}).get('total_anchors', 0)} total ({scores['anchors_per_page']}/page) | Actifs valides : {html_data.get('assets', {}).get('all_valid', False)}")
    print(f"PDF : sparse={pdf_data.get('sparse_pages_count', 0)} | overflow={pdf_data.get('overflow_pages_count', 0)} | blanc tournant={pdf_data.get('avg_interior_open_whitespace_pct', 0)} %")
    print(
        f"Contrôles v2 : $_perdus={dollar_check.get('lost_dollar_count', 0)} | "
        f"toc_tronques={sommaire_check.get('truncated_entries_count', 0)} | "
        f"paras_>5_sigles={bare_acronyms_check.get('flagged_paragraphs_count', 0)} | "
        f"dom_<78%={dom_occ_check.get('underfilled_pages_count', 0)}"
    )
    print(f"Indice automatisé : {scores['automated_index_on_10']}/10 (après plafonds : {scores['automated_index_after_caps_on_10']}/10) | Cap={scores['cap_triggered']}")
    print(f"Écrit : {out_json} et {out_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
