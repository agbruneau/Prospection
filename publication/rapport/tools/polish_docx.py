#!/usr/bin/env python3
"""
polish_docx.py — Révision OOXML déterministe de mise en page pour publication
=============================================================================
Copie le rapport source intact vers publication/rapport/ et applique des
correctifs OOXML strictement typographiques et de mise en page (harmonisés
avec le magazine HORIZON AGENTIQUE), sans altérer un seul mot, chiffre,
tableau, figure, référence ou annexe du contenu vérifié.
"""

from __future__ import annotations

import copy
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(r"c:\Github\Prospection")
SRC_DOCX = ROOT / "Interoperabilite_Automatisation_Agentique_Services_Financiers_2027_2031.docx"
OUT_DOCX = ROOT / "publication" / "rapport" / "Interoperabilite_Automatisation_Agentique_Services_Financiers_2027_2031.docx"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = f"{{{W_NS}}}"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
R = f"{{{R_NS}}}"
XML_NS = "http://www.w3.org/XML/1998/namespace"
XML = f"{{{XML_NS}}}"
NS = {"w": W_NS, "r": R_NS}

# Palette éditoriale HORIZON AGENTIQUE
NAVY = "0D1B2A"        # Marine profond (titres, en-têtes tableaux, règles fortes)
TEAL = "1D6F78"        # Sarcelle ardoise (accents analytiques, liens, citations, Titre3)
COPPER = "C84B31"      # Cuivre vermillon (filets éditoriaux, accents d'alerte)
COPPER_DARK = "9E341F" # Cuivre foncé (titres encadrés alerte)
GOLD = "D4A24C"        # Or champagne (citations/liens dans en-têtes sombres #0D1B2A)
SAND = "F4F1EA"        # Zébrage tableaux & fond encadrés analytiques
IVORY = "FAF8F4"       # Texte clair sur fond marine & fond carte titre
TEAL_TINT = "EAF3F4"   # Fond encadrés prospectifs
TEAL_RULE = "BBD8DC"   # Filet encadrés prospectifs
COPPER_TINT = "FBF1ED" # Fond encadrés alerte
COPPER_RULE = "E8C6BC" # Filet encadrés alerte
EQ_TINT = "F9F7F3"     # Fond très doux pour équations
TEXT_MAIN = "1F242D"   # Anthracite profond (corps)
MUTED = "5A6472"       # Gris sourd (en-têtes, métadonnées, sources)
HAIRLINE = "DDD5C7"    # Filets subtils (tableaux, en-têtes/pieds)

# Standard OOXML schema child ordering
PPR_ORDER = [
    "pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr",
    "widowControl", "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs",
    "suppressAutoHyphens", "kinsoku", "wordWrap", "overflowPunct",
    "topLinePunct", "autoSpaceDE", "autoSpaceDN", "bidi", "adjustRightInd",
    "snapToGrid", "spacing", "ind", "contextualSpacing", "mirrorIndents",
    "suppressOverlap", "jc", "textDirection", "textAlignment",
    "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr", "sectPr",
    "pPrChange",
]

RPR_ORDER = [
    "rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps", "smallCaps",
    "strike", "dstrike", "outline", "shadow", "emboss", "imprint",
    "noProof", "snapToGrid", "vanish", "webHidden", "color", "spacing",
    "w", "kern", "position", "sz", "szCs", "highlight", "u", "effect",
    "bdr", "shd", "fitText", "vertAlign", "rtl", "cs", "em", "lang",
    "eastAsianLayout", "specVanish", "oMath", "rPrChange",
]

TBLPR_ORDER = [
    "tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
    "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd",
    "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption",
    "tblDescription", "tblPrChange",
]

TRPR_ORDER = [
    "cnfStyle", "divId", "gridBefore", "gridAfter", "wBefore", "wAfter",
    "cantSplit", "trHeight", "tblHeader", "tblCellSpacing", "jc", "hidden",
    "ins", "del", "trPrChange",
]

TCPR_ORDER = [
    "cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd",
    "noWrap", "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark",
    "headers", "cellIns", "cellDel", "cellMerge", "tcPrChange",
]

SECTPR_ORDER = [
    "headerReference", "footerReference", "footnotePr", "endnotePr", "type",
    "pgSz", "pgMar", "paperSrc", "pgBorders", "lnNumType", "pgNumType",
    "cols", "formProt", "vAlign", "noEndnote", "titlePg", "textDirection",
    "bidi", "rtlGutter", "docGrid", "printerSettings", "sectPrChange",
]

# Register standard OOXML namespaces so ET does not invent ns0/ns1 prefixes
KNOWN_NS = {
    "wpc": "http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas",
    "cx": "http://schemas.microsoft.com/office/drawing/2014/chartex",
    "cx1": "http://schemas.microsoft.com/office/drawing/2015/9/8/chartex",
    "cx2": "http://schemas.microsoft.com/office/drawing/2015/10/21/chartex",
    "cx3": "http://schemas.microsoft.com/office/drawing/2016/5/9/chartex",
    "cx4": "http://schemas.microsoft.com/office/drawing/2016/5/10/chartex",
    "cx5": "http://schemas.microsoft.com/office/drawing/2016/5/11/chartex",
    "cx6": "http://schemas.microsoft.com/office/drawing/2016/5/12/chartex",
    "cx7": "http://schemas.microsoft.com/office/drawing/2016/5/13/chartex",
    "cx8": "http://schemas.microsoft.com/office/drawing/2016/5/14/chartex",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "aink": "http://schemas.microsoft.com/office/drawing/2016/ink",
    "am3d": "http://schemas.microsoft.com/office/drawing/2017/model3d",
    "o": "urn:schemas-microsoft-com:office:office",
    "oel": "http://schemas.microsoft.com/office/2019/extlst",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "v": "urn:schemas-microsoft-com:vml",
    "wp14": "http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "w10": "urn:schemas-microsoft-com:office:word",
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
    "w15": "http://schemas.microsoft.com/office/word/2012/wordml",
    "w16cex": "http://schemas.microsoft.com/office/word/2018/wordml/cex",
    "w16cid": "http://schemas.microsoft.com/office/word/2016/wordml/cid",
    "w16": "http://schemas.microsoft.com/office/word/2018/wordml",
    "w16du": "http://schemas.microsoft.com/office/word/2023/wordml/word16du",
    "w16sdtdh": "http://schemas.microsoft.com/office/word/2020/wordml/sdtdatahash",
    "w16sdtfl": "http://schemas.microsoft.com/office/word/2024/wordml/sdtformatlock",
    "w16se": "http://schemas.microsoft.com/office/word/2015/wordml/symex",
    "wpg": "http://schemas.microsoft.com/office/word/2010/wordprocessingGroup",
    "wpi": "http://schemas.microsoft.com/office/word/2010/wordprocessingInk",
    "wne": "http://schemas.microsoft.com/office/word/2006/wordml",
    "wps": "http://schemas.microsoft.com/office/word/2010/wordprocessingShape",
    "sl": "http://schemas.openxmlformats.org/schemaLibrary/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
}
for _pfx, _uri in KNOWN_NS.items():
    ET.register_namespace(_pfx, _uri)


def serialize_preserving_root_ns(root: ET.Element, original_bytes: bytes) -> bytes:
    """Serialize ElementTree XML while preserving all original root xmlns/mc attrs
    AND merging any xmlns:* prefixes hoisted to the root by ElementTree."""
    orig_text = original_bytes.decode("utf-8")
    m_orig = re.search(r"<([a-zA-Z0-9_]+:[a-zA-Z0-9_]+)(\s+[^>]*)?>", orig_text)

    out = ET.tostring(root, encoding="unicode")
    m_out = re.match(r"<([a-zA-Z0-9_]+:[a-zA-Z0-9_]+)(\s+[^>]*)?>", out)
    if m_orig and m_out:
        orig_attrs = m_orig.group(2) or ""
        out_attrs = m_out.group(2) or ""
        existing_names = set(re.findall(r'xmlns:([a-zA-Z0-9_]+)=', orig_attrs))
        extra_ns = []
        for m in re.finditer(r'xmlns:([a-zA-Z0-9_]+)="[^"]*"', out_attrs):
            if m.group(1) not in existing_names:
                extra_ns.append(m.group(0))
                existing_names.add(m.group(1))
        merged_open = f"<{m_orig.group(1)}{orig_attrs}" + ((" " + " ".join(extra_ns)) if extra_ns else "") + ">"
        out = merged_open + out[m_out.end():]
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n' + out).encode("utf-8")


