# Audit initial de mise en page — Monographie complète (`.docx` & PDF de référence)

> **Cible auditée** : `Interoperabilite_Automatisation_Agentique_Services_Financiers_2027_2031.docx` (source intacte, 3,73 Mo, 59 406 mots totaux incluant sommaires, 56 658 mots de corps Chap. 1 à Annexe D, 59 tableaux, 9 figures, 288 références, 4 annexes) et rendu PDF de référence exporté via Microsoft Word (`119 pages`, format US Letter `8,5 × 11 po`).  
> **Référentiel chromatique cible** : *HORIZON AGENTIQUE* (`#0D1B2A` marine profond, `#1D6F78` sarcelle ardoise, `#F4F1EA` sable doux, `#C84B31` cuivre vermillon, `#1F242D` anthracite, `#5A6472` gris sourd, `#DDD5C7` filet sable grisé).

---

## 1. Synthèse de l'inventaire structurel OOXML

| Composant | Inventaire source vérifié | État initial constaté |
| :--- | :--- | :--- |
| Pagination de référence | `119 pages` (US Letter, marges `1 po`, zone utile `9360 dxa` = `6,5 po`) | 0 page blanche, 0 débordement hors marge droite, mais pagination de chapitres fragmentée |
| Titres (`Titre1`–`Titre3`, `ArxivFrontHeading`) | `14` `Titre1`, `39` `Titre2`, `49` `Titre3`, `3` `ArxivFrontHeading` | `pageBreakBefore` absent sur Chapitres `2` à `9` ; hiérarchie chromatique neutre (`#0A0A0A`) |
| Sommaires (`TM1`–`TM3`, `Tabledesillustrations`) | `47` `TM1`, `39` `TM2`, `49` `TM3`, `9` figures | **Défaut majeur** : héritent `jc="both"` de `Normal` et n'ont aucun retrait droit |
| Tableaux (`w:tbl`) | `59` au total (`1` titre, `17` encadrés `1×1`, `8` équations `1×2`, `33` tableaux de données) | En-têtes gris pâle `#F4F6F8`, `T03` sans `cantSplit`, bordures de coupure inter-pages absentes |
| Figures (`word/media/image1..9.png`) | `9` images (`6,25 po` de large) + `9` légendes (`Lgende`) | Images centrées avec `keepNext`, mais légendes `Lgende` héritant `jc="both"` et sans `keepLines`/`keepNext` vers `Source :` |
| En-têtes / Pieds de page | `header1..3.xml`, `footer1..3.xml`, `w:titlePg` actif | Page 1 encombrée par le folio `1` (`footer3.xml`) et le tampon vertical latéral (`header3.xml`) |
| Paramètres globaux (`settings.xml`, `styles.xml`) | `autoHyphenation` présent, `consecutiveHyphenLimit="2"` | `themeFontLang="en-US"`, `compatibilityMode="14"`, `updateFields="true"` (bloque l'automatisation COM), `widowControl` non explicite |

---

## 2. Défauts réels constatés (XML + PyMuPDF + inspection visuelle PNG)

### D1. Table des matières et listes préliminaires (P2–P5) — **Critique visuel**
- **Constat XML** : Les styles `TM1`, `TM2`, `TM3` et `Tabledesillustrations` héritent de `Normal`, lequel impose `w:jc w:val="both"`, sans retrait droit (`w:ind w:right`).
- **Constat visuel (`base_p002.png`, `base_p005.png`)** :
  - Des numéros de page se retrouvent **seuls sur la ligne suivante à gauche**, sans points de suite (ex. entrée `1.1` → folio `9` isolé en P2 ; entrée `2.2.2` → folio `17` isolé en P2).
  - Les entrées longues (`2.1`, `2.4`, `9.1.3`) présentent des **espacements inter-mots excessifs** (« rivières ») provoqués par la justification forcée.
  - Les entrées `TM1` ne se distinguent pas visuellement en graisse ni en couleur des sous-sections.
- **Correctif prévu** : Imposer `jc="left"`, `suppressAutoHyphens`, retrait droit (`right="540"` dxa) tout en conservant la tabulation droite à `9360` dxa, resserrer les espacements verticaux et différencier `TM1` en gras `#0D1B2A`.

### D2. Ouvertures de chapitres en milieu ou bas de page (P13, P29, P38, P63, P74, P79) — **Majeur**
- **Constat PyMuPDF & visuel (`base_p063.png`)** :
  - Seuls le Chapitre 1, `Références` et les `Annexes A–D` portent `w:pageBreakBefore`.
  - Le **Chapitre 7** démarre à `y = 640,4 pt` tout en bas de la page 63 avec seulement 4 lignes de texte. Les chapitres `2` (`y = 399`), `3` (`y = 470`), `4` (`y = 548`), `8` (`y = 389`) et `9` (`y = 342`) démarrent en milieu ou bas de page.
  - Cinq paragraphes vides (`body[322, 396, 512, 574, 734]`) précèdent immédiatement des `Titre1` et risqueraient de générer des pages blanches une fois les sauts de chapitre généralisés.
- **Correctif prévu** : Activer `w:pageBreakBefore` sur le style `Titre1` (tous les chapitres `1–9`, `Références`, `Annexes A–D`) et supprimer uniquement les 5 paragraphes vides intercalaires (0 mot supprimé) avant ces `Titre1`.

### D3. Page titre encombrée (`P1`, `base_p001.png`) — **Majeur**
- **Constat XML & visuel** : Bien que `w:titlePg` soit présent dans `sectPr`, `footer3.xml` affiche le folio `1` en bas de la couverture et `header3.xml` injecte un tampon vertical gris arXiv dans la marge gauche. De plus, `header1.xml` et `footer1.xml` (`even`) sont vides.
- **Correctif prévu** : Vider proprement `header3.xml` et `footer3.xml` pour obtenir une page titre éditoriale immaculée sans en-tête ni folio ; harmoniser `header2.xml`/`footer2.xml` (et miroiter `header1.xml`/`footer1.xml`) avec la palette *HORIZON AGENTIQUE* (filet `#DDD5C7`, mention `MONOGRAPHIE DE RECHERCHE` en `#C84B31`, folio `Page X / Y` en `#0D1B2A`).

### D4. Paramètres linguistiques, césure française, veuves/orphelines et blocage COM — **Majeur**
- **Constat XML (`settings.xml`, `styles.xml`)** :
  - `<w:themeFontLang w:val="en-US" w:eastAsia="ja-JP"/>` et `<w:lang w:eastAsia="en-US"/>` dans `docDefaults` risquent de fausser la césure sur les styles basés sur le thème.
  - `<w:updateFields w:val="true"/>` déclenche une boîte de dialogue modale invisible bloquant l'ouverture Word COM sans interface.
  - `compatibilityMode="14"` ouvre le document en « Mode de compatibilité » Word 2010.
  - `w:widowControl` n'est explicitement déclaré ni dans `docDefaults`/`Normal` ni sur les paragraphes.
- **Correctif prévu** : Passer `themeFontLang` et `docDefaults` en `fr-CA`, conserver `autoHyphenation` avec `hyphenationZone="360"`, `consecutiveHyphenLimit="2"` et `doNotHyphenateCaps`, retirer `updateFields="true"` (la mise à jour des champs et TDM étant exécutée explicitement par Word COM puis enregistrée), passer `compatibilityMode="15"`, et expliciter `w:widowControl` sur `Normal` et tous les paragraphes courants.

### D5. Tableaux (59) : cohérence chromatique, coupures inter-pages et césures en colonnes étroites — **Majeur**
- **Constat XML & visuel (`base_p012.png`, `base_p018.png`, `base_p103.png`, `base_p104.png`)** :
  - `T03` (*Définition 1.1*) est le seul des 17 encadrés dépourvu de `<w:cantSplit/>`.
  - Les 33 tableaux de données utilisent un en-tête gris neutre `#F4F6F8` sans lien visuel avec *HORIZON AGENTIQUE*, un zébrage quasi imperceptible (`#FAFBFD` sur certains tableaux seulement) et aucune bordure de niveau table (`w:tblBorders`) assurant un filet propre lors d'une coupure inter-pages (visible au bas de `base_p018.png`).
  - Dans les tableaux denses à 7–8 colonnes (`T04`, `T06`, `T26`) et dans `Tableau A.1` (`T54`, 84 lignes avec URLs arXiv), la césure automatique coupe des mots courts (`de-`, `ma-`, `asym-`).
- **Correctif prévu** :
  - Uniformiser les 33 tableaux de données : en-tête `#0D1B2A` texte `#FAF8F4` gras `Segoe UI` avec filet inférieur accentué `#C84B31` (`1,25 pt`), `w:tblHeader` + `w:cantSplit` sur chaque `w:tr`, zébrage alterné `#F4F1EA` / `#FFFFFF`, filets horizontaux `#DDD5C7`, bordure haute/basse `#0D1B2A` au niveau `w:tblBorders`, marges internes calibrées (`w:tcMar`), `suppressAutoHyphens` sur les en-têtes, tableaux 7–8 colonnes et URLs.
  - Harmoniser les 17 encadrés sur les 3 familles sémantiques *HORIZON AGENTIQUE* (analytique/vérifié `#F4F1EA` + filet `#0D1B2A` ; prospectif `#EAF3F4` + filet `#1D6F78` ; alerte/exigence `#FBF1ED` + filet `#C84B31`) avec `cantSplit` partout (dont `T03`).
  - Habiller sobrement les 8 équations (`1×2`) avec fond papier `#F9F7F3`, filet gauche discret `#1D6F78` et numéro d'équation `(2.1)`–`(8.1)` en `#1D6F78`.

### D6. Figures, légendes, hyperliens et hiérarchie typographique — **Modéré**
- **Constat XML & visuel (`base_p020.png`, `base_p023.png`, `base_p087.png`)** :
  - Les 9 légendes de figures (`Lgende`) héritent `jc="both"` et n'ont ni `keepLines` ni `keepNext` vers la ligne `Source :` qui les suit.
  - Les hyperliens (`Lienhypertexte`) utilisent le bleu pur par défaut `#0000FF`, et les citations `[n]` le bleu `#1B365D`.
  - Les niveaux `Titre1` (`12,5 pt` `#0A0A0A`) et `Titre2` (`11 pt` `#111111`) manquent de contraste hiérarchique par rapport au corps (`10 pt`).
- **Correctif prévu** : Passer `Lgende` en `jc="left"`, `keepLines`, `suppressAutoHyphens` (et `keepNext` sur les légendes de tableaux et légendes de figures suivies d'une source), conserver `keepNext` + `keepLines` sur les 9 paragraphes d'images, harmoniser `Titre1` (`Georgia 15 pt` `#0D1B2A` + filet cuivre `#C84B31`), `Titre2` (`Georgia 12 pt` `#0D1B2A`), `Titre3` (`Georgia 10,5 pt` `#1D6F78`), corps (`Cambria 10 pt` `#1F242D`), hyperliens/citations (`#1D6F78`), et `keepLines` + `widowControl` + `suppressAutoHyphens` sur les 288 références.

---

## 3. Contrôle post-révision (`polish_docx.py` + export Word COM → `rapport.pdf`)

| Critère de contrôle | Source initiale (`119 p.`) | Version révisée (`121 p.`) | Statut |
| :--- | :--- | :--- | :--- |
| Intégrité textuelle (corps Chap. 1 → Annexe D) | `56 658` mots | `56 658` mots (`100,00 %` identique) | **PASS** |
| Tableaux / Figures / Références / Annexes | `59` / `9` / `288` / `4` | `59` / `9` / `288` / `4` | **PASS** |
| `w:tblHeader` (tableaux de données) & `w:cantSplit` (toutes lignes) | `33/33` & `402/403` (`T03` manquant) | `33/33` & `403/403` (`173` runs `#FAF8F4` + `4` citations `#D4A24C` sur `#0D1B2A`) | **PASS** |
| Césure française (`w:autoHyphenation` + `fr-CA`) & `w:widowControl` | `en-US` partiel, `widowControl` implicite | `fr-CA` partout, zone `360 dxa`, `widowControl` explicite | **PASS** |
| Page titre `P1` nette (`w:titlePg`, sans en-tête ni folio) | Folio `1` + tampon vertical arXiv | En-tête vide & pied vide (`([], [])`) | **PASS** |
| Pagination continue `Page X / 121` & signets PDF | `119 p.`, TDM avec numéros isolés | `121 p.`, `0` erreur de folio, `102` signets PDF | **PASS** |
| Pages blanches / Débordement horizontal / Titres orphelins | `0` / `0` / Ch. 7 à `y = 640 pt` | `0` / `0` / `0` (14/14 `Titre1` à `y = 72 pt`) | **PASS** |
| Figures détachées de leur légende | `0` (`Lgende` justifiée) | `0` (`9/9` images liées + `Lgende` ferrée à gauche) | **PASS** |
| Inspection visuelle PNG (`pages_sample/`) | — | `11` planches inspectées + passes correctives (TDM `9.1.1–9.1.2`, 8 col. `Tableau 2.2`, `Annexe A–D`, contraste `#D4A24C` des citations en en-têtes `#0D1B2A`) | **PASS** |

