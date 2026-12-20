# Métriques d'évaluation du magazine *Horizon Cognitif*

Chaque itération (`v1`, `v2`, `v3`, …) est évaluée sur 10 par un **sous-agent réviseur indépendant** (contexte vierge à chaque version, sans accès aux échanges de l'essaim) à partir du HTML/PDF final, des statistiques textuelles automatisées et de l'inspection visuelle de **chaque page rendue en PNG**.

## 1. Grille de trois métriques simples

| Métrique | Poids | Indicateurs mesurés | Cible d'excellence (`>= 9/10`) |
|---|---:|---|---|
| **Lisibilité** (`L`) | **35 %** | Longueur moyenne des phrases, longueur des paragraphes, indice de lisibilité français (Kandel-Moles), vulgarisation immédiate du jargon technique, clarté des titres/chapôs/intertitres, qualité du français canadien | Phrases moyennes `14–20` mots ; paragraphes courts (`<= 75` mots, aucun mur de texte) ; chaque terme technique (*Artificial Hivemind*, *deskilling*, *U-AD/U-NE*, *Système 3*) expliqué en langage courant dès sa première apparition ; hiérarchie limpide |
| **Rétention des lecteurs** (`R`) | **35 %** | Force des accroches narratives, rythme et variété éditoriale (exergues, encadrés *En chiffres*, *Mythe vs Réalité*, *À retenir*, guide pratique en 5 règles), transition d'un dossier à l'autre, fidélité aux chiffres du rapport sans lourdeur académique | Chaque dossier s'ouvre sur une tension ou une image mémorable ; au moins 1 point d'ancrage visuel/éditorial par page ; les 10 sections du rapport sont couvertes avec 100 % de fidélité factuelle dans un ton vivant de magazine scientifique (*Québec Science*, *L'Actualité*, *MIT Technology Review*) |
| **Style visuel** (`V`) | **30 %** | Cohérence de la direction artistique, intégration des visuels personnalisés (illustrations éditoriales + infographies sur mesure), équilibre des grilles multi-colonnes et des espaces blancs (`25–35 %`), pagination exacte au sommaire, propreté typographique | Couverture et ouvertures de dossiers percutantes ; infographies immédiatement lisibles en 5 secondes ; zéro texte coupé, zéro chevauchement, zéro page quasi vide ou orpheline, images nettes à ratio exact |

## 2. Formule de la note globale

$$\text{Note globale} = 0{,}35 \times L + 0{,}35 \times R + 0{,}30 \times V$$

Arrondie à une décimale sur 10.

## 3. Règle d'acceptation (critère d'arrêt)

Une itération est acceptée comme **version finale** uniquement si **les trois conditions** suivantes sont réunies :
1. **Note globale `>= 9,0 / 10`** attribuée par un réviseur indépendant neuf ;
2. **Aucune sous-note inférieure à `8,5 / 10`** (`L >= 8,5`, `R >= 8,5`, `V >= 8,5`) ;
3. **Zéro défaut visuel ou factuel bloquant** (aucun débordement/texte coupé, aucun chevauchement, aucune erreur de pagination au sommaire, aucun chiffre inexact par rapport au rapport source).