def local_name(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def sort_children(parent: ET.Element, order: list[str]) -> None:
    rank = {name: i for i, name in enumerate(order)}
    children = list(parent)
    children.sort(key=lambda el: rank.get(local_name(el.tag), 999))
    for ch in list(parent):
        parent.remove(ch)
    for ch in children:
        parent.append(ch)


def ensure_child(parent: ET.Element, tag_local: str, order: list[str] | None = None) -> ET.Element:
    el = parent.find(W + tag_local)
    if el is None:
        el = ET.SubElement(parent, W + tag_local)
        if order is not None:
            sort_children(parent, order)
    return el


def set_flag(parent: ET.Element, tag_local: str, order: list[str], enabled: bool = True) -> None:
    el = parent.find(W + tag_local)
    if enabled:
        if el is None:
            ET.SubElement(parent, W + tag_local)
        else:
            el.attrib.pop(W + "val", None)
    else:
        if el is not None:
            parent.remove(el)
    sort_children(parent, order)


def set_val_attr(parent: ET.Element, tag_local: str, val: str, order: list[str]) -> ET.Element:
    el = ensure_child(parent, tag_local, order)
    el.attrib[W + "val"] = val
    return el


def get_p_text(p: ET.Element) -> str:
    return "".join(t.text or "" for t in p.findall(".//w:t", NS))


def get_p_style(p: ET.Element) -> str | None:
    ps = p.find("w:pPr/w:pStyle", NS)
    return ps.attrib.get(W + "val") if ps is not None else None


def make_border(side: str, val: str, sz: str | None = None, color: str | None = None, space: str = "0") -> ET.Element:
    el = ET.Element(W + side)
    el.attrib[W + "val"] = val
    if val != "none":
        if sz is not None:
            el.attrib[W + "sz"] = sz
        el.attrib[W + "space"] = space
        if color is not None:
            el.attrib[W + "color"] = color
    return el


def set_rfonts(rpr: ET.Element, font_name: str) -> None:
    rf = ensure_child(rpr, "rFonts", RPR_ORDER)
    rf.attrib.clear()
    rf.attrib[W + "ascii"] = font_name
    rf.attrib[W + "hAnsi"] = font_name
    rf.attrib[W + "eastAsia"] = font_name
    rf.attrib[W + "cs"] = font_name
    sort_children(rpr, RPR_ORDER)


def polish_settings(raw_bytes: bytes) -> bytes:
    root = ET.fromstring(raw_bytes)

    # 1. Remove updateFields so Word COM and users never stall on modal dialog
    for uf in list(root.findall("w:updateFields", NS)):
        root.remove(uf)

    # 2. Ensure French automatic hyphenation parameters
    if root.find("w:autoHyphenation", NS) is None:
        ET.SubElement(root, W + "autoHyphenation")

    hz = root.find("w:hyphenationZone", NS)
    if hz is None:
        hz = ET.Element(W + "hyphenationZone")
        # insert right after autoHyphenation
        idx = list(root).index(root.find("w:autoHyphenation", NS)) + 1
        root.insert(idx, hz)
    hz.attrib[W + "val"] = "360"  # 0.25 in

    chl = root.find("w:consecutiveHyphenLimit", NS)
    if chl is None:
        chl = ET.Element(W + "consecutiveHyphenLimit")
        idx = list(root).index(hz) + 1
        root.insert(idx, chl)
    chl.attrib[W + "val"] = "2"

    if root.find("w:doNotHyphenateCaps", NS) is None:
        dnhc = ET.Element(W + "doNotHyphenateCaps")
        idx = list(root).index(chl) + 1
        root.insert(idx, dnhc)

    # 3. Set themeFontLang to fr-CA
    tfl = root.find("w:themeFontLang", NS)
    if tfl is not None:
        tfl.attrib[W + "val"] = "fr-CA"
        tfl.attrib[W + "eastAsia"] = "fr-CA"
    else:
        tfl = ET.SubElement(root, W + "themeFontLang")
        tfl.attrib[W + "val"] = "fr-CA"

    # 4. Upgrade compatibilityMode to 15 (modern Word layout engine)
    compat = root.find("w:compat", NS)
    if compat is not None:
        for cs in compat.findall("w:compatSetting", NS):
            if cs.attrib.get(W + "name") == "compatibilityMode":
                cs.attrib[W + "val"] = "15"

    return serialize_preserving_root_ns(root, raw_bytes)


def polish_styles(raw_bytes: bytes) -> bytes:
    root = ET.fromstring(raw_bytes)

    # 1. docDefaults: fr-CA, Cambria 10pt, widowControl
    dd = root.find("w:docDefaults", NS)
    if dd is not None:
        rprd = dd.find("w:rPrDefault/w:rPr", NS)
        if rprd is not None:
            lang = ensure_child(rprd, "lang", RPR_ORDER)
            lang.attrib[W + "val"] = "fr-CA"
            lang.attrib[W + "eastAsia"] = "fr-CA"
            sort_children(rprd, RPR_ORDER)
        pprd = dd.find("w:pPrDefault/w:pPr", NS)
        if pprd is not None:
            set_flag(pprd, "widowControl", PPR_ORDER, True)

    styles_by_id = {st.attrib.get(W + "styleId"): st for st in root.findall("w:style", NS)}

    # 2. Normal: justified body text, Cambria 10pt, anthracite #1F242D, widowControl, fr-CA
    if "Normal" in styles_by_id:
        st = styles_by_id["Normal"]
        ppr = ensure_child(st, "pPr")
        set_flag(ppr, "widowControl", PPR_ORDER, True)
        sp = ensure_child(ppr, "spacing", PPR_ORDER)
        sp.attrib[W + "after"] = "110"
        sp.attrib[W + "line"] = "276"
        sp.attrib[W + "lineRule"] = "auto"
        set_val_attr(ppr, "jc", "both", PPR_ORDER)
        sort_children(ppr, PPR_ORDER)

        rpr = ensure_child(st, "rPr")
        set_rfonts(rpr, "Cambria")
        set_val_attr(rpr, "color", TEXT_MAIN, RPR_ORDER)
        set_val_attr(rpr, "sz", "20", RPR_ORDER)
        set_val_attr(rpr, "szCs", "20", RPR_ORDER)
        lang = ensure_child(rpr, "lang", RPR_ORDER)
        lang.attrib[W + "val"] = "fr-CA"
        sort_children(rpr, RPR_ORDER)

    # 3. Titre1: Georgia 15pt bold #0D1B2A, copper bottom rule, pageBreakBefore, keepNext, keepLines
    if "Titre1" in styles_by_id:
        st = styles_by_id["Titre1"]
        ppr = ensure_child(st, "pPr")
        set_flag(ppr, "keepNext", PPR_ORDER, True)
        set_flag(ppr, "keepLines", PPR_ORDER, True)
        set_flag(ppr, "pageBreakBefore", PPR_ORDER, True)
        set_flag(ppr, "widowControl", PPR_ORDER, True)
        set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
        set_val_attr(ppr, "jc", "left", PPR_ORDER)
        sp = ensure_child(ppr, "spacing", PPR_ORDER)
        sp.attrib[W + "before"] = "120"
        sp.attrib[W + "after"] = "180"
        sp.attrib[W + "line"] = "264"
        sp.attrib[W + "lineRule"] = "auto"
        # Editorial copper bottom border under chapter titles
        pbdr = ensure_child(ppr, "pBdr", PPR_ORDER)
        pbdr.clear()
        pbdr.append(make_border("bottom", "single", sz="10", color=COPPER, space="6"))
        sort_children(ppr, PPR_ORDER)

        rpr = ensure_child(st, "rPr")
        set_rfonts(rpr, "Georgia")
        set_flag(rpr, "b", RPR_ORDER, True)
        set_flag(rpr, "bCs", RPR_ORDER, True)
        set_val_attr(rpr, "color", NAVY, RPR_ORDER)
        set_val_attr(rpr, "sz", "29", RPR_ORDER)  # 14.5 pt
        set_val_attr(rpr, "szCs", "29", RPR_ORDER)
        sort_children(rpr, RPR_ORDER)

    # 4. Titre2: Georgia 12pt bold #0D1B2A, keepNext, keepLines, left
    if "Titre2" in styles_by_id:
        st = styles_by_id["Titre2"]
        ppr = ensure_child(st, "pPr")
        set_flag(ppr, "keepNext", PPR_ORDER, True)
        set_flag(ppr, "keepLines", PPR_ORDER, True)
        set_flag(ppr, "widowControl", PPR_ORDER, True)
        set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
        set_val_attr(ppr, "jc", "left", PPR_ORDER)
        sp = ensure_child(ppr, "spacing", PPR_ORDER)
        sp.attrib[W + "before"] = "260"
        sp.attrib[W + "after"] = "100"
        sp.attrib[W + "line"] = "264"
        sp.attrib[W + "lineRule"] = "auto"
        sort_children(ppr, PPR_ORDER)

        rpr = ensure_child(st, "rPr")
        set_rfonts(rpr, "Georgia")
        set_flag(rpr, "b", RPR_ORDER, True)
        set_flag(rpr, "bCs", RPR_ORDER, True)
        set_val_attr(rpr, "color", NAVY, RPR_ORDER)
        set_val_attr(rpr, "sz", "24", RPR_ORDER)  # 12 pt
        set_val_attr(rpr, "szCs", "24", RPR_ORDER)
        sort_children(rpr, RPR_ORDER)

    # 5. Titre3: Georgia 10.5pt bold #1D6F78 (sarcelle), keepNext, keepLines, left
    if "Titre3" in styles_by_id:
        st = styles_by_id["Titre3"]
        ppr = ensure_child(st, "pPr")
        set_flag(ppr, "keepNext", PPR_ORDER, True)
        set_flag(ppr, "keepLines", PPR_ORDER, True)
        set_flag(ppr, "widowControl", PPR_ORDER, True)
        set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
        set_val_attr(ppr, "jc", "left", PPR_ORDER)
        sp = ensure_child(ppr, "spacing", PPR_ORDER)
        sp.attrib[W + "before"] = "190"
        sp.attrib[W + "after"] = "70"
        sp.attrib[W + "line"] = "264"
        sp.attrib[W + "lineRule"] = "auto"
        sort_children(ppr, PPR_ORDER)

        rpr = ensure_child(st, "rPr")
        set_rfonts(rpr, "Georgia")
        set_flag(rpr, "b", RPR_ORDER, True)
        set_flag(rpr, "bCs", RPR_ORDER, True)
        set_flag(rpr, "i", RPR_ORDER, False)
        set_val_attr(rpr, "color", TEAL, RPR_ORDER)
        set_val_attr(rpr, "sz", "21", RPR_ORDER)  # 10.5 pt
        set_val_attr(rpr, "szCs", "21", RPR_ORDER)
        sort_children(rpr, RPR_ORDER)

    # 6. ArxivFrontHeading (Table des matières, Liste des tableaux, Liste des figures)
    if "ArxivFrontHeading" in styles_by_id:
        st = styles_by_id["ArxivFrontHeading"]
        ppr = ensure_child(st, "pPr")
        set_flag(ppr, "keepNext", PPR_ORDER, True)
        set_flag(ppr, "keepLines", PPR_ORDER, True)
        set_flag(ppr, "widowControl", PPR_ORDER, True)
        set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
        set_val_attr(ppr, "jc", "left", PPR_ORDER)
        sp = ensure_child(ppr, "spacing", PPR_ORDER)
        sp.attrib[W + "before"] = "200"
        sp.attrib[W + "after"] = "120"
        pbdr = ensure_child(ppr, "pBdr", PPR_ORDER)
        pbdr.clear()
        pbdr.append(make_border("bottom", "single", sz="8", color=COPPER, space="4"))
        sort_children(ppr, PPR_ORDER)

        rpr = ensure_child(st, "rPr")
        set_rfonts(rpr, "Georgia")
        set_flag(rpr, "b", RPR_ORDER, True)
        set_val_attr(rpr, "color", NAVY, RPR_ORDER)
        set_val_attr(rpr, "sz", "26", RPR_ORDER)  # 13 pt
        sort_children(rpr, RPR_ORDER)

    # 7. Lgende (Captions): left-aligned, keepLines, no hyphenation, clean spacing
    if "Lgende" in styles_by_id:
        st = styles_by_id["Lgende"]
        ppr = ensure_child(st, "pPr")
        set_flag(ppr, "keepLines", PPR_ORDER, True)
        set_flag(ppr, "widowControl", PPR_ORDER, True)
        set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
        set_val_attr(ppr, "jc", "left", PPR_ORDER)
        sp = ensure_child(ppr, "spacing", PPR_ORDER)
        sp.attrib[W + "before"] = "100"
        sp.attrib[W + "after"] = "100"
        sp.attrib[W + "line"] = "260"
        sp.attrib[W + "lineRule"] = "auto"
        sort_children(ppr, PPR_ORDER)

        rpr = ensure_child(st, "rPr")
        set_rfonts(rpr, "Cambria")
        set_val_attr(rpr, "color", TEXT_MAIN, RPR_ORDER)
        set_val_attr(rpr, "sz", "18", RPR_ORDER)
        set_val_attr(rpr, "szCs", "18", RPR_ORDER)
        sort_children(rpr, RPR_ORDER)

    # 8. TOC styles (TM1, TM2, TM3, Tabledesillustrations):
    #    CRITICAL FIX: left-aligned, NO hyphenation, right-indent 540 dxa so wrapped titles
    #    never push the page number alone onto the next line!
    toc_cfg = {
        "TM1": {"before": "90", "after": "35", "left": "0", "hanging": None, "right": "540", "sz": "19", "bold": True, "color": NAVY},
        "TM2": {"before": "20", "after": "25", "left": "720", "hanging": "480", "right": "540", "sz": "18", "bold": False, "color": TEXT_MAIN},
        "TM3": {"before": "10", "after": "18", "left": "1160", "hanging": "680", "right": "540", "sz": "17", "bold": False, "color": MUTED},
        "Tabledesillustrations": {"before": "25", "after": "35", "left": "0", "hanging": None, "right": "540", "sz": "18", "bold": False, "color": TEXT_MAIN},
    }
    for sid, cfg in toc_cfg.items():
        if sid not in styles_by_id:
            continue
        st = styles_by_id[sid]
        # Remove autoRedefine so Word doesn't overwrite our clean TOC style
        for ar in list(st.findall("w:autoRedefine", NS)):
            st.remove(ar)
        ppr = ensure_child(st, "pPr")
        set_flag(ppr, "widowControl", PPR_ORDER, True)
        set_flag(ppr, "keepLines", PPR_ORDER, True)
        set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
        set_val_attr(ppr, "jc", "left", PPR_ORDER)
        sp = ensure_child(ppr, "spacing", PPR_ORDER)
        sp.attrib[W + "before"] = cfg["before"]
        sp.attrib[W + "after"] = cfg["after"]
        sp.attrib[W + "line"] = "255"
        sp.attrib[W + "lineRule"] = "auto"
        ind = ensure_child(ppr, "ind", PPR_ORDER)
        ind.attrib.clear()
        ind.attrib[W + "left"] = cfg["left"]
        if cfg["hanging"] is not None:
            ind.attrib[W + "hanging"] = cfg["hanging"]
        ind.attrib[W + "right"] = cfg["right"]
        tabs = ensure_child(ppr, "tabs", PPR_ORDER)
        tabs.clear()
        tab_r = ET.SubElement(tabs, W + "tab")
        tab_r.attrib[W + "val"] = "right"
        tab_r.attrib[W + "leader"] = "dot"
        tab_r.attrib[W + "pos"] = "9360"
        sort_children(ppr, PPR_ORDER)

        rpr = ensure_child(st, "rPr")
        set_rfonts(rpr, "Cambria")
        set_flag(rpr, "b", RPR_ORDER, cfg["bold"])
        set_val_attr(rpr, "color", cfg["color"], RPR_ORDER)
        set_val_attr(rpr, "sz", cfg["sz"], RPR_ORDER)
        set_val_attr(rpr, "szCs", cfg["sz"], RPR_ORDER)
        sort_children(rpr, RPR_ORDER)

    # 9. Hyperlink style: sarcelle #1D6F78 instead of raw #0000FF
    if "Lienhypertexte" in styles_by_id:
        st = styles_by_id["Lienhypertexte"]
        rpr = ensure_child(st, "rPr")
        col = ensure_child(rpr, "color", RPR_ORDER)
        col.attrib.clear()
        col.attrib[W + "val"] = TEAL
        u = ensure_child(rpr, "u", RPR_ORDER)
        u.attrib[W + "val"] = "none"
        sort_children(rpr, RPR_ORDER)

    # 10. Header / Footer styles: left/center clean tabs
    for sid in ("En-tte", "Pieddepage"):
        if sid in styles_by_id:
            st = styles_by_id[sid]
            ppr = ensure_child(st, "pPr")
            set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
            set_val_attr(ppr, "jc", "left", PPR_ORDER)
            sort_children(ppr, PPR_ORDER)

    return serialize_preserving_root_ns(root, raw_bytes)


def build_empty_hf(tag: str, style_id: str, orig_bytes: bytes) -> bytes:
    """Create a completely clean, empty header/footer (for page 1 titlePg)."""
    root = ET.Element(W + tag)
    p = ET.SubElement(root, W + "p")
    ppr = ET.SubElement(p, W + "pPr")
    ps = ET.SubElement(ppr, W + "pStyle")
    ps.attrib[W + "val"] = style_id
    return serialize_preserving_root_ns(root, orig_bytes)


def build_running_header(orig_bytes: bytes) -> bytes:
    """Editorial running header matching HORIZON AGENTIQUE, preserving exact title wording."""
    root = ET.Element(W + "hdr")
    p = ET.SubElement(root, W + "p")
    ppr = ET.SubElement(p, W + "pPr")
    ps = ET.SubElement(ppr, W + "pStyle")
    ps.attrib[W + "val"] = "En-tte"
    pbdr = ET.SubElement(ppr, W + "pBdr")
    pbdr.append(make_border("bottom", "single", sz="4", color=HAIRLINE, space="5"))
    tabs = ET.SubElement(ppr, W + "tabs")
    t_r = ET.SubElement(tabs, W + "tab")
    t_r.attrib[W + "val"] = "right"
    t_r.attrib[W + "pos"] = "9360"
    ET.SubElement(ppr, W + "suppressAutoHyphens")
    sp = ET.SubElement(ppr, W + "spacing")
    sp.attrib[W + "after"] = "80"
    jc = ET.SubElement(ppr, W + "jc")
    jc.attrib[W + "val"] = "left"
    sort_children(ppr, PPR_ORDER)

    # Left title run
    r1 = ET.SubElement(p, W + "r")
    rpr1 = ET.SubElement(r1, W + "rPr")
    set_rfonts(rpr1, "Segoe UI")
    ET.SubElement(rpr1, W + "i")
    set_val_attr(rpr1, "color", MUTED, RPR_ORDER)
    set_val_attr(rpr1, "sz", "15", RPR_ORDER)  # 7.5 pt
    sort_children(rpr1, RPR_ORDER)
    t1 = ET.SubElement(r1, W + "t")
    t1.text = "Interopérabilité et Automatisation Agentique — Services Financiers & Assurance (2027–2031)"

    # Right tab
    r2 = ET.SubElement(p, W + "r")
    ET.SubElement(r2, W + "tab")

    # Right section tag in copper small caps
    r3 = ET.SubElement(p, W + "r")
    rpr3 = ET.SubElement(r3, W + "rPr")
    set_rfonts(rpr3, "Segoe UI")
    ET.SubElement(rpr3, W + "b")
    ET.SubElement(rpr3, W + "smallCaps")
    set_val_attr(rpr3, "color", COPPER, RPR_ORDER)
    set_val_attr(rpr3, "sz", "15", RPR_ORDER)
    sort_children(rpr3, RPR_ORDER)
    t3 = ET.SubElement(r3, W + "t")
    t3.text = "MONOGRAPHIE DE RECHERCHE"

    return serialize_preserving_root_ns(root, orig_bytes)


def build_running_footer(orig_bytes: bytes) -> bytes:
    """Editorial running footer with hairline top border and crisp Page X / Y folio."""
    root = ET.Element(W + "ftr")
    p = ET.SubElement(root, W + "p")
    ppr = ET.SubElement(p, W + "pPr")
    ps = ET.SubElement(ppr, W + "pStyle")
    ps.attrib[W + "val"] = "Pieddepage"
    pbdr = ET.SubElement(ppr, W + "pBdr")
    pbdr.append(make_border("top", "single", sz="4", color=HAIRLINE, space="5"))
    ET.SubElement(ppr, W + "suppressAutoHyphens")
    sp = ET.SubElement(ppr, W + "spacing")
    sp.attrib[W + "before"] = "80"
    sp.attrib[W + "after"] = "0"
    jc = ET.SubElement(ppr, W + "jc")
    jc.attrib[W + "val"] = "center"
    sort_children(ppr, PPR_ORDER)

    def add_run(text: str | None = None, field_type: str | None = None, instr: str | None = None, bold: bool = False, color: str = MUTED) -> None:
        r = ET.SubElement(p, W + "r")
        rpr = ET.SubElement(r, W + "rPr")
        set_rfonts(rpr, "Segoe UI")
        if bold:
            ET.SubElement(rpr, W + "b")
        set_val_attr(rpr, "color", color, RPR_ORDER)
        set_val_attr(rpr, "sz", "16", RPR_ORDER)  # 8 pt
        sort_children(rpr, RPR_ORDER)
        if text is not None:
            t = ET.SubElement(r, W + "t")
            t.attrib[XML + "space"] = "preserve"
            t.text = text
        if field_type is not None:
            fc = ET.SubElement(r, W + "fldChar")
            fc.attrib[W + "fldCharType"] = field_type
        if instr is not None:
            it = ET.SubElement(r, W + "instrText")
            it.attrib[XML + "space"] = "preserve"
            it.text = instr

    add_run(text="Page ", bold=False, color=MUTED)
    add_run(field_type="begin", bold=True, color=NAVY)
    add_run(instr=" PAGE ", bold=True, color=NAVY)
    add_run(field_type="separate", bold=True, color=NAVY)
    add_run(text="2", bold=True, color=NAVY)
    add_run(field_type="end", bold=True, color=NAVY)
    add_run(text=" / ", bold=False, color=MUTED)
    add_run(field_type="begin", bold=False, color=MUTED)
    add_run(instr=" NUMPAGES ", bold=False, color=MUTED)
    add_run(field_type="separate", bold=False, color=MUTED)
    add_run(text="120", bold=False, color=MUTED)
    add_run(field_type="end", bold=False, color=MUTED)

    return serialize_preserving_root_ns(root, orig_bytes)


def remap_inline_colors(el: ET.Element) -> None:
    """Harmonize legacy inline run colors to HORIZON AGENTIQUE palette."""
    color_map = {
        "1B365D": TEAL,        # citations & links
        "0000FF": TEAL,        # raw hyperlink blue
        "0A0A0A": NAVY,        # headings / strong labels
        "111111": TEXT_MAIN,   # body black
        "222222": TEXT_MAIN,
        "333333": TEXT_MAIN,
        "4A5568": MUTED,       # secondary metadata
        "334E68": NAVY,        # subtitle / analytical accent
        "7A440B": COPPER_DARK, # alert amber -> copper dark
        "0F6268": TEAL,        # prospective teal -> exact HORIZON teal
    }
    for col in el.findall(".//w:rPr/w:color", NS):
        val = (col.attrib.get(W + "val") or "").upper()
        if val in color_map:
            col.attrib[W + "val"] = color_map[val]


def style_cover_block(children: list[ET.Element]) -> None:
    """Refine Page 1 (body[0..11]) typography & rules with HORIZON AGENTIQUE palette."""
    # body[0]: Kicker bar
    p0 = children[0]
    ppr0 = ensure_child(p0, "pPr")
    set_flag(ppr0, "suppressAutoHyphens", PPR_ORDER, True)
    set_flag(ppr0, "keepNext", PPR_ORDER, True)
    set_val_attr(ppr0, "jc", "left", PPR_ORDER)
    sp0 = ensure_child(ppr0, "spacing", PPR_ORDER)
    sp0.attrib[W + "after"] = "140"
    sort_children(ppr0, PPR_ORDER)
    runs0 = p0.findall("w:r", NS)
    for idx, r in enumerate(runs0):
        rpr = ensure_child(r, "rPr")
        set_rfonts(rpr, "Segoe UI")
        set_flag(rpr, "b", RPR_ORDER, True)
        set_val_attr(rpr, "sz", "15", RPR_ORDER)
        # Left kicker in teal, right date/horizon in copper
        set_val_attr(rpr, "color", TEAL if idx == 0 else COPPER, RPR_ORDER)
        sort_children(rpr, RPR_ORDER)

    # body[1]: Title table T01
    t01 = children[1]
    tblPr = ensure_child(t01, "tblPr")
    set_val_attr(tblPr, "jc", "center", TBLPR_ORDER)
    sort_children(tblPr, TBLPR_ORDER)
    for tr in t01.findall("w:tr", NS):
        trPr = ensure_child(tr, "trPr")
        set_flag(trPr, "cantSplit", TRPR_ORDER, True)
        for tc in tr.findall("w:tc", NS):
            tcPr = ensure_child(tc, "tcPr")
            tcb = ensure_child(tcPr, "tcBorders", TCPR_ORDER)
            tcb.clear()
            tcb.append(make_border("top", "single", sz="20", color=NAVY))
            tcb.append(make_border("bottom", "single", sz="10", color=COPPER))
            tcb.append(make_border("left", "none"))
            tcb.append(make_border("right", "none"))
            shd = ensure_child(tcPr, "shd", TCPR_ORDER)
            shd.attrib.clear()
            shd.attrib[W + "val"] = "clear"
            shd.attrib[W + "color"] = "auto"
            shd.attrib[W + "fill"] = IVORY
            tcm = ensure_child(tcPr, "tcMar", TCPR_ORDER)
            tcm.clear()
            for side, wv in [("top", "180"), ("bottom", "180"), ("left", "140"), ("right", "140")]:
                m = ET.SubElement(tcm, W + side)
                m.attrib[W + "w"] = wv
                m.attrib[W + "type"] = "dxa"
            sort_children(tcPr, TCPR_ORDER)
            for p in tc.findall("w:p", NS):
                ppr = ensure_child(p, "pPr")
                set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
                set_val_attr(ppr, "jc", "center", PPR_ORDER)
                sort_children(ppr, PPR_ORDER)
                for r in p.findall("w:r", NS):
                    rpr = ensure_child(r, "rPr")
                    set_rfonts(rpr, "Georgia")
                    set_flag(rpr, "b", RPR_ORDER, True)
                    set_val_attr(rpr, "color", NAVY, RPR_ORDER)
                    set_val_attr(rpr, "sz", "31", RPR_ORDER)
                    sort_children(rpr, RPR_ORDER)

    # body[2]: Subtitle
    p2 = children[2]
    for r in p2.findall("w:r", NS):
        rpr = ensure_child(r, "rPr")
        set_rfonts(rpr, "Georgia")
        set_val_attr(rpr, "color", TEAL, RPR_ORDER)
        sort_children(rpr, RPR_ORDER)

    # body[3..5]: Authors / affiliation / date
    for idx in (3, 4, 5):
        p = children[idx]
        ppr = ensure_child(p, "pPr")
        set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
        set_val_attr(ppr, "jc", "center", PPR_ORDER)
        sort_children(ppr, PPR_ORDER)
        for r in p.findall("w:r", NS):
            rpr = ensure_child(r, "rPr")
            set_rfonts(rpr, "Segoe UI")
            if idx == 3:
                set_val_attr(rpr, "color", NAVY, RPR_ORDER)
            else:
                set_val_attr(rpr, "color", MUTED, RPR_ORDER)
            sort_children(rpr, RPR_ORDER)

    # body[6..7]: Categories & epistemic boundary line
    for idx, col in ((6, MUTED), (7, COPPER)):
        p = children[idx]
        ppr = ensure_child(p, "pPr")
        set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
        set_val_attr(ppr, "jc", "center", PPR_ORDER)
        sort_children(ppr, PPR_ORDER)
        for r in p.findall("w:r", NS):
            rpr = ensure_child(r, "rPr")
            set_val_attr(rpr, "color", col, RPR_ORDER)
            if idx == 7:
                set_flag(rpr, "b", RPR_ORDER, True)
            sort_children(rpr, RPR_ORDER)

    # body[8]: Résumé heading
    p8 = children[8]
    ppr8 = ensure_child(p8, "pPr")
    set_flag(ppr8, "keepNext", PPR_ORDER, True)
    set_flag(ppr8, "keepLines", PPR_ORDER, True)
    set_flag(ppr8, "suppressAutoHyphens", PPR_ORDER, True)
    set_val_attr(ppr8, "jc", "center", PPR_ORDER)
    sort_children(ppr8, PPR_ORDER)
    for r in p8.findall("w:r", NS):
        rpr = ensure_child(r, "rPr")
        set_rfonts(rpr, "Georgia")
        set_val_attr(rpr, "color", NAVY, RPR_ORDER)
        sort_children(rpr, RPR_ORDER)

    # body[9..10]: Abstract paragraphs (justified with widowControl)
    for idx in (9, 10):
        p = children[idx]
        ppr = ensure_child(p, "pPr")
        set_flag(ppr, "widowControl", PPR_ORDER, True)
        set_val_attr(ppr, "jc", "both", PPR_ORDER)
        sort_children(ppr, PPR_ORDER)

    # body[11]: Mots-clés (left-aligned, no hyphenation)
    p11 = children[11]
    ppr11 = ensure_child(p11, "pPr")
    set_flag(ppr11, "widowControl", PPR_ORDER, True)
    set_flag(ppr11, "suppressAutoHyphens", PPR_ORDER, True)
    set_val_attr(ppr11, "jc", "left", PPR_ORDER)
    sort_children(ppr11, PPR_ORDER)


def style_callout_table(tbl: ET.Element) -> None:
    """Harmonize 1x1 editorial callouts to HORIZON AGENTIQUE semantic palette."""
    tblPr = ensure_child(tbl, "tblPr")
    tw = ensure_child(tblPr, "tblW", TBLPR_ORDER)
    tw.attrib[W + "w"] = "9360"
    tw.attrib[W + "type"] = "dxa"
    set_val_attr(tblPr, "jc", "center", TBLPR_ORDER)
    sort_children(tblPr, TBLPR_ORDER)

    # Detect semantic family from source shading
    orig_shd = tbl.find(".//w:shd", NS)
    orig_fill = (orig_shd.attrib.get(W + "fill") or "").upper() if orig_shd is not None else ""
    if orig_fill == "FDF9F2":
        fill, accent, rule, title_col = COPPER_TINT, COPPER, COPPER_RULE, COPPER_DARK
    elif orig_fill == "F4F9F9":
        fill, accent, rule, title_col = TEAL_TINT, TEAL, TEAL_RULE, TEAL
    else:
        fill, accent, rule, title_col = SAND, NAVY, HAIRLINE, NAVY

    for tr in tbl.findall("w:tr", NS):
        trPr = ensure_child(tr, "trPr")
        set_flag(trPr, "cantSplit", TRPR_ORDER, True)
        for tc in tr.findall("w:tc", NS):
            tcPr = ensure_child(tc, "tcPr")
            tcb = ensure_child(tcPr, "tcBorders", TCPR_ORDER)
            tcb.clear()
            tcb.append(make_border("top", "single", sz="4", color=rule))
            tcb.append(make_border("left", "single", sz="24", color=accent))
            tcb.append(make_border("bottom", "single", sz="4", color=rule))
            tcb.append(make_border("right", "single", sz="4", color=rule))
            shd = ensure_child(tcPr, "shd", TCPR_ORDER)
            shd.attrib.clear()
            shd.attrib[W + "val"] = "clear"
            shd.attrib[W + "color"] = "auto"
            shd.attrib[W + "fill"] = fill
            tcm = ensure_child(tcPr, "tcMar", TCPR_ORDER)
            tcm.clear()
            for side, wv in [("top", "130"), ("bottom", "130"), ("left", "210"), ("right", "190")]:
                m = ET.SubElement(tcm, W + side)
                m.attrib[W + "w"] = wv
                m.attrib[W + "type"] = "dxa"
            sort_children(tcPr, TCPR_ORDER)

            paras = tc.findall("w:p", NS)
            for pi, p in enumerate(paras):
                ppr = ensure_child(p, "pPr")
                set_flag(ppr, "widowControl", PPR_ORDER, True)
                if pi == 0:
                    # Callout title paragraph
                    set_flag(ppr, "keepNext", PPR_ORDER, True)
                    set_flag(ppr, "keepLines", PPR_ORDER, True)
                    set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
                    set_val_attr(ppr, "jc", "left", PPR_ORDER)
                    for r in p.findall("w:r", NS):
                        rpr = ensure_child(r, "rPr")
                        set_rfonts(rpr, "Georgia")
                        set_flag(rpr, "b", RPR_ORDER, True)
                        set_val_attr(rpr, "color", title_col, RPR_ORDER)
                        sort_children(rpr, RPR_ORDER)
                else:
                    # Body text inside callout: justified (good width 9000 dxa)
                    set_val_attr(ppr, "jc", "both", PPR_ORDER)
                sort_children(ppr, PPR_ORDER)


def style_equation_table(tbl: ET.Element) -> None:
    """Style 1x2 equation tables with subtle paper band, teal accent bar, and teal equation number."""
    tblPr = ensure_child(tbl, "tblPr")
    tw = ensure_child(tblPr, "tblW", TBLPR_ORDER)
    tw.attrib[W + "w"] = "9360"
    tw.attrib[W + "type"] = "dxa"
    set_val_attr(tblPr, "jc", "center", TBLPR_ORDER)
    sort_children(tblPr, TBLPR_ORDER)

    for tr in tbl.findall("w:tr", NS):
        trPr = ensure_child(tr, "trPr")
        set_flag(trPr, "cantSplit", TRPR_ORDER, True)
        tcs = tr.findall("w:tc", NS)
        for ci, tc in enumerate(tcs):
            tcPr = ensure_child(tc, "tcPr")
            tcb = ensure_child(tcPr, "tcBorders", TCPR_ORDER)
            tcb.clear()
            tcb.append(make_border("top", "single", sz="4", color=HAIRLINE))
            tcb.append(make_border("bottom", "single", sz="4", color=HAIRLINE))
            if ci == 0:
                tcb.append(make_border("left", "single", sz="14", color=TEAL))
                tcb.append(make_border("right", "none"))
            else:
                tcb.append(make_border("left", "none"))
                tcb.append(make_border("right", "none"))
            shd = ensure_child(tcPr, "shd", TCPR_ORDER)
            shd.attrib.clear()
            shd.attrib[W + "val"] = "clear"
            shd.attrib[W + "color"] = "auto"
            shd.attrib[W + "fill"] = EQ_TINT
            tcm = ensure_child(tcPr, "tcMar", TCPR_ORDER)
            tcm.clear()
            for side, wv in [("top", "85"), ("bottom", "85"), ("left", "120" if ci == 0 else "40"), ("right", "100")]:
                m = ET.SubElement(tcm, W + side)
                m.attrib[W + "w"] = wv
                m.attrib[W + "type"] = "dxa"
            set_val_attr(tcPr, "vAlign", "center", TCPR_ORDER)
            sort_children(tcPr, TCPR_ORDER)

            for p in tc.findall("w:p", NS):
                ppr = ensure_child(p, "pPr")
                set_flag(ppr, "widowControl", PPR_ORDER, True)
                set_flag(ppr, "keepLines", PPR_ORDER, True)
                set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
                set_val_attr(ppr, "jc", "center" if ci == 0 else "right", PPR_ORDER)
                sort_children(ppr, PPR_ORDER)
                if ci == 1:
                    for r in p.findall("w:r", NS):
                        rpr = ensure_child(r, "rPr")
                        set_rfonts(rpr, "Segoe UI")
                        set_flag(rpr, "b", RPR_ORDER, True)
                        set_val_attr(rpr, "color", TEAL, RPR_ORDER)
                        set_val_attr(rpr, "sz", "18", RPR_ORDER)
                        sort_children(rpr, RPR_ORDER)


def style_data_table(tbl: ET.Element) -> None:
    """Apply HORIZON AGENTIQUE styling, cantSplit, tblHeader, calibrated borders & margins."""
    rows = tbl.findall("w:tr", NS)
    if not rows:
        return
    ncols = max((len(r.findall("w:tc", NS)) for r in rows), default=1)
    is_dense = ncols >= 7
    is_ultra_dense = ncols >= 8
    pad_lr = "55" if is_ultra_dense else ("65" if is_dense else "85")
    pad_tb_hdr = "82" if is_ultra_dense else "95"
    pad_tb_body = "58" if is_ultra_dense else "75"

    # Rebalance 8-column protocol comparison table (T06) so narrow columns 6-8 never squeeze words
    if is_ultra_dense:
        new_widths = [1080, 1220, 1340, 1100, 1200, 1080, 1100, 1240]  # sum = 9360
        tbl_grid = tbl.find("w:tblGrid", NS)
        if tbl_grid is not None:
            gcs = tbl_grid.findall("w:gridCol", NS)
            if len(gcs) == len(new_widths):
                for gc, wv in zip(gcs, new_widths):
                    gc.attrib[W + "w"] = str(wv)
        for tr in rows:
            tcs = tr.findall("w:tc", NS)
            if len(tcs) == len(new_widths):
                for tc, wv in zip(tcs, new_widths):
                    tcPr = ensure_child(tc, "tcPr")
                    tcW = ensure_child(tcPr, "tcW", TCPR_ORDER)
                    tcW.attrib[W + "w"] = str(wv)
                    tcW.attrib[W + "type"] = "dxa"
                    sort_children(tcPr, TCPR_ORDER)

    # Calibrate tblPr
    tblPr = ensure_child(tbl, "tblPr")
    tw = ensure_child(tblPr, "tblW", TBLPR_ORDER)
    tw.attrib[W + "w"] = "9360"
    tw.attrib[W + "type"] = "dxa"
    set_val_attr(tblPr, "jc", "center", TBLPR_ORDER)
    layout = ensure_child(tblPr, "tblLayout", TBLPR_ORDER)
    layout.attrib[W + "type"] = "fixed"

    # Table-level borders guarantee clean horizontal rules even across page splits
    tbdr = ensure_child(tblPr, "tblBorders", TBLPR_ORDER)
    tbdr.clear()
    tbdr.append(make_border("top", "single", sz="12", color=NAVY))
    tbdr.append(make_border("bottom", "single", sz="10", color=NAVY))
    tbdr.append(make_border("insideH", "single", sz="4", color=HAIRLINE))
    tbdr.append(make_border("left", "none"))
    tbdr.append(make_border("right", "none"))
    tbdr.append(make_border("insideV", "none"))

    # Default cell margins at table level
    tmar = ensure_child(tblPr, "tblCellMar", TBLPR_ORDER)
    tmar.clear()
    for side, wv in [("top", pad_tb_body), ("bottom", pad_tb_body), ("left", pad_lr), ("right", pad_lr)]:
        m = ET.SubElement(tmar, W + side)
        m.attrib[W + "w"] = wv
        m.attrib[W + "type"] = "dxa"
    sort_children(tblPr, TBLPR_ORDER)

    # Detect if this is the arXiv URL index table (T54) so we suppress URL hyphenation
    first_row_txt = "".join(t.text or "" for t in rows[0].findall(".//w:t", NS))
    has_url_col = "URL canonique" in first_row_txt

    for ri, tr in enumerate(rows):
        trPr = ensure_child(tr, "trPr")
        set_flag(trPr, "cantSplit", TRPR_ORDER, True)
        if ri == 0:
            set_flag(trPr, "tblHeader", TRPR_ORDER, True)
        sort_children(trPr, TRPR_ORDER)

        is_header = (ri == 0)
        is_last = (ri == len(rows) - 1)
        is_zebra = (ri > 0 and ri % 2 == 0)

        tcs = tr.findall("w:tc", NS)
        for ci, tc in enumerate(tcs):
            tcPr = ensure_child(tc, "tcPr")

            # Borders per cell
            tcb = ensure_child(tcPr, "tcBorders", TCPR_ORDER)
            tcb.clear()
            if is_header:
                tcb.append(make_border("top", "single", sz="10", color=NAVY))
                tcb.append(make_border("bottom", "single", sz="12", color=COPPER))
                tcb.append(make_border("left", "none"))
                tcb.append(make_border("right", "none"))
            else:
                tcb.append(make_border("top", "none"))
                tcb.append(make_border("bottom", "single", sz="10" if is_last else "4", color=NAVY if is_last else HAIRLINE))
                tcb.append(make_border("left", "none"))
                tcb.append(make_border("right", "none"))

            # Shading
            shd = ensure_child(tcPr, "shd", TCPR_ORDER)
            shd.attrib.clear()
            shd.attrib[W + "val"] = "clear"
            shd.attrib[W + "color"] = "auto"
            if is_header:
                shd.attrib[W + "fill"] = NAVY
            elif is_zebra:
                shd.attrib[W + "fill"] = SAND
            else:
                shd.attrib[W + "fill"] = "FFFFFF"

            # Cell margins
            tcm = ensure_child(tcPr, "tcMar", TCPR_ORDER)
            tcm.clear()
            tb_pad = pad_tb_hdr if is_header else pad_tb_body
            for side, wv in [("top", tb_pad), ("bottom", tb_pad), ("left", pad_lr), ("right", pad_lr)]:
                m = ET.SubElement(tcm, W + side)
                m.attrib[W + "w"] = wv
                m.attrib[W + "type"] = "dxa"

            if is_header:
                set_val_attr(tcPr, "vAlign", "center", TCPR_ORDER)
            sort_children(tcPr, TCPR_ORDER)

            # Paragraphs inside cell
            for p in tc.findall("w:p", NS):
                ppr = ensure_child(p, "pPr")
                set_flag(ppr, "widowControl", PPR_ORDER, True)
                if is_header:
                    set_flag(ppr, "keepNext", PPR_ORDER, True)
                    set_flag(ppr, "keepLines", PPR_ORDER, True)
                    set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
                else:
                    # Never justify narrow table cells; keep centered if originally centered, else left
                    jc_el = ppr.find("w:jc", NS)
                    cur_jc = jc_el.attrib.get(W + "val") if jc_el is not None else "left"
                    if cur_jc not in ("center", "right"):
                        set_val_attr(ppr, "jc", "left", PPR_ORDER)
                    # Keep French auto-hyphenation enabled in dense text cells to avoid mid-word orphan letters;
                    # suppress hyphenation only on arXiv URL/ID/Ref/Year columns in Tableau A.1
                    if has_url_col and ci in (0, 1, 2, 4):
                        set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
                    else:
                        set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, False)
                sort_children(ppr, PPR_ORDER)

                if is_header:
                    # Include ALL descendant runs (including runs nested inside w:hyperlink citations!)
                    hyperlink_runs = {r for hl in p.findall(".//w:hyperlink", NS) for r in hl.findall(".//w:r", NS)}
                    for r in p.findall(".//w:r", NS):
                        rpr = ensure_child(r, "rPr")
                        set_rfonts(rpr, "Segoe UI")
                        set_flag(rpr, "b", RPR_ORDER, True)
                        set_flag(rpr, "bCs", RPR_ORDER, True)
                        col_el = ensure_child(rpr, "color", RPR_ORDER)
                        col_el.attrib.clear()
                        col_el.attrib[W + "val"] = GOLD if r in hyperlink_runs else IVORY
                        sort_children(rpr, RPR_ORDER)
                else:
                    # Harmonize inline colors inside data cells
                    remap_inline_colors(p)


