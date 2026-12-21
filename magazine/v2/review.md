# Évaluation éditoriale et artistique indépendante — *HORIZON AGENTIQUE* (`v2`)

- **Édition évaluée** : `magazine/v2/` (29 pages US Letter — HTML, PDF et 29 planches PNG inspectées intégralement)
- **Référentiel appliqué** : `magazine/METRICS.md` (Lisibilité 35 %, Rétention 35 %, Style visuel 30 %, plancher 80 % par axe, plafonnement ≤ 8,0/10 si défaut critique)
- **Note globale finale** : **9,35 / 10**
- **Verdict officiel (seuil ≥ 9,0 / 10)** : **PASS — Prêt pour publication / kiosque**
- **Règles de plafonnement déclenchées** : **Aucune (0 / 3)**

---

## 1. Tableau récapitulatif des notes

| Axe d'évaluation | Poids | Part automatisée (`metrics.json`) | Part qualitative indépendante | Note finale | % de l'axe | Plancher (80 %) | Statut |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Lisibilité** | 35 % | 3,00 / 3,00 | 0,35 / 0,50 | **3,35 / 3,50** | 95,7 % | ≥ 2,80 | **PASS** |
| **2. Rétention des lecteurs** | 35 % | 1,80 / 1,80 | 1,55 / 1,70 | **3,35 / 3,50** | 95,7 % | ≥ 2,80 | **PASS** |
| **3. Style visuel** | 30 % | 0,80 / 0,80 | 1,85 / 2,20 | **2,65 / 3,00** | 88,3 % | ≥ 2,40 | **PASS** |
| **TOTAL** | **100 %** | **5,60 / 5,60** | **3,75 / 4,40** | **9,35 / 10,00** | **93,5 %** | **≥ 9,00** | **PASS** |

### Détail de la notation qualitative indépendante (3,75 / 4,40 — 85,2 %)

