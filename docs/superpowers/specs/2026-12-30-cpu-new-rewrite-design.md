# Design — Réécriture intégrale de `CPU/` en `CPU_new/` (Approche A)

- **Date** : 2026-12-30
- **Régime** : Production
- **Emplacement de développement** : `c:\Github\Prospection\CPU_new\` (côte à côte avec `CPU/` pour benchmarks ABBA et parité cryptographique avant bascule finale)
- **Référence d'audit** : analyse exhaustive de `CPU/` au commit `6cab795` (`go1.27.5 windows/amd64`, Intel Core Ultra 9 275HX 24T)
- **Statut** : spécification consolidée après 4 audits `/grill-me` autonomes (**60 décisions tranchées**, cf. §8) — prête pour `writing-plans`

---

## 1. Intention et pourquoi

`CPU/` (`FibCalc`) atteint des performances élevées jusqu'à `F(100B)`, mais sa structure porte 12 campagnes d'audit et 18 ADR sédimentés :

- **24 packages** et **18 interfaces** (Decorator `FibCalculator`, `CoreCalculator`, `DoublingFramework`, `DoublingStepExecutor`, `CalculatorRegistry`, `ProgressSubject`/`ChannelObserver`, etc.) pour 2 vrais algorithmes (`fast`, `matrix`).
- **9 fonctions `init()`** et une quinzaine d'états globaux mutables (`globalTransformCache`, 2 sémaphores de concurrence séparés, 4 atomiques de seuils, 6+ familles de pools globaux, thème ANSI global, horloge `origin`, sondes système mutables).
- **Double coût du type `*big.Int` / `[]big.Word`** : sous contrainte `0 unsafe`, les noyaux ASM 64 bits (`garnerStage1X2`, `garnerCarryPass1ChunkWithCarry`) et `fibc` doivent recopier les mots via des tuiles stack `[512]uint64` (`ntt_words_64.go`) et maintenir des fichiers dupliqués `32`/`64` bits.
- **Périmètre alourdi** par des couches périphériques (`tui` Bubble Tea + `gopsutil`, wrapper CGO `gmp`, pseudo-algo `fft`, profils JSON de calibration sur disque, complétion shell) et une suite `invariants_test.go` cassée hors monorepo (`../../scripts/verify_invariants.go`).

L'objectif est de **réécrire `CPU/` de zéro en Go** dans `CPU_new/` pour obtenir une base de code radicalement plus simple, sans état global métier, nativement en `[]uint64` de bout en bout, au moins aussi rapide que `CPU/` et plus efficace en allocations et trafic mémoire — tout en conservant une parité wire bit-à-bit avec `"FIBC"` v1, `"LUCC"` v1 et `TitanCert v1/v1.1/v1.2`.

---

## 2. Objectifs, non-objectifs et anti-objectifs

### Objectifs
1. **Unifier la représentation interne sur `[]uint64` (limbs 64 bits LE)** de `arith` jusqu'à `fib`, `fibc` et `cert` — zéro `math/big` dans `internal/{arith,fib,cli}`, zéro `*big.Int`/`[]big.Word` dans l'API publique de `internal/fibc`, zéro copie de tuile `big.Word ↔ [512]uint64` dans Garner, zéro duplication `32`/`64` bits dans `fibc` et `arith`. *(Seules exceptions internes documentées : repli privé Stage 2 `appendSciExactBinary` dans `internal/fibc`, et `math/big.Float` 832 bits pour l'oracle Binet dans `internal/cert`.)*
2. **Supprimer tout état global métier** : `0 func init()` métier, `0` singleton global de cache/pool/sémaphore/seuil/thème/horloge/sonde (suppression incluse des `sync.Pool` globaux de `fibc` et `fib`). Toute ressource d'exécution appartient à `*arith.Engine`, `*fib.Runner` ou au contexte CLI. *(Deux exceptions étroites, sans état métier, explicitement justifiées et allowlistées dans `invariants_test.go` : (a) `GCController` dans `internal/fib` synchronise par refcount sous mutex l'accès aux API process-wide `debug.SetGCPercent`/`debug.SetMemoryLimit` ; (b) mémoïsation en lecture seule via `sync.OnceValue` d'une struct immuable de 3 `*big.Float` 832 bits pour les constantes mathématiques Binet dans `internal/cert`.)*
3. **Rester en 7 packages de production stricts** (+ 2 packages de test transversaux), vérifiés par allowlist bijective dans `internal/arch_test.go`.
4. **Éliminer les dépendances tierces lourdes** : seules dépendances directes en production = `golang.org/x/sync` et `golang.org/x/sys` (plus `pgregory.net/rapid` uniquement en test).
5. **Conserver 100 % des percées algorithmiques et de la compatibilité wire** : Fast Doubling de Takahashi (2 carrés + préfixe `uint64` + 1 produit final / combinaison fusionnée en place pour `pair`), Matrix symétrique (3 produits / 2 carrés + Strassen-Winograd sur `signedNat`), Karatsuba → FFT Fermat récursive Schönhage-Strassen → NTT 4-step 3×64 bits `5-smooth` (Direct + Compact) avec **31 noyaux ASM `amd64`** (BMI2/ADX) et **30 noyaux ASM `arm64`**, séquences `fib`/`lucas`/`pair`, `-list`/`-range` en streaming $O(B)$, `"FIBC"` v1, `"LUCC"` v1, Merkle RFC 6962, notation scientifique $O(1)$ et `TitanCert v1/v1.1/v1.2` + Ed25519.
6. **Atteindre ou battre la baseline `CPU/`** mesurée en protocole ABBA froid-vs-froid (`FastDoubling` `100K/1M/10M`, `MatrixExp` `100K/1M/10M`, `NTT` `4K/32K/128K_words`), en réduisant nettement les allocations sur NTT (`< 100 allocs/op` — cible `~15–45` — sur `32K_words` même en Compact 24T contre `418–1 096` dans `CPU/`) grâce au `nttPlanCache`, au pooling des tuiles colonnes et des tampons NTT `<= 16M` limbs, et à Garner direct sur `[]uint64`.

### Non-objectifs (explicitement retirés — Choix 1)
- Pas de TUI Bubble Tea (`-tui`, `-tui-theme`) ni de `gopsutil`.
- Pas de backend CGO `gmp` (`-tags gmp`).
- Pas de pseudo-algorithme `-algo fft` (doublon de `fast` avec seuil forcé ; un utilisateur peut toujours passer `-fft-threshold 1` pour forcer la FFT).
- Pas de mode calibration persisté sur disque (`-calibrate`, `-auto-calibrate`, `-calibration-profile`, `-profile-max-age`).
- Pas de générateur de complétion shell (`-completion`).
- Pas de conversion base 10 complète (`String()` décimal) sur les grands résultats Fibonacci/Lucas (convergence 100 % binaire `"FIBC"`/`"LUCC"` + notation scientifique $O(1)$ conservée).

### Anti-objectifs (conditions d'échec même si les tests passent)
- Toute divergence de `SHA-256` sur `"FIBC"` v1, `"LUCC"` v1, `BoundarySHA256`, `LucasBoundarySHA256`, Merkle RFC 6962, ou `ComputeSHA256`/signature Ed25519 sur un même JSON `TitanCertificate` de référence par rapport à `CPU/` (rupture de compatibilité `GPU/fibtitan`).
- Réintroduction d'un `unsafe`, d'un `//go:linkname`, d'un `//nolint`, d'un `#nosec`, d'un `func init()` métier, d'un `runtime.ReadMemStats`, d'une instruction AVX-512 `zmm` dans les symboles du module, ou d'une régression de latence `> 2 %` sur `FastDoubling/{100K,1M,10M}`.
- Copier-coller des fichiers de `CPU/` en renommant simplement les packages au lieu de réécrire une conception propre et unifiée sur `[]uint64`.

---

## 3. Approches considérées et choix retenu

| Approche | Résumé | Compromis | Verdict |
|---|---|---|---|
| **A — Moteur natif `[]uint64` + `Engine` sans global (7 packages)** | Représentation unique `Nat = []uint64` de bout en bout (schoolbook/Karatsuba + `addMulVVWBMI2`/`mulAddVWW` → Fermat FFT → NTT 3×64b + 31 noyaux ASM `amd64` / 30 `arm64`), `arith.Engine` propriétaire des plans/pools/workers. | Demande de réécrire Karatsuba et Fermat FFT sur `[]uint64` et d'adapter les noyaux `arith_*.s` ; effort maximal mais supprime toute friction `big.Word ↔ uint64` et les fichiers 32/64 bits. | **Choisie** (utilisateur) |
| **B — Réécriture propre sur `*big.Int` / `[]big.Word` + `Engine`** | Garde `math/big` sous `220K` bits et `[]big.Word` en Fermat FFT ; épure uniquement l'architecture globale. | Risque moindre sous `220K` bits, mais conserve le coût structurel des tuiles `[512]uint64` dans Garner NTT et `fibc` ainsi que la dualité 32/64 bits. | Écartée |
| **C — Moteur `[]uint64` 100 % pur Go (sans `.s`)** | Identique à A sans les 4 fichiers assembleur Plan 9. | Maintenabilité maximale, mais abandonne `~2,3×` sur les noyaux NTT/Garner et `~30 %` sur NTT bout en bout. | Écartée |

**Emplacement retenu et migration `ldflags`** : développement complet dans `c:\Github\Prospection\CPU_new\` avec `module github.com/agbruneau/Fib/CPU` dans `CPU_new/go.mod`, prêt à remplacer `CPU/` sans changer aucun chemin d'import. En revanche, puisque `internal/app` est supprimé au profit de `cmd/fibcalc`, `Makefile` et `Dockerfile` migrent les 3 symboles d'injection `-X` de `github.com/agbruneau/Fib/CPU/internal/app.{Version,Commit,BuildDate}` vers **`main.{Version,Commit,BuildDate}`** (passés à `cli.BuildInfo`, vérifiés pour parité par `invariants_test.go`).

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

`arch_test.go` impose une **allowlist bijective exacte** sur les 7 packages de production et 2 packages de test (rejet de toute flèche interdite, de tout package non classé et de toute flèche morte) :

| Package | Imports internes autorisés | Responsabilité |
|---|---|---|
| `cmd/fibcalc` | `internal/cli` | Point d'entrée `main()` (`os.Exit(cli.Main(os.Args[1:], cli.BuildInfo{...}))`, variables `var Version = "dev"`, `Commit = "unknown"`, `BuildDate = "unknown"`) |
| `cmd/generate-golden` | *(aucun)* | Oracle indépendant en `math/big` itératif ciblant `defaultOutDir = "internal/fib/testdata"` via `os.OpenRoot` (`0 #nosec`) |
| `internal/arith` | *(aucun — feuille noyau)* | `Nat` (`[]uint64`), `Engine`, schoolbook/Karatsuba (`addMulVVWBMI2`/`mulAddVWW`), Fermat FFT récursive + `FermatPlan`/`LocalFFTCache`, NTT 3×64b 4-step + Garner direct 192b, **31 noyaux ASM `amd64` / 30 `arm64`** + pure Go, bump allocator, pools & `nttPlanCache` (0 `memory_est.go`, 0 couplage à `log2Phi`) |
| `internal/fibc` | *(aucun — feuille codec)* | `"FIBC"` v1, `"LUCC"` v1, `BoundarySHA256`, `LucasBoundarySHA256`, Merkle RFC 6962, `ReduceModPrimes` (Montgomery 2-way + `bits.Div64`), notation scientifique $O(1)$ (`sci61` 768b + repli interne Stage 2) — API publique 100 % `[]uint64` |
| `internal/cert` | `internal/fibc` | Oracle mathématique (`ExactBitlen`, `ExactBitlenLucas`, Sinclair-7 `mont64`, 42 `ForbiddenPrimes`, `FastDoublingModUint64`, `CheckCassiniModM1`, `CheckPellIdentityMod`, Binet 832b), `TitanCertificate` v1/v1.1/v1.2, Ed25519, `Build`/`Verify`/`VerifyFile`/`Compare` (aucune écriture disque atomique : déléguée à `internal/cli`) |
| `internal/fib` | `internal/arith` | `Runner` (sans pool global), `FastDoubling` (Takahashi `fib`/`lucas`/`pair`), `Matrix` (symétrique + Strassen `signedNat`), streaming `StreamRange`/`StreamIndices`, `Arena`, `EstimateMemory` 2 régimes & `GCController` (`WithGC`-only, 0 syscall OS) |
| `internal/cli` | `internal/arith`, `internal/fib`, `internal/fibc`, `internal/cert` | Flags (37 noms FlagSet) + 21 `FIBCALC_*`, `ApplyAdaptiveThresholds` (sans `hardware.go` ni `x/sys/cpu`), validation agrégée `errors.Join`, orchestration `-algo all` sur 1 `*arith.Engine`, rendu/palette ANSI locale, `-machine`, `-progress-stderr`, preflight RAM/disque `0 unsafe`, pprof (`os.OpenRoot`), `slog`, `clockStamp`, **unique `writeAtomicFile`**, codes POSIX & `ERR_*` |

