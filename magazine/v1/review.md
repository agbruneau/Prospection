# Évaluation éditoriale et artistique indépendante — *HORIZON AGENTIQUE* (`v1`)

- **Évaluateur** : Réviseur éditorial et directeur artistique indépendant (non impliqué dans la rédaction ni la mise en page de `v1`)
- **Version auditée** : `magazine/v1/` (`magazine.pdf`, `magazine.html`, 29 planches PNG `page-01.png`–`page-29.png`, 3 fichiers de contenu JSON, 8 SVG, 6 illustrations PNG)
- **Référentiel** : `magazine/METRICS.md` et `magazine/_source/key_facts.json` (arrêt vérifié au **20 décembre 2026**)
- **Verdict global** : **7,85 / 10 — FAIL** (seuil cible ≥ 9,0 / 10 ; deux axes sous le plancher de 80 % ; deux règles de plafonnement déclenchées)

---

## 1. Synthèse des notes (`METRICS.md`)

| Axe d'évaluation | Poids | Automatisé (`metrics.json`) | Qualitatif indépendant (net) | Points `METRICS.md` | Note finale `/10` | Plancher 80 % | Statut |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Lisibilité** | 35 % | `3,00 / 3,00` | `+0,10 / 0,50` | **3,10 / 3,50** | **8,86 / 10** | ≥ 2,80 (8,0/10) | **PASS** *(biais auto)* |
| **2. Rétention des lecteurs** | 35 % | `1,80 / 1,80` | `+0,80 / 1,70`* | **2,60 / 3,50** | **7,43 / 10** | ≥ 2,80 (8,0/10) | **FAIL** |
| **3. Style visuel** | 30 % | `0,80 / 0,80` | `+1,35 / 2,20`** | **2,15 / 3,00** | **7,17 / 10** | ≥ 2,40 (8,0/10) | **FAIL** |
| **Total brut pondéré** | **100 %** | **5,60 / 5,60** | **+2,25 / 4,40** | **7,85 / 10,00** | **7,85 / 10** | **≥ 9,00 / 10** | **FAIL** |
| **Plafonnements actifs** | — | 0 (auto) | **2 déclenchés (≤ 8,0)** | **Plafond 8,00** | **7,85 / 10** | **0 plafonnement** | **FAIL** |

*\* Axe 2 qualitatif net : `−0,25` d'ajustement revue sur `2.2` (variété réelle : ouvertures clonées P10/P13/P18 et doublons P04/P05 et P25/P26) + `0,40 / 0,70` sur `2.3` (accroches & scannabilité) + `0,65 / 1,00` sur `2.4` (exactitude factuelle & démarcation temporelle) = `+0,80` net (`2,60 / 3,50`).*  
*\*\* Axe 3 qualitatif net : `0,55 / 0,70` sur `3.1` (couverture) + `0,35 / 0,70` sur `3.2` (direction artistique & équilibre de page) + `0,70 / 0,80` sur `3.3` (illustrations & SVG) − `0,25` d'ajustement inspection PNG sur `3.4` (signes `$` supprimés sur P18 et sommaire tronqué sur P03) = `+1,35` net (`2,15 / 3,00`).*

### Détail des plafonnements déclenchés (`METRICS.md`, section 5)
1. **Plafonnement #1 — Défaut visuel/rendu critique (≤ 8,0/10)** : corruption de texte visible au rendu PDF/PNG sur **P18** (`record révisé de 9,2 milliards CAD (>2,4 G en 2025)` : les deux signes `$` ont été supprimés par la regex `r"\$([^$]{1,24})\$"` de `build_magazine.py` ligne 70), doublée d'une troncature mécanique des 11 résumés du Sommaire sur **P03** (`...sur des...`, `...exact que...`).
2. **Plafonnement #2 — Fait déformé / discipline probatoire (≤ 8,0/10)** : déformation factuelle par omission d'unité sur **P19** (`Duck Creek rachète Send (>26 G$, 7 juill.)` omet `GWP` / primes brutes souscrites, laissant croire à un prix d'acquisition > 26 milliards $), doublée d'une contradiction temporelle sur **P21** (l'encadré `Quatre verrous déjà actifs` ne compte que 3 puces et classe BSIF E-23 / AMF IA comme « déjà actifs » fin 2026 alors qu'ils prennent effet le 1er mai 2027).
3. **Plafonnement #3 — Couverture médiocre** : **non déclenché** (couverture de bonne tenue kiosque, perfectible mais solide).