- **1.5 Acronymes et clarté terminologique (0,35 / 0,50)** : Prose journalistique très fluide en français canadien (`16,49 mots/phrase`, `Kandel-Moles = 68,1`, `0 mur > 180 mots`) et décodage contextuel exemplaire de la quasi-totalité des sigles (`ACID`, `AGAC`, `ANP`, `API`, `BMS`, `CANAFE`, `CDR`, `DOD`, `EBOT/ECOT`, `FNOL`, `HNWI`, `ILD`, `KYC/KYP`, `LEI`, `RTW`, `SIRH`) complété par 24 entrées au glossaire (P28). Retrait mesuré pour **5 sigles/références spécialisés non explicités** ni en prose ni au glossaire (`RTT` dans le bandeau P07, `CAISI`/`NIST CAISI` P22/P27, `WIMSE` P07/P09/P26, `RTGS` P25 et l'arrêt `SCHUFA` P22) et une légère hétérogénéité d'écriture monétaire (`9,2 milliards $` vs `9,2 G$ CAD`).
- **2.3 Accroches narratives et scannabilité (0,60 / 0,70)** : Ouvertures très incarnées et rythmées (virement du dimanche à 2 h 14 sur le RTR en P10, 9 h dans un bureau de gestion privée à Montréal en P13, pharmacie du coin vs télécopie médicale en P16, orage de grêle estival en P18), titrage vif, balises récurrentes efficaces (`REPÈRE CANADA`, `EN CLAIR`, `CAS VÉCU`, `ATTENTION`). Léger retrait pour la répétition sur deux pages consécutives des trois horizons 2027–2031 (frise au bas de P25 puis partie supérieure de `FIG. 8` en haut de P26) et le retour fréquent des mêmes trois statistiques phares (`> 40 %`, `6 % EBIT`, `1er mai 2027`).
- **2.4 Exactitude factuelle & démarcation temporelle (0,95 / 1,00)** : **50 affirmations chiffrées, dates légales et déploiements audités — 0 erreur factuelle, 0 chiffre inventé, 0 piège de l'Annexe D réintroduit, 0 signe `$` perdu** (30/30 HTML + SVG). Frontière **Vérifié ≤ 20 déc. 2026** vs **Prospective 2027–2031** irréprochable grâce au code bicolore sarcelle/cuivre appliqué partout. Micro-retrait de `0,05` pour un léger amalgame dans une cellule du tableau de P09 (`Scaffold-Fill-Verify` réunissant `-49,3 à -74,2 %` et `3,5× moins de jetons`, issus de deux études distinctes pourtant bien différenciées dans la prose juste au-dessus).
- **3.1 Couverture magazine pleine page (0,65 / 0,70)** : Véritable couverture de kiosque (P01) pleine page US Letter sans marges blanches, masthead *Playfair Display* blanc très statutaire, illustration isométrique `cover_hero.png` cohérente et exempte de texte parasite, contraste WCAG AAA sur gradient sombre pour le grand titre et les 4 accroches, code-barres éditorial `HS-2026-12 · QC/CA`. Micro-réserve : la fin du sous-titre blanc effleure une arête claire de l'illustration sans compromettre sa lisibilité.
- **3.2 Cohérence de la direction artistique & équilibre vertical (0,48 / 0,70)** : Charte chromatique unifiée (marine profond, sarcelle, cuivre/terracotta, or, papier ivoire), hiérarchie *Playfair Display / Inter / JetBrains Mono* maîtrisée, 4 gabarits d'ouverture distincts (typographique, *hero* pleine largeur, *split* asymétrique, bannière surimprimée), grilles de cartes soignées (P15, P24). **Principal point perfectible du numéro** : la règle CSS `.page-balanced` (`margin-block-start: auto` sur le dernier bloc) crée sur **P18** un couloir ivoire vide d'environ **25–28 %** de la hauteur entre le court texte d'ouverture et le bandeau sombre collé en bas (masqué par le calcul DOM `occupancy = 1.0`), phénomène retrouvé de manière plus modérée sur **P13** (~18–20 %), **P14** (~18 %), **P20** (~18 %), **P10** (~16 %) et **P02** (~16 %). Le blanc tournant moyen (`37,8 %`) dépasse légèrement la cible `25–35 %`, et les lettrines étroites (`I`, `U`) laissent un infime jour à droite.
- **3.3 Pertinence et lisibilité des visuels personnalisés (0,72 / 0,80)** : Les 6 illustrations PNG forment une collection artistique remarquablement homogène sans aucun texte généré corrompu. Les 8 infographies vectorielles SVG (`FIG. 1` à `FIG. 8`) affichent **0 chevauchement**, une précision chiffrée totale et une grande clarté graphique (mention spéciale à `FIG. 3`, `FIG. 5` et `FIG. 6`). Légère réserve sur le corps fin (~6,5–7 pt équivalent) des lignes de sources et de quelques sous-étiquettes dans les SVG les plus denses (`FIG. 1`, `FIG. 2`, `FIG. 5`).

### Contrôle des règles de plafonnement (`METRICS.md`, section 5)

1. **Défaut visuel critique** : **Non déclenché** — 0 débordement, 0 texte tronqué (Sommaire 0/22), 0 chevauchement SVG, 14/14 actifs valides, 0 page < 40 mots (min. 308 mots intérieurs), 12/12 entrées du Sommaire synchronisées aux folios réels.
2. **Fait déformé / rupture probatoire** : **Non déclenché** — 0 erreur factuelle sur 50 points vérifiés, 0 date promulguée erronée, 0 erreur purgée de l'Annexe D réintroduite, frontière vérifié/prospectif respectée partout.
3. **Couverture médiocre** : **Non déclenché** — couverture P01 (et 4e de couverture P29) de calibre kiosque.

---

## 2. Forces majeures constatées

1. **Rigueur probatoire rare pour un objet magazine** : La double signature chromatique **sarcelle** (*Vérifié ≤ 20 déc. 2026*) vs **cuivre** (*Prospective 2027–2031*) — expliquée dès l'Édito (P02) et le Sommaire (P03), puis déclinée dans chaque pastille, bandeau chiffré, tableau et SVG — élimine toute ambiguïté entre état de l'art et projection. Les 8 pièges documentés dans `notes_audit_a_ne_jamais_reintroduire` sont tous déjoués avec exactitude.
2. **Infographies SVG de niveau *The Economist* / *Financial Times*** : Les 8 schémas vectoriels (`FIG. 1` à `FIG. 8`) ne sont pas décoratifs : ils condensent les équations de fiabilité composée (`FIG. 3`), la pile 6 couches AAIF (`FIG. 2`), la convergence prudentielle 2025–2028 sur 3 couloirs géographiques (`FIG. 5`) et la défense OWASP/MCP-38 (`FIG. 6`) avec zéro collision typographique.
3. **Direction artistique cohérente et couvertures mémorables** : L'identité visuelle (ivoire chaud, marine d'encre, terracotta, or discret) unifie couvertures (P01/P29), 6 illustrations architecturales sans artefact et typographie éditoriale. La variété des 4 styles d'ouvertures casse la monotonie d'un long dossier de 29 pages.
4. **Accessibilité journalistique sans dilution technique** : Transformer une monographie de 9 chapitres, 288 références et 83 prépublications arXiv en un texte à `Kandel-Moles = 68,1` et `16,49 mots/phrase`, ancré au Canada/Québec (BSIF E-23, AMF, Loi 25, RTR, FDX/CDBA, ATON, CSIO, TELUS eClaims) et agréable à lire d'une traite, constitue une vraie réussite éditoriale.
5. **Finition technique irréprochable sur la chaîne JSON → HTML → PDF** : Intégrité totale des signes `$` (30/30 en HTML + SVG), synchronisation exacte du Sommaire (12/12), zéro veuve disgracieuse ni débordement de colonne.