*(Note sur `internal/cert → internal/fibc` : unifie l'oracle mathématique pur et la logique de certification auparavant éclatée entre `internal/oracle` et `internal/cli/cert*.go`, élimine toute duplication des constantes/fonctions de frontière et de Merkle, et permet à `cert.Verify` de valider `Sci`/`LucasSci` via `fibc.FormatScientific61` tout en gardant `internal/fibc` en feuille zéro-dépendance.)*

### Conventions de nommage anti-stutter (`revive`)
`.golangci.yml` retire l'exclusion globale `revive` stutter en production. Les 5 packages internes respectent strictement :

| Package | Préfixe interdit | Symboles exportés de référence |
|---|---|---|
| `arith` | `Arith*` | `Nat`, `Engine`, `EngineConfig`, `MulOpts`, `FermatPlan`, `LocalFFTCache`, `Bump`, `PolValues`, `EstimateTransformBumpCapacity`, `NewLocalFFTCache`, `ThresholdDisabled`, `DefaultNTTThresholdLimbs`, `ErrEngineClosed`, `ErrInvalidFFTParams`, `ErrShapeMismatch`, `ErrNTTLimitExceeded` |
| `fib` | `Fib*` | `Runner`, `NewRunner`, `Algorithm`, `Sequence`, `GCMode`, `Options`, `Result`, `ProgressFunc`, `EmitFunc`, `Arena`, `ArenaSizingForN`, `GrowthFactor`, `MaxFibUint64`, `MaxLucasUint64`, `MemoryEstimate`, `MemoryError`, `InvalidOptionError`, `EstimateMemory`, `EstimateFIBCBytes`, `EstimateLUCCBytes`, `EstimateFIBCRangeBytes`, `CanCalculate`, `IsAddressable`, `ParseMemoryLimit`, `FormatBytes`, `FormatMemoryEstimate`, `GCController`, `NewGCController`, `ThresholdDisabled` |
| `fibc` | `FIBC*` | `WriteLimbs`, `WriteLucasLimbs`, `ReadLimbs`, `ReadFrame`, `ReadLucasLimbs`, `ReadLucasFrame`, `StreamWriter`, `LimbsBitLen`, `LimbsCount`, `ExtractBoundaryLimbs`, `BoundarySHA256`, `LucasBoundarySHA256`, `ReduceModPrimes`, `StreamFrameAndHash`, `StreamLucasFrameAndHash`, `StreamPairFramesAndHash`, `InspectSingleFrame`, `InspectSingleLucasFrame`, `InspectStream`, `InspectMixedFrameStreamWithMerkle`, `MerkleBuilder`, `BuildMerkleProof`, `VerifyMerkleProof`, `ComputeFileMerkleRoot`, `ComputeLimbsMerkleRoot`, `ValidateMerkleChunkBytes`, `FormatScientific61`, `FormatScientific`, `AppendScientific`, `MaxBitlen`, `BoundaryLimbWindow`, `ErrInvalidFormat`, `ErrTrailingBytes`, `ErrReadIO`, `ErrInvalidPrecision`, `ErrInvalidTopLimbs` |
| `cert` | `Cert*` (et `Certificate`) | `TitanCertificate`, `VersionV1`/`VersionV11`/`VersionV12`, `DomainV1`/`DomainV11`/`DomainV12`, `SigDomainV1`, `MaxJSONBytes`/`MaxPairJSONBytes`/`MaxFileBytes`, `MaxSupportedIndex`, `BuildConfig`, `VerifyOptions`, `VerifyFileConfig`, `VerifyResult`, `Diff`, `CompareReport`, `Build`, `Seal`, `ComputeSHA256`, `EncodeJSON`, `DecodeJSON`, `Verify`, `VerifyFile`, `LoadAndVerifyFile`, `Compare`, `CompareResult`, `SignEd25519`, `VerifyEd25519`, `LoadEd25519PrivateKeyFile`, `LoadEd25519PublicKeyFile`, `ExactBitlen`, `ExactBitlenLucas`, `IsPrime64`, `ForbiddenPrimes`, `DrawChallengePrimes`, `FastDoublingModUint64`, `FastDoublingLucasModUint64`, `CheckCassiniModM1`, `CheckPellIdentityMod` |
| `cli` | `CLI*` | `BuildInfo`, `Main`, `Run`, `ParseConfig`, `AppConfig`, `HasMachineOutput`, `ExitSuccess`, `ExitErrorGeneric`, `ExitErrorTimeout`, `ExitErrorMismatch`, `ExitErrorConfig`, `ExitErrorCanceled` |

---

## 5. Conception détaillée par package

### 5.1 `internal/arith` — Noyau arithmétique `[]uint64` et `Engine`

#### Représentation `Nat`, aliasing et portabilité 32/64 bits
- `type Nat []uint64` : entier naturel little-endian, normalisé sans limb de poids fort nul.
- **Zéro canonique et préservation de capacité** : zéro s'identifie par `len(x) == 0` (`x.IsZero()`), jamais par `x == nil`. `Trim(x)` retourne toujours `x[:n]` (donc `x[:0]` sur zéro, préservant `cap(x)`). Toutes les opérations in-place (`Add`, `Sub`, `SubAbs`, `AddUint64`, `SubUint64`, `Lsh`, `Rsh`, `Mul`, `Sqr`, `IntTo`, NTT) retournent `dst[:0]` lorsque le résultat vaut `0` et `cap(dst) > 0` (empêche le détachement silencieux des arènes).
- **Contrat d'aliasing strict** :
  1. Entrées `x, y Nat` strictement **read-only** (hors hooks explicites `FreeX`/`FreeY`).
  2. Opérations linéaires (`Add`, `Sub`, `SubAbs`, `AddUint64`, `SubUint64`, `Lsh`, `Rsh`) : alias-safe sur recouvrement exact (`&dst[0] == &x[0]` ou `&y[0]`), recouvrement décalé interdit (`Lsh` parcourt top-down `shlVU` + `clear(dst[:kw])`, sûr pour `kw >= 0`). `Sub` impose la précondition `x >= y` (panique sur borrow interne) ; **`SubAbs(dst, x, y Nat) (Nat, neg bool)`** calcule `|x - y|` et le signe pour Karatsuba et Strassen.
  3. Opérations multiplicatives (`Mul`, `Sqr`, `MulFFT`, `SqrFFT`, `MulNTTFinal`, `SqrNTT`) : garde pure-Go `aliases(dst, x) || aliases(dst, y)` via `&a[:cap(a)][cap(a)-1] == &b[:cap(b)][cap(b)-1]` (`0 unsafe`), détachant `dst = nil` en cas d'alias (évite que Prime 1 en NTT corrompe `x` ou `y` avant Prime 2/3). Toutes les arènes et `Bump` découpent par slicing 3-index `buf[s:e:e]` pour éviter tout faux positif.
- **Séparation `limbBits = 64` vs `bits.UintSize` (`GOARCH=386`)** : toute arithmétique de limb emploie exclusivement `const limbBits = 64` et `math/bits.{Add64,Sub64,Mul64,Len64,TrailingZeros64,Reverse64}` (jamais `uint` ni `bits.Add/Sub/Mul`), tandis que `bits.UintSize` gouverne uniquement la largeur d'adresse (`largeWordPoolEnabled = bits.UintSize == 64`). `next5Smooth` et `valueSize` bornent les allocations en **octets** (`<= math.MaxInt / 8`) pour ne jamais paniquer dans `make([]uint64, n)` sur 32 bits.

#### `Engine`, `EngineConfig`, `MulOpts` et concurrence anti-deadlock
```go
const (
    ThresholdDisabled        = -1
    DefaultFFTThresholdBits  = 220_000
    DefaultFermatRecLimbs    = 704
    DefaultNTTThresholdLimbs = 192 << 20 // 192M limbs = 1536 MiB
    DefaultNTTPlanCacheBytes = 64 << 20  // 64 MiB
)

type EngineConfig struct {
    Workers              int  // <= 0 => max(1, runtime.GOMAXPROCS(0))
    FFTThresholdBits     int  // 0 => 220_000; -1 (< 0) => désactivé; > 0 => override
    FermatRecThreshold   int  // 0 => 704 limbs; -1 (< 0) => désactivé; > 0 => override
    NTTThresholdLimbs    int  // 0 => 192M limbs; -1 (< 0) => désactivé; > 0 => override
    NTTPlanCacheMaxBytes int  // 0 => 64 MiB; -1 (< 0) => désactivé; > 0 => override
    ForcePureGo          bool // désactive ASM sans atomic global (tests/bench ABBA)
}

type MulOpts struct {
    FFTThresholdBits int    // 0 => hérite d'Engine.cfg; -1 (< 0) => force Palier 1; > 0 => seuil exact (0 plancher caché 1800 mots)
    CompactNTT       bool   // true => NTT Karatsuba 1 niveau N/2
    ForceFFT         bool
    ForceNTT         bool
    FreeX            func() // best-effort, invoqué au plus une fois dès que x n'est plus lu
    FreeY            func() // best-effort, invoqué au plus une fois dès que y n'est plus lu
}

type Engine struct {
    cfg                 EngineConfig
    maxParallelFFTDepth int              // max(3, bits.Len(uint(workers-1))), immuable
    workersInUse        atomic.Int64     // compteur lock-free non bloquant borné à cfg.Workers
    closed              atomic.Bool
    nttOps              nttKernelTable   // tableaux [3] par primeIdx, résolus UNE fois à NewEngine
    arithOps            arithKernelTable // noyaux multi-mots résolus UNE fois à NewEngine
    pools               *scratchPools    // word, largeWord+hints, fermat, natSlice, fermatSlice, bump, bumpFermatSlice, parallelSteal, fourierAsync, warming
    nttPlans            *nttPlanCache    // LRU borné (18 entrées / maxBytes) sous sync.Mutex
}
```
- **Concurrence 100 % non bloquante (anti-deadlock)** : `sem chan struct{}` est remplacé par un compteur lock-free `workersInUse atomic.Int64` borné à `cfg.Workers` (0 allocation `hchan`, 0 mutex). `Engine` expose `Parallel2`, `Parallel3`, `ParallelFor` (ainsi que `TryAcquireWorker() bool` / `ReleaseWorker()`), tous strictement non bloquants avec repli inline sur la goroutine appelante lorsque le budget de workers est saturé. Aucun deadlock n'est possible à n'importe quelle profondeur d'imbrication (`-algo all` → `matrix` Strassen → `MulFFT` → `fourierRecursive`).
- **Cycle de vie et propriété des pools** :
  - `NewEngine(cfg EngineConfig) *Engine` résout les capacités CPU (`golang.org/x/sys/cpu` : `HasBMI2 && HasADX` sur `amd64`, ARMv8 de base sur `arm64`) **une seule fois** à la construction (`0 func init()`).
  - `PolValues` et `Bump` (ainsi que le type interne `poly`) portent un pointeur non exporté `pools *scratchPools` afin que `.Release()` / `.Discard()` restituent toujours les tampons au bon `Engine`.
  - En mode `-algo all`, `internal/cli` partage **une seule instance `*arith.Engine`** entre `fast` et `matrix` et appelle `defer eng.Close()` après `errgroup.Wait()`.
  - `Engine.Close()` est idempotent et thread-safe : positionne `closed`, vide `nttPlans` et draine les pools ; tout appel ultérieur retourne `ErrEngineClosed`. `PurgeLargePools()` draine `largeWordPools` en sécurité concurrente sans affecter les tranches déjà empruntées.
  - Suppression complète de `memory_est.go` dans `internal/arith` : `PreWarmPools(n uint64)` est remplacé par **`WarmForProductLimbs(productLimbs int)`** (0 couplage à `log2Phi`).
- **API exposée à `internal/fib`** :
  - **Fonctions package `arith`** : `EstimateTransformBumpCapacity(targetLimbs int) int`, `NewLocalFFTCache(plan FermatPlan, bump *Bump) LocalFFTCache`.
  - **Méthodes `*Engine`** :
    - `Workers() int`, `NTTThresholdLimbs() int`, `Close() error`
    - `Mul(ctx, dst, x, y Nat, opts MulOpts) (Nat, error)`, `Sqr(ctx, dst, x Nat, opts MulOpts) (Nat, error)`
    - `MulFFT` / `SqrFFT` / `MulNTTFinal` / `SqrNTT`
    - `NewFermatPlan(targetLimbs int) (FermatPlan, error)`
    - `AcquireBump(capLimbs int) *Bump`, `WarmForProductLimbs(productLimbs int)`, `ReserveLargeCap(productLimbs int) func()`, `PurgeLargePools()`
    - `Parallel2`, `Parallel3`, `ParallelFor`, `TryAcquireWorker`, `ReleaseWorker`
  - **Méthodes `FermatPlan`, `*PolValues`, `*LocalFFTCache` et `*Bump`** :
    - `FermatPlan.Forward(ctx context.Context, x Nat, bump *Bump) (*PolValues, error)`
    - `FermatPlan.SqrInverseInPlace(ctx context.Context, dst Nat, pv *PolValues, bump *Bump) (Nat, error)`
    - `FermatPlan.MulInverse(ctx context.Context, dst Nat, a, b *PolValues, bump *Bump) (Nat, error)`
    - `FermatPlan.MulInverseInPlace(ctx context.Context, dst Nat, a, b *PolValues, bump *Bump) (Nat, error)`
    - `(*PolValues).Release()` ; `(*LocalFFTCache).Get(ctx context.Context, x Nat) (*PolValues, error)` et `(*LocalFFTCache).Release()` ; `(*Bump).Reset()`, `(*Bump).Cap() int`, `(*Bump).Remaining() int`, `(*Bump).Release()`, `(*Bump).Discard()`.

#### Trois paliers de multiplication dans `Engine`
1. **Palier 1 — Schoolbook + Karatsuba natif `[]uint64`** (`min(bitLen(x), bitLen(y)) <= FFTThresholdBits`) :
   - **Obligatoire dès v1 pour tenir `<= +2 %` sur `100K` et le pointwise Fermat** : **`addMulVVWBMI2`** (`MULXQ`/`ADCXQ`/`ADOXQ` déroulé `8×` dans `arith_amd64.s`, égalant l'avantage ASM de `math/big`) et **`mulAddVWW`** (`arith_{amd64,arm64}.s`, évite lecture/clear de `z` sur `n==1` et ligne 0 de `basicMul`). `sqrAddVVW` est retiré et Toom-3 est relégué hors v1.
   - `basicSqr` en place (sans tampon `2n` séparé) + `karatsuba` / `karatsubaSqr` soustractifs (`z1 = z0 + z2 - |x0-x1|²` via `SubAbs`) sur un tampon scratch plat unique (`4*n + 64` limbs depuis `Engine.pools`, 0 alloc récursive, pavage asymétrique en bandes de `n` limbs).
2. **Palier 2 — FFT récursive de Schönhage-Strassen sur anneaux de Fermat $\mathbb{Z}/(2^{n\cdot 64}+1)$** (`> FFTThresholdBits` et `len(x)+len(y) < NTTThresholdLimbs`) :
   - Paramétrage éprouvé (`fftSizeThreshold` jusqu'à `k=15` à `900<<20` bits, récursion négacyclique bump-hosted au-dessus de `704` limbs avec `k'` non plafonné, `divByPow2` en place, `parallelSteal` dynamique pour P/E-cores, `maxParallelFFTDepth`), directement sur `type fermat []uint64` (`limbBits = 64`).
   - **`FermatPlan` + `LocalFFTCache`** (remplace le `TransformCache` LRU global) : `LocalFFTCache` est un type valeur stack-allocatable à tampon fixe de **14 entrées** (`[14]localFFTEntry`), 0 verrou, forme `(k, m, nLimbs)` unique héritée du `FermatPlan` (immunisé contre le bug `mixed-m`), déduplication pointeur+`len` puis `slices.Equal`, vues `*PolValues` **strictement read-only** (jamais passées à `MulInverseInPlace`/`SqrInverseInPlace`), libération en bloc via `defer cache.Release()`.
   - **Politique erreurs/paniques, annulation et complexité** :
     - `0 defer recover()` sur les points d'entrée séquentiels/publics (`Mul`, `Sqr`, `FermatPlan.{Forward,SqrInverseInPlace,MulInverse,MulInverseInPlace}`, `LocalFFTCache.Get`) ; erreurs de précondition retournées comme erreurs sentinelles/typées (`ErrEngineClosed`, `ErrInvalidFFTParams`, `ErrShapeMismatch`, `ErrNTTLimitExceeded`) ; paniques de post-condition interne laissées remonter. `defer recover()` strictement confiné au transport inter-goroutines des workers (`parallelSteal`, `fourierAsyncWorker` → `finishAndRepanic`).
     - Propagation de `cancel *atomic.Bool` dans **toutes** les phases `parallelSteal` (pointwise et récursion négacyclique inclus) et retour `error` depuis `fourierNegacyclicInner` (`0 panic(err)`).
     - Découpage `fourierBase` (`size <= 2`) + `fourierRecursiveStep` pour rester sous `gocyclo <= 15` sans aucune exclusion `.golangci.yml`.
3. **Palier 3 — NTT 4-step *Strip-Mined L2-Fused* 3 premiers 64 bits `5-smooth` + CRT Garner 192 bits** (`len(x)+len(y) >= NTTThresholdLimbs`) :
   - Mêmes 3 premiers ($P_1 = 2^{64}-2^{32}+1$ Goldilocks, $P_2 = 2^{64}-2^{40}+1$ Solinas, $P_3 = 2^{64}-241\cdot 2^{32}+1$ Montgomery), radices `5-smooth` $N = r_0 \cdot 2^k$ ($r_0 \in \{1, 3, 5\}$), géométrie 4-step `R × C` avec `nttTilePad = 8`, modes **Direct** et **Compact** (Karatsuba 1 niveau `N/2`).
   - **Garner direct & budget `< 100 allocs/op` sur `32K_words` (même en Compact 24T)** :
     1. `r1` vit directement dans `dst[:outLen64]` (`0` fichier `ntt_words_{32,64}.go`, `copy` AVX2 dans `nttStoreR1Parallel`, appels directs `garnerStage1X2` / `garnerCarryPass1ChunkWithCarry`, indexation directe `[]uint64` avec BCE dans `nttGatherStrip`).
     2. **Cache `Engine.nttPlans`** : clé `{r0, k, primeIdx int}`, borné à **`maxEntries = 18`** (6 tailles × 3 primes) ET **`maxBytes = 64 MiB`** (`EngineConfig.NTTPlanCacheMaxBytes`, `< 0` désactive), éviction LRU sous `sync.Mutex`, calcul de `newNTTPlan` **hors verrou** puis déduplication à l'insertion (`~24 MiB` cumulés sur `F(100B)`).
     3. **Pooling des tuiles colonnes** (`16 * (rows + 8)`) via `Engine.pools`.
     4. **Pooling de `work`/`buf1`/`buf2`/`x2Buf` pour `n <= 16M` limbs (`128 MiB`)**.
   - **Trois paliers `nttMaybeGC`** alignés sur le seuil de pooling : `<= 16M` limbs → retour au pool (`0 runtime.GC()`) ; `(16M, 64M)` limbs → `make` direct + `releaseSliceRef` + `runtime.GC()` ; `>= 64M` limbs (`512 MiB`) → `make` direct + `releaseSliceRef` + `debug.FreeOSMemory()` (tient `VmHWM` sous `41 GiB` Direct / `32 GiB` Compact à `F(100B)`).
   - **`FreeX`/`FreeY` et annulation** : `FreeX`/`FreeY` best-effort invoqués au plus une fois dès que l'opérande n'est plus lu (garantis sur succès/zéro, optionnels sur annulation précoce). `bindCancelToken(ctx)` retourne `(*atomic.Bool, func() bool, error)` : `0 alloc` quand `ctx == nil || ctx.Done() == nil`, 0 goroutine watcher, `stop` = retour direct de `context.AfterFunc(...)` sans closure wrapper.

#### Noyaux assembleur (`31 amd64` / `30 arm64`) et élimination des 14 `#nosec G115`
- **Inventaire exact (`0 unsafe`, `0 go:linkname`, `0 zmm`)** :
  - `amd64` (**31 noyaux**) : `arith_amd64.s` = **11** (`addVV`, `subVV`, `addVW`, `subVW`, `shlVU`, `shrVU`, `addMulVVW`, `addSubVV`, `negVV`, **`addMulVVWBMI2`**, **`mulAddVWW`**) ; `ntt_amd64.s` = **20** (BMI2/ADX : `MULXQ`/`ADCXQ`/`ADOXQ`, zéro `zmm`).
  - `arm64` (**30 noyaux**) : `arith_arm64.s` = **10** (9 baseline + **`mulAddVWW`**) ; `ntt_arm64.s` = **20** (ARMv8 standard).
- **Dispatch pré-résolu sans atomic global et testabilité runtime** : `arith_ref.go` et `ntt_ref.go` ne portent **aucun build tag** (toujours compilés pour permettre `ForcePureGo: true` à l'exécution sur `amd64`/`arm64`) ; seuls `kernels_amd64.go` (`amd64 && !purego`), `kernels_arm64.go` (`arm64 && !purego`) et `kernels_purego.go` (`(!amd64 && !arm64) || purego`) portent des build tags. `nttOps` stocke des tableaux `[3]` indexés par `primeIdx` (supprime `switch primeIdx` et l'atomic global `nttDispatchOverride`), avec gardes de bornes (`_ = tw1[step-1]`, `_ = src[len(dst)-1]`) centralisées dans les méthodes d'appel sur `*Engine`. Parité systématique `ForcePureGo: true` vs `false` + fuzzer `FuzzNTTMulSqr`.
- **Élimination réelle des 14 `#nosec G115`** de `CPU/internal/bigfft` (0 suppression `gosec`) :
  1. 6 sites de sélection de bucket (bump/pools) : recherche binaire pure `int` sur les tables de buckets (4–20 éléments = 3–5 comparaisons, ~2 ns, 0 cast `int → uint`).
  2. 4 sites de décalage (`fermat.go`) : `shlVU`/`shrVU` et `divByPow2` prennent **`s int`** (masqué `s &= 63`, ABI ASM 8 octets identique).
  3. 2+1 sites de niveau FFT/NTT : niveau typé **`k int`** (validé `0 <= k <= maxLevel`, 0 cast `uint → int`).
  4. 2 sites de `memory_est.go` : supprimés avec `memory_est.go` via `WarmForProductLimbs(int)`.

---

### 5.2 `internal/fib` — Algorithmes Fibonacci/Lucas, streaming et mémoire

#### API publique : type concret unique `*Runner`
`internal/fib` expose un unique type concret **`*Runner`** sans interface ni pool global :

```go
type Algorithm string // "fast" | "matrix" ("" => "fast")
type Sequence  string // "fib" | "lucas" | "pair" ("" => "fib")
type GCMode    string // "auto" | "aggressive" | "disabled" ("" => "auto")

const (
    ThresholdDisabled         = -1
    DefaultParallelThreshold  = 16_384
    DefaultFFTThreshold       = 220_000 // identique en 32b et 64b (limbs uint64 fixes)
    DefaultStrassenThreshold  = 1_024
    CompactNTTMemoryThreshold = uint64(48) << 30
    GCAutoThreshold           = uint64(1_000_000)
    MaxFibUint64              = uint64(93)
    MaxLucasUint64            = uint64(92)
)

type Options struct {
    Algo              Algorithm
    Sequence          Sequence
    ParallelThreshold int    // 0 => auto (16_384); -1 => désactivé; < -1 => InvalidOptionError
    FFTThreshold      int    // 0 => auto (220_000); -1 => désactivé; < -1 => InvalidOptionError (autorité unique par appel)
    StrassenThreshold int    // 0 => auto (1_024); < 0 => InvalidOptionError (-1 rejeté)
    MemoryLimitBytes  uint64 // 0 => illimité; > 0 et < 48 GiB active NTT Compact
    GCMode            GCMode
    Logger            *slog.Logger
}

type Result struct {
    Fib   arith.Nat // présent pour fib/pair (F(0) => len == 0); nil pour lucas
    Lucas arith.Nat // présent pour lucas/pair (toujours len >= 1); nil pour fib
}

type ProgressFunc func(fraction float64)
type EmitFunc func(n uint64, fib, lucas arith.Nat) error

type Runner struct {
    eng        *arith.Engine
    fastCache  atomic.Pointer[fastState] // 1 slot GC-immune (<= 4M limbs) via Swap/CAS
    fastPool   sync.Pool                 // <= 50M limbs
    matrixPool sync.Pool
}

func NewRunner(eng *arith.Engine) *Runner // crée un Engine par défaut si eng == nil
func (r *Runner) Calculate(ctx context.Context, n uint64, opts Options, onProgress ProgressFunc) (Result, error)
func (r *Runner) StreamRange(ctx context.Context, start, end uint64, opts Options, emit EmitFunc) error
func (r *Runner) StreamIndices(ctx context.Context, indices []uint64, opts Options, emit EmitFunc) error
```
- **Thread-safety, propriété d'`Engine` & validation stricte** : `*Runner` est thread-safe (partagé en `-algo all` et `StreamIndices`), `0` pool global dans `internal/fib`. L'appelant reste propriétaire d'un `eng` fourni (et appelle `eng.Close()`) ; `Engine` ne détenant aucune goroutine résidente, un `Engine` interne créé lorsque `eng == nil` est collecté proprement par le GC. Les options `FFTCache*` sont supprimées. `Options.FFTThreshold` est l'**autorité unique par appel**, propagée dans `arith.MulOpts{FFTThresholdBits: ...}` (`-1` force le Palier 1 pour le garde-fou `ANOM-07`, `> 0` applique le seuil exact sans plancher caché `1800` mots). Le parallélisme intra-algorithme est inactif lorsque `opts.ParallelThreshold == ThresholdDisabled || eng.Workers() <= 1`.
- **Erreurs typées, ordre d'entrée et progression** :
  - Exporte `MemoryError{Requested, Available, Limit uint64, Unaddressable bool}` et `InvalidOptionError` (mappés par `cli` : `Unaddressable == true` → `ERR_USAGE`, sinon `ERR_PREFLIGHT_RAM`, tous deux `exit 4`).
  - Ordre d'entrée de `Calculate` : (1) validation stricte de `Options` (`InvalidOptionError`, zéro repli silencieux), (2) `CanCalculate` (`AddressableHeapBytes` + `MemoryLimitBytes`), (3) `ctx.Err()` (avant le chemin rapide `n <= 93`/`92`), (4) calcul avec wrapping `%w` sur toute erreur `ctx`.
  - `ProgressFunc` : `nil`-safe (`0 alloc`), progression $4$-adique fermée `(4^(-i) - 4^(-numBits)) / (1 - 4^(-numBits))`, coalescence `0.01`, émission garantie à `i == numBits-1`, `i == 0` et `onProgress(1.0)` inconditionnel si `err == nil`.

#### Algorithme `fast` (Takahashi à 2 carrés) sur `arith.Nat`
- **Chemin rapide `uint64` et préfixe MSB** : chemin pur `uint64` pour `fib` si `n <= 93`, et pour `lucas`/`pair` si `n <= 92` ($L(93)$ prend 65 bits). Préfixe MSB unique `advanceUint64Prefix(n, numBits, needLucas)` : bits intérieurs `nextIdx <= 92` ($k \le 46$), bit final `i == 0` plafonné à `93` (`fib`) ou `92` (`lucas`/`pair`) afin que `n = 93` en `lucas`/`pair` entre au bit final `Nat` avec $(a, c) = (F(46), F(45))$ et `signMinus = false` (`c = fk1 - fk`, `signMinus = ((n >> (startBit+1)) & 1) == 1`).
- **Formules exactes au bit final `i == 0` depuis $(a, c) = (F(k), F(k-1))$** :
  - **`fib`** (1 produit) : pair $F(2k) = a(a+2c)$ ; impair $F(2k+1) = (2a-c)(2a+c) + 2(-1)^k$.
  - **`lucas`** : avec $L(k) = a+2c$ et $L(k+1) = 3a+c$, pair $L(2k) = (a+2c)^2 - 2(-1)^k$ (**1 carré** = 2 FFTs / 1 `SqrNTT`) ; impair $L(2k+1) = (a+2c)(3a+c) - (-1)^k$ (**1 produit**).
  - **`pair`** (`fib` + `lucas`, optimisation directe sur `CPU/`) : 2 carrés Takahashi $(sa, sc) = (a^2, c^2)$ dans 2 `Nat` détachés (`cap >= 2*len(a)+1`, **4 FFTs** pour les 2 parités, parallélisables en Karatsuba/Fermat, ou **2 `SqrNTT`** à 1 seul tampon $N$), suivis d'une passe linéaire fusionnée **en place** écrivant $(F(n), L(n))$ directement dans $(sa, sc)$ (strictement $> 0$ pour $k \ge 46$, retenue signée dans `[-6, +10]`) :
    - pair ($n=2k$) : $F(2k) = 3sa - 2sc + 2(-1)^k$, $L(2k) = 5sa + 2(-1)^k$ ;
    - impair ($n=2k+1$) : $F(2k+1) = 4sa - sc + 2(-1)^k$, $L(2k+1) = 10sa - 5sc + 6(-1)^k$.
- **Combineurs, non-aliasing structurel et transitions mémoire** :
  - Combineurs natifs `[]uint64` (`takahashiCombineOdd/Even`, `takahashiCombinePairFinal`, `buildFinalEven/Odd`, `buildLucasFinalOdd`, `cloneLimbsParallel`) parallélisés en 2 passes à `>= 65_536` limbs (chunks `65_536`) via `eng.ParallelFor`.
  - Préservation de capacité des slots d'arène via `arith.Trim` (`w[:n]`). **Invariant structurel `0 unsafe`** : chaque chemin de sortie alloue et retourne un `arith.Nat` neuf hors arène ; `clearStateAliases` remet à `nil` les 5 en-têtes de slice avant `arena.Reset()`. Tests de non-aliasing purement comportementaux.
  - **Préchauffage paresseux** : appelle `eng.WarmForProductLimbs(2 * operandLimbs)` une seule fois à la première entrée Fermat (`!s.fftWarmed`), jamais sous `FFTThreshold`. En tête de `fast`, `matrix` et `StreamIndices`, appelle `defer eng.ReserveLargeCap(min(limbsNeeded+4, eng.NTTThresholdLimbs()))()`.
  - **NTT intérieure (`i >= 1`)** : dès `2*max(len(a), len(c)) + 2 >= eng.NTTThresholdLimbs()`, au 1er pas : `s.bump.Discard()`, `s.bump = nil`, `eng.PurgeLargePools()`, `runtime.GC()`, `debug.FreeOSMemory()`, puis `eng.SqrNTT` séquentiel dans `s.t1`/`s.t2`.
  - **NTT finale (`i == 0`)** : extraire les opérandes hors arène, exécuter `s.releaseArenaBeforeGiantFinal(eng)` (`clearStateAliases` + `s.arena = nil` + `Discard` bump + `PurgeLargePools` + `runtime.GC()` + `debug.FreeOSMemory()`), activer `compact := opts.MemoryLimitBytes > 0 && opts.MemoryLimitBytes < CompactNTTMemoryThreshold`, puis appeler `eng.MulNTTFinal(..., freeX, freeY, compact)` (ou `eng.SqrNTT`, qui n'utilise qu'un seul tampon $N$).

#### Algorithme `matrix` (Exponentiation matricielle symétrique) sur `arith.Nat`
- **Matrice exacte et cas limites** : $Q^{n-1} = \begin{pmatrix} F(n) & F(n-1) \\ F(n-1) & F(n-2) \end{pmatrix}$. Cas limites : `n == 0` → `(F=0, L=2)` avant `n-1` ; `n == 1` → `exponent = 0`, `res = I` → `(F=1, L=1)`.
- **Bit final `isLast`** :
  - `fib` seul : `multiplyFinalMatrixEntry` (**2 produits** : `a1*a2 + b1*c2`) + vol zéro-copie de `state.res.a.abs` (`state.res.a.abs = nil`).
  - `lucas` / `pair` : **3 produits symétriques** (`p1 = a1*a2`, `p2 = b1*b2`, `p3 = d1*d2`) donnant `F(n) = p1 + p2`, `F(n-1) = p1 - p3` (sans calculer `res.c`/`res.d`), puis $L(n) = F(n) + 2F(n-1)$ en une passe ; vol zéro-copie de `F(n)` pour `pair`.
- **Type interne `signedNat`, court-circuit FibSym et anti-aliasing** :
  - `type signedNat struct { neg bool; abs arith.Nat }` (~60 LOC, normalisé `len(abs) == 0 => !neg`, `Reset` conserve `cap(abs)` via `abs[:0]`) pour les 4 entrées de matrice et les temporaires Strassen (`s1..s8, p1..p7, t1..t2`), permettant les intermédiaires négatifs de Strassen-Winograd et matrices signées arbitraires (Fermat + NTT avec restauration du signe).
  - **Zéro coût de signe sur le chemin chaud $Q^{n-1}$** : `isFibSymMatrix` (`!neg`, $b=c$, $a-d=b$) active `multiplyMatrixFibSymmetric` (3 produits), `squareFibPowerMatrix` (2 carrés avec `knownFibDet = -1` à `stepIdx == 0`, `+1` à `stepIdx >= 1`) et `multiplyFinalMatrixEntry` (2 produits) directement sur `.abs` (`arith.Nat`). `multiplyMatrixStrassen` (skip `P1` si `S2==0 || S6==0`) et `multiplyMatrix2x2` restent pleinement supportés et testés.
  - **Copie obligatoire pour `dest.c`** : copier dans le tampon indépendant de `dest.c.abs` (`copyInto`), jamais d'assignation directe `dest.c.abs = dest.b.abs`.
- **Partage Fermat, fenêtre `(1M, 4M]` et anti-bloat** :
  - Utilise `eng.NewFermatPlan` + `arith.NewLocalFFTCache` (stack `[14]`, via `cache.Get(ctx, x)`) + `eng.AcquireBump(arith.EstimateTransformBumpCapacity(targetLimbs))` pour les produits matriciels, et **`plan.SqrInverseInPlace`** sur les carrés `squareTwoMatrixElementsFFT`/`squareThreeMatrixElementsFFT` (propriété exclusive des transformées sans cache global).
  - Passage explicite de `compactNTT bool` dans `matrixState` (suppression du hack `context.WithValue`), libération `fftBump.Discard()` + `PurgeLargePools()` + `GC/FreeOSMemory` dès l'entrée NTT.
  - Fenêtre anti-contention `(1M, 4M]` asymétrique : `shouldParallelizeMatrix(opts, minOpBits, maxOpBits)` bascule dans `(1M, 4M]` uniquement quand **`minOpBits > opts.FFTThreshold`** ; `squareFibPowerMatrix` passe `(matBits, matBits)` et n'entre en FFT que si `b` et `d` dépassent `FFTThreshold`.
  - Anti-bloat `matrixPool` : rejeter l'état si une entrée/temp dépasse `MaxPooledBitLen` (`50_000_000` bits) en bits actifs **ou** en capacité retenue (`cap(abs) > MaxPooledBitLen/64 = 781_250` limbs), et relâcher `fftBump` si `Cap() > maxCachedArenaLimbs`.

#### Streaming `StreamRange` et `StreamIndices`
- **`StreamRange(ctx, start, end, opts, emit)`** :
  - `fib` = `F(n)` pour `fib`/`pair` (`nil` pour `lucas`), `lucas` = `L(n)` pour `lucas`/`pair` (`nil` pour `fib`). `emit == nil` autorisé ; erreur `emit` retournée sans emballage ; `start > end` → erreur.
  - **Contrat de durée de vie strict** : les slices passés à `emit` aliasent les tampons roulants internes, sont en lecture seule et **valides uniquement pendant l'appel `emit`** (appeler `.Clone()` pour conserver).
  - **Budget 32/64b sans dépassement** : calculer en `uint64` saturant `limbsEnd := uint64(BitsFor(end)/64) + 1`, `capLimbsU64 := max(satAdd(limbsEnd, 2), 4)` (`+2` limbs couvrent $L(\text{end})$), `bufCount := 2` (`fib`/`lucas`) ou `4` (`pair`), `rollingBytes := satMul(capLimbsU64, bufCount*8)` ; rejeter par `MemoryError` si `rollingBytes > AddressableHeapBytes`, `rollingBytes > opts.MemoryLimitBytes`, ou `capLimbsU64 > math.MaxInt` **avant** cast `int`.
  - **Zéro alloc/terme** : 2 ou 4 tampons `Nat` pré-alloués à `capLimbs`, addition `arith.Add` in-place, boucle sans wrap (`for k := start; ; k++ { ...; if k == end { break } }`), contrôle `ctx.Err()` tous les `1024` termes.
  - **Seed `start > 0`** : `calculateFibConsecutivePair(ctx, start, opts)` encapsulé dans `GCController`, calculant $(sa, sc)$ au bit `i == 0` dans des `Nat` détachés hors arène (avec `releaseArenaBeforeGiantFinal` en NTT) → $(F(s), F(s+1))$, puis pour `lucas`/`pair` : $L(s) = 2F(s+1) - F(s)$ et $L(s+1) = 2F(s) + F(s+1)$.
- **`StreamIndices(ctx, indices, opts, emit)`** :
  - Unifié pour `fib`, `lucas` **et `pair`** via `indexCursor` (doublons `target == lastK` en $O(1)$, avance additive in-place pour `0 < target - lastK <= 64`, 2 tampons `fib`/`lucas` ou 4 tampons `pair`).
  - Pré-vérification `CanCalculate(maxN, opts.MemoryLimitBytes)` + `defer eng.ReserveLargeCap(maxNLimbs)()`.
  - Si `isNextIndexNearby` (`indices[i+1] > target && indices[i+1]-target <= 64 && target < math.MaxUint64`), amorce via `calculateFibConsecutivePair(target)` ; sinon `r.Calculate(ctx, target, opts, nil)` (respecte `opts.Algo` et ne paie qu'un produit final). `GCController` s'applique par calcul lourd, pas sur toute la boucle.

#### `Arena`, budget mémoire et `GCController`
- **`Arena` et `ArenaSizingForN`** : divise toujours par **`64.0`** (limbs `uint64` fixes même sur `386`) : `limbsNeeded = int(BitsFor(n)/64.0) + 1`, `slotLimbs = limbsNeeded/2 + limbsNeeded/32 + 512`, `totalLimbs = 5 * slotLimbs` (`~2,66×`). `MaxReasonableLimbs = 1 << (bits.UintSize - 4)` reste borné par la largeur d'`int`. Seuil unifié d'allocation d'arène : **`n <= 1000`**. `Arena.Alloc(limbs)` découpe en slice 3-index `buf[off:off+limbs:off+limbs][:0]` (repli heap, `limbs <= 0` → `nil`). Bornes de rétention (limbs 64b) : `maxCachedArenaLimbs = 4_000_000` (32 MiB, vérifiant aussi `bump.Cap() <= maxCachedArenaLimbs`), `maxArenaPoolLimbs = 50_000_000` (400 MiB, lâche `bump` conjointement), `MaxPooledBitLen = 50_000_000` bits.
- **`EstimateMemory(n)`** : conserve **bit-pour-bit la formule à 2 régimes incluant `CacheBytes` (`min(48×, 512 MiB)`)** afin de préserver la borne supérieure de sécurité sur `MatrixExp/10M` (`141 MiB` mesurés vs `124 MiB` sans `CacheBytes`), couvrir `nttPlanCache`/`localFFTCache`/`-algo all` et garder la parité ratifiée (`F(10B) == 16_973_106_240 B`, `F(100B) ≈ 37,510 GiB <= 40 GiB` Compact). Exporte `GrowthFactor = 0.6942419136306174`, `NTTBudgetKneeBytes = 1536 << 20` (testé égal à `arith.DefaultNTTThresholdLimbs * 8`), `AddressableHeapBytes = 1 << (32 + (bits.UintSize-32)/2)` (`256 TiB` 64b / `4 GiB` 32b), `IsAddressable`, `CanCalculate`, `ParseMemoryLimit` (`K/M/G/T`, saturation `MaxUint64`, wrapping `strconv.ErrSyntax`/`ErrRange`), `FormatBytes`, `FormatMemoryEstimate`, `EstimateFIBCBytes`, **`EstimateLUCCBytes`** (`L(0) = 32 B` contre `24 B` pour `F(0)`), `EstimateFIBCRangeBytes`. Zéro syscall OS dans `internal/fib`.
- **`GCController`** : conserve l'unique refcount process-wide justifié (`gcGlobalMu`, `gcActiveDepth`, `gcSavedPercent`, `gcSavedMemLimit`, `gcAppliedLimit`, `gcAggressivePending`), allowlisté dans `invariants_test.go`. API publique réduite à **`NewGCController(mode GCMode, n uint64, logger *slog.Logger)`** et **`WithGC(fn func() error) error`** (`begin`/`end` non exportés → immunité panic-safe aux fuites `GOGC = -1`). Invariants conservés : `GCAutoThreshold = 1_000_000`, `GOMEMLIMIT` utilisateur préservé (`!= math.MaxInt64`), élévation monotone `safeLimit = max(3*sysBytes, 2*EstimateMemory(n).TotalBytes)` avec saturation sans G115, `runtime/metrics` exclusivement (`runtime.ReadMemStats` banni par AST), debug conditionné à `logger.Enabled(ctx, slog.LevelDebug)`, `runtime.GC()` final uniquement si `gcAggressivePending`.

---

### 5.3 `internal/fibc` — Codecs binaires `"FIBC"`/`"LUCC"` v1, Merkle et `sci` $O(1)$

- **API publique 100 % `[]uint64` et zéro `sync.Pool` global** :
  - Expose uniquement des opérations `[]uint64` (`WriteLimbs`, `WriteLucasLimbs`, `ReadLimbs`, `ReadFrame`, `ReadLucasLimbs`, `ReadLucasFrame`, `StreamWriter.WriteLimbs/WriteLucasLimbs`, `LimbsBitLen`, `LimbsCount`, `ExtractBoundaryLimbs`, `BoundarySHA256`, `LucasBoundarySHA256`, `ReduceModPrimes`, `StreamFrameAndHash`, `StreamLucasFrameAndHash`, `StreamPairFramesAndHash`, `InspectSingleFrame`, `InspectSingleLucasFrame`, `InspectStream`, `InspectMixedFrameStreamWithMerkle`, `FormatScientific61`, `FormatScientific`, `AppendScientific`) — zéro `*big.Int`/`[]big.Word` en API publique, zéro fichier `limbs_32/64`.
  - **Trim défensif** des limbs de poids fort nuls sur chaque point d'entrée.
  - Suppression des 2 `sync.Pool` globaux : `WriteLimbs`/`WriteLucasLimbs` utilisent un tampon stack `[32768]byte` (`<= 4096` limbs, `0 alloc`) et `make([]byte, 256*1024)` au-delà, encodage déroulé `4×` via `binary.LittleEndian.PutUint64` ; `StreamWriter` conserve un `bufio.Writer` de `256 KiB` + tampon struct `[32768]byte` (`0 alloc/trame`, `0` global).
- **Contrat wire `"FIBC"` v1 & `"LUCC"` v1 et sentinelles unifiées** :
  - En-tête 24 B LE : `[0:4]` `"FIBC"`/`"LUCC"`, `[4:8]` `uint32(1)`, `[8:16]` `N (uint64)`, `[16:24]` `Bitlen (uint64)`, payload = `L` `uint64` LE (`L = 0` si `bitlen == 0`, sinon `(bitlen-1)/64 + 1`), `ExpectedByteLen = 24 + 8*L`.
  - Invariants stricts : `"FIBC"` impose `bitlen == 0 <=> N == 0` et `bitlen <= MaxBitlen (1 << 61)` ; `"LUCC"` impose `1 <= bitlen <= MaxBitlen` (`L(0) = 2 -> bitlen = 2`). Si `L > 0`, `topLimb != 0` et `64*(L-1) + bits.Len64(topLimb) == bitlen`.
  - Taxonomie d'erreurs unifiée : `ErrInvalidFormat`, `ErrTrailingBytes` (**enveloppant `ErrInvalidFormat`** via `fmt.Errorf("%w: trailing bytes after frame", ErrInvalidFormat)`), `ErrReadIO`. Flux vide sur `Inspect*Stream`, troncature (`io.EOF` partiel / `io.ErrUnexpectedEOF`) et `r == nil` retournent uniformément `ErrInvalidFormat` ; erreur I/O sous-jacente → `ErrReadIO` ; `assertEOF` via `io.ReadFull(r, extra[:1])`.
  - `InspectMixedFrameStreamWithMerkle` reste agnostique et $O(1)$ RAM (chunks `512` puis `16_384` limbs = `128 KiB`).
- **`BoundarySHA256` & `LucasBoundarySHA256`** :
  - Payload exact : `domain` brut sans préfixe de longueur (`"FIBTITAN-BOUNDARY-V1"` ou `"FIBTITAN-LUCAS-BOUNDARY-V1"`) `|| u64_le(n) || u64_le(bitlen) || u64_le(limbs) || u64_le(len(low)) || low[...] || u64_le(len(top)) || top[...]`, encodé en 64 hex minuscules.
  - Pour `limbs == 0` (`F(0)`), `ExtractBoundaryLimbs` retourne impérativement des tranches **non-nil vides `[]uint64{}`** (évite `null` en JSON). Invariants de recouvrement (fenêtre `BoundaryLimbWindow = 8`) : `0 < L <= 8` → `LowLimbs == TopLimbs` ; `8 < L < 16` → `LowLimbs[8-overlap:] == TopLimbs[:overlap]` avec `overlap = 16 - L`.
- **Merkle RFC 6962** :
  - Feuille = `SHA256("FIBTITAN-MERKLE-LEAF-V1" || u64_le(chunkIdx) || u64_le(len(chunk)) || chunk)` ; nœud = `SHA256("FIBTITAN-MERKLE-NODE-V1" || left[32] || right[32])`.
  - `MerkleBuilder` : pile `[64][32]byte` (`2 KiB`) + tampon de staging alloué paresseusement `<= chunkBytes` (puissance de 2 dans `[1 MiB, 64 MiB]`). `Sum()` est **non-mutant** (copie locale de `stack`/`count`) ; flux vide (`count == 0`) → `sha256.Sum256(nil)` ; promotion droite par fold LSB→MSB (anti-CVE-2012-2459).
  - Preuves et utilitaires : `BuildMerkleProof(r io.Reader, ...)` / `VerifyMerkleProof(chunkData, proof, expectedRoot)` (impose `ChunkLen == ChunkBytes` sur tout chunk non final et `subtle.ConstantTimeCompare`), `ComputeLimbsMerkleRoot`, `ComputeFileMerkleRoot` (`filepath.Abs` + `os.OpenRoot`).
- **`ReduceModPrimes(limbs []uint64, primes []uint64)`** :
  - Rejette `p < 2` (`ErrInvalidFormat`), retourne `[]uint64{}` non-nil si `len(primes) == 0`.
  - Active Montgomery 64 bits entrelacé 2-way (`montMul63`, 0 `DIVQ`) **uniquement** pour `p` impair `∈ [2^62, 2^63)` ; repli automatique `bits.Div64(acc, limb, p)` pour tous les autres `p >= 2` (pairs, `< 2^62`, `>= 2^63`). Streaming LSB→MSB par chunks `512`/`16_384` limbs avec `chunkStepFull = R^16384 mod p`. Parallélisé dès `len(limbs) >= 65_536 && len(primes) > 1` sur `min(len(primes), runtime.GOMAXPROCS(0))` workers (stateless, 0 dépendance à `arith.Engine`).
- **Notation scientifique $O(1)$ (`sci61` & Stage 2)** :
  - Tableau littéral statique `[35]u128{...}` pour `pow10U128` (zéro initialisation au démarrage).
  - **Double contrat strict vs clampé** :
    - `FormatScientific61(bitlen, topLimbs, exactIn, precision) (string, error)` (pour `cert`) : **rejet strict** si `precision ∉ [1, 34]` (`ErrInvalidPrecision`) ou `bitlen > 2^61` (`ErrInvalidTopLimbs`), `0 -> "0"` (exige `len(topLimbs) == 0`), 0 `math/big`.
    - `FormatScientific(limbs, precision) (numDigits int64, sci string)` / `AppendScientific(dst, limbs, precision)` (pour `cli`) : **clamping** (`< 1 -> 7`, `> 34 -> 34`), `0 -> (1, "0")`, `0 allocs/op` en Stage 1 (`bf768`, half-to-even), `numDigits` = **nombre de chiffres avant retenue d'arrondi** (ex. `99_999_999` à `P=7` → `numDigits=8`, `sci="1.000000e+08"`), exposant paddé sur au moins 2 chiffres (`e+00..e+09`, puis `e+10`).
  - **Repli interne privé Stage 2 (`appendSciExactBinary`)** : seul site autorisé à importer `math/big` dans `internal/fibc` (sur straddle décimal exact non résolu par `topLimbs` ou `bitlen > 2^61`), utilisant un helper portable `limbsToBigInt([]uint64)` compatible `GOARCH=386` sans fichiers `_32`/`_64`.

---

### 5.4 `internal/cert` — Oracle cryptographique et `TitanCertificate` v1/v1.1/v1.2

Fusionne `CPU/internal/oracle` et la logique métier de `CPU/internal/cli/cert*.go`, en réutilisant `internal/fibc` pour éliminer toute duplication (`MaxBitlen`, `BoundaryLimbWindow`, `LimbsCount`, `BoundarySHA256`, `LucasBoundarySHA256`, `ValidateMerkleChunkBytes`, `FormatScientific61`).

- **Oracle arithmétique pur** :
  - `ExactBitlen` (`0->0, 1..2->1, 3->2`, puis 128b) et `ExactBitlenLucas` (`0->2`, puis 128b), bornés par `MaxSupportedIndex = 2_500_000_000_000_000_000`.
  - `IsPrime64` (Sinclair-7 : `{2, 325, 9375, 28178, 450775, 9780504, 1795265022}`) sur `mont64` complet (carry complet jusqu'à `2^64-1`, distinct de `montMul63` de `fibc`), 42 `ForbiddenPrimes`, `DrawChallengePrimes` (`crypto/rand`, `16..32` premiers dans `[2^62, 2^63)`).
  - `FastDoublingModUint64`, `FastDoublingLucasModUint64`, `CheckCassiniModM1`, **`CheckPellIdentityMod`**.
  - Binet 832 bits en `math/big.Float` (exact si `skipped == 0`, encadrement `±2^-120` sinon) : les 3 constantes (`ln2`, `log2Phi`, `halfLog2Five`) sont mémoïsées en lecture seule via `sync.OnceValue` retournant une struct immuable jamais mutée (zéro `sync.Once` + globales mutables).
- **Schéma JSON `TitanCertificate` et séparation stricte** :
  - Versions et domaines : `VersionV1` (`"titancert-v1"` / `"FIBTITAN-CERT-V1"`), `VersionV11` (`"titancert-v1.1"` / `"FIBTITAN-CERT-V1.1"`), **`VersionV12`** (`"titancert-v1.2"` / **`"FIBTITAN-CERT-V1.2"`**), `ProtocolVersion = 4`.
  - Plafonds : **`MaxJSONBytes = 4096`** (`v1`, `v1.1`, `v1.2 lucas`), **`MaxPairJSONBytes = 6144`** (`v1.2 pair`, nécessaire à 32 défis), `MaxFileBytes = 65536`.
  - `MarshalJSON` custom (`lucasWire` vs `fullWire`) : en `v1`/`v1.1`/`v1.2 pair`, `bitlen` et `limbs` n'ont **pas** `omitempty` (préserve `"bitlen":0,"limbs":0` pour `F(0)`) ; en `v1.2 lucas`, les 9 clés Fibonacci (`bitlen`, `limbs`, `fibc_sha256`, `boundary_sha256`, `low_limbs`, `top_limbs`, `sci`, `residues`, `merkle_root_sha256`) ne sont jamais émises et sont rejetées à l'unmarshal ; en `v1`/`v1.1`, les 11 clés v1.2 sont rejetées.
  - `UnmarshalJSON` / `DecodeJSON` : contrôle sur map JSON brute (`validateRawJSONKeys`) + `DisallowUnknownFields()` + plafond `MaxFileBytes` + rejet de tout token JSON résiduel. `EncodeJSON(c *TitanCertificate) ([]byte, error)` valide le plafond compact via `MarshalJSON` puis retourne le JSON indenté + `\n`.
- **Transcript canonique exact de `ComputeSHA256`** :
  - Encodages : `u64` = 8 B LE ; `str(s)` = `u64_le(len(s)) || bytes(s)` ; `bool` = `0x01`/`0x00` ; `u64slice(xs)` = `u64_le(len(xs)) || u64_le(x_i)...`.
  - Préfixe domaine brut (sans préfixe de longueur) : `"FIBTITAN-CERT-V1"` / `"FIBTITAN-CERT-V1.1"` / `"FIBTITAN-CERT-V1.2"`.
  - **17 champs de base** (`v1`, `v1.1`, `v1.2`) dans cet ordre exact : `str(CertVersion)`, `u64(ProtocolVersion)`, `str(Engine)`, `str(Regime)`, `u64(N)`, `u64(Bitlen)`, `u64(Limbs)`, `str(FIBCSHA256)`, `str(BoundarySHA256)`, `u64slice(LowLimbs)`, `u64slice(TopLimbs)`, `str(Sci)`, **`str(strconv.Itoa(SciPrecision))`** *(chaîne ASCII, pas `u64`)*, `bool(ParentCassiniOK)`, `bool(StepModOK)`, `u64slice(ChallengePrimes)`, `u64slice(Residues)`. *(En `v1.2 lucas`, les champs Fib sont tout de même hachés à leur valeur zéro/vide.)*
  - **6 champs `v1.1`/`v1.2`** (**Merkle avant les 4 stats**, inverse de l'ordre struct) : `u64(MerkleChunkBytes)`, `str(MerkleRootSHA256)`, `u64(*PeakDiskBytes)`, `u64(*RAMPeakBytes)`, `u64(*ElapsedMS)`, `u64(*LocalCUCost)` (les 4 pointeurs sont **obligatoires** non-nil en `v1.1`/`v1.2`).
  - **11 champs `v1.2`** : `str(Sequence)`, `u64(LucasBitlen)`, `u64(LucasLimbs)`, `str(LUCCSHA256)`, `str(LucasBoundarySHA256)`, `u64slice(LucasLowLimbs)`, `u64slice(LucasTopLimbs)`, `str(LucasSci)`, `u64slice(LucasResidues)`, `str(LucasMerkleRootSHA256)`, `bool(LucasIdentityOK != nil && *LucasIdentityOK)`.
  - **Exclus** : `CertSHA256`, `Ed25519Pubkey`, `Ed25519Sig`. Paires fail-closed tout-ou-rien : `(Ed25519Pubkey, Ed25519Sig)` (64/128 hex minuscules) et Merkle (`MerkleChunkBytes` ↔ racine(s) attendue(s) selon version/séquence).
- **Signature/vérification Ed25519** :
  - Message signé = **79 octets bruts** : `"FIBTITAN-SIG-V1"` (15 B) `|| pubkey(32 B)` `|| cert_sha256(32 B)` (jamais hex ; interdit sur `v1`).
  - Lecture sécurisée `filepath.Abs` + `os.OpenRoot` (fichier régulier `<= 512 B`, POSIX `mode & 0077 == 0` sur clé privée) : 4 formats privés (32 B bruts, 64 B bruts avec vérif constant-time `NewKeyFromSeed(raw[:32]) == raw` et repli hex 64 sans `\n`, 64 hex trimmed, 128 hex trimmed + cohérence seed/pub) et 2 formats publics (32 B bruts, 64 hex trimmed).
- **Pipeline `Build`, `Verify`, `VerifyFile`, `Compare` et frontière d'écriture atomique** :
  - **Séparation sans duplication avec `internal/cli`** : `cert.Build(cfg BuildConfig) (*TitanCertificate, error)` accepte un `BinOut io.Writer` optionnel (`nil` hors `-format bin -o`) et **n'écrit aucun fichier sur disque** ; `internal/cli` possède l'unique `writeAtomicFile` (passe le `*os.File` temporaire de `-o` à `cert.Build` pour le streaming 1 passe, et écrit atomiquement la sortie de `cert.EncodeJSON` dans `-cert-out`).
  - **Ordre strict fail-closed dans `Build`** : (1) validation entrées + chargement `SignKeyPath`, (2) `ExactBitlen`/`ExactBitlenLucas` + `ExtractBoundaryLimbs` + `sci`, (3) **vérification complète des témoins `M1`, `M2`, Cassini, Pell et défis premiers AVANT d'écrire le moindre octet dans `BinOut`**, (4) streaming 1 passe vers `BinOut` + SHA-256 + Merkle, (5) `Seal` (`ComputeSHA256`) + `SignEd25519`. En cas d'erreur aux étapes 1–5, `cli.writeAtomicFile` supprime le fichier temporaire avant tout `Rename`.
  - **Champs télémétrie** : `Engine` = `"fibcalc-fast"` | `"fibcalc-matrix"` | `"fibcalc"` (si vide), `Regime = "CPU"`, `RAMPeakBytes` = snapshot non-STW `runtime/metrics` `/memory/classes/total:bytes` (`0` si `Kind != KindUint64`), `PeakDiskBytes = &0`, `LocalCUCost = &0`, `ElapsedMS = max(0, duration.Milliseconds())` (4 pointeurs toujours non-nil).
  - **`Verify(c *TitanCertificate, opts VerifyOptions) error`** : point d'entrée unifié `v1`/`v1.1`/`v1.2`, 1 seule passe `ComputeSHA256` + Ed25519, incluant la vérification de `Sci`/`LucasSci` via `fibc.FormatScientific61`.
  - **`VerifyFile(cfg VerifyFileConfig) (*VerifyResult, error)`** : ouverture via `filepath.Abs` + `os.OpenRoot`, **auto-détection stricte par les 4 magic bytes** (`"FIBC"` ou `"LUCC"` rejoués par `io.MultiReader` → `VERIFIED_END_TO_END`, sinon JSON `<= 64 KiB` → `CERT_CONSISTENT_NOT_E2E_PROOF`, jamais par extension). **1 seule passe Merkle** (suppression du double hachage sur mono-trame : la racine de la 1re trame est le `Sum()` de `wholeMB` à sa frontière ; un 2e `MerkleBuilder` indépendant ne démarre que si une 2e trame `LUCC` arrive en `pair`). Flux mixtes `pair` : mono-paire (`count == 2`, strictement `FIBC(N)` suivi de `LUCC(N)`, Pell mod tous moduli) et multi-termes (`count > 2` pair issu de `-list`/`-range -sequence pair`, alternance stricte `(FIBC(N_i), LUCC(N_i))` + Pell par paire ; rejet de `LUCC` avant `FIBC` et des flux impairs). `VerifyResult` conserve `ChallengePrimes`, `Residues` (tranche `[2:]` hors `M1`/`M2` pour `fib`/`pair`, `nil` pour `lucas`) et **`LucasResidues`** (tranche `[2:]` hors `M1`/`M2` pour `lucas`/`pair`, `nil` pour `fib`).
  - **`Compare(a, b)` & `CompareResult(vr, ext)`** : fail-closed cross-sequence, interdit sur flux multi-termes (`Items != 1` en `fib`/`lucas` ou `Items != 2` en `pair`), ignore `Engine`/`Regime`/`ElapsedMS`/`RAMPeakBytes`/`CertSHA256`/`Ed25519*`, vérifie `M1`/`M2` + intersection `SharedChallengePrimes`, émet les noms canoniques `Diff.Field`. `CompareResult` construit un certificat synthétique (`Engine: vr.TargetKind + "-stream"`, `Regime: strings.ToUpper(vr.TargetKind)`, `Sci`/`LucasSci` reformatés à `ext.SciPrecision` via `FormatScientific61`, et `ChallengePrimes`, `Residues`, `LucasResidues` repris de `VerifyResult` selon la séquence afin de satisfaire l'invariant `len(ChallengePrimes) == len(Residues)` / `len(LucasResidues)` exigé par `Compare`). Le formatage texte des rapports (`WriteVerifyReport`/`WriteCompareReport`) vit dans `internal/cli`.

---

### 5.5 `internal/cli` — Interface ligne de commande, orchestration et diagnostic

Absorbe `app`, `config`, `orchestration`, `cli`, `format`, `metrics`, `ui`, `clock`, `apperrors` en un seul package organisé par fichier (`config.go`, `thresholds.go`, `preflight_*.go`, `run.go`, `display.go`, `progress.go`, `errors.go`, `atomicfile.go`, `profiling.go`, `clock_*.go`).

#### Surface normative des flags et `FIBCALC_*` (Choix 1)
- **37 noms enregistrés sur `FlagSet` (= 32 options dont 5 avec alias) + 2 hors-`FlagSet`** :
  - **Calcul (9)** : `-n` (`uint` strict base-10 : rejette `+`/`-`/`010`/`0x`/`_`/espaces ; défaut `100_000_000`), `-algo` (`all`|`fast`|`matrix`, défaut `all`, minuscules), `-sequence` (`fib`|`lucas`|`pair`, défaut `fib`), `-timeout` (`> 0`, défaut `5m`), `-threshold` (`0` auto, `-1` désactivé, `< -1` rejeté), `-fft-threshold` (`0` auto, `-1` désactivé, `< -1` rejeté), `-strassen-threshold` (`0` auto, `< 0` rejeté — `-1` rejeté), `-memory-limit` (`<uint>[K|M|G|T]`, validé sur tous les modes), `-gc-control` (`auto`|`aggressive`|`disabled`, défaut `auto`).
  - **Liste/Plage (2)** : `-list` (`N` | `A..B` | `n1,n2,...` uniques base-10), `-range` (`A..B`, `A <= B`).
  - **Sortie/UI (9 options + 5 alias = 14 noms)** : `-format` (`none`|`bin`|`sci`, défaut `none`), `-precision` (`1..34`, défaut `7`), `-o`/`-output`, `-c`/`-calculate`, `-v`/`-verbose`, `-d`/`-details`, `-q`/`-quiet`, `-machine`, `-progress-stderr`.
  - **Diagnostic (3)** : `-log-level` (`off`|`error`|`warn`|`warning`|`info`|`debug`, défaut `off`), `-cpuprofile`, `-memprofile`.
  - **Crypto (9)** : `-cert-out`, `-merkle-chunk` (`""`|`0` ou puissance de 2 dans `[1M, 64M]`, unités bytes/`M`/`MiB`, défaut implicite `16M` dès que `-cert-out`/`-compare-cert`/`-merkle-root` est actif sans `-merkle-chunk` explicite), `-challenge-primes` (`16..32`, défaut `16`), `-sign-key`, `-verify`, `-merkle-root` (64 hex minuscules), `-verify-pubkey`, `-require-ed25519`, `-compare-cert`.
  - **Hors-`FlagSet` (affichés dans `Usage`)** : `--version`/`-version`/`-V` (scanné avant `--`, `stdout`, exit `0`), `-h`/`-help`/`--help` (`flag.ErrHelp`, `stderr`, exit `0`).
- **Explicitement supprimés (rejetés en exit `4` `ERR_USAGE`)** : 7 flags (`-tui`, `-tui-theme`, `-calibrate`, `-auto-calibrate`, `-calibration-profile`, `-profile-max-age`, `-completion`), valeur `-algo fft`, build tag `-tags gmp`, et 6 variables d'environnement (`FIBCALC_{TUI,TUI_THEME,CALIBRATE,AUTO_CALIBRATE,CALIBRATION_PROFILE,PROFILE_MAX_AGE}`).
- **21 variables `FIBCALC_*` retenues** (aucun flag crypto/pprof exposé en env ; priorité `CLI > env > défaut`, booléens `true`/`1`/`yes` et `false`/`0`/`no`, valeur malformée = `ConfigError` agrégée par `errors.Join` ; arguments positionnels rejetés avec indice `-n <arg>` si numérique ; `TestEnvOverridesIntegrity` obligatoire) : `FIBCALC_{N,THRESHOLD,FFT_THRESHOLD,STRASSEN_THRESHOLD,PRECISION,TIMEOUT,ALGO,SEQUENCE,FORMAT,LIST,RANGE,OUTPUT,MEMORY_LIMIT,GC_CONTROL,LOG_LEVEL,VERBOSE,DETAILS,QUIET,MACHINE_OUTPUT,PROGRESS_STDERR,CALCULATE}`.
- **Validations croisées (`Validate` scindé en `validateCore`, `validateThresholds`, `validateList`, `validateCrypto`, chacun `gocyclo <= 12`)** :
  1. `-list` et `-range` mutuellement exclusifs (et rejet de tout mélange `..`/`,`, d'entrée vide ou de doublon dans `-list`).
  2. `-list` / `-range` incompatibles avec `-cert-out` et `-compare-cert`.
  3. `-sign-key` exige `-cert-out` ou `-compare-cert`.
  4. `-verify-pubkey` et `-require-ed25519` exigent `-verify` ou `-compare-cert`.
  5. `-merkle-root` exige `-verify`.
  6. `-verify` incompatible avec `-cert-out`, `-sign-key`, `-list`, `-range`, `-o`/`-output` (compatible avec `-compare-cert`, `-merkle-chunk`, `-merkle-root`, `-challenge-primes`, `-verify-pubkey`, `-require-ed25519`, `-precision`, `-q`, `-machine`, `-log-level`, `-cpuprofile`, `-memprofile`).
  7. `ChallengePrimesExplicit` (comme `PrecisionExplicit`) rejette `-challenge-primes 0` explicite.

#### Seuils adaptatifs `ApplyAdaptiveThresholds`
`hardware.go` et l'import `x/sys/cpu` dans `internal/cli` sont supprimés. Résolution pure sur `numCPU := max(runtime.GOMAXPROCS(0), 1)` lorsque la valeur vaut `0` :
- `Threshold` : `numCPU <= 1` → `0` (séquentiel garanti par `eng.Workers() <= 1`), `2..16` → `16_384`, `> 16` → `32_768` (préserve ANOM-07/PERF-05 sur 24T ; noter l'écart intentionnel avec `BenchmarkFibonacci` qui fixe `16_384`).
- `FFTThreshold` : **`220_000` sur 32 bits ET 64 bits** (`Nat = []uint64` est 64 bits partout).
- `StrassenThreshold` : `numCPU >= 4` → `1_024`, sinon `2_048`.

#### Matrice normative `stdout` / `stderr` / `-o`
`rawStdout := OutputFile == "" && (Format == "bin" || Format == "sci")` ; `silentUI := Quiet || rawStdout`.
- **Mode simple** :
  - `none` + `-o=""` + `!q` : bannière + progression (sauf `-machine`/`-progress-stderr`) + tableau + `Result binary size` + (`-d` : analyse + indicateurs $O(1)$) + (`-c`/`-v` : `sci` pour `F`/`L`/`pair`).
  - `none` + `-o=""` + `-q` : `sci\n` (ou `F\nL\n` pour `pair`) si `!FormatExplicit`, sinon **vide**.
  - `bin` + `-o=""` : trame brute `FIBC` / `LUCC` / `FIBC+LUCC` sur `stdout`, 0 bannière/newline.
  - `sci` + `-o=""` : `sci\n` (ou `F\nL\n`) sur `stdout`, 0 bannière.
  - `none` + `-o=path` : fichier = rapport texte métadonnées (`Bits`, `Digits`, `Scientific`, `F(n) ≈ ...` / `L(n) ≈ ...`) ; `stdout` = résumé + `✓ Result saved to:` si `!q`, ou `sci\n` si `-q && !FormatExplicit`, ou vide si `-q -format none`.
  - `bin` + `-o=path` : fichier = trame binaire brute ; `stdout` = résumé + `✓ Result saved to:` si `!q`, **vide** si `-q`.
  - `sci` + `-o=path` : fichier = `sci\n` (`F\nL\n`) ; `stdout` = résumé + `✓ Result saved to:` si `!q`, `sci\n` si `-q`.
- **Mode `-list`/`-range`** : `-o` avec `format=none` bascule automatiquement en `bin` (flux concaténé `FIBC`/`LUCC`/alterné `pair`) ; `format=none` sans `-o` = calcul pur (`emit=nil`) + résumé si `!q` ; `-algo all` exécute `fast` seul ; `-progress-stderr` n'est pas émis en liste.
- **Mode crypto (`-cert-out`, `-compare-cert`, `-verify`)** :
  - `-cert-out` + `-o` + `-format bin` : streaming 1 passe via `writeAtomicFile` passant le `*os.File` temporaire à `cert.Build`, suivi de `[worker] phase=cert step=1/1 elapsed=<ms>ms` sur `stderr` si `-progress-stderr && N >= 1_000_000`. En `-cert-out` + `-o` avec `-format none`/`sci`, `-o` est écrit séparément via `writeAtomicFile` et `cert.Build` reçoit `BinOut: nil`.
  - `-compare-cert` : `suppressStdout = rawStdout` (empêche `CERT_COMPARE:` de polluer `stdout` en `-format bin` ET en `-format sci`).
  - `-verify <path>` : auto-détection par 4 magic bytes, rapport sur `stdout` sauf `-q`, toute erreur (y compris fichier absent) → `ExitErrorMismatch = 3` + `ERR_VERIFY_FAILED`.

#### Orchestration `-algo all`, codes de sortie POSIX et `ERR_*`
- `-algo all` lance `[fast, matrix]` sous `errgroup.WithContext(ctx)` en partageant **une seule instance `*arith.Engine`** (`defer eng.Close()` après `Wait()`) et un `*fib.Runner` (zéro arène partagée entre goroutines).
- Copie la valeur `best` (plus petite `Duration` parmi `Err == nil`) avant tout tri ; en succès partiel (`>= 1` succès sans mismatch), exit `0`.
- `hasResultMismatch` compare `Fib` (`arith.Nat.Cmp`) et `Lucas` (`arith.Nat.Cmp`) entre tous les succès (partagée entre mode humain et `quiet`/`rawStdout`) ; mismatch → message sur `stderr`, exit `3`.
- `firstRootError` préfère la 1re erreur non-`context.Canceled` ; wrap dans `CalculationError` affichant `Diagnostic: n=...; parallel_bits=...; fft_bits=...; strassen_bits=...; mem_est=...` sur `stderr`.
- **Table complète POSIX ↔ `ERR_*`** (format `-machine` sur `stderr`, y compris sur échecs précoces avant `ParseConfig` via `HasMachineOutput(args)` scannant avant `--` + `FIBCALC_MACHINE_OUTPUT` : `[error] code=<CODE> exit=<N> msg=<message 1 ligne>\n`) :

| Code POSIX | Constante | Codes machine `ERR_*` | Causes |
|---|---|---|---|
| `0` | `ExitSuccess` | `OK` | Succès |
| `1` | `ExitErrorGeneric` | `ERR_RUNTIME_IO` | Erreur générique / I/O |
| `2` | `ExitErrorTimeout` | `ERR_TIMEOUT` | Dépassement `-timeout` |
| `3` | `ExitErrorMismatch` | `ERR_VERIFY_FAILED` | Mismatch `-algo all`, échec `-verify`/`-cert-out`/`-compare-cert` |
| `4` | `ExitErrorConfig` | `ERR_USAGE`, `ERR_PREFLIGHT_RAM`, **`ERR_PREFLIGHT_DISK`** | Flags/env/index non adressable (`ERR_USAGE`), budget RAM (`fib.MemoryError` avec `!Unaddressable` / parse `-memory-limit` → `ERR_PREFLIGHT_RAM`), espace disque insuffisant (`ERR_PREFLIGHT_DISK`) |
| `130` | `ExitErrorCanceled` | `ERR_CANCELED` | `SIGINT` / `SIGTERM` |

#### Preflight sans `gopsutil`, horloge, atomic I/O, profiling, `slog`, signaux et ANSI
- **Sondes preflight `0 unsafe`, `0 gopsutil`, `0 #nosec`** (injectées via `preflightProbes` sans variables globales pour tests `t.Parallel()` ; garder `fib.Options.MemoryLimitBytes == 0` quand `--memory-limit` est omis pour ne pas forcer NTT Compact) :
  - **Espace disque (`ERR_PREFLIGHT_DISK`)** : `windows.GetDiskFreeSpaceEx` (Windows), `unix.Statfs` dans des fichiers séparés `preflight_linux.go` et `preflight_darwin.go` (évite tout G115/`unconvert` sur `st.Bsize`), no-op sur autres OS. Espace requis estimé via `fib.EstimateFIBCBytes` (`fib`), `fib.EstimateLUCCBytes` (`lucas`), somme `FIBC + LUCC` (`pair`), `fib.EstimateFIBCRangeBytes` / somme par terme (`-list`/`-range` en `bin`), ou `4096 B` pour `-format none`/`sci` simple.
  - **RAM hôte sans `--memory-limit` (`ERR_PREFLIGHT_RAM`)** : Linux → `/proc/meminfo` (`MemAvailable`, repli `MemTotal`) via `os.OpenRoot("/proc")` (`< 50 µs`, 0 G304) ; Darwin → `unix.SysctlUint64("hw.memsize")` (`< 10 µs`) ; Windows → (a) `debug.SetMemoryLimit(-1)` (`GOMEMLIMIT`, `0 µs`), (b) aucun appel OS si `est.TotalBytes < 4 GiB` (`N < ~250M`, `0 µs`), (c) si `est.TotalBytes >= 4 GiB`, sonde paresseuse bornée (timeout `2s`, constantes littérales → `0 G204`, `0 noctx`) : `exec.CommandContext(ctx, "powershell.exe", "-NoProfile", "-NonInteractive", "-Command", "(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory")` (KiB libres, invariant de locale, dégradation gracieuse si indisponible).
- **Horloge `clockStamp` (`0 unsafe`, `0` global `origin`)** : `clock_windows.go` utilise `windows.GetSystemTimePreciseAsFileTime(&ft)` stocké en `uint64` (`bits.Mul64(now-s.ticks, uint64(time.Second)) / 10_000_000`, clamp `math.MaxInt64`, 0 cast signé/non-signé) ; `clock_other.go` utilise `time.Time` + `time.Since(s.t)`.
- **Unique `writeAtomicFile`** (dans `internal/cli/atomicfile.go`) : `os.MkdirAll(dir, 0o700)` → `os.CreateTemp(dir, ".fibcalc-out-*")` → `tmp.Chmod(0o600)` → `write(tmp)` → **`tmp.Sync()`** → `tmp.Close()` → `os.Rename(tmpName, path)` (nettoyage `defer os.Remove` en erreur, `0 G304`). Utilisé pour `-o` (y compris 1 passe avec `cert.Build`) et `-cert-out` (`cert.EncodeJSON`).
- **Profiling, `slog`, signaux, progression et palette ANSI locale** :
  - `-cpuprofile`/`-memprofile` via `createScopedFile(path)` (`filepath.Abs` → `os.OpenRoot(dir)` → `root.Create(base)`, `0 G304`, non fatal, `defer stop()` installé avant calcul, `runtime.GC()` avant `WriteHeapProfile`).
  - `slog` : `nil` si `off`, sinon sur `errWriter` (`TextHandler` normal, `JSONHandler` sans `slog.TimeKey` sous `-machine`), zéro `slog.SetDefault`.
  - Signaux : `signal.NotifyContext(ctx, syscall.SIGINT, syscall.SIGTERM)` posé une seule fois à la racine de `Run`.
  - Progression : `fib.ProgressFunc` vers canal léger ou `StderrProgressReporter` (`[worker] phase=<p> step=<s>/<t> elapsed=<ms>ms` dès `N >= 1_000_000`).
  - Palette ANSI : `type palette struct` locale (`newPalette(noColor bool)` honorant `NO_COLOR` même vide, `-q`, `-machine`), utilisée aussi dans `Usage` — zéro variable globale → tests CLI `t.Parallel()`.

---

## 6. Contraintes dures, qualité, qualification différentielle et ABBA

### Contraintes de build, dépendances et zéro suppression
- **Go toolchain** : `CPU_new/go.mod` déclare `module github.com/agbruneau/Fib/CPU` et `go 1.26.1` (sans directive `toolchain`).
- **Dépendances directes maximales** : `golang.org/x/sync`, `golang.org/x/sys` (+ `pgregory.net/rapid` en test). Zéro `bubbletea`/`lipgloss`/`bubbles`/`gopsutil`/`gmp`.
- **Checklist `0 #nosec` / `0 //nolint` / `0 unsafe` / `0 go:linkname` / `0 zmm` / `0 init()` métier / `0 ReadMemStats`** :
  - **G115** : buckets `int` binaires + `shlVU`/`shrVU` en `s int` + `k int` + retrait `memory_est.go` (`arith`) ; masques bornés `uint64(bits.Len64(x) & 0x7f)`, `uint(i) & 0x3f`, helpers `boundedChunkInt`/`boundedMerkleChunkInt`/`boundedBitlenInt64`/`boundedExp10ToNumDigits`, gardes `ProtocolVersion < 0` / `ms <= 0`, `uint(exp & 0x3fffffff)` (`fibc`/`cert`) ; saturation `uint64` avant cast `int` (`fib` `StreamRange`/`GCController`) ; `clockStamp` en `uint64` et `preflight_{linux,darwin}.go` séparés (`cli`).
  - **G304** : `filepath.Abs` + `os.OpenRoot` sur **chaque** accès fichier par chemin variable (`fibc.ComputeFileMerkleRoot`, `cert.LoadEd25519*`/`LoadAndVerifyFile`/`VerifyFile`, `cli.createScopedFile`, `/proc/meminfo`, `cmd/generate-golden`) ; `os.CreateTemp`+`Rename` dans `cli.writeAtomicFile`.
  - **G301/G306** : `0o700` sur répertoires, `0o600` sur fichiers temporaires.
  - **`golangci-lint` v2.15.0 strict (`0` exclusion en production)** : **retire le preset `common-false-positives`** (gardant `G304` et `G103` actifs), `gocyclo <= 15`, `gocognit <= 30`, `funlen <= 100 lines / 50 stmts`, `govet enable-all` (sauf `fieldalignment`), `gosec` (seule exclusion `G104`), `revive` sans exclusion stutter, `misspell: US`, `gofmt`. Seule exemption conservée : `_test\.go` (`gocyclo`, `gocognit`, `funlen`, `gosec`, `unparam`, `noctx`).
  - **`gosec` standalone (`scripts/check.ps1`, `scripts/check.sh` et `make security`)** : exécute directement **`go run $GOSEC -tags purego ./...`** (avec `GOSEC` requis dans `scripts/tools.env` côté `check.ps1` et `check.sh`), contournant le bug `missing function body` de `gosec` standalone sur les stubs ASM `.s` tout en auditant 100 % du code Go avec `G304` actif, tandis que `golangci-lint` v2.15.0 audite les builds natifs + ASM.
- **6 cibles de compilation vertes** : natif `windows/amd64`, `-tags purego -race`, `GOOS=linux GOARCH=386`, `GOOS=linux GOARCH=arm64`, `GOOS=windows GOARCH=arm64`, `GOOS=darwin GOARCH=arm64`.

### Portes de qualité locales autonomes (`scripts/check.ps1` et `scripts/check.sh`)
1. `go build ./...` et `go vet ./...`
2. `go test -race -shuffle=on -count=1 -coverprofile=... ./...` avec plancher **>= 90 %**
3. **`internal/arch_test.go`** (allowlist bijective 7 prod + 2 test) et **`internal/invariants_test.go`** 100 % autonome en pur Go (`go/ast`, `go/parser`, `go tool objdump`) avec **témoin négatif pour chaque garde** (`TestInvariantCheckersRejectViolations`) couvrant **11 vérifications** :
   1. `EncodingAndLF` (UTF-8, 0 BOM, 0 `\r` sur `.go`, `.s`, `.md`, `.yml`, `.sh`, `.ps1`, `Makefile`, `Dockerfile`, `tools.env`)
   2. `PowerShell51Rules` (`scripts/check.ps1` sans `??`, `??=`, `?.`, `&&`/`||` hors chaînes/commentaires, `-Parallel`)
   3. `NoUnsafeImports` (AST sur tous `.go`, prod + tests)
   4. `NoLinkname` (`//go:linkname` interdit partout)
   5. `NoNolintOrNosec` (`//nolint` et `#nosec` interdits partout, prod + tests)
   6. `NoBusinessInitAndGlobalSync` (double prédicat AST en prod : (a) `0 func init()` ; (b) `0` `var` au niveau package de type ou d'appel concurrent/pool `sync.{Pool,Mutex,RWMutex,Once,OnceValue,OnceFunc,Map}`, `atomic.*`, `chan`, hors allowlist nominative stricte des 2 sites justifiés `internal/fib` `GCController` et `internal/cert` `sync.OnceValue` Binet — autorisant les sentinelles `Err*`, les tables immuables `pow10U128`/`ForbiddenPrimes`/`envOverrides` et `main.{Version,Commit,BuildDate}`)
   7. `NoReadMemStats` (AST : `runtime.ReadMemStats` banni en prod)
   8. `NoBase10OnBigResults` (`0 math/big` dans `internal/{arith,fib,cli}` ; zéro `.String()`/`.Text(10)`/`.Append(..., 10)` sur grands résultats hors repli Stage 2 documenté de `internal/fibc` et `cmd/generate-golden`)
   9. `DockerfileMakefileLdflagsParity` (exactitude et parité des 3 `-X main.{Version,Commit,BuildDate}` entre `Makefile` et `Dockerfile`)
   10. `ZeroAVX512ZMM` (`go tool objdump -s '^github\.com/agbruneau/Fib/CPU/'` sur binaire `cmd/fibcalc` compilé en `t.TempDir()`, avec témoin négatif PROTO-04 — exécuté sur Windows et Linux, et doublé dans `check.ps1`/`check.sh`)
   11. `DependencyCeiling` (directs `go.mod` limités à `golang.org/x/sync`, `golang.org/x/sys`, `pgregory.net/rapid`)
4. `golangci-lint` v2 strict (`0` constat) + `go run $GOSEC -tags purego ./...` (`0` constat, miroir de `make security`)
5. `govulncheck ./...` (`0` vulnérabilité)
6. **Suites de tests** : `internal/fib/testdata/fibonacci_golden.json` (26 indices `0..200_000`), propriétés `rapid`, **8 fuzzers** (`arith`: `FuzzMul`, `FuzzSqr`, `FuzzNTTMulSqr` ; `fib`: `FuzzFastDoublingConsistency`, `FuzzMatrixConsistency`, `FuzzFibonacciIdentities`, `FuzzProgressMonotonicity` ; `fibc`: `FuzzInspectStream`), et `test/e2e` adapté au Choix 1 (incluant les tests de rejet `exit 4` sur `--tui`, `--calibrate`, `--completion`, `--algo fft`).

### Qualification différentielle `CPU/` vs `CPU_new/` et protocole ABBA
- **Matrice différentielle binaire & cryptographique** :
  - `N ∈ {0, 1, 2, 3, 92, 93, 94, 100, 1000, 100_000, 1_000_000, 10_000_000, 100_000_000}` (+ `1B` si temps/RAM disponibles) × `sequence ∈ {fib, lucas, pair}` × `algo ∈ {fast, matrix, all}` :
    1. **Exécutions fraîches** : parité bit-à-bit 64/64 de `FIBCSHA256`, `LUCCSHA256`, `BoundarySHA256`, `LucasBoundarySHA256`, `MerkleRootSHA256`, `LucasMerkleRootSHA256` sur `-format bin`, égalité exacte `-format sci -precision {1, 7, 17, 34}`, parité `-list`/`-range`.
    2. **JSON de référence fixe** : parité bit-à-bit de `ComputeSHA256` et signature/vérification Ed25519 sur un même JSON `TitanCertificate` de référence (puisque `CertSHA256` sur exécutions fraîches varie avec les défis CSPRNG, `ElapsedMS`, `RAMPeakBytes` et `Engine`).
    3. **Croisement bidirectionnel** : `TitanCert v1.1/v1.2` + Ed25519 + Merkle `16M` généré par `CPU/` vérifié et comparé (`MATCH`) par `CPU_new/`, et inversement.
- **Protocole ABBA équitable (`benchstat`)** :
  - Noms de benchmarks strictement identiques : `BenchmarkFibonacci/{FastDoubling,MatrixExp}/{100K,1M,10M,100M}` (seuils alignés `16_384`/`220_000`/`1_024`) et `BenchmarkNTT/{SqrNTTTo,MulNTTFinalTo_Direct,MulNTTFinalTo_Compact}/{4K_words,32K_words,128K_words}`.
  - **Équité froid-vs-froid sur `MatrixExp/{1M,10M}`** : désactiver `globalTransformCache` côté `CPU/` (ou comparer en runs CLI froids) afin de ne pas biaiser la mesure par des cache hits inter-itérations `b.N`.
  - 1 warm-up jeté (`-benchtime=1x -count=1`) + 4 blocs alternés **A→B→B→A** (`-count=2 -benchtime=3x`, 8 échantillons), analysés via `go run $BENCHSTAT -ignore pkg cpu.txt cpu_new.txt` (`<= +2 %` latence, NTT `32K_words < 100 allocs/op`).
- **Régénération `default.pgo`** : générer depuis `CPU_new/` via `make pgo-profile` (profil `./internal/fib/` + profil CLI `fibcalc` `10M` fusionnés via `go tool pprof -proto` si pertinent), puis valider ABBA `-pgo=auto` vs `-pgo=off` + contrôle `0 zmm` (ne jamais copier le `.pgo` de `CPU/`).

---

## 7. Répartition des décisions et bascule `CPU_new/` → `CPU/`

### Décidé par l'utilisateur
- Réécriture complète *from scratch* en Go orientée refactoring et optimisation (régime Production).
- Périmètre **Choix 1** (noyau haute perf + CLI + `fib`/`lucas`/`pair` + `fast`/`matrix` + `-list`/`-range` + `FIBC`/`LUCC`/`sci`/`TitanCert`, sans TUI/`gopsutil`/`gmp`/calibration/`fft`-only/completion).
- **Approche A** (moteur natif `[]uint64` unifié + `Engine` sans état global + 31 noyaux ASM `amd64` / 30 `arm64`).
- Développement côte à côte dans **`CPU_new/`** avant toute bascule sur `CPU/`.

### Choix pris par l'architecte (consolidés par `/grill-me`)
1. **Topologie à 7 packages de production** (`cmd/fibcalc`, `cmd/generate-golden`, `internal/{arith,fib,fibc,cert,cli}`), avec `internal/cert → internal/fibc` et propriété unique de `writeAtomicFile` dans `internal/cli`.
2. **Chemin de module identique** `github.com/agbruneau/Fib/CPU` dans `CPU_new/go.mod` (`go 1.26.1`) + migration des 3 `-X` `ldflags` de `internal/app.*` vers `main.{Version,Commit,BuildDate}`.
3. **Seuils calibrés** (`DefaultParallelThreshold = 16_384` [adaptatif `32_768` sur `> 16` cœurs en CLI], `DefaultFFTThreshold = 220_000` constant 32/64b, `DefaultStrassenThreshold = 1_024` [adaptatif `2_048` sur `< 4` cœurs], `FermatRecThreshold = 704` limbs, `NTTThresholdLimbs = 192M`, `CompactNTTMemoryThreshold = 48 GiB`, `nttPlanCache = 18 entrées / 64 MiB`).
4. **Suppression du `TransformCache` LRU global** (remplacé par `FermatPlan` + `LocalFFTCache` stack `[14]` et `nttPlanCache` dans `Engine`) et ajout obligatoire dès v1 de `addMulVVWBMI2` + `mulAddVWW`.
5. **Outillage `CPU_new/` autonome** : `.golangci.yml` (v2.15.0 strict sans exclusion prod), `scripts/check.ps1`, `scripts/check.sh`, `scripts/tools.env`, `Makefile`, `Dockerfile` et `cmd/fibcalc/default.pgo` frais.

### Critères Go/No-Go et procédure réversible de bascule `CPU_new/` → `CPU/`
`CPU/` demeure intact tout au long de l'implémentation. La bascule ne se fait qu'après **accord explicite de l'utilisateur** et validation de tous les jalons bloquants :
- **Go/No-Go** : `check.ps1` (Windows `-race` + `0 zmm` + `gosec -tags purego`) + `check.sh` (WSL/Linux `-race` + `0 zmm` + `gosec -tags purego`) PASS, couverture `>= 90 %`, `golangci-lint` + `gosec` + `govulncheck` à `0` constat, 6 cibles cross-compile PASS, qualification différentielle `SHA-256`/`TitanCert` 100 % PASS, `benchstat -ignore pkg` ABBA dans le budget (`<= +2 %`, NTT `32K_words < 100 allocs/op`), `default.pgo` régénéré et validé.
- **Procédure** : (1) créer une référence git d'archive sur `CPU/` actuel → (2) transférer obligatoirement `LICENSE`, `NOTICE` (requis par la clause 2 BSD-3-Clause de `bigfft` et copié par `Dockerfile`), `.gitattributes` (LF), `.gitignore`, `.dockerignore` dans `CPU_new/` → (3) actualiser `Makefile`, `Dockerfile`, `.env.example`, `README.md`, `CHANGELOG.md`, `docs/audits/bench-baseline.txt` → (4) remplacer `CPU/` par `CPU_new/` → (5) relancer `scripts/check.ps1` et `wsl bash scripts/check.sh` depuis le `CPU/` final.

### Laissé au bâtisseur (lors du plan d'implémentation)
- Découpage fin des fichiers `.go` internes à chaque package (dans le respect strict du DAG de §4 et de `funlen`/`gocyclo`).
- Structuration interne des suites de tests (`rapid`, fuzzers, golden, e2e) tant que la couverture `>= 90 %`, les 11 invariants + témoins négatifs et tous les critères de §6 passent.

---

## 8. Journal des décisions Grill-Me

### `internal/arith` (`Q-ARITH-1`..`Q-ARITH-14`)

| ID | Sujet | Résolution retenue |
|---|---|---|
| `Q-ARITH-1` | `Trim` et zéro canonique | Zéro = `len(x) == 0` (`IsZero()`), jamais `nil` ; `Trim(x)` et toutes ops in-place retournent `x[:0]` en préservant `cap`. |
| `Q-ARITH-2` | Aliasing, immutabilité et `SubAbs` | Entrées `x, y` read-only ; linéaires alias-safe sur recouvrement exact (`Sub` précondition `x >= y`, ajout `SubAbs(dst, x, y) (Nat, bool)`) ; multiplicatifs/NTT détachent `dst` si `aliases(dst, x/y)` (pure-Go via dernier élément de `cap`) + 3-index slicing dans arènes/`Bump`. |
| `Q-ARITH-3` | Portabilité `GOARCH=386` | `limbBits = 64` (`bits.*64` et `bits.Reverse64` partout) distinct de `bits.UintSize` (`largeWordPoolEnabled = bits.UintSize == 64`) ; plafond octets `<= math.MaxInt/8` dans `next5Smooth`/`valueSize`. |
| `Q-ARITH-4` | Zéro global et retrait `memory_est.go` | Tous les pools (incluant `parallelSteal`, `fourierAsync`, warming) vivent dans `Engine.pools` ; `PolValues`/`Bump` (et `poly` interne) portent `pools *scratchPools` ; `WarmForProductLimbs(int)` remplace `PreWarmPools(n)` et supprime `memory_est.go`. |
| `Q-ARITH-5` | `EngineConfig` tri-état & `MulOpts` | Seuils `EngineConfig` : `0` défaut, `-1` (`< 0`) désactivé, `> 0` override (`Workers <= 0` → `max(1, GOMAXPROCS(0))`) ; `MulOpts{FFTThresholdBits, CompactNTT, ForceFFT, ForceNTT, FreeX, FreeY}` sans plancher caché `1800` mots. |
| `Q-ARITH-6` | Anti-deadlock & cycle de vie `Close()` | Remplacement de `sem chan struct{}` par `workersInUse atomic.Int64` lock-free non bloquant (`Parallel2`/`Parallel3`/`ParallelFor` + `TryAcquireWorker`/`ReleaseWorker`, repli inline) ; 1 seul `*Engine` partagé en `-algo all` ; `Close()` idempotent → `ErrEngineClosed`. |
| `Q-ARITH-7` | Palier 1 `100K` (`<= +2 %`) | Retrait `sqrAddVVW` et Toom-3 (hors v1) ; ajout obligatoire dès v1 de `addMulVVWBMI2` (8× BMI2/ADX `amd64`) + `mulAddVWW` (`amd64`/`arm64`) + `basicSqr` en place + `karatsuba`/`karatsubaSqr` à scratch plat + pavage asymétrique. |
| `Q-ARITH-8` | `LocalFFTCache` & ABBA `MatrixExp` | `LocalFFTCache` stack `[14]` entrées, 0 verrou, vues `*PolValues` read-only, `defer cache.Release()` ; ABBA `MatrixExp/{1M,10M}` obligatoirement froid-vs-froid (`TransformCache` désactivé sur `CPU/`). |
| `Q-ARITH-9` | Paniques, annulation & `gocyclo <= 15` | `0 defer recover()` hors transport workers (`parallelSteal`/`fourierAsyncWorker`) ; erreurs typées sur préconditions ; `cancel *atomic.Bool` propagé en pointwise + récursion négacyclique (`0 panic(err)`) ; extraction `fourierBase` + `fourierRecursiveStep`. |
| `Q-ARITH-10` | Garner direct & `< 100 allocs/op` | `r1` directement dans `dst[:outLen64]` (0 `ntt_words_{32,64}.go`) + `nttPlanCache` + pooling tuiles colonnes + pooling tampons NTT `<= 16M` limbs → cible `~15–45 allocs/op` sur `32K_words` (même en Compact 24T). |
| `Q-ARITH-11` | Budget `nttPlanCache` | Clé `{r0, k, primeIdx}`, `maxEntries = 18`, `maxBytes = 64 MiB`, LRU sous `sync.Mutex`, `newNTTPlan` calculé hors verrou puis dédupliqué à l'insertion (`~24 MiB` cumulés à `F(100B)`). |
| `Q-ARITH-12` | `nttMaybeGC`, `FreeX`/`FreeY`, `AfterFunc` | 3 paliers : `<= 16M` pool (`0 GC`), `(16M, 64M)` `make`+`GC()`, `>= 64M` `FreeOSMemory()` ; `FreeX`/`FreeY` best-effort ; `bindCancelToken` retourne directement `context.AfterFunc` (0 closure wrapper, 0 alloc si `ctx == nil`). |
| `Q-ARITH-13` | Inventaire ASM & dispatch runtime | **31 noyaux `amd64` / 30 `arm64`** ; `arith_ref.go`/`ntt_ref.go` sans build tag ; tags uniquement sur `kernels_{amd64,arm64,purego}.go` ; tableaux `[3]` dans `nttOps` + gardes de bornes centralisées sur `*Engine`. |
| `Q-ARITH-14` | Élimination des 14 `#nosec G115` | 6 buckets en recherche binaire `int`, 4 shifts `shlVU`/`shrVU`/`divByPow2` en `s int` (`s &= 63`), 2+1 niveaux `k int`, 2 supprimés avec `memory_est.go`. |

### `internal/fib` (`Q-FIB-1`..`Q-FIB-16`)

| ID | Sujet | Résolution retenue |
|---|---|---|
| `Q-FIB-1` | API `*Runner` sans pool global | Type concret unique `*Runner` (`NewRunner(eng)`), possédant `fastCache atomic.Pointer[fastState]`, `fastPool`, `matrixPool` ; thread-safe, `0` pool global. |
| `Q-FIB-2` | Partage concurrence anti-deadlock | Aucun sémaphore dans `internal/fib` ; utilise `eng.Parallel2`/`Parallel3`/`ParallelFor` non bloquants (harmonisé avec `Q-ARITH-6`). |
| `Q-FIB-3` | Seuils, `Options`, `Result` à `F(0)` | `ThresholdDisabled = -1` sur `ParallelThreshold`/`FFTThreshold` seulement (`StrassenThreshold < 0` rejeté) ; `DefaultFFTThreshold = 220_000` constant 32/64b ; `Options.FFTThreshold` autorité unique via `MulOpts` ; suppression `FFTCache*` ; validation stricte `InvalidOptionError` ; `Result` présence par `Sequence` (`F(0)` a `len == 0`). |
| `Q-FIB-4` | Erreurs, `ctx`, `ProgressFunc`, `revive` | `MemoryError{Requested, Available, Limit, Unaddressable}` + `InvalidOptionError` dans `fib` ; ordre entrée (options → `CanCalculate` → `ctx.Err()` → calcul) ; `ProgressFunc` $4$-adique `nil`-safe ; zéro stutter (`GrowthFactor`, `MaxFibUint64`, `MaxLucasUint64`). |
| `Q-FIB-5` | Chemin rapide `uint64` & préfixe MSB | `n <= 93` (`fib`), `n <= 92` (`lucas`/`pair`, `L(93)` = 65b) ; `advanceUint64Prefix` intérieur `<= 92`, final `<= 93`/`92`, `c = fk1 - fk`, `signMinus` exact. |
| `Q-FIB-6` | Formules `lucas`/`pair` dans `fast` | Bit `i == 0` depuis $(a, c) = (F(k), F(k-1))$ : `lucas` = $(a+2c)^2-2(-1)^k$ (1 carré) / $(a+2c)(3a+c)-(-1)^k$ (1 produit) ; `pair` = 2 carrés $(sa, sc)$ détachés + combinaison fusionnée en place ($3sa-2sc+2(-1)^k, 5sa+2(-1)^k$ pair ; $4sa-sc+2(-1)^k, 10sa-5sc+6(-1)^k$ impair). |
| `Q-FIB-7` | Combineurs, non-aliasing `0 unsafe` | Combineurs `[]uint64` parallèles 2 passes (`>= 65_536` limbs) via `eng.ParallelFor` ; `arith.Trim` préserve `cap` ; toutes sorties hors arène + `clearStateAliases` + tests comportementaux (`0 unsafe`). |
| `Q-FIB-8` | Préchauffage, `ReserveLargeCap`, NTT | `WarmForProductLimbs` paresseux au 1er pas Fermat ; `defer eng.ReserveLargeCap(...)()` en tête ; `Discard` bump + `PurgeLargePools` + `GC`/`FreeOSMemory` à l'entrée NTT ; `releaseArenaBeforeGiantFinal` + `compact` si `< 48 GiB`. |
| `Q-FIB-9` | `signedNat`, FibSym & `dest.c` | `signedNat{neg, abs}` interne (~60 LOC) pour Strassen/2×2 signés ; zéro coût sur court-circuit `isFibSymMatrix` (3 produits / 2 carrés) ; copie obligatoire dans `dest.c.abs` (zéro aliasing). |
| `Q-FIB-10` | `FermatPlan` + `SqrInverseInPlace` | `eng.NewFermatPlan` + `arith.NewLocalFFTCache` (`[14]`) ; `SqrInverseInPlace` sur tous carrés FFT matriciels ; `compactNTT bool` explicite (0 `context.WithValue`). |
| `Q-FIB-11` | `lucas`/`pair` `matrix`, `(1M, 4M]` | $Q^{n-1} = (F(n), F(n-1), F(n-2))$, $L(n) = F(n)+2F(n-1)$ (2 produits finaux `fib`, 3 produits `lucas`/`pair`) ; fenêtre `(1M, 4M]` uniquement si `minOpBits > FFTThreshold` ; anti-bloat `cap(abs) > 781_250` limbs. |
| `Q-FIB-12` | `StreamRange`, 32b & `calculateFibConsecutivePair` | Contrat `emit` lecture seule éphémère ; 2/4 tampons `capLimbs = max(limbsEnd+2, 4)` ; budget `uint64` saturant avant cast `int` (fix 32b) ; boucle sans wrap + `ctx.Err()` / `1024` ; `calculateFibConsecutivePair` sous `GCController` avec `Nat` détachés + `releaseArenaBeforeGiantFinal`. |
| `Q-FIB-13` | `StreamIndices` unifié `pair` | `indexCursor` étendu à `pair` (doublons $O(1)$, delta `<= 64`, 2/4 tampons) ; pré-check `maxN` + `ReserveLargeCap` ; `GCController` par calcul lourd. |
| `Q-FIB-14` | `Arena` & `ArenaSizingForN` | Division toujours par `64.0` ; seuil unifié `n <= 1000` ; `MaxReasonableLimbs = 1 << (bits.UintSize-4)` ; `Alloc` 3-index ; bornes `4M` / `50M` limbs. |
| `Q-FIB-15` | `EstimateMemory`, `EstimateLUCCBytes` | Maintien bit-à-bit de `CacheBytes` (`MatrixExp/10M`, `F(10B)`, `F(100B)`) ; ajout `EstimateLUCCBytes` (`L(0) = 32 B`) ; `0` syscall OS dans `fib`. |
| `Q-FIB-16` | `GCController` `WithGC`-only | Refcount process-wide allowlisté ; `begin`/`end` non exportés (seul `WithGC` public) ; `runtime/metrics` exclusif (AST bannit `ReadMemStats`) ; saturation sans G115 ; `GC()` final uniquement si `gcAggressivePending`. |

### `internal/fibc` et `internal/cert` (`Q-CRYPTO-1`..`Q-CRYPTO-16`)

| ID | Sujet | Résolution retenue |
|---|---|---|
| `Q-CRYPTO-1` | API `[]uint64`, trim, 0 `sync.Pool` global | API publique 100 % `[]uint64` (0 `limbs_32/64`), trim défensif, suppression des 2 `sync.Pool` globaux : stack `[32768]byte` (`<= 4096` limbs) / chunk `256 KiB` 4× déroulé ; `StreamWriter` avec `bufio.Writer` `256 KiB` + struct `[32768]byte`. |
| `Q-CRYPTO-2` | En-tête 24 B, `topLimb`, sentinelles | Layout 24 B LE + invariants `bitlen`/`topLimb` ; `ErrTrailingBytes` enveloppe `ErrInvalidFormat` ; flux vide, troncature et `r == nil` → `ErrInvalidFormat` ; erreur I/O → `ErrReadIO` ; `assertEOF` via `io.ReadFull`. |
| `Q-CRYPTO-3` | Flux mixtes `pair` mono vs multi | `InspectMixedFrameStreamWithMerkle` agnostique $O(1)$ RAM ; `cert.VerifyFile` accepte mono-paire (`count == 2`) et multi-paires alternées `(FIBC(N_i), LUCC(N_i))` + Pell par paire (rejet `LUCC` avant `FIBC`) ; `Compare` autorisé en mono-terme / mono-paire seul. |
| `Q-CRYPTO-4` | `BoundarySHA256` & `F(0)` non-nil | Format binaire exact `domain || u64_le(...)` (64 hex min) ; `ExtractBoundaryLimbs` retourne `[]uint64{}` non-nil pour `F(0)` ; invariants de recouvrement `L <= 8` et `8 < L < 16`. |
| `Q-CRYPTO-5` | `MerkleBuilder` & 1 passe `VerifyFile` | Feuille inclut `chunkIdx` + `len(chunk)` ; `Sum()` non-mutant ; flux vide = `SHA256("")` ; API `BuildMerkleProof`/`VerifyMerkleProof` ; correction du double hachage Merkle sur mono-trame dans `VerifyFile`. |
| `Q-CRYPTO-6` | `ReduceModPrimes` | Rejet `p < 2` ; Montgomery 2-way (`montMul63`) uniquement pour `p` impair `∈ [2^62, 2^63)`, repli `bits.Div64` sinon ; parallélisé `>= 65_536` limbs (stateless). |
| `Q-CRYPTO-7` | `sci61` strict vs `FormatScientific` clampé | `pow10U128` tableau littéral statique ; `FormatScientific61` strict (`cert`) vs `FormatScientific`/`AppendScientific` clampé + `numDigits` pré-retenue + `e+00..e+09` (`cli`) ; `math/big` privé autorisé uniquement en Stage 2 avec `limbsToBigInt` portable `386`. |
| `Q-CRYPTO-8` | `TitanCert v1.2` JSON strict | Ajout `"FIBTITAN-CERT-V1.2"`, `MaxPairJSONBytes = 6144`, `MarshalJSON` custom (`lucasWire`/`fullWire`, pas d'`omitempty` sur `bitlen`/`limbs`), rejet clés interdites sur map brute, `DisallowUnknownFields`, rejet trailing JSON. |
| `Q-CRYPTO-9` | Transcript exact `ComputeSHA256` | Ordre figé des 17 + 6 + 11 champs : `str(strconv.Itoa(SciPrecision))` en ASCII, Merkle avant les 4 stats (pointeurs non-nil obligatoires), champs Fib zéro hachés en `v1.2 lucas`, exclusion `CertSHA256`/`Ed25519*`. |
| `Q-CRYPTO-10` | Oracle Binet `OnceValue` & `mont64` | `sync.OnceValue` immuable pour les 3 `*big.Float` 832b Binet ; `IsPrime64` sur `mont64` 64b complet ; `MaxSupportedIndex = 2.5e18` ; nom exact `CheckPellIdentityMod`. |
| `Q-CRYPTO-11` | Ed25519 79 B & `Verify` unifié | Message 79 B bruts `"FIBTITAN-SIG-V1" || pub32 || sha32` (rejeté sur `v1`) ; 4 formats privés / 2 publics ; `filepath.Abs` + `os.OpenRoot` + POSIX `0077` ; `Verify` unifié `v1/v1.1/v1.2`, 1 passe Ed25519 + vérif `sci61` intégrée. |
| `Q-CRYPTO-12` | Fail-closed `Build` & frontière atomique | Ordre strict : témoins `M1`/`M2`/Cassini/Pell + défis vérifiés **avant** toute écriture dans `BinOut` ; **arbitrage inter-branches (`Q-CRYPTO-12` ↔ `Q-CLI-5`)** : `cert.Build` prend `BinOut io.Writer` et ne touche pas au disque, `cli` possède l'unique `writeAtomicFile` (`tmp.Sync()` + `Rename`) pour `-o` et `-cert-out` (`cert.EncodeJSON`). |
| `Q-CRYPTO-13` | Auto-détection `VerifyFile` | Détection stricte par les 4 magic bytes (`"FIBC"`/`"LUCC"` rejoués via `io.MultiReader`), jamais par extension. |
| `Q-CRYPTO-14` | `Engine`, `RAMPeakBytes` & parité §6 | `Engine = "fibcalc-fast" | "fibcalc-matrix" | "fibcalc"` ; `RAMPeakBytes` via `/memory/classes/total:bytes` non-STW ; §6 distingue parité exécutions fraîches (`FIBC`/`LUCC`/Boundary/Merkle) et parité `ComputeSHA256`/Ed25519 sur JSON de référence fixe. |
| `Q-CRYPTO-15` | Contrat `Compare` & `CompareResult` | Fail-closed cross-sequence, ignore télémétrie/`Engine`/`CertSHA256`/`Ed25519*`, certificat synthétique reformaté à `ext.SciPrecision`, conservation `ChallengePrimes`, `Residues` (`[2:]` `fib`/`pair`) et `LucasResidues` (`[2:]` `lucas`/`pair`) dans `VerifyResult` repris selon la séquence, rendu texte dans `cli`. |
| `Q-CRYPTO-16` | Anti-stutter `cert` & `0 #nosec` | Zéro préfixe `Cert*` ni `Certificate` (`TitanCertificate`, `VersionV1`, `BuildConfig`, `Diff`...) ; déduplication via `cert -> fibc` ; checklist G115/G304/G306 sans `#nosec`. |

### `internal/cli`, outillage, qualité et bascule (`Q-CLI-1`..`Q-CLI-14`)

| ID | Sujet | Résolution retenue |
|---|---|---|
| `Q-CLI-1` | Surface CLI & `FIBCALC_*` (Choix 1) | **37 noms FlagSet** (32 options + 5 alias) + 2 hors-FlagSet (`--version`/`-V`, `-h`/`--help`) ; 7 flags + `-algo fft` + `-tags gmp` + 6 `FIBCALC_*` supprimés (exit `4`) ; 21 `FIBCALC_*` retenues (`TestEnvOverridesIntegrity`). |
| `Q-CLI-2` | `ApplyAdaptiveThresholds` | Suppression `hardware.go` et `x/sys/cpu` dans `cli` ; `Threshold` (`0`/`16_384`/`32_768`), `FFTThreshold = 220_000` constant 32/64b, `StrassenThreshold` (`1_024`/`2_048`). |
| `Q-CLI-3` | Validations croisées & `ldflags` | 7 règles croisées complètes (5 existantes `-list`/`-range`/`-sign-key`/`-verify-pubkey`/`-require-ed25519`/`-merkle-root` + `-verify` incompatible avec `-cert-out`/`-sign-key`/`-list`/`-range`/`-o` + `ChallengePrimesExplicit` rejetant `0`) ; migration des 3 `-X` `ldflags` de `internal/app.*` vers `main.{Version,Commit,BuildDate}` (`cli.BuildInfo`). |
| `Q-CLI-4` | Matrice `stdout` / `-o` simple | Matrice normative incluant `FormatExplicit` sur `-q`/`-q -o` (`-q` sans `-format` émet `sci\n`, `-q -format none` reste vide, `-q -format bin -o` reste vide). |
| `Q-CLI-5` | Liste, 1 passe `-cert-out`, `-compare-cert` | Liste `-o` `none -> bin` ; `cli` détient l'unique `writeAtomicFile` et passe `w` à `cert.Build` ; `suppressStdout = rawStdout` (corrige pollution `-format sci -compare-cert`) ; `-verify` toute erreur → exit `3`. |
| `Q-CLI-6` | `-algo all` & codes `ERR_*` | 1 `*arith.Engine` partagé ; copie `best` avant tri ; `hasResultMismatch` sur `Fib`+`Lucas` ; `firstRootError` non-`Canceled` + `Diagnostic:` ; ajout **`ERR_PREFLIGHT_DISK`** ; `HasMachineOutput` avant `ParseConfig`. |
| `Q-CLI-7` | `clockStamp` sans global ni G115 | Windows `uint64` via `GetSystemTimePreciseAsFileTime` + `bits.Mul64`/`10_000_000` ; `!windows` `time.Time` sans global `origin`. |
| `Q-CLI-8` | Preflight `0 unsafe` / `0 gopsutil` | Disque via `windows.GetDiskFreeSpaceEx` / `unix.Statfs` (`preflight_{linux,darwin}.go`) ; RAM hôte via `/proc/meminfo` (`os.OpenRoot`), `unix.SysctlUint64`, et sur Windows `SetMemoryLimit(-1)` + sonde CIM paresseuse `2s` uniquement si `est >= 4 GiB` ; injection `preflightProbes` (`t.Parallel()`). |
| `Q-CLI-9` | Atomic I/O, pprof, `slog`, ANSI | `writeAtomicFile` avec `tmp.Sync()` ; `createScopedFile` via `os.OpenRoot` (`0 G304`) ; `slog` sans `SetDefault` (`JSONHandler` sans `TimeKey` sous `-machine`) ; `signal.NotifyContext` racine ; `palette` locale (`NO_COLOR` même vide). |
| `Q-CLI-10` | `0 #nosec` & `gosec -tags purego` | `os.OpenRoot` sur tout accès fichier variable ; `cmd/generate-golden` vers `internal/fib/testdata` ; retrait preset `common-false-positives` dans `.golangci.yml` ; `check.ps1`, `check.sh` et `make security` exécutent `go run $GOSEC -tags purego ./...` (`GOSEC` dans `tools.env`). |
| `Q-CLI-11` | `golangci-lint` v2 (`0` exclusion prod) | `Validate` scindé en 4 helpers (`<= 12`), `fourierRecursive` scindé (`<= 15`), `0` stutter `revive`, seul `_test.go` exempté. |
| `Q-CLI-12` | `invariants_test.go` & `arch_test.go` | 11 contrôles autonomes + témoins négatifs (incluant `NoBusinessInitAndGlobalSync`, `ZeroAVX512ZMM` via `go tool objdump` sur Windows/Linux et `NoReadMemStats`) + allowlist bijective 7 prod + 2 test. |
| `Q-CLI-13` | Différentiel, ABBA & `default.pgo` | Matrice `N × sequence × algo` + cross-verify bidirectionnel ; `BenchmarkFibonacci` (`16_384`/`220_000`/`1_024`) & `BenchmarkNTT` en ABBA (`benchstat -ignore pkg`, 8 échantillons) ; régénération `default.pgo` frais. |
| `Q-CLI-14` | Bascule `CPU_new/` → `CPU/` | Go/No-Go 6 cibles + ABBA + accord utilisateur ; archive git ; transfert obligatoire `LICENSE`, `NOTICE`, `.gitattributes`, `.gitignore`, `.dockerignore` ; re-validation `check.ps1` + `check.sh` post-bascule. |
