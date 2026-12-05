---
title: "Exploitation de Google Colab et des TPU pour le calcul de nombres de Fibonacci massifs"
subtitle: "Rapport de prospection — Faisabilité et pistes d'évolution pour agbruneau/Fibonacci"
author:
  - Pipeline Wyvern (prospection technique)
date: "Décembre 2026"
lang: fr-CA
abstract-title: "Résumé"
abstract: |
  Ce rapport évalue la faisabilité technique et opérationnelle d'une évolution du dépôt `agbruneau/Fibonacci` visant à exploiter des accélérateurs TPU via Google Colab et ses nouveaux outils d'automatisation (`colab-mcp` et `google-colab-cli`) pour calculer des nombres de Fibonacci massifs (*F*(*n*) au-delà de *n* = 10⁸). L'analyse croise 20 sources primaires couvrant le code et les benchmarks de `agbruneau/Fibonacci`, l'architecture réelle de `colab-mcp` et de `google-colab-cli`, les spécifications officielles des Cloud TPU v5e et v6e (Trillium), les limites de précision 64 bits de JAX/XLA, ainsi que les travaux récents d'arithmétique modulaire sur MXU (Lu et al., CROSS, MORPH). Deux conclusions majeures s'imposent. D'une part, `colab-mcp` est un pont WebSocket lié à un onglet navigateur conçu pour le prototypage interactif assisté par agent, alors que `google-colab-cli` (Linux/macOS, donc WSL sous Windows) offre une voie sans tête nettement mieux adaptée au lancement de campagnes de calcul sur `TPU v5e-1` ou `v6e-1`. D'autre part, les TPU ne supportent pas nativement le `float64` ni l'arithmétique entière large sur leurs unités matricielles MXU : un portage naïf échoue à exploiter le matériel. Une accélération réelle exige de reformuler la multiplication de grands entiers en transformées NTT/RNS projetées sur les MXU `int8` (à la manière de CROSS et MORPH), un effort de recherche pertinent pour la vocation de laboratoire de `Fibonacci`, mais moins direct qu'un backend CPU FLINT ou GPU pour le débit brut.
---

## 1. Contexte et point de départ : `agbruneau/Fibonacci`

Le dépôt `agbruneau/Fibonacci` rassemble deux laboratoires d'expérimentation logicielle et algorithmique prenant le calcul exact du *n*-ième nombre de Fibonacci *F*(*n*) comme banc d'essai mesurable [1]. Le calcul de *F*(*n*) n'y est pas une fin en soi : sa réponse est vérifiable à l'octet près, plusieurs algorithmes sont directement comparables et la croissance de la taille des entiers rend immédiatement visible tout écart de conception [1].

### 1.1 Architecture actuelle et points d'extension

Le dépôt regroupe deux projets autonomes dans des sous-dossiers distincts [1] :

- **`FibGo/` (FibCalc, v5.1.0)** : calculateur haute performance en Go 1.26.1+ (21 532 lignes de code de production et 35 921 lignes de tests, couverture mesurée à 93,3 %) combinant le Fast Doubling de Takahashi à deux carrés par bit, l'exponentiation matricielle Strassen-Winograd, une multiplication FFT récursive de Schönhage-Strassen sur anneaux de Fermat dérivée de `remyoudompheng/bigfft`, du parallélisme adaptatif, une optimisation guidée par profil (PGO) et un calculateur optionnel lié à `libgmp` (`-tags gmp`) [1].
- **`FibPolyglotte/` (Fib)** : une même interface en ligne de commande écrite quatre fois (Go, Rust, TypeScript et Python) sous un contrat vérifié à l'octet près, avec une borne de terme portée à *n* = 1 000 000 [1].

Sur le plan architectural, `FibGo/` expose des points d'extension nets pour intégrer un nouveau moteur de calcul sans bouleverser l'application [1]. Les calculs reposent sur les interfaces `Calculator` et `CoreCalculator` (`CalculateCore(ctx, reporter, n, opts) (*big.Int, error)`), enregistrées dans un registre (`DefaultFactory`), ainsi que sur la hiérarchie `Multiplier` / `DoublingStepExecutor` pour substituer la primitive de multiplication ou le pas de dédoublement [1]. Le calculateur GMP (`-tags gmp`) illustre déjà ce patron : il implémente `CoreCalculator` en remplaçant intégralement la boucle interne et les types numériques tout en conservant l'annulation par `context.Context` et le suivi de progression [1].

### 1.2 Profil de performance mesuré et goulots réels

Les campagnes d'audit de décembre 2026 (`bench-scale-2026-12.txt`, `bench-gmp-2026-12.txt` et `mem-baseline-2026-12.txt`, exécutées sur un hôte Linux x86-64 à 2 vCPUs Intel Xeon 2,30 GHz sous `go1.26.1`) fournissent une ligne de base rigoureuse [1] :