> **Avertissement sur l'écart automatisé vs réel** : le score automatisé parfait (`5,6 / 5,6`) ne détecte ni les **soupes d'acronymes** (207 sigles techniques distincts pour 18 entrées de glossaire ; les phrases courtes bourrées de sigles trompent Kandel-Moles), ni les **3 pages à moitié vides** (P09, P14, P17 ont > 300 mots mais 43 % à 49 % de vide vertical), ni le bug `$` sur P18, ni les doublons P04/P05 et P25/P26.

---

## 2. Forces réelles à préserver impérativement en `v2`

1. **Identité visuelle de haut calibre** : palette ivoire / marine / sarcelle / cuivre / or champagne très cohérente et distinctive ; mariage typographique `Playfair Display` + `Inter` + `JetBrains Mono` immédiatement crédible en kiosque (*The Economist* / *Monocle*).
2. **Qualité exceptionnelle des 6 illustrations personnalisées** : `cover_hero.png` (P01), `art_tech_protocols.png` (P06), `art_banking_pulse.png` (P10), `art_wealth_bridge.png` (P13), `art_insurance_shield.png` (P18) et `art_horizon_2031.png` (P25) partagent une même grammaire graphique, zéro artefact et zéro texte parasite généré.
3. **Huit infographies SVG vectorielles exactes et sans chevauchement** : `FIG. 1` à `FIG. 8` sont d'une propreté rare en v1 — zéro superposition de texte, excellente lisibilité des courbes (`FIG. 3` est de niveau *The Economist*), chiffres 100 % alignés sur `key_facts.json` (y compris les espaces `gen_ai.agent.*`, `mcp.*`, `a2a.*` et les valeurs `34,87 %` → `98,03 %` / `99,38 %`).
4. **Discipline probatoire remarquable face aux pièges de l'Annexe D** : **0 sur 8 pièges d'audit réintroduits** (UBS STAAT/Red sans TRIO, Travelers sans extrapolation 24/7/CAT, TELUS 25 professions, FHIR R4 pour CDex/PDex, Geneva Assoc. exact, exactement 9 assureurs IARD, distinction explicite Canoe Intelligence vs Canoe Financial). Les 9 chapitres du rapport source sont tous couverts.
5. **Pages modèles à prendre comme référence de densité** : **P08**, **P15** (grille 3×3 des 9 déploiements), **P19**, **P21** (hors titre d'encadré), **P22** (mise en page), **P23**, **P24** (portraits des 6 métiers), **P27**, **P28** et **P29** (quatrième de couverture très soignée).
6. **Ouvertures narratives concrètes en Partie II** : les amorces sur le virement RTR à 2 h 14 (P10), le conseiller montréalais à 9 h (P13), la pharmacie vs le télécopieur médical (P16) et l'orage de grêle (P18) donnent une vraie chair journalistique.

---

## 3. Audit visuel et éditorial page par page (`P01`–`P29`)

| Page | Section / Article | Occupation DOM / Blanc PDF | Verdict visuel & éditorial concret |
| :---: | --- | :---: | --- |
| **P01** | Couverture | 100 % / 72,9 %* | **Bonne couverture kiosque.** Masthead net, illustration isométrique impeccable sans texte parasite, code-barres réaliste, 4 accroches claires. **À polir** : quart supérieur gauche trop vide sous le sous-titre (visuel tassé en bas à droite) ; le titre blanc `Agents IA : la finance passe à l'action` passe sur des arêtes claires du pont en bas à gauche (renforcer le scrim sombre ou remonter légèrement l'illustration). |
| **P02** | Éditorial | 75,6 % / 52,5 % | **Propre mais bas de page trop vide (~25 %).** Lettrine `I` trop écartée de `l y a deux ans`. La pastille supérieure `Vérifié au 20 déc. 2026 & Prospective 2027–2031` est beige/or, alors que l'encadré juste dessous n'explique que « repère sarcelle » et « repère cuivre ». |
| **P03** | Sommaire | 100 % / 53,0 % | **Hiérarchie claire et folios 100 % exacts (02–29)**, repères bicolores malins. **Défaut majeur** : les 11 résumés sont tronqués mécaniquement en plein syntagme (`...sur des...`, `...exact que...`, `...un retour...`, `...et un...`, `...les normes du...`). Prévoir des accroches courtes rédigées sur mesure (1 ligne complète). |
| **P04** | Ch. 1 — Autonomie (p. 1) | 97,0 % / 37,5 % | **Bonne page d'ouverture.** `FIG. 1` (L0–L5) nette et sans chevauchement, mais sous-libellés un peu petits (~7 pt). **Défauts** : écart sur la lettrine `U   n conseiller` ; surtout, le bloc `Quatre terrains prêts pour l'action` en bas passe en **1 colonne pleine largeur (~105 car./ligne)** façon document Word. |
| **P05** | Ch. 1 — Autonomie (p. 2) | 94,2 % / 36,9 % | **Doublon éditorial + pleine largeur.** Le paragraphe du haut reste en 1 colonne pleine largeur. Le tableau `Taxonomie L0–L5` répète presque tout le contenu de `FIG. 1` (P04) au lieu d'apporter un angle neuf (ex. matrice des verrous juridiques ou cas concrets). |
| **P06** | Ch. 2 — Technologie (p. 1) | 87,1 % / 41,2 % | **Très belle ouverture illustrée** (`art_tech_protocols.png`), vrai flux 2 colonnes équilibré. Légère densité d'acronymes dès le 2e paragraphe (`FIBO, BIAN 14.0, ISO 20022, FDX, ACORD, CSIO, HL7 FHIR`) et ~15 % de blanc en bas de colonne droite. |
| **P07** | Ch. 2 — Technologie (p. 2) | 75,8 % / 48,3 % | **`FIG. 2` (pile 6 couches) remarquable**, zéro chevauchement. **Défauts** : quart inférieur vide (~25 %) ; pilules grises de code dans le texte français `( p = 0,90 )`, `( p^10 )`, `( δ = 0,50 )` créant des espaces disgracieux. |
| **P08** | Ch. 2 — Technologie (p. 3) | 82,9 % / 33,4 % | **Page référence !** `FIG. 3` (fiabilité composée) excellente, très lisible, tableau des 6 bancs d'essai net. Micro-détail : ajouter une espace avant `%` sur l'axe Y de `FIG. 3` (`0 %`–`100 %`) et remplacer *playbooks* / *fail-closed* ou les gloser. |
| **P09** | Ch. 2 — Technologie (p. 4) | **52,4 %** / **63,5 %** | **PAGE À MOITIÉ VIDE (défaut critique d'équilibre)** : presque toute la moitié inférieure (~48 %) est blanche. **Plus grosse soupe d'acronymes du numéro** (`SPIFFE/SPIRE`, `IETF WIMSE`, `W3C DID/VC 2.0`, `RFC 8693/8707`, `CapProof`, `CDC`, `CloudEvents`, `AsyncAPI`, `eBPF/ETW`, `LotAGuard`, `NovaFabric`). Césure laide `MCP-` / `38` dans le titre de l'encadré. |
| **P10** | Banque 24/7 (p. 1) | 75,1 % / 40,4 % | **Belle illustration** (`art_banking_pulse.png`) et excellente amorce (dimanche 2 h 14). **Défauts** : quart inférieur vide (~25 %) ; chiffre `1` orphelin seul sur sa ligne dans le 2e bloc du bandeau (`Interac jour` / `1`) ; espace manquant après `>` (`>4,77`, `>1 400`) ; lettrine `U   n`. |
| **P11** | Banque 24/7 (p. 2) | **69,3 %** / **60,4 %** | **Tiers inférieur vide (~31 %)** + retour en **1 colonne pleine largeur** pour `Cinq chantiers phares`. Rafale de 13 sigles en 2 paragraphes (`CDBA`, `FDX`, `FAPI 2.0`, `1033`, `FiDA`, `CDR`, `BIAN 14.0`, `MCP`, `A2A`, `OAuth 2.1`, `AP2`, `Visa TAP`, `Agent Pay`), plus `MT103`, `FAIM`, `VoP` non définis. `>9 Canadiens` sans espace. |
| **P12** | Banque 24/7 (p. 3) | **65,9 %** / 45,9 % | **Tiers inférieur vide (~34 %).** Dans le tableau, la colonne `NIVEAU` coupe `L1–L2 → L3–` / `L4` au milieu de la plage ; sigles `SAR/DOD`, `VoP`, `ERP`, `FX`, `CANAFE` et `ROTE` non explicités. |
| **P13** | Patrimoine (p. 1) | 71,7 % / 43,0 % | **Gabarit cloné sur P10** (même géométrie exacte, même vide de ~28 % en bas). Belle illustration (`art_wealth_bridge.png`) et bonne amorce (Montréal, 9 h). Lettrine `I   l`. `bps` non traduit (« points de base »). |
| **P14** | Patrimoine (p. 2) | **51,3 %** / **70,1 %** | **PIRE VIDE DE PAGE DU MAGAZINE (~49 % de blanc en bas !)** : la grille des 9 déploiements a sauté à P15, laissant la moitié basse déserte avec un sous-titre et un mini-paragraphe flottant au milieu de la page. Sigles `CAIS`, `CDS/TMX`, `IDPC 4800`, `MFD 2.12`, `T2033`, `FINA` non expliqués. |
| **P15** | Patrimoine (p. 3) | 95,4 % / 29,3 % | **Très belle page, densité idéale !** Grille 3×3 des 9 déploiements claire et scannable, bas de page bien ancré. **Micro-défauts** : `3,2 G d'interactions` (écrire `3,2 milliards d'interactions`), `in the black` non traduit, `Reg BI` / `FINRA` / `FCA` / `SEC` enchaînés sans décodage. |
| **P16** | Assurance de personnes (p. 1) | 83,6 % / 45,0 % | **Bonne respiration et variété sans image d'ouverture**, excellente amorce (pharmacie vs télécopieur). **Défauts** : orphelin `2026)` dans le bandeau sombre ; forte densité de sigles non expliqués en bas (`NGDS`, `LIMRA LDEx`, `APS`, `CPhAPCS`, `CDAnet v4`, `ITRANS 2.0`, `FHIR PCS`, `COB 07`). |
| **P17** | Assurance de personnes (p. 2) | **56,9 %** / **56,0 %** | **PAGE À MOITIÉ VIDE (~43 % blanc en bas)** : il manque même une boîte `À retenir` (présente dans les 3 autres articles sectoriels !). `ILD`, `RTW`, `LCCJTI` et `CAI` non développés en contexte. |
| **P18** | IARD & Réassurance (p. 1) | 80,9 % / 39,5 % | **BUG CRITIQUE DE RENDU** : `record révisé de 9,2 milliards CAD (>2,4 G en 2025)` — les deux signes `$` ont disparu (`build_magazine.py` L70) ! Troisième gabarit d'ouverture cloné (P10/P13/P18) avec ~20 % de vide bas et orphelins `2010)` / `2026)` dans le bandeau sombre. Illustration `art_insurance_shield.png` superbe. |
| **P19** | IARD & Réassurance (p. 2) | 90,0 % / 37,7 % | **Très bon équilibre visuel.** **MAIS ERREUR FACTUELLE PAR OMISSION** : `Duck Creek rachète Send (>26 G$, 7 juill.)` omet `GWP` (*de primes brutes souscrites*), suggérant un prix de rachat > 26 G$ ! Aussi `UWOS` en plein intertitre jamais défini, plus `BMS`, `P&C`, `EBOT/ECOT`, `E&O`. |
| **P20** | IARD & Synthèse (p. 3) | **70,3 %** / 48,5 % | **`FIG. 4` (maturité 4 secteurs) excellente et limpide.** **Défauts** : tiers inférieur vide (~30 %), seulement 163 mots DOM, et paragraphe de 2 lignes en 1 colonne pleine largeur en haut. |
| **P21** | Réglementation (p. 1) | 87,8 % / 42,4 % | **Très belle page, `FIG. 5` (frise 2025–2028) exacte et sans chevauchement** (sous-libellés un peu petits ~6,5 pt ; harmoniser `CNA` avec `ICA`). **ERREUR ÉDITORIALE/TEMPORELLE** : l'encadré `Quatre verrous déjà actifs` n'a que **3 puces** et y inclut BSIF E-23 et AMF (en vigueur le 1er mai 2027 seulement !). `EFVP` non développé. |
| **P22** | Réglementation & Cyber (p. 2) | 85,6 % / 35,6 % | **Superbe mise en page et `FIG. 6` (défense 6 couches) remarquable.** **Mais prose la plus jargonneuse du numéro** : 28 sigles/anglicismes non expliqués en deux paragraphes et un encadré (`FRIA`, `SCHUFA`, `TLPT`, `CTPPs`, `OCC`, `FDIC`, `SEC PDA`, `NAIC`, `BRI`, `FSB`, `NIST CAISI`, `ETDI`, `WORM`, `RAG`, `herding`, `confused deputy`, `rug pulls`). |
| **P23** | Économie & FinOps (p. 1) | 89,8 % / 39,4 % | **Très réussie visuellement**, `FIG. 7` (TCA & bascule SaaS) claire et convaincante. **Imprécision factuelle** : dans l'encadré, `−10 à −90 % refonte core` omet « selon les étapes » (`ch08.md`), alors que la baisse nette par police après sortie mainframe est `−30 à −40 %`. Lettrine `U   n`. |
| **P24** | Économie & Métiers (p. 2) | 89,6 % / 34,6 % | **Page vitrine très aboutie !** Portraits des 6 métiers lisibles et équilibrés, tableau final bien calé. Développer `3LoD` (« Trois lignes de défense »), `MTTR`, `CI/CD`, `P&L` et `IAIS`. |
| **P25** | Prospective 2031 (p. 1) | 82,7 % / 36,5 % | **Très bonne ouverture** (`art_horizon_2031.png`, pastille cuivre cohérente, frise 3 horizons propre). Lettrine `P   assé` légèrement écartée. `RTGS`, `SupTech`, `B2B2B` non expliqués. |
| **P26** | Prospective 2031 (p. 2) | 76,5 % / 46,8 % | **Grosse redondance éditoriale.** `FIG. 8` (très propre visuellement) répète en haut les 3 Horizons déjà lus en bas de P25, puis les 3 cartes du bas répètent immédiatement la moitié inférieure de `FIG. 8` sur la même page ! Paragraphe pleine largeur au milieu et ~22 % de vide en bas. |
| **P27** | Prospective 2031 (p. 3) | 84,0 % / 35,8 % | **Excellente page de conclusion**, densité maîtrisée, exergue et boîte 2×2 très efficaces. Micro-défauts : césure `Réglementaire (1–` / `4)` dans le tableau 1 ; `CVE`, `SIA`, `SLA` non expliqués ; fusion CTO/EA/CISO dans le tableau 2 acceptable mais plus nette en 4 ou 5 lignes distinctes. |
| **P28** | Carnet final — Glossaire | 89,4 % / 48,3 % | **Très beau glossaire sur 3 colonnes**, propre et lisible, encadré Sources vérifié exact (`201` en 2026, `55` en 2025 confirmés dans `ch10_back.md`). Retirer les pilules grises autour de `( sub )` et `( act )`, et élargir à 24–30 entrées pour couvrir les grands sigles restants (`MRM`, `TLPT`, `EFVP`, `FRIA`, `ETDI`, `WORM`, `3LoD`, `UWOS`, `FSB`, `GWP`, `ROTE`, `STP`). |
| **P29** | Quatrième de couverture | 100 % / 54,3 %* | **Très élégante clôture éditoriale** : 5 vérités percutantes, colophon sobre et rigoureux. Léger vide (~20 %) au-dessus du colophon : on peut aérer légèrement l'interligne ou les cartes `01–05` pour mieux ancrer la page verticalement. |

*\* Pages à fond sombre pleine page (P01 couverture, P29 quatrième de couverture).*

---

## 4. Audit de fidélité factuelle (sondage contre `_source/key_facts.json` et `_source/chapters/`)

- **Échantillon contrôlé** : **42 faits chiffrés, dates réglementaires et déploiements** recoupés directement contre `key_facts.json` et les chapitres sources (`ch01.md`–`ch10_back.md`), plus vérification intégrale des 8 SVG et des 8 pièges de l'Annexe D.
- **Couverture des 9 chapitres source** : **9/9 (100 %)** — Ch. 1 (P04–05), Ch. 2 (P06–09), Ch. 3 (P10–12), Ch. 4 (P13–15), Ch. 5 (P16–17), Ch. 6 (P18–20), Ch. 7 (P21–22), Ch. 8 (P23–24), Ch. 9 (P25–27), Annexes C & D (P28–29).
- **Pièges de `notes_audit_a_ne_jamais_reintroduire` (Annexe D)** : **0 / 8 réintroduit (100 % propre)** :
  - UBS : `STAAT Insights` (~90 %, ~1 200 h/sem.), `UBS Red` (~60 000 docs), zéro mention de `TRIO`. ✅
  - Travelers `AI Claim Assistant` : déclaration auto FNOL, photo/atelier/location, bascule humaine en tout temps, zéro extrapolation « 24/7 sans attente » ni « pics CAT ». ✅
  - TELUS Santé `eClaims` : **25 professions** en 2026 (et non 16). ✅
  - HL7 FHIR `Da Vinci CDex v2.1.0` & `PDex v2.2.0` : correctement profilés sur **FHIR R4** (cœur R5). ✅
  - `The Geneva Association` (10 déc. 2026) : 2/3 ROI positif, < 50 % baisse nette de coûts, 80 % jetons top 3, 71 % semi-autonome, ~60 % en production/déploiement (vérifié `ch05.md`). ✅
  - OpenTelemetry GenAI : espaces valides `gen_ai.agent.*`, `mcp.*`, `a2a.*` uniquement (zéro `gen_ai.action.*` ni `gen_ai.team.*`). ✅
  - Assureurs IARD : **exactement 9** documentés (et non 11). ✅
  - `Canoe Intelligence` (acquis par Bloomberg le 1er oct. 2026) : explicitement distingué de `Canoe Financial` (Calgary) sur P14. ✅
- **Dates légales et d'infrastructure promulguées** : 100 % exactes dans le texte et `FIG. 5` (BSIF E-23 & AMF IA **1er mai 2027**, T+1 UE/R.-U./Suisse **11 oct. 2027**, EU AI Act Ann. III **2 déc. 2027**, Ann. I **2 août 2028**, RTR **8–9 nov. 2026**, FDX TSB **20 nov. 2026**, Fed SR 26-2 **17 avr. 2026**, retrait FiDA **4 nov. 2026**, 19 CTPPs DORA **16 déc. 2026**).
- **Anomalies factuelles / probatoires détectées (4 cas à corriger impérativement en `v2`)** :
  1. **[HAUTE] P19 (`part2_sectors.json`)** — `Duck Creek rachète Send (>26 G$, 7 juill.)` : omission de l'unité **GWP** (*plus de 26 G$ de primes brutes souscrites sur la plateforme*), ce qui déforme le chiffre en prix d'acquisition apparent.
  2. **[HAUTE] P18 (`build_magazine.py` L70 → `magazine.html`)** — `9,2 milliards CAD (>2,4 G en 2025)` : perte des deux signes `$` lors du rendu HTML/PDF.
  3. **[MOYENNE] P21 (`part3_strategy.json`)** — Encadré `Quatre verrous déjà actifs` : seulement 3 puces et classement fautif de **BSIF E-23** et **AMF IA** comme « déjà actifs » fin 2026 (entrée en vigueur le 1er mai 2027). Renommer en `Trois piliers canadiens (actifs et cap mai 2027)` ou ajouter une 4e puce en distinguant clairement « déjà actifs » (B-13, B-10, Loi 25, 31-368, RTR) vs « cap 1er mai 2027 » (E-23, AMF IA).
  4. **[MOYENNE] P23 (`part3_strategy.json`)** — `−10 à −90 % refonte core` : préciser `−10 à −90 % d'effort selon les étapes de refonte core (et −30 à −40 % de coût par police après sortie mainframe)` pour éviter toute lecture exagérée. *(Note mineure P15 : corriger `3,2 G d'interactions` en `3,2 milliards d'interactions` ; Note mineure `part1_tech.json` L113 : mettre `verified_tag` à jour à `29 pages • 3 dossiers`.)*

