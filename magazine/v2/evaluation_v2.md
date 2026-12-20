# Évaluation indépendante — *Horizon Cognitif* (`v2`)

**Verdict : À AMÉLIORER** — `v2` est déjà très proche d'un magazine publiable en kiosque (direction artistique solide, 7 infographies très lisibles, zéro débordement ni texte coupé sur 26 pages), mais échoue à l'acceptation en raison d'**un défaut factuel bloquant au Sommaire (p. 2)**, de **trous blancs verticaux marqués (p. 8 et p. 11)** et de **redondances éditoriales inter-dossiers (p. 8, 11, 15, 17)**.

| Métrique | Poids | Note (/10) | Contribution | Seuil `METRIQUES.md` | Statut |
|---|---:|---:|---:|---:|---|
| **Lisibilité (`L`)** | 35 % | **8,8** | 3,08 | `>= 8,5` | Atteint |
| **Rétention des lecteurs (`R`)** | 35 % | **8,4** | 2,94 | `>= 8,5` | Sous le seuil |
| **Style visuel (`V`)** | 30 % | **8,8** | 2,64 | `>= 8,5` | Atteint |
| **Note globale** (`0,35×L + 0,35×R + 0,30×V`) | **100 %** | **8,7 / 10** | **8,66 → 8,7** | `>= 9,0` | **À AMÉLIORER** |
| **Défauts bloquants** | — | **1** | — | `0` | **Bloquant (p. 2)** |

---

## 2. Points forts confirmés

- **Propreté technique exemplaire sur les 26 pages** : zéro débordement (`overflow = 0 px`), zéro élément coupé (`clipped = 0`), zéro chevauchement constaté visuellement sur les 26 PNG ; exactitude 100 % des 10 renvois de pagination du sommaire (`03, 06, 09, 12, 15, 17, 20, 22, 23, 25`).
- **Direction artistique cohérente et mémorable** : couverture (p. 1) et 4e de couverture (p. 26) de qualité kiosque, palette bleu nuit / crème / vermillon / sarcelle / ambre maîtrisée, 5 illustrations éditoriales sur mesure (p. 1, 3, 9, 12, 20) expressives et bien intégrées.
- **Infographies claires en 5 secondes et scientifiquement rigoureuses** : les 7 infographies pleine largeur sont nettes et hiérarchisées. Mentions spéciales à la séparation points absolus vs baisse relative (Infog. 01, p. 4), à l'axe orienté performance + mirage METR (Infog. 04, p. 13), au schéma de bifurcation autour de δ* (Infog. 05, p. 16) et au graphique en haltères des 8 capacités 2031 (Infog. 06, p. 19).
- **Lisibilité et vulgarisation de haut niveau** : phrases courtes (`15,58` mots en moyenne), paragraphes aérés (`41,74` mots en moyenne, max `62`, aucun > 75 mots), indice Kandel-Moles à `67,36`, encadré « Mode d'emploi des repères » dès la page 2 (`U-AD`, `U-NE`, `Base 100`, tests après retrait) et vulgarisation honnête des 3 équations du modèle (p. 16).
- **Variété éditoriale et couverture intégrale des 10 sections** : excellente alternance *En chiffres*, *Mythe vs Réalité*, *Décryptage*, *Radar technologique* (p. 18), *Scène de 2031* (p. 19), *Tableau de bord 6 voyants* (p. 21), *Feuille de route 4 niveaux* (p. 22), *Fiche pratique détachable* (p. 23, remarquable), *Agenda scientifique* (p. 24) et *Glossaire + 12 études* (p. 25). Exclusion explicite de Wang & Fan (rétracté le 22 avril 2026) et lucidité constante sur l'absence d'IRM structurale pluriannuelle.

---

## 3. Défauts bloquants & majeurs

