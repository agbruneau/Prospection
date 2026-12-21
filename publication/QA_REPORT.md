# Rapport QA — Pack de publication complet (`publication/`)

- **Date** : 2026-12-21T13:06:31+00:00
- **Verdict global** : **PASS (100 %)** (`41/41` contrôles réussis)
- **Source de référence** : `C:\Github\Prospection\Interoperabilite_Automatisation_Agentique_Services_Financiers_2027_2031.docx`

## Synthèse par volet

| Volet | Statut | Contrôles réussis |
| :--- | :---: | :---: |
| 1. Rapport Word révisé (OOXML) | **PASS** | 13 / 13 |
| 2. Rapport PDF (PyMuPDF) | **PASS** | 7 / 7 |
| 3. Rapport HTML interactif (Chrome CDP) | **PASS** | 14 / 14 |
| 4. Portail unifié & autonomie | **PASS** | 7 / 7 |

## 1. Rapport Word révisé (OOXML)

| Contrôle | Résultat | Détails clés |
| :--- | :---: | :--- |
| `docx_exists_and_valid_zip` | PASS | `{"exists": true, "valid_zip": true}` |
| `docx_zero_xml_errors` | PASS | `[]` |
| `docx_zero_broken_rels` | PASS | `[]` |
| `docx_zero_text_loss` | PASS | `{"src_body_non_toc_words": 42327, "rev_body_non_toc_words": 42327, "body_delta": 0, "src_table_words": 15567, "rev_table_words": 15567, "table_delta": 0, "src_total_non_toc_word...` |
| `docx_9_chapters` | PASS | `[1, 2, 3, 4, 5, 6, 7, 8, 9]` |
| `docx_59_tables` | PASS | `59` |
| `docx_9_figures` | PASS | `{"media": 9, "blips": 9}` |
| `docx_288_references` | PASS | `{"heading": true, "count": 288}` |
| `docx_4_annexes` | PASS | `["A", "B", "C", "D"]` |
| `docx_layout_hyphenation_and_justify` | PASS | `{"auto_hyphenation": true, "has_title_pg": true, "total_prose_paras": 352, "justified_body_paras": 333, "justified_prose_ratio": 0.946, "total_headings": 102, "headings_with_kee...` |
| `docx_layout_keepNext_and_titlePg` | PASS | `{"has_title_pg": true, "headings_with_keep_next": 102, "total_headings": 102}` |
| `docx_layout_tables_cantSplit_and_tblHeader` | PASS | `{"tables_with_tblHeader": 33, "expected_data_tables": 33, "table_rows_with_cantSplit": 403, "table_rows_total": 403}` |
| `docx_header_contrast_no_dark_runs` | PASS | `{"count": 0, "samples": []}` |

## 2. Rapport PDF (PyMuPDF)

| Contrôle | Résultat | Détails clés |
| :--- | :---: | :--- |
| `pdf_exists_and_opens` | PASS | `{"pages": 121, "size_bytes": 3854349}` |
| `pdf_zero_blank_pages` | PASS | `{"blank_pages": []}` |
| `pdf_zero_out_of_frame_text` | PASS | `{"count": 0, "samples": []}` |
| `pdf_9_images_rendered` | PASS | `{"large_content_images": 9, "total_images": 9, "out_of_bounds": [], "figure_pages": [{"page": 18, "count": 1}, {"page": 21, "count": 1}, {"page": 36, "count": 1}, {"page": 42, "...` |
| `pdf_zero_orphan_headings` | PASS | `{"count": 0, "orphans": []}` |
| `pdf_content_parity` | PASS | `{"pdf_words": 64254, "src_non_toc_words": 57894, "ratio": 1.1099, "chapters": [1, 2, 3, 4, 5, 6, 7, 8, 9], "missing_refs_count": 0, "missing_refs_sample": [], "annexes": ["A", "...` |
| `pdf_multipage_table_headers` | PASS | `{"total_detected_breaks": 22, "repeated_ok": 22, "samples": [{"from_page": 23, "to_page": 24, "header_repeated": true, "header": "menace owasp asi (2026) [114] & mcp-38 [115] ri...` |

