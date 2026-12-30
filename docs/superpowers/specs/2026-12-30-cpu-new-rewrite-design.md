# Design — Réécriture intégrale de `CPU/` en `CPU_new/` (Approche A)

- **Date** : 2026-12-30
- **Régime** : Production
- **Emplacement de développement** : `c:\Github\Prospection\CPU_new\` (côte à côte avec `CPU/` pour benchmarks ABBA et parité cryptographique avant bascule finale)
- **Référence d'audit** : analyse exhaustive de `CPU/` au commit `6cab795` (`go1.27.5 windows/amd64`, Intel Core Ultra 9 275HX 24T)

---

## 1. Intention et pourquoi

`CPU/` (`FibCalc`) atteint des performances élevées jusqu'à `F(100B)`, mais sa structure porte 12 campagnes d'audit et 18 ADR sédimentés :

- **24 packages** et **18 interfaces** (Decorator `FibCalculator`, `CoreCalculator`, `DoublingFramework`, `DoublingStepExecutor`, `CalculatorRegistry`, `ProgressSubject`/`ChannelObserver`, etc.) pour 2 vrais algorithmes (`fast`, `matrix`).
- **9 fonctions `init()`** et une douzaine d'états globaux mutables (`globalTransformCache`, 2 sémaphores de concurrence séparés, 4 atomiques de seuils, 6 familles de pools globaux, thème ANSI global).
- **Double coût du type `*big.Int` / `[]big.Word`** : sous contrainte `0 unsafe`, les noyaux ASM 64 bits (`garnerStage1X2`, `garnerCarryPass1ChunkWithCarry`) et `fibc` doivent recopier les mots via des tuiles stack `[512]uint64` (`ntt_words_64.go`) et maintenir des fichiers dupliqués `32`/`64` bits.
- **Périmètre alourdi** par des couches périphériques (`tui` Bubble Tea + `gopsutil`, wrapper CGO `gmp`, pseudo-algo `fft`, profils JSON de calibration sur disque, complétion shell) et une suite `invariants_test.go` cassée hors monorepo (`../../scripts/verify_invariants.go`).

L'objectif est de **réécrire `CPU/` de zéro en Go** dans `CPU_new/` pour obtenir une base de code radicalement plus simple, sans état global métier, nativement en `[]uint64` de bout en bout, au moins aussi rapide que `CPU/` et plus efficace en allocations et trafic mémoire — tout en conservant une parité wire bit-à-bit avec `"FIBC"` v1, `"LUCC"` v1 et `TitanCert v1.2`.

---

## 2. Objectifs, non-objectifs et anti-objectifs

### Objectifs
1. **Unifier la représentation interne sur `[]uint64` (limbs 64 bits LE)** de `arith` jusqu'à `fib`, `fibc` et `cert` — zéro `*big.Int` sur le chemin chaud, zéro copie de tuile `big.Word ↔ [512]uint64` dans Garner, zéro duplication `32`/`64` bits dans `fibc` et `ntt`.
2. **Supprimer tout état global métier** : `0 func init()` métier, `0` singleton global de cache/pool/sémaphore/seuil/thème. Toute ressource d'exécution appartient à une instance `arith.Engine` ou au contexte CLI. *(Exception unique et explicitement justifiée : `gcController` doit synchroniser par refcount l'accès aux API process-wide `debug.SetGCPercent` / `debug.SetMemoryLimit`.)*
3. **Rester en 7 packages stricts** vérifiés par un test d'architecture exhaustif (`arch_test.go`).
4. **Éliminer les dépendances tierces lourdes** : seules dépendances directes en production = `golang.org/x/sync` et `golang.org/x/sys` (plus `pgregory.net/rapid` uniquement en test).
5. **Conserver 100 % des percées algorithmiques et de la compatibilité wire** : Fast Doubling de Takahashi (2 carrés + préfixe `uint64` + 1 produit final), Matrix symétrique (3 produits / 2 carrés + Strassen-Winograd), Karatsuba → FFT Fermat récursive Schönhage-Strassen → NTT 4-step 3×64 bits `5-smooth` (Direct + Compact) avec 29 noyaux ASM `amd64` (BMI2/ADX) et `arm64`, séquences `fib`/`lucas`/`pair`, `-list`/`-range` en streaming $O(B)$, `"FIBC"` v1, `"LUCC"` v1, Merkle RFC 6962, notation scientifique $O(1)$ et `TitanCert v1/v1.1/v1.2` + Ed25519.
6. **Atteindre ou battre la baseline `CPU/`** mesurée sur cette station (`FastDoubling` `100K/1M/10M`, `MatrixExp` `100K/1M/10M`, `NTT` `32K_words`), en réduisant nettement les allocations sur NTT (`< 100 allocs/op` sur `32K_words` contre `418–1 096`) grâce au cache de plans NTT et à la suppression des conversions `big.Word`.

### Non-objectifs (explicitement retirés — Choix 1)
- Pas de TUI Bubble Tea (`-tui`, `-tui-theme`) ni de `gopsutil`.
- Pas de backend CGO `gmp` (`-tags gmp`).
- Pas de pseudo-algorithme `-algo fft` (doublon de `fast` avec seuil forcé ; un utilisateur peut toujours passer `-fft-threshold 1` pour forcer la FFT).
- Pas de mode calibration persisté sur disque (`-calibrate`, `-auto-calibrate`, `-calibration-profile`, `-profile-max-age`).
- Pas de générateur de complétion shell (`-completion`).
- Pas de conversion base 10 complète (`String()` décimal) sur les grands résultats Fibonacci/Lucas (convergence 100 % binaire `"FIBC"`/`"LUCC"` + notation scientifique $O(1)$ conservée).

### Anti-objectifs (conditions d'échec même si les tests passent)
- Toute divergence de `SHA-256` sur `"FIBC"` v1, `"LUCC"` v1, `BoundarySHA256`, Merkle RFC 6962 ou `CertSHA256` par rapport à `CPU/` (rupture de compatibilité `GPU/fibtitan`).
- Réintroduction d'un `unsafe`, d'un `//go:linkname`, d'un `//nolint`, d'une instruction AVX-512 `zmm` dans les symboles du module, ou d'une régression de performance `> 2 %` sur `FastDoubling/{100K,1M,10M}`.
- Copier-coller des fichiers de `CPU/` en renommant simplement les packages au lieu de réécrire une conception propre et unifiée sur `[]uint64`.