def polish_document(raw_bytes: bytes) -> tuple[bytes, dict]:
    root = ET.fromstring(raw_bytes)
    body = root.find("w:body", NS)
    children = list(body)

    # 1. Harmonize inline colors globally first (table headers & cover override specifically after)
    remap_inline_colors(body)

    # 2. Style Page 1 cover block (body[0..11])
    style_cover_block(children)

    # 3. Identify References range (from 'Références' Titre1 until 'Annexe A' Titre1)
    ref_start = None
    ref_end = None
    for idx, c in enumerate(children):
        if c.tag == W + "p" and get_p_style(c) == "Titre1":
            txt = get_p_text(c).strip()
            if txt == "Références":
                ref_start = idx
            elif ref_start is not None and txt.startswith("Annexe"):
                ref_end = idx
                break

    # 4. Walk all top-level paragraphs and apply layout rules
    stats = {"data_tables": 0, "callouts": 0, "equations": 0, "images": 0, "removed_empty": 0}
    to_remove: list[ET.Element] = []

    for idx, c in enumerate(children):
        if c.tag == W + "p":
            st = get_p_style(c)
            txt = get_p_text(c).strip()
            has_drawing = c.find(".//w:drawing", NS) is not None
            has_fld = c.find(".//w:fldChar", NS) is not None
            has_br = c.find(".//w:br", NS) is not None

            # Remove redundant empty spacer paragraphs immediately before Titre1 (prevents blank pages!)
            if (not txt) and (not has_drawing) and (not has_fld) and (not has_br):
                if idx + 1 < len(children) and children[idx + 1].tag == W + "p":
                    if get_p_style(children[idx + 1]) == "Titre1":
                        to_remove.append(c)
                        stats["removed_empty"] += 1
                        continue

            ppr = ensure_child(c, "pPr")
            set_flag(ppr, "widowControl", PPR_ORDER, True)

            # Headings
            if st in ("Titre1", "Titre2", "Titre3", "ArxivFrontHeading"):
                set_flag(ppr, "keepNext", PPR_ORDER, True)
                set_flag(ppr, "keepLines", PPR_ORDER, True)
                set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
                set_val_attr(ppr, "jc", "left", PPR_ORDER)
                if st == "Titre1":
                    set_flag(ppr, "pageBreakBefore", PPR_ORDER, True)
                    # Widen Annexe A..D hanging indent & tab stop for Georgia 14.5pt bold
                    if txt.startswith("Annexe"):
                        ind = ensure_child(ppr, "ind", PPR_ORDER)
                        ind.attrib.clear()
                        ind.attrib[W + "left"] = "1620"
                        ind.attrib[W + "hanging"] = "1620"
                        tabs = ensure_child(ppr, "tabs", PPR_ORDER)
                        tabs.clear()
                        tb = ET.SubElement(tabs, W + "tab")
                        tb.attrib[W + "val"] = "left"
                        tb.attrib[W + "pos"] = "1620"
                if st == "ArxivFrontHeading":
                    # Update inline border color if present
                    pbdr = ppr.find("w:pBdr/w:bottom", NS)
                    if pbdr is not None:
                        pbdr.attrib[W + "color"] = COPPER
                        pbdr.attrib[W + "sz"] = "8"
                sort_children(ppr, PPR_ORDER)
                continue

            # TOC & List of Tables / Figures entries
            if st in ("TM1", "TM2", "TM3", "Tabledesillustrations"):
                set_flag(ppr, "keepLines", PPR_ORDER, True)
                set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
                set_val_attr(ppr, "jc", "left", PPR_ORDER)
                ind = ensure_child(ppr, "ind", PPR_ORDER)
                ind.attrib.clear()
                if st == "TM2":
                    ind.attrib[W + "left"] = "720"
                    ind.attrib[W + "hanging"] = "480"
                elif st == "TM3":
                    ind.attrib[W + "left"] = "1160"
                    ind.attrib[W + "hanging"] = "680"
                else:
                    ind.attrib[W + "left"] = "0"
                ind.attrib[W + "right"] = "540"
                # Replace inline tabs with clean right dot-leader tab at 9360 (eliminates left-tab trap on wrapped TM3 lines!)
                tabs = ensure_child(ppr, "tabs", PPR_ORDER)
                tabs.clear()
                if st == "TM1" and not txt.startswith("Tableau") and not txt.startswith("Références"):
                    tb_l = ET.SubElement(tabs, W + "tab")
                    tb_l.attrib[W + "val"] = "left"
                    tb_l.attrib[W + "pos"] = "1360" if txt.startswith("Annexe") else "400"
                tb_r = ET.SubElement(tabs, W + "tab")
                tb_r.attrib[W + "val"] = "right"
                tb_r.attrib[W + "leader"] = "dot"
                tb_r.attrib[W + "pos"] = "9360"
                sort_children(ppr, PPR_ORDER)
                continue

            # Image paragraphs: centered, keepNext + keepLines to stay bound to caption!
            if has_drawing:
                stats["images"] += 1
                set_flag(ppr, "keepNext", PPR_ORDER, True)
                set_flag(ppr, "keepLines", PPR_ORDER, True)
                set_val_attr(ppr, "jc", "center", PPR_ORDER)
                sp = ensure_child(ppr, "spacing", PPR_ORDER)
                sp.attrib[W + "before"] = "140"
                sp.attrib[W + "after"] = "60"
                sort_children(ppr, PPR_ORDER)
                continue

            # Captions (Lgende): left-aligned, keepLines, no hyphenation; keepNext if table caption or followed by Source:
            if st == "Lgende":
                set_flag(ppr, "keepLines", PPR_ORDER, True)
                set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
                set_val_attr(ppr, "jc", "left", PPR_ORDER)
                is_tbl_cap = txt.startswith("Tableau")
                next_is_source = (
                    idx + 1 < len(children)
                    and children[idx + 1].tag == W + "p"
                    and get_p_text(children[idx + 1]).strip().startswith("Source")
                )
                if is_tbl_cap or next_is_source:
                    set_flag(ppr, "keepNext", PPR_ORDER, True)
                sp = ensure_child(ppr, "spacing", PPR_ORDER)
                if is_tbl_cap:
                    sp.attrib[W + "before"] = "160"
                    sp.attrib[W + "after"] = "70"
                else:
                    sp.attrib[W + "before"] = "60"
                    sp.attrib[W + "after"] = "60" if next_is_source else "160"
                # Accentuate "Tableau X.Y" / "Figure X" bold lead-in in navy
                runs = c.findall("w:r", NS)
                if runs:
                    r0_txt = "".join(t.text or "" for t in runs[0].findall("w:t", NS))
                    if r0_txt.startswith("Tableau") or r0_txt.startswith("Figure"):
                        rpr0 = ensure_child(runs[0], "rPr")
                        set_val_attr(rpr0, "color", NAVY, RPR_ORDER)
                        sort_children(rpr0, RPR_ORDER)
                sort_children(ppr, PPR_ORDER)
                continue

            # References (288 entries): left-aligned, keepLines, no hyphenation, clean muted URLs
            if ref_start is not None and ref_end is not None and ref_start < idx < ref_end:
                set_flag(ppr, "keepLines", PPR_ORDER, True)
                set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
                set_val_attr(ppr, "jc", "left", PPR_ORDER)
                sort_children(ppr, PPR_ORDER)
                continue

            # Source / Note lines beneath tables/figures: left-aligned, muted italic, no hyphenation
            if txt.startswith("Source :") or txt.startswith("Note :"):
                set_flag(ppr, "keepLines", PPR_ORDER, True)
                set_flag(ppr, "suppressAutoHyphens", PPR_ORDER, True)
                set_val_attr(ppr, "jc", "left", PPR_ORDER)
                sp = ensure_child(ppr, "spacing", PPR_ORDER)
                sp.attrib[W + "before"] = "40"
                sp.attrib[W + "after"] = "150"
                sort_children(ppr, PPR_ORDER)
                continue

            # Cover paragraphs already handled (idx <= 11)
            if idx <= 11:
                continue

            # Regular body prose (including bullets & paragraphs): justified both + widowControl
            if txt:
                jc_el = ppr.find("w:jc", NS)
                cur_jc = jc_el.attrib.get(W + "val") if jc_el is not None else None
                if cur_jc != "center":
                    set_val_attr(ppr, "jc", "both", PPR_ORDER)
                # Keep introductory sentence ending with ":" glued to following equation or table
                if idx + 1 < len(children) and children[idx + 1].tag == W + "tbl":
                    nxt_rows = children[idx + 1].findall("w:tr", NS)
                    nxt_cols = max((len(r.findall("w:tc", NS)) for r in nxt_rows), default=0)
                    if len(nxt_rows) == 1 and nxt_cols == 2:  # equation table
                        set_flag(ppr, "keepNext", PPR_ORDER, True)
                sort_children(ppr, PPR_ORDER)

        elif c.tag == W + "tbl":
            if idx == 1:
                continue  # Cover title block already styled
            rows = c.findall("w:tr", NS)
            ncols = max((len(r.findall("w:tc", NS)) for r in rows), default=0)
            shds = sorted(set(sh.attrib.get(W + "fill", "") for sh in c.findall(".//w:shd", NS)))
            if len(rows) == 1 and ncols == 2 and not shds:
                style_equation_table(c)
                stats["equations"] += 1
            elif len(rows) == 1 and ncols == 1:
                style_callout_table(c)
                stats["callouts"] += 1
            else:
                style_data_table(c)
                stats["data_tables"] += 1

    for el in to_remove:
        body.remove(el)

    # 5. Ensure sectPr has titlePg and clean margins (1in left/right/top, 0.95in bottom)
    sect = body.find("w:sectPr", NS)
    if sect is not None:
        set_flag(sect, "titlePg", SECTPR_ORDER, True)
        sort_children(sect, SECTPR_ORDER)

    # 6. Strip any stray en-US run language attributes so fr-CA governs hyphenation everywhere
    for lang in body.findall(".//w:rPr/w:lang", NS):
        if lang.attrib.get(W + "val") and lang.attrib.get(W + "val") != "fr-CA":
            lang.attrib[W + "val"] = "fr-CA"

    return serialize_preserving_root_ns(root, raw_bytes), stats


