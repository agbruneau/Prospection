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

---

## 7. Directives éditoriales et visuelles `v2` (correctifs post-revue `v1`)

Cette section complète les règles ci-dessus de façon rétrocompatible pour l'itération `v2` (`magazine/v2/`).

### 7.1 Couverture pleine page (`P01`) — Cadrage et contraste WCAG AAA
- **Visuel `v2/assets/illustrations/cover_hero.png`** (`864×1152`, ratio `3:4`) : le sujet architectural isométrique est remonté de `+82 px` (~7 %) afin de résorber l'espace bleu nuit vide sous le sous-titre du masthead et de dégager le pont doré de la ligne de base du titre principal, avec fondu bleu nuit progressif dans le quadrant inférieur gauche.
- **Voile de contraste (scrim CSS) obligatoire sur `.cover-page`** : superposer au-dessus de `cover_hero.png` un dégradé combiné (radial bas-gauche + linéaire inférieur) pour garantir un contraste **WCAG AAA (≥ 10:1)** derrière `Agents IA : la finance passe à l'action` et les 4 accroches sans ternir l'architecture lumineuse du centre-droit :
  ```css
  background:
    radial-gradient(ellipse 78% 54% at 22% 72%, rgba(13, 27, 42, 0.86) 0%, rgba(13, 27, 42, 0.45) 56%, rgba(13, 27, 42, 0) 100%),
    linear-gradient(180deg, rgba(13, 27, 42, 0.72) 0%, rgba(13, 27, 42, 0.08) 26%, rgba(13, 27, 42, 0.12) 55%, rgba(13, 27, 42, 0.90) 86%, rgba(13, 27, 42, 0.97) 100%);
  ```

### 7.2 Trois gabarits d'ouverture distincts en Partie II (`opener_style`)
Pour briser l'uniformité visuelle des ouvertures sectorielles illustrées (`art_banking_pulse.png`, `art_wealth_bridge.png`, `art_insurance_shield.png`) tout en éliminant tout vide inférieur (occupation DOM cible ≥ 82 % par page intérieure), appliquer trois gabarits distincts pilotés par `opener_style` dans `part2_sectors.json` :

| Gabarit (`opener_style`) | Dossier recommandé | Géométrie de tête | Traitement du visuel 16:9 | Flux sous l'ouverture |
| :--- | :--- | :--- | :--- | :--- |
| **`hero-full`** | Banque 24/7 (`art_banking_pulse.png`) | Titre pleine largeur au-dessus d'un grand visuel encadré (`width: 100%`, hauteur calibrée `250–270 px`, filet fin `#DDD5C7`) | Plein cadre `object-fit: cover`, légende fine en pied | Corps immédiatement en **2 colonnes équilibrées** + bandeau KPI sombre ancré en bas de page |
| **`split-asymmetric`** | Gestion de patrimoine (`art_wealth_bridge.png`) | Grille asymétrique 2 colonnes en tête : **colonne gauche `47 %`** occupée par l'illustration recadrée verticalement/4:3 (`height: 280–305 px`, `object-position: 38% 50%` centrant la silhouette et les sphères) ; **colonne droite `53 %`** recevant surtitre, grand titre H1, chapeau, métadonnées et lettrine d'amorce | Recadrage éditorial asymétrique avec filet cuivre vertical côté texte | Suite en **2 colonnes** + encadré `sidebar` ou bandeau KPI comblant toute la hauteur utile |
| **`editorial-banner`** | IARD & Réassurance (`art_insurance_shield.png`) | Bandeau panoramique pleine largeur en tête (`height: 215–230 px`, `object-fit: cover; object-position: 50% 42%`) doté d'un cartouche sombre translucide (`rgba(13,27,42,0.88)`, bordure gauche cuivre `3 px`) ancré en bas-gauche/droite portant le surtitre, le chiffre-choc climatique ou la pastille probatoire, suivi du titre H1 compact | Bandeau cinématique plein cadre bordé haut `#0D1B2A` | **2 colonnes équilibrées** + bandeau chiffres-chocs ancré sans vide résiduel |

### 7.3 Pastilles probatoires harmonisées (cohérentes avec l'Édito `P02`)
Remplacer la pastille beige/or générique par un codage strictement aligné sur la légende « Mode d'emploi probatoire » de l'Édito :
- **Vérifié ≤ 20 déc. 2026** (`.badge-verified`) : fond `#E8F3F4`, bordure `1 px solid #1D6F78`, texte `#134E55`, puce ronde `#1D6F78`.
- **Prospective 2027–2031** (`.badge-prospective`) : fond `#FBF0EC`, bordure `1 px solid #C84B31`, texte `#9E341F`, puce ronde `#C84B31`.
- **Double lecture — Vérifié & Prospective** (`.badge-dual`, utilisé sur l'Édito `P02` et l'ouverture `P04`) : **pastille bicolore sarcelle / cuivre** avec fond scindé net (`background: linear-gradient(90deg, #E8F3F4 0 50%, #FBF0EC 50% 100%)`), bordure neutre `#B8C5C8` (ou bordure gauche `#1D6F78` 3 px et droite `#C84B31` 3 px), double puce colorée (sarcelle à gauche + cuivre à droite) et texte `#0D1B2A` semi-gras.

