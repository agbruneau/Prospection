# Barème de qualité éditoriale et visuelle — Magazine *HORIZON AGENTIQUE*

Ce référentiel définit la méthode d'évaluation reproductible sur **10 points** appliquée à chaque version du magazine (`v1`, `v2`, `v3`…) afin de garantir un livrable digne d'un grand hors-série de kiosque (*The Economist*, *MIT Technology Review*, *L'actualité*) tout en préservant l'exactitude probatoire du rapport source arrêté au **20 décembre 2026**.

---

## 1. Seuil de réussite et vue d'ensemble

- **Seuil de validation finale** : **≥ 9,0 / 10** ET **aucune règle de plafonnement active**.
- **Plancher par axe** : chaque axe doit atteindre au moins **80 %** de son poids (Lisibilité ≥ 2,8/3,5 ; Rétention ≥ 2,8/3,5 ; Style visuel ≥ 2,4/3,0).
- **Double contrôle** : mesures automatisées reproductibles par `magazine/tools/score_metrics.py` (`metrics.json` / `metrics.md`) complétées par une vérification éditoriale et visuelle directe des pages PNG rendues.

| Axe d'évaluation | Poids | Note max | Plancher (80 %) | Nature de la mesure |
| --- | :---: | :---: | :---: | --- |
| **1. Lisibilité** | 35 % | 3,5 pts | 2,8 pts | Automatisée (HTML) + revue éditoriale (acronymes) |
| **2. Rétention des lecteurs** | 35 % | 3,5 pts | 2,8 pts | Automatisée (ancrages/formats) + revue éditoriale/factuelle |
| **3. Style visuel** | 30 % | 3,0 pts | 2,4 pts | Automatisée (PDF/actifs/blanc) + inspection visuelle PNG |
| **Total** | **100 %** | **10,0 pts** | **≥ 9,0 / 10** | **Sous réserve des règles de plafonnement (section 5)** |

---

## 2. Axe 1 — Lisibilité (35 % — 3,5 points)

Objectif : transformer un rapport académique dense en prose journalistique claire, fluide et rythmée en français canadien (termes techniques anglais conservés).

| Critère | Poids | Cible plein score (100 %) | Zone acceptable (70 %) | Hors cible (≤ 40 %) | Mesure |
| --- | :---: | --- | --- | --- | --- |
| **1.1 Longueur moyenne des phrases** | 0,8 pt | **14 à 20 mots** | 12–13,9 ou 20,1–22 mots | < 12 ou > 24 mots (ou > 20 % phrases > 30 mots) | `score_metrics.py` |
| **1.2 Score de lisibilité français Kandel-Moles** | 0,8 pt | **≥ 50** (idéal 52–68) | 44 à 49,9 | < 40 (style académique lourd) | `score_metrics.py` |
| **1.3 Longueur moyenne des paragraphes** | 0,7 pt | **≤ 75 mots** (idéal 45–75) | 75,1 à 90 mots | > 105 mots | `score_metrics.py` |
| **1.4 Absence de murs de texte** | 0,7 pt | **0 bloc narratif > 180 mots** sans respiration | 1 bloc de 181–210 mots | ≥ 2 blocs > 180 mots (ou 1 bloc > 220 mots) | `score_metrics.py` |
| **1.5 Acronymes et clarté terminologique** | 0,5 pt | 100 % des acronymes techniques/réglementaires expliqués dès le contexte ou au glossaire | 1–2 acronymes mineurs non explicités | Jargon opaque récurrent non décodé | Revue éditoriale |

> **Formule Kandel-Moles (1958)** appliquée dans `score_metrics.py` :
> `KM = 207 − 1,015 × (mots / phrase) − 0,736 × (syllabes / 100 mots)`
> Repères : `< 35` très difficile (juridique/académique) · `35–49` difficile · **`50–65` presse spécialisée fluide (cible)** · `> 65` grand public très accessible.

---

## 3. Axe 2 — Rétention des lecteurs (35 % — 3,5 points)

Objectif : maintenir l'attention d'un dirigeant ou d'un praticien de la première à la dernière page grâce au rythme, à la variété des formats et à une rigueur factuelle irréprochable.

| Critère | Poids | Cible plein score (100 %) | Zone acceptable (70 %) | Hors cible (≤ 40 %) | Mesure |
| --- | :---: | --- | --- | --- | --- |
| **2.1 Densité d'ancrages visuels et éditoriaux** | 1,0 pt | **≥ 1,2 ancrage / page** (exergues, chiffres-chocs, encadrés, tableaux, frises, boîtes à retenir, illustrations, SVG) | 0,9 à 1,19 / page | < 0,8 / page | `score_metrics.py` |
| **2.2 Variété des formats éditoriaux** | 0,8 pt | ≥ 7 types de blocs/formats distincts (reportage, décryptage, chronologie, portraits 6 métiers, scénarios, guide d'action, glossaire) | 5–6 types | ≤ 4 types (monotonie texte + titres) | `score_metrics.py` + revue |
| **2.3 Accroches narratives et scannabilité** | 0,7 pt | Ouvertures concrètes (scène terrain ou tension métier), chapeaux incisifs, intertitres évocateurs, balises `EN CLAIR` / `REPÈRE CANADA` / `CAS VÉCU` | Accroches correctes mais quelques ouvertures institutionnelles | Entrées bureaucratiques ou titres descriptifs plats | Revue éditoriale |
| **2.4 Exactitude factuelle & démarcation temporelle** | 1,0 pt | **0 chiffre/date inventé ou erroné** par rapport à `key_facts.json` ; distinction limpide **Vérifié (≤ 20 déc. 2026)** vs **Prospective (2027–2031)** | Distinction présente mais parfois implicite | Fait déformé ou confusion vérifié/prospectif (**déclenche un plafonnement**) | Revue factuelle vs `_source/` |

---

## 4. Axe 3 — Style visuel (30 % — 3,0 points)

Objectif : offrir l'expérience tactile, graphique et typographique d'un véritable magazine imprimé/numérique haut de gamme.

| Critère | Poids | Cible plein score (100 %) | Zone acceptable (70 %) | Hors cible (≤ 40 %) | Mesure |
| --- | :---: | --- | --- | --- | --- |
| **3.1 Couverture magazine pleine page** | 0,7 pt | Pleine page US Letter sans marges blanches, masthead puissant, surtitre hors-série/date, grand titre, sous-titre, 4 accroches contrastées WCAG AAA, visuel `cover_hero.png` sans texte parasite | Bonne lisibilité mais équilibre perfectible | Couverture amateur, texte illisible ou artefact visuel (**plafonnement**) | Inspection PNG P1 |
| **3.2 Cohérence de la direction artistique** | 0,7 pt | Palette unifiée respectée, hiérarchie Serif/Sans/Mono, grilles 2–3 colonnes variées, lettrines, **blanc tournant 25–35 %** | Quelques pages trop denses (< 20 % blanc) ou trop aérées (> 45 %) | Mise en page disparate ou blocs uniformes de type document Word | `score_metrics.py` + inspection PNG |
| **3.3 Pertinence et lisibilité des visuels personnalisés** | 0,8 pt | 6 illustrations PNG cohérentes sans texte parasite + 8 infographies SVG vectorielles exactes, légendées, **0 chevauchement** de libellés | Légère tension typographique sur 1 SVG sans perte de sens | Texte tronqué, libellés superposés ou chiffre incohérent dans un SVG | `score_metrics.py` + inspection PNG |
| **3.4 Finition technique PDF/HTML** | 0,8 pt | **0 débordement**, **0 texte tronqué**, **0 chevauchement**, **0 page quasi vide** (< 40 mots hors couverture/visuel plein), **100 % des images/SVG chargés**, folios & sommaire exacts | 1 anomalie cosmétique mineure sans perte de texte | Débordement, page quasi vide injustifiée ou actif cassé (**plafonnement**) | `score_metrics.py` + inspection PNG |

---

## 5. Règles de plafonnement (Caps éliminatoires)

Même si la somme arithmétique dépasse 8,0/10, la **note globale est plafonnée à ≤ 8,0 / 10** dès qu'au moins une des trois conditions critiques suivantes est constatée :

1. **Défaut visuel critique** : débordement hors page, texte tronqué ou coupé, superposition lisible de blocs ou de libellés SVG, image ou SVG manquant/cassé, page quasi vide (< 40 mots) injustifiée, ou désynchronisation manifeste entre le Sommaire et les folios réels.
2. **Fait déformé ou rupture de discipline probatoire** : donnée chiffrée inventée ou contredisant `magazine/_source/key_facts.json`, erreur sur une date réglementaire promulguée (ex. BSIF E-23 / AMF le 1er mai 2027, EU AI Act Annexe III le 2 décembre 2027), reprise d'une erreur purgée à l'Annexe D (ex. UBS TRIO), ou présentation d'une projection 2027–2031 comme un fait déjà vérifié en 2026.
3. **Couverture médiocre** : absence de visuel pleine page, manque de masthead/date/accroches, contraste insuffisant rendant les titres difficiles à lire, ou texte généré corrompu visible dans l'illustration de couverture.

---

## 6. Protocole de mesure automatisée

Commande à exécuter sur chaque version construite (`v1`, `v2`, `v3`…) :

```powershell
C:\Python314\python.exe magazine/tools/score_metrics.py magazine/v1
```

Sorties générées automatiquement dans le dossier de version :
- `magazine/vN/metrics.json` : jeu complet de mesures (pages PDF/HTML, mots par page, longueur moyenne des phrases, Kandel-Moles français, longueur moyenne des paragraphes, murs de texte > 180 mots, inventaire des ancrages et densité/page, pages quasi vides, blanc tournant estimé, validation intégrale des actifs PNG/SVG, détection de débordements PDF, sous-scores automatisés et drapeaux de plafonnement).
- `magazine/vN/metrics.md` : rapport synthétique lisible en français canadien prêt à être annexé à la revue de version.