def extract_body_words(xml_bytes: bytes) -> tuple[int, str]:
    root = ET.fromstring(xml_bytes)
    body = root.find("w:body", NS)
    words: list[str] = []
    for p in body.findall(".//w:p", NS):
        t = "".join(x.text or "" for x in p.findall(".//w:t", NS))
        words.extend(t.split())
    return len(words), " ".join(words)


def main() -> int:
    if not SRC_DOCX.exists():
        print(f"ERROR: source DOCX not found: {SRC_DOCX}", file=sys.stderr)
        return 1

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(SRC_DOCX, "r") as zin:
        src_doc_xml = zin.read("word/document.xml")
        src_wc, src_norm = extract_body_words(src_doc_xml)

        polished_files: dict[str, bytes] = {}
        polished_doc_xml, stats = polish_document(src_doc_xml)
        polished_files["word/document.xml"] = polished_doc_xml
        polished_files["word/styles.xml"] = polish_styles(zin.read("word/styles.xml"))
        polished_files["word/settings.xml"] = polish_settings(zin.read("word/settings.xml"))

        # Headers & footers:
        # header3/footer3 = first page (titlePg) -> 100% clean, empty!
        # header2/footer2 = default pages 2..N -> HORIZON AGENTIQUE editorial running header/footer
        # header1/footer1 = even pages -> mirrored identically for resilience
        polished_files["word/header3.xml"] = build_empty_hf("hdr", "En-tte", zin.read("word/header3.xml"))
        polished_files["word/footer3.xml"] = build_empty_hf("ftr", "Pieddepage", zin.read("word/footer3.xml"))
        polished_files["word/header2.xml"] = build_running_header(zin.read("word/header2.xml"))
        polished_files["word/header1.xml"] = build_running_header(zin.read("word/header1.xml"))
        polished_files["word/footer2.xml"] = build_running_footer(zin.read("word/footer2.xml"))
        polished_files["word/footer1.xml"] = build_running_footer(zin.read("word/footer1.xml"))

        # Verify 100% textual integrity BEFORE writing output DOCX
        out_wc, out_norm = extract_body_words(polished_doc_xml)
        if out_wc != src_wc or out_norm != src_norm:
            print(f"ERROR: Textual parity mismatch! src={src_wc} vs out={out_wc}", file=sys.stderr)
            return 2

        # Verify all modified XML parts parse cleanly
        for fname, content in polished_files.items():
            ET.fromstring(content)

        # Write output DOCX preserving compression and all unmodified media/rels/etc.
        with zipfile.ZipFile(OUT_DOCX, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = polished_files.get(item.filename, zin.read(item.filename))
                zout.writestr(item, data)

    print(f"[OK] Generated polished DOCX: {OUT_DOCX}")
    print(f"[OK] Textual integrity verified: {out_wc} == {src_wc} words (100.00% identical)")
    print(f"[OK] Layout stats: {stats}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
