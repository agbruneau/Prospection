# Évaluation éditoriale et artistique — *Horizon Cognitif* (`v1`)

| Critère | Poids | Note / 10 | Cible d'acceptation | Statut |
|---|---:|---:|---:|---|
| **Lisibilité (`L`)** | 35 % | **8,1** | `>= 8,5` | À améliorer |
| **Rétention des lecteurs (`R`)** | 35 % | **8,4** | `>= 8,5` | À améliorer |
| **Style visuel (`V`)** | 30 % | **7,6** | `>= 8,5` | À améliorer |
| **Note globale** (`0,35×L + 0,35×R + 0,30×V`) | **100 %** | **8,1 / 10** | `>= 9,0` | **VERDICT : À AMÉLIORER** |

*(Calcul exact : `0,35 × 8,1 + 0,35 × 8,4 + 0,30 × 7,6 = 2,835 + 2,940 + 2,280 = 8,055`, arrondi à **8,1 / 10**. La version `v1` pose une base très prometteuse, mais ne satisfait pas encore aux trois conditions d'acceptation : sous-notes sous `8,5`, note globale sous `9,0` et présence de défauts visuels/logiques bloquants.)*

---

## 1. Points forts confirmés

- **Direction artistique crédible de kiosque** : couverture (p. 1) et 4e de couverture (p. 26) très réussies, palette cohérente (bleu nuit, terre cuite, sarcelle, ocre, crème), typographie éditoriale soignée et **5 illustrations personnalisées** (p. 1, 3, 9, 12, 20) parfaitement intégrées et sans artefact.
- **Exactitude structurelle et fidélité scientifique** : les **10 sections** du rapport de 61 pages et le corpus de **119 études vérifiées** (avec exclusion explicite de Wang & Fan, rétracté le 22 avril 2026) sont intégralement couverts ; **pagination au sommaire exacte à 100 %** (p. 2 vérifiée contre les 26 pages) ; **0 débordement** (`clipped_count: 0`, `page_overflow_y_px: 0`).
- **Rythme rédactionnel très accessible** : phrases courtes (`15,14` mots en moyenne), aucun mur de texte (`0` paragraphe > 75 mots, max `58` mots), indice Kandel-Moles à `67,55`, bonnes accroches narratives en ouverture et transitions `À SUIVRE` efficaces.
- **Pages phares prêtes pour l'impression** : la **fiche pratique détachable en 5 règles** (p. 23), la clôture du Dossier 1 (p. 5), l'ouverture du Dossier 5 (p. 15), l'ouverture du Dossier 7 (p. 20), la feuille de route (p. 22) et la conclusion/agenda (p. 24) atteignent déjà un niveau publiable.

---

## 2. Défauts bloquants & majeurs

### Bloquants (empêchent toute validation)
1. **Chevauchement texte / numéro d'en-tête — p. 17** : dans le bandeau d'ouverture du Dossier 06, la fin du titre *« Cap sur 2031 : le grand écart cognitif »* touche/chevauche directement le gros numéro filigrane `06` à droite (`f` colle sur `0`).
2. **Page officiellement trop vide (`TOO_EMPTY`) + encadré redondant — p. 8** : 48,2 % de blanc dans `v1_stats.json` ; un trou blanc d'environ 2,5 pouces sépare l'encadré `DÉCRYPTAGE` du bandeau `À SUIVRE · P. 9` collé au pied de page. Sur cette même page, l'encadré `REPÈRES · GÉNÉRATION AI-NATIVE` répète mot pour mot les chiffres de la colonne gauche juste à côté.
3. **Incohérence mathématique/logique des signes `>` / `<` avec nombres négatifs — p. 20, p. 21 et p. 22** :
   - **p. 21 (Tableau de bord, case 3)** : `Alerte (B) : > −35 % étendu en 2029 · ... · Cible (C) : > −10 %` — le symbole `>` est employé dans **deux sens opposés sur la même ligne** (« perte supérieure à 35 % » vs « mieux que −10 % »).
   - **p. 21 (case 1)** : `Alerte (B) : > −28 pts · ... · Cible (C) : < −5 pts ou positif` (mathématiquement inversé sans le mot « retard/écart »).
   - **p. 20 (carte Scénario B)** : `juniors > −35 %` ; **p. 22 (Niveau 3)** : `emploi junior > −10 %`.

### Majeurs (dégradent nettement `V`, `R` ou `L`)
4. **Infographies 05 (p. 16), 06 (p. 19) et surtout 07 (p. 21) rétrécies horizontalement** : à cause d'un ratio trop haut face à `max-height`, ces 3 infographies laissent de larges bandes vides à gauche et à droite dans leur cadre. Sur **p. 21 (Infographie 07)**, la réduction rend les sous-textes des trois scénarios, le libellé `10 %` et la ligne de source très petits et pénibles à lire. De plus, **les 7 infographies subissent un double en-tête redondant** (cartouche HTML `INFOGRAPHIE 0X` + bandeau interne `DOSSIER X` dans le PNG) qui gaspille ~10 % de hauteur utile.
5. **Déséquilibres verticaux et trous blancs en bas sur 7 autres pages** : p. 2 (vide à droite sous les cartes `P. 23`/`P. 25`), p. 6 (`156 px` de vide en bas), p. 7 (`166 px`, colonne droite à 2 courts paragraphes), p. 9 (`170 px`, faute de bande chiffres-clés déplacée p. 11), p. 10 (`169 px`), p. 11 et p. 14 (~1,3–1,5 pouce de vide entre l'encadré et `À SUIVRE`), p. 18 (`147 px`).
6. **Redondances visuelles/éditoriales cassant le rythme** :
   - **p. 19** : l'encadré `REPÈRES · Les 8 capacités cognitives en 2031` répète les 8 mêmes libellés et scores que l'infographie 06 située juste au-dessus sur la même page, ne laissant qu'un paragraphe de 4 lignes de texte courant.
   - **p. 11 et p. 14** : les 4 cartes `En chiffres` en tête de page répètent presque intégralement les chiffres déjà affichés dans les infographies 03 (p. 10) et 04 (p. 13) juste en face.
7. **Défauts de comparaison dans 2 infographies** :
   - **Infographie 02 (p. 7, panneau 2)** : le duel vedette en gros caractères oppose `−17 %` (*à l'examen SANS outil*) face à `+127 %` (*en pratique guidée*) — deux métriques différentes (pommes vs oranges au coup d'œil de 5 secondes).
   - **Infographie 01 (p. 4, panneau 2)** : mélange sur un même axe X sans unité des points de pourcentage (`−17 pts`, `−11,0 pts`, `−6,0 pts`) et une baisse relative (`−17 %*`, Bastani et al.) avec deux barres de longueur identique.
8. **Résidus de jargon académique, sigles non expliqués et codes internes** : rafales de `g` / `Δg` et `écart-type` non vulgarisés (p. 7, 12, 13, 14 — dont une carte géante `g = −0,35` en p. 14), codes internes `volet 5a` / `volet 5b` (p. 18–19), `paramètres (α, β, γ, μ)` jamais définis (p. 24), `hétérogénéité I²` (p. 24), `IC 80 %` (p. 19), et sigles non expliqués (`PIAAC` p. 6, `NeurIPS` p. 10, `DAT` infog. 03 p. 10, `ADR` infog. 04 p. 13, `EMG` p. 17–18, `GPQA`/`IMO`/`BCI`/`MEG`/`FDA` p. 18, `HCI` infog. 07 p. 21 et p. 25, `RCT` p. 25).

---

## 3. Audit visuel page par page (p. 1 à p. 26)

- **p. 1 (Couverture)** : Très belle maquette et illustration percutante. Mineur : répétition de « 119 études vérifiées » (badge + sous-titre juste en dessous) et `N° 1` en haut vs `N° 01` sur le code-barres.
- **p. 2 (Édito & Sommaire)** : Propre, sommaire 100 % exact. Déséquilibre : vide blanc notable dans la colonne droite entre les cartes `P. 23`/`P. 25` et l'encadré méthodologique du bas.
- **p. 3 (Dossier 01 ouverture)** : Très belle illustration, 4 cartes nettes, lettrine élégante. Léger décalage en bas (colonne droite plus courte d'environ 1,5 pouce que la gauche).
- **p. 4 (Dossier 01 p. 2 + Infog. 01)** : Bonne densité de colonnes. Infographie 01 claire mais double en-tête redondant, barre bicolore Web sans légende explicite, et axe panneau 2 mélangeant `−17 pts` et `−17 %*`.
- **p. 5 (Dossier 01 clôture)** : **Très réussie** — équilibre impeccable, `Mythe vs Réalité` lisible, belle respiration avant `À SUIVRE`.
- **p. 6 (Dossier 02 ouverture)** : Bandeau typo élégant et 4 cartes lisibles, mais **vide blanc trop marqué en bas** (~20 % sous la colonne droite, `156 px`).
- **p. 7 (Dossier 02 p. 2 + Infog. 02)** : **Vide blanc marqué en bas** (`166 px`, colonne droite à 2 courts paragraphes). Infographie 02 : double en-tête et duel asymétrique `−17 %` (examen) vs `+127 %` (pratique).
- **p. 8 (Dossier 02 clôture)** : **Défaut bloquant (`TOO_EMPTY`, 48,2 % de blanc)** : énorme trou blanc (~2,5 pouces) entre `DÉCRYPTAGE` et `À SUIVRE · P. 9`, aggravé par un encadré `REPÈRES` qui répète la colonne gauche.
- **p. 9 (Dossier 03 ouverture)** : Superbe illustration des oiseaux, mais **grand vide blanc en bas** (~2 pouces, `170 px`) car la bande de 4 chiffres-clés a été déplacée en p. 11.
- **p. 10 (Dossier 03 p. 2 + Infog. 03)** : Infographie 03 très lisible (sauf sigle `DAT` non défini et double en-tête), mais **grand vide blanc en bas** (`169 px`), surtout sous l'exergue à droite.
- **p. 11 (Dossier 03 clôture)** : Trou blanc visible (~1,3 pouce) entre `Mythe vs Réalité` et `À SUIVRE · P. 12` ; les 4 chiffres-clés en haut font doublon avec l'infographie 03 de la page 10 en face.
- **p. 12 (Dossier 04 ouverture)** : Superbe illustration du pont coupé, colonnes bien équilibrées et bien remplies jusqu'en bas.
- **p. 13 (Dossier 04 p. 2 + Infog. 04)** : **Très belle page**, équilibre solide, Infographie 04 très efficace (flèche `Δg = +0,60` et barre pointillée METR) ; mineur : `ADR` non explicité dans le graphique et double en-tête.
- **p. 14 (Dossier 04 clôture)** : Trou blanc (~1,5 pouce) entre `DÉCRYPTAGE` et `À SUIVRE · P. 15` ; 4 chiffres-clés en doublon avec l'infographie 04 en face, et chiffre-vedette `g = −0,35` trop académique.
- **p. 15 (Dossier 05 ouverture)** : **Excellente page**, dense et équilibrée. Mineur : le filigrane `05` frôle l'extrémité droite du chapô italique mais reste lisible.
- **p. 16 (Dossier 05 p. 2 + Infog. 05)** : **Très bon équilibre global** et schéma de bifurcation remarquable, mais l'infographie 05 est légèrement rétrécie latéralement dans son cadre (marges beiges gauche/droite) et conserve des anglicismes (`Brain-first`, `LLM-first`).
- **p. 17 (Dossier 06 ouverture)** : **Défaut bloquant** : le mot `cognitif` du titre principal chevauche le `0` du filigrane `06`. Aussi, la colonne droite s'arrête ~2 pouces plus haut que la gauche.
- **p. 18 (Dossier 06 p. 2 — 5 vagues)** : Belle grille des 5 vagues en haut (mais chargée en acronymes non traduits) ; vide blanc visible en bas de page (`147 px`).
- **p. 19 (Dossier 06 p. 3 + Infog. 06)** : Graphique dumbbell très clair mais rétréci horizontalement dans son cadre ; **redondance lourde** entre l'infographie 06 et l'encadré `REPÈRES` des 8 mêmes scores juste dessous ; un seul paragraphe de 4 lignes de texte et vide au-dessus de `À SUIVRE`.
- **p. 20 (Dossier 07 ouverture)** : **Très belle ouverture** (superbe illustration des 3 routes, 3 cartes scénarios claires, colonnes bien remplies). Corriger `juniors > −35 %` dans la carte B.
- **p. 21 (Dossier 07 p. 2 + Infog. 07)** : **Infographie 07 trop étroite** (fortes marges latérales → petits textes difficiles à lire, sigle `HCI` inconnu), colonne droite courte (2 paragraphes) et **incohérence des signes `>` / `<`** dans le tableau de bord des 6 signaux.
- **p. 22 (Dossier 08 ouverture + Feuille de route)** : **Très belle page**, dense et lisible. Mineur : le `08` en filigrane est proche de `loin` (sans toucher) ; corriger `emploi junior > −10 %` en Niveau 3.
- **p. 23 (Fiche pratique détachable)** : **Page vedette**, maquette impeccable, cadre pointillé + ciseaux très convaincant. Mineur : franciser le badge `THINK FIRST` en `PENSER D'ABORD` par cohérence avec les 4 autres badges.
- **p. 24 (Limites, Agenda & Conclusion)** : **Très propre et équilibrée**, boîte `MOT DE LA FIN` élégante. Retirer `(α, β, γ, μ)` et vulgariser `(hétérogénéité I²)`.
- **p. 25 (Glossaire & 12 sources)** : Très claire et bien structurée. Mineur : léger vide en bas de la 2e colonne de références ; remplacer `HCI` (#3) et `RCT` (#11) par des termes français.
- **p. 26 (4e de couverture)** : **Superbe**, sobre, cohérente avec la p. 1. Harmoniser `HORS-SÉRIE N° 01` avec la p. 1.

---

## 4. Audit éditorial & fidélité factuelle

- **Fidélité globale aux données sources (`extract_part1.json` & `extract_part2.json`)** : excellente sur les chiffres clés (53 % / 88 %, −55 % EEG, 83,3 % vs 11,1 %, −11 pts Barcaui, PISA 461/463/482 et −20/−29/−36 pts, Bastani +48 %/+127 %/−17 %, Kestin >2×, +49 % Cheng, Doshi & Hauser, Jiang >70 LLM 0,71–0,82, Hao 41,3 M / 3,02× / 4,84× / −4,63 % / −22 %, Holzwarth 52→77→89 %, Yakura 824 634, Vaccaro +0,64/+0,53 et −0,23/−0,35, Berger Δg = +0,60, METR +19 % vs −20 %, Budzyń −6,0 pts, 8 capacités 2031, scénarios A 88,3 / B 81,3 / C 102,0).
- **Clarifications factuelles et éditoriales nécessaires** :
  1. **p. 4 (Dossier 01)** : *« Ailleurs, ce taux n'était que de 11,1 %. »* → préciser « Dans les groupes sans IA (cerveau seul ou recherche web), ce taux n'était que de 11,1 % (2 sur 18). »
  2. **p. 6–7 (Dossier 02 — français canadien)** : remplacer « lycée » / « lycéens » (p. 4, 6, 7) et « 18 collèges américains » (p. 7, *middle schools* du Tennessee) par « école secondaire » / « élèves du secondaire ». Expliquer brièvement `PIAAC` (enquête internationale de l'OCDE sur les compétences des adultes).
  3. **p. 7, 12, 13, 14 (vulgarisation statistique)** : traduire `g` et `écart-type` en langage courant dès la première mention et éviter d'afficher `g = −0,35` en chiffre-vedette brut p. 14.
  4. **p. 13 vs p. 17 (emploi juniors 22–25 ans)** : articuler clairement « −19 % entre fin 2022 et juin 2026 dans les métiers très exposés » (p. 13) et « notamment chez les jeunes développeurs depuis 2024 » (p. 17).
  5. **p. 18–19 (Dossier 06)** : supprimer les codes internes (`volet 5a`, `volet 5b`) et traduire/expliciter `GPQA`, `IMO`, `BCI`, `MEG`, `EMG`.
  6. **p. 20–22 (Dossiers 07 & 08)** : corriger toutes les formulations ambiguës `> −35 %`, `> −28 pts`, `< −5 pts`, `> −10 %` en libellés sans équivoque (`recul > 35 %`, `retard > 28 pts`, `écart < 5 pts ou positif`, `recul limité à < 10 %`). Expliquer `Engage-to-Unlock` dès la p. 21.
  7. **p. 24–25 (Dossier 08 & Glossaire)** : remplacer `paramètres (α, β, γ, μ)`, `(hétérogénéité I²)`, `HCI` et `RCT` par du français courant.

---

## 5. Plan d'action priorisé pour `v2` (par rôle)

### Maquette & Mise en page (`mag-designer`)
1. **[P0 — Bloquant]** Corriger le chevauchement du bandeau titre p. 17 (et sécuriser p. 15 et p. 22) en réservant `padding-right: 110px–130px` sur le titre/chapô.
2. **[P0 — Bloquant]** Résorber le trou blanc de la p. 8 (`TOO_EMPTY`) et harmoniser les pages de clôture (p. 8, 11, 14, 19).
3. **[P1 — Majeur]** Rééquilibrer les pages trop aérées en bas (p. 2, 6, 7, 9, 10, 18) ; déplacer la bande 4 chiffres-clés du Dossier 3 de la p. 11 vers la p. 9.
4. **[P1 — Majeur]** Donner la pleine largeur aux infographies 05, 06 et 07 (p. 16, 19, 21) sans bandes latérales.
5. **[P2 — Finition]** Harmoniser `N° 01` p. 1 / p. 26, supprimer le doublon « 119 études vérifiées » p. 1, franciser `THINK FIRST` → `PENSER D'ABORD` p. 23.

### Infographies (`dataviz-artist`)
1. **[P0 — Majeur]** Refaire un ratio plus panoramique sur les infographies 05, 06 et 07 et supprimer le surtitre interne redondant (`DOSSIER X`) sur les 7 infographies ; agrandir nettement les polices de l'Infographie 07 et remplacer `friction HCI` par `friction productive`.
2. **[P1 — Majeur]** Corriger l'asymétrie du face-à-face dans l'Infographie 02 (opposer examen sans IA `−17 %` vs `≈ 0 %` en vedette, pratique guidée `+48 %` vs `+127 %` en ligne symétrique).
3. **[P1 — Majeur]** Clarifier les unités et barres de l'Infographie 01 (connectivité restante + légende barre bicolore Web ; séparer baisse relative `−17 %` Bastani des trois barres en `pts`).
4. **[P2 — Finition]** Remplacer `hauts DAT` → `auteurs très créatifs` (infog. 03), `ADR` → `détection d'adénomes` (infog. 04), `Brain-first` / `LLM-first` → `Cerveau d'abord` / `IA d'abord` (infog. 05–06).

### Rédaction Dossiers 1–4 (`mag-writer-1`)
1. **[P1]** Remplacer l'encadré redondant p. 8 par un encadré inédit (Krügel 2023 : 80 % nient être influencés ; ou 67 % de requêtes superficielles) et étoffer légèrement p. 6–8.
2. **[P1]** Français canadien (`école secondaire` / `élèves du secondaire`), vulgariser `PIAAC`, `NeurIPS`, `g` / `écart-type`, remplacer la carte `g = −0,35` (p. 14), clarifier « Dans les groupes sans IA (2 sur 18) » (p. 4).
3. **[P2]** Rééquilibrer le volume de texte Dossiers 3 et 4 (p. 9–11, 14) sans doublons avec les infographies.

### Rédaction Dossiers 5–8 (`mag-writer-2`)
1. **[P0 — Bloquant]** Corriger toutes les inégalités mathématiques ambiguës (`> −35 %`, `> −28 pts`, `< −5 pts`, `> −10 %`) p. 20–22.
2. **[P1 — Majeur]** Remplacer l'encadré redondant p. 19 par un décryptage qualitatif inédit (ex. « Une journée en 2031 : U-AD vs U-NE » ou impact carrière) et développer la conclusion narrative p. 19.
3. **[P1]** Purger `volet 5a/5b`, expliciter `GPQA`/`IMO`/`BCI`/`MEG`/`EMG`, introduire `Engage-to-Unlock` dès p. 21, franciser `IC 80 %`, `I²`, `(α, β, γ, μ)`, `HCI`, `RCT`, articuler emploi junior p. 13 vs p. 17.
4. **[P2]** Étoffer légèrement la colonne droite p. 17 et p. 21.

### Illustrations
- Aucune refonte requise : les 5 illustrations éditoriales (`ill_01` à `ill_05`) sont conservées telles quelles en `v2`.