- À *n* = 10 000 000 (6 942 418 bits, 2 089 878 octets en base 10), Fast Doubling atteint une médiane de 60,16 ms (et 58,99 ms dans `bench-baseline.txt`) contre 53,43 ms (médiane sur 8 échantillons) pour `GMPCalculator` et 62,42 ms pour `FFTBased` [1].
- À *n* = 100 000 000 (69 424 191 bits, soit 20 898 765 octets en sortie décimale), `FFTBased` s'exécute en 825,7 ms (médiane sur 5 essais, 418,1 MiB alloués) et devance légèrement `FastDoubling` (881,2 ms) et `MatrixExp` (2,905 s) sur 2 vCPUs [1]. Un relevé antérieur (`v5.0.0`, septembre 2026, sur 24 threads Intel Core Ultra 9 275HX) mesurait déjà 193,2 ms pour `FastDoubling` à *n* = 100 000 000 [1].
- **Goulot majeur identifié en sortie** : dans `mem-baseline-2026-12.txt`, le calcul nu de *F*(10⁸) en CLI prend 0,882 s pour un pic RSS de 203,4 MiB, mais la conversion et l'écriture en base 10 complète (`FormatDecimalFast`) portent le temps total à 16,541 s sur `stdout` et 18,881 s vers un fichier, avec un pic RSS de 1 525,2 à 1 530,2 MiB [1].

Ces mesures posent un cadre exigeant : pour qu'un déport vers un accélérateur cloud (TPU ou GPU) ait un intérêt mesurable face à `FibGo`, il doit viser des indices nettement supérieurs à *n* = 10⁸ (typiquement *n* ≥ 10⁹, où le calcul binaire pur commence à se compter en dizaines de secondes sur CPU) et ne pas être annulé par le transfert réseau ou la conversion décimale [1].

## 2. Écosystème Google Colab pour l'automatisation : `colab-mcp` face à `google-colab-cli`

L'intérêt récent pour Google Colab comme moteur de calcul déporté par des agents locaux a été popularisé par l'intégration de Compute Units Colab dans les abonnements Google AI (forfaits Gemini) [2][7] et par la publication en 2026 de deux outils officiels au sein de l'organisation GitHub `googlecolab` : `colab-mcp` [4] et `google-colab-cli` [6].

### 2.1 `colab-mcp` : un pont WebSocket lié au navigateur

Annoncé par Google le 17 mars 2026, `colab-mcp` est un serveur open-source fondé sur le Model Context Protocol (MCP) qui donne à un agent local (Gemini CLI, Claude Code, Windsurf ou tout client compatible) le contrôle programmatique d'un notebook Colab : création de fichiers `.ipynb`, rédaction et réorganisation de cellules Markdown et Python, installation de paquets (`!pip install`) et exécution en temps réel [3][4]. L'objectif déclaré par Google est d'offrir un bac à sable de prototypage rapide dont l'artefact reste un notebook reproductible inspectable par l'humain [3].

L'inspection directe du code source de `googlecolab/colab-mcp` (`src/colab_mcp/session.py` et `websocket_server.py`) révèle toutefois des contraintes structurelles décisives pour un usage en calcul intensif [4] :

- **Couplage strict au navigateur** : le serveur local (basé sur FastMCP et lancé via `uvx git+https://github.com/googlecolab/colab-mcp`) ouvre un serveur WebSocket sur `localhost` qui n'accepte qu'une seule connexion exclusive provenant des origines `https://colab.research.google.com` ou `https://colab.google.com` [4].
- **Initialisation interactive** : lorsque l'outil injecté `open_colab_browser_connection` est invoqué sans session active, il appelle `webbrowser.open_new` vers `/notebooks/empty.ipynb` avec un jeton temporaire et un port en fragment d'URL, puis attend jusqu'à 60 secondes la connexion du frontend Colab [4].
- **Dépendance client** : le client MCP doit s'exécuter localement et prendre en charge `notifications/tools/list_changed`, car les outils effectifs de manipulation du notebook ne sont exposés qu'après l'établissement du pont avec le navigateur [4].

Dans la vidéo de Mark Kashef du 4 décembre 2026 — qui a motivé cette prospection —, l'usage démontré illustre bien cette nature d'orchestration depuis un assistant IA pour des tâches lourdes (modèles Qwen 14B, transcription par lot, rendu Blender 3D sans tête sur GPU cloud autour du repère 6 min 53 s – 7 min 19 s) [2]. En revanche, `colab-mcp` n'est pas conçu comme une bibliothèque RPC bas niveau appelée par un binaire Go compilé tel que `fibcalc` [3][4].

### 2.2 `google-colab-cli` : l'alternative sans tête dans l'organisation `googlecolab`

L'exploration de l'organisation `github.com/googlecolab` met en évidence un second outil officiel plus récent, annoncé le 5 juin 2026 et activement maintenu : **`google-colab-cli`** [5][6]. Contrairement à `colab-mcp`, cet outil en ligne de commande (installable via `uv tool install google-colab-cli`) permet de piloter des runtimes Colab sans ouvrir le navigateur [5][6] :

- **Provisionnement explicite d'accélérateurs** : `colab new --tpu v5e1` ou `colab new --tpu v6e1` (ainsi que `--gpu T4|L4|G4|A100|H100`) alloue une VM distante en quelques secondes [6].
- **Exécution éphémère et récupération d'artefacts** : `colab run --tpu v6e1 script.py` provisionne la VM, transfère et exécute un script local avec arguments, puis libère automatiquement la ressource ; `colab exec`, `colab upload`, `colab download`, `colab ssh` et `colab log` (export en `.ipynb`, `.md`, `.jsonl`) complètent le cycle [5][6].
- **Suivi du budget et intégration agent** : `colab usage` affiche le solde et le taux de consommation des Compute Units, et le paquet embarque un fichier skill pour les agents disposant d'un terminal (l'annonce officielle cite explicitement Antigravity, Claude Code et Codex) [5][6].