### Bloquant (1)
1. **Inversion factuelle au Sommaire (p. 2, Dossier 02)** : le descriptif affiche *« PISA 2025, effet « béquille » (−17 %) vs tuteurs échafaudés (+48 %) et flagornerie. »* Or, dans Bastani et al. (2025, PNAS) — et sur la page 7 du magazine lui-même — **`+48 %` est le gain en pratique du chatbot libre (`GPT Base`, la « béquille »)**, et non celui des tuteurs échafaudés (`+127 %` en pratique et `≈ 0 %` de perte à l'examen pour `GPT Tutor`, ou gains `> 2×` pour Harvard / Kestin et al., 2025). Ce chiffre inexact en vitrine enfreint la règle d'acceptation n° 3 de `METRIQUES.md`.

### Majeurs (3)
2. **Grands trous blancs centraux disgracieux sur les pages 8 et 11** : dans le gabarit `article_callout`, le collage de l'encadré bas au-dessus du bandeau « À suivre » laisse une large bande beige vide en plein milieu de la page (`layout_whitespace_pct` à `44,0 %` en p. 8 et `43,5 %` en p. 11, `pixel_bg_pct` à `88,6 %` en p. 11 où la colonne de gauche s'arrête au tiers supérieur).
3. **Encadrés et exergues hors sujet ou redondants (p. 8 et p. 11)** :
   - **P. 8** : l'encadré vert `LEÇON CLÉ · DESIGN PÉDAGOGIQUE` répète les chiffres de Bastani et al. (`67 %` vs `37 %` de requêtes simples), déjà présentés deux fois sur la page 7 (Infographie 02 + corps de texte), alors que la page 8 traite des compagnons affectifs et de la flagornerie morale.
   - **P. 11** : l'exergue (« Les chercheurs assistés publient trois fois plus… ») répète Hao et al. (déjà dans le texte et l'Infographie 03 en p. 10) au milieu d'une page consacrée à la contagion linguistique (Kobak, Holzwarth, Yakura).
4. **Redondances inter-dossiers et recyclage de cartes KPI (p. 15 et p. 17)** :
   - **P. 15 (Dossier 05)** : la carte KPI `+49 %` (Cheng et al., 2026) duplique exactement celle de la p. 6 ; le texte réexpose Shaw & Nave (`1 372`, `+25 / −15 pts`) et Fernandes (`698`) quasi à l'identique de la p. 5, tout en changeant « capitulation cognitive » (p. 5) en « reddition cognitive » (p. 2, 15, 25) sans expliciter le lien.
   - **P. 17 (Dossier 06)** : le chapô répète pour la 3e fois `53 % / 88 %` (après p. 2 et p. 3), et la 3e carte KPI recycle `−29 pts` Canada PISA (déjà p. 6–7) au lieu de valoriser un chiffre prospectif inédit (ex. `93 %` cybersécurité, `> 9 M` lunettes Meta ou `> 80 %` soutien émotionnel Character.AI).

---

## 4. Audit visuel page par page (p. 1 à p. 26)