---

## 5. Plan d'amélioration priorisé pour `v2` (objectif ≥ 9,2 / 10)

### A. `layout-engineer` (Priorité P0 — Débloque Plafonnement #1 et +0,60 pt en Style visuel)
1. **Corriger le bug regex `$` dans `build_magazine.py` (ligne 70)** : restreindre strictement la détection LaTeX aux expressions mathématiques contenant `\`, `^`, `_` ou symboles grecs (ou supprimer la passe générique `r"\$([^$]{1,24})\$"`), et ajouter un test automatisé dans `score_metrics.py` vérifiant qu'aucun `$` des JSON sources n'a disparu dans `magazine.html`.
   - *Critère mesurable* : `9,2 milliards $ CAD (> 2,4 G$ en 2025)` rendu intact sur P18 ; 0 `$` perdu sur l'ensemble du numéro.
2. **Éradiquer les pages demi-vides (P09, P14, P17) et ramener le blanc tournant intérieur à 25–35 %** :
   - Remonter la pagination du Ch. 2 (P06–P09 → **3 pages denses P06–P08** ou densifier P09 avec un vrai encadré comparatif/cas terrain) ; ajuster la pagination de Patrimoine (P13–P15) pour éliminer le gouffre de **P14** (51,3 % → ≥ 82 %) ; ajouter la boîte `À retenir` manquante + un bloc concret sur **P17** (56,9 % → ≥ 82 %) ; resserrer P10–P12 et P20 (≥ 80 % d'occupation).
   - *Critère mesurable* : **0 page intérieure < 78 % d'occupation DOM** (`used_h / avail_h`), blanc tournant moyen intérieur entre **28 % et 36 %** (contre 44,5 % en v1).
3. **Supprimer la prose pleine largeur (1 colonne)** : interdire les paragraphes narratifs de plus de ~68 caractères/ligne (`P04 bas`, `P05 haut`, `P11 bas`, `P20 haut`, `P26 milieu`) en les plaçant systématiquement sur une grille 2 colonnes ou en tandem texte + encadré/exergue.
4. **Corriger les micro-défauts typographiques CSS** :
   - Rapprocher les lettrines (`drop caps`) de la lettre suivante (`margin-inline-end: 4px` au lieu de `8px`, ou gestion dédiée des lettres étroites `I`/`U`/`P`).
   - Remplacer les pilules grises de code inline dans la prose mathématique (`p = 0,90`, `sub`, `act`) par de l'italique typographique propre sans fond gris.
   - Ajouter `white-space: nowrap` sur les plages (`L3–L4`, `1–4`), les sigles composés (`MCP-38`), et les unités (`jour 1`, `2026)`) pour éliminer les césures/orphelins (P09, P10, P12, P16, P18, P27).
   - Remplacer la troncature automatique `...` du Sommaire (P03) par un champ dédié `toc_blurb` (1 ligne complète ≤ 95 car.) dans les JSON.

### B. `art-director` (Priorité P1 — +0,35 pt en Style visuel & variété perçue)
1. **Polir la couverture (P01)** : remonter légèrement le sujet isométrique (`cover_hero.png`) pour réduire la zone bleu nuit vide sous le sous-titre et ajouter un léger voile sombre (scrim radial) derrière le titre blanc `Agents IA : la finance passe à l'action` afin d'atteindre un contraste WCAG AAA irréprochable.
2. **Briser le clonage des ouvertures sectorielles (P10, P13, P18)** : varier les trois gabarits d'ouverture — par exemple : P10 en ouverture classique image large 16:9, P13 en ouverture asymétrique (visuel colonne gauche + titre/amorce droite ou bandeau vertical), P18 en pleine largeur haute avec accroche/chiffre-choc superposé en bandeau ou en colonne latérale — tout en éliminant le quart inférieur vide.
3. **Harmoniser les pastilles probatoires** : aligner la légende de l'Édito (P02) avec le système de couleurs réel (sarcelle = Vérifié ≤ 20 déc. 2026 ; cuivre = Prospective 2027–2031 ; bicolore sarcelle/cuivre = Double lecture, au lieu du beige/or générique).
4. **Micro-polissage SVG** : agrandir légèrement les plus petites étiquettes de `FIG. 1` et `FIG. 5` (+1 à +1,5 px dans le `viewBox`), ajouter l'espace fine avant `%` sur l'axe Y de `FIG. 3` (`0 %`–`100 %`), et écrire `CNA/ICA` sur `FIG. 5` pour cohérence avec P17.