Deux limites documentées dans le dépôt `google-colab-cli` doivent être anticipées pour `agbruneau/Fibonacci` : le CLI ne supporte actuellement que **Linux et macOS** (pas Windows natif, ce qui impose de l'exécuter depuis WSL sous Windows), et le drapeau `--high-mem` est ignoré pour les runtimes L4 et TPU car ceux-ci ne proposent qu'une seule forme de machine [6].

### 2.3 Forfaits Google AI, Compute Units et conditions d'utilisation

Depuis le 22 septembre 2026, les abonnements payants Google AI (hors forfaits Google One de stockage seul et hors essais gratuits) incluent automatiquement des avantages Colab cumulables avec un abonnement Colab existant : une dotation mensuelle de Compute Units, un accès prioritaire à des GPU et TPU plus rapides et, au palier Google AI Ultra, l'exécution ininterrompue en arrière-plan sans garder d'onglet navigateur ouvert [7][8]. Cette formule offre un plafond mensuel prévisible, sans risque de facturation imprévue à la carte [2].

Par comparaison, la facturation directe Google Cloud TPU à la demande s'établit à partir de 1,20 $ US par puce-heure dans les principales régions américaines (1,416 $ US à Dallas ; 0,60 $ US en mode Flex-start) pour un TPU v5e et à 2,70 $ US par puce-heure pour un TPU v6e Trillium (1,35 $ US en Flex-start) [11]. Pour de l'expérimentation ponctuelle, exploiter les Compute Units déjà incluses dans un forfait Google AI évite donc un surcoût GCP dédié [7][11].

Il faut néanmoins tenir compte des règles d'utilisation de Colab (FAQ officielle) : les runtimes gérés interdisent l'hébergement de services web sans lien avec le calcul interactif, le contournement par conteneurisation ou le minage, et — sur le palier gratuit sans solde positif de Compute Units — interdisent les shells SSH, le contournement de l'UI notebook et les workers de calcul distribué [8]. Un solde positif de Compute Units (via un forfait Google AI payant ou Colab Pro/Pro+) est donc requis pour automatiser proprement des sessions via `colab ssh` ou `google-colab-cli` [6][8].

## 3. Contraintes matérielles des TPU Colab (`v5e-1` et `v6e-1`) pour l'arithmétique exacte

Évaluer l'intérêt des TPU pour calculer *F*(*n*) exige de confronter les caractéristiques matérielles des deux générations de puces accessibles dans Colab (`v5e-1` et `v6e-1`) [6] aux besoins de l'arithmétique entière de précision arbitraire.

### 3.1 Architecture matérielle : puissance matricielle contre arithmétique scalaire

Sur Colab, les runtimes TPU exposent des tranches à une seule puce (`v5e1` ou `v6e1`, soit un TensorCore unique) [6][9][10]. Les spécifications officielles Google Cloud résument un déséquilibre très marqué en faveur des produits matriciels basse précision :

- **Cloud TPU v5e (1 puce)** : 1 TensorCore équipé de quatre unités matricielles MXU, d'une unité vectorielle et d'une unité scalaire ; 197 TFLOPs de crête en `bf16` et 393 TOPs en `int8` ; 16 GiB de HBM physique (dont une fraction réservée par le système et `libtpu`) à 819 GB/s de bande passante [9].
- **Cloud TPU v6e / Trillium (1 puce)** : 1 TensorCore relié par PCIe Gen5 x8, intégrant deux MXU 256 × 256, une unité vectorielle VPU 128 × 8 (128 voies × 8 sous-voies), deux unités cross-lane (XLU), une unité scalaire (SPU) et un coprocesseur SparseCore ; 918 TFLOPs en `bf16`, 1 836 TOPs en `int8` et 32 Go de HBM à 1 638 GB/s [10].

La documentation Pallas de JAX éclaire le modèle de programmation qui en découle : un TPU fonctionne comme une machine séquentielle dotée de registres vectoriels très larges, où les accès HBM ne se font pas directement mais par préchargement DMA asynchrone vers les niveaux de mémoire internes, et où les calculs matriciels sont exécutés de façon asynchrone par les MXU [13]. Toute opération qui ne se mappe pas sur des blocs denses réguliers (comme des permutations fines de données ou de l'arithmétique entière séquentielle) sous-utilise massivement la puce [13][15].

### 3.2 Le verrou de la précision 64 bits dans JAX et XLA

Le principal obstacle technique d'un portage naïf tient au support des types 64 bits. Par défaut, JAX applique la simple précision (32 bits : troncature de `float64` vers `float32`, et `int32` par défaut pour les tableaux d'entiers) [12]. Même lorsque l'utilisateur active explicitement le mode 64 bits (`jax_enable_x64=True`), la documentation officielle JAX avertit que **sur TPU, XLA émule le `float64` au moyen de paires de `float32`**, ce qui introduit une sémantique d'arrondi et de débordement différente des CPU et GPU, et que XLA ne prend pas en charge les convolutions 64 bits sur tous les backends [12].

Pour l'arithmétique exacte de grands entiers, cette contrainte a deux effets immédiats :

1. Une FFT complexe standard en `float32` (mantisse de 24 bits) ne dispose pas d'une marge d'arrondi suffisante pour assurer l'exactitude d'une convolution d'entiers longs sans découper les opérandes en blocs minuscules qui font exploser la taille de la transformée.
2. Passer en `float64` émulé sur TPU sacrifie le débit des MXU (optimisées pour `bf16` et `int8`) [9][10] et expose le calcul exact à des arrondis non standard qu'il faudrait prouver ou borner rigoureusement [12].

De même, les travaux de Tong et al. (HPCA 2026) confirment que l'arithmétique entière modulaire 32 bits portée naïvement d'un GPU vers un TPU s'exécute sur l'unité vectorielle (VPU) à débit bien moindre, en laissant inactive la MXU 8 bits [15].

## 4. Algorithmique : calculer des nombres de Fibonacci massifs sur TPU

### 4.1 Nature séquentielle du Fast Doubling et empreinte mémoire de *F*(*n*)

Les algorithmes modernes de calcul d'un terme isolé *F*(*n*) — tant la méthode de Takahashi à deux carrés dans `FibGo` [1] que `mpz_fib_ui` dans GMP 6.3.0 [17] — reposent sur le dédoublement rapide binaire parcourant les bits de *n* du plus significatif au moins significatif. Pour *n* = 10⁹ ou 10¹⁰, cette boucle ne comporte que 30 à 34 itérations strictement séquentielles : l'itération *k* + 1 dépend entièrement du résultat de l'itération *k* [1][17].

Le parallélisme massif d'un accélérateur ne peut donc pas être exploité sur les itérations de la boucle externe pour un *F*(*n*) unique : il doit être concentré **à l'intérieur des 3 à 5 dernières multiplications/élévations au carré géantes**, qui représentent l'essentiel du temps total [1][17]. En se basant sur les tailles mesurées par `FibGo` (6 942 418 bits pour *n* = 10⁷ et 69 424 191 bits pour *n* = 10⁸, soit ~0,69424 bit par unité de *n*) [1] et en extrapolant linéairement :

- *F*(10⁸) occupe ~8,3 MiB en binaire (20 898 765 octets en sortie décimale mesurée) [1] ;
- *F*(10⁹) occupe ~83 MiB en binaire (extrapolation, ~209 millions de chiffres décimaux) ;
- *F*(10¹⁰) occupe ~828 MiB en binaire (extrapolation, ~2,09 milliards de chiffres décimaux).

Sur le plan strictement capacitaire, la HBM d'un `TPU v5e-1` (16 GiB physiques) [9] ou d'un `TPU v6e-1` (32 Go physiques) [10] peut contenir les opérandes et les tampons de transformée jusqu'à *n* ≈ 10⁹ (voire l'ordre de 10¹⁰ sur `v6e-1` selon le facteur d'expansion mémoire de la transformée). Le verrou n'est donc pas la capacité mémoire à *n* = 10⁹, mais l'algorithmique de multiplication exacte sur MXU.

### 4.2 Reformuler la multiplication pour la MXU : de la DFT matricielle aux NTT/RNS (CROSS et MORPH)

La littérature scientifique entre 2020 et 2026 montre qu'il existe une voie crédible — bien que non triviale — pour exploiter réellement la puissance des TPU sur des transformées de grande taille :

1. **Transformée de Fourier formulée en produits matriciels denses (Lu et al., 2020)** : des chercheurs de Google Research ont démontré que la DFT/FFT à grande échelle sur TPU atteint une forte efficacité parallèle lorsqu'elle est formulée en multiplications matricielles denses (KDFT par matrice de Vandermonde ou FFT Cooley-Tukey matricielle avec ajustement de phase) afin d'alimenter les MXU, réalisant une DFT complexe 3D 8192³ en 8,3 s sur un Pod TPU complet [14].
2. **NTT haute précision sur MXU `int8` par décomposition de base — CROSS (Tong et al., HPCA 2026)** : conçu pour le chiffrement homomorphe (CKKS) en JAX sur TPU v6e, CROSS résout le décalage matériel par deux transformations : *Basis-Aligned Transformation* (BAT), qui convertit l'arithmétique modulaire haute précision en GEMM denses `int8` exécutées sur la MXU, et *Memory-Aligned Transformation* (MAT), qui intègre les permutations de données dans les noyaux de calcul pour éviter les réordonnancements coûteux dans le sous-système mémoire à gros grain du TPU [15]. Sur TPU v6e, CROSS dépasse en débit par watt sur les opérateurs NTT et HE des bibliothèques GPU de référence (WarpDrive, FIDESlib, FAB, HEAP, Cheddar) [15].
3. **Réduction paresseuse RNS sans chaînes de retenue — MORPH (Tong et al., DAC 2026)** : étendant CROSS aux preuves à divulgation nulle de connaissance (ZKP), MORPH propose un modèle de complexité matériel (« Big-T ») capturant les coûts de changement de layout ignorés par Big-O, une réduction paresseuse en système de résidus étendu (RNS) centrée sur la MXU qui élimine les chaînes de retenue durant les produits, et des NTT optimisées en 3/5 étapes évitant les shuffles internes [16]. Sur TPU v6e-8, MORPH atteint jusqu'à 10× le débit NTT de GZKP [16].

**Le chaînon spécifique au calcul de *F*(*n*)** : CROSS et MORPH accélèrent des multiplications polynomiales modulaires en représentation RNS [15][16]. Pour calculer un entier exact non modulaire comme *F*(*n*), il faut ajouter deux étapes au-dessus d'une NTT/RNS sur MXU — exactement comme le fait le module `fft_small` de FLINT sur CPU [18] : (a) une reconstruction par théorème des restes chinois (CRT) à partir de plusieurs nombres premiers, et (b) une **propagation globale des retenues** (*carry propagation*) entre les mots de l'entier résultant, opération fondamentalement séquentielle (ou à préfixe parallèle) mal adaptée aux MXU et devant s'exécuter sur la VPU ou le CPU hôte. C'est ce coût de propagation et de changement de représentation qui détermine si une approche de type CROSS/MORPH bat réellement un CPU ou un GPU pour un seul entier géant.

### 4.3 Comparaison des plateformes de calcul pour grands entiers

Le tableau 1 synthétise les compromis entre le moteur actuel de `agbruneau/Fibonacci`, les bibliothèques CPU de référence, les approches GPU et les deux manières (naïve vs MXU-centric) d'exploiter un TPU Colab.

| Plateforme / approche | Algorithme de multiplication | Support matériel de la précision | Accès depuis `agbruneau/Fibonacci` | Adéquation pour *F*(*n*) massif (*n* ≥ 10⁹) | Limite dominante |
|---|---|---|---|---|---|
| **FibCalc CPU (Go pur + `bigfft`)** [1] | Schönhage-Strassen récursif sur anneaux de Fermat | Natif `uint64` (CPU x86-64/ARM64) | Natif (`FibGo/`, interface `CoreCalculator`) | Bonne jusqu'à ~10⁸–10⁹ (~0,83 s à 10⁸ sur 2 vCPUs) | Bande passante mémoire CPU et conversion base 10 |
| **CPU natif GMP / FLINT (`fft_small`)** [1][17][18] | GMP `mpn_mul` / FLINT NTT modulo ≤ 8 premiers 50 bits en `double` FMA + CRT | Natif `uint64` + AVX2/NEON `fp64` FMA | Existant pour GMP (`-tags gmp`) ; cgo envisageable pour FLINT | Très élevée (référence pragmatique en débit pur) | Dépendance C native (`libgmp`/`libflint`), plafonne au CPU local |
| **GPU CUDA/OpenCL (`CGBN` vs `PRPLL`)** [19][20] | `CGBN` : groupes coopératifs ≤ 32 Kbits ; `PRPLL` : FFT / DWT grands entiers (Crandall-Fagin, Percival) | `CGBN` : entiers non signés fixes (32 bits à 32 Kbits, pas de 32 bits) en CUDA ; `PRPLL` : OpenCL GPU | Via Colab CLI (`--gpu A100\|H100`) ou machine locale | `CGBN` : inadapté (> 32 Kbits). `PRPLL`/DWT : éprouvé pour très grands entiers | `CGBN` borné à 32 Kbits ; développement GPU dédié et transferts hôte-GPU |
| **Colab TPU (`v5e-1`/`v6e-1`) naïf en JAX** [6][9][10][12] | `jax.numpy.fft` en `float32` ou `float64` émulé | `float64` émulé par paires de `float32` sur VPU | Rapide à prototyper via `colab-mcp` ou `google-colab-cli` | Faible : MXU sous-utilisée et risques d'arrondi `float64` émulé | Émulation logicielle `fp64`, décalage arithmétique |
| **Colab TPU (`v6e-1`) MXU-centric (type CROSS / MORPH)** [6][10][15][16] | NTT 3/5 étapes + RNS en GEMM `int8` sur MXU + CRT/retenues | Exploite les 1 836 TOPs `int8` et 1 638 GB/s HBM de `v6e-1` | Script JAX/Pallas piloté par `google-colab-cli` (WSL sous Windows) | Prometteuse en recherche/laboratoire pour *n* ≥ 10⁹ | Complexité d'ingénierie élevée (BAT/MAT, CRT, retenues) et puce unique sur Colab |

*Tableau 1 : Comparaison des architectures de calcul pour la multiplication de grands entiers appliquée à F(n) massif, compilée à partir des références [1][6][9][10][12][15][16][17][18][19][20].*

## 5. Scénarios d'évolution pour `agbruneau/Fibonacci`

### 5.1 Rôle réel de `colab-mcp` par rapport à `google-colab-cli`

Une distinction claire s'impose entre l'outil de **recherche assistée** et l'outil d'**intégration logicielle** :

- **`colab-mcp`** excelle comme banc d'expérimentation interactif piloté depuis un assistant IA : concevoir un notebook d'exploration JAX/TPU, prototyper une NTT matricielle, tracer des courbes de profilage et garder un cahier de laboratoire `.ipynb` reproductible [3][4]. Sa dépendance à un onglet navigateur et à un pont WebSocket mono-client le rend en revanche inadapté comme moteur appelé par `fibcalc` [4].
- **`google-colab-cli`** constitue le véritable point d'ancrage automatisable pour un dépôt comme `Fibonacci` : invocation scriptable depuis un `Makefile` ou un sous-processus Go (sous Linux/macOS ou via WSL sous Windows), sélection explicite de `--tpu v5e1` ou `--tpu v6e1`, exécution éphémère (`colab run`) et récupération d'artefacts (`colab download`) [5][6].

### 5.2 Trois pistes d'architecture concrètes

En cohérence avec la philosophie de « laboratoire d'expérimentation » de `agbruneau/Fibonacci` [1], trois pistes graduées se dégagent :

1. **Piste A — Laboratoire exploratoire découplé (`FibTPU/` ou notebooks hors cœur Go, recommandée en premier)** : ajouter un troisième banc d'essai autonome (à côté de `FibGo/` et `FibPolyglotte/`) écrit en Python/JAX, piloté pendant la phase de recherche avec `colab-mcp` et automatisé en banc d'essai reproductible avec `google-colab-cli` (`colab run --tpu v6e1`) [1][4][6]. Cette isolation préserve les garanties strictes de `FibGo/` (zéro dépendance réseau, couverture > 90 %, 47 arêtes d'import vérifiées par `internal/arch_test.go`) [1] tout en utilisant `FibGo` (ou `mpz_fib_ui`) comme oracle exact pour valider les résultats du TPU.
2. **Piste B — Calculateur distant derrière `CoreCalculator` (spécialisé très grands *n*)** : implémenter un calculateur optionnel (derrière un build tag dédié, sur le modèle de `-tags gmp`) qui délègue `CalculateCore` à un travailleur Colab via `google-colab-cli` lorsque *n* dépasse un seuil élevé (p. ex. *n* ≥ 10⁹), et transfère le résultat en format binaire brut (jamais en texte décimal sur le réseau) afin d'éviter la surcharge de formatage mesurée dans `mem-baseline-2026-12.txt` [1][6]. La latence de provisionnement d'une VM Colab (plusieurs secondes) [6] rend cette piste non compétitive en dessous de *n* ≈ 10⁸–10⁹.
3. **Piste C — Réorientation pragmatique vers le débit pur (hors TPU)** : si l'objectif prioritaire n'est pas l'exploration architecturale des TPU mais le record de vitesse personnel pour *F*(10⁹)+, deux voies présentent un rapport effort/gain plus direct : intégrer FLINT (`fft_small`, NTT AVX2/NEON) en cgo sur CPU [18], ou cibler un **GPU Colab (`A100`/`H100`)** via `google-colab-cli` avec une multiplication FFT/DWT sur GPU (dans la lignée de `PRPLL`) [6][19], les GPU disposant d'un écosystème éprouvé pour l'arithmétique entière 32 bits et la FFT haute précision sans subir l'émulation `float64` par paires de `float32` propre au TPU [12][15][19][20].

## 6. Limites, risques et incertitudes ouvertes

Plusieurs contraintes et zones d'incertitude doivent être posées explicitement avant d'engager des développements :

- **Absence de mesure directe sur `v5e-1`/`v6e-1` pour un entier unique** : CROSS et MORPH rapportent des gains majeurs sur des lots de polynômes modulaires RNS (HE/ZKP) et sur TPU v6e / v6e-8 [15][16], pas sur un calcul séquentiel de *F*(*n*) avec reconstruction CRT et propagation complète de retenues sur une seule puce Colab. Le seuil exact de *n* où un `TPU v6e-1` dépasserait `FibGo` ou FLINT reste à mesurer expérimentalement.
- **Fluctuation des limites d'usage Colab** : la FAQ officielle Colab précise que les ressources ne sont ni garanties ni illimitées et que les limites d'usage fluctuent parfois [8]. Un relevé local via `colab usage` [6] sera nécessaire pour mesurer le coût réel en Compute Units d'une session `v6e-1`.
- **Contrainte Windows pour `google-colab-cli`** : le CLI officiel ne supportant que Linux et macOS [6], un poste de travail Windows nécessite WSL (déjà compatible avec le flux `-tags gmp` documenté dans `FibGo`) [1].
- **Goulot aval de la conversion décimale et des E/S** : comme le démontre déjà `mem-baseline-2026-12.txt` à *n* = 10⁸ (0,882 s de calcul binaire contre 16,54–18,88 s en sortie décimale) [1], accélérer les multiplications binaires sur TPU ne résout pas la conversion en base 10. Pour des indices massifs, la validation devra s'appuyer sur des empreintes cryptographiques (SHA-256 des mots binaires), des vérifications modulaires (`--last-digits`) ou l'extraction des premiers/derniers chiffres en *O*(1) (`FormatScientific128`) [1].
- **Coût d'ingénierie de la pile JAX/Pallas** : le backend TPU de Pallas reste qualifié d'expérimental par JAX [13], et reproduire la mécanique BAT/MAT ou RNS paresseuse de CROSS/MORPH représente un chantier de recherche conséquent [15][16].

## 7. Synthèse et recommandations

L'évolution de `agbruneau/Fibonacci` vers les TPU via l'écosystème Google Colab est **techniquement réalisable et scientifiquement pertinente dans l'esprit de laboratoire du projet**, à condition d'éviter deux écueils : utiliser `colab-mcp` comme backend de production (alors que `google-colab-cli` répond au besoin d'automatisation sans tête) et croire qu'une simple FFT JAX sur TPU surpassera `FibGo` (ce que contredisent l'émulation `float64` et l'architecture MXU).

Séquence d'action recommandée :

1. **Valider l'accès matériel et le budget Compute Units** : installer `google-colab-cli` dans WSL (Linux), vérifier le solde via `colab usage` et tester l'allocation d'un runtime `colab new --tpu v6e1` (ou `v5e1` à défaut) [6][8].
2. **Prototyper un banc d'essai isolé (`FibTPU/`) avec `colab-mcp` / `google-colab-cli`** : ne pas modifier le cœur de `FibGo/` dans un premier temps ; valider un noyau de multiplication NTT/RNS en JAX inspiré de CROSS/MORPH (`EfficientPPML/CROSS` et `EfficientPPML/MORPH`, sous licence MIT) complété d'une passe CRT + propagation de retenues, en utilisant `FibGo` comme oracle de vérification exacte [1][15][16].
3. **Benchmarker contre deux étalons sérieux** : mesurer le temps de bout en bout (compilation JIT exclue puis incluse, transferts exclus puis inclus) face à `FibGo` (`FFTBased` / `-tags gmp`) [1] et, sur le même quota Colab, face à un GPU `A100`/`H100` [6], afin de déterminer objectivement si le TPU `v6e-1` offre un avantage mesurable pour *n* ∈ [10⁸, 10¹⁰].
4. **Ne raccorder à `FibGo` (`CoreCalculator`) qu'en cas de gain avéré** : si la courbe d'échelle confirme un croisement net, encapsuler l'appel distant derrière un build tag optionnel avec échange binaire brut et contrôle d'intégrité, sans introduire de régression dans la suite locale de `FibGo` [1].

## Références

- **[1]** André-Guy Bruneau, *Fibonacci (FibGo / FibCalc v5.1.0 et FibPolyglotte)*, dépôt GitHub (incluant `README.md`, `FibGo/README.md`, `FibGo/docs/PERFORMANCE.md`, `FibGo/docs/algorithms/BIGFFT.md`, `FibGo/docs/algorithms/GMP.md`, `FibGo/docs/architecture/patterns/interface-hierarchy.md`, `FibGo/docs/audits/bench-scale-2026-12.txt`, `FibGo/docs/audits/bench-gmp-2026-12.txt` et `FibPolyglotte/README.md`), consulté le 5 décembre 2026 — https://github.com/agbruneau/Fibonacci
- **[2]** Mark Kashef, *This Is the BEST Feature in Your Gemini Plan*, YouTube, 4 décembre 2026 — https://www.youtube.com/watch?v=nOk4XbwZvwE&t=439s
- **[3]** Jeffrey Mew, *Announcing the Colab MCP Server: Connect Any AI Agent to Google Colab*, Google Developers Blog, 17 mars 2026 — https://developers.googleblog.com/announcing-the-colab-mcp-server-connect-any-ai-agent-to-google-colab/
- **[4]** Google Colab, *colab-mcp* (dépôt GitHub, `README.md`, `src/colab_mcp/__init__.py`, `src/colab_mcp/session.py`, `src/colab_mcp/websocket_server.py`), consulté le 5 décembre 2026 — https://github.com/googlecolab/colab-mcp
- **[5]** Spencer Shumway, Tyler Pirtle, Seth Troisi, *Introducing the Google Colab CLI*, Google Developers Blog, 5 juin 2026 — https://developers.googleblog.com/introducing-the-google-colab-cli/
- **[6]** Google Colab, *google-colab-cli* (dépôt GitHub, `README.md`), consulté le 5 décembre 2026 — https://github.com/googlecolab/google-colab-cli
- **[7]** Spencer Shumway, Niv Govindaraju, Mae LaPresta, *Colab is now part of your Google AI plan*, Google Developers Blog, 22 septembre 2026 — https://developers.googleblog.com/en/colab-is-now-part-of-your-google-ai-plan/
- **[8]** Google Research, *Colaboratory Frequently Asked Questions*, consulté le 5 décembre 2026 — https://research.google.com/colaboratory/faq.html
- **[9]** Google Cloud, *Cloud TPU v5e — System architecture and configurations*, consulté le 5 décembre 2026 — https://docs.cloud.google.com/tpu/docs/v5e
- **[10]** Google Cloud, *Cloud TPU v6e (Trillium) — System architecture and configurations*, consulté le 5 décembre 2026 — https://docs.cloud.google.com/tpu/docs/v6e
- **[11]** Google Cloud, *Cloud TPU Pricing*, consulté le 5 décembre 2026 — https://cloud.google.com/tpu/pricing
- **[12]** JAX Documentation, *Common Gotchas in JAX — Double (64bit) precision*, consulté le 5 décembre 2026 — https://docs.jax.dev/en/latest/notebooks/Common_Gotchas_in_JAX.html
- **[13]** JAX Documentation, *Writing TPU kernels with Pallas*, consulté le 5 décembre 2026 — https://docs.jax.dev/en/latest/pallas/tpu/details.html
- **[14]** Tianjian Lu, Yi-Fan Chen, Blake Hechtman, Tao Wang, John Anderson (Google Research), *Large-Scale Discrete Fourier Transform on TPUs*, arXiv:2002.03260v3, 2020 — https://arxiv.org/abs/2002.03260
- **[15]** Jianming Tong, Tianhao Huang, Jingtian Dang, Leo de Castro, Anirudh Itagi, Anupam Golder, Asra Ali, Jeremy Kun, Jevin Jiang, Arvind, G. Edward Suh, Tushar Krishna, *Leveraging ASIC AI Chips for Homomorphic Encryption (CROSS)*, IEEE HPCA 2026, arXiv:2501.07047v4 (code : https://github.com/EfficientPPML/CROSS) — https://arxiv.org/abs/2501.07047
- **[16]** Jianming Tong, Jingtian Dang, Simon Langowski, Tianhao Huang, Asra Ali, Jeremy Kun, Jevin Jiang, Srinivas Devadas, Tushar Krishna, *Enabling AI ASICs for Zero Knowledge Proof (MORPH)*, DAC 2026, arXiv:2604.17808v1 (code : https://github.com/EfficientPPML/MORPH) — https://arxiv.org/abs/2604.17808
- **[17]** GNU Multiple Precision Arithmetic Library (GMP 6.3.0), *15.7.4 Fibonacci Numbers Algorithm*, consulté le 5 décembre 2026 — https://gmplib.org/manual/Fibonacci-Numbers-Algorithm.html
- **[18]** FLINT (Fast Library for Number Theory), *Module `fft_small`*, consulté le 5 décembre 2026 — https://flintlib.org/doc/fft_small/index.html
- **[19]** Mihai Preda, *PRPLL / gpuowl* (dépôt GitHub, `README.md`), consulté le 5 décembre 2026 — https://github.com/preda/gpuowl
- **[20]** NVIDIA, *CGBN — Cooperative Groups Big Numbers (XMP 2.0 Beta)* (dépôt GitHub, `README.md`), consulté le 5 décembre 2026 — https://github.com/NVlabs/CGBN

## Annexe — Journal d'ancrage

La passe d'ancrage (phase 4 du pipeline Wyvern) a décomposé chaque section en affirmations atomiques vérifiées contre les 20 sources primaires retenues. Les 10 affirmations jugées `imprécis` ou `non supporté` ont été corrigées dans le corps du rapport selon le journal ci-dessous.

| # | Claim initial | Verdict | Action |
|:--|:-----------------------|:---------|:-------------------------------------------------|
| 1 | *F*(10⁸) décrit comme « 20 898 765 chiffres décimaux » (§ 1.2) | `imprécis` | Reformulé en « 20 898 765 octets en sortie décimale », la mesure source (`mem-baseline-2026-12.txt`) incluant le saut de ligne final (20 898 764 chiffres) [1]. |
| 2 | Pic RSS de la sortie décimale de *F*(10⁸) résumé à « 1,53 GiB » (§ 1.2) | `imprécis` | Remplacé par les mesures exactes « 1 525,2 à 1 530,2 MiB » (soit ~1,49 GiB en binaire, et non 1,53 GiB) [1]. |
| 3 | Temps `GMPCalculator` à *n* = 10⁷ arrondi à « ~53,4 ms » (§ 1.2) | `imprécis` | Précisé en « 53,43 ms (médiane sur 8 échantillons) » calculé directement sur `bench-gmp-2026-12.txt` [1]. |
| 4 | Tarif Cloud TPU v5e à la demande présenté comme uniformément « 1,20 $ US » aux États-Unis (§ 2.3) | `imprécis` | Précisé « à partir de 1,20 $ US dans les principales régions américaines (1,416 $ US à Dallas) » selon la grille officielle [11]. |
| 5 | Affirmation que JAX « tronque les types en 32 bits (`float32` et `int32`) » (§ 3.2) | `imprécis` | Reformulé pour distinguer la troncature explicite de `float64` vers `float32` du dtype par défaut `int32` observé dans `Common_Gotchas_in_JAX`, et précisé la limite XLA sur les « convolutions 64 bits » [12]. |
| 6 | Empreintes binaires de *F*(10⁸), *F*(10⁹) et *F*(10¹⁰) exprimées en Mo sans distinguer mesure et extrapolation (§ 4.1) | `imprécis` | Harmonisé en unités binaires (`~8,3 MiB`, `~83 MiB`, `~828 MiB`) et qualifié explicitement 10⁹ et 10¹⁰ d'extrapolations linéaires à partir des mesures `FibGo` [1]. |
| 7 | Attribution à `PRPLL` [19] d'un support « `fp64` / NTT entiers » et « CUDA » (Tableau 1 et § 5.2) | `non supporté` | Re-consultation du `README.md` de `preda/gpuowl` : le dépôt décrit un programme OpenCL GPU basé sur la FFT/DWT (Crandall-Fagin, Percival) sans mentionner CUDA ni NTT entiers ; texte et tableau ramenés aux seuls faits vérifiés [19]. |
| 8 | Résumé de `CGBN` réduit au type « `uint32` » (Tableau 1) | `imprécis` | Remplacé par la formulation exacte du dépôt : « entiers non signés fixes (32 bits à 32 Kbits, pas de 32 bits) en CUDA » [20]. |
| 9 | Affirmation sur les « unités entières 32/64 bits et `fp64` » des GPU dans la Piste C (§ 5.2) | `imprécis` | Reformulé dans le périmètre exact des sources [12][15][19][20] (écosystème GPU éprouvé pour l'arithmétique entière 32 bits et la FFT haute précision, sans émulation `float64` par paires de `float32`). |
| 10 | Attribution à la FAQ Colab [8] d'un « taux de consommation fluctuant selon la demande et le forfait » (§ 6) | `imprécis` | Rapproché du libellé vérifié de `faq.html` : ressources non garanties ni illimitées et limites d'usage fluctuant parfois [8]. |