---

## 3. Approches considérées et choix retenu

| Approche | Résumé | Compromis | Verdict |
|---|---|---|---|
| **A — Moteur natif `[]uint64` + `Engine` sans global (7 packages)** | Représentation unique `Nat = []uint64` de bout en bout (schoolbook/Karatsuba → Fermat FFT → NTT 3×64b + 29 noyaux ASM `amd64`/`arm64`), `arith.Engine` propriétaire des plans/pools/workers. | Demande de réécrire Karatsuba et Fermat FFT sur `[]uint64` et d'adapter les 9 noyaux `arith_*.s` ; effort maximal mais supprime toute friction `big.Word ↔ uint64` et les fichiers 32/64 bits. | **Choisie** (utilisateur) |
| **B — Réécriture propre sur `*big.Int` / `[]big.Word` + `Engine`** | Garde `math/big` sous `220K` bits et `[]big.Word` en Fermat FFT ; épure uniquement l'architecture globale. | Risque moindre sous `220K` bits, mais conserve le coût structurel des tuiles `[512]uint64` dans Garner NTT et `fibc` ainsi que la dualité 32/64 bits. | Écartée |
| **C — Moteur `[]uint64` 100 % pur Go (sans `.s`)** | Identique à A sans les 4 fichiers assembleur Plan 9. | Maintenabilité maximale, mais abandonne `~2,3×` sur les noyaux NTT/Garner et `~30 %` sur NTT bout en bout. | Écartée |

**Emplacement retenu (décision utilisateur)** : développement complet dans `c:\Github\Prospection\CPU_new\` (module `github.com/agbruneau/Fib/CPU` dans `CPU_new/go.mod`, prêt à remplacer `CPU/` sans changer aucun import ni ldflag après validation comparative).

---

## 4. Architecture cible (7 packages de production + 2 dossiers tests, DAG exact)

*(Topologie totale dans `go list` : **7 packages de production** listés ci-dessous, plus **2 packages de test** transversaux : `internal` pour `arch_test.go` & `invariants_test.go`, et `test/e2e` pour les tests CLI bout en bout.)*

```mermaid
flowchart TD
    cmdFib["cmd/fibcalc"] --> cli["internal/cli"]
    cmdGold["cmd/generate-golden<br/>(oracle math/big seul)"]

    cli --> fib["internal/fib"]
    cli --> fibc["internal/fibc"]
    cli --> cert["internal/cert"]
    cli --> arith["internal/arith"]

    fib --> arith
    cert --> fibc
