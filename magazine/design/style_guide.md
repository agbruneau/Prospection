# Guide de direction artistique — HORIZON AGENTIQUE

> **Identité éditoriale, système typographique, palette, grilles de mise en page et règles iconographiques**  
> Projet : Magazine *HORIZON AGENTIQUE* (`c:\Github\Prospection\magazine\`)  
> Régime : Production éditoriale HTML + PDF (format US Letter)

---

## 1. Identité éditoriale du magazine

- **Titre du magazine (Masthead)** : **HORIZON AGENTIQUE**
- **Surtitre / Ligne de parution** : `HORS-SÉRIE • DÉCEMBRE 2026 • PROSPECTIVE 2027–2031`
- **Sous-titre éditorial** : *Interopérabilité et automatisation agentique dans les services financiers et l'assurance*
- **Mention d'édition** : *Ancrage Canada / Québec & perspectives internationales • État de l'art vérifié au 20 décembre 2026*
- **Positionnement visuel** : Rigueur analytique de *The Economist*, raffinement éditorial et respiration de *Monocle*, clarté technologique de *MIT Technology Review*. Esthétique institutionnelle contemporaine, chaleureuse et autoritaire — jamais « cyberpunk néon » ni « rapport Word corporatif ».

---

## 2. Palette éditoriale officielle (tokens CSS & SVG)

| Rôle | Nom éditorial | HEX | Token CSS recommandé | Usage principal |
| :--- | :--- | :--- | :--- | :--- |
| Primaire sombre | **Encre bleu nuit profond** | `#0D1B2A` | `--ink-navy` | Masthead, titres principaux, fonds sombres (couverture, bandeaux forts, axes SVG) |
| Papier principal | **Papier éditorial ivoire** | `#FAF8F4` | `--paper-ivory` | Fond de toutes les pages intérieures, fond des graphiques clairs |
| Surface secondaire | **Sable chaud** | `#F1ECE2` | `--sand-warm` | Encadrés (`sidebar`), cartes de données, en-têtes de tableaux, fonds de légendes |
| Accent chaud | **Cuivre vermillon** | `#C84B31` | `--copper-vermilion` | Filets éditoriaux, lettrines, surtitres, signaux d'alerte, trajectoires prospectives 2027–2031 |
| Accent précieux | **Or champagne** | `#D4A24C` | `--gold-champagne` | Chiffres-chocs sur fond sombre, jalons majeurs, accents patrimoniaux et couverture |
| Accent analytique | **Sarcelle ardoise** | `#1D6F78` | `--teal-slate` | Badges « Vérifié au 20 déc. 2026 », courbes analytiques, indicateurs de maturité, liens de section |
| Texte principal | **Anthracite profond** | `#1F242D` | `--text-anthracite` | Corps de texte courant (contraste > 14:1 sur `#FAF8F4`) |
| Texte secondaire | **Gris sourd** | `#5A6472` | `--muted-slate` | Légendes, sources, folios, métadonnées, filets discrets |
| Filet de structure | **Sable grisé** | `#DDD5C7` | `--rule-hairline` | Filets 0,75 pt / 1 px entre colonnes, tableaux et en-têtes/pieds courants |

### Codage sémantique obligatoire (frontière probatoire)
- **État de l'art vérifié (≤ 20 décembre 2026)** : badge ou filet **sarcelle ardoise** (`#1D6F78`, texte `#FAF8F4` ou fond teinté `#E7F2F3` avec texte `#144E55`).
- **Prospective 2027–2031 & scénarios** : badge ou filet **cuivre vermillon** (`#C84B31`) ou **or champagne** (`#D4A24C` sur fond `#0D1B2A`).
- **Alerte sécurité / risque réglementaire** : **cuivre vermillon** (`#C84B31`) avec fond crème pâle `#FBF0EC`.

---

## 3. Hiérarchie typographique

Chargement Google Fonts recommandé (avec polices système de repli haute qualité pour le rendu hors ligne) :

| Rôle | Famille principale & repli | Corps (imprimé / 96 DPI) | Interlignage | Graisse & casse |
| :--- | :--- | :--- | :--- | :--- |
| **Masthead couverture** | `'Playfair Display', Georgia, serif` | `54–60 px` | `0.95` | `800`, MAJUSCULES, `letter-spacing: 0.06em` |
| **Grand titre d'article (H1)** | `'Playfair Display', Georgia, serif` | `28–34 px` | `1.10` | `700`, casse de phrase, `#0D1B2A` |
| **Chapeau (`deck`)** | `'Inter', 'Segoe UI', sans-serif` | `13–14 px` | `1.45` | `400–500`, `#3A4351` |
| **Surtitre / Rubrique (`kicker`)** | `'Inter', 'Segoe UI', sans-serif` | `8.5–9.5 px` | `1.2` | `700`, MAJUSCULES, `letter-spacing: 0.14em`, `#C84B31` |
| **Intertitre (`subhead` / H2)** | `'Playfair Display', Georgia, serif` | `15–17 px` | `1.22` | `700`, `#0D1B2A`, espace supérieur `14–16 px` |
| **Corps de texte** | `'Inter', 'Segoe UI', sans-serif` | `9.5–10 px` | `1.48` | `400`, `#1F242D`, aligné à gauche (ou justifié avec césure propre `hyphens: auto`) |
| **Exergue (`pullquote`)** | `'Playfair Display', Georgia, serif` | `15–17 px` | `1.32` | `600 Italic`, `#0D1B2A`, filet gauche `3 px solid #C84B31` |
| **Chiffres-chocs / KPI** | `'JetBrains Mono', Consolas, monospace` | `22–28 px` | `1.05` | `700`, `font-variant-numeric: tabular-nums` |
| **Tableaux & encadrés** | `'Inter', 'Segoe UI', sans-serif` | `8.5–9 px` | `1.38` | `400/600`, chiffres en `JetBrains Mono` |
| **Folios, en-têtes, légendes** | `'Inter', 'Segoe UI', sans-serif` | `7.5–8.5 px` | `1.3` | `500/600`, `#5A6472`, `letter-spacing: 0.05em` |

---

## 4. Architecture des pages & grilles éditoriales

- **Format de page fixe** : US Letter (`215.9 mm × 279.4 mm` soit `816 px × 1056 px` à 96 DPI), `@page { size: letter; margin: 0; }`.
- **Marges intérieures** : Haut `46 px` (incluant en-tête courant), Bas `44 px` (incluant pied courant/folio), Gauche/Droite `48 px` (zone utile : `720 px × 966 px`).
- **Blanc tournant cible** : `25 % à 35 %` de la surface de page pour assurer une respiration de magazine haut de gamme.
- **Grilles disponibles** :
  1. **Ouverture pleine page (Couverture P1)** : `padding: 0`, illustration `cover_hero.png` en `object-fit: cover` plein cadre. Zone supérieure (0–28 % de la hauteur) calme et sombre recevant le bandeau hors-série et le masthead **HORIZON AGENTIQUE** en ivoire `#FAF8F4` avec filet or `#D4A24C`. Zone médiane-gauche/basse (60–92 %) assombrie par un voile dégradé subtil (`linear-gradient` bleu nuit translucide) accueillant le grand titre, le sous-titre et les 4 accroches (*coverlines*) avec contraste WCAG AAA.
  2. **Ouverture de dossier** : Surtitre + grand titre + chapeau pleine largeur (ou sur 8/12 colonnes), bandeau visuel 16:9 (`art_*.png`) encadré avec légende fine, suivi d'un corps en 2 colonnes équilibrées.
  3. **Page analytique 2 colonnes + marge éditoriale** : Deux colonnes de lecture (`gap: 22–24 px`) ou grille asymétrique `65 % / 35 %` permettant de loger un encadré `sidebar`, un `pullquote` ou un `takeaway_box` sans casser le flux.
  4. **Page infographie / tableau vedette** : Infographie SVG pleine largeur (`720 px`, hauteur proportionnelle `330–390 px`) centrée sur carte ivoire/sable avec titre éditorial, légende analytique et source, accompagnée d'un commentaire serré sur 2 ou 3 colonnes.
  5. **Grille 3 colonnes** : Réservée au Sommaire, aux portraits métiers, aux 3 scénarios 2031 et aux fiches de signaux faibles.

---

## 5. Composants éditoriaux normés

- **Lettrine (`lead_paragraph`)** : Première lettre du paragraphe d'ouverture en `Playfair Display`, `44 px`, `line-height: 0.82`, `#C84B31`, flottée à gauche sur 3 lignes (`margin: 4px 9px 0 0`).
- **Exergue (`pullquote`)** : Bloc aéré bordé à gauche par un filet `#C84B31` de `3.5 px`, guillemets éditoriaux discrets, attribution en `Inter` `8.5 px` majuscules `#5A6472`.
- **Bandeau de chiffres-chocs (`stat_strip`)** : Bandeau fond `#0D1B2A` (ou `#F1ECE2` bordé haut `#0D1B2A`), 3 ou 4 métriques alignées sur une ligne, valeur en `JetBrains Mono` `#D4A24C` (sur sombre) ou `#C84B31` (sur clair), libellé concis et note probatoire.
- **Encadré (`sidebar`)** : Fond `#F1ECE2`, filet supérieur `3 px` (`#1D6F78` pour décryptage/vérifié, `#C84B31` pour alerte/prospective), étiquette `tag` en pilule ou petites capitales, titre en `Playfair Display`, texte court + puces aérées.
- **Carte tableau (`table_card`)** : En-tête `#0D1B2A` texte `#FAF8F4` (ou `#F1ECE2` bordé bas `#0D1B2A` 1.5 px), lignes zébrées très douces (`#FAF8F4` / `#F6F2EA`), bordures fines `#DDD5C7`, colonnes chiffrées en `JetBrains Mono` alignées à droite, note de bas de tableau en `7.5 px` `#5A6472`.
- **Encadré « À retenir » (`takeaway_box`)** : Fond `#0D1B2A` texte `#FAF8F4` avec filet gauche `#D4A24C` (ou cadre clair double filet `#0D1B2A` / `#D4A24C`), 3 à 4 points synthétiques percutants.
- **En-tête et pied de page courants** :
  - **Haut** : à gauche `HORIZON AGENTIQUE` (petites capitales `#5A6472`), à droite le nom de la rubrique en `#C84B31`, soulignés d'un filet `#DDD5C7`. Masqué sur P1 (couverture) et dernière page (4e de couverture).
  - **Bas** : filet `#DDD5C7`, à gauche `Hors-Série Décembre 2026 • Prospective 2027–2031`, à droite le **folio** en `JetBrains Mono` gras `#0D1B2A`.
- **Légendes visuelles** : Numéro de figure en gras `#C84B31` (`FIG. 1 —`), titre synthétique `#0D1B2A`, texte explicatif + mention de statut probatoire et source en `#5A6472`.

---

## 6. Direction artistique des visuels sur mesure

### A. 6 illustrations éditoriales (`v1/assets/illustrations/`)
- **Style unifié** : Illustration éditoriale géométrique architecturale haut de gamme (lignes nettes, volumes lumineux, profondeur mate de revue imprimée, palette stricte bleu nuit `#0D1B2A`, cuivre `#C84B31`, or `#D4A24C`, sarcelle `#1D6F78`, ivoire `#FAF8F4`).
- **Règle d'or** : **ZÉRO texte, ZÉRO lettre, ZÉRO chiffre, ZÉRO logo ou filigrane** à l'intérieur des PNG — toute la typographie est posée en HTML/CSS.
- **Inventaire et ratios** :
  1. `cover_hero.png` — Portrait `3:4` (zone supérieure 28 % calme sombre pour masthead, bas gauche sombre pour accroches).
  2. `art_tech_protocols.png` — Paysage `16:9` (ponts architecturaux lumineux entre modules hétérogènes).
  3. `art_banking_pulse.png` — Paysage `16:9` (flux temps réel 24/7 entourant une voûte bancaire solide).
  4. `art_wealth_bridge.png` — Paysage `16:9` (silhouette humaine stylisée orchestrant des sphères patrimoniales).
  5. `art_insurance_shield.png` — Paysage `16:9` (bouclier architectural géométrique face aux courbes climatiques et vitales).
  6. `art_horizon_2031.png` — Paysage `16:9` (trois trajectoires lumineuses divergeant vers un horizon géométrique 2031).

### B. 8 infographies SVG vectorielles (`v1/assets/charts/`)
- **Dimensions recommandées** : `viewBox="0 0 900 440"` à `viewBox="0 0 900 500"` (ratio ~`1.8:1` à `2.1:1`, parfaitement lisible à `720 px` de large sur page US Letter sans compression excessive).
- **Fond** : `#FAF8F4` (avec cadre subtil `#DDD5C7` rx `8`) ou `#F1ECE2` pour s'intégrer naturellement à la page ivoire.
- **Polices** : `Inter, 'Segoe UI', Arial, sans-serif` pour les libellés, `Playfair Display, Georgia, serif` pour les titres internes si présents, `JetBrains Mono, Consolas, monospace` pour les chiffres et dates.
- **Contrôle qualité obligatoire** : XML valide (`xml.etree.ElementTree`), rendu visuel vérifié en PNG à haute résolution via Chrome headless / PyMuPDF pour garantir **zéro chevauchement**, **zéro texte tronqué** et **exactitude absolue** des chiffres par rapport à `magazine/_source/key_facts.json`.