## 3. Rapport HTML interactif (Chrome CDP HTTP + `file:///`)

| Contrôle | Résultat | Détails clés |
| :--- | :---: | :--- |
| `html_http_zero_console_errors` | PASS | `{"console": [], "exceptions": [], "log": []}` |
| `html_9_images_loaded` | PASS | `{"count": 9, "broken": []}` |
| `html_59_tables_present` | PASS | `{"tables": 59}` |
| `html_text_parity` | PASS | `{"html_words": 60321, "src_non_toc_words": 57894, "ratio": 1.0419, "chapters": [1, 2, 3, 4, 5, 6, 7, 8, 9], "ref_count": 288, "annexes": ["A", "B", "C", "D"], "figs": [1, 2, 3, ...` |
| `html_french_justify_and_hyphens` | PASS | `{"lang": "fr", "prose_count": 191, "justified": 191, "hyphenated": 191, "justified_ratio": 1, "hyphenated_ratio": 1, "not_justified_samples": [], "headings_count": 55, "headings...` |
| `html_thead_cite_link_contrast` | PASS | `{"checked": 4, "low_contrast": []}` |
| `html_interactive_toc_and_scrollspy` | PASS | `{"ok": true, "chapter_links": 14, "activeDetected": 4, "subOk": true, "results": [{"href": "#sec-ch1", "exists": true, "scrollY": 3393, "targetTop": 80, "headerH": 62, "visibleB...` |
| `html_interactive_keyword_search` | PASS | `{"ok": true, "marks": 78, "marksAfterClear": 0, "navClicked": true, "scrollBefore": 1539, "scrollAfter": 1234, "statusText": "Rechercher dans le rapport\n1 / 78\n▲\n▼\n✕"}` |
| `html_interactive_figure_lightbox` | PASS | `{"ok": true, "openedInfo": {"open": true, "imgSrc": "media/image1.png", "imgLoaded": true}, "closeBtnUsed": "lb-btn lb-btn--close", "closedAfter": true}` |
| `html_interactive_citation_jump` | PASS | `{"ok": true, "href": "#ref-1", "scrollAtRef": 80, "arrivedAtRef": true, "backReturned": true, "scrollAfterBack": 3384, "targetText": "[1]\nTran, K.-T., Dao, D., Nguyen, M.-D., P...` |
| `html_media_print` | PASS | `{"headerHidden": true, "asideHidden": true, "backTopHidden": true, "headerDisplay": "none", "asideDisplay": "none", "backTopDisplay": "none"}` |
| `html_responsive_zero_horizontal_overflow` | PASS | `[{"innerWidth": 1440, "scrollWidth": 1425, "overflowPx": 0, "ok": true, "offenders": [], "viewport": "1440x900"}, {"innerWidth": 1280, "scrollWidth": 1265, "overflowPx": 0, "ok"...` |
| `html_http_zero_errors_after_interactions` | PASS | `{"console": [], "exceptions": [], "log": []}` |
| `html_file_protocol_clean` | PASS | `{"errors": {"console": [], "exceptions": [], "log": []}, "stats": {"img_count": 9, "broken": [], "tables": 59, "overflowPx": 0}}` |

## 4. Portail unifié (`index.html`) & autonomie de `publication/`