```

### Matrice exacte des imports internes permis (`internal/arch_test.go`)

| Package | Imports internes autorisés | Responsabilité |
|---|---|---|
| `cmd/fibcalc` | `internal/cli` | Point d'entrée `main()` (`os.Exit(cli.Main(...))`, variables `Version`/`Commit`/`BuildDate`) |
| `cmd/generate-golden` | *(aucun)* | Oracle indépendant en `math/big` itératif pour générer/vérifier `testdata/golden.json` |
| `internal/arith` | *(aucun — feuille noyau)* | `Nat` (`[]uint64`), `Engine`, schoolbook/Karatsuba, Fermat FFT récursive, NTT 3×64b 4-step + Garner 192b, 29 noyaux ASM `amd64`/`arm64` + pure Go, bump allocator & pools |
| `internal/fibc` | *(aucun — feuille codec)* | `"FIBC"` v1, `"LUCC"` v1, `BoundarySHA256`, Merkle RFC 6962, réduction Montgomery modulaire 64b, notation scientifique $O(1)$ (`sci61` 768b + exact) — tout sur `[]uint64` |
| `internal/cert` | `internal/fibc` | Oracle mathématique (`ExactBitlen`, `ExactBitlenLucas`, Sinclair-7, 42 `ForbiddenPrimes`, `FastDoublingMod`, Pell, Cassini, Binet 832b), `TitanCert v1/v1.1/v1.2`, Ed25519, construction/vérification/comparaison de certificats et flux |
| `internal/fib` | `internal/arith` | Calcul `F(n)`, `L(n)`, `pair`, `FastDoubling` (Takahashi), `Matrix` (symétrique + Strassen), streaming `Range`/`List`, estimation mémoire 2 régimes, `Arena` & `GCController` |
| `internal/cli` | `internal/arith`, `internal/fib`, `internal/fibc`, `internal/cert` | Flags + `FIBCALC_*`, validation `errors.Join`, orchestration multi-algo (`all`), rendu console/ANSI local, `-machine`, `-progress-stderr`, pprof, `slog`, écriture atomique `-o`, codes de sortie POSIX |

*(Note sur `internal/cert → internal/fibc` : décision de conception du bâtisseur — unifie l'oracle mathématique pur et l'assemblage/vérification de certificats qui vivait auparavant éclaté entre `internal/oracle` et `internal/cli/cert*.go` (~1 140 LOC dans `cli`), tout en gardant `internal/fibc` en feuille pure zéro-dépendance.)*

---

## 5. Conception détaillée par package

### 5.1 `internal/arith` — Noyau arithmétique `[]uint64` et `Engine`

#### Représentation `Nat`
- `type Nat []uint64` : entier naturel en little-endian, normalisé sans mot de poids fort nul (`len == 0` représente `0`).
- **Indépendant de `bits.UintSize`** : même sur `GOARCH=386`, chaque limb est un `uint64` exact (portabilité garantie par `math/bits.{Add64,Sub64,Mul64}` en pure Go, et zéro fichier `limbs_32/64` ou `ntt_words_32/64`).
- Opérations de base in-place (avec réutilisation du tampon `dst` lorsque `cap(dst)` suffit) : `Add`, `Sub`, `AddUint64`, `SubUint64`, `Lsh`, `Rsh`, `Cmp`, `BitLen`, `Trim`, `Clone`.

#### `Engine` et élimination des globaux
```go
type EngineConfig struct {
    Workers               int  // <= 0 => runtime.GOMAXPROCS(0)
    FFTThresholdBits      int  // <= 0 => 220_000 (parité CPU/ v5.1+); < 0 => désactivé
    FermatRecThreshold    int  // <= 0 => 704 limbs 64 bits
    NTTThresholdLimbs     int  // <= 0 => 192 << 20 (192M limbs = 1536 MiB)
    ForcePureGo           bool // désactive ASM sans atomic global (tests/bench ABBA)
}

