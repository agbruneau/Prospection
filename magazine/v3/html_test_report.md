# Rapport QA HTML Interactif — HORIZON AGENTIQUE (v3)

- **Cible testée** : `C:\Github\Prospection\magazine\v3\magazine.html`
- **Navigateur** : Chrome headless (`--remote-debugging-port` CDP)
- **Horodatage** : `2026-12-21T07:41:06`
- **Verdict global** : **PASS** (8/8 groupes PASS)

## Synthèse par fonctionnalité

| # | Test | Statut | Détails clés |
|---|---|---|---|
| 1 | 1. Santé console, DOM & actifs (HTTP) | **PASS** | 29 pages, 14 actifs OK, 18 fontes, 0 erreur JS |
| 2 | 1. Santé console, DOM & actifs (file:///) | **PASS** | 29 pages, 14 actifs OK, 18 fontes, 0 erreur JS |
| 3 | 2. Barre de navigation (.screen-nav) & liens Sommaire (P03) | **PASS** | 13/13 pilules nav + 12/12 liens Sommaire OK |
| 4 | 3. Boutons ‹ / › & clavier (Page simple + Double page) | **PASS** | 15 pas Page simple + 22 pas Double page (boutons + clavier) |
| 5 | 4. Mode Double page & Responsive (4 viewports + resize dynamique + 800px simple) | **PASS** | 4 viewports + 3 resizes + 800px simple OK (scales: 1920x1080:1, 1440x900:0.8417, 1280x800:0.7439, 800x900:0.4505) |
| 6 | 5. Justification gauche-droite, césure française & ?audit=1 (0 overflow) | **PASS** | lang=fr, 0 overflow sur 29 pages, justification + césure conformes |
| 7 | 6. Mode Impression / bouton PDF (@media print sous Double page) | **PASS** | window.print() OK, nav=none, stage=block/zoom=1, 29×(816×1056px) |
| 8 | 7. Captures PNG réelles Chrome (prêtes pour inspection visuelle) | **PASS** | 5 captures PNG générées |

## Matrice géométrique Double page & Responsive

| Scénario | Statut | `scrollWidth` / `innerWidth` | `--spread-scale` / `--single-scale` | P02 (`left..right`) | P03 (`left..right`) | `|P02.top - P03.top|` |
|---|---|---|---|---|---|---|
| `spread_1920x1080` | **PASS** | 1905 / 1920 | `1` | 135.5..951.5 | 953.5..1769.5 | 0.0 px |
| `spread_1440x900` | **PASS** | 1425 / 1440 | `0.8417` | 24.84..711.66 | 713.33..1400.14 | 0.0 px |
| `spread_1280x800` | **PASS** | 1265 / 1280 | `0.7439` | 24.73..631.75 | 633.23..1240.25 | 0.0 px |
| `spread_800x900` | **PASS** | 785 / 800 | `0.4505` | 24.45..392.05 | 392.94..760.53 | 0.0 px |
| `single_800x900` | **PASS** | 785 / 800 | `0.9179` | 18..767 | 18..767 | 995.0 px |

## Captures PNG générées

- `C:\Users\agbru\.gemini\antigravity\brain\4038e7e7-d04d-495f-9cee-c8ba61bd7b52\scratch\screenshots\spread_1440x900_p02_p03.png` — Mode Double page 1440x900 — P02-P03 (381350 octets)
- `C:\Users\agbru\.gemini\antigravity\brain\4038e7e7-d04d-495f-9cee-c8ba61bd7b52\scratch\screenshots\spread_1440x900_p12_p13.png` — Mode Double page 1440x900 — P12-P13 (434206 octets)
- `C:\Users\agbru\.gemini\antigravity\brain\4038e7e7-d04d-495f-9cee-c8ba61bd7b52\scratch\screenshots\spread_1280x800_p02_p03.png` — Mode Double page 1280x800 — P02-P03 (317713 octets)
- `C:\Users\agbru\.gemini\antigravity\brain\4038e7e7-d04d-495f-9cee-c8ba61bd7b52\scratch\screenshots\single_1440x900_p06_justified.png` — Mode Page simple justifié 1440x900 — P06 (551884 octets)
- `C:\Users\agbru\.gemini\antigravity\brain\4038e7e7-d04d-495f-9cee-c8ba61bd7b52\scratch\screenshots\single_800x900_p02.png` — Mode Page simple étroit 800x900 — P02 (169434 octets)