---

## 3. Audit visuel et éditorial page par page (`P01` à `P29`)

| Page | Section / Article | Verdict visuel & éditorial | Constats précis (PNG inspecté) |
| :---: | --- | --- | --- |
| **P01** | Couverture (`cover_hero.png`) | **Excellent** | Pleine page US Letter sans bordure, masthead puissant, contraste WCAG AAA sur 4 accroches structurées, zéro texte parasite, code-barres `HS-2026-12 · QC/CA`. Fin du sous-titre blanc frôlant légèrement une arête claire de l'illustration. |
| **P02** | Éditorial | **Très bon** | Bonne entrée éditoriale, encadré `MODE D'EMPLOI PROBATOIRE` indispensable dès l'ouverture, bandeau sombre de 4 chiffres-chocs. Couloir blanc d'~16 % entre les colonnes centrales et le bandeau collé en bas ; léger jour à droite de la lettrine `I`. |
| **P03** | Sommaire | **Excellent** | Sommaire asymétrique lisible et complet, 0 troncature sur les 22 blocs/entrées, pastilles probatoires alignées, 12/12 folios exacts, encadrés `PARCOURS PAR RÔLE` et `REPÈRES PROBATOIRES` très utiles. |
| **P04** | Chap. 1 — Autonomie (`FIG. 1`) | **Excellent** | Ouverture typographique + exergue + `FIG. 1` (`L0–L5`) d'une propreté exemplaire. Zéro chevauchement, distinction nette 2026 (L0–L2) vs 2027–2031 (L3–L5). Léger jour sur la lettrine `U`. |
| **P05** | Chap. 1 — Suite & synthèse | **Très bon** | Rythme équilibré (2 colonnes → encadré `EN CLAIR` + texte → tableau 5 bascules → boîte sombre `À retenir`). Signes `$` tous présents (`98,3 billions $ US`, `157 milliards $`, `9,2 milliards $`). |
| **P06** | Chap. 2 — Architecture (ouverture) | **Excellent** | Belle ouverture *hero* pleine largeur (`art_tech_protocols.png`), palette raccord avec P01, zéro artefact, 2 colonnes équilibrées, lettrine `L'` propre. |
| **P07** | Chap. 2 — Pile 6 couches (`FIG. 2`) | **Excellent** | `FIG. 2` très claire (C1–C6 + 3 blocs transversaux AAIF/Zero Trust/OTel avec espaces `gen_ai.agent.*, mcp.*, a2a.*`). Exergue efficace et bandeau chiffré clair en pied ; seul sigle `RTT` non relié explicitement à « allers-retours ». |
| **P08** | Chap. 2 — Fiabilité (`FIG. 3`) | **Excellent** | Infographie phare du numéro (`FIG. 3`) : 5 courbes et étiquettes exactes (`99,38 %`, `98,03 %`, `59,87 %`, `59,56 %`, `34,87 %`) sans collision + tableau 6 bancs d'essai très lisible. |
| **P09** | Chap. 2 — Zero Trust & patrons | **Très bon** | Encadré `SÉCURITÉ ZERO TRUST` dense et percutant, tableau 4 patrons + boîte `À retenir` bien calée. Micro-imprécision : la cellule `Scaffold-Fill-Verify` amalgame `-49,3 à -74,2 %` et `3,5× moins de jetons` (issus de 2 études distinctes) ; sigle `WIMSE` non décodé. |
| **P10** | Banque 24/7 (ouverture) | **Très bon** | Illustration architecturale (`art_banking_pulse.png`) très réussie, accroche narrative forte (« Un dimanche à 2 h 14 »), bandeau chiffré lisible (`10 M$ US`, `170 G$ US`). Couloir blanc d'~16 % au-dessus du bandeau sombre. |
| **P11** | Banque 24/7 — Suite | **Excellent** | Une des pages les mieux rythmées du magazine : alternance texte/encadré `REPÈRE CANADA` (RTR), 2 colonnes (CDBA/FDX vs FiDA), exergue + texte (BIAN/AP2/TAP), 2 colonnes (Evident AI / SR 26-2). Zéro vide maladroit. |
| **P12** | Banque 24/7 — Fin | **Excellent** | Tableau 5 chantiers, encadré pleine largeur `ATTENTION — MUR DÉTERMINISTE` sur 2 colonnes de puces, exergue et boîte `À retenir` en 2 colonnes. Densité idéale. |
| **P13** | Gestion de patrimoine (ouverture) | **Très bon** | Ouverture *split* asymétrique très réussie (`art_wealth_bridge.png` + cartouche titre beige), excellente scène d'ouverture montréalaise. Couloir blanc d'~18–20 % entre la prose et le bandeau sombre collé en bas. |
| **P14** | Patrimoine — Suite | **Bon à Très bon** | Double bloc asymétrique efficace (`REPÈRE CANADA` ATON/Fundserv vs ACATS, puis `CAS VÉCU` RBC/Merrill/UBS) ; distinction explicite `Canoe Intelligence` vs `Canoe Financial`. Couloir blanc d'~18 % avant l'exergue collé en bas. |
| **P15** | Patrimoine — 9 déploiements | **Excellent** | Superbe grille 3×3 des 9 déploiements vérifiés (UBS exact sur `STAAT Insights` et `UBS Red`, zéro mention de TRIO), suivie du devoir fiduciaire, encadré `ATTENTION` et `À retenir`. Page dense, structurée et très lisible. |
| **P16** | Assurance de personnes (ouverture) | **Excellent** | Ouverture typographique sans image qui varie le rythme, accroche parlante (pharmacie vs télécopie), bandeau sombre au milieu de page évitant tout vide en pied, `REPÈRE CANADA` (CPhAPCS, CDAnet v4, TELUS eClaims 25 professions). |
| **P17** | Assurance de personnes — Fin | **Excellent** | Encadré `ATTENTION` (Loi 25, biométrie LCCJTI 60 j, caps 2027), texte mainframes/COBOL, tableau 2026→2031, exergue et `À retenir`. Équilibre vertical impeccable. |
| **P18** | IARD & Réassurance (ouverture) | **Bon (point à polir)** | Bannière éditoriale avec surimpression (`art_insurance_shield.png`) très impactante et lisible. **Mais** les 2 courts paragraphes laissent un **couloir blanc d'~25–28 %** avant le bandeau sombre collé en bas par `.page-balanced` : c'est le principal déséquilibre vertical du numéro. |
| **P19** | IARD — Suite & 9 assureurs | **Excellent** | Mise en page très maîtrisée : CSIO (> 43 000 courtiers, Z-codes), `EN CLAIR` réassurance (GRLC/Ruschlikon), `ATTENTION` collusion, Travelers sans extrapolation interdite, tableau exactement 9 assureurs IARD. |
| **P20** | IARD — Synthèse 4 secteurs (`FIG. 4`) | **Très bon** | `FIG. 4` très claire, lisible et exacte (barres 2026 → losanges 2031, verrous par secteur). Couloir blanc d'~18 % entre la légende de `FIG. 4` et la boîte `À retenir` collée en bas. |
| **P21** | Réglementation (ouverture + `FIG. 5`) | **Excellent** | Ouverture nette + `REPÈRE CANADA / QUÉBEC` + `FIG. 5` remarquable : frise 2025–2028 en 3 couloirs, ligne de coupure `20 DÉC. 2026`, jalon rouge `1er MAI 2027`, divergence `Fed SR 26-2`, 0 chevauchement. |
| **P22** | Réglementation & Cyber (`FIG. 6`) | **Excellent** | Bandeau chiffré en tête, encadré `Effet cliquet et décorrélation`, prose Europe/OWASP, et `FIG. 6` (6 couches de défense mappées à ASI01–ASI10) d'une clarté remarquable. Micro-détail : `SCHUFA` et `CAISI` gagneraient à être glosés en 3 mots. |
| **P23** | Économie & FinOps (`FIG. 7`) | **Excellent** | Ouverture fluide, encadré `EN CLAIR` CPCT/B-10 et `FIG. 7` très lisible (barres TCA, bloc `55–70 %`, bascule SaaS par siège → action `0,10 $ US` → issue, paradoxe ROI). Équilibre quasi parfait. |
| **P24** | FinOps — 6 métiers & 3LoD | **Excellent** | Bandeau chiffré, exergue + prose SaaS/Gartner/McKinsey, très belle grille 3×2 des 6 métiers reconvertis, tableau cible Centre IA fédéré / AgentOps / 3LoD. Page riche et parfaitement équilibrée. |
| **P25** | Prospective 2031 (ouverture) | **Très bon** | Pastille cuivre unique, très belle illustration `art_horizon_2031.png`, prose posant la frontière post-20 déc. 2026 et le noyau L0 invariant, frise 3 horizons en bas. Vide modéré (~13 %) et sigle `RTGS` non décodé. |
| **P26** | Prospective 2031 (`FIG. 8` & scénarios) | **Très bon** | `FIG. 8` lisible reliant H1–H3 aux 3 scénarios A/B/C et aux 12 signaux faibles, suivie des 3 cartes ComEx (Budget/Talents/Gouvernance). Léger effet de répétition visuelle sur H1–H3 juste après P25 et vide d'~15 % avant les cartes. |
| **P27** | Prospective 2031 — Signaux & plan | **Excellent** | Deux tableaux denses mais limpides (12 signaux faibles + plan d'action sans regret en 5 rôles, enrichissant les 4 rôles C-suite par les Lignes d'affaires), conclusion forte, exergue et 4 piliers en pied. Sigle `NIST CAISI` non développé. |
| **P28** | Carnet final — Glossaire 24 mots | **Excellent** | Grille 3 colonnes ultra-propre de 24 repères tirés de l'Annexe C, ancrée par l'encadré méthodologique des 288 sources / 83 arXiv / 337 interventions d'audit. Très bonne respirabilité (~14 % avant l'encadré). |
| **P29** | Quatrième de couverture | **Excellent** | Clôture magistrale raccord avec P01 : fond marine profond, 5 vérités numérotées `01`–`05` à filet or, bandeau probatoire et colophon précis. Objet imprimé crédible de bout en bout. |