type Engine struct {
    cfg      EngineConfig
    sem      chan struct{}      // sémaphore unique partagé Fermat + NTT + Karatsuba
    semInUse atomic.Int64
    nttOps   nttKernelTable     // 20 pointeurs/table de noyaux résolus UNE fois à NewEngine
    arithOps arithKernelTable   // 9 noyaux multi-mots résolus UNE fois à NewEngine
    pools    *scratchPools      // pools de []uint64, bump tiers (4K/64K/1M/16M) + largeWordPools (20M..512M)
    nttPlans *nttPlanCache      // cache borné LRU/map protégé par RWMutex par (n, r0, k, primeIdx)
}
```
- `NewEngine(cfg EngineConfig) *Engine` résout les capacités CPU (`golang.org/x/sys/cpu` sur `amd64` BMI2+ADX ; ARMv8 de base sur `arm64`) **une seule fois** à la construction. Aucun `func init()` dans `internal/arith`.
- Méthodes principales d'`Engine` :
  - `Mul(ctx, dst, x, y Nat, opts MulOpts) (Nat, error)`
  - `Sqr(ctx, dst, x Nat, opts MulOpts) (Nat, error)`
  - `MulFFT` / `SqrFFT` (bascule directe Fermat / NTT selon `NTTThresholdLimbs`, exposée pour Takahashi et Matrix partageant les transformées via `TransformPair` / `LocalTransformCache`)
  - `NewScratch(capLimbs int) *Bump` / `ReserveLargeCap(limbs int) func()` / `PurgeLargePools()` / `Close()`

#### Trois paliers de multiplication dans `Engine`
1. **Palier 1 — Schoolbook + Karatsuba natif `[]uint64`** (`min(bitLen(x), bitLen(y)) <= FFTThresholdBits`) :
   - Schoolbook (`<= 32` limbs) et Karatsuba récursif (`> 32` limbs) directement sur `[]uint64` avec tampon scratch pré-alloué (bump/slice unique, 0 alloc par appel récursif) et appels aux noyaux `addMulVVW`, `addVV`, `subVV` (`arith_amd64.s` / `arith_arm64.s` / `arith_purego.go`).
   - Optimisation **Squaring dédié (`sqrBase` / `sqrKaratsuba`)** : exploite la symétrie $x_i x_j = x_j x_i$ pour réduire de ~2× le nombre de multiplications élémentaires dans la base schoolbook (car Takahashi effectue 2 carrés par bit !).
   - *Choix d'ingénierie vérifié* : si le benchmark `100K` révèle un écart > 2 % face à `math/big` Karatsuba ASM (qui possède aussi `sqrAddVVW` / `mulAddVWW`), ajouter `sqrAddVVW` dans `arith_{amd64,arm64}.s` ou un niveau Toom-3 sur `[]uint64` avant de valider le jalon `arith`.
2. **Palier 2 — FFT récursive de Schönhage-Strassen sur anneaux de Fermat $\mathbb{Z}/(2^{n\cdot 64}+1)$** (`> FFTThresholdBits` et `len(x)+len(y) < NTTThresholdLimbs`) :
   - Même paramétrage éprouvé (`fftSizeThreshold` jusqu'à `k=15` à `900<<20` bits, récursion négacyclique bump-hosted au-dessus de `704` limbs avec `k'` non plafonné, `divByPow2` en place, `parallelSteal` dynamique pour P/E-cores, profondeur `max(3, ceil(log2(workers)))`).
   - Directement sur `type fermat []uint64` (`_W = 64` fixe).
   - **Suppression du `TransformCache` LRU global** : remplacé par un `LocalFFTCache` sans verrou passé explicitement lors d'une opération matricielle (`matrix`), et par `TransformPair` dans Takahashi.
   - Politique de panique propre : erreurs de précondition retournées comme `error` (sans `recover()` sur le chemin chaud), paniques de post-condition interne laissées remonter comme bugs.
3. **Palier 3 — NTT 4-step *Strip-Mined L2-Fused* 3 premiers 64 bits `5-smooth` + CRT Garner 192 bits** (`len(x)+len(y) >= NTTThresholdLimbs`) :
   - Mêmes 3 premiers ($P_1 = 2^{64}-2^{32}+1$ Goldilocks, $P_2 = 2^{64}-2^{40}+1$ Solinas, $P_3 = 2^{64}-241\cdot 2^{32}+1$ Montgomery), radices `5-smooth` $N = r_0 \cdot 2^k$ ($r_0 \in \{1, 3, 5\}$), géométrie 4-step `R × C` avec `nttTilePad = 8` anti-4K-aliasing, modes **Direct** et **Compact** (Karatsuba 1 niveau `N/2`).
   - **Gain direct de l'Approche A** : `r1` vit **directement dans le `[]uint64` de sortie `dst`** — `garnerStage1X2` et `garnerCarryPass1ChunkWithCarry` opèrent **directement sur `dst[start:end]` sans aucune copie de tuile `[512]uint64`** !
   - **Cache de plans NTT dans `Engine.nttPlans`** : évite de recalculer bit-rev et twiddles à chaque multiplication de même taille `(n, r0, k)` (borné en mémoire pour ne jamais retenir des dizaines de Mo inutiles).
   - Libération OS (`runtime.GC()` / `debug.FreeOSMemory()`) conservée au-delà de `64M` limbs (`512 MiB`) pour tenir `VmHWM` sous `41 GiB` (Direct) / `32 GiB` (Compact) à `F(100B)`.