- **Page 1 (Couverture)** : Superbe composition bleu nuit et cerveau lumineux, hiérarchie typographique impeccable, trois accroches thématiques lisibles et code-barres propre. Zéro défaut.
- **Page 2 (Édito & Sommaire)** : Grille très structurée et claire, encadré « Mode d'emploi des repères » bien pensé, pagination exacte. **Bloquant factuel** dans la notice Dossier 02 (`tuteurs échafaudés (+48 %)`) et légère imprécision en Dossier 06 (`huit capacités projetées entre 80,0 et 113,3`, qui sont les moyennes composites).
- **Page 3 (Dossier 01 — Ouverture)** : Illustration du cerveau très réussie, 4 cartes KPI équilibrées, lettrine nette et deux colonnes propres ; légère réserve blanche en bas de colonne 2 (acceptable).
- **Page 4 (Dossier 01 — Infog. 01)** : Infographie très lisible distinguant rigoureusement écarts absolus (pts) et baisse relative (%), bon rythme texte + exergue. Anglicisme `preprint` (3×) dans l'infographie.
- **Page 5 (Dossier 01 — Clôture)** : Très bon équilibre vertical entre les deux colonnes, l'exergue, le bloc *Mythe vs Réalité* (3 paires lisibles) et la transition « À suivre ».
- **Page 6 (Dossier 02 — Ouverture)** : Bandeau typographique sombre élégant, 4 cartes KPI percutantes, deux colonnes bien équilibrées et ancrées par l'exergue à droite.
- **Page 7 (Dossier 02 — Infog. 02)** : Infographie double très claire (courbes PISA + face-à-face béquille/tuteur + barres Harvard). Bas de page un peu court (`footer_clearance_px: 122`) ; expression `« nègre littéraire »` à remplacer en français canadien.
- **Page 8 (Dossier 02 — Clôture)** : **Défaut visuel et éditorial** — grand trou blanc horizontal au milieu de la page au-dessus du bloc *Décryptage*, et encadré vert `LEÇON CLÉ` redondant (Bastani `67 % / 37 %` déjà en p. 7) et décalé par rapport au sujet de la page.
- **Page 9 (Dossier 03 — Ouverture)** : Illustration éditoriale (oiseaux origami gris vs oiseau polychrome jaillissant d'un livre) très évocatrice ; KPI, lettrine et colonnes bien calés.
- **Page 10 (Dossier 03 — Infog. 03)** : Infographie symétrique vert/rouge très percutante et proportionnellement exacte ; petite imprécision `824 634 podcasts` dans le bandeau orange (dialogues spontanés). Bas de page propre.
- **Page 11 (Dossier 03 — Clôture)** : **Défaut visuel majeur** — colonne gauche très courte laissant un large vide beige (~25 % de la hauteur) au centre de la page au-dessus de *Mythe vs Réalité*, et exergue Hao et al. déplacé de la page 10.
- **Page 12 (Dossier 04 — Ouverture)** : Illustration du pont suspendu au-dessus du gouffre très dynamique, excellente densité verticale (`footer_clearance_px: 24`), zéro défaut visuel.
- **Page 13 (Dossier 04 — Infog. 04)** : Infographie remarquable (axe performance + barre pointillée du mirage METR de 39 pts + panneau méta-analyses Vaccaro/Berger), texte dense mais très lisible en deux colonnes équilibrées.
- **Page 14 (Dossier 04 — Clôture)** : Nettement mieux équilibrée que p. 8 et p. 11 grâce aux 4 cartes KPI en tête et aux deux exergues qui remplissent la moitié supérieure avant *Décryptage* (Centaure/Cyborg).
- **Page 15 (Dossier 05 — Ouverture)** : Mise en page typographique sombre très propre et bien remplie. Défaut éditorial de redondance (carte KPI `+49 %` déjà en p. 6 ; reprise de Shaw & Nave / Fernandes de la p. 5).
- **Page 16 (Dossier 05 — Infog. 05)** : Une des meilleures pages du numéro — schéma tri-systémique d'une limpidité remarquable, texte concis, encadré *Décryptage* des 3 équations en 4 cartes parfaitement calé sans encombrement.
- **Page 17 (Dossier 06 — Ouverture)** : Maquette équilibrée et propre ; redondance éditoriale de la carte KPI `−29 pts` (PISA Canada) et du couple `53 % / 88 %` en chapô.
- **Page 18 (Dossier 06 — Radar 5 vagues)** : Grille 3+2 des cinq vagues technologiques très claire et lisible, suivie de deux colonnes propres ; détail mineur : `US` (carte 4) vs `É.-U.` (carte 1) et `MEG à 39 % d'erreur` sans précision « de mots ».
- **Page 19 (Dossier 06 — Infog. 06)** : Graphique en haltères (*dumbbell chart*) de niveau *MIT Technology Review*, lisible instantanément ; *Scène de 2031* (9 h–16 h 30) très concrète et équilibrée.
- **Page 20 (Dossier 07 — Ouverture)** : Superbe illustration de boussole et trois routes divergentes, 3 cartes scénarios A/B/C très lisibles, colonnes bien calibrées ; détail mineur : `profs` (carte C) au lieu d'« enseignants ».
- **Page 21 (Dossier 07 — Infog. 07 & Voyants)** : Page riche mais étonnamment aérée et lisible : infographie des 3 scénarios + bandeau fenêtre 2026–2029 + 2 colonnes + tableau de bord en 6 cartes ; `US` (carte 6) vs `É.-U.` (carte 2).
- **Page 22 (Dossier 08 — Feuille de route)** : Ouverture sombre dynamique, 2 colonnes claires, grille 2×2 des 4 niveaux d'action avec cibles 2031 en pastilles vertes, bas de page propre (`footer_clearance_px: 6` sans tassage).
- **Page 23 (Fiche pratique détachable)** : Page vedette du magazine — cadre pointillé avec icône ciseaux `DÉTACHER`, 5 règles numérotées hyper lisibles avec bloc vert *Geste dès demain* et appuis scientifiques. Zéro défaut visuel.
- **Page 24 (Limites, Agenda & Conclusion)** : Très bon équilibre entre les 4 cartes KPI, les deux colonnes (4 limites + conclusion), les 5 priorités de recherche et le cartouche bleu nuit *Mot de la fin*.
- **Page 25 (Glossaire & Sources)** : Très propre — 8 notions clés en 2×4 bien aérées et 12 études phares en 2×6 avec bandeau de rappel de l'exclusion de Wang & Fan. Lisibilité irréprochable.
- **Page 26 (4e de couverture)** : Clôture élégante assortie à la une, filet vertical vermillon, 3 cartes phares (`+33,3 pts`, `2026–2029`, `5 règles`), encadré citation finale et colophon net.

---

## 5. Audit éditorial & fidélité factuelle

### Couverture des 10 sections du rapport source
- **10 / 10 sections couvertes** avec une fidélité remarquable dans le corps des dossiers et dans les 12 études phares.

### Écarts factuels ou imprécisions relevés
1. **Bloquant — P. 2 (Sommaire, Dossier 02)** : `tuteurs échafaudés (+48 %)` est **faux** (`+48 %` = `GPT Base` en pratique ; le tuteur échafaudé fait `+127 %` en pratique / `≈ 0 %` perte à l'examen dans Bastani, ou `> 2×` dans Kestin).
2. **Mineur — P. 10 (Infographie 03)** : `824 634 podcasts` → `824 634 dialogues spontanés` (sur 931 450 épisodes audio).
3. **Mineur — P. 2 (Sommaire, Dossier 06)** : `huit capacités projetées entre 80,0 et 113,3` → préciser `moyenne composite projetée de 80,0 à 113,3`.

### Style, vulgarisation et français canadien
- **P. 7** : `« nègre littéraire »` → `« prête-plume »` (norme éditoriale québécoise/OQLF).
- **Harmonisation** : unifier « capitulation cognitive » (p. 5) et « reddition cognitive » (p. 2, 15, 25).
- **Anglicismes** : `preprint` → `prépub.` (p. 4), `feedback` → `rétroaction` (p. 12, 13, 16, 22), `US` → `É.-U.` / `américains` (p. 18, 21), `prompts` → `requêtes` (p. 22), `profs` → `enseignants` (p. 20), `ventiler` → `vider son cœur` (p. 23).
- **Raccourcis à expliciter** : `MAIL` (*Media and AI Literacy*, p. 21–22), `triptyque d'évaluation` (nommer les 3 volets p. 22), `MEG à 39 % d'erreur sur les mots décodés` (p. 18), `ancrage vers les thèmes proposés` (p. 9).

---

## 6. Recommandations priorisées par rôle (pour passer `>= 9,2 / 10` en `v3`)

1. **Maquette** : corriger le bloquant factuel p. 2 (Sommaire Dossier 02 + Dossier 06) et supprimer le trou blanc central sur p. 8 et p. 11 (`< 35 %` de blanc).
2. **Rédaction 1–4** : remplacer l'encadré redondant p. 8 (par un repère jeunesse/attachement) et l'exergue déplacé p. 11 (par un exergue contagion linguistique), étoffer de 1 court paragraphe p. 8 et p. 11, polir français canadien (`prête-plume`, `reddition cognitive`, `rétroaction`, `ancrage`).
3. **Rédaction 5–8** : dédupliquer p. 15 (`+49 %` + rappel court de Shaw & Nave / Fernandes) et p. 17 (`53 % / 88 %`, `−29 pts` remplacé par un chiffre 2026–2031 inédit), franciser `US`/`profs`/`feedback`/`prompts`/`ventiler`, expliciter `MAIL`, `triptyque d'évaluation`, `MEG`.
4. **Infographies** : finitions mineures sur Infog. 01 (`prépub.`), Infog. 03 (`dialogues spontanés`) et Infog. 04 (`rétroaction`).
5. **Illustrations** : aucune retouche requise (5/5 validées).