---

## 4. Audit de fidélité factuelle (50 points vérifiés + 8 pièges Annexe D)

### A. Vérification des 8 pièges de l'Annexe D (`notes_audit_a_ne_jamais_reintroduire`)

| # | Piège à éviter (`key_facts.json`) | Résultat dans `v2` (HTML + 8 SVG) | Statut |
| :---: | --- | --- | :---: |
| 1 | UBS : ne jamais citer « TRIO » ; citer STAAT Insights (~90 %, ~1 200 h/sem), UBS Red (~60 000 docs), M365 Copilot | 0 occurrence de `TRIO` ; P14, P15 et `FIG. 4` citent exactement STAAT Insights (~90 %, ~1 200 h/sem) et UBS Red (~60 000 docs) | **OK** |
| 2 | Travelers : ne pas extrapoler « 24/7 sans attente » ni « pics CAT » | 0 occurrence ; P19 couvre exactement déclaration auto FNOL, photos/atelier/location et bascule humaine en tout temps | **OK** |
| 3 | TELUS Santé eClaims : 25 professions en 2026 (et non 16) | P16 et `FIG. 4` indiquent exactement **25 professions** (0 mention de 16) | **OK** |
| 4 | HL7 FHIR Da Vinci CDex v2.1.0 & PDex v2.2.0 sur FHIR R4 (cœur R5) | P16 (`cœur R5` ; `CDex v2.1.0 et PDex v2.2.0 sur FHIR R4`) et P28 (`Da Vinci sur R4`) exacts | **OK** |
| 5 | Geneva Association (10 déc. 2026, n=53) : 2/3 ROI+, <50 % baisse coûts, 80 % jetons top 3, 71 % semi-autonome | P16 (`71 %` semi-autonomes), P18 (`80 %` jetons top 3), P20 & P24 (`deux tiers` ROI+, `< 50 %` coûts nets) exacts | **OK** |
| 6 | OpenTelemetry GenAI : `gen_ai.agent.*`, `mcp.*`, `a2a.*` (jamais `gen_ai.action.*` ni `gen_ai.team.*`) | 0 occurrence interdite ; P09, `FIG. 2` et `FIG. 6` citent exactement `gen_ai.agent.*, mcp.*, a2a.*` | **OK** |
| 7 | Assureurs IARD au Tableau 6.2 : exactement 9 (et non 11) | 0 mention de 11 ; P18, P19 et `FIG. 4` documentent exactement 9 assureurs IARD | **OK** |
| 8 | Canoe Intelligence (acquis Bloomberg 1er oct. 2026) ≠ Canoe Financial (Calgary) | P14 distingue explicitement `Canoe Intelligence` (> 1,5 M docs/mois, > 44 000 fonds, > 11 billions $ US) du gestionnaire calgarois `Canoe Financial` | **OK** |