#### Noyaux assembleur (`0 unsafe`, `0 go:linkname`, `0 zmm`)
- `arith_amd64.s` + `arith_arm64.s` : 9 noyaux multi-mots sur `[]uint64` (`addVV`, `subVV`, `addVW`, `subVW`, `shlVU`, `shrVU`, `addMulVVW`, `addSubVV`, `negVV` — plus `sqrDiag` si utile au palier 1).
- `ntt_amd64.s` (BMI2/ADX : `MULXQ`/`ADCXQ`/`ADOXQ`, zéro `zmm`) + `ntt_arm64.s` (ARMv8 standard) : les 20 noyaux NTT Radix-4, SmallStages L1, Pointwise Sqr/Mul et Garner 192 bits.
- Repli portable `-tags purego` et autres architectures (`386`, `riscv64`, etc.) via `arith_purego.go` et `ntt_ref.go`, avec test de parité systématique `Engine(ForcePureGo: true)` vs `Engine(ForcePureGo: false)` sur tous les noyaux + fuzzer `FuzzNTTMulSqr`.

---

### 5.2 `internal/fib` — Algorithmes Fibonacci/Lucas, streaming et mémoire

#### API simple sans sur-abstraction
Au lieu de 8 interfaces (`Calculator`, `CoreCalculator`, `PairCalculator`, `coreSequenceCalculator`, `DoublingStepExecutor`, `Multiplier`, `CalculatorRegistry`, `fftCacheSkipper`), `internal/fib` expose un seul type `Service` (ou fonctions méthodes sur `*Runner`) :

```go
type Algorithm string // "fast" | "matrix"
type Sequence string  // "fib" | "lucas" | "pair"

type Options struct {
    Algo              Algorithm
    Sequence          Sequence
    ParallelThreshold int    // bits (0 => auto 16_384, -1 => désactivé)
    FFTThreshold      int    // bits (0 => auto 220_000, -1 => désactivé)
    StrassenThreshold int    // bits (0 => auto 1_024)
    MemoryLimitBytes  uint64 // 0 => illimité; < 48 GiB active NTT Compact
    GCMode            GCMode // "auto" | "aggressive" | "disabled"
    Logger            *slog.Logger
}

type Result struct {
    Fib   arith.Nat
    Lucas arith.Nat
}

type ProgressFunc func(fraction float64)

func Calculate(ctx context.Context, eng *arith.Engine, n uint64, opts Options, onProgress ProgressFunc) (Result, error)
func StreamRange(ctx context.Context, eng *arith.Engine, start, end uint64, opts Options, emit func(n uint64, fib, lucas arith.Nat) error) error
func StreamIndices(ctx context.Context, eng *arith.Engine, indices []uint64, opts Options, emit func(n uint64, fib, lucas arith.Nat) error) error
```

#### Algorithmes conservés et épurés
1. **`fast` (Takahashi à 2 carrés)** :
   - Chemin rapide pur `uint64` pour $n \le 93$ (Fib) / $n \le 92$ (Lucas), et préfixe MSB `uint64` jusqu'à `k <= 46` avant d'entrer dans la boucle `Nat`.
   - Boucle unique qui gère nativement `fib`, `lucas` et `pair` (dérivation exacte de $L(n) = 2F(n+1) - F(n)$ ou ajustement final en place sans second calcul complet).
   - `takahashiCombine` parallèle en 2 passes, 1 seul produit final au bit `i == 0` avec allocation détachée zéro-copie, transition propre vers NTT (`releaseArenaBeforeGiantFinal` + `eng.PurgeLargePools()`).
   - Arène 5 slots dimensionnée à `~2,66 * wordsNeeded` (`ArenaSizingForN`), réutilisée par une cache locale sans global si plusieurs calculs s'enchaînent sur le même `Engine`.
2. **`matrix` (Exponentiation matricielle symétrique)** :
   - $Q^{n-1}$ avec produit symétrique 3 multiplications, carré $Q^{2^i}$ réduit à 2 carrés via $\det = \pm 1$, repli Strassen-Winograd au-dessus de `StrassenThreshold`, `LocalFFTCache` par opération (sans mutex global), produit final 2 multiplications, support `fib`/`lucas`/`pair` via la matrice finale $(F(n+1), F(n), F(n-1))$.
3. **Streaming `StreamRange` et `StreamIndices`** :
   - `StreamRange` : 1 seul appel `CalculatePair(start)` puis additions en place sur 2 tampons `Nat` pré-alloués à `wordsNeeded(end)+2` (`0 alloc/terme`, support `fib`, `lucas` et `pair` synchronisé).
   - `StreamIndices` : avance additive opportuniste lorsque `idx[k] - idx[k-1] <= 64`, sinon Fast Doubling.