### C. `editor-tech` (`part1_tech.json` — Priorité P1)
1. **Éliminer le doublon P04 vs P05** : `FIG. 1` (P04) couvre déjà complètement la matrice L0–L5 par secteur. Remplacer le tableau redondant de P05 par un **vrai encadré ou tableau à valeur ajoutée** (ex. *« Où placer le curseur dès 2027 : 5 cas de bascule L2 → L3 et leur garde-fou obligatoire »* ou *« Mythe vs Réalité sur l'autonomie agentique »*).
2. **Désengorger P09 de sa soupe d'acronymes** : réécrire les deux paragraphes et l'encadré `OWASP ASI & MCP-38` en prose journalistique fluide (traduire et contextualiser *SPIFFE/SPIRE*, *IETF WIMSE*, *CapProof*, *CDC*, *eBPF/ETW* en une formule humaine compréhensible par un VP ou un membre de CA, plutôt que d'empiler 14 sigles en 120 mots).
3. **Ajouter un `toc_blurb` sur mesure** (sans troncature `...`) pour chaque article et corriger `verified_tag` du Sommaire (`29 pages`).

### D. `editor-sectors` (`part2_sectors.json` — Priorité P0/P1)
1. **Corriger immédiatement les anomalies factuelles et typographiques** :
   - **P19** : remplacer `Duck Creek rachète Send (>26 G$, 7 juill.)` par `Duck Creek rachète Send (7 juill., moteur soutenant > 26 G$ de primes brutes)`.
   - **P15** : remplacer `3,2 G d'interactions` par `3,2 milliards d'interactions`, et traduire/gloser `in the black` (« rentable net »).
   - **Partout en `part2_sectors.json`** : normaliser l'espacement français canadien autour des opérateurs (`> 4,77 M/jour`, `> 9 Canadiens`, `< 10 s`, `< 100 ms`, `> 72 000`) et traduire `bps` (« points de base »).
2. **Alléger le jargon et décoder chaque sigle à la première occurrence** :
   - **P11–P12** : décoder `MT103/FAIM` (« anciens formats de messagerie libre »), `VoP` (« vérification du bénéficiaire »), `SAR/DOD` (« déclarations d'opérations douteuses »), `ROTE`, `FiDA`, `CDR`, `ERP`, `FX`.
   - **P16–P17** : aérer la rafale `NGDS / LDEx / FHIR / CDex / PDex / APS / CPhAPCS / CDAnet / ITRANS` en expliquant le bénéfice concret avant le nom de norme ; développer `ILD`, `RTW`, `LCCJTI`, `CAI`.
   - **P19** : remplacer `UWOS` dans l'intertitre par `atelier de souscription (UWOS)` ; expliquer `BMS`, `EBOT/ECOT`, `E&O`.
3. **Compléter P17 et varier les formats** : ajouter la boîte `À retenir — Assurance de personnes` sur P17 (qui résoudra en partie le vide de 43 %) et enrichir P14 (ex. un encadré « Cas vécu : 15 minutes gagnées avant un rendez-vous retraite » ou rééquilibrage avec P15) pour combler le trou de mi-page.

### E. `editor-strategy` (`part3_strategy.json` — Priorité P0/P1)
1. **Corriger les deux imprécisions factuelles/temporelles** :
   - **P21** : corriger l'encadré `Quatre verrous déjà actifs` (3 puces → soit 4 puces claires, soit renommer en `Trois verrous canadiens : déjà actifs et cap 1er mai 2027` pour ne pas présenter BSIF E-23 et AMF IA comme déjà en vigueur fin 2026).
   - **P23** : corriger `−10 à −90 % refonte core` en `−10 à −90 % d'effort selon les étapes de modernisation core (−30 à −40 % de coût par police après sortie mainframe)`.
2. **Réécrire P22 contre la soupe d'acronymes** : diviser par deux le nombre de sigles nus sur P22 en expliquant brièvement en français clair `FRIA` (analyse d'impact droits fondamentaux), `TLPT` (tests d'intrusion menés par renseignement), `CTPPs` (19 fournisseurs TI critiques), `herding` (comportement grégaire), `confused deputy` (abus de procuration) et `rug pull` (altération malveillante d'un outil).
3. **Éliminer la double redondance P25–P26** : puisque `FIG. 8` (P26) affiche déjà visuellement les 3 Horizons et les 3 Scénarios, alléger la frise de P25 en « Trois jalons clés » ou transformer les 3 cartes du bas de P26 en **« Ce qui change concrètement pour votre comité de direction »** (conséquences budgétaires/RH par scénario) afin que P26 n'affiche plus deux fois la même information.
4. **Élargir le glossaire (P28)** : passer de 18 à **24 entrées concises** (ex. sur 3 colonnes × 8 lignes en ajustant légèrement la hauteur du bloc Sources) afin de couvrir les sigles transversaux les plus fréquents (`MRM`, `TLPT`, `EFVP/FRIA`, `ETDI`, `WORM`, `3LoD`, `UWOS`, `FSB`, `GWP`, `STP`) et supprimer les pilules grises autour de `sub`/`act`.

### Critères d'acceptation mesurables pour valider `v2` ≥ 9,0 / 10
- **0 règle de plafonnement active** (0 `$` perdu au rendu, 0 fait déformé, 0 contradiction temporelle).
- **Acronymes** : ≥ 95 % des sigles techniques/réglementaires expliqués dès leur première occurrence ou présents au glossaire ; zéro paragraphe contenant > 5 sigles nus non expliqués.
- **Équilibre de page** : **0 page intérieure sous 78 % d'occupation DOM** ; blanc tournant moyen intérieur entre **26 % et 36 %** ; **0 paragraphe narratif en 1 colonne pleine largeur**.
- **Rétention & variété** : **0 doublon éditorial** (P04/P05 et P25/P26 résolus), **0 résumé tronqué `...`** au Sommaire (P03), et au moins 3 gabarits d'ouverture distincts en Partie II.