### B. Échantillonnage de 50 faits chiffrés, dates réglementaires et déploiements (`key_facts.json` & `_source/chapters/`)

1. **P02 / P05 / P12 / P24** : Gartner > 40 % de projets annulés fin 2027 (~130 vrais acteurs) — *Prospective* → **Exact** (`key_facts.json` L44).
2. **P02 / P07 / P08** : SWE-Quant 72,0 % d'échecs silencieux (200 tâches, 26 847 tests, 19 modèles, < 60 % résolution, 9,7 % bogues SE) → **Exact** (L53, L180).
3. **P02 / P05 / P11 / P17 / P21 / P22 / P25 / P27 / P28 / P29** : Entrée en vigueur conjointe BSIF E-23 & AMF IA le **1er mai 2027** → **Exact** (L272).
4. **P02 / P23 / P24** : McKinsey 6 % « AI high performers » (≥ 5 % EBIT), 80 % gain personnel, ~20 % brident l'usage pour les coûts → **Exact** (L46).
5. **P05 / P10 / P11 / P20** : SWIFT CBPR+ ISO 20022 clos le 22 nov. 2025, > 98 % d'adoption, > 4,77 M/jour, > 220 pays → **Exact** (L52, L193, L258).
6. **P05 / P13 / P20** : Richesse HNWI 98,3 billions $ US ; 17 % expérience fluide ; 97 % tranches rigides ; ~69–70 % temps administratif (41 % routinier) → **Exact** (L48).
7. **P05 / P16 / P20** : ACCAP 157 G$ CAD en 2025 (+10 %, > 430 M$/jour), 27 M Canadiens couverts, > 18 G$ médicaments, ~1,1 G$ santé mentale (+160 % en 5 ans) → **Exact** (L50).
8. **P05 / P18 / P20** : BAC/CatIQ pertes météo > 9,2 G$ CAD en 2024 (12× moyenne 2001–2010), > 2,4 G$ en 2025, > 3,7 G$ été 2026 (3e record) → **Exact** (L51).
9. **P06 / P07** : AAIF créée le 9 déc. 2025, 10 projets ouverts en oct. 2026 ; MCP sans état 28 juil. 2026 (2 RTT / 0 chaud vs 3 RTT / 230 ms ; 24–107 jetons/outil ; 200 outils = 11 % fenêtre 200k) → **Exact** (L89–108).
10. **P06 / P07** : A2A fusionne ACP le 25 août 2025, v1.0.0 stable le 12 mars 2026, intégré AAIF le 27 août 2026, 1 RTT / 61 ms → **Exact** (L118–120).
11. **P07 / P08** : Fiabilité composée k = 10 étapes : `34,87 %` (p=0,90, δ=0), `59,56 %` (δ=0,50, r=2), `59,87 %` (R_max δ=0,50 et p=0,95 δ=0), `98,03 %` (p=0,90, δ=0,99, r=2), `99,38 %` (p=0,95, δ=0,99, r=2) → **Exact** (L161–175).
12. **P07 / P08** : Finance Last Exam (28 mandats, 89 portes) chute 49,8 → 27,6 (0/8 ≥ 40/100) ; playbooks +12,2 à +23,8 pts → **Exact** (L178).
13. **P07 / P08** : BankGateBench (558 scénarios) : 46,6 % max résolus, 26,7 % d'approbations omises → **Exact** (L179).
14. **P08** : NovaHarness écart-type 10 pts, variance jetons jusqu'à 9,24× → **Exact** (L181).
15. **P08 / P12** : Credit Multi-Agent (300 notes) : 2,2–2,4× jetons, hausse faux positifs (4/4) → **Exact** (L182).
16. **P08** : Muse Assurance : 80 % des soumissions reposent sur faits inventés → **Exact** (L183).
17. **P09 / P22** : CapProof 185/200 attaques stoppées (~80 ms) ; MCPCrawler > 50 % serveurs publics fragiles ; MCPApps 37,2 % HITL bloquant (1 723 apps) → **Exact** (L109–110, L282).
18. **P09 / P22** : SCAN-MCP 31,05 % de failles par chaînes implicites sur 10 121 serveurs ; AgentThread 30 failles MCP+A2A ; MCPTox 72,8 % (45 serveurs / 353 outils) → **Exact** (L111, L120, L282).
19. **P09 / P22** : LotAGuard 16/16 attaques ; NovaFabric +1,9 % ; Exhibit 36/36 réponses ; CaMeL 77 % AgentDojo ; SemFW 100 % → ≤ 4,2 % ; ATP 500/500 ; ATI 43 % → 84 % → **Exact** (L281–290).
20. **P09** : Locksmith COBOL-Java 33 429 lignes, 95,7 % couvert, 47,6 % sans arrondi ; Scaffold-Fill-Verify −49,3 à −74,2 % ; orchestration COBOL déterministe 3,5× moins de jetons → **Chiffres exacts** (micro-amalgame de cellule relevé en P09, L184–186).
21. **P10 / P11 / P21** : RTR Canada désigné 8 nov. 2026, lancé 9 nov. 2026, plein volume T3 2027, > 9 Canadiens sur 10 d'ici nov. 2027 → **Exact** (L268).
22. **P10 / P11** : Fedwire ISO 20022 big bang 14 juil. 2025 (adresses structurées reportées à nov. 2027) ; FedNow plafond 10 M$ US, > 1 400 participants → **Exact** (L193, L256).
23. **P10 / P12 / P24** : McKinsey 170 G$ US de profits bancaires à risque sur 10 ans ; pionniers −20 % coûts et +4 pts ROTE → **Exact** (L47).
24. **P11 / P21** : CDBA sanctionnée 26 mars 2026 ; FDX désigné TSB le 20 nov. 2026 (> 114 M comptes, ~9 M Canadiens en screen scraping) ; amendement BSIF B-10 nov. 2026 → **Exact** (L196, L262, L269).
25. **P11 / P21 / P22** : Retrait FiDA UE le 4 nov. 2026 ; SEPA Instant (< 10 s) + VoP actifs dès 2025 → **Exact** (L253, L267).
26. **P11** : BIAN 14.0 publié mars 2026 ; Evident AI Banks 2026 (+26 %, JPMorgan #1 mondial, UBS #1 Europe / 6e mondial, RBC #1 Canada) → **Exact** (L194, L207, L211–212, `ch03.md`).
27. **P12 / P21 / P22 / P25 / P26** : Transition T+1 UE/R.-U./Suisse le **11 octobre 2027** → **Exact** (L273).
28. **P13 / P24** : BCG > 140 G$ US chute boursière IA fiscale ; potentiel −25 à −30 % coûts (−3 à −6 bps) ; croissance revenus 2,4× supérieure → **Exact** (L49, `ch04.md`).
29. **P13 / P15** : Vanguard 2e rang Evident AI Asset Management 2026 ; Direct Indexing / TLH 1 à 2 %/an d'alpha fiscal → **Exact** (L213).
30. **P14 / P15** : Morgan Stanley 98 % adoption Assistant, ~30 min/rencontre Debrief ; RBC Assist 100 % conseillers Canada (30–40 min), > 72 000 employés, AI Group fév. 2026 → **Exact** (L206–207).
31. **P14 / P15** : BNY Eliza 96–98 % adoption, > 20 000 bâtisseurs, > 160 cas 2026, > 130 employés numériques, −75 % revue juridique (> 3 000 contrats) → **Exact** (L210).
32. **P14 / P15** : Bank of America / Merrill > 3,2 milliards d'interactions Erica, AI-Powered Meeting Journey (mars 2026) jusqu'à 4 h/rencontre → **Exact** (L214).
33. **P15** : Avis conjoint 31-368 ACVM/OCRI (déc. 2025, 105 firmes) ; archivage 7 ans OCRI ; retrait SEC PDA (juin 2025) → **Exact** (L255, L260).
34. **P16 / P17** : CPhAPCS ~475 M réclamations/an ; CDAnet v2 rejetée le 1er avr. 2026 (COB 07) ; Manuvie MAUDE ~2 min, ChatMFC > 75 % ; iA FICO > 50 % (cible 80 % en 2030) → **Exact** (L201, L219–220).
35. **P17 / P23** : Modernisation mainframe vie McKinsey avr. 2026 : 20–50 % découverte, 15–90 % tests, −30 à −40 % coût par police post-sortie → **Exact** (L380).
36. **P17 / P21 / P28** : Loi 25 art. 12.1, LCCJTI art. 44–45 préavis biométrique 60 j CAI, amendes jusqu'à 10 M$ CAD ou 2 % CA mondial → **Exact** (L248).
37. **P18** : Swiss Re Institute (10 déc. 2026, 224 assureurs) : 67 % citent l'IA en appels de résultats (vs 29 % en 2025) → **Exact** (`ch06.md`).
38. **P19** : CSIO > 43 000 courtiers, 14 segments CL, > 380 codes BAC (cyber ≤ 1 M$ & E&O), Acturis Or janv. 2026, retrait Z-codes fin 2026 → **Exact** (L202).
39. **P19** : Gartner 70 % abandon agents maison d'ici 2028 ; Applied Epic Conductor (29 sept. 2026), Guidewire Agentic Core (27 oct. 2026), Duck Creek/Send (7 juill. 2026, > 26 G$ GWP), Majesco 13 agents → **Exact** (L45, L237–241).
40. **P19** : ACORD GRLC Gen 2.0 (avr. 2025) ; Travelers vocal (18 févr. 2026) ; Allianz Project Nemo (7 agents, < 500 $ AUD, −80 % délais, L4) ; Bain ~1/3 temps souscripteur ; Roy & Singh 11,3 % → 3,8 % → **Exact** (L198, L230–231, L326, `ch06.md`).
41. **P19 / P20** : Intact Lab > 575 modèles / > 600 experts ; Lemonade 96 % FNOL / ~55 % STP ; AXA Suisse Shift Claims 60 % auto / −30 % délais / −3 % coûts ; Chubb ratio combiné 85,7 % (2025) → **Exact** (L226–234).
42. **P20** : Gains prospectifs IARD 2031 : −1,5 à −4,0 pts ratio combiné, −25 à −45 % coût unitaire, −50 à −75 % délais standards ; vie 70–85 % STP → **Exact** (L376–379).
43. **P21 / P22** : C-27 caduc le 6 janv. 2025 ; C-36 juin 2026 ; Règl. UE 2026/1744 (27 juil. 2026, +16 mois) fixant EU AI Act Ann. III 5(b)/5(c) au **2 déc. 2027** et Ann. I au **2 août 2028** → **Exact** (L252, L265, L274–275).
44. **P21 / P22** : DORA (17 janv. 2025), notification 4 h / 24 h / 72 h, TLPT, **19 CTPPs** désignés le 16 déc. 2026 → **Exact** (L254, L271).
45. **P21 / P22** : Fed SR 26-2 (17 avr. 2026, banques > 30 G$ US) exclut GenAI/agentique du MRM formel ; NAIC 30 juridictions ; FSB 12 pratiques (15 oct. 2026) endossé par BSIF → **Exact** (L264, L266, `ch07.md`).
46. **P22** : Kohli (oct. 2026) monoculture ~2,0 décideurs indépendants, pertes extrêmes ×1,47 à ×1,90, décorrélation −63 % liquidations extrêmes → **Exact** (L294–295).
47. **P23 / P24** : TCA 30–45 % / 25–35 % / 15–25 % / 15–30 %, sortie/raisonnement 3×–5× l'entrée, coûts hors inférence 40–60 % (harnais) et 55–70 % (finance réglementée) → **Exact** (L310–316).
48. **P23 / P24** : Salesforce Flex Credits (15 mai 2025) = 20 crédits / 0,10 $ US par action (500 $ / 100k) en sus de 2 $ US/conversation ; Deloitte récupération 2 à 4 ans (n = 1 854) vs 7–12 mois TI → **Exact** (L54, L320).
49. **P26 / P27** : Scénarios A (> 5–8 % EBIT), B (silos H1–H2), C (choc / moratoire H1) et mappage exact des 12 signaux faibles (#1,2,5,6,9,10 → A ; #3,7,11 → B ; #4,8,12 → C) → **Exact** (L350–367).
50. **P28 / P29** : Corpus 288 références (201 en 2026, 55 en 2025), 83 prépublications arXiv (56/19/7/1), 337 interventions d'audit (22 critiques, 64 majeures, 251 mineures), 84 entrées Annexe C → **Exact** (L14–28, `ch10_back.md`).

---

## 5. Pistes d'affinage optionnelles (si une `v3` était envisagée)

Bien que la `v2` dépasse nettement le seuil de validation (**9,35 / 10 — PASS**, **0 défaut bloquant**), voici six retouches ciblées qui permettraient d'approcher la perfection de kiosque (~9,7/10) :

1. **[Moyen — Maquette / CSS (`P18`, puis `P13`, `P14`, `P20`, `P10`)]** : Réduire le couloir ivoire créé par `.page-balanced` (`margin-block-start: auto`). Sur **P18**, ajouter soit un court 3e paragraphe narratif (45–55 mots) ou une citation d'exergue sous les deux paragraphes, soit une contrainte `max-height` / `gap` plafonné afin d'éviter un vide > 15 % au-dessus du bandeau sombre.
2. **[Moyen — Éditorial (`P07`, `P09`, `P22`, `P25`, `P27`)]** : Expliciter à leur première apparition les 5 sigles/références orphelins : « aller-retour (*RTT*) » en P06/P07, « *WIMSE* (identité de charges de travail IETF) » en P09, « l'arrêt européen *SCHUFA* (interdisant le score de crédit automatisé opaque) » en P22, « *NIST CAISI* (institut américain des standards IA) » en P22/P27, et « règlement brut en temps réel (*RTGS*) » en P25.
3. **[Faible — Éditorial (`P09`)]** : Dans la cellule `Scaffold-Fill-Verify` du tableau « Quatre patrons d'intégration » (P09), clarifier que `-49,3 à -74,2 %` vient de *Scaffold-Fill-Verify* et `3,5× moins de jetons` de l'orchestration COBOL déterministe (ou déplacer cette seconde preuve sur la ligne *Strangler Fig*).
4. **[Faible — Rythme éditorial (`P25`–`P26`)]** : Alléger la redondance entre la frise textuelle H1/H2/H3 au bas de P25 et la moitié supérieure de `FIG. 8` en haut de P26 (par ex. en orientant P25 vers les conditions de passage entre horizons plutôt que le même inventaire de jalons).
5. **[Faible — Typographie (`P02`, `P04`, `P10`, `P13`, `P21`, `P23`)]** : Ajuster légèrement `padding-inline-end` / `margin-inline-end` sur `.lead-paragraph--narrow-cap::first-letter` pour supprimer le léger jour après les lettrines étroites (`I`, `U`), et harmoniser la notation monétaire (`9,2 G$ CAD` vs `9,2 milliards $`).
6. **[Faible — Infographies SVG (`FIG. 1`, `FIG. 2`, `FIG. 5`)]** : Rehausser de +0,5 à +1 px la taille des lignes `Sources :` en bas des SVG les plus denses pour un confort optimal à l'impression papier.