4. **Budget mémoire & `GCController`** :
   - `EstimateMemory(n uint64)` : modèle monotone à 2 régimes identique au contrat ratifié (genou `NTTBudgetKneeBytes = 1536 << 20`, `AddressableHeapBytes = 1 << (32 + (bits.UintSize-32)/2)`), plus `CanCalculate(n, limit)` et `ParseMemoryLimit`.
   - `GCController` (`auto` dès `n >= 1_000_000`, `aggressive`, `disabled`) : `WithGC(fn)` panic-safe, refcount process-wide unique sous mutex, `runtime/metrics` sans STW (`ReadMemStats` banni).

---

### 5.3 `internal/fibc` — Codecs binaires `"FIBC"`/`"LUCC"` v1, Merkle et `sci` $O(1)$

Tout opère directement sur `[]uint64` (pas de `math/big` sauf le très rare repli Stage 2 de `FormatScientific` si un straddle décimal exact survient) :
- **`"FIBC"` v1 & `"LUCC"` v1** : en-tête canonique 24 octets LE, validation stricte (`bitlen == 0 <=> n == 0` pour FIBC ; `bitlen >= 1` pour LUCC ; `bitlen <= 2^61`), `StreamWriter` tamponné `256 KiB` déroulé `4×` via `binary.LittleEndian.PutUint64`, lecture streaming $O(1)$ RAM (`InspectStream` / `InspectMixedStream`) avec rejet des octets résiduels.
- **`BoundarySHA256` & `LucasBoundarySHA256`** : fenêtre de 8 limbs bas / 8 limbs hauts, domaines `"FIBTITAN-BOUNDARY-V1"` et `"FIBTITAN-LUCAS-BOUNDARY-V1"`.
- **Merkle RFC 6962** : `MerkleBuilder` en $O(1)$ mémoire de pile (`[64][32]byte`), domaines `"FIBTITAN-MERKLE-LEAF-V1"` / `"FIBTITAN-MERKLE-NODE-V1"`, preuves d'inclusion `BuildMerkleProof` / `VerifyMerkleProof`, chunks puissance de 2 dans `[1 MiB, 64 MiB]`.
- **`ReduceModPrimes(limbs []uint64, primes []uint64)`** : Horner Montgomery 64 bits entrelacé 2-way (zéro `DIVQ`), parallélisé au-delà de `65 536` limbs.
- **Notation scientifique $O(1)$** : Stage 1 en arithmétique d'intervalles 768 bits (`sci61`, zéro allocation, précision `1..34`, half-to-even) + Stage 2 exact en cas de chevauchement de frontière.

---

### 5.4 `internal/cert` — Oracle cryptographique et `TitanCert v1/v1.1/v1.2`

Fusionne `CPU/internal/oracle` et la logique métier de certification jadis enfouie dans `CPU/internal/cli/cert*.go` :
- **Oracle arithmétique pur** : `ExactBitlen`, `ExactBitlenLucas` (128 bits sans `float64`), `IsPrime64` (Sinclair-7), 42 `ForbiddenPrimes`, `DrawChallengePrimes` (`crypto/rand`, 16..32 primes dans $[2^{62}, 2^{63})$), `FastDoublingModUint64` / `FastDoublingLucasModUint64`, `CheckCassiniModM1`, `CheckPellMod`, Binet 832 bits.
- **Certificat `TitanCertificate`** : schéma JSON strictement identique champ par champ à `CPU/internal/oracle.TitanCertificate` (`titancert-v1`, `titancert-v1.1`, `titancert-v1.2`), domaines `"FIBTITAN-CERT-V1"`, `"FIBTITAN-CERT-V1.1"`, `"FIBTITAN-SIG-V1"`, limite JSON `4 KiB` / fichier `64 KiB`, `os.OpenRoot` pour la lecture sécurisée de clés Ed25519 (avec contrôle POSIX `0077`).
- **Pipeline complet** : `Build(...)` (streame en une passe vers `-o` optionnel + SHA-256 + Merkle + témoins $M_1, M_2$ + défis + sceau + signature Ed25519 ; champs `Engine: "fibcalc-" + normalizedAlgo`, `Regime: "CPU"`, `RAMPeakBytes` lu via `runtime/metrics` `/memory/classes/total:bytes` sans STW), `VerifyFile(...)` (`.fibc`/`.lucc` ou `.cert.json`, statuts `VERIFIED_END_TO_END` / `CERT_CONSISTENT_NOT_E2E_PROOF`), `Compare(...)`.