| Contrôle | Résultat | Détails clés |
| :--- | :---: | :--- |
| `portal_required_deliverables_200_ok` | PASS | `[{"rel": "index.html", "exists": true, "size": 26666, "http_status": 200}, {"rel": "magazine/magazine.html", "exists": true, "size": 180797, "http_status": 200}, {"rel": "magazi...` |
| `publication_autonomy_all_links_confined_200` | PASS | `[{"file": "index.html", "local_refs_checked": 16, "broken_fs": [], "escaped_root": [], "broken_http": [], "broken_anchors": [], "ok": true}, {"file": "rapport/rapport.html", "lo...` |
| `publication_magazine_pdf_29_pages` | PASS | `{"pages": 29}` |
| `portal_http_clean_and_all_links_present` | PASS | `{"errors": {"console": [], "exceptions": [], "log": []}, "dom": {"img_count": 2, "broken": [], "link_count": 14, "missingTargets": [], "hrefs": ["magazine/magazine.html", "magaz...` |
| `portal_responsive_zero_overflow` | PASS | `[{"innerWidth": 1440, "scrollWidth": 1425, "ok": true, "viewport": "1440x900"}, {"innerWidth": 1280, "scrollWidth": 1265, "ok": true, "viewport": "1280x800"}, {"innerWidth": 800...` |
| `portal_file_protocol_clean` | PASS | `{"errors": {"console": [], "exceptions": [], "log": []}, "broken_imgs": []}` |
| `publication_magazine_html_clean` | PASS | `{"errors": {"console": [], "exceptions": [], "log": []}, "stats": {"pages": 29, "imgs": 14, "broken": [], "hasSnowBtn": true, "snowToggleOk": true, "coverText": "ÉDITION SPÉCIAL...` |

## Captures et planches inspectées

- **p01_title** : `C:\Users\agbru\.gemini\antigravity\brain\d42d8529-9177-4d41-aa93-ddf52453493b\scratch\qa_renders_final\rapport_pdf_p01_title.png`
- **p002_toc** : `C:\Users\agbru\.gemini\antigravity\brain\d42d8529-9177-4d41-aa93-ddf52453493b\scratch\qa_renders_final\rapport_pdf_p002_toc.png`
- **p007_ch1_intro** : `C:\Users\agbru\.gemini\antigravity\brain\d42d8529-9177-4d41-aa93-ddf52453493b\scratch\qa_renders_final\rapport_pdf_p007_ch1_intro.png`
- **p023_table_start** : `C:\Users\agbru\.gemini\antigravity\brain\d42d8529-9177-4d41-aa93-ddf52453493b\scratch\qa_renders_final\rapport_pdf_p023_table_start.png`
- **p024_table_cont** : `C:\Users\agbru\.gemini\antigravity\brain\d42d8529-9177-4d41-aa93-ddf52453493b\scratch\qa_renders_final\rapport_pdf_p024_table_cont.png`
- **p018_figure** : `C:\Users\agbru\.gemini\antigravity\brain\d42d8529-9177-4d41-aa93-ddf52453493b\scratch\qa_renders_final\rapport_pdf_p018_figure.png`
- **p089_references** : `C:\Users\agbru\.gemini\antigravity\brain\d42d8529-9177-4d41-aa93-ddf52453493b\scratch\qa_renders_final\rapport_pdf_p089_references.png`
- **p105_annexe** : `C:\Users\agbru\.gemini\antigravity\brain\d42d8529-9177-4d41-aa93-ddf52453493b\scratch\qa_renders_final\rapport_pdf_p105_annexe.png`
- **rapport_html_top** : `C:\Users\agbru\.gemini\antigravity\brain\d42d8529-9177-4d41-aa93-ddf52453493b\scratch\qa_renders_final\rapport_html_1440x900_top.png`
- **rapport_html_body** : `C:\Users\agbru\.gemini\antigravity\brain\d42d8529-9177-4d41-aa93-ddf52453493b\scratch\qa_renders_final\rapport_html_1440x900_body.png`
- **brain_rapport_html** : `C:\Users\agbru\.gemini\antigravity\brain\d42d8529-9177-4d41-aa93-ddf52453493b\publication_rapport_html_1440x900.png`
- **rapport_html_800x900** : `C:\Users\agbru\.gemini\antigravity\brain\d42d8529-9177-4d41-aa93-ddf52453493b\scratch\qa_renders_final\rapport_html_800x900.png`
- **portal_index** : `C:\Users\agbru\.gemini\antigravity\brain\d42d8529-9177-4d41-aa93-ddf52453493b\scratch\qa_renders_final\portal_index_1440x900.png`
- **brain_portal_index** : `C:\Users\agbru\.gemini\antigravity\brain\d42d8529-9177-4d41-aa93-ddf52453493b\publication_index_1440x900.png`