### 7.4 Micro-règles typographiques & infographies `v2`
- **Zéro prose en 1 colonne pleine largeur** : tout paragraphe narratif (`lead_paragraph`, `paragraph`) s'inscrit dans une colonne de `≤ 348 px` (~62–68 car./ligne max) — jamais en pleine largeur `720 px`.
- **Lettrines resserrées** : réduire `margin-inline-end` à `4–5 px` (et `2–3 px` pour les lettres étroites `I`, `U`, `P`) afin d'éliminer tout gouffre optique entre la lettrine et la deuxième lettre.
- **Variables mathématiques & sigles dans le corps** : rendre les expressions (`p = 0,90`, `p^10`, `δ = 0,50`, `sub`, `act`) en *italique typographique propre* sans fond gris ni pilule code.
- **Protection des césures & orphelins** : appliquer `white-space: nowrap` aux plages (`L0–L5`, `L3–L4`, `1–4`), sigles composés (`MCP-38`, `E-23`), unités (`jour 1`, `> 26 G$`) et parenthèses fermantes d'année (`2026)`).
- **Infographies SVG `v2/assets/charts/`** : `FIG. 1` (`900×536`) et `FIG. 5` (`900×558`, incluant `CNA/ICA`) agrandissent leurs plus petits libellés de `+1,1` à `+1,4 px` ; `FIG. 3` (`900×480`) ajoute l'espace fine insécable avant `%` sur l'axe Y (`0 %`–`100 %`) ; espaces français canadien normalisés autour de `>` et `<` sur l'ensemble des graphiques.

---

## 8. Touche de Noël raffinée (`v4-noel` — Édition spéciale des Fêtes)

L'édition `magazine/v4-noel/` décline l'identité *HORIZON AGENTIQUE* pour les Fêtes de décembre 2026 dans un esprit **hivernal architectural haut de gamme** (*Monocle Winter Special* / *The Economist Christmas Double Issue*) — **ZÉRO kitsch, ZÉRO clipart, ZÉRO altération des données ou du codage probatoire**.

### 8.1 Micro-accents saisonniers (tokens CSS)
Les deux teintes hivernales viennent en **micro-touches ponctuelles** sans jamais concurrencer les badges probatoires sarcelle (`#1D6F78`) / cuivre (`#C84B31`) :

| Rôle saisonnier | Nom éditorial | HEX | Token CSS | Usage strictement borné |
| :--- | :--- | :--- | :--- | :--- |
| Accent festif principal | **Grenat hivernal** | `#A82A3B` | `--holiday-garnet` | Badge de couverture `NUMÉRO DE NOËL • FINANCE & ASSURANCE`, micro-filet festif sur P01/P02/P29, état actif subtil de `#btn-snow` |
| Accent boréal secondaire | **Sapin boréal** | `#19534B` | `--holiday-pine` | Liseré ou pastille hivernale discrète en 4e de couverture (`P29`) et carte portail |
| Or des Fêtes | **Or champagne** | `#D4A24C` | `--gold-champagne` | Fleuron géométrique étoile/flocon, constellation géométrique P29, filet sous masthead |

### 8.2 Fleurons géométriques minimalistes (SVG / typographie)
- **Fleuron d'étoile architecturale (`✦`)** : étoile à 8 branches fines en SVG géométrique (`stroke="#D4A24C"`, `stroke-width="1"`, rayon `7–9 px`) encadrée de deux filets dorés de `28 px` sous le masthead de **P01** (remplaçant le simple trait doré) et centrée en séparateur discret du pied de page courant : `Édition des Fêtes • Décembre 2026 ✦ Prospective 2027–2031`.
- **Constellation géométrique P29 (4e de couverture)** : 3 à 5 étoiles/flocons géométriques fins (traits droits à 45°/90°, `#D4A24C` opacité `0.18–0.32`) logés dans l'angle supérieur droit de P29 sans jamais croiser le texte, accompagnant les vœux sobres *« Joyeuses Fêtes et excellente lecture — Cap sur 2027 »* juste au-dessus du colophon.

### 8.3 Couverture hivernale (`v4-noel/assets/illustrations/cover_hero.png`)
- Même grammaire architecturale isométrique (`864×1152`, ratio `3:4`, **zéro texte**), illuminée d'une atmosphère hivernale bleu nuit, or champagne, touches grenat `#A82A3B` et sapin `#19534B`, avec **haut 28 % sombre calme** (masthead) et **bas-gauche sombre** (titre + 4 accroches) renforcé par le scrim radial/linéaire WCAG AAA de la section 7.1.
- Surtitre : `ÉDITION SPÉCIALE DES FÊTES • DÉCEMBRE 2026 • PROSPECTIVE 2027–2031`.
- Badge de dossier : `NUMÉRO DE NOËL • FINANCE & ASSURANCE` (fond `--holiday-garnet` `#A82A3B`, texte `#FAF8F4`).

### 8.4 Ambiance « ❄ Neige » écran uniquement (`.screen-nav`)
- Bouton discret `#btn-snow` (`❄ Neige`, `aria-pressed`) dans `.screen-nav` permettant d'activer/désactiver de fins flocons CSS ultra-légers sur la scène sombre autour des pages.
- **Règles d'intégrité visuelle** : flocons confinés à une couche arrière (`pointer-events: none; z-index: 0`) **jamais au-dessus du texte** (`.mag-page` à `z-index: 2`), respect strict de `@media (prefers-reduced-motion: reduce)` (désactivé par défaut si mouvement réduit) et masquage total en impression (`display: none !important` dans `@media print`).