---

### 5.5 `internal/cli` — Interface ligne de commande, orchestration et diagnostic

Absorbe `app`, `config`, `orchestration`, `cli`, `format`, `metrics`, `ui`, `clock`, `apperrors` en un seul package cohérent organisé par fichier (`config.go`, `run.go`, `display.go`, `progress.go`, `errors.go`, `atomicfile.go`, `clock_*.go`) :
- **Flags & `FIBCALC_*`** : exactement la surface retenue au Choix 1 (cf. §4.2 de l'analyse), rejet strict des arguments positionnels et des octaux/préfixes sur `-n`, validation agrégée par `errors.Join`. Variables d'environnement conservées (priorité `CLI > env > défaut`, valeur malformée = erreur `ConfigError`) : `FIBCALC_{N,THRESHOLD,FFT_THRESHOLD,STRASSEN_THRESHOLD,PRECISION,TIMEOUT,ALGO,SEQUENCE,FORMAT,LIST,RANGE,OUTPUT,MEMORY_LIMIT,GC_CONTROL,LOG_LEVEL,VERBOSE,DETAILS,QUIET,MACHINE_OUTPUT,PROGRESS_STDERR,CALCULATE}` (`true`/`1`/`yes` et `false`/`0`/`no` pour les booléens).
- **Matrice sortie `stdout` / `-o`** : parité exacte avec `CPU/` — `-format bin` écrit la trame brute `"FIBC"`/`"LUCC"` v1 sur `stdout` (ou dans `-o`), `-format sci` écrit la notation scientifique brute (`sci` par ligne en mode liste/plage), `-format none` affiche le résumé console (et `-o` sans `-format` écrit la trame binaire canonique en mode liste/plage ou le texte/binaire selon `-format`).
- **Exécution `all`** : `errgroup.WithContext` sur `[fast, matrix]` avec comparaison exacte (`arith.Nat.Cmp`), sélection déterministe de la cause racine si un algorithme échoue avant l'annulation du frère.
- **Progression & style sans global** :
  - Style `palette` instancié par `run` (respecte `NO_COLOR`, `-q`, `-machine`), jamais de variable globale `ui`.
  - Progression console via un simple callback `fib.ProgressFunc` alimentant un canal léger (ou `StderrProgressReporter` pour `-progress-stderr` au format exact `[worker] phase=<p> step=<s>/<t> elapsed=<ms>ms` dès `N >= 1_000_000`).
- **Codes de sortie POSIX & erreurs machine** : préservés à l'identique (`0` succès, `1` générique/IO, `2` timeout, `3` mismatch/verify failed, `4` config/memory budget, `130` canceled SIGINT/SIGTERM) + format `-machine` sur `stderr` : `[error] code=<CODE> exit=<N> msg=<message>\n` (`ERR_USAGE`, `ERR_VERIFY_FAILED`, `ERR_PREFLIGHT_RAM`, `ERR_TIMEOUT`, `ERR_CANCELED`, `ERR_RUNTIME_IO`).
- **Écriture atomique `-o` / `-cert-out`** : fichier temporaire dans le même répertoire + `Sync` + `Rename`.
- **Signaux, profiling & logs** : `signal.NotifyContext(SIGINT, SIGTERM)` posé une seule fois à la racine de `Run`, `-cpuprofile`/`-memprofile` fermés sur `defer` même en erreur, `slog` sur `stderr` selon `-log-level`.

---

## 6. Contraintes dures, qualité et vérification

- **Go toolchain** : `CPU_new/go.mod` déclare `module github.com/agbruneau/Fib/CPU` et `go 1.26.1` (sans directive `toolchain`).
- **Dépendances directes maximales** : `golang.org/x/sync`, `golang.org/x/sys` (+ `pgregory.net/rapid` en test). Zéro `bubbletea`/`lipgloss`/`bubbles`/`gopsutil`/`gmp`.
- **Sécurité & portabilité** :
  - `0 unsafe` (vérifié par test d'invariants autonome dans `CPU_new/internal/invariants_test.go`).
  - `0 //go:linkname`.
  - `0 //nolint` et `0 #nosec` (conception typée propre sans cast risqué G115, `os.OpenRoot` pour G304).
  - `0` instruction AVX-512 `zmm` dans les symboles du module (vérifié par script `check.sh` / test `objdump`).
  - `0 func init()` métier.
  - Builds verts : natif `windows/amd64`, `-tags purego -race`, `GOOS=linux GOARCH=386`, `GOOS=linux GOARCH=arm64`, `GOOS=windows GOARCH=arm64`.
- **Porte de qualité locale autonome** (`CPU_new/scripts/check.ps1` et `CPU_new/scripts/check.sh`) :
  1. `go build ./...` et `go vet ./...`
  2. `go test -race -shuffle=on -count=1 -coverprofile=... ./...` avec plancher **>= 90 %**
  3. Tests d'invariants **autonomes** (sans référence cassée à `../../scripts/verify_invariants.go`) + `arch_test.go` (7 packages exacts)
  4. `golangci-lint` v2 strict (`0` constat, **aucune** exclusion `gocyclo` ni stutter `revive` en production)
  5. `govulncheck ./...` (`0` vulnérabilité)
  6. **Qualification différentielle `CPU/` vs `CPU_new/`** :
     - Parité `SHA-256` 64/64 exacte sur `"FIBC"` v1, `"LUCC"` v1 et `TitanCert v1.2` (y compris comparaison croisée `-compare-cert` d'un certificat produit par `CPU/` vérifié par `CPU_new/` et inversement) pour `N ∈ {0, 1, 2, 92, 93, 94, 1000, 100_000, 1_000_000, 10_000_000, 100_000_000}` (+ `1B` si temps/RAM le permettent).
     - Benchmarks comparatifs ABBA sur cette station (`FastDoubling` `100K/1M/10M`, `MatrixExp` `100K/1M/10M`, `NTT` `4K/32K/128K`).

---

## 7. Répartition des décisions

### Décidé par l'utilisateur
- Réécriture complète *from scratch* en Go orientée refactoring et optimisation (régime Production).
- Périmètre **Choix 1** (noyau haute perf + CLI + `fib`/`lucas`/`pair` + `fast`/`matrix` + `-list`/`-range` + `FIBC`/`LUCC`/`sci`/`TitanCert`, sans TUI/`gopsutil`/`gmp`/calibration/`fft`-only/completion).
- **Approche A** (moteur natif `[]uint64` unifié + `Engine` sans état global + 29 noyaux ASM `amd64`/`arm64`).
- Développement côte à côte dans **`CPU_new/`** avant toute bascule sur `CPU/`.

### Choix pris par l'architecte (à valider en lisant ce document)
1. **Topologie à 7 packages** (`cmd/fibcalc`, `cmd/generate-golden`, `internal/{arith,fib,fibc,cert,cli}`), en plaçant la construction/vérification de certificats dans `internal/cert` (au lieu de `cli`).
2. **Chemin de module identique** `github.com/agbruneau/Fib/CPU` dans `CPU_new/go.mod` (`go 1.26.1`) pour que le futur remplacement de `CPU/` par `CPU_new/` soit un simple renommage sans réécriture d'imports.
3. **Seuil NTT et seuils par défaut conservés** (`DefaultParallelThreshold = 16_384`, `DefaultFFTThreshold = 220_000`, `DefaultStrassenThreshold = 1_024`, `FermatRecThreshold = 704` limbs, `NTTThresholdLimbs = 192M`, `CompactNTTMemoryThreshold = 48 GiB`) comme valeurs de départ calibrées, re-vérifiées par benchmark ABBA sur `CPU_new/`.
4. **Suppression du `TransformCache` LRU global** (remplacé par un cache local sans verrou sur `Matrix` et `nttPlanCache` dans `Engine`).
5. **Bascule `CPU_new/` → `CPU/` hors portée automatique** : `CPU/` reste intact tout au long de l'implémentation ; le remplacement de `CPU/` par `CPU_new/` ne sera effectué qu'après présentation des benchmarks ABBA et accord explicite.
6. **Outillage `CPU_new/`** : inclure `.golangci.yml` (v2 strict sans exclusions `gocyclo`/stutter), `scripts/check.ps1`, `scripts/check.sh`, `scripts/tools.env` et `Makefile` autonomes ; régénérer un `cmd/fibcalc/default.pgo` frais une fois `CPU_new/` benchmarké (ne pas copier le `.pgo` de `CPU/`).

### Laissé au bâtisseur (lors du plan d'implémentation)
- Découpage exact des fichiers `.go` internes à chaque package et choix entre Karatsuba seul vs Karatsuba + `sqrAddVVW` / Toom-3 en palier 1 selon les résultats du benchmark `100K`.
- Taille maximale et politique d'éviction du `nttPlanCache` (tant qu'il reste borné en mémoire et thread-safe).
- Organisation des suites de tests (`rapid`, fuzzers, golden, e2e) tant que la couverture `>= 90 %` et tous les invariants passent.
