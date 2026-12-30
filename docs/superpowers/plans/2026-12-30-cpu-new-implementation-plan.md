# Réécriture intégrale `CPU/` → `CPU_new/` (Approche A, natif `[]uint64`) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Réécrire intégralement `FibCalc` (`CPU/`) de zéro en Go dans `CPU_new/` autour d'une représentation unifiée `[]uint64` sans état global métier, en 7 packages de production stricts, au moins aussi rapide que `CPU/` en protocole ABBA et bit-pour-bit compatible avec `"FIBC"` v1, `"LUCC"` v1 et `TitanCert v1/v1.1/v1.2`.

**Architecture:** Un graphe acyclique bijectif à 7 packages de production (`cmd/fibcalc`, `cmd/generate-golden`, `internal/{arith,fib,fibc,cert,cli}`) et 2 packages de test (`internal`, `test/e2e`) où toutes les ressources d'exécution (pools, cache LRU NTT, budget de workers non bloquant, tables de noyaux pré-résolues) appartiennent à `*arith.Engine` ou `*fib.Runner`. Le noyau arithmétique enchaîne 3 paliers sur `Nat = []uint64` (Schoolbook/Karatsuba + `addMulVVWBMI2`/`mulAddVWW` → Fermat FFT récursive avec `FermatPlan`/`LocalFFTCache` → NTT 4-step 3×64 bits `5-smooth` + Garner direct `[]uint64`, 31 noyaux ASM `amd64` / 30 `arm64`), tandis que `internal/fibc`, `internal/cert` et `internal/cli` opèrent directement sur `[]uint64` sans `gopsutil`, TUI, `gmp` ni calibration disque.

**Tech Stack:** Go `1.26.1` (`module github.com/agbruneau/Fib/CPU`), Plan 9 Assembly (`amd64` BMI2/ADX sans AVX-512 `zmm`, `arm64` ARMv8), `golang.org/x/sync v0.22.0`, `golang.org/x/sys v0.47.0`, `pgregory.net/rapid v1.3.0` (test uniquement), `golangci-lint v2.15.0`, `gosec v2.30.0`, `govulncheck v1.7.0`, `benchstat`.

**Spec:** [2026-12-30-cpu-new-rewrite-design.md](../specs/2026-12-30-cpu-new-rewrite-design.md) (`c:\Github\Prospection\docs\superpowers\specs\2026-12-30-cpu-new-rewrite-design.md`)

## Global Constraints

- Emplacement de développement exclusif `c:\Github\Prospection\CPU_new\` ; `c:\Github\Prospection\CPU\` reste strictement intact jusqu'à l'accord explicite de bascule (`J8`).
- `CPU_new/go.mod` déclare `module github.com/agbruneau/Fib/CPU` et `go 1.26.1` sans directive `toolchain` ; dépendances directes plafonnées à `golang.org/x/sync`, `golang.org/x/sys` et `pgregory.net/rapid` (test uniquement) ; zéro `charmbracelet/*`, `gopsutil`, `gmp`.
- Topologie bijective stricte : exactement 7 packages de production (`cmd/fibcalc`, `cmd/generate-golden`, `internal/{arith,fib,fibc,cert,cli}`) et 2 packages de test (`internal`, `test/e2e`), 7 arêtes internes exactes vérifiées par `internal/arch_test.go`.
- Zéro `unsafe`, zéro `//go:linkname`, zéro `//nolint`, zéro `#nosec` (production et tests) ; zéro `runtime.ReadMemStats` en production (`runtime/metrics` exclusivement) ; zéro instruction AVX-512 `zmm`/`Z0..31` dans les symboles `^(github\.com/agbruneau/Fib/CPU/|main\.)`.
- Zéro `func init()` métier et zéro état global mutable/concurrent (`sync.*`, `atomic.*`, `chan`) en production, hors allowlist nominative stricte de 2 sites dans `invariants_test.go` : `("internal/fib", "gcGlobalMu")` (`GCController` process-wide) et `("internal/cert", "getBinetConstants")` (`sync.OnceValue` immuable 832 bits).
- Représentation unique `[]uint64` (limbs 64 bits LE, `limbBits = 64` constant même sur `GOARCH=386`) : zéro `math/big` dans `internal/{arith,fib,cli}` et `cmd/fibcalc` ; zéro `*big.Int`/`[]big.Word` dans l'API publique de `internal/fibc` (seul fichier privé Stage 2 autorisé : `internal/fibc/sci_fallback.go`) ; `math/big.Float` 832 bits limité à Binet dans `internal/cert` ; `cmd/generate-golden` seul oracle itératif `math/big`.
- Anti-stutter `revive` strict sans exclusion en production : aucun symbole exporté préfixé par `Arith*`, `Fib*`, `FIBC*`, `Cert*` (ou `Certificate`) ou `CLI*`.
- `golangci-lint` v2.15.0 sans preset `common-false-positives` (`G304`/`G103` actifs), `gocyclo <= 15`, `gocognit <= 30`, `funlen <= 100 lignes / 50 stmts`, zéro exclusion en production ; `gosec` standalone lancé via `go run $GOSEC -tags purego ./...` ; couverture globale `>= 90.0 %` ; `govulncheck ./...` à `0` vulnérabilité.
- Encodage UTF-8 sans BOM et fins de ligne LF (`\n`) sur tous les fichiers texte ; scripts PowerShell compatibles Windows PowerShell 5.1 (sans `??`, `??=`, `?.`, `&&`, `||` hors chaînes/commentaires, `-Parallel`) ; 6 cibles de compilation vertes (`windows/amd64`, `-tags purego -race`, `linux/386`, `linux/arm64`, `windows/arm64`, `darwin/arm64`).
- Parité wire cryptographique 64/64 obligatoire avec `CPU/` sur `"FIBC"` v1, `"LUCC"` v1, `BoundarySHA256`, `LucasBoundarySHA256`, Merkle RFC 6962, `TitanCert v1/v1.1/v1.2`, Ed25519 79 B et oracles ADR-0017 (`1B`/`10B` obligatoires, `50B`/`100B` recommandés) ; ABBA bloquant : 0 delta `sec/op > +2 %` (`p < 0,05`) et `< 100 allocs/op` sur `BenchmarkNTT/*/32K_words`.
- Attribution BSD-3-Clause amont (`remyoudompheng/bigfft`) préservée dans `CPU_new/internal/arith/LICENSE`, `CPU_new/NOTICE` et l'en-tête des 6 fichiers dérivés (`doc.go`, `fermat.go`, `fft.go`, `fft_core.go`, `fft_poly.go`, `fft_recursion.go`) ; `Makefile` et `Dockerfile` unifiés sur `-pgo=auto -trimpath` et `-X main.{Version,Commit,BuildDate}`.

## User Review Required

### Décision 1 — Repli dernier recours `R1` (Palier 1 `internal/arith`, jalon `J1`)

> [!IMPORTANT]
> Si la porte de performance `J1` (`Task 9`, `BenchmarkArithTier1` vs `math/big` sur la plage `<= 543` limbs) échoue avec un delta `> +2 %` (`p < 0,05`) **et** que les replis (1) réglage des seuils `12`/`40`/`80` et (2) ajout de Toom-3 ne suffisent pas, le repli dernier recours (3) consistant à déléguer le Palier 1 sur 64 bits à `math/big` via copie `O(n)` `[]uint64 → []big.Word` lève l'exclusion `math/big` de `internal/arith` et **requiert une décision explicite de l'utilisateur** avant toute implémentation.

### Décision 2 — Bascule finale `CPU_new/` → `CPU/` (jalon `J8`)

> [!IMPORTANT]
> `CPU/` demeure strictement intact durant tous les jalons `J0`–`J7`. Le remplacement `CPU/` ← `CPU_new/` (`Task 45` à `Task 47`) **ne peut démarrer qu'après validation des 10 critères Go/No-Go (`Task 44`) et accord explicite de l'utilisateur**, incluant la décision d'exécuter ou non les oracles recommandés `50B`/`100B` (`Task 40`) selon la RAM disponible.

## Review Focus

1. **Entrées corrompues ou hostiles sur `-verify` / `cert.VerifyFile` / `cert.DecodeJSON` (`J3` + `J5`)** : fichier vide, troncature dans les 24 B ou le payload, `"LUCC"` à `bitlen == 0`, octets résiduels (`ErrTrailingBytes` enveloppant `ErrInvalidFormat`), flux mixte impair ou débutant par `"LUCC"`, JSON avec clés croisées (`bitlen` en `v1.2 lucas`), clés inconnues, tokens trailing ou dépassement `4096`/`6144`/`65536` B doivent être rejetés sans panique ni double hachage Merkle — verrouillé par `TestFIBCAndLUCCWireRejections` (`Task 16`), `TestSchemaStrictJSONRejections` (`Task 29`), `TestVerifyFileUntrustedInputsAndSinglePassMerkle` (`Task 31`) et `FuzzInspectStream`/`FuzzDecodeJSON`.
2. **Aliasing `dst`/`x`/`y`, préservation `cap(dst)` et libération `freeX`/`freeY` en Karatsuba/NTT (`J1` + `J2`)** : `Mul`/`Sqr`/`SqrNTT`/`MulNTTFinal` appelés avec `dst` aliasant `x` ou `y`, un résultat nul sur `dst` pré-alloué ou une tranche 3-index adjacente de `Bump` doivent détacher `dst` avant toute écriture de Prime 1 ou de `dx`/`dy`, préserver `cap(dst)` via `dst[:0]` et invoquer `freeX`/`freeY` au plus une fois (après chargement du Premier 3 dans `SqrNTT`) — verrouillé par `TestNatAliasingAndCapPreservation` (`Task 5`), `TestTier1KaratsubaAliasingAndSigns` (`Task 8`), `TestBumpThreeIndexDisjoint` (`Task 10`) et `TestNTTAliasingAndEarlyFreeX` (`Task 14`).
3. **Frontière `n = 93` en `lucas`/`pair` et capacité `sc` quand `len(c) == len(a) - 1` (`J4`)** : `L(93)` (65 bits) ne doit pas être tronqué dans `advanceUint64Prefix` (plafond `92` dès `needLucas == true`), et en `pair` impair `sa, sc := make(arith.Nat, 0, 2*len(a)+2)` hors arène évite tout dépassement ou réallocation dans `takahashiCombinePairFinal` lorsque `len(c) == len(a)-1` — verrouillé par `TestFastUint64PrefixBoundaries` et `TestFastCombineParallelTwoPass` (`Task 24`).
4. **Atomicité fail-closed et isolement `stdout`/`stderr` sur `-cert-out` / `-compare-cert` / `-o` / `-format` / `-q` (`J5` + `J6`)** : un échec de témoin (`M1`/`M2`/Cassini/Pell/défi) ou de signature Ed25519 en `-cert-out -format bin -o` écrit `0` octet dans `BinOut` et ne laisse aucun fichier sur disque (`writeAtomicFile` rollback), `-compare-cert` en `-format bin`/`sci` sans `-o` (`suppressStdout = rawStdout`) ne pollue jamais `stdout`, et `-q -format none` explicite laisse `stdout` vide — verrouillé par `TestBuildFailClosedZeroBytesOnWitnessFailure` (`Task 31`) et `TestRunOutputMatrixAndAtomicCryptoRollback` (`Task 37`).
5. **Angles morts de `ZeroAVX512ZMM`, `NoNolintOrNosec` AST et biais cache chaud ABBA (`J0` + `J7`)** : `go tool objdump -gnu` avec préfixe `^(github\.com/agbruneau/Fib/CPU/|main\.)` et double témoin négatif (PROTO-04 + stdlib `AVX512|avx512|ieeeCLMUL`), scan AST `f.Comments` uniquement pour `NoNolintOrNosec`, plancher `5` (`J0`) relevé à `20` (`J6`/`J7`), et harnais froid `FFTCacheEnabled=false` côté `CPU/` + `benchstat -ignore pkg` — verrouillé par `TestInvariantCheckersRejectViolations` (`Task 3`), `TestRepoInvariants/ZeroAVX512ZMM` au plancher `20` (`Task 38`/`Task 39`) et le protocole ABBA (`Task 42`).

## Architecture & Carte des jalons

```mermaid
flowchart LR
    J0["J0 — Squelette & Portes (Tasks 1-4)"]
    J1["J1 — arith Palier 1 (Tasks 5-9)"]
    J2["J2 — arith Paliers 2-3 (Tasks 10-15)"]
    J3["J3 — fibc feuille (Tasks 16-20)"]
    J4["J4 — golden & fib (Tasks 21-27)"]
    J5["J5 — cert & oracle (Tasks 28-32)"]
    J6["J6 — cli, cmd & e2e (Tasks 33-38)"]
    J7["J7 — Qualif, ABBA & PGO (Tasks 39-43)"]
    J8["J8 — Go/No-Go & Bascule (Tasks 44-47)"]

    J0 --> J1
    J1 --> J2
    J0 --> J3
    J2 --> J4
    J3 --> J5
    J4 --> J6
    J5 --> J6
    J6 --> J7
    J7 --> J8
```

*(Parallélisme permis : `J3` (`internal/fibc`) étant une feuille sans dépendance interne, `Tasks 16-20` peuvent s'exécuter en parallèle de `J1`–`J2` (`Tasks 5-15`), et `J5` (`Tasks 28-32`) peut s'exécuter dès `J3` fermé en parallèle de `J4` (`Tasks 21-27`).)*

### File Map global par package et jalon

| Jalon | Package / Dossier | Fichiers & Statuts | Responsabilité |
|---|---|---|---|
| `J0` | `CPU_new/` (racine, scripts, outillage) | `[NEW]` `.gitattributes`, `.gitignore`, `.dockerignore`, `LICENSE`, `NOTICE`, `go.mod`, `go.sum`, `.golangci.yml`, `Makefile`, `Dockerfile`, `scripts/{tools.env,check.ps1,check.sh}` | Module `github.com/agbruneau/Fib/CPU` (`go 1.26.1`), LF, licences Apache-2.0/BSD-3-Clause, portes strictes Windows/WSL (`-pgo=auto`, `main.*`, `gosec -tags purego`, `0 zmm`). |
| `J0` | `CPU_new/internal/` (tests transversaux) | `[NEW]` `arch_test.go`, `invariants_test.go` | Allowlist bijective 7 prod + 2 test / 7 arêtes ; 11 invariants autonomes + 11 témoins négatifs (monté à `20` symboles en `J6`/`J7`, complété par `TestMarkdownLinksValid` en `J8`). |
| `J1` | `CPU_new/internal/arith/` (Palier 1) | `[NEW]` `LICENSE`, `doc.go`, `errors.go`, `nat.go`, `arith_ref.go`, `arith_amd64.s`, `arith_arm64.s`, `kernels_{amd64,arm64,purego}.go`, `pools.go`, `engine.go`, `karatsuba.go`, `{nat,kernels,engine,karatsuba}_test.go` | `Nat` (`[]uint64`), 11 noyaux `amd64` / 10 `arm64`, `Engine` sans global, `workersInUse` lock-free, `scratchPools` binaires `int`, Palier 1 Schoolbook + `basicSqr` (`12`) + Karatsuba (`40`/`80`) + `FuzzMul`/`FuzzSqr`/`BenchmarkArithTier1`. |
| `J2` | `CPU_new/internal/arith/` (Paliers 2–3) | `[NEW]` `bump.go`, `fermat.go`, `fft.go`, `fft_core.go`, `fft_recursion.go`, `fft_poly.go`, `fft_plan.go`, `ntt_primes.go`, `ntt_ref.go`, `ntt_amd64.s`, `ntt_arm64.s`, `ntt_plan.go`, `ntt_4step.go`, `ntt_3p64.go`, `{bump,fermat,fft,ntt_kernels,ntt}_test.go` ; `[MODIFY]` `doc.go`, `engine.go`, `pools.go`, `kernels_*.go` | `Bump` scopé, Fermat FFT récursive (6 fichiers BSD-3-Clause), `FermatPlan`/`LocalFFTCache` stack `[14]`, 20 noyaux NTT `amd64`/`arm64`, `nttPlanCache` LRU (`18`/`64 MiB`), Garner direct `[]uint64`, `SqrNTT(..., freeX)`, `MulNTTFinal`, `FuzzNTTMulSqr`/`BenchmarkNTT`. |
| `J3` | `CPU_new/internal/fibc/` (feuille) | `[NEW]` `doc.go`, `format.go`, `lucc.go`, `boundary.go`, `reduce.go`, `merkle.go`, `sci61.go`, `scientific.go`, `sci_fallback.go`, `{format,lucc,merkle_boundary,merkle_rapid,scientific,fuzz}_test.go` | Codecs `"FIBC"`/`"LUCC"` v1 sur `[]uint64`, `StreamWriter`, Boundary, Merkle RFC 6962, `ReduceModPrimes` (Montgomery 2-way + `bits.Div64`), `sci61` + Stage 1 `0 alloc` + Stage 2 privé `sci_fallback.go`, `FuzzInspectStream`. |
| `J4` | `CPU_new/cmd/generate-golden/` | `[NEW]` `doc.go`, `main.go`, `main_test.go` ; `[NEW]` `CPU_new/internal/fib/testdata/fibonacci_golden.json` | Oracle indépendant `math/big` itératif (0 import interne, écriture via `os.OpenRoot`) produisant les 26 entrées identiques octet pour octet à `CPU/`. |
| `J4` | `CPU_new/internal/fib/` | `[NEW]` `doc.go`, `types.go`, `progress.go`, `budget.go`, `arena.go`, `gc_control.go`, `runner.go`, `fast_state.go`, `fast_combine.go`, `fast.go`, `signed_nat.go`, `matrix_state.go`, `matrix_ops.go`, `matrix.go`, `stream.go`, `{types_budget,arena_gc,fast,matrix,stream,golden,property,fuzz,ntt_integration,benchmark}_test.go` | `*Runner`, `fast` Takahashi (`fib`/`lucas`/`pair` en place), `matrix` (`signedNat`, FibSym, Strassen, `LocalFFTCache`), `StreamRange`/`StreamIndices`, `Arena` 64b, `EstimateMemory` 2 régimes, `GCController` (`WithGC`-only), 4 fuzzers, NTT seuil `2048`, `BenchmarkFibonacci`. |
| `J5` | `CPU_new/internal/cert/` | `[NEW]` `doc.go`, `oracle.go`, `binet.go`, `schema.go`, `ed25519.go`, `build.go`, `verify.go`, `compare.go`, `{oracle,schema,ed25519,pipeline,fuzz}_test.go` | Oracle pur (`ExactBitlen*`, Sinclair-7 `mont64`, 42 `ForbiddenPrimes`, Cassini, Pell), Binet 832b (`getBinetConstants` `sync.OnceValue`), `TitanCertificate` v1/v1.1/v1.2, Ed25519 79 B, `Build` fail-closed (0 écriture disque), `Verify`/`VerifyFile` (1 passe Merkle)/`Compare`, `FuzzDecodeJSON`. |
| `J6` | `CPU_new/internal/cli/`, `cmd/fibcalc/`, `test/e2e/` | `[NEW]` `internal/cli/{doc,errors,palette,clock_windows,clock_other,atomicfile,config,env,listspec,preflight,preflight_windows,preflight_linux,preflight_darwin,preflight_other,logging,profiling,progress,display,run}.go`, `internal/cli/{config,env,preflight,run,fuzz}_test.go`, `cmd/fibcalc/{main,main_test}.go`, `test/e2e/{e2e,diff}_test.go` | 37 flags + 21 `FIBCALC_*`, `ApplyAdaptiveThresholds`, preflight RAM/disque (`0 unsafe`, `0 gopsutil`), unique `writeAtomicFile`, palette locale, `clockStamp`, `Main`/`Run` (`-algo all`, `-list`/`-range`, crypto 1 passe), `FuzzParseListSpec`, suite E2E + différentiel `CPU/` vs `CPU_new/`. |
| `J7` | `CPU_new/cmd/fibcalc/` & portes | `[MODIFY]` `internal/invariants_test.go`, `scripts/check.{ps1,sh}` (`minModuleSymbols = 20`) ; `[NEW]` `cmd/fibcalc/default.pgo` | Qualification différentielle 13 × 3 × 3, oracles `1B`/`10B` (+ `50B`/`100B`), 6 cibles, `fuzz-smoke`, ABBA froid-vs-froid (`benchstat -ignore pkg`), `default.pgo` frais validé ABBA + `0 zmm`. |
| `J8` | `CPU_new/` → `CPU/` | `[NEW]` `.devcontainer/devcontainer.json`, `CONTRIBUTING.md`, `.env.example`, `README.md`, `CHANGELOG.md`, `docs/audits/{INDEX.md,bench-baseline.txt}`, `docs/adr/0000..0019`, `docs/{ARCH,BUILD,PERFORMANCE,PORTABILITY,REFERENCES,TESTING}.md`, `docs/algorithms/*.md`, `docs/architecture/**/*.md` ; `[MODIFY]` `internal/invariants_test.go` (`TestMarkdownLinksValid`), remplacement `CPU/` ← `CPU_new/` ; `[DELETE]` `CPU_new/`, `CPU/docs/{TUI_GUIDE,CALIBRATION,algorithms/GMP,architecture/flows/tui-flow}.md`, 17 anciens packages `CPU/internal/*` | Archive git `archive/cpu-pre-rewrite-2026-12-30`, `ADR-0019`, 0 lien Markdown mort, bascule réversible + double passe finale `check.ps1` et `check.sh`. |

---

## Plan d'implémentation détaillé (Tâches 1..47)

### Jalon `J0` — Squelette & Portes Qualité (`Tasks 1..4`)

### Task 1: Module `go.mod`, métadonnées LF/licences et squelette compilable des 7 packages + 2 packages de test

**Files:**
- Create: `CPU_new/.gitattributes`, `CPU_new/.gitignore`, `CPU_new/.dockerignore`, `CPU_new/LICENSE`, `CPU_new/NOTICE`, `CPU_new/internal/arith/LICENSE`
- Create: `CPU_new/go.mod`, `CPU_new/go.sum`
- Create: `CPU_new/cmd/fibcalc/main.go`, `CPU_new/cmd/fibcalc/main_test.go`
- Create: `CPU_new/cmd/generate-golden/main.go`, `CPU_new/cmd/generate-golden/main_test.go`
- Create: `CPU_new/internal/arith/doc.go`, `CPU_new/internal/arith/arith_stub_test.go`
- Create: `CPU_new/internal/fibc/doc.go`, `CPU_new/internal/fibc/fibc_stub_test.go`
- Create: `CPU_new/internal/cert/doc.go`, `CPU_new/internal/cert/cert_stub_test.go`
- Create: `CPU_new/internal/fib/doc.go`, `CPU_new/internal/fib/fib_stub_test.go`
- Create: `CPU_new/internal/cli/doc.go`, `CPU_new/internal/cli/cli_stub_test.go`
- Create: `CPU_new/test/e2e/e2e_test.go`

**Interfaces:**
- Consumes: `c:\Github\Prospection\.gitattributes` (vérifié en lecture seule), `CPU/{LICENSE,NOTICE,internal/bigfft/LICENSE,.gitattributes,.gitignore,.dockerignore}` (références).
- Produces: graphe compilable de 7 packages de production + `test/e2e` établissant les 7 arêtes exactes du DAG (§4) avec signatures déjà alignées sur les jalons suivants :
  - `cmd/fibcalc/main.go` : `var Version = "dev"`, `Commit = "unknown"`, `BuildDate = "unknown"` ; `func main()` appelle `os.Exit(cli.Main(os.Args[1:], cli.BuildInfo{Version: Version, Commit: Commit, BuildDate: BuildDate}))`.
  - `cmd/generate-golden/main.go` : squelette `func run() error` sans import interne.
  - `internal/arith/doc.go` : `type Nat []uint64`, `type EngineConfig struct{}`, `type Engine struct{}`, `func NewEngine(cfg EngineConfig) *Engine`.
  - `internal/fibc/doc.go` : `func LimbsBitLen(limbs []uint64) uint64`.
  - `internal/cert/doc.go` : importe `internal/fibc`, expose un helper smoke interne utilisant `fibc.LimbsBitLen` et `func ExactBitlen(n uint64) uint64` minimal (remplacé en `Task 28`).
  - `internal/fib/doc.go` : importe `internal/arith`, `type Runner struct{ eng *arith.Engine }`, `func NewRunner(eng *arith.Engine) *Runner`.
  - `internal/cli/doc.go` : importe `internal/{arith,fib,fibc,cert}`, `type BuildInfo struct { Version, Commit, BuildDate string }`, `func Main(args []string, info BuildInfo) int` (touche les 4 imports internes et imprime la version sur `--version` afin que `go list` voie les 4 arêtes et que la couverture `J0` soit `>= 90 %`).

- [ ] **Step 1: Vérifier `.gitattributes` racine et créer les fichiers LF, ignore et licences sous `CPU_new/`**
  - Contrôler que `c:\Github\Prospection\.gitattributes` impose `* text=auto eol=lf` et `*.go text eol=lf`.
  - Créer `CPU_new/.gitattributes` (`* text=auto eol=lf`, `*.pgo`/`*.png`/`*.ico binary`), `CPU_new/.gitignore` (sans `.fibcalc_calibration.json`, conservant `!cmd/fibcalc/default.pgo`, `/coverage.*`, `build/`, `*.fibc`, `*.lucc`, `*.pair`, `*.cert.json`, `*.key`, `*.pem`, `*.seed`, `*.pub`, `rapid-*.fail`), `CPU_new/.dockerignore` (conserve `LICENSE`, `NOTICE`, `cmd/fibcalc/default.pgo`), `CPU_new/LICENSE` (copie verbatim Apache-2.0 de `CPU/LICENSE`), `CPU_new/NOTICE` (chemins `internal/bigfft/` mis à jour vers `internal/arith/`), `CPU_new/internal/arith/LICENSE` (copie verbatim BSD-3-Clause de `CPU/internal/bigfft/LICENSE`).

- [ ] **Step 2: Initialiser `CPU_new/go.mod` et `CPU_new/go.sum`**
  - Exécuter dans `CPU_new/` :
    ```powershell
    go mod init github.com/agbruneau/Fib/CPU
    go mod edit -go=1.26.1 -toolchain=none
    go get golang.org/x/sync@v0.22.0 golang.org/x/sys@v0.47.0 pgregory.net/rapid@v1.3.0
    ```
  - Ne pas lancer `go mod tidy` avant `Task 6` afin de conserver les 3 dépendances autorisées épinglées dans `go.mod`/`go.sum`.

- [ ] **Step 3: Écrire les tests smoke `J0` (échec attendu)**
  - Créer les `*_stub_test.go`, `cmd/fibcalc/main_test.go`, `cmd/generate-golden/main_test.go` et `test/e2e/e2e_test.go` (`TestE2EPlaceholderBuild` compilant `./cmd/fibcalc` et vérifiant `exit 0` sur `--version`).
  - Run : `cd CPU_new; go test ./...`
  - Expected : FAIL (packages/symboles absents).

- [ ] **Step 4: Implémenter le squelette compilable des 7 packages (conforme `revive` anti-stutter)**
  - Écrire `cmd/fibcalc/main.go`, `cmd/generate-golden/main.go` et `internal/{arith,fibc,cert,fib,cli}/doc.go` avec commentaires de package et de symboles exportés, sans aucun préfixe stutter (`Arith*`, `Fib*`, `FIBC*`, `Cert*`, `CLI*`).

- [ ] **Step 5: Vérifier compilation, DAG et couverture `>= 90 %`**
  - Run : `cd CPU_new; go build ./...; go vet ./...; go test -race -shuffle=on -count=1 -cover ./...; go list -f '{{.ImportPath}} -> {{.Imports}}' ./...`
  - Expected : PASS, 0 erreur, couverture `>= 90 %`, 7 arêtes internes exactes visibles.

- [ ] **Step 6: Commit**
  ```powershell
  git add CPU_new/
  git commit -m "chore(cpu-new): initialize module, licenses, and 7-package skeleton (J0.1)"
  ```

---

### Task 2: Porte d'architecture bijective `CPU_new/internal/arch_test.go`

**Files:**
- Create: `CPU_new/internal/arch_test.go`

**Interfaces:**
- Consumes: `go list -f '{{.ImportPath}}{{range .Imports}} {{.}}{{end}}' github.com/agbruneau/Fib/CPU/...`.
- Produces: `TestArchitectureLayering(t *testing.T)`, `TestCheckArchitectureGraphRejectsViolations(t *testing.T)` et `checkArchitectureGraph(graph, allowed map[string][]string) []string`.

- [ ] **Step 1: Écrire `TestCheckArchitectureGraphRejectsViolations` et `TestArchitectureLayering`**
  - Allowlist bijective exacte (9 packages, 7 arêtes) :
    - `cmd/fibcalc` → `["internal/cli"]`
    - `cmd/generate-golden` → `nil`
    - `internal` → `nil`
    - `internal/arith` → `nil`
    - `internal/cert` → `["internal/fibc"]`
    - `internal/cli` → `["internal/arith", "internal/cert", "internal/fib", "internal/fibc"]`
    - `internal/fib` → `["internal/arith"]`
    - `internal/fibc` → `nil`
    - `test/e2e` → `nil`
  - Assertions de `TestCheckArchitectureGraphRejectsViolations` : (1) graphe nominal → `0` violation ; (2) package non classé `internal/rogue` → rejet `"not in allowedImports"` ; (3) arête interdite `internal/arith -> internal/fib` → rejet `"architecture violation"` ; (4) arête morte `internal/fib` sans `internal/arith` → rejet `"no longer exists"` ; (5) package disparu `internal/cert` absent → rejet `"package ... no longer exists"`.

- [ ] **Step 2: Implémenter `moduleImports` (`exec.CommandContext(t.Context(), "go", "list", ...)`) et `checkArchitectureGraph`**

- [ ] **Step 3: Vérifier le passage au vert**
  - Run : `cd CPU_new; go test -v -race -count=1 -run 'TestArchitectureLayering|TestCheckArchitectureGraphRejectsViolations' ./internal/`
  - Expected : PASS (`len(graph) == 9`, `7` arêtes).

- [ ] **Step 4: Commit**
  ```powershell
  git add CPU_new/internal/arch_test.go
  git commit -m "test(cpu-new): add bijective architecture allowlist gate (J0.2)"
  ```

---

### Task 3: Suite autonome des 11 invariants & 11 témoins négatifs `CPU_new/internal/invariants_test.go`

**Files:**
- Create: `CPU_new/internal/invariants_test.go`

**Interfaces:**
- Consumes: arbre `CPU_new/` (`repoRoot(t)`), `go/ast`, `go/parser`, `go/token`, `go tool objdump -gnu`, `CPU_new/{go.mod,Makefile,Dockerfile,scripts/check.ps1}`.
- Produces: `TestRepoInvariants(t *testing.T)` (11 sous-tests `check*(rootDir string) []string`) et `TestInvariantCheckersRejectViolations(t *testing.T)` (11 sous-tests témoins négatifs sur `t.TempDir()`).

- [ ] **Step 1: Écrire `TestInvariantCheckersRejectViolations` (11 témoins négatifs sur `t.TempDir()`)**
  - Construire les directives témoins interdites par concaténation (`"//" + "nolint:gocyclo"`, `"#" + "nosec G115"`) pour éviter tout faux positif textuel.
  - **Double témoin négatif obligatoire pour `ZeroAVX512ZMM`** : (a) `scanObjdumpForZMM` rejette une fixture PROTO-04 synthétique en syntaxe GNU (`vaddpd %zmm1,%zmm0,%zmm0`) ET en syntaxe Plan 9 seule (`VMOVDQU64 0(AX), Z1`), tout en acceptant `X0..15`/`Y0..15`/`Zero` ; (b) sur `runtime.GOARCH == "amd64"`, désassemblage réel `go tool objdump -gnu -s 'AVX512|avx512|ieeeCLMUL' <tmpBin>` du binaire compilé vérifiant `symCount >= 1 && len(hits) >= 1` (`internal/runtime/gc/scan.expandAVX512_*`, `hash/crc32.ieeeCLMUL`).
  - Témoin négatif pour `NoNolintOrNosec` vérifiant qu'une chaîne littérale contenant les mots-clés est ignorée tandis qu'un commentaire Go (`f.Comments`) ou `.s` est rejeté.

- [ ] **Step 2: Implémenter les 11 fonctions `check*` et `TestRepoInvariants`**
  1. `checkEncodingAndLF(rootDir)` : `utf8.Valid`, 0 BOM, 0 `\r` sur `.go`, `.s`, `.md`, `.yml`, `.yaml`, `.sh`, `.ps1`, `Makefile`, `Dockerfile`, `tools.env`, `.gitattributes`, `.gitignore`, `.dockerignore` (exclut `.git`, `build`, `dist`, `*.pgo`, `*.png`, `*.ico`).
  2. `checkPowerShell51Rules(rootDir)` : lexer `*.ps1` ignorant `'...'`/`"..."` (échappement `` ` ``) et `#`/`<#...#>`, bannissant `??`, `??=`, `?.`, `&&`, `||`, `-Parallel`.
  3. `checkNoUnsafeImports(rootDir)` : AST `parser.ImportsOnly` sur tous `.go` (prod + tests), rejette `"unsafe"`.
  4. `checkNoLinkname(rootDir)` : rejette `(?m)^[ \t]*//go:linkname\b` sur tous `.go` (prod + tests) et `.s`.
  5. `checkNoNolintOrNosec(rootDir)` : parcourt **uniquement `f.Comments` AST** sur tous `.go` (prod + tests) + commentaires `.s` ; rejette `(?i)//\s*nolint\b` et `(?i)#\s*nosec\b`.
  6. `checkNoBusinessInitAndGlobalSync(rootDir)` : AST sur tous `.go` non-test ; (a) `0 func init()` ; (b) résout alias de `"sync"`/`"sync/atomic"` et rejette tout top-level `var` de type/init `sync.{Pool,Mutex,RWMutex,Once,OnceValue,OnceFunc,Map,Cond,WaitGroup}`, `atomic.*` ou `chan`, hors allowlist nominative stricte des 2 sites : `("internal/fib", "gcGlobalMu")` et `("internal/cert", "getBinetConstants")`.
  7. `checkNoReadMemStats(rootDir)` : AST sur tous `.go` non-test ; rejette `<runtimeAlias>.ReadMemStats`.
  8. `checkNoBase10OnBigResults(rootDir)` : AST sur tous `.go` non-test ; rejette `"math/big"` dans `internal/{arith,fib,cli}` et `cmd/fibcalc` ; dans `internal/fibc`, autorise `"math/big"` **uniquement** dans `internal/fibc/sci_fallback.go` et interdit toute référence `big.*` dans les signatures exportées ; rejette `.Text(10)`/`.Append(..., 10)` hors `cmd/generate-golden` et `internal/fibc/sci_fallback.go`.
  9. `checkDockerfileMakefileLdflagsParity(rootDir)` : extrait `-X\s+([A-Za-z0-9_./-]+)=` de `Makefile` et `Dockerfile` ; exige égalité stricte à `{"main.Version", "main.Commit", "main.BuildDate"}` + présence de `-pgo=auto` et `-trimpath`.
  10. `checkZeroAVX512ZMM(t, rootDir)` : `scanObjdumpForZMM` compte `^TEXT\s+`, décapage du préfixe `^\s*\S+:\d+\s+0x[0-9a-fA-F]+\s+[0-9a-fA-F]+\s+`, regex `\b(zmm|Z)([0-9]|[12][0-9]|3[01])\b`. Sur `amd64`, compile `./cmd/fibcalc` en `t.TempDir()`, exécute `go tool objdump -gnu -s '^(github\.com/agbruneau/Fib/CPU/|main\.)' <tmpBin>`, exige `symCount >= minModuleSymbols` (`const minModuleSymbols = 5` au squelette `J0`, porté à `20` en `Task 38`/`Task 39`) et `len(hits) == 0`.
  11. `checkDependencyCeiling(rootDir)` : parse `go.mod` en pur Go ; exige `module github.com/agbruneau/Fib/CPU`, `go 1.26.1`, 0 `toolchain`, directs ⊆ `{"golang.org/x/sync", "golang.org/x/sys", "pgregory.net/rapid"}`, 0 occurrence de `github.com/charmbracelet/`, `github.com/shirou/gopsutil`, `github.com/ncw/gmp`.

- [ ] **Step 3: Vérifier les 11 témoins négatifs**
  - Run : `cd CPU_new; go test -v -race -count=1 -run 'TestInvariantCheckersRejectViolations' ./internal/`
  - Expected : PASS (`11/11` sous-tests).

- [ ] **Step 4: Commit**
  ```powershell
  git add CPU_new/internal/invariants_test.go
  git commit -m "test(cpu-new): add 11 autonomous invariants and negative witnesses (J0.3)"
  ```

---

### Task 4: Outillage strict (`.golangci.yml`, `tools.env`, `check.ps1`, `check.sh`, `Makefile`, `Dockerfile`) & Porte de sortie `J0`

**Files:**
- Create: `CPU_new/.golangci.yml`, `CPU_new/scripts/tools.env`, `CPU_new/scripts/check.ps1`, `CPU_new/scripts/check.sh`, `CPU_new/Makefile`, `CPU_new/Dockerfile`

**Interfaces:**
- Consumes: `CPU_new/scripts/tools.env` (versions épinglées), `CPU_new/cmd/fibcalc` (`main.{Version,Commit,BuildDate}`, `-pgo=auto`).
- Produces: portes exécutables Windows (`scripts/check.ps1`) et WSL/Linux (`scripts/check.sh`), cibles `make` et image OCI multi-arch.

- [ ] **Step 1: Créer `CPU_new/.golangci.yml` et `CPU_new/scripts/tools.env`**
  - `.golangci.yml` (v2.15.0) : linters actifs (`govet` enable-all sauf `fieldalignment`, `errcheck`, `staticcheck`, `unused`, `ineffassign`, `revive` sans exclusion stutter, `gocyclo: 15`, `gocognit: 30`, `funlen: 100/50`, `whitespace`, `misspell: US`, `bodyclose`, `noctx`, `prealloc`, `gocritic`, `unparam`, `unconvert`, `nakedret`, `copyloopvar`, `gosec` excludes `[G104]`, `nolintlint`) + `formatters: [gofmt]` ; `exclusions.presets: [comments, legacy, std-error-handling]` (**sans `common-false-positives`**) ; **unique règle d'exclusion** `- path: _test\.go` (`[gocyclo, gocognit, funlen, gosec, unparam, noctx]`).
  - `scripts/tools.env` :
    - `GOLANGCI_LINT=github.com/golangci/golangci-lint/v2/cmd/golangci-lint@v2.15.0`
    - `GOVULNCHECK=golang.org/x/vuln/cmd/govulncheck@v1.7.0`
    - `GOSEC=github.com/securego/gosec/v2/cmd/gosec@v2.30.0`
    - `BENCHSTAT=golang.org/x/perf/cmd/benchstat@v0.0.0-20260825160852-19be9d8e6c70`

- [ ] **Step 2: Créer `CPU_new/Makefile` et `CPU_new/Dockerfile`**
  - `Makefile` : `LDFLAGS=-ldflags="-s -w -X main.Version=$(VERSION) -X main.Commit=$(COMMIT) -X main.BuildDate=$(BUILD_DATE)"` et `BUILD_FLAGS=$(LDFLAGS)` (ne jamais nommer la variable `GOFLAGS`), `-pgo=auto -trimpath` sur toutes les cibles `build*`, `security` exécutant `$(GO) run $(GOSEC) -tags purego ./...`, `pgo-profile` et `bench-baseline` ciblant `./internal/fib/` (`FastDoubling|MatrixExp`), `fuzz-smoke` couvrant les 10 fuzzers (§6), sans `run-calibrate`.
  - `Dockerfile` : 2 stages épinglés par digests OCI multi-arch (`golang:1.26-bookworm@sha256:9fdc884aacc3bec89b20ffc69f4bb369c78210e3e4f600387b5128b12c199f81`, `gcr.io/distroless/base-debian12@sha256:fabbf1c0c357a3d42550111351daed089b20a2c954df13ee2fcff60602515e84`), `CGO_ENABLED=0`, `-pgo=auto -trimpath -buildvcs=false`, `-X main.{Version,Commit,BuildDate}`, smoke test `/out/fibcalc --version`, copie `LICENSE` et `NOTICE`, `USER nonroot:nonroot`.

- [ ] **Step 3: Créer `CPU_new/scripts/check.ps1` (PS 5.1 strict) et `CPU_new/scripts/check.sh` (POSIX/WSL)**
  - Exiger `GOLANGCI_LINT`, `GOVULNCHECK`, `GOSEC` depuis `tools.env` ; enchaîner : `go build ./...`, contrôle `0 AVX-512 zmm` sur `amd64` via `go tool objdump -gnu -s '^(github\.com/agbruneau/Fib/CPU/|main\.)'` + double témoin négatif (PROTO-04 + `AVX512|avx512|ieeeCLMUL`, plancher `5` à `J0`), `go vet ./...`, `go test -race -shuffle=on -count=1 -coverprofile <tmp> ./...` (`-AllowNoRace` opt-out explicite sur `check.ps1`, 0 étape `gmp`), `golangci-lint run ./...`, `go run $GOSEC -tags purego ./...`, couverture `>= 90.0 %` (`[CultureInfo]::InvariantCulture` / `LC_ALL=C awk`), `govulncheck ./...`. Conserver `-CoverageOnly`/`--coverage-only` et `--print-go` (`check.sh`).

- [ ] **Step 4: Porte de sortie `J0` (exécution réelle Windows + WSL)**
  - Run :
    ```powershell
    powershell -NoProfile -File c:\Github\Prospection\CPU_new\scripts\check.ps1
    wsl bash -lc "cd /mnt/c/Github/Prospection/CPU_new && bash scripts/check.sh"
    ```
  - Expected : `Overall: PASS` sur Windows et WSL (`TestArchitectureLayering`, `11/11` `TestRepoInvariants`, `11/11` `TestInvariantCheckersRejectViolations`, `golangci-lint` 0, `gosec -tags purego` 0, couverture `>= 90 %`, `govulncheck` 0, `0 zmm` + double témoin PASS).

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/.golangci.yml CPU_new/scripts/ CPU_new/Makefile CPU_new/Dockerfile
  git commit -m "build(cpu-new): add strict lint, check gates, Makefile, and Dockerfile (J0.4)"
  ```

---

### Jalon `J1` — Palier 1 `internal/arith` (`Tasks 5..9`)

### Task 5: Représentation `Nat`, sentinelles et opérations linéaires

**Files:**
- Modify: `CPU_new/internal/arith/doc.go` (en-tête BSD-3-Clause **1/6** + documentation package ; conserver provisoirement les stubs `EngineConfig`/`Engine`/`NewEngine` jusqu'à `Task 7` pour garder le build global vert)
- Create: `CPU_new/internal/arith/errors.go`, `CPU_new/internal/arith/nat.go`, `CPU_new/internal/arith/nat_test.go`
- Delete: `CPU_new/internal/arith/arith_stub_test.go` (remplacé par `nat_test.go`)

**Interfaces:**
- Consumes: stdlib `errors`, `math`, `math/bits` (0 import interne, 0 `math/big` en prod).
- Produces:
  - Constantes : `ThresholdDisabled = -1`, `DefaultFFTThresholdBits = 220_000`, `DefaultFermatRecLimbs = 704`, `DefaultNTTThresholdLimbs = 192 << 20`, `DefaultNTTPlanCacheBytes = 64 << 20`, internes `limbBits = 64`, `maxAllocLimbs = math.MaxInt / 8`.
  - Sentinelles : `ErrEngineClosed`, `ErrInvalidFFTParams`, `ErrShapeMismatch`, `ErrNTTLimitExceeded`.
  - Type & méthodes : `type Nat []uint64`, `(x Nat) IsZero() bool`, `(x Nat) BitLen() int`, `(x Nat) Cmp(y Nat) int`, `(x Nat) Clone() Nat`.
  - Fonctions : `Trim(x Nat) Nat`, `Add(dst, x, y Nat) Nat`, `Sub(dst, x, y Nat) Nat`, `SubAbs(dst, x, y Nat) (Nat, bool)`, `AddUint64(dst, x Nat, y uint64) Nat`, `SubUint64(dst, x Nat, y uint64) Nat`, `Lsh(dst, x Nat, s int) Nat`, `Rsh(dst, x Nat, s int) Nat` ; internes `aliases(a, b Nat) bool`, `ensureCap(dst Nat, n int) Nat`, `addVWInPlace`, `subVWInPlace`.

- [ ] **Step 1: Écrire `nat_test.go` (rouge)**
  - `TestNatAliasingAndCapPreservation` : `Trim` sur `nil` et `[]uint64{0, 0}` préserve `cap(x) > 0` (`len == 0 && cap == origCap`) ; `aliases(a, b)` retourne `true` sur recouvrement exact et sur `a[:0]` issu de `b`, `false` sans panique si `cap == 0`/`nil`, et `false` sur deux tranches 3-index disjointes `buf[0:4:4]` vs `buf[4:8:8]` ; toutes les ops linéaires retournant `0` préservent `cap(dst)`.
  - `TestNatLinearOpsAgainstMathBig` : `Add`, `Sub` (et panique sur `x < y`), `SubAbs` (positif, négatif, égalité), `AddUint64`, `SubUint64`, `Lsh`/`Rsh` (in-place `dst == x`, `s <= 0`, multiples de 64, décalages `> BitLen` → `dst[:0]`), `Cmp`, `BitLen`, `Clone`.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/arith -run TestNat`
  - Expected : FAIL (symboles absents).

- [ ] **Step 3: Implémenter `doc.go`, `errors.go` et `nat.go`**
  - Porter l'en-tête BSD-3-Clause dans `doc.go` (`Derived from github.com/remyoudompheng/bigfft (BSD 3-Clause; see LICENSE in this directory)`).
  - Utiliser exclusivement `limbBits = 64` et `math/bits.{Add64,Sub64,Len64}` (jamais `bits.UintSize`).
  - `aliases`: `return cap(a) > 0 && cap(b) > 0 && &a[:cap(a)][cap(a)-1] == &b[:cap(b)][cap(b)-1]`.
  - `Lsh`/`Rsh` prennent `s int` (`kw := s / limbBits`, `kb := s % limbBits`, parcours top-down en `Lsh` + `clear(dst[:kw])`, bottom-up en `Rsh`, `0` cast `int ↔ uint`). `Sub` panique si borrow final `!= 0` ; `SubAbs` compare `x.Cmp(y)` et route vers `Sub`.

- [ ] **Step 4: Vérifier tests et compilation 32 bits**
  - Run : `cd CPU_new; go test -race -count=1 ./internal/arith -run TestNat; $env:GOOS='linux'; $env:GOARCH='386'; go build ./internal/arith; Remove-Item Env:GOOS,Env:GOARCH`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/arith/
  git commit -m "feat(arith): add Nat type, canonical Trim, aliasing guard, and linear ops"
  ```

---

### Task 6: Noyaux multi-mots (`arith_ref.go`, 11 noyaux `amd64`, 10 noyaux `arm64`, dispatch pré-résolu)

**Files:**
- Create: `CPU_new/internal/arith/arith_ref.go`, `CPU_new/internal/arith/arith_amd64.s`, `CPU_new/internal/arith/arith_arm64.s`, `CPU_new/internal/arith/kernels_amd64.go`, `CPU_new/internal/arith/kernels_arm64.go`, `CPU_new/internal/arith/kernels_purego.go`, `CPU_new/internal/arith/kernels_test.go`
- Modify: `CPU_new/internal/arith/nat.go` (brancher `addVV`/`subVV`/`addVW`/`subVW`/`shlVU`/`shrVU` compile-time, 0 global mutable)

**Interfaces:**
- Consumes: `golang.org/x/sys/cpu` (`kernels_amd64.go` uniquement), `math/bits`.
- Produces:
  - `arith_ref.go` (**0 build tag**, toujours compilé) : `addVVRef`, `subVVRef`, `addVWRef`, `subVWRef`, `shlVURef(z, x []uint64, s int) uint64`, `shrVURef(z, x []uint64, s int) uint64`, `addMulVVWRef`, `mulAddVWWRef(z, x []uint64, y, r uint64) uint64`, `addSubVVRef`, `negVVRef`.
  - `arith_amd64.s` (`//go:build amd64 && !purego`) — **11 noyaux** (`0 zmm`, `0 unsafe`) : `addVV`, `subVV`, `addVW`, `subVW`, `shlVU` (`s int`), `shrVU` (`s int`), `addMulVVW`, `mulAddVWW` (`MULQ` 4×), `addSubVV`, `negVV`, **`addMulVVWBMI2`** (`8×` `MULXQ`/`ADCXQ`/`ADOXQ`).
  - `arith_arm64.s` (`//go:build arm64 && !purego`) — **10 noyaux** ARMv8 (`R18`/`R28` préservés) : 9 baseline + **`mulAddVWW`**.
  - `type arithKernelTable struct` + `resolveArithKernels(forcePureGo bool) arithKernelTable`.

- [ ] **Step 1: Écrire `kernels_test.go` (rouge)**
  - `TestArithKernelsParity` : parité `resolveArithKernels(false)` vs `resolveArithKernels(true)` sur `n ∈ {0, 1, 2, 3, 4, 7, 8, 9, 15, 16, 17, 31, 32, 64, 129, 513}`, propagation complète `^uint64(0)`, `shlVU`/`shrVU` pour `s ∈ {0, 1, 31, 63, 64, 65, -1}` (`s &= 63`), `addSubVV` aliasé (`sum == x`, `diff == x`/`y`), `addMulVVWBMI2` avec retenues simultanées CF+OF sur 8+ limbs, `mulAddVWW` écrasant un `z` pré-rempli `0xDEADBEEF` sans le lire.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/arith -run TestArithKernels`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `arith_ref.go`, `arith_{amd64,arm64}.s`, `kernels_{amd64,arm64,purego}.go` et câbler `nat.go`**
  - `shlVU`/`shrVU` prennent `s int` (`ANDQ $63, SI` sur `amd64`, `AND $63` sur `arm64`, `s &= 63` en ref → élimine les 4 sites `#nosec G115` de décalage).
  - `addMulVVWBMI2` : boucle `8×` `MULXQ`/`ADCXQ`/`ADOXQ` avec `DX = y`, flush CF+OF avant `SUBQ $8, BX`, queue scalaire `0..7`, `0` registre vectoriel.
  - `kernels_amd64.go` résout `cpu.X86.HasBMI2 && cpu.X86.HasADX` dans `resolveArithKernels(forcePureGo bool)` (appelé une seule fois par `NewEngine`). Les ops linéaires de `nat.go` appellent directement les primitives compile-time (`addVV`, etc.) sans aucune variable globale mutable.

- [ ] **Step 4: Vérifier parité, `-tags purego -race`, cross-compile et `0 zmm`**
  - Run : `cd CPU_new; go test -race -count=1 ./internal/arith -run TestArithKernels; go test -tags purego -race -count=1 ./internal/arith -run TestArithKernels; $env:GOOS='linux'; $env:GOARCH='arm64'; go build ./internal/arith; $env:GOARCH='386'; go build ./internal/arith; Remove-Item Env:GOOS,Env:GOARCH`
  - Expected : PASS sur toutes les cibles.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/arith/
  git commit -m "feat(arith): add 11 amd64 and 10 arm64 multi-word kernels with pure-Go ref"
  ```

---

### Task 7: `Engine`, concurrence lock-free (`workersInUse`), `scratchPools` binaires et `bindCancelToken`

**Files:**
- Create: `CPU_new/internal/arith/pools.go`, `CPU_new/internal/arith/engine.go`, `CPU_new/internal/arith/engine_test.go`
- Modify: `CPU_new/internal/arith/doc.go` (retirer le stub `EngineConfig`/`Engine`/`NewEngine` déplacé dans `engine.go`)

**Interfaces:**
- Consumes: `context`, `math/bits`, `runtime`, `sync`, `sync/atomic`, `arithKernelTable`.
- Produces:
  - `type EngineConfig struct { Workers, FFTThresholdBits, FermatRecThreshold, NTTThresholdLimbs, NTTPlanCacheMaxBytes int; ForcePureGo bool }`
  - `type MulOpts struct { FFTThresholdBits int; CompactNTT, ForceFFT, ForceNTT bool; FreeX, FreeY func() }`
  - `type Engine struct` (0 global : `cfg`, `maxParallelFFTDepth`, `workersInUse atomic.Int64`, `closed atomic.Bool`, `arithOps`, `pools *scratchPools`).
  - `NewEngine(cfg EngineConfig) *Engine`, `(*Engine).Workers() int`, `(*Engine).NTTThresholdLimbs() int`, `(*Engine).Close() error`, `(*Engine).WarmForProductLimbs(productLimbs int)`, `(*Engine).ReserveLargeCap(productLimbs int) func()`, `(*Engine).PurgeLargePools()`, `(*Engine).TryAcquireWorker() bool`, `(*Engine).ReleaseWorker()`, `(*Engine).Parallel2(fn1, fn2 func() error) error`, `(*Engine).Parallel3(fn1, fn2, fn3 func() error) error`, `(*Engine).ParallelFor(total, minChunk int, fn func(lo, hi int))`.
  - Internes : `bindCancelToken(ctx context.Context) (*atomic.Bool, func() bool, error)`, `bucketIndex(sizes []int, size int) int`, `scratchPools`.

- [ ] **Step 1: Écrire `engine_test.go` (rouge)**
  - `TestEngineConfigAndClose` : normalisation tri-état (`0` → défaut, `< 0` → `ThresholdDisabled`, `> 0` → override ; `Workers <= 0` → `max(1, runtime.GOMAXPROCS(0))`), `Close()` idempotent et concurrent, appels ultérieurs → `ErrEngineClosed`.
  - `TestEngineNonBlockingAntiDeadlock` : `Workers == 1` → `TryAcquireWorker() == false` ; imbrication 4 niveaux (`Parallel3` → `Parallel2` → `ParallelFor`) avec `Workers = 2` sans blocage ; propagation panique après `wg.Wait()`.
  - `TestPoolsBinarySearchAndLifecycle` : bords de `bucketIndex` sur les 6 tables, `ReserveLargeCap` (idempotent, imbriqué, no-op `<= 16M` / `386`), `PurgeLargePools` concurrent sans invalider tranches empruntées, `WarmForProductLimbs` monotone par `*Engine`.
  - `TestBindCancelTokenZeroAlloc` : `testing.AllocsPerRun == 0` sur `context.Background()`, activation `flag.Load()` sur `cancel()` sans goroutine persistante, contexte déjà annulé → `ctx.Err()`.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/arith -run 'TestEngine|TestPools|TestBindCancel'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `pools.go` et `engine.go`**
  - `bucketIndex(sizes []int, size int) int` : recherche binaire pure `int` (`lo + (hi-lo)/2`, élimine les 6 sites `#nosec G115` de sélection de bucket).
  - `scratchPools` : `wordSizes` (`64..16M`), `largeWordSizes` (`20M..512M`, `largeWordPoolEnabled = bits.UintSize == 64`), `fermatSizes` (`32..2M`), `sliceSizes` (`8..262144`), `bumpTierCaps` (`4096..16M`). `WarmForProductLimbs` dérive les buckets directement de `productLimbs` (0 `log2Phi`, ne préchauffe jamais `> 16M`).
  - `TryAcquireWorker()` : boucle CAS lock-free sur `workersInUse` bornée à `int64(e.cfg.Workers - 1)` (0 `chan`, 0 mutex).
  - `bindCancelToken` : retourne `(nil, noopStopBool, nil)` si `ctx == nil || ctx.Done() == nil` (`0 alloc`), sinon `context.AfterFunc` retournant son `stop` directement sans closure wrapper.

- [ ] **Step 4: Vérifier tests `-race`**
  - Run : `cd CPU_new; go test -race -shuffle=on -count=1 ./internal/arith -run 'TestEngine|TestPools|TestBindCancel'`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/arith/
  git commit -m "feat(arith): add Engine, lock-free workersInUse, binary-search scratchPools, and AfterFunc cancel"
  ```

---

### Task 8: Multiplication et carré Palier 1 (`basicMul`, `basicSqr`, Karatsuba non signé symétrique)

**Files:**
- Create: `CPU_new/internal/arith/karatsuba.go`, `CPU_new/internal/arith/karatsuba_test.go`
- Modify: `CPU_new/internal/arith/engine.go` (ajouter `Mul` et `Sqr` Palier 1)

**Interfaces:**
- Consumes: `Engine`, `Engine.arithOps`, `Engine.pools`, `Nat`, `Trim`, `aliases`, `SubAbs`.
- Produces:
  - Constantes internes : `basicSqrThreshold = 12`, `karatsubaThreshold = 40`, `karatsubaSqrThreshold = 80`.
  - Méthodes `*Engine` : `Mul(ctx context.Context, dst, x, y Nat, opts MulOpts) (Nat, error)`, `Sqr(ctx context.Context, dst, x Nat, opts MulOpts) (Nat, error)`.
  - Internes : `mulTier1`, `sqrTier1`, `basicMul`, `basicSqr`, `karatsubaLen`, `karatsubaMul`, `karatsubaSqr`, `karatsubaTile`, `karatsubaAdd`.

> **Précision algébrique par rapport au libellé de la spec §5.1 :** ce plan retient la convention symétrique `(x0 - x1)(y0 - y1)` (`SubAbs(x0, x1)` et `SubAbs(y0, y1)`), où $x_0 y_1 + x_1 y_0 = z_0 + z_2 - (x_0 - x_1)(y_0 - y_1)$. Par conséquent, après accumulation de `z0 + z2` dans `z1`, **`negX != negY` additionne `pMid`** et **`negX == negY` soustrait `pMid`** (avec garantie $z_1 \ge 0$). Cette convention unifie `karatsubaMul` et `karatsubaSqr` (où `negX == negY` soustrait toujours `pMid`) sans inversion possible.

- [ ] **Step 1: Écrire `karatsuba_test.go` (rouge)**
  - `TestTier1KaratsubaThresholdsAndTiling` : frontières `n ∈ {0, 1, 2, 11, 12, 13, 39, 40, 41, 79, 80, 81, 127, 128, 129, 256, 543, 1024, 2048}` et pavage asymétrique `(500, 1)`, `(500, 39)`, `(500, 40)`, `(500, 41)`, `(500, 123)`, `(543, 271)`, `(1000, 128)`.
  - `TestTier1KaratsubaAliasingAndSigns` : 4 cas adversaires de signe (`x0 > x1`/`x0 < x1` × `y0 > y1`/`y0 < y1`, `x0 == x1`, all-ones, creux `1 << k`, zéro), `dst == x`, `dst == y`, `dst == x == y`, préservation `cap(dst)` sur résultat nul, immutabilité des entrées, `FreeX`/`FreeY` invoqués au plus une fois (y compris sur zéro), `ctx` annulé → `ctx.Err()`, `Engine` fermé → `ErrEngineClosed`.
  - `FuzzMul` et `FuzzSqr` contre `math/big.Int.Mul` (`math/big` uniquement dans `*_test.go`).
  - `BenchmarkArithTier1/{Mul,Sqr}/{8,24,48,96,192,384,543,1024,2048}_limbs` avec sélecteur `ARITH_BENCH_IMPL=mathbig` pour comparaison directe `benchstat`.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/arith -run 'TestTier1'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `karatsuba.go` et câbler `Engine.Mul`/`Sqr`**
  - Garde en entrée : `e.closed.Load()` → `ErrEngineClosed` ; `ctx != nil && ctx.Err() != nil` → `ctx.Err()` ; `Trim(x)`/`Trim(y)` ; si zéro → appeler `FreeX`/`FreeY` (once) et retourner `dst[:0], nil` ; si `aliases(dst, x) || aliases(dst, y)` → `dst = nil`.
  - `basicMul` : ligne 0 par `ops.mulAddVWW` (zéro `clear(z)` préalable), lignes `1..ny-1` par `ops.addMulVVW` (résolu `addMulVVWBMI2` sur BMI2+ADX).
  - `basicSqr(z, x, t)` (`len(t) >= 2*n`) : diagonale `bits.Mul64(xi, xi)` dans `z`, produits croisés dans `t[1:2*n-1]`, doublement `ops.shlVU(..., 1)`, somme `ops.addVV`.
  - Scratch plat unique **`4*n + 256` limbs** acquis sur `e.pools` (`0` allocation récursive).
  - `karatsubaMul(z, x, y, scratch)` (`k` pair, `n2 = k/2`) :
    1. `dx, negX := SubAbs(z[0:n2], x[:n2], x[n2:])` et `dy, negY := SubAbs(z[n2:k], y[:n2], y[n2:])` (padding zéros jusqu'à `n2`).
    2. `pMid := scratch[:k]` ← récursion `(dx, dy)` avec `scratch[k:]` (sauté si `dx` ou `dy` nul).
    3. `z0 := z[:k]` ← `(x[:n2], y[:n2])`, `z2 := z[k:2*k]` ← `(x[n2:], y[n2:])`.
    4. `z1 := scratch[k : 2*k+2]` ← accumuler **`z0 + z2` d'abord**, puis `if negX != negY { z1 += pMid } else { z1 -= pMid }`, puis `karatsubaAdd(z[n2:], z1)`.
  - `karatsubaSqr` : `dx, _ := SubAbs(...)`, `pMid = dx^2`, toujours `z1 = z0 + z2 - pMid`. Pavage asymétrique en bandes de largeur `k = karatsubaLen(n, karatsubaThreshold)`. Respecter `gocyclo <= 15` et `funlen <= 100`.

- [ ] **Step 4: Exécuter tests unitaires et fuzz courts**
  - Run : `cd CPU_new; go test -race -shuffle=on -count=1 ./internal/arith; go test ./internal/arith -fuzz=^FuzzMul$ -fuzztime=10s; go test ./internal/arith -fuzz=^FuzzSqr$ -fuzztime=10s`
  - Expected : PASS, 0 race, 0 crash.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/arith/
  git commit -m "feat(arith): implement Tier 1 basicMul, basicSqr, and symmetric Karatsuba with flat scratch"
  ```

---

### Task 9: Porte de sortie `J1` (Parité, Fuzz, `BenchmarkArithTier1` vs `math/big`, Risque `R1`)

**Files:**
- Modify (uniquement si réglage de seuils `R1` requis): `CPU_new/internal/arith/karatsuba.go`

**Interfaces:**
- Consumes: `Tasks 5..8`, `CPU_new/scripts/tools.env` (`BENCHSTAT`), `CPU_new/scripts/check.ps1`.
- Produces: validation chiffrée du Palier 1 ouvrant le jalon `J2`.

- [ ] **Step 1: Parité `ForcePureGo` vs ASM et fuzzing prolongé**
  - Run : `cd CPU_new; go test -race -shuffle=on -count=1 ./internal/arith; go test -tags purego -race -count=1 ./internal/arith; go test ./internal/arith -fuzz=^FuzzMul$ -fuzztime=30s; go test ./internal/arith -fuzz=^FuzzSqr$ -fuzztime=30s`
  - Expected : PASS.

- [ ] **Step 2: Benchmark ABBA `BenchmarkArithTier1` vs `math/big` (9 tailles × Mul/Sqr)**
  - Exécuter 1 warm-up jeté + 4 blocs alternés A→B→B→A (`-count=2 -benchtime=1s`) entre `ARITH_BENCH_IMPL=mathbig` (A) et défaut `arith` (B) sur `^BenchmarkArithTier1/(Mul|Sqr)/(8|24|48|96|192|384|543|1024|2048)_limbs$`, puis charger `$BENCHSTAT` en PS 5.1 et analyser :
    ```powershell
    cd CPU_new
    $BENCHSTAT = ((Select-String '^BENCHSTAT=' scripts/tools.env).Line -split '=', 2)[1]
    go run $BENCHSTAT mathbig.txt arith.txt
    ```
  - **Critère bloquant `J1`** : aucun delta `sec/op > +2 %` (`p < 0,05`) sur la plage `F(100K)` (`<= 543` limbs) ; `0` allocation récursive dans Karatsuba.

- [ ] **Step 3: Plan de repli `R1` (si dépassement `> +2 %`, `p < 0,05` sur `<= 543` limbs)**
  1. Ajuster `basicSqrThreshold`/`karatsubaThreshold`/`karatsubaSqrThreshold`, vérifier l'inlining/BCE et le pipeline `addMulVVWBMI2`.
  2. Si insuffisant : ajouter Toom-3 sur `[]uint64` au-dessus de `~256` limbs.
  3. **Dernier recours (STOP — décision utilisateur requise, cf. `User Review Required`)** : délégation 64 bits à `math/big` par copie `O(n)`.

- [ ] **Step 4: Porte `check.ps1` et cross-compile `386`/`arm64`**
  - Run : `powershell -NoProfile -File c:\Github\Prospection\CPU_new\scripts\check.ps1; cd CPU_new; $env:GOOS='linux'; $env:GOARCH='386'; go build ./...; $env:GOARCH='arm64'; go build ./...; Remove-Item Env:GOOS,Env:GOARCH`
  - Expected : `Overall: PASS`.

- [ ] **Step 5: Commit (si seuils ajustés)**
  ```powershell
  git add CPU_new/internal/arith/karatsuba.go
  git commit -m "perf(arith): tune Tier 1 Karatsuba thresholds to meet J1 gate"
  ```

---

### Jalon `J2` — Paliers 2 & 3 `internal/arith` (`Tasks 10..15`)

### Task 10: `Bump` scopé, capacité `386`-safe et anneau `fermat` (`[]uint64`)

**Files:**
- Create: `CPU_new/internal/arith/bump.go`, `CPU_new/internal/arith/fermat.go` (**BSD-3-Clause 2/6**), `CPU_new/internal/arith/bump_test.go`, `CPU_new/internal/arith/fermat_test.go`
- Modify: `CPU_new/internal/arith/engine.go` (ajouter `Engine.AcquireBump(capLimbs int) *Bump`)

**Interfaces:**
- Consumes: `Engine`, `scratchPools`, `Nat`, `Trim`, `arithKernelTable`, `limbBits = 64`, `maxAllocLimbs = math.MaxInt / 8`.
- Produces:
  - `type Bump struct` (porte `pools *scratchPools` non exporté) : `Reset()`, `Cap() int`, `Remaining() int`, `Release()`, `Discard()`, internes `save()`, `restore()`, `alloc()`, `allocUnsafe()` (3-index slicing `buf[off:end:end]`).
  - `(*Engine).AcquireBump(capLimbs int) *Bump`, `EstimateTransformBumpCapacity(targetLimbs int) int` (plafonné `<= maxAllocLimbs`).
  - `type fermat []uint64` : `norm`, `divByPow2(s int)`, `Shift`, `ShiftHalf`, `twistChunkIntoFermat`, `Add`, `Sub`, `fermatAddSub`, `reduceTo`, `negateFermat`, `extractSignedCoeff`, `recombineNegacyclicFermatsTo`.

- [ ] **Step 1: Écrire `bump_test.go` et les tests de base `fermat_test.go` (rouge)**
  - `TestBumpThreeIndexDisjoint` : `save`/`restore` imbriqués, deux allocations adjacentes `a, b` vérifient `aliases(a, b) == false` et `append` sur `a` ne corrompt pas `b`, fallback heap sans altérer `offset`, `Release` → `e.pools`, `Discard` → 0 remise en pool, `nil`-safety ; `EstimateTransformBumpCapacity` monotone et bornée `<= math.MaxInt/8`.
  - `TestFermatRingOps` : `norm`, `divByPow2(s int)` (`s ∈ {0, 1, 7, 63}`), `Shift`, `ShiftHalf`, `twistChunkIntoFermat` (normal/wrapped), `Add`/`Sub`/`fermatAddSub` (`sum == x`), `reduceTo` (panique post-condition `"len(z) > 2n+1"`), validés mod $2^{64n}+1$ contre `math/big` en test.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/arith -run 'TestBump|TestFermatRing'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `bump.go`, la base de `fermat.go` (en-tête BSD-3-Clause) et `Engine.AcquireBump`**
  - `divByPow2(s int)` et `Shift`/`twistChunk*` passent `s int`/`kb int` directement à `shlVU`/`shrVU` (`0 #nosec G115`).
  - `Bump` s'approvisionne exclusivement sur `e.pools` (0 `sync.Pool` global) et borne toute capacité à `maxAllocLimbs`.

- [ ] **Step 4: Vérifier tests `-race` et `linux/386`**
  - Run : `cd CPU_new; go test -race -count=1 ./internal/arith -run 'TestBump|TestFermatRing'; $env:GOOS='linux'; $env:GOARCH='386'; go build ./internal/arith; Remove-Item Env:GOOS,Env:GOARCH`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/arith/
  git commit -m "feat(arith): add Engine-scoped Bump allocator and []uint64 Fermat ring arithmetic"
  ```

---

### Task 11: Palier 2 Fermat FFT récursive (`fft.go`, `fft_core.go`, `fft_recursion.go`, `fft_poly.go`)

**Files:**
- Create: `CPU_new/internal/arith/fft.go` (**BSD-3-Clause 3/6**), `CPU_new/internal/arith/fft_core.go` (**BSD-3-Clause 4/6**), `CPU_new/internal/arith/fft_recursion.go` (**BSD-3-Clause 5/6**), `CPU_new/internal/arith/fft_poly.go` (**BSD-3-Clause 6/6**), `CPU_new/internal/arith/fft_test.go`
- Modify: `CPU_new/internal/arith/fermat.go` (récursion négacyclique `>= 704`, `k'` non plafonné, repli cyclique avec `*Engine` + `cancel *atomic.Bool` + retour `error`), `CPU_new/internal/arith/engine.go` (câbler Palier 2 dans `Mul`/`Sqr` sans plancher caché `1800`), `CPU_new/internal/arith/fermat_test.go`

**Interfaces:**
- Consumes: `Engine`, `scratchPools`, `Bump`, `fermat`, `mulTier1`/`sqrTier1` (feuille `<= FermatRecThreshold`, 0 `math/big`), `bindCancelToken`.
- Produces:
  - `type PolValues struct` (exporté, porte `pools *scratchPools` & `readOnly bool` non exportés ; `(*PolValues).Release()`).
  - `(*Engine).MulFFT(ctx context.Context, dst, x, y Nat) (Nat, error)`, `(*Engine).SqrFFT(ctx context.Context, dst, x Nat) (Nat, error)`.
  - Internes : `fftParams(limbs int) (k, m int)`, `valueSize(k, m, extra int) (int, error)`, `fourierBase`, `fourierRecursiveStep`, `fourierSequential`, `executeReconstruction`, `poly`, `runPointwiseMulSlices`, `runPointwiseSqrSlices`.

- [ ] **Step 1: Écrire les tests rouges dans `fermat_test.go` et `fft_test.go`**
  - `TestFFTMulSqrParity` : `64`, `512`, `3500`, `12_000`, `40_000` limbs contre `math/big`, aliasing `dst == x`/`y`, `x == 0`.
  - `TestFermatRecursiveNegacyclicAndBumpRace` : `FermatRecThreshold: 32` et `704`, croissance `k'` non plafonnée, repli cyclique (`n` impair `v2 < 2`), **stress `-race` sur `runPointwise{Mul,Sqr}Slices` avec `Workers >= 4`** prouvant qu'aucun `*Bump` n'est partagé entre goroutines (et `0 alloc` en séquentiel `Workers == 1` via `save/restore`).
  - `TestFFTCancelPanicPolicyAndThresholds` : annulation en vol (`context.Canceled`, 0 fuite pool), `0 defer recover()` sur les entrées publiques, préconditions → `ErrInvalidFFTParams`/`ErrEngineClosed`, re-panique propre depuis un worker `parallelSteal`, `MulOpts{FFTThresholdBits: -1}` force Palier 1, `FFTThresholdBits: 64` active Fermat sans plancher caché `1800`.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/arith -run 'TestFFT|TestFermatRecursive'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `fft*.go`, compléter `fermat.go` et `engine.go`**
  - En-têtes BSD-3-Clause sur les 4 fichiers `fft*.go` ; niveaux `k`, `size`, `depth` typés `int` (`0 #nosec G115`).
  - `valueSize(k, m, extra int) (int, error)` borne `words <= maxAllocLimbs` et retourne `ErrInvalidFFTParams` en erreur (0 panique précondition).
  - Scinder `fourierBase` (`size <= 2`) et `fourierRecursiveStep` pour tenir `gocyclo <= 15` et `funlen <= 100`.
  - Propager `*Engine` + `cancel *atomic.Bool` dans toute la récursion Fermat (`fourierNegacyclicInner` retourne `error`, `0 panic(err)`). En worker goroutine de `runPointwise*Slices`, acquérir un `*Bump` dédié via `eng.AcquireBump` et le relâcher en `defer`. Confiner `defer recover()` exclusivement au transport inter-goroutines (`parallelSteal`, `fourierAsyncWorker` → `finishAndRepanic`).

- [ ] **Step 4: Vérifier tests `-race` et `linux/386`**
  - Run : `cd CPU_new; go test -race -shuffle=on -count=1 ./internal/arith; $env:GOOS='linux'; $env:GOARCH='386'; go build ./internal/arith; Remove-Item Env:GOOS,Env:GOARCH`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/arith/
  git commit -m "feat(arith): implement Tier 2 recursive Fermat FFT on []uint64 with Engine-owned pools"
  ```

---

### Task 12: `FermatPlan` et `LocalFFTCache` (stack `[14]`, read-only)

**Files:**
- Create: `CPU_new/internal/arith/fft_plan.go`
- Modify: `CPU_new/internal/arith/fft_test.go`, `CPU_new/internal/arith/doc.go`

**Interfaces:**
- Consumes: `Engine`, `Bump`, `PolValues`, `poly`, `fftParams`, `valueSize`, `runPointwise*`, `bindCancelToken`.
- Produces:
  - `type FermatPlan struct` : `(*Engine).NewFermatPlan(targetLimbs int) (FermatPlan, error)`, `(FermatPlan).Forward(ctx context.Context, x Nat, bump *Bump) (*PolValues, error)`, `(FermatPlan).SqrInverseInPlace(ctx context.Context, dst Nat, pv *PolValues, bump *Bump) (Nat, error)`, `(FermatPlan).MulInverse(ctx context.Context, dst Nat, a, b *PolValues, bump *Bump) (Nat, error)`, `(FermatPlan).MulInverseInPlace(ctx context.Context, dst Nat, a, b *PolValues, bump *Bump) (Nat, error)`.
  - `type LocalFFTCache struct` (valeur stack `[14]localFFTEntry` + `overflow []*PolValues`, 0 mutex) : `NewLocalFFTCache(plan FermatPlan, bump *Bump) LocalFFTCache`, `(*LocalFFTCache).Get(ctx context.Context, x Nat) (*PolValues, error)`, `(*LocalFFTCache).Release()`.

- [ ] **Step 1: Écrire les tests rouges dans `fft_test.go`**
  - `TestFermatPlanAndLocalFFTCache` : `targetLimbs <= 0` → `ErrInvalidFFTParams`, `Engine` fermé → `ErrEngineClosed`, `Forward` + `SqrInverseInPlace`/`MulInverse`/`MulInverseInPlace`, `ErrShapeMismatch` entre plans de formes `(k, nLimbs)` distinctes, déduplication `LocalFFTCache` par pointeur+`len` puis `slices.Equal`, capacité `[14]` sans alloc du conteneur + débordement `>= 15` libéré par `Release()`, rejet `ErrInvalidFFTParams` si une vue `readOnly` de `LocalFFTCache.Get` est passée à `*InPlace`, `Release()` idempotent.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/arith -run 'TestFermatPlanAndLocalFFTCache'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `fft_plan.go`**
  - `SqrInverseInPlace`/`MulInverseInPlace` rejettent `pv.readOnly` (`ErrInvalidFFTParams`) et forme incompatible (`ErrShapeMismatch`).
  - `LocalFFTCache.Get` positionne `pv.readOnly = true` sur chaque entrée mise en cache ; `Release()` libère les entrées stack + `overflow` vers `e.pools`.

- [ ] **Step 4: Vérifier tests `-race`**
  - Run : `cd CPU_new; go test -race -shuffle=on -count=1 ./internal/arith -run 'TestFermatPlanAndLocalFFTCache'`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/arith/
  git commit -m "feat(arith): add FermatPlan and stack-allocated read-only LocalFFTCache"
  ```

---

### Task 13: Fondations Palier 3 NTT (primes, `ntt_ref.go`, 20 noyaux `amd64`, 20 noyaux `arm64`, dispatch `[3]`)

**Files:**
- Create: `CPU_new/internal/arith/ntt_primes.go`, `CPU_new/internal/arith/ntt_ref.go`, `CPU_new/internal/arith/ntt_amd64.s`, `CPU_new/internal/arith/ntt_arm64.s`, `CPU_new/internal/arith/ntt_kernels_test.go`
- Modify: `CPU_new/internal/arith/kernels_amd64.go`, `CPU_new/internal/arith/kernels_arm64.go`, `CPU_new/internal/arith/kernels_purego.go`, `CPU_new/internal/arith/engine.go` (champ `nttOps nttKernelTable`)

**Interfaces:**
- Consumes: `math`, `math/bits`, `golang.org/x/sys/cpu` (`kernels_amd64.go`), `maxAllocLimbs`.
- Produces:
  - `ntt_primes.go` : $P_1 = 2^{64}-2^{32}+1$, $P_2 = 2^{64}-2^{40}+1$, $P_3 = 2^{64}-241\cdot 2^{32}+1$, constantes Montgomery/Garner 192b, `next5Smooth(minLen int) (n, r0, k int)` (`10 <= k <= 32`, `cand <= uint64(maxAllocLimbs)`, `k int`).
  - `ntt_ref.go` (**0 build tag**) : primitives pure Go Radix-2/3/4/5, SmallStages, Pointwise Sqr/Mul, `garnerStage1X2Ref`, `garnerCarryPass1ChunkWithCarryRef`.
  - **20 noyaux `ntt_amd64.s`** (BMI2/ADX, `0 zmm`) et **20 noyaux `ntt_arm64.s`** (ARMv8) répartis en 5 familles exactes : `ntt{DIF,DIT}Radix4StageP{1,2,3}*` (6), `ntt{DIF,DIT}SmallStagesP{1,2,3}*` (6), `nttPointwise{Sqr,Mul}P{1,2,3}*` (6), `garnerStage1X2*` (1), `garnerCarryPass1ChunkWithCarry*` (1) ; `type nttKernelTable struct` à tableaux `[3]` indexés par `primeIdx` (`0 switch primeIdx`, `0` atomic global).

- [ ] **Step 1: Écrire `ntt_kernels_test.go` (rouge)**
  - `TestNTTPrimesAndNext5Smooth` : identités $P_1, P_2, P_3$, racines primitives, inverses Garner (`p1InvP2 * P1 ≡ 1 mod P2`, `p12InvP3 * P1*P2 ≡ 1 mod P3`, `p12Hi*2^64 + p12Lo == P1*P2`), bords `next5Smooth` (`r0 ∈ {1, 3, 5}`, dépassement `> maxAllocLimbs` → `(0, 0, 0)`).
  - `TestNTTKernelsParity20` : parité `ForcePureGo: true` vs `false` sur chacun des **20 noyaux NTT** (longueurs `0..256`, valeurs extrêmes `0, 1, p-1, ^uint64(0)`, carry `(^uint64(0), 1)`).
  - Propriétés `rapid` sur `mulModP1Goldilocks`, `mulModP2Solinas`, `mulMontP3` et reconstruction CRT 192 bits.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/arith -run 'TestNTTPrimes|TestNTTKernels'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `ntt_primes.go`, `ntt_ref.go`, `ntt_{amd64,arm64}.s` et mettre à jour `kernels_*.go` + `engine.go`**
  - Porter les 20 noyaux ASM sur `[]uint64` (`0 zmm`, `R18`/`R28` préservés sur `arm64`, `0 unsafe`). Fallback transparent vers `ntt_ref.go` si `amd64` sans `BMI2 && ADX`.

- [ ] **Step 4: Vérifier parité, `-tags purego -race` et cross-compilations**
  - Run : `cd CPU_new; go test -race -count=1 ./internal/arith -run 'TestNTTPrimes|TestNTTKernels'; go test -tags purego -race -count=1 ./internal/arith -run 'TestNTTPrimes|TestNTTKernels'; $env:GOOS='linux'; $env:GOARCH='arm64'; go build ./internal/arith; $env:GOARCH='386'; go build ./internal/arith; Remove-Item Env:GOOS,Env:GOARCH`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/arith/
  git commit -m "feat(arith): add 3x64 NTT primes, ref kernels, 20 amd64/arm64 ASM kernels, and [3] dispatch"
  ```

---

### Task 14: Moteur NTT 4-step, `nttPlanCache` LRU, Garner direct `[]uint64`, `SqrNTT` (`freeX`) et `MulNTTFinal`

**Files:**
- Create: `CPU_new/internal/arith/ntt_plan.go`, `CPU_new/internal/arith/ntt_4step.go`, `CPU_new/internal/arith/ntt_3p64.go`, `CPU_new/internal/arith/ntt_test.go`
- Modify: `CPU_new/internal/arith/engine.go` (champ `nttPlans *nttPlanCache`, drain dans `Close()`, dispatch Palier 3 dans `Mul`/`Sqr`)

**Interfaces:**
- Consumes: `Engine`, `Engine.nttOps`, `Engine.pools`, `ntt_primes.go`, `ntt_ref.go`, `Nat`, `Trim`, `aliases`, `bindCancelToken`.
- Produces:
  - `nttPlanCache` LRU (`maxEntries = 18`, `maxBytes = cfg.NTTPlanCacheMaxBytes`, défaut `64 MiB`, `< 0` désactivé ; `newNTTPlan` calculé hors verrou puis dédupliqué ; `clear()` sur `Engine.Close()`).
  - Méthodes `*Engine` de dispatch borné (`_ = tw1[step-1]`, `_ = src[len(dst)-1]`).
  - `(*Engine).SqrNTT(ctx context.Context, dst, x Nat, freeX func()) (Nat, error)`
  - `(*Engine).MulNTTFinal(ctx context.Context, dst, x, y Nat, freeX, freeY func(), compact bool) (Nat, error)`

- [ ] **Step 1: Écrire `ntt_test.go` (rouge)**
  - `TestNTTAccuracyDirectAndCompact` : `SqrNTT` et `MulNTTFinal` (Direct & Compact) vs `math/big` sur tailles `1..16384` limbs, longueurs asymétriques et `r0 ∈ {1, 3, 5}`.
  - `TestNTTAliasingAndEarlyFreeX` : `dst == x`, `dst == y`, `dst == x == y` (Prime 1 n'écrase jamais `x`/`y` avant Prime 2/3) ; zéro retourne `dst[:0]` préservant `cap(dst)` et appelle `freeX`/`freeY` une fois ; **`SqrNTT(..., freeX)` invoque `freeX` exactement 1 fois après `nttColForwardStripMined` du Premier 3** (et au plus 1 fois sur erreur/annulation) ; idem `freeX`/`freeY` sur `MulNTTFinal` Direct & Compact.
  - `TestNTTPlanCacheLRUAndCancel` : éviction `> 18` entrées et `> maxBytes`, désactivation `-1`, 8 goroutines concurrentes sur la même clé sous `-race`, `Close()` vide le cache, annulation `ctx` mi-calcul sans fuite pool, dépassement `next5Smooth` → `ErrNTTLimitExceeded`.
  - `TestNTT32KAllocsBudget` : `testing.AllocsPerRun` après 1 warm-up sur `32K_words` strictement **`< 100 allocs/op`** pour `SqrNTT`, `MulNTTFinal` Direct et `MulNTTFinal` Compact sur `GOMAXPROCS` complet.
  - `FuzzNTTMulSqr` contre `math/big`.
  - `BenchmarkNTT/{SqrNTTTo,MulNTTFinalTo_Direct,MulNTTFinalTo_Compact}/{4K_words,32K_words,128K_words}`.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/arith -run TestNTT`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `ntt_plan.go`, `ntt_4step.go`, `ntt_3p64.go` et câbler `engine.go`**
  - `ntt_plan.go` : `buildBitRevTable` via `bits.Reverse64(uint64(i)) >> (64 - log2Len)` (`0` dépendance `bits.UintSize`, `0 G115`).
  - `ntt_4step.go` : `nttTilePad = 8`, tuiles colonnes `16 * (rows + 8)` poolées sur `e.pools`, `nttGatherStrip` direct `[]uint64` (BCE), parallélisme via `e.TryAcquireWorker`/`ReleaseWorker`.
  - `ntt_3p64.go` : Garner direct dans `r1 := dst[:outLen64]` (détaché si `aliases(dst, x) || aliases(dst, y)`), `copy` parallèle `nttStoreR1Parallel`, appels directs `e.garnerStage1X2`/`e.garnerCarryPass1ChunkWithCarry` (zéro tuile `[512]uint64`) ; pooling des tampons `<= 16M` limbs ; 3 paliers `nttMaybeGC` (`<= 16M` → pool `0 GC`, `(16M, 64M)` → `releaseSliceRef + runtime.GC()`, `>= 64M` → `releaseSliceRef + debug.FreeOSMemory()`) ; `SqrNTT` efface `x = nil` et appelle `freeX` (once) + `nttMaybeGC` dès la fin du chargement colonne du Premier 3.

- [ ] **Step 4: Vérifier tests `-race` et budget `< 100 allocs/op`**
  - Run : `cd CPU_new; go test -race -shuffle=on -count=1 ./internal/arith -run TestNTT`
  - Expected : PASS (`< 100 allocs/op` sur les 3 variantes `32K_words`).

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/arith/
  git commit -m "feat(arith): implement Tier 3 4-step NTT, LRU plan cache, direct []uint64 Garner, and SqrNTT freeX"
  ```

---

### Task 15: Porte de sortie `J2` (Parité 31/30 noyaux, `FuzzNTTMulSqr`, ABBA `BenchmarkNTT`, 6 cibles, Risques `R2`/`R3`)

**Files:**
- Modify (si ajustement perf/lint détecté): fichiers ciblés sous `CPU_new/internal/arith/`

**Interfaces:**
- Consumes: `CPU_new/internal/arith/` complet, baseline `CPU/internal/bigfft` (`BenchmarkNTT`), `CPU_new/scripts/{check.ps1,tools.env}`.
- Produces: `internal/arith` validé Paliers 1–3, prêt pour `J4`.

- [ ] **Step 1: Parité complète 31/30 noyaux et fuzzing**
  - Run : `cd CPU_new; go test -race -shuffle=on -count=1 ./internal/arith; go test -tags purego -race -count=1 ./internal/arith; go test ./internal/arith -fuzz=^FuzzNTTMulSqr$ -fuzztime=30s; go test ./internal/arith -fuzz=^FuzzMul$ -fuzztime=15s; go test ./internal/arith -fuzz=^FuzzSqr$ -fuzztime=15s`
  - Expected : PASS.

- [ ] **Step 2: Benchmark ABBA `BenchmarkNTT` (`CPU/` vs `CPU_new/`)**
  - 1 warm-up jeté (`-benchtime=1x -count=1`) + 4 blocs alternés A→B→B→A (`-count=2 -benchtime=3x`, 8 échantillons) sur `^BenchmarkNTT/(SqrNTTTo|MulNTTFinalTo_Direct|MulNTTFinalTo_Compact)/(4K_words|32K_words|128K_words)$`, puis analyser en PS 5.1 :
    ```powershell
    cd CPU_new
    $BENCHSTAT = ((Select-String '^BENCHSTAT=' scripts/tools.env).Line -split '=', 2)[1]
    go run $BENCHSTAT -ignore pkg cpu_ntt.txt cpu_new_ntt.txt
    ```
  - **Critères bloquants `J2`** : 0 delta `sec/op > +2 %` (`p < 0,05`), **`< 100 allocs/op`** sur les 3 variantes `32K_words` (cible non bloquante : geomean `<= 0 %`). Replis `R2`/`R3` (§7) si non conforme.

- [ ] **Step 3: 6 cibles de compilation, BSD-3-Clause (6 fichiers + `LICENSE`) et porte `check.ps1`**
  - Vérifier présence de `CPU_new/internal/arith/LICENSE` et de l'en-tête BSD-3-Clause sur `doc.go`, `fermat.go`, `fft.go`, `fft_core.go`, `fft_poly.go`, `fft_recursion.go`.
  - Cross-compiler `windows/amd64`, `-tags purego -race`, `linux/386`, `linux/arm64`, `windows/arm64`, `darwin/arm64`, puis exécuter `powershell -NoProfile -File c:\Github\Prospection\CPU_new\scripts\check.ps1`.
  - Expected : `Overall: PASS`.

- [ ] **Step 4: Commit (si ajustements)**
  ```powershell
  git add CPU_new/internal/arith/
  git commit -m "test(arith): verify J2 exit gate, NTT ABBA parity, and 6-target builds"
  ```

---

### Jalon `J3` — `internal/fibc` (feuille pure, parallélisable avec `J1`–`J2`, `Tasks 16..20`)

### Task 16: Codecs `"FIBC"` v1 & `"LUCC"` v1 sur `[]uint64` et `StreamWriter`

**Files:**
- Modify: `CPU_new/internal/fibc/doc.go` (retirer le stub `LimbsBitLen` déplacé dans `format.go`)
- Create: `CPU_new/internal/fibc/format.go`, `CPU_new/internal/fibc/lucc.go`, `CPU_new/internal/fibc/format_test.go`, `CPU_new/internal/fibc/lucc_test.go`
- Delete: `CPU_new/internal/fibc/fibc_stub_test.go`

**Interfaces:**
- Consumes: stdlib uniquement (`bufio`, `encoding/binary`, `errors`, `fmt`, `io`, `math/bits`, `slices`). Zéro import interne, zéro `sync.Pool` global, zéro fichier `_32`/`_64`.
- Produces:
  - Constantes : `Magic = "FIBC"`, `Version uint32 = 1`, `HeaderSize = 24`, `MaxBitlen uint64 = 1 << 61`, `LucasMagic = "LUCC"`, `LucasVersion uint32 = 1`, `FrameKindFIBC = "fibc"`, `FrameKindLUCC = "lucc"`.
  - Sentinelles : `ErrInvalidFormat`, `ErrTrailingBytes = fmt.Errorf("%w: trailing bytes after frame", ErrInvalidFormat)`, `ErrReadIO`.
  - Types & fonctions : `Header{Version uint32; N, Bitlen, Limbs uint64}`, `StreamWriter`, `LimbsCount(bitlen uint64) uint64`, `LimbsBitLen(limbs []uint64) uint64`, `ExpectedByteLen(bitlen uint64) (uint64, error)`, `ValidateHeader(raw [HeaderSize]byte) (Header, error)`, `EncodeHeader(n, bitlen uint64) ([HeaderSize]byte, error)`, `ReadHeader(r io.Reader) (Header, [HeaderSize]byte, error)`, `WriteLimbs(w io.Writer, n uint64, limbs []uint64) error`, `ReadLimbs(r io.Reader) (uint64, []uint64, error)`, `ReadFrame(r io.Reader) (uint64, []uint64, error)`, `NewStreamWriter(w io.Writer) *StreamWriter`, `(*StreamWriter).WriteLimbs(n uint64, limbs []uint64) error`, `(*StreamWriter).WriteLucasLimbs(n uint64, limbs []uint64) error`, `(*StreamWriter).Flush() error`, `ValidateLucasHeader`, `EncodeLucasHeader`, `ReadLucasHeader`, `WriteLucasLimbs`, `ReadLucasLimbs`, `ReadLucasFrame`.

- [ ] **Step 1: Écrire `format_test.go` et `lucc_test.go` (rouge)**
  - `TestFIBCAndLUCCWireRejections` : `"FIBC"` (`F(0)` → 24 B `bitlen=0`, trim défensif de zéros finaux, rejet `bitlen == 0` si `N != 0`, rejet `bitlen > MaxBitlen`), `"LUCC"` (`L(0) = 2` → 32 B `bitlen=2`, rejet strict `bitlen == 0`), rejet `topLimb == 0` ou `64*(L-1)+bits.Len64(topLimb) != bitlen`, troncature dans les 24 B ou le payload, fichier vide `0 B` et `r == nil` → `ErrInvalidFormat`, octet résiduel → `errors.Is(err, ErrTrailingBytes) && errors.Is(err, ErrInvalidFormat)`, erreur lecteur I/O → `ErrReadIO`, magic inconnu `"XXXX"` → `ErrInvalidFormat`.
  - `TestStreamWriterZeroAllocPerFrame` : flux concaténé `FIBC`/`LUCC` avec `testing.AllocsPerRun == 0` par trame après initialisation.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/fibc -run 'TestFIBC|TestLUCC|TestStreamWriter'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `doc.go`, `format.go` et la partie codec de `lucc.go`**
  - `writeLimbsPayload` : tampon stack `[32768]byte` (`<= 4096` limbs, `0 alloc`) ou `make([]byte, 256*1024)` au-delà, encodage LE déroulé `4×` via `binary.LittleEndian.PutUint64` (0 `sync.Pool` global). `StreamWriter` détient `bufio.Writer` `256 KiB` + `[32768]byte`.
  - `assertEOF` lit 1 octet via `io.ReadFull(r, extra[:1])` et retourne `ErrTrailingBytes` sur présence. `LimbsBitLen` utilise `uint64(bits.Len64(top) & 0x7f)` (`0 #nosec G115`).

- [ ] **Step 4: Vérifier tests `-race` et `0 alloc/trame`**
  - Run : `cd CPU_new; go test -race -count=1 ./internal/fibc -run 'TestFIBC|TestLUCC|TestStreamWriter'`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/fibc/
  git commit -m "feat(fibc): add FIBC/LUCC v1 codecs on []uint64 and zero-alloc StreamWriter"
  ```

---

### Task 17: Boundary digests, `MerkleBuilder` RFC 6962 et preuves d'inclusion

**Files:**
- Create: `CPU_new/internal/fibc/merkle.go`, `CPU_new/internal/fibc/boundary.go`, `CPU_new/internal/fibc/merkle_boundary_test.go`, `CPU_new/internal/fibc/merkle_rapid_test.go`
- Modify: `CPU_new/internal/fibc/lucc.go` (ajouter `LucasBoundarySHA256`, `StreamLucasFrameAndHash`, `StreamPairFramesAndHash`)

**Interfaces:**
- Consumes: `format.go`, `lucc.go` (`WriteLimbs`, `WriteLucasLimbs`, `HeaderSize`).
- Produces:
  - Constantes : `BoundaryLimbWindow = 8`, `BoundaryDomain = "FIBTITAN-BOUNDARY-V1"`, `LucasBoundaryDomain = "FIBTITAN-LUCAS-BOUNDARY-V1"`, `MinMerkleChunkBytes = 1 << 20`, `DefaultMerkleChunkBytes = 16 << 20`, `MaxMerkleChunkBytes = 64 << 20`, `MerkleLeafDomain = "FIBTITAN-MERKLE-LEAF-V1"`, `MerkleNodeDomain = "FIBTITAN-MERKLE-NODE-V1"`.
  - Sentinelles : `ErrInvalidMerkleChunk`, `ErrInvalidMerkleProof`.
  - Fonctions : `ExtractBoundaryLimbs(limbs []uint64) (lowLimbs, topLimbs []uint64)` (retourne `[]uint64{}, []uint64{}` non-nil sur zéro), `BoundarySHA256(n, bitlen, limbs uint64, lowLimbs, topLimbs []uint64) string`, `LucasBoundarySHA256(n, bitlen, limbs uint64, lowLimbs, topLimbs []uint64) string`, `NewMerkleBuilder(chunkBytes uint64) (*MerkleBuilder, error)`, `(*MerkleBuilder).Write(p []byte) (int, error)`, `(*MerkleBuilder).Sum() (root [32]byte, totalChunks uint64, err error)`, `ValidateMerkleChunkBytes(chunkBytes uint64) error`, `BuildMerkleProof(r io.Reader, chunkBytes, targetChunkIdx uint64) (MerkleProof, [32]byte, error)`, `VerifyMerkleProof(chunkData []byte, proof MerkleProof, expectedRoot [32]byte) error`, `ComputeLimbsMerkleRoot(n uint64, limbs []uint64, chunkBytes uint64) ([32]byte, uint64, error)`, `ComputeFileMerkleRoot(path string, chunkBytes uint64) ([32]byte, uint64, error)`, `StreamFrameAndHash(w io.Writer, n uint64, limbs []uint64, merkleChunkBytes uint64) (fibcSHA, merkleRoot string, err error)`, `StreamLucasFrameAndHash(w io.Writer, n uint64, limbs []uint64, merkleChunkBytes uint64) (luccSHA, lucasMerkleRoot string, err error)`, `StreamPairFramesAndHash(w io.Writer, n uint64, fibLimbs, lucasLimbs []uint64, merkleChunkBytes uint64) (fibcSHA, fibMerkle, luccSHA, lucasMerkle string, err error)`.

- [ ] **Step 1: Écrire `merkle_boundary_test.go` et `merkle_rapid_test.go` (rouge)**
  - `TestBoundaryExtractAndDigests` : `ExtractBoundaryLimbs(nil)` retourne tranches **non-nil vides**, recouvrement exact `L ∈ {1, 8, 9, 15, 16, 20}`, séparation de domaine `BoundarySHA256` vs `LucasBoundarySHA256`.
  - `TestMerkleRFC6962BuilderAndProofs` : flux vide → `sha256.Sum256(nil)`, `Sum()` non-mutant avant/après `Write`, promotion droite `count ∈ {1..17}` (anti-CVE-2012-2459), rejet `ChunkLen != ChunkBytes` sur chunk non final, `ComputeFileMerkleRoot` via `os.OpenRoot`, propriétés `rapid` (streaming == arbre complet, preuves valides).

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/fibc -run 'TestBoundary|TestMerkle|TestStream.*Hash'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `merkle.go`, la partie Boundary de `boundary.go` et les fonctions `Stream*FrameAndHash`**
  - `MerkleBuilder` : pile `[64][32]byte` + staging paresseux `<= chunkBytes`, `Sum()` travaille sur copie locale. `ComputeFileMerkleRoot` utilise `filepath.Abs` + `os.OpenRoot` (`0 #nosec G304`). `VerifyMerkleProof` utilise `subtle.ConstantTimeCompare`. Masque borné `uint(bits.Len64(n-1)-1) & 0x3f` (`0 G115`).

- [ ] **Step 4: Vérifier tests `-race`**
  - Run : `cd CPU_new; go test -race -count=1 ./internal/fibc -run 'TestBoundary|TestMerkle|TestStream.*Hash'`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/fibc/
  git commit -m "feat(fibc): add boundary digests, RFC 6962 MerkleBuilder, and inclusion proofs"
  ```

---

### Task 18: `ReduceModPrimes` (Montgomery 2-way + `bits.Div64`) & inspection streaming $O(1)$

**Files:**
- Create: `CPU_new/internal/fibc/reduce.go`, `CPU_new/internal/fibc/fuzz_test.go`
- Modify: `CPU_new/internal/fibc/boundary.go`, `CPU_new/internal/fibc/lucc.go`, `CPU_new/internal/fibc/merkle_boundary_test.go`

**Interfaces:**
- Consumes: `format.go`, `merkle.go`, `boundary.go`.
- Produces:
  - Constante `StreamChunkLimbs = 16384` ; types `FrameSummary`, `LucasFrameSummary`, `MixedFrame`.
  - `ReduceModPrimes(limbs []uint64, primes []uint64) ([]uint64, error)`.
  - `InspectSingleFrame(r io.Reader, primes []uint64) (*FrameSummary, error)`, `InspectSingleLucasFrame(r io.Reader, primes []uint64) (*LucasFrameSummary, error)`, `InspectStream(r io.Reader, primes []uint64, onFrame func(*FrameSummary) error) (int, error)`, `InspectMixedFrameStreamWithMerkle(r io.Reader, primes []uint64, merkleChunkBytes uint64, onFrame func(*MixedFrame) error) (int, error)`.

- [ ] **Step 1: Écrire les tests rouges et `FuzzInspectStream`**
  - `TestReduceModPrimesAndInspectStream` : rejet `p < 2` (`ErrInvalidFormat`), `primes` vide → `[]uint64{}` non-nil, parité contre `math/big` sur impairs `∈ [2^62, 2^63)` (Montgomery 2-way), pairs, `< 2^62`, `>= 2^63` jusqu'à `2^64-59`, seuil parallèle `>= 65_536` limbs ; `InspectSingle*`/`InspectStream`/`InspectMixedFrameStreamWithMerkle` sur flux vide/`r == nil` (`ErrInvalidFormat`), trailing (`ErrTrailingBytes`), I/O (`ErrReadIO`), chunks `512` → `16_384`, parité résidus streaming vs `ReduceModPrimes`.
  - `FuzzInspectStream` dans `fuzz_test.go` : streams `FIBC`/`LUCC`/mixtes arbitraires, aucune panique, respect des sentinelles.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/fibc -run 'TestReduceModPrimes|TestInspect'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `reduce.go` et compléter `boundary.go`/`lucc.go`**
  - Montgomery 2-way (`montMul63`, 0 `DIVQ`) uniquement pour `p` impair `∈ [2^62, 2^63)` ; repli `bits.Div64(acc, limb, p)` ailleurs ; streaming LSB→MSB par chunks `512`/`16_384` limbs (`chunkStepFull = R^16384 mod p`). Parallélisation stateless (`sync.WaitGroup` sur `min(len(primes), runtime.GOMAXPROCS(0))`) dès `len(limbs) >= 65_536 && len(primes) > 1`.

- [ ] **Step 4: Vérifier tests `-race` et fuzz court**
  - Run : `cd CPU_new; go test -race -count=1 ./internal/fibc; go test -fuzz=^FuzzInspectStream$ -fuzztime=10s ./internal/fibc`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/fibc/
  git commit -m "feat(fibc): add Montgomery 2-way ReduceModPrimes, O(1) stream inspectors, and FuzzInspectStream"
  ```

---

### Task 19: Notation scientifique $O(1)$ (`sci61` strict + Stage 1 `scientific.go` + Stage 2 privé `sci_fallback.go`)

**Files:**
- Create: `CPU_new/internal/fibc/sci61.go`, `CPU_new/internal/fibc/scientific.go`, `CPU_new/internal/fibc/sci_fallback.go`, `CPU_new/internal/fibc/scientific_test.go`

**Interfaces:**
- Consumes: `format.go` (`MaxBitlen`, `LimbsCount`, `LimbsBitLen`), `boundary.go` (`BoundaryLimbWindow`).
- Produces:
  - Constantes : `MinSciPrecision = 1`, `MaxSciPrecision = 34`, `DefaultSciPrecision = 7`, `Sci61Levels = 61` ; sentinelles `ErrInvalidPrecision`, `ErrInvalidTopLimbs`.
  - `FormatScientific61(bitlen uint64, topLimbs []uint64, exactIn bool, precision int) (string, error)` (strict, `0 math/big`).
  - `FormatScientific(limbs []uint64, precision int) (numDigits int64, sci string)` (clampé).
  - `AppendScientific(dst []byte, limbs []uint64, precision int) (out []byte, numDigits int64)` (clampé, Stage 1 `0 allocs/op`).
  - Privé (`sci_fallback.go`, **seul fichier non-test de `internal/fibc` autorisé à importer `math/big`**) : `appendSciExactBinary`, `limbsToBigInt` (portable `386`), `pow10BigInt`.

- [ ] **Step 1: Écrire `scientific_test.go` (rouge)**
  - `TestFormatScientific61Strict` : `0 -> "0"`, rejet `bitlen == 0` + `topLimbs` non vide, rejet `precision ∉ [1, 34]` (`ErrInvalidPrecision`), rejet `bitlen > MaxBitlen` (`ErrInvalidTopLimbs`), arrondi half-to-even, straddles exacts de milieu et de décade.
  - `TestFormatAndAppendScientific` : clamp `< 1 -> 7`, `> 34 -> 34`, `0 -> (1, "0")`, `numDigits` pré-retenue (`99_999_999` à `P=7` → `numDigits=8, sci="1.000000e+08"`), exposants `e+00..e+09` puis `e+10`, Stage 2 `appendSciExactBinary` (straddle exact + `bitlen > MaxBitlen`), `testing.AllocsPerRun == 0` en Stage 1.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/fibc -run 'Test.*Sci'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `sci61.go`, `scientific.go` et `sci_fallback.go`**
  - `pow10U128` en tableau littéral statique `[MaxSciPrecision + 1]u128{...}` (0 `init()`), `bf768`, tables `invPow10Lo`/`invPow10Hi`, résolution milieu sur pile (`exactMidpointStackWords = 32`).
  - `scientific.go` (0 `math/big`) implémente Stage 1 (`appendSciTopLimbs`) et délègue uniquement les cas straddle non résolus / `bitlen > MaxBitlen` à `appendSciExactBinary` dans `sci_fallback.go` (`limbsToBigInt` portable `386`, `pow10BigInt` masqué `uint(exp & 0x3fffffff)` → `0 #nosec G115`).

- [ ] **Step 4: Vérifier tests `-race` et `0 alloc` Stage 1**
  - Run : `cd CPU_new; go test -race -count=1 ./internal/fibc -run 'Test.*Sci'`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/fibc/
  git commit -m "feat(fibc): add O(1) sci61, zero-alloc FormatScientific, and isolated Stage 2 fallback"
  ```

---

### Task 20: Porte de sortie `J3` (`internal/fibc`)

**Files:**
- Modify: `CPU_new/internal/fibc/format_test.go` (parité 26 golden `fibc_sha256` et trames `"FIBC"`/`"LUCC"` de référence `CPU/`)

**Interfaces:**
- Consumes: `internal/fibc` complet ; `CPU_new/internal/fib/testdata/fibonacci_golden.json` (ou en repli `../CPU/internal/fibonacci/testdata/fibonacci_golden.json` si `J3` s'exécute en parallèle de `J1`–`J2` avant `Task 21`).
- Produces: `internal/fibc` qualifié, prêt pour `J5` (`internal/cert`) et `J6` (`internal/cli`).

- [ ] **Step 1: Ajouter `TestFIBCGolden26AndWireParity` dans `format_test.go`**
  - Vérifier que `StreamFrameAndHash` sur les 26 entrées décodées depuis `hex_le` produit 26/26 les `fibc_sha256` exacts du golden, et que les trames `"FIBC"` et `"LUCC"` pour `N ∈ {0, 1, 2, 3, 92, 93, 94, 500, 1000}` correspondent octet pour octet à `CPU/`.

- [ ] **Step 2: Exécuter la porte de sortie `J3`**
  - Run :
    ```powershell
    cd CPU_new
    $GOLANGCI_LINT = ((Select-String '^GOLANGCI_LINT=' scripts/tools.env).Line -split '=', 2)[1]
    $GOSEC = ((Select-String '^GOSEC=' scripts/tools.env).Line -split '=', 2)[1]
    go test -race -shuffle=on -count=1 -cover ./internal/fibc/...
    go test -fuzz=^FuzzInspectStream$ -fuzztime=10s ./internal/fibc/
    $env:GOOS='linux'; $env:GOARCH='386'; go test -c ./internal/fibc/...; Remove-Item -Force fibc.test -ErrorAction SilentlyContinue; Remove-Item Env:GOOS,Env:GOARCH
    go test ./internal -run 'TestArchitectureLayering|TestRepoInvariants'
    go run $GOLANGCI_LINT run ./internal/fibc/...
    go run $GOSEC -tags purego ./internal/fibc/...
    ```
  - Expected : PASS, couverture `>= 90 %`, `0` constat `golangci-lint` (`0` stutter `FIBC*`) et `0` constat `gosec -tags purego`.

- [ ] **Step 3: Commit**
  ```powershell
  git add CPU_new/internal/fibc/format_test.go
  git commit -m "test(fibc): verify 26 golden hashes, wire parity, and J3 exit gate"
  ```

---

### Jalon `J4` — `cmd/generate-golden` & `internal/fib` (`Tasks 21..27`)

### Task 21: `cmd/generate-golden` (`os.OpenRoot`) et corpus canonique `fibonacci_golden.json`

**Files:**
- Create: `CPU_new/cmd/generate-golden/doc.go`
- Modify: `CPU_new/cmd/generate-golden/main.go`, `CPU_new/cmd/generate-golden/main_test.go`
- Create: `CPU_new/internal/fib/testdata/fibonacci_golden.json`

**Interfaces:**
- Consumes: stdlib uniquement (`crypto/sha256`, `encoding/binary`, `encoding/hex`, `encoding/json`, `flag`, `fmt`, `io`, `math/big`, `math/bits`, `os`, `path/filepath`). Zéro import interne.
- Produces: binaire `cmd/generate-golden` (`-out`, défaut `internal/fib/testdata`), corpus `fibonacci_golden.json` (26 entrées : `0..5, 10, 20, 50, 92, 93, 94, 100, 128, 256, 512, 1000, 1024, 2000, 2048, 5000, 8192, 10000, 50000, 100000, 200000` ; `70 092` B LF ; `SHA-256 = bee18603850052592ca36842ed75c60dd6651023335f1833ec26a395de616d5c`).

- [ ] **Step 1: Écrire `CPU_new/cmd/generate-golden/main_test.go` (rouge)**
  - `TestFibBig` (valeurs connues, récurrence, `F(1000)` = `694` bits), `TestRun_WritesGoldenFile` (troncature d'un fichier pré-rempli 1 MiB, lecture via `os.OpenRoot`, 26 entrées, 0 `\r`, `70 092` B, `SHA-256 == bee18603...`), `TestRun_Errors`, `TestGeneratedGoldenByteParityWithLegacyCPU` (`bytes.Equal` vs `../../../CPU/internal/fibonacci/testdata/fibonacci_golden.json`, exécutant `t.Skip` si le fichier legacy est absent afin de rester vert après la bascule `J8`).

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./cmd/generate-golden/...`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `doc.go` et `main.go`**
  - `run(args []string, stdout io.Writer) error` avec `flag.NewFlagSet("generate-golden", flag.ContinueOnError)` (0 mutation de `os.Args`/`flag.CommandLine`).
  - Écriture confinée `filepath.Abs` → `os.MkdirAll(..., 0o700)` → `os.OpenRoot(absDir)` → `root.OpenFile("fibonacci_golden.json", os.O_RDWR|os.O_CREATE|os.O_TRUNC, 0o600)` (`0 #nosec G304`). `encodeLimbsLE` portable 32/64b sans `G115`.

- [ ] **Step 4: Générer le corpus et vérifier la parité octet pour octet**
  - Run :
    ```powershell
    cd CPU_new
    go test -race -shuffle=on -count=1 ./cmd/generate-golden/...
    go run ./cmd/generate-golden
    (Get-FileHash 'internal/fib/testdata/fibonacci_golden.json' -Algorithm SHA256).Hash -eq (Get-FileHash '../CPU/internal/fibonacci/testdata/fibonacci_golden.json' -Algorithm SHA256).Hash
    ```
  - Expected : PASS et `True` (`bee18603...`).

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/cmd/generate-golden CPU_new/internal/fib/testdata/fibonacci_golden.json
  git commit -m "feat(golden): add generate-golden oracle via os.OpenRoot and canonical corpus"
  ```

---

### Task 22: Types, validation stricte `Options`, erreurs, progression $4$-adique et budget mémoire 2 régimes

**Files:**
- Modify: `CPU_new/internal/fib/doc.go` (documenter le package ; conserver provisoirement le stub `Runner`/`NewRunner` jusqu'à `Task 24` pour garder le build global vert)
- Create: `CPU_new/internal/fib/types.go`, `CPU_new/internal/fib/progress.go`, `CPU_new/internal/fib/budget.go`, `CPU_new/internal/fib/types_budget_test.go`

**Interfaces:**
- Consumes: `internal/arith` (`arith.Nat`, `arith.DefaultNTTThresholdLimbs` en test d'alignement).
- Produces:
  - Types : `Algorithm`, `Sequence`, `GCMode`, `Options`, `Result`, `ProgressFunc`, `EmitFunc`, `MemoryEstimate`, `MemoryError{Requested, Available, Limit uint64, Unaddressable bool}`, `InvalidOptionError`.
  - Constantes : `AlgorithmFast = "fast"`, `AlgorithmMatrix = "matrix"`, `SequenceFib = "fib"`, `SequenceLucas = "lucas"`, `SequencePair = "pair"`, `GCModeAuto = "auto"`, `GCModeAggressive = "aggressive"`, `GCModeDisabled = "disabled"`, `ThresholdDisabled = -1`, `DefaultParallelThreshold = 16_384`, `DefaultFFTThreshold = 220_000`, `DefaultStrassenThreshold = 1_024`, `CompactNTTMemoryThreshold = uint64(48) << 30`, `GCAutoThreshold = uint64(1_000_000)`, `MaxFibUint64 = uint64(93)`, `MaxLucasUint64 = uint64(92)`, `GrowthFactor = 0.6942419136306174`, `NTTBudgetKneeBytes = uint64(1536) << 20`, `AddressableHeapBytes = uint64(1) << (32 + (bits.UintSize-32)/2)`, `MaxPooledBitLen = 50_000_000`.
  - Fonctions : `(Options).Validate() error`, `BitsFor(n uint64) float64`, `EstimateMemory(n uint64) MemoryEstimate`, `IsAddressable(est MemoryEstimate) bool`, `CanCalculate(n, memLimitBytes uint64) (bool, MemoryEstimate)`, `ParseMemoryLimit(s string) (uint64, error)`, `FormatBytes(b uint64) string`, `FormatMemoryEstimate(est MemoryEstimate) string`, `EstimateFIBCBytes(n uint64) uint64`, `EstimateLUCCBytes(n uint64) uint64`, `EstimateFIBCRangeBytes(start, end uint64) uint64`.

- [ ] **Step 1: Écrire `types_budget_test.go` (rouge)**
  - Validation stricte `Options.Validate()` (`Algo: "fft"`, `StrassenThreshold: -1`, `ParallelThreshold: -2` rejetés par `InvalidOptionError` ; `ParallelThreshold: -1` et `FFTThreshold: -1` acceptés).
  - `reportStepProgress` : `nil`-safe, formule $4$-adique monotone, coalescence `0.01`, émission `i == numBits-1` et `i == 0` (`1.0`).
  - `EstimateMemory` : `EstimateMemory(10_000_000_000).TotalBytes == 16_973_106_240`, `CacheBytes <= 512 MiB`, `F(100B) ≈ 37,510 GiB < CompactNTTMemoryThreshold`, `NTTBudgetKneeBytes == uint64(arith.DefaultNTTThresholdLimbs)*8`, saturation `MaxUint64`.
  - `ParseMemoryLimit` (`K/M/G/T`, saturation, `strconv.ErrSyntax`/`ErrRange`), `EstimateFIBCBytes` (`0 -> 24`), `EstimateLUCCBytes` (`0 -> 32`, `92 -> 32`, `93 -> 40`), `EstimateFIBCRangeBytes`.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/fib -run 'TestOptions|TestProgress|TestEstimate|TestParseMemory'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `types.go`, `progress.go` et `budget.go`**
  - Conserver bit-pour-bit la formule à 2 régimes incluant `CacheBytes = min(satMul(bytesPerFib, 48), 512<<20)` et `poolWarmBytes`, zéro syscall OS dans `internal/fib`.

- [ ] **Step 4: Vérifier tests `-race` et `linux/386`**
  - Run : `cd CPU_new; go test -race -shuffle=on -count=1 ./internal/fib/...; $env:GOOS='linux'; $env:GOARCH='386'; go build ./internal/fib/...; Remove-Item Env:GOOS,Env:GOARCH`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/fib/
  git commit -m "feat(fib): add public types, strict options, 4-adic progress, and 2-regime memory budget"
  ```

---

### Task 23: `Arena` 64 bits, cycle de vie `fastState` (ordre 4 étapes) et `GCController` (`WithGC`-only)

**Files:**
- Create: `CPU_new/internal/fib/arena.go`, `CPU_new/internal/fib/gc_control.go`, `CPU_new/internal/fib/fast_state.go`, `CPU_new/internal/fib/arena_gc_test.go`

**Interfaces:**
- Consumes: `internal/arith` (`arith.Nat`, `*arith.Engine`, `*arith.Bump`, `arith.EstimateTransformBumpCapacity`).
- Produces:
  - `MaxReasonableLimbs`, `ArenaSizingForN(n uint64) (limbsNeeded, slotLimbs, totalLimbs int)`, `Arena` (`NewArena(n uint64) *Arena`, `Alloc(limbs int) arith.Nat`, `Reset()`, `UsedLimbs() int`, `CapacityLimbs() int`).
  - `GCController`, `NewGCController(mode GCMode, n uint64, logger *slog.Logger) *GCController`, `(*GCController).WithGC(fn func() error) error` (`begin`/`end` non exportés ; `gcGlobalMu` allowlisté dans `Task 3`).
  - Interne `fastState`, `finalizeFastStateReleaseTo`, `releaseArenaBeforeGiantFinal`.

- [ ] **Step 1: Écrire `arena_gc_test.go` (rouge)**
  - `ArenaSizingForN` (division fixe par `64.0`, clamp `<= MaxReasonableLimbs`), `NewArena` seuil unifié `n <= 1000`, test comportemental de non-aliasing `0 unsafe` via 3-index slicing + `append`.
  - `TestFastStateRelease_OverLimitOrderAndNoAlias` : prouve l'ordre strict 4 étapes (1) `overLimit` évalué avant nettoyage → abandon au GC si dépassé, (2) `clearStateAliases` inconditionnel (y compris sur `overLimit`), (3) `Reset()` sur `arena` et `bump` + purge `> 50M` limbs, (4) `bump.Release()` si `overLimit` et refus de `fastCache` si `> 4M` limbs.
  - `TestGCControllerWithGC` : `disabled`/`auto` (`1M`)/`aggressive`, panic-safety (`GOGC`/`GOMEMLIMIT` restaurés), concurrence `-race` (8 goroutines + 2 panics), préservation `GOMEMLIMIT` utilisateur vs élévation monotone `max(3*sysBytes, 2*TotalBytes)`, `runtime.GC()` final uniquement si `gcAggressivePending`, saturation sans `G115`, `runtime/metrics` seul (`0 ReadMemStats`).

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/fib -run 'TestArena|TestFastState|TestGCController'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `arena.go`, `gc_control.go` et `fast_state.go`**
  - `Arena.Alloc` retourne `a.buf[off : off+limbs : off+limbs][:0]` (`limbs <= 0` → `nil`).
  - `gc_control.go` nomme son mutex `gcGlobalMu` (correspondance exacte avec l'allowlist `("internal/fib", "gcGlobalMu")` de `Task 3`), utilise `runtime/metrics` uniquement, et garde `begin`/`end` non exportés.
  - `releaseArenaBeforeGiantFinal(eng)` exécute `clearStateAliases` + `s.arena = nil` + `s.bump.Discard()` + `eng.PurgeLargePools()` + `runtime.GC()` + `debug.FreeOSMemory()`.

- [ ] **Step 4: Vérifier tests `-race`, invariants AST et `linux/386`**
  - Run : `cd CPU_new; go test -race -shuffle=on -count=1 ./internal/fib/...; go test ./internal -run 'TestRepoInvariants'; $env:GOOS='linux'; $env:GOARCH='386'; go build ./internal/fib/...; Remove-Item Env:GOOS,Env:GOARCH`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/fib/
  git commit -m "feat(fib): add 64-bit Arena, strict 4-step fastState release, and WithGC-only GCController"
  ```

---

### Task 24: `*Runner` et algorithme `fast` (Takahashi `fib`/`lucas`/`pair` en place)

**Files:**
- Modify: `CPU_new/internal/fib/doc.go` (retirer le stub `Runner`/`NewRunner` désormais dans `runner.go`)
- Create: `CPU_new/internal/fib/runner.go`, `CPU_new/internal/fib/fast_combine.go`, `CPU_new/internal/fib/fast.go`, `CPU_new/internal/fib/fast_test.go`
- Delete: `CPU_new/internal/fib/fib_stub_test.go`

**Interfaces:**
- Consumes: `internal/arith` (`NewEngine`, `EngineConfig`, `Engine.{Workers,NTTThresholdLimbs,Mul,Sqr,MulNTTFinal,SqrNTT,NewFermatPlan,AcquireBump,WarmForProductLimbs,ReserveLargeCap,PurgeLargePools,Parallel2,ParallelFor}`, `MulOpts`, `FermatPlan.{Forward,SqrInverseInPlace,MulInverseInPlace}`, `PolValues.Release`, `Bump.*`, `Nat`, `Trim`, `Add`, `Sub`, `Lsh`, `Cmp`, `BitLen`, `Clone`).
- Produces: `Runner`, `NewRunner(eng *arith.Engine) *Runner`, `(*Runner).Calculate(ctx context.Context, n uint64, opts Options, onProgress ProgressFunc) (Result, error)`.

- [ ] **Step 1: Écrire `fast_test.go` (rouge)**
  - `TestRunnerCalculate_EntryOrder` : (1) `InvalidOptionError` avant tout, (2) `MemoryError` (`Unaddressable: true`/`false`) avant `ctx.Err()`, (3) `ctx.Err()` vérifié avant le chemin rapide `n <= 93`, (4) `NewRunner(nil)` fonctionnel.
  - `TestFastUint64PrefixBoundaries` : `n ∈ {0..10, 45..47, 91..95, 184..187}` en `fib`, `lucas` et `pair` ; vérifie explicitement **`n = 93`** (`F(93)` 64 bits, `L(93)` 65 bits = 2 limbs, pas de troncature), `F(0) -> len == 0` (`Lucas == nil`), `L(0) = 2` (`Fib == nil`), `onProgress(1.0)` reçu sur `err == nil`.
  - `TestFastCombineParallelTwoPass` : `>= 65_536` limbs (`65_536 + 777`) sur motifs aléatoires et all-ones pour tous les combineurs dont **`takahashiCombinePairFinal`** (pair et impair, `delta = ±2`, incluant le cas critique **`len(c) == len(a) - 1`** vérifiant `0` réallocation dans `sa, sc` pré-alloués à `2*len(a)+2`).
  - `TestFast_NonAliasingAndConcurrency` (`0 unsafe`) : mutation de `r1.Fib[0]` sans effet sur les appels suivants réutilisant `fastCache`, 16 goroutines concurrentes sur un même `*Runner` sous `-race` ; `FFTThreshold: -1` force Palier 1, `FFTThreshold: 256` active Fermat.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/fib -run 'TestRunner|TestFast'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `runner.go`, `fast_combine.go` et `fast.go`**
  - `advanceUint64Prefix(n, numBits, needLucas)` : bits intérieurs `<= 92`, bit final `i == 0` plafonné à `93` (`fib`) ou **`92` (`lucas`/`pair`)**.
  - Combineurs parallélisés en 2 passes à `>= 65_536` limbs via `eng.ParallelFor` ; `takahashiCombinePairFinal` écrit en place dans `sa`/`sc` (pair : $3sa-2sc+2(-1)^k$ / $5sa+2(-1)^k$ ; impair : $4sa-sc+2(-1)^k$ / $10sa-5sc+6(-1)^k$, retenue signée dans `[-6, +10]`).
  - Boucle intérieure `i >= 1` : préchauffage paresseux une fois (`WarmForProductLimbs`), `FermatPlan` + `SqrInverseInPlace` (en parallèle, `*Bump` dédié sur le worker goroutine), transition NTT (`s.bump.Discard()`, `PurgeLargePools`, `GC`, `FreeOSMemory`, `SqrNTT`).
  - Pas final `i == 0` (résultats toujours hors arène → non-aliasing structurel) :
    - `fib` : 1 produit (`MulNTTFinal` après `releaseArenaBeforeGiantFinal` en NTT).
    - `lucas` : pair 1 carré (`SqrNTT(..., freeX)` en NTT), impair 1 produit (`MulNTTFinal`).
    - `pair` : pré-allocation obligatoire **`sa := make(arith.Nat, 0, 2*len(a)+2)`** et **`sc := make(arith.Nat, 0, 2*len(a)+2)`** hors arène ; en NTT : `aCopy`/`cCopy`, `s.releaseArenaBeforeGiantFinal(r.eng)`, `SqrNTT(ctx, sa, aCopy, func() { aCopy = nil })` puis `SqrNTT(ctx, sc, cCopy, func() { cCopy = nil })` ; puis `takahashiCombinePairFinal` en place.

- [ ] **Step 4: Vérifier tests `-race` et `linux/386`**
  - Run : `cd CPU_new; go test -race -shuffle=on -count=1 ./internal/fib/...; $env:GOOS='linux'; $env:GOARCH='386'; go build ./internal/fib/...; Remove-Item Env:GOOS,Env:GOARCH`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/fib/
  git commit -m "feat(fib): add Runner and Takahashi fast doubling for fib, lucas, and in-place pair"
  ```

---

### Task 25: Algorithme `matrix` (`signedNat`, FibSym, Strassen, `LocalFFTCache`, NTT)

**Files:**
- Create: `CPU_new/internal/fib/signed_nat.go`, `CPU_new/internal/fib/matrix_state.go`, `CPU_new/internal/fib/matrix_ops.go`, `CPU_new/internal/fib/matrix.go`, `CPU_new/internal/fib/matrix_test.go`

**Interfaces:**
- Consumes: `internal/arith` (`Engine.{NewFermatPlan,AcquireBump,Mul,Sqr,MulNTTFinal,SqrNTT,WarmForProductLimbs,ReserveLargeCap,PurgeLargePools,Parallel2,Parallel3,ParallelFor}`, `NewLocalFFTCache`, `LocalFFTCache.{Get,Release}`, `FermatPlan.{Forward,MulInverse,SqrInverseInPlace}`, `EstimateTransformBumpCapacity`).
- Produces: chemin `AlgorithmMatrix` dans `(*Runner).Calculate` pour `fib`, `lucas` et `pair`.

- [ ] **Step 1: Écrire `matrix_test.go` (rouge)**
  - `TestSignedNat` (4 combinaisons de signes, `0 => !neg`, `copyFrom` indépendant `0 unsafe`), `TestMatrixOps_Exactness` (`isFibSymMatrix`, copie indépendante `dest.c` dans `multiplyMatrixFibSymmetric`, `multiplyMatrixStrassen` vs `2x2` sur matrices signées en Palier 1 / Fermat `LocalFFTCache` / NTT, skip `P1` si nul, 3 branches `squareSymmetricMatrix`), `TestMatrix_ShouldParallelizeAsymmetricWindow` (fenêtre `(1M, 4M]` uniquement quand `minOpBits > opts.FFTThreshold`), `TestMatrix_SequencesAndEdgeCases` (`n ∈ {0, 1, 2, 92..94, 1000, 5000, 5001}` × `{fib, lucas, pair}`), `TestMatrixStateOversized_ActiveAndRetainedCap` (`cap(abs) > 781_250` limbs).

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/fib -run 'TestSignedNat|TestMatrix'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `signed_nat.go`, `matrix_state.go`, `matrix_ops.go` et `matrix.go`**
  - `matrixState` porte `compactNTT bool` explicitement (0 `context.WithValue`), `knownFibDet int8`.
  - `multiplyMatrixFibSymmetric` copie obligatoirement `dest.c.copyFrom(&dest.b)` (jamais d'aliasing de slice).
  - `executeMatrixFFTProducts` utilise `NewFermatPlan` + `NewLocalFFTCache` + `plan.MulInverse` (jamais `*InPlace` sur vues cachées) ; `square{Two,Three}MatrixElementsFFT` utilisent `plan.Forward` exclusif + `plan.SqrInverseInPlace` avec `*Bump` dédié par worker en parallèle.
  - Bit final `isLast` : 2 produits (`fib`) + vol zéro-copie `state.res.a.abs` ; 3 produits symétriques + $L(n) = F(n) + 2F(n-1)$ en une passe (`lucas`/`pair`).

- [ ] **Step 4: Vérifier tests `-race` et `linux/386`**
  - Run : `cd CPU_new; go test -race -shuffle=on -count=1 ./internal/fib/...; $env:GOOS='linux'; $env:GOARCH='386'; go build ./internal/fib/...; Remove-Item Env:GOOS,Env:GOARCH`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/fib/
  git commit -m "feat(fib): add symmetric matrix exponentiation on signedNat with Strassen and LocalFFTCache"
  ```

---

### Task 26: Streaming `StreamRange` (`0` alloc/terme) et `StreamIndices` unifié

**Files:**
- Create: `CPU_new/internal/fib/stream.go`, `CPU_new/internal/fib/stream_test.go`

**Interfaces:**
- Consumes: `Runner`, `fastState`, `GCController`, `CanCalculate`, `arith.{Add,Sub,Lsh}`, `Engine.ReserveLargeCap`.
- Produces: `(*Runner).StreamRange(ctx context.Context, start, end uint64, opts Options, emit EmitFunc) error`, `(*Runner).StreamIndices(ctx context.Context, indices []uint64, opts Options, emit EmitFunc) error`.

- [ ] **Step 1: Écrire `stream_test.go` (rouge)**
  - `TestStreamRange_SequencesAndSeeds` (`[0..200]`, `[150..200]`, `[92..96]`, `start == end` × `fib`/`lucas`/`pair`), `TestStreamRange_ZeroAllocPerTerm` (delta d'allocations entre 200 et 2200 termes == `0`), `TestStreamRange_ErrorsBudgetAndCancel` (`start > end`, `emit == nil`, erreur `emit` non emballée, `end == math.MaxUint64` → `MemoryError{Unaddressable: true}` sans wrap/panique `makeslice`, `ctx` / `1024`), `TestCalculateFibConsecutivePair`, `TestStreamIndices_UnifiedCursor` (vide, doublons $O(1)$, delta `<= 64`, grand saut, saut arrière, `fib`/`lucas`/`pair`, `AlgorithmMatrix`).

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/fib -run 'TestStream|TestCalculateFibConsecutive'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `stream.go`**
  - Budget saturant `uint64` (`limbsEnd := uint64(BitsFor(end)/64) + 1`, `capLimbsU64 := max(satAdd(limbsEnd, 2), 4)`, `bufCount := 2|4`, `rollingBytes`) vérifié contre `AddressableHeapBytes`, `uint64(math.MaxInt)` et `opts.MemoryLimitBytes` **avant** cast `int`.
  - Boucle sans wrap `for k := start; ; k++ { ...; if k == end { break } }`, contrôle `ctx.Err()` tous les `1024` termes, `calculateFibConsecutivePair` encapsulé dans `GCController` avec `sa, sc := make(arith.Nat, 0, 2*len(a)+2)` hors arène et `SqrNTT(..., freeX)` en NTT. `StreamIndices` unifié via `indexCursor` (`fib`/`lucas`/`pair`).

- [ ] **Step 4: Vérifier tests `-race` et `linux/386`**
  - Run : `cd CPU_new; go test -race -shuffle=on -count=1 ./internal/fib/...; $env:GOOS='linux'; $env:GOARCH='386'; go build ./internal/fib/...; Remove-Item Env:GOOS,Env:GOARCH`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/fib/
  git commit -m "feat(fib): add zero-alloc StreamRange and unified StreamIndices cursor"
  ```

---

### Task 27: Porte de sortie `J4` (Golden, `rapid`, 4 fuzzers, intégration NTT seuil `2048` et ABBA `BenchmarkFibonacci`)

**Files:**
- Create: `CPU_new/internal/fib/golden_test.go`, `CPU_new/internal/fib/property_test.go`, `CPU_new/internal/fib/fuzz_test.go`, `CPU_new/internal/fib/ntt_integration_test.go`, `CPU_new/internal/fib/benchmark_test.go`

**Interfaces:**
- Consumes: `internal/fib` complet, `internal/arith` (`EngineConfig{NTTThresholdLimbs: 2048}`, `DefaultNTTThresholdLimbs`), `pgregory.net/rapid` (test uniquement).
- Produces: qualification complète `J4` et benchmarks ABBA `BenchmarkFibonacci/{FastDoubling,MatrixExp}/{100K,1M,10M,100M}`.

- [ ] **Step 1: Écrire `golden_test.go` et `property_test.go` (`0 math/big`, `0 import fibc`)**
  - `golden_test.go` : 26 entrées `testdata/fibonacci_golden.json` (`hex_le` décodé directement en `arith.Nat`, `fibc_sha256` vérifié en stdlib `crypto/sha256` + `encoding/binary`), parité `fast` == `matrix` sur `fib`/`lucas`/`pair` + Pell exact en `arith.Nat`.
  - `property_test.go` (`rapid`) : `TestCassini_Rapid`, `TestDOcagne_Rapid`, `TestAddition_Rapid`, `TestPell_Rapid`, `TestFastMatrixParity_Rapid`.

- [ ] **Step 2: Écrire `fuzz_test.go` (4 fuzzers) et `ntt_integration_test.go` (`NTTThresholdLimbs = 2048`)**
  - 4 fuzzers : `FuzzFastDoublingConsistency`, `FuzzMatrixConsistency`, `FuzzFibonacciIdentities`, `FuzzProgressMonotonicity`.
  - `ntt_integration_test.go` : `arith.NewEngine(arith.EngineConfig{NTTThresholdLimbs: 2048})` isolé (`t.Parallel()`), `TestFastNTTIntegration`, `TestMatrixNTTIntegration`, `TestStreamRangeNTTIntegration` (`400_000` pair / `400_001` impair, `fib`/`lucas`/`pair`, Direct & Compact, annulation en vol après entrée NTT), `TestCompactModeReachableAt100B`, `TestNTTBudgetKneeAlignedWithArith`.

- [ ] **Step 3: Écrire `benchmark_test.go` et valider la porte `J4` + ABBA (§6)**
  - `BenchmarkFibonacci/{FastDoubling,MatrixExp}/{100K,1M,10M,100M}` (seuils `16_384`/`220_000`/`1_024`, `defer eng.Close()`, `b.ReportAllocs()`).
  - Run :
    ```powershell
    cd CPU_new
    go test -race -shuffle=on -count=1 -coverprofile=fib.cover ./cmd/generate-golden/... ./internal/fib/...
    go tool cover -func=fib.cover | Select-String '^total:'
    Remove-Item -Force fib.cover
    go test -race -tags purego -count=1 ./internal/fib/...
    go test ./internal/fib -fuzz=^FuzzFastDoublingConsistency$ -fuzztime=5s
    go test ./internal/fib -fuzz=^FuzzMatrixConsistency$ -fuzztime=5s
    go test ./internal/fib -fuzz=^FuzzFibonacciIdentities$ -fuzztime=5s
    go test ./internal/fib -fuzz=^FuzzProgressMonotonicity$ -fuzztime=5s
    go test ./internal -run 'TestArchitectureLayering|TestRepoInvariants'
    $GOLANGCI_LINT = ((Select-String '^GOLANGCI_LINT=' scripts/tools.env).Line -split '=', 2)[1]
    $GOSEC = ((Select-String '^GOSEC=' scripts/tools.env).Line -split '=', 2)[1]
    go run $GOLANGCI_LINT run ./cmd/generate-golden/... ./internal/fib/...
    go run $GOSEC -tags purego ./cmd/generate-golden/... ./internal/fib/...
    ```
  - Vérifier couverture `>= 90 %`, `0` constat `golangci-lint`/`gosec`, et protocole ABBA froid-vs-froid (§6, `globalTransformCache` désactivé côté `CPU/` sur `MatrixExp/{1M,10M}`, `$BENCHSTAT = ((Select-String '^BENCHSTAT=' scripts/tools.env).Line -split '=', 2)[1]; go run $BENCHSTAT -ignore pkg cpu.txt cpu_new.txt`) : 0 delta `sec/op > +2 %` (`p < 0,05`).

- [ ] **Step 4: Commit**
  ```powershell
  git add CPU_new/internal/fib/
  git commit -m "test(fib): add golden, rapid, 4 fuzzers, NTT integration, and ABBA benchmarks (J4 gate)"
  ```

---

### Jalon `J5` — `internal/cert` (`→ internal/fibc`, `Tasks 28..32`)

### Task 28: Oracle arithmétique pur & Binet 832b (`getBinetConstants` via `sync.OnceValue`)

**Files:**
- Modify: `CPU_new/internal/cert/doc.go` (retirer le stub `ExactBitlen` déplacé dans `oracle.go`)
- Create: `CPU_new/internal/cert/oracle.go`, `CPU_new/internal/cert/binet.go`, `CPU_new/internal/cert/oracle_test.go`
- Delete: `CPU_new/internal/cert/cert_stub_test.go`

**Interfaces:**
- Consumes: `internal/fibc` (`MaxBitlen`, `BoundaryLimbWindow`, `LimbsCount`).
- Produces:
  - Constantes : `MaxSupportedIndex uint64 = 2_500_000_000_000_000_000`, `MinChallengePrimes = 16`, `MaxChallengePrimes = 32`, `DefaultChallengePrimes = 16`, `MinChallengePrime uint64 = 1 << 62`, `MaxChallengePrimeExclusive uint64 = 1 << 63`, `StepWitnessPrimeM1 uint64 = (1 << 63) - 25`, `StepWitnessPrimeM2 uint64 = (1 << 62) - 57`.
  - `ForbiddenPrimes [42]uint64`, `ExactBitlen(n uint64) uint64`, `ExactBitlenLucas(n uint64) uint64`, `IsPrime64(n uint64) bool`, `IsForbiddenPrime(p uint64) bool`, `ValidateChallengePrime(p uint64) bool`, `DrawChallengePrimes(count int) ([]uint64, error)`, `DrawChallengePrimesFrom(rng io.Reader, count int) ([]uint64, error)`, `FastDoublingModUint64(n, mod uint64) (fn, fn1 uint64)`, `FastDoublingLucasModUint64(n, mod uint64) uint64`, `FastDoublingMod2Pow64W(n uint64, words int) []uint64`, `FastDoublingLucasMod2Pow64W(n uint64, words int) []uint64`, `CheckCassiniModM1(n, fnModM1, fn1ModM1 uint64) bool`, `CheckPellIdentityMod(n, fnModP, lnModP, p uint64) bool`, `VerifyTopLimbsBinet(n, bitlen uint64, topLimbs []uint64) error`, `VerifyLucasTopLimbsBinet(n, bitlen uint64, topLimbs []uint64) error`.

- [ ] **Step 1: Écrire `oracle_test.go` (rouge)**
  - `ExactBitlen`/`ExactBitlenLucas` (`0..3, 92..94, 10^9, 10^{11}, MaxSupportedIndex`), `IsPrime64` (Carmichael, pseudopremiers, `2^64-59` et `2^64-1` prouvant le carry complet de `mont64`), 42 `ForbiddenPrimes`, `DrawChallengePrimesFrom` (`16..32`, unicité, `[2^62, 2^63)`), `FastDoubling*Mod*`, Cassini, Pell, Binet 832b exact (`skipped == 0`) et encadrement `±2^-120` (`skipped > 0`), accès concurrents `t.Parallel()`.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/cert -run 'TestExactBitlen|TestIsPrime|TestBinet'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `oracle.go` et `binet.go`**
  - `mont64` 64 bits complet + bases Sinclair-7 `{2, 325, 9375, 28178, 450775, 9780504, 1795265022}` dans `oracle.go`.
  - Dans `binet.go` : `var getBinetConstants = sync.OnceValue(func() binetConstants { ... })` (nom exact aligné sur l'allowlist `("internal/cert", "getBinetConstants")` de `Task 3`, struct valeur immuable de 3 `*big.Float` 832b jamais mutée), `limbsToBigInt` portable `386`.

- [ ] **Step 4: Vérifier tests `-race` et invariants**
  - Run : `cd CPU_new; go test -race -count=1 ./internal/cert/...; go test ./internal -run 'TestRepoInvariants'`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/cert/
  git commit -m "feat(cert): add pure arithmetic oracle, Sinclair-7 mont64, and 832-bit Binet via OnceValue"
  ```

---

### Task 29: Schéma JSON `TitanCertificate` v1/v1.1/v1.2, `ComputeSHA256` & `Seal`

**Files:**
- Create: `CPU_new/internal/cert/schema.go`, `CPU_new/internal/cert/schema_test.go`, `CPU_new/internal/cert/fuzz_test.go`

**Interfaces:**
- Consumes: `internal/fibc` (`ValidateMerkleChunkBytes`), `oracle.go`.
- Produces:
  - Constantes : `VersionV1 = "titancert-v1"`, `VersionV11 = "titancert-v1.1"`, `VersionV12 = "titancert-v1.2"`, `DomainV1 = "FIBTITAN-CERT-V1"`, `DomainV11 = "FIBTITAN-CERT-V1.1"`, `DomainV12 = "FIBTITAN-CERT-V1.2"`, `ProtocolVersion = 4`, `MaxJSONBytes = 4096`, `MaxPairJSONBytes = 6144`, `MaxFileBytes = 65536`, `SequenceFib = "fib"`, `SequenceLucas = "lucas"`, `SequencePair = "pair"`.
  - `TitanCertificate`, `(TitanCertificate).MarshalJSON() ([]byte, error)`, `EffectiveSequence(c *TitanCertificate) string`, `EncodeJSON(c *TitanCertificate) ([]byte, error)`, `DecodeJSON(raw []byte) (*TitanCertificate, error)`, `ComputeSHA256(c *TitanCertificate) (string, error)`, `Seal(c *TitanCertificate) error`.

- [ ] **Step 1: Écrire `schema_test.go` et `fuzz_test.go` (rouge)**
  - `TestComputeSHA256ParityWithCPU` : vecteurs JSON de référence figés issus de `CPU/` (`v1`, `v1.1`, `v1.2 lucas`, `v1.2 pair`, `F(0)` avec `"bitlen":0,"limbs":0`) vérifiant l'égalité 64/64 du digest (transcript exact : `SciPrecision` ASCII, Merkle avant les 4 stats obligatoires en `v1.1`/`v1.2`, champs Fib hachés à zéro en `v1.2 lucas`).
  - `TestSchemaStrictJSONRejections` : rejet `> 65536 B`, plafond compact `EncodeJSON` (`4096 B` / `6144 B` pair), clés inconnues, tokens JSON trailing après `}`, présence de l'une des 9 clés Fib dans `v1.2 lucas`, présence de l'une des 11 clés v1.2 dans `v1`/`v1.1`, paires Merkle ou Ed25519 partielles.
  - `FuzzDecodeJSON` dans `fuzz_test.go`.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/cert -run 'TestComputeSHA256|TestSchemaStrict'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `schema.go`**
  - `MarshalJSON` custom (`lucasWire` vs `fullWire`, sans `omitempty` sur `bitlen`/`limbs` en `fullWire`).
  - `DecodeJSON` : contrôle `len(raw) <= MaxFileBytes`, `validateRawJSONKeys`, `DisallowUnknownFields()`, contrôle zéro token résiduel après `}`.
  - `ComputeSHA256` : domaine brut (sans préfixe de longueur) + 17 champs de base (`str(strconv.Itoa(SciPrecision))`) + 6 champs `v1.1`/`v1.2` (Merkle **avant** `PeakDiskBytes`/`RAMPeakBytes`/`ElapsedMS`/`LocalCUCost`) + 11 champs `v1.2`, garde `ProtocolVersion < 0` (`0 G115`).

- [ ] **Step 4: Vérifier tests `-race` et fuzz court**
  - Run : `cd CPU_new; go test -race -count=1 ./internal/cert -run 'TestComputeSHA256|TestSchemaStrict'; go test -fuzz=^FuzzDecodeJSON$ -fuzztime=10s ./internal/cert`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/cert/
  git commit -m "feat(cert): implement TitanCertificate v1/v1.1/v1.2 schema, ComputeSHA256, and FuzzDecodeJSON"
  ```

---

### Task 30: Signature et chargement sécurisé de clés Ed25519 (79 B)

**Files:**
- Create: `CPU_new/internal/cert/ed25519.go`, `CPU_new/internal/cert/ed25519_test.go`

**Interfaces:**
- Consumes: `schema.go` (`ComputeSHA256`, `VersionV11`, `VersionV12`).
- Produces:
  - `SigDomainV1 = "FIBTITAN-SIG-V1"`.
  - Sentinelles : `ErrInvalidEd25519Key`, `ErrInsecureKeyPermissions`, `ErrEd25519SignatureInvalid`, `ErrEd25519SignatureRequired`.
  - `LoadEd25519PrivateKeyFile(path string) (ed25519.PrivateKey, error)`, `LoadEd25519PublicKeyFile(path string) (ed25519.PublicKey, error)`, `SignEd25519(c *TitanCertificate, priv ed25519.PrivateKey) error`, `VerifyEd25519(c *TitanCertificate, expectedPub ed25519.PublicKey) error`.

- [ ] **Step 1: Écrire `ed25519_test.go` (rouge)**
  - 4 formats privés (32 B bruts, 64 B bruts + repli 64 hex sans `\n`, 64 hex trimmed, 128 hex trimmed + rejet mismatch seed/pub), 2 formats publics (32 B bruts, 64 hex trimmed), rejet `> 512 B` / non-régulier / POSIX `mode & 0077 != 0`, rejet signature sur `v1`, vecteur déterministe 79 B (`"FIBTITAN-SIG-V1" || pub(32B) || cert_sha256(32B)`) identique à `CPU/`.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/cert -run TestEd25519`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `ed25519.go`**
  - Lecture via `filepath.Abs` + `os.OpenRoot` (`0 #nosec G304`), `subtle.ConstantTimeCompare` sur seed/pub et digests, helper interne `verifyEd25519WithDigest` partagé avec `Verify` (1 seule passe `ComputeSHA256`).

- [ ] **Step 4: Vérifier tests `-race`**
  - Run : `cd CPU_new; go test -race -count=1 ./internal/cert -run TestEd25519`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/cert/
  git commit -m "feat(cert): add 79-byte Ed25519 signing, verification, and os.OpenRoot key loaders"
  ```

---

### Task 31: `Build` fail-closed, `Verify` unifié, `VerifyFile` (1 passe Merkle) & `Compare`/`CompareResult`

**Files:**
- Create: `CPU_new/internal/cert/build.go`, `CPU_new/internal/cert/verify.go`, `CPU_new/internal/cert/compare.go`, `CPU_new/internal/cert/pipeline_test.go`

**Interfaces:**
- Consumes: `internal/fibc` (`LimbsBitLen`, `LimbsCount`, `ExtractBoundaryLimbs`, `BoundarySHA256`, `LucasBoundarySHA256`, `FormatScientific61`, `FormatScientific`, `ReduceModPrimes`, `StreamFrameAndHash`, `StreamLucasFrameAndHash`, `StreamPairFramesAndHash`, `InspectMixedFrameStreamWithMerkle`, `MerkleBuilder`, `NewMerkleBuilder`, `Magic`, `LucasMagic`, `FrameKindFIBC`, `FrameKindLUCC`), `oracle.go`, `binet.go`, `schema.go`, `ed25519.go`.
- Produces:
  - `BuildConfig{N uint64; Sequence string; FibLimbs, LucasLimbs []uint64; Algo string; Duration time.Duration; Precision, ChallengePrimes int; MerkleChunkBytes uint64; SignKeyPath string; BinOut io.Writer}` ; `Build(cfg BuildConfig) (*TitanCertificate, error)` (0 écriture disque directe).
  - `VerifyOptions{ExpectedEd25519Pubkey ed25519.PublicKey; RequireEd25519 bool}`, `Verify(c *TitanCertificate, opts VerifyOptions) error`.
  - `VerifyFileConfig{Path string; Precision, ChallengePrimes int; MerkleChunkBytes uint64; ExpectedMerkleRoot, VerifyPubkeyPath string; RequireEd25519 bool}`, `VerifyResult` (`ChallengePrimes`, `Residues` `[2:]`, `LucasResidues` `[2:]`, etc.), `VerifyFile(cfg VerifyFileConfig) (*VerifyResult, error)`, `LoadAndVerifyFile(path, verifyPubkeyPath string, requireEd25519 bool) (*TitanCertificate, error)`.
  - `Diff{Field, Left, Right string}`, `CompareReport`, `Compare(a, b *TitanCertificate) (*CompareReport, error)`, `CompareResult(vr *VerifyResult, ext *TitanCertificate) (*CompareReport, error)`.

- [ ] **Step 1: Écrire `pipeline_test.go` (rouge)**
  - `TestBuildFailClosedZeroBytesOnWitnessFailure` : injecter un limb falsifié (bitlen juste, résidu faux) avec un `BinOut` espion → `Build` échoue aux témoins (`M1`/`M2`/Cassini/Pell/défis) et **`BinOut` reçoit 0 octet** ; vérifier `Engine` (`"Fast Doubling"` → `"fibcalc-fast-doubling"`, `"Matrix Exponentiation"` → `"fibcalc-matrix-exponentiation"`, `""` → `"fibcalc"`), 4 pointeurs stats non-nil (`RAMPeakBytes` via `/memory/classes/total:bytes`), `v1.1` (`fib`) et `v1.2` (`lucas`/`pair`).
  - `TestVerifyUnifiedSinglePass` : `v1`/`v1.1`/`v1.2`, rejet `Sci`/`LucasSci` falsifié via `fibc.FormatScientific61`, enforcement `RequireEd25519`/`ExpectedEd25519Pubkey`.
  - `TestVerifyFileUntrustedInputsAndSinglePassMerkle` : auto-détection par 4 magic bytes (même sous extension `.dat`), 1 seule passe Merkle (compteur de lectures/chunks sur mono-trame `.fibc`/`.lucc`, mono-paire `FIBC+LUCC`, multi-trames, multi-paires alternées `(FIBC(N_i), LUCC(N_i))`), rejet fichier vide, troncature, `"LUCC"` avant `"FIBC"` et flux mixte impair ; vérifie `Residues`/`LucasResidues` = tranche `[2:]` hors `M1`/`M2` (et `nil` pour la séquence absente).
  - `TestCompareAndCompareResult` : `MATCH` malgré différences `Engine`/`Regime`/`ElapsedMS`/`RAMPeakBytes`/`CertSHA256`/`Ed25519*`, `MISMATCH` cross-sequence ou diff nommé, rejet multi-termes (`Items != 1` en `fib`/`lucas`, `Items != 2` en `pair`), reformatage `Sci`/`LucasSci` à `ext.SciPrecision` + copie `ChallengePrimes`/`Residues`/`LucasResidues`.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/cert -run 'TestBuild|TestVerify|TestCompare'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `build.go`, `verify.go` et `compare.go`**
  - `build.go` : ordre fail-closed strict (1) validation + chargement `SignKeyPath`, (2) `ExactBitlen*` + Boundary + `sci`, (3) témoins `M1`/`M2`/Cassini/Pell/défis AVANT `BinOut`, (4) `Stream*FrameAndHash(cfg.BinOut, ...)`, (5) `Seal` + `SignEd25519`. `RAMPeakBytes` lu via `runtime/metrics` `/memory/classes/total:bytes` (`0 ReadMemStats`).
  - `verify.go` : `VerifyFile` ouvre via `filepath.Abs` + `os.OpenRoot`, lit 4 magic bytes rejoués via `io.MultiReader`, utilise `merkleTapReader` (1 passe Merkle : `frame1Root = wholeMB.Sum()` à la frontière trame 1, `lucasMB` paresseux uniquement si trame 2 est `"LUCC"`).
  - `compare.go` : `CompareResult` construit le certificat synthétique (`Engine: vr.TargetKind + "-stream"`, `Regime: strings.ToUpper(vr.TargetKind)`, `Sci`/`LucasSci` à `ext.SciPrecision`, `ChallengePrimes`/`Residues`/`LucasResidues` alignés).

- [ ] **Step 4: Vérifier tests `-race`**
  - Run : `cd CPU_new; go test -race -shuffle=on -count=1 ./internal/cert/...`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/cert/
  git commit -m "feat(cert): implement fail-closed Build, single-pass Merkle VerifyFile, and Compare"
  ```

---

### Task 32: Porte de sortie `J5` (`internal/cert`)

**Files:**
- Modify: `CPU_new/internal/cert/pipeline_test.go` (croisement bidirectionnel `TitanCert v1.1`/`v1.2` `CPU/` ↔ `CPU_new/`)

**Interfaces:**
- Consumes: `internal/cert` complet et vecteurs de référence `CPU/`.
- Produces: `internal/cert` qualifié, prêt pour `J6` (`internal/cli`).

- [ ] **Step 1: Ajouter `TestCrossVerifyBidirectionalWithLegacyCPU` dans `pipeline_test.go`**
  - Vérifier et comparer (`MATCH`) des `TitanCert v1.1` et `v1.2` (`lucas` & `pair`) + Ed25519 + Merkle `16M` de référence issus de `CPU/`, et générer un jeu `CPU_new/` vérifiable par `CPU/`.

- [ ] **Step 2: Exécuter la porte de sortie `J5`**
  - Run :
    ```powershell
    cd CPU_new
    $GOLANGCI_LINT = ((Select-String '^GOLANGCI_LINT=' scripts/tools.env).Line -split '=', 2)[1]
    $GOSEC = ((Select-String '^GOSEC=' scripts/tools.env).Line -split '=', 2)[1]
    go test -race -shuffle=on -count=1 -cover ./internal/cert/...
    go test -fuzz=^FuzzDecodeJSON$ -fuzztime=10s ./internal/cert/
    go test ./internal -run 'TestArchitectureLayering|TestRepoInvariants'
    go run $GOLANGCI_LINT run ./internal/cert/...
    go run $GOSEC -tags purego ./internal/cert/...
    ```
  - Expected : PASS, couverture `>= 90 %`, `0` constat `golangci-lint` (`0` stutter `Cert*`, `0 ReadMemStats`) et `0` constat `gosec -tags purego`.

- [ ] **Step 3: Commit**
  ```powershell
  git add CPU_new/internal/cert/pipeline_test.go
  git commit -m "test(cert): verify bidirectional TitanCert parity and J5 exit gate"
  ```

---

### Jalon `J6` — `internal/cli` + `cmd/fibcalc` + `test/e2e` (`Tasks 33..38`)

### Task 33: Socle erreurs POSIX/`ERR_*`, palette ANSI locale, `clockStamp` & `writeAtomicFile` unique

**Files:**
- Modify: `CPU_new/internal/cli/doc.go` (documenter le package ; conserver provisoirement les stubs `BuildInfo` jusqu'à `Task 34` et `Main` jusqu'à `Task 37` pour garder `cmd/fibcalc` compilable)
- Create: `CPU_new/internal/cli/errors.go`, `CPU_new/internal/cli/palette.go`, `CPU_new/internal/cli/clock_windows.go`, `CPU_new/internal/cli/clock_other.go`, `CPU_new/internal/cli/atomicfile.go`, `CPU_new/internal/cli/run_test.go`
- Delete: `CPU_new/internal/cli/cli_stub_test.go`

**Interfaces:**
- Consumes: `golang.org/x/sys/windows` (Windows uniquement), `internal/fib` (`MemoryError`, `InvalidOptionError`, `FormatBytes`).
- Produces:
  - Constantes : `ExitSuccess = 0`, `ExitErrorGeneric = 1`, `ExitErrorTimeout = 2`, `ExitErrorMismatch = 3`, `ExitErrorConfig = 4`, `ExitErrorCanceled = 130` ; `ErrCodeOK`, `ErrCodeUsage`, `ErrCodeVerifyFailed`, `ErrCodePreflightRAM`, `ErrCodePreflightDisk`, `ErrCodeRuntimeIO`, `ErrCodeTimeout`, `ErrCodeCanceled`.
  - Fonctions & types : `ErrorCoder`, `ErrorCodeFor(err error) string`, `ExitCodeFor(err error) int`, `ConfigError`, `CalculationContext`, `CalculationError` (`FormatDiagnostic()`), `MemoryLimitParseError`, `IndexTooLargeError`, `DiskSpaceError`, `palette`, `newPalette(noColor bool)`, `nowStamp() clockStamp`, `(clockStamp).since() time.Duration`, `writeAtomicFile(path string, write func(io.Writer) error) error`, `createScopedFile(path string) (*os.File, func() error, error)`.

- [ ] **Step 1: Écrire les tests unitaires de socle dans `run_test.go` (rouge)**
  - `TestErrorCodesAndExitMapping` : table POSIX ↔ `ERR_*` complète (`fib.MemoryError{Unaddressable: true}` → `ERR_USAGE`/`4`, `{Unaddressable: false}` → `ERR_PREFLIGHT_RAM`/`4`, `DiskSpaceError` → `ERR_PREFLIGHT_DISK`/`4`, `ConfigError`/`fib.InvalidOptionError` → `ERR_USAGE`/`4`, `DeadlineExceeded` → `ERR_TIMEOUT`/`2`, `Canceled` → `ERR_CANCELED`/`130`, `CalculationError.FormatDiagnostic()`).
  - `TestPaletteClockAndAtomicFile` : `NO_COLOR=""` défini désactive ANSI (`t.Parallel()` sans global), `clockStamp.since() >= 0`, `writeAtomicFile` (`0o700` dir, `0o600` tmp, `tmp.Sync()`, `Rename`, rollback propre sans fichier cible si `write` échoue), `createScopedFile` via `os.OpenRoot`.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/cli -run 'TestErrorCodes|TestPaletteClock'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `errors.go`, `palette.go`, `clock_windows.go`, `clock_other.go` et `atomicfile.go`**
  - `clock_windows.go` : `windows.GetSystemTimePreciseAsFileTime(&ft)` stocké en `uint64` (`bits.Mul64(now-s.ticks, uint64(time.Second)) / 10_000_000`, clamp `math.MaxInt64`, `0 unsafe`, `0` global `origin`).
  - `atomicfile.go` : unique `writeAtomicFile` du dépôt (`os.MkdirAll(..., 0o700)` → `os.CreateTemp(dir, ".fibcalc-out-*")` → `tmp.Chmod(0o600)` → `write(tmp)` → `tmp.Sync()` → `tmp.Close()` → `os.Rename`, `defer os.Remove` en erreur, `0 #nosec G304`).

- [ ] **Step 4: Vérifier tests `-race` et cross-compile `linux/amd64`**
  - Run : `cd CPU_new; go test -race -count=1 ./internal/cli -run 'TestErrorCodes|TestPaletteClock'; $env:GOOS='linux'; $env:GOARCH='amd64'; go build ./internal/cli; Remove-Item Env:GOOS,Env:GOARCH`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/cli/
  git commit -m "feat(cli): add POSIX/ERR_* mapping, local palette, uint64 clockStamp, and atomicfile"
  ```

---

### Task 34: Parsing des 37 flags, 21 `FIBCALC_*`, `ListSpec`, `Validate` (7 règles) & `ApplyAdaptiveThresholds`

**Files:**
- Modify: `CPU_new/internal/cli/doc.go` (retirer le stub `BuildInfo` désormais dans `config.go`)
- Create: `CPU_new/internal/cli/config.go`, `CPU_new/internal/cli/env.go`, `CPU_new/internal/cli/listspec.go`, `CPU_new/internal/cli/config_test.go`, `CPU_new/internal/cli/env_test.go`, `CPU_new/internal/cli/fuzz_test.go`

**Interfaces:**
- Consumes: `errors.go`, `palette.go`, `internal/fib` (`ParseMemoryLimit`, `ThresholdDisabled`), `internal/fibc` (`MinSciPrecision`, `MaxSciPrecision`, `DefaultSciPrecision`, `MinMerkleChunkBytes`, `DefaultMerkleChunkBytes`, `MaxMerkleChunkBytes`), `internal/cert` (`MinChallengePrimes`, `MaxChallengePrimes`, `DefaultChallengePrimes`).
- Produces:
  - `BuildInfo{Version, Commit, BuildDate string}`, `AppConfig`, `ListSpec`.
  - `ParseConfig(programName string, args []string, errorWriter io.Writer, availableAlgos []string) (AppConfig, error)`.
  - `HasMachineOutput(args []string) bool`, `HasVersionFlag(args []string) bool`, `PrintVersion(out io.Writer, info BuildInfo)`.
  - `ApplyAdaptiveThresholds(cfg AppConfig) AppConfig`, `ParseListSpec(listStr, rangeStr string) (ListSpec, error)`, `ParseMerkleChunkSize(raw string) (uint64, error)`.

- [ ] **Step 1: Écrire `config_test.go`, `env_test.go` et `fuzz_test.go` (rouge)**
  - `TestFlagSetExact37AndRemovedFlags` : exactement 37 noms enregistrés sur `FlagSet` ; rejet explicite des 7 flags retirés (`-tui`, `-tui-theme`, `-calibrate`, `-auto-calibrate`, `-calibration-profile`, `-profile-max-age`, `-completion`) et `-algo fft`.
  - `TestEnvOverridesIntegrity` : bijection stricte des **21 `FIBCALC_*`** contre `registerFlags`, priorité `CLI > env > défaut`, `parseBoolEnv`, erreurs malformées agrégées via `errors.Join`.
  - `TestStrictUint64ValidateRulesAndAdaptiveThresholds` : `-n` base-10 strict (rejette `+`/`-`/`010`/`0x`/`_`/espaces), rejet positionnels (indice `-n <arg>` si numérique), 7 règles croisées de `Validate` (dont rejet de `-precision 0` explicite via `PrecisionExplicit`, rejet de `-challenge-primes 0` explicite via `ChallengePrimesExplicit`, et `-verify` incompatible avec `-cert-out`/`-sign-key`/`-list`/`-range`/`-o`), `ApplyAdaptiveThresholds` (`numCPU <= 1 -> 0`, `2..16 -> 16_384`, `> 16 -> 32_768` ; `FFTThreshold -> 220_000` 32/64b ; `StrassenThreshold -> 1_024` si `>= 4` sinon `2_048`), `HasVersionFlag` (stop à `--`), `HasMachineOutput` (scannant les args avant `--` ET `FIBCALC_MACHINE_OUTPUT`), format 5 lignes exact de `PrintVersion`.
  - `FuzzParseListSpec` dans `fuzz_test.go`.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/cli -run 'TestFlagSet|TestEnvOverrides|TestStrictUint64'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `config.go`, `env.go` et `listspec.go`**
  - Scinder `Validate` en `validateCore`, `validateThresholds`, `validateList`, `validateCrypto` (chacun `gocyclo <= 12`), agrégeant les erreurs via `errors.Join`. Zéro `hardware.go`, zéro import `x/sys/cpu`.

- [ ] **Step 4: Vérifier tests `-race` et fuzz court**
  - Run : `cd CPU_new; go test -race -count=1 ./internal/cli -run 'TestFlagSet|TestEnvOverrides|TestStrictUint64'; go test -fuzz=^FuzzParseListSpec$ -fuzztime=10s ./internal/cli`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/cli/
  git commit -m "feat(cli): add 37-flag parser, 21 FIBCALC_* overrides, Validate, and FuzzParseListSpec"
  ```

---

### Task 35: Sondes preflight RAM/disque (`0 unsafe`, `0 gopsutil`), `slog` & `pprof`

**Files:**
- Create: `CPU_new/internal/cli/preflight.go`, `CPU_new/internal/cli/preflight_windows.go`, `CPU_new/internal/cli/preflight_linux.go`, `CPU_new/internal/cli/preflight_darwin.go`, `CPU_new/internal/cli/preflight_other.go`, `CPU_new/internal/cli/logging.go`, `CPU_new/internal/cli/profiling.go`, `CPU_new/internal/cli/preflight_test.go`

**Interfaces:**
- Consumes: `errors.go`, `config.go`, `listspec.go`, `atomicfile.go`, `internal/fib` (`EstimateMemory`, `IsAddressable`, `ParseMemoryLimit`, `EstimateFIBCBytes`, `EstimateLUCCBytes`, `EstimateFIBCRangeBytes`), `golang.org/x/sys/windows` (Windows), `golang.org/x/sys/unix` (Linux/Darwin).
- Produces: `preflightProbes`, `defaultPreflightProbes()`, `validateMemoryBudget(cfg, probes)`, `validateOutputDiskSpace(cfg, probes)`, `newDiagnosticLogger(level, machine, errW)`, `startProfiling(cfg, errW) func()`.

- [ ] **Step 1: Écrire `preflight_test.go` (`t.Parallel()` avec `preflightProbes` injecté, rouge)**
  - `TestPreflightMemoryBudget` : `IndexTooLargeError` (`ERR_USAGE`), `MemoryLimitParseError`, dépassement `--memory-limit` et RAM hôte (`maxN` en liste) → `ERR_PREFLIGHT_RAM`, sonde en échec → non bloquant, `MemoryLimitBytes == 0` préservé quand `--memory-limit` est omis.
  - `TestPreflightOutputDiskSpace` : estimations `fib` (`EstimateFIBCBytes`), `lucas` (`EstimateLUCCBytes`, `L(0)=32 B`), `pair` (`FIBC+LUCC`), liste `bin`, liste `sci` (`count*(prec+16)` doublé en `pair`), simple `none`/`sci` (`4096 B`), **`-cert-out` (`6144 B`, sommé à `-o` sur même volume, vérifié séparément sinon)**, sonde disque en échec → non bloquant.
  - `TestDiagnosticLoggerAndProfiling` : `off -> nil`, `TextHandler` vs `JSONHandler` sans `slog.TimeKey` sous `-machine`, `pprof` via `os.OpenRoot` non fatal.

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/cli -run 'TestPreflight|TestDiagnosticLogger'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `preflight.go`, `preflight_{windows,linux,darwin,other}.go`, `logging.go` et `profiling.go`**
  - `preflight_windows.go` : `windows.GetDiskFreeSpaceEx` ; RAM via `debug.SetMemoryLimit(-1)`, court-circuit si `estBytes < 4<<30`, sinon `exec.CommandContext` timeout `2s` avec commande littérale CIM `-Property FreePhysicalMemory,TotalVisibleMemorySize` (repli `TotalVisibleMemorySize`, `0 unsafe`, `0 G204`, `0 noctx`).
  - `preflight_linux.go` : `os.OpenRoot("/proc")` → `meminfo` (`MemAvailable`, repli `MemTotal`) + `unix.Statfs`.
  - `preflight_darwin.go` : `unix.SysctlUint64("hw.memsize")` + `unix.Statfs` (fichier séparé de Linux → `0 G115`/`unconvert` sur `st.Bsize`).
  - `preflight_other.go` : no-op.

- [ ] **Step 4: Vérifier tests `-race` et cross-compile des 4 OS**
  - Run :
    ```powershell
    cd CPU_new
    go test -race -count=1 ./internal/cli -run 'TestPreflight|TestDiagnosticLogger'
    $env:CGO_ENABLED='0'
    $env:GOOS='linux'; $env:GOARCH='arm64'; go build ./internal/cli
    $env:GOOS='darwin'; $env:GOARCH='arm64'; go build ./internal/cli
    $env:GOOS='freebsd'; $env:GOARCH='amd64'; go build ./internal/cli
    Remove-Item Env:GOOS,Env:GOARCH,Env:CGO_ENABLED
    ```
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/cli/
  git commit -m "feat(cli): add zero-unsafe OS preflight probes, slog diagnostics, and os.OpenRoot profiling"
  ```

---

### Task 36: Progression, rendu humain/machine et formats texte verrouillés

**Files:**
- Create: `CPU_new/internal/cli/progress.go`, `CPU_new/internal/cli/display.go`
- Modify: `CPU_new/internal/cli/run_test.go` (tests de rendu)

**Interfaces:**
- Consumes: `palette.go`, `errors.go`, `config.go`, `internal/arith` (`Nat`), `internal/fib` (`Result`), `internal/fibc` (`FormatScientific`, `WriteLimbs`, `WriteLucasLimbs`), `internal/cert` (`VerifyResult`, `CompareReport`).
- Produces: `displayProgress`, `StderrProgressReporter`, `writeStderrWorkerProgress`, `printExecutionConfig`, `printExecutionMode`, `presentComparisonTable`, `writeDisplayResult`, `writeFormattedOutput`, `writeMetadataReport`, `writeCalculationStatus`, `writeVerifyReport`, `writeCompareReport`, `writeMachineError`.

- [ ] **Step 1: Écrire les tests rouges de rendu verrouillé dans `run_test.go`**
  - `TestLockedTextFormatsAndProgress` : exactitude au caractère près du rapport `-o` en `-format none` (`# Fibonacci Calculation Result` vs `# Lucas/Fibonacci Calculation Result`, champs `# Generated:`..`# [Fib |Lucas ]Scientific:`, `F(0) = 0`/`F(n) ≈ ...`/`L(n) ≈ ...`), rapports `-verify` (`VERIFIED_END_TO_END:`/`CERT_CONSISTENT_NOT_E2E_PROOF:`) et `-compare-cert` (`CERT_COMPARE: MATCH|MISMATCH (<left> vs <right>)`, `  DIFF <field> left=<l> right=<r>`), `[error] code=<CODE> exit=<N> msg=<1 ligne>\n`, `[worker] phase=<p> step=<s>/<t> elapsed=<ms>ms\n` (`N >= 1_000_000`, `200 ms`, monotone), indicateurs $O(1)$ (`-d`, zéro `math/big`).

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/cli -run TestLockedTextFormats`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `progress.go` et `display.go`**
  - Toute séquence ANSI provient exclusivement d'un `palette` passé en paramètre (`0` global, `0 math/big`).

- [ ] **Step 4: Vérifier tests `-race`**
  - Run : `cd CPU_new; go test -race -count=1 ./internal/cli -run TestLockedTextFormats`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/cli/
  git commit -m "feat(cli): add progress reporters, local-palette display, and locked report formats"
  ```

---

### Task 37: Orchestration `Main`/`Run` (`-algo all`, `-list`/`-range`, mode crypto 1 passe) & `cmd/fibcalc`

**Files:**
- Modify: `CPU_new/internal/cli/doc.go` (retirer le stub `Main` désormais dans `run.go`)
- Create: `CPU_new/internal/cli/run.go`
- Modify: `CPU_new/internal/cli/run_test.go`, `CPU_new/cmd/fibcalc/main.go`, `CPU_new/cmd/fibcalc/main_test.go`

**Interfaces:**
- Consumes: `internal/arith` (`NewEngine`, `EngineConfig`), `internal/fib` (`NewRunner`, `Options`, `Calculate`, `StreamRange`, `StreamIndices`), `internal/fibc` (`NewStreamWriter`, `AppendScientific`), `internal/cert` (`Build`, `EncodeJSON`, `VerifyFile`, `LoadAndVerifyFile`, `Compare`, `CompareResult`), tous les fichiers internes `cli`.
- Produces:
  - `cli.Main(args []string, info BuildInfo) int`
  - `cli.Run(ctx context.Context, args []string, info BuildInfo, stdout, stderr io.Writer) int`
  - `cmd/fibcalc` (`var Version = "dev"`, `Commit = "unknown"`, `BuildDate = "unknown"`).

- [ ] **Step 1: Écrire `TestRunOutputMatrixAndAtomicCryptoRollback` et tests d'orchestration dans `run_test.go` et `main_test.go` (rouge)**
  - `TestRunOutputMatrixAndAtomicCryptoRollback` :
    - Toutes les cases `(none|bin|sci) × (-o=""|-o=path) × (!q|q) × (FormatExplicit=false|true) × (fib|lucas|pair)` — en particulier **`-q -format none` explicite (`stdout` strictement vide) vs `-q` implicite (`sci\n`)**.
    - `-cert-out` + `-o` + `-format bin` en 1 passe via `writeAtomicFile` : un échec de signature/témoin ne laisse **ni fichier `-o` ni fichier `-cert-out`** sur disque ; `-cert-out` + `-o` + `-format none`/`sci` passe `BinOut: nil` à `cert.Build` ; `[worker] phase=cert step=1/1` si `-progress-stderr && N >= 1_000_000`.
    - `-compare-cert` avec **`suppressStdout = rawStdout`** : `stdout` reste vierge de `CERT_COMPARE:` en `-format bin` **et** en `-format sci` sans `-o`.
  - `TestRunAlgoAllListAndVerify` : `-algo all` (1 seul `*arith.Engine` + 1 `*fib.Runner`, copie `best` avant tri, succès partiel → `exit 0`, `hasResultMismatch` sur `Fib`+`Lucas` → `exit 3`, `firstRootError` + `Diagnostic:`), `-list`/`-range` (`-o` + `none` → `bin`, `-algo all` → `fast` seul, pas de `-progress-stderr`), `-verify` (`exit 0`/`3` y compris fichier absent), `--version`/`--help` (`exit 0`), erreur parse + `-machine` (`exit 4` + `[error] code=ERR_USAGE`).

- [ ] **Step 2: Confirmer l'échec initial**
  - Run : `cd CPU_new; go test ./internal/cli/... ./cmd/fibcalc/... -run 'TestRun'`
  - Expected : FAIL.

- [ ] **Step 3: Implémenter `run.go` et finaliser `cmd/fibcalc/main.go`**
  - Poser `signal.NotifyContext(ctx, syscall.SIGINT, syscall.SIGTERM)` une seule fois à la racine de `Run`.
  - Partager **un seul `*arith.Engine`** (`defer eng.Close()` après `errgroup.Wait()`) entre `fast` et `matrix` en `-algo all` ; passer les noms d'affichage `"Fast Doubling"` / `"Matrix Exponentiation"` à `cert.BuildConfig.Algo` pour produire `Engine: "fibcalc-fast-doubling"` / `"fibcalc-matrix-exponentiation"`.
  - Découper `runVerify`, `runList`, `runSingle`, `executeAlgos`, `presentSingle`, `finalizeCryptoAndSave`, `compareWithExternalCert` pour tenir `gocyclo <= 15` et `funlen <= 100`.

- [ ] **Step 4: Vérifier tests `-race`**
  - Run : `cd CPU_new; go test -race -shuffle=on -count=1 ./internal/cli/... ./cmd/fibcalc/...`
  - Expected : PASS.

- [ ] **Step 5: Commit**
  ```powershell
  git add CPU_new/internal/cli/ CPU_new/cmd/fibcalc/
  git commit -m "feat(cli): implement Main/Run orchestration, 1-pass crypto output, and cmd/fibcalc"
  ```

---

### Task 38: Suite `test/e2e`, harnais différentiel `diff_test.go`, relèvement `minModuleSymbols = 20` & Porte de sortie `J6`

**Files:**
- Modify: `CPU_new/test/e2e/e2e_test.go` (suite E2E complète Choix 1)
- Create: `CPU_new/test/e2e/diff_test.go` (harnais différentiel `CPU/` vs `CPU_new/` §6 points 1–3)
- Modify: `CPU_new/internal/invariants_test.go`, `CPU_new/scripts/check.ps1`, `CPU_new/scripts/check.sh` (relever `minModuleSymbols` de `5` à **`20`** maintenant que `cmd/fibcalc` + `internal/cli` sont complets)

**Interfaces:**
- Consumes: binaire `CPU_new/cmd/fibcalc` (et `CPU/cmd/fibcalc` dans `diff_test.go`).
- Produces: validation bout en bout, matrice différentielle automatisée et plancher `ZeroAVX512ZMM = 20` actif.

- [ ] **Step 1: Écrire `test/e2e/e2e_test.go` et `test/e2e/diff_test.go`**
  - `e2e_test.go` (`t.Parallel()`, skip sous `-short`, binaire compilé une fois dans `os.MkdirTemp`) : `--version` (5 lignes), `--help`, golden `0, 10, 70, 100, 1000`, `fib`/`lucas`/`pair`, `-algo all`/`fast`/`matrix`, `-list`/`-range` + `-o`, `-format bin`/`sci` + `-q`, `-machine` + `-progress-stderr`, cycle crypto complet (`-cert-out` + `-sign-key` + `-format bin -o` → `-verify` `.fibc`/`.lucc`/pair/`.cert.json` + `-verify-pubkey` + `-require-ed25519` + `-compare-cert` `exit 0`/`3`), timeout (`exit 2`), rejets `exit 4` sur `--tui`, `--tui-theme dark`, `--calibrate`, `--auto-calibrate`, `--completion bash`, `--algo fft`.
  - `diff_test.go` (`TestDiffParityAndCrossCert` et sous-tests `TestDiff*`) : activé **uniquement** lorsque `FIBCALC_REF_BIN` est défini (`t.Skip` sinon, protégeant `check.ps1`/`check.sh` et l'exécution post-bascule `J8`) ; compare le binaire `FIBCALC_REF_BIN` (`CPU/`) vs `CPU_new/` sur `N ∈ {0, 1, 2, 3, 92, 93, 94, 100, 1000, 100_000, 1_000_000, 10_000_000, 100_000_000}` × `{fib, lucas, pair}` × `{fast, matrix, all}` (parité 64/64 `FIBC`/`LUCC`/Boundary/Merkle/`sci`/`-list`/`-range`, JSON fixe `ComputeSHA256`+Ed25519, croisement bidirectionnel `TitanCert v1.1/v1.2` `MATCH`).

- [ ] **Step 2: Relever `minModuleSymbols` de `5` à `20` dans `invariants_test.go`, `check.ps1` et `check.sh`**

- [ ] **Step 3: Exécuter la porte de sortie `J6` (`check.ps1` complet, `diff_test.go` activé et 6 cibles)**
  - Run :
    ```powershell
    powershell -NoProfile -File c:\Github\Prospection\CPU_new\scripts\check.ps1
    New-Item -ItemType Directory -Force c:\Github\Prospection\CPU_new\build\qualif | Out-Null
    Push-Location c:\Github\Prospection\CPU; go build -trimpath -o ..\CPU_new\build\qualif\fibcalc_ref.exe ./cmd/fibcalc; Pop-Location
    cd c:\Github\Prospection\CPU_new
    $env:FIBCALC_REF_BIN = 'c:\Github\Prospection\CPU_new\build\qualif\fibcalc_ref.exe'
    go test -race -shuffle=on -count=1 ./test/e2e/...
    Remove-Item Env:FIBCALC_REF_BIN
    Remove-Item -Force build\qualif\fibcalc_ref.exe
    $env:CGO_ENABLED='0'
    $env:GOOS='linux'; $env:GOARCH='386'; go build ./...
    $env:GOOS='linux'; $env:GOARCH='arm64'; go build ./...
    $env:GOOS='windows'; $env:GOARCH='arm64'; go build ./...
    $env:GOOS='darwin'; $env:GOARCH='arm64'; go build ./...
    Remove-Item Env:GOOS,Env:GOARCH,Env:CGO_ENABLED
    ```
  - Expected : `Overall: PASS`, `ZeroAVX512ZMM` `symCount >= 20`, couverture `>= 90 %`, `test/e2e` + `diff_test.go` 100 % PASS (`CPU/` intact), 6 cibles vertes.

- [ ] **Step 4: Commit**
  ```powershell
  git add CPU_new/test/e2e/ CPU_new/internal/invariants_test.go CPU_new/scripts/check.ps1 CPU_new/scripts/check.sh
  git commit -m "test(e2e): add Choice-1 E2E and CPU differential suite, raise ZeroAVX512ZMM floor to 20 (J6)"
  ```

---

### Jalon `J7` — Qualification différentielle, ABBA & PGO (`Tasks 39..43`)

*(Prérequis bloquant : jalons `J0` à `J6` fermés verts.)*

### Task 39: Confirmation `minModuleSymbols = 20` et campagne différentielle 13 × 3 × 3 + croisement `TitanCert`

**Files:**
- Temp (hors git, dans `CPU_new/build/qualif/`, ignoré par `.gitignore`) : binaires de comparaison et journaux différentiels.

**Interfaces:**
- Consumes: `CPU/cmd/fibcalc` (intact) et `CPU_new/cmd/fibcalc`, `CPU_new/test/e2e/diff_test.go`.
- Produces: preuve exécutée de parité 64/64 complète sur la matrice 13 × 3 × 3 et croisement bidirectionnel `TitanCert v1.1/v1.2`.

- [ ] **Step 1: Vérifier `TestRepoInvariants/ZeroAVX512ZMM` au plancher verrouillé `20`**
  - Run : `cd CPU_new; go test -v -count=1 -run 'TestRepoInvariants/ZeroAVX512ZMM|TestInvariantCheckersRejectViolations' ./internal/`
  - Expected : PASS (`symCount >= 20`, `0 zmm`, double témoin négatif PASS).

- [ ] **Step 2: Compiler les 2 binaires sous `CPU_new/build/qualif/` (zéro écriture dans `CPU/`) et exécuter la campagne différentielle complète**
  - Run :
    ```powershell
    New-Item -ItemType Directory -Force c:\Github\Prospection\CPU_new\build\qualif | Out-Null
    Push-Location c:\Github\Prospection\CPU; go build -trimpath -o ..\CPU_new\build\qualif\fibcalc_ref.exe ./cmd/fibcalc; Pop-Location
    cd c:\Github\Prospection\CPU_new
    go build -trimpath -o build\qualif\fibcalc_new.exe ./cmd/fibcalc
    $env:FIBCALC_REF_BIN = 'c:\Github\Prospection\CPU_new\build\qualif\fibcalc_ref.exe'
    go test -v -count=1 ./test/e2e/... -run TestDiff
    Remove-Item Env:FIBCALC_REF_BIN
    git -C c:\Github\Prospection status --short CPU/
    ```
  - Couvre les 13 indices (`0..100M`) × 3 séquences × 3 algos, `-format sci -precision {1,7,17,34}`, `-list`/`-range`, parité `ComputeSHA256`+Ed25519 sur 3 JSON figés (`v1.1 fib`, `v1.2 lucas`, `v1.2 pair`), et croisement bidirectionnel `CPU/ ↔ CPU_new/` (`VERIFIED_END_TO_END:` + `CERT_COMPARE: MATCH`) ; `git status --short CPU/` reste strictement vide.

---

### Task 40: Oracles externes grande échelle ADR-0017 (`1B`, `10B` obligatoires ; `50B`, `100B` recommandés)

**Files:**
- Temp (hors git) : `CPU_new/build/qualif/oracles_adr0017.log` (chiffres consignés puis intégrés à `ADR-0019` en `Task 46`).

**Interfaces:**
- Consumes: `CPU/cmd/fibcalc` et `CPU_new/cmd/fibcalc`, hashes normatifs `CPU/docs/adr/0017-hybrid-fermat-ntt-scale-100b.md`.
- Produces: preuve SHA-256 64/64, temps calc, pics mémoire et `gc_cycles = 0`.

- [ ] **Step 1: Oracles obligatoires `1B` et `10B` (même session, même station, `CPU/` puis `CPU_new/`)**
  - Lancer `-algo fast -format bin -o <tmp.fibc> -d -log-level debug` (mesurer `PeakWorkingSet64` sous Windows ou `VmHWM` via `/usr/bin/time -v` sous WSL ; supprimer `<tmp.fibc>` après `SHA-256`) :
    - `N = 1_000_000_000` : SHA-256 == `c084099bdc04b4394a368707c8cc549d5a891822891b00066ecd3a0be9290092`, calc `<= CPU/ + 2 %`, `gc_cycles = 0`.
    - `N = 10_000_000_000` : SHA-256 == `725499faec5be51a9b92be7583ddbc1103573e68a5b6ce07b095bbf93d3d4217`, calc `<= CPU/ + 2 %`, pic mémoire `<= CPU/ + 5 %`, `gc_cycles = 0`.

- [ ] **Step 2: Oracles recommandés avant bascule `50B` et `100B` (Palier 3 NTT réel + transition Fermat→NTT)**
  - Si `>= 45 GiB` RAM libre et `>= 12 GiB` disque libre :
    - `N = 50_000_000_000` (Direct) : SHA-256 == `684aaf382834a8290e0cc0ced5f13830e0d2fee9043d357d6f32c45d930e0f15`, pic `<= 41 GiB`.
    - `N = 100_000_000_000` (Direct) : SHA-256 == `a958718e6c54be3e160dd7deefd93bbda9337995213bda187f0e7400ff3f0f05`, pic `<= 41 GiB`.
    - `N = 100_000_000_000` (Compact `-memory-limit 44G`) : SHA-256 == `a958718e6c54be3e160dd7deefd93bbda9337995213bda187f0e7400ff3f0f05`, pic `<= 32 GiB`.
  - **Plan de repli `R3`** si dépassement pic mémoire : (1) désactiver `nttPlanCache` au-delà de `64M` limbs ; (2) reproduire exactement la séquence `releaseArenaBeforeGiantFinal` + `FreeX`/`FreeY` + `debug.FreeOSMemory()` ; (3) sinon documenter et **bloquer la bascule (`No-Go`)**.

---

### Task 41: Matrice de compilation 6 cibles, `-tags purego -race`, `fuzz-smoke` (10 fuzzers) & smoke Docker

**Files:**
- Aucun fichier modifié (vérification pure sur `CPU_new/`).

**Interfaces:**
- Consumes: arbre complet `CPU_new/`, `CPU_new/scripts/check.sh`, `CPU_new/Makefile`, `CPU_new/Dockerfile`.
- Produces: preuve d'exécution sur 6 cibles, WSL Linux, 10 fuzzers et image OCI.

- [ ] **Step 1: Exécuter la matrice des 6 cibles depuis `CPU_new/`**
  ```powershell
  cd CPU_new
  go build ./...; go vet ./...; go test -race -shuffle=on -count=1 ./...
  go build -tags purego ./...; go vet -tags purego ./...; go test -tags purego -race -shuffle=on -count=1 ./...
  $env:CGO_ENABLED='0'
  $env:GOOS='linux'; $env:GOARCH='386'; go build ./...; go vet ./...
  $env:GOOS='linux'; $env:GOARCH='arm64'; go build ./...; go vet ./...
  $env:GOOS='windows'; $env:GOARCH='arm64'; go build ./...; go vet ./...
  $env:GOOS='darwin'; $env:GOARCH='arm64'; go build ./...; go vet ./...
  Remove-Item Env:GOOS,Env:GOARCH,Env:CGO_ENABLED
  ```
  - Expected : `$LASTEXITCODE == 0` à chaque étape.

- [ ] **Step 2: Gate WSL `check.sh`, `make fuzz-smoke` (10 fuzzers) et smoke Docker**
  - Run : `wsl bash -lc "cd /mnt/c/Github/Prospection/CPU_new && bash scripts/check.sh && make fuzz-smoke"`
  - Si Docker est disponible : `docker build` depuis `CPU_new/` avec `--build-arg VERSION=qualif --build-arg COMMIT=... --build-arg BUILD_DATE=...`, vérifier `--version` et `/usr/share/doc/fibcalc/{LICENSE,NOTICE}`.

---

### Task 42: Protocole ABBA froid-vs-froid `CPU/` vs `CPU_new/` (`benchstat -ignore pkg`, repli `R5`)

**Files:**
- Temp (hors git) : `CPU_new/build/qualif/abba_{fib,ntt}_{cpu,new}.txt`.
- Temp (nettoyé en `finally`, jamais commité) : `CPU/internal/fibonacci/abba_cold_tmp_test.go` pour désactiver `globalTransformCache` sur `CPU/` `MatrixExp/{1M,10M}`.

**Interfaces:**
- Consumes: `BenchmarkFibonacci/{FastDoubling,MatrixExp}/{100K,1M,10M,100M}` (seuils `16_384`/`220_000`/`1_024`) et `BenchmarkNTT/{SqrNTTTo,MulNTTFinalTo_Direct,MulNTTFinalTo_Compact}/{4K_words,32K_words,128K_words}` dans `CPU/` et `CPU_new/`, `BENCHSTAT` depuis `CPU_new/scripts/tools.env`.
- Produces: tableaux `benchstat -ignore pkg` prouvant la conformité aux critères bloquants de §6.

- [ ] **Step 1: Mettre en place le harnais froid-vs-froid sans modification durable de `CPU/`**
  - Créer temporairement (sous `try { ... } finally { Remove-Item -Force ... }`) `CPU/internal/fibonacci/abba_cold_tmp_test.go` exposant `BenchmarkFibonacciCold/MatrixExp/{1M,10M}` avec `FFTCacheEnabled: &disabled` (`false`). Vérifier `git status --short CPU/` vide en fin de capture.

- [ ] **Step 2: Capturer 1 warm-up jeté + 4 blocs alternés A→B→B→A (`-count=2 -benchtime=3x`, 8 échantillons)**
  - Station sur secteur, charge de fond minimale :
    - Famille 1 (`BenchmarkFibonacci`) :
      - Côté A (`CPU/internal/fibonacci`), exécuter **deux filtres disjoints** pour exclure les runs chauds `MatrixExp/{1M,10M}` (alternance top-level compatible avec `testing.splitRegexp`) : `-bench='^BenchmarkFibonacci/FastDoubling/(100K|1M|10M|100M)$|^BenchmarkFibonacci/MatrixExp/(100K|100M)$'` puis `-bench='^BenchmarkFibonacciCold/MatrixExp/(1M|10M)$'`.
      - Côté B (`CPU_new/internal/fib`), exécuter `-bench='^BenchmarkFibonacci/(FastDoubling|MatrixExp)/(100K|1M|10M|100M)$'`.
      - Normaliser le préfixe sans BOM dans `build/qualif/abba_fib_cpu.txt` avant `benchstat` : `[System.IO.File]::WriteAllText((Resolve-Path build/qualif/abba_fib_cpu.txt), ((Get-Content -Raw build/qualif/abba_fib_cpu.txt) -replace 'BenchmarkFibonacciCold/', 'BenchmarkFibonacci/'), (New-Object System.Text.UTF8Encoding $false))`.
    - Famille 2 (`BenchmarkNTT`) : `CPU/internal/bigfft` (A) vs `CPU_new/internal/arith` (B) sur `^BenchmarkNTT/(SqrNTTTo|MulNTTFinalTo_Direct|MulNTTFinalTo_Compact)/(4K_words|32K_words|128K_words)$`.

- [ ] **Step 3: Analyser via `benchstat -ignore pkg` et appliquer les critères bloquants + repli `R5`**
  - Run :
    ```powershell
    cd CPU_new
    $BENCHSTAT = ((Select-String '^BENCHSTAT=' scripts/tools.env).Line -split '=', 2)[1]
    go run $BENCHSTAT -ignore pkg build/qualif/abba_fib_cpu.txt build/qualif/abba_fib_new.txt
    go run $BENCHSTAT -ignore pkg build/qualif/abba_ntt_cpu.txt build/qualif/abba_ntt_new.txt
    ```
  - **Assertions bloquantes (§6)** : 0 delta `sec/op > +2.00 %` (`p < 0.05`, `~` accepté) ; **`allocs/op < 100`** (cible `~15–45`) sur les 3 variantes `BenchmarkNTT/*/32K_words` ; consigner geomean `sec/op <= 0 %` (non bloquant).
  - **Repli `R5`** : en cas de bruit P/E-cores, porter à 16 échantillons (8 blocs A→B→B→A), priorité haute sur secteur, et contre-vérifier sous WSL2 Linux.

---

### Task 43: Régénération `CPU_new/cmd/fibcalc/default.pgo` frais & validation ABBA PGO + `0 zmm`

**Files:**
- Create: `CPU_new/cmd/fibcalc/default.pgo`

**Interfaces:**
- Consumes: `CPU_new/internal/fib` benchmarks, binaire `CPU_new/cmd/fibcalc` (`-pgo=off`), `go tool pprof -proto`.
- Produces: profil PGO frais consommé par `-pgo=auto` (`Makefile` et `Dockerfile`), validé ABBA + `0 zmm`.

- [ ] **Step 1: Générer et fusionner le profil PGO frais depuis `CPU_new/` (jamais copié de `CPU/`)**
  ```powershell
  cd CPU_new
  New-Item -ItemType Directory -Force build | Out-Null
  go test -cpuprofile=build/bench.prof -bench='^BenchmarkFibonacci/(FastDoubling|MatrixExp)$' -benchtime=5s -count=3 -run='^$' ./internal/fib/
  go build -pgo=off -trimpath -o build/fibcalc_nopgo.exe ./cmd/fibcalc
  .\build\fibcalc_nopgo.exe -n 10000000 -algo all -format bin -o build/pgo.fibc -cert-out build/pgo.cert.json -cpuprofile build/cli.prof -q
  go tool pprof -proto -output cmd/fibcalc/default.pgo build/bench.prof build/cli.prof
  Remove-Item -Force build/bench.prof, build/cli.prof, build/pgo.fibc, build/pgo.cert.json, build/fibcalc_nopgo.exe
  go tool pprof -top -nodecount=15 cmd/fibcalc/default.pgo
  ```
  - Vérifier uniquement des symboles `internal/{arith,fib,fibc,cert,cli}` (0 `internal/bigfft`, 0 `internal/fibonacci`) et utiliser impérativement `-output` (jamais `>` en PowerShell 5.1 qui passerait par `Out-File` UTF-16LE et corromprait le protobuf gzippé).

- [ ] **Step 2: Valider ABBA `-pgo=auto` vs `-pgo=off` + contrôle `0 zmm` post-PGO**
  - Comparer 4 blocs A→B→B→A (`-count=2 -benchtime=3x`) entre `-pgo=off` et `-pgo=cmd/fibcalc/default.pgo` sur `./internal/fib/` via `$BENCHSTAT = ((Select-String '^BENCHSTAT=' scripts/tools.env).Line -split '=', 2)[1]; go run $BENCHSTAT pgo_off.txt pgo_auto.txt` (0 delta `> +2 %` avec `p < 0,05`, geomean `<= 0 %`).
  - Run :
    ```powershell
    powershell -NoProfile -File c:\Github\Prospection\CPU_new\scripts\check.ps1
    wsl bash -lc "cd /mnt/c/Github/Prospection/CPU_new && bash scripts/check.sh"
    ```
  - Expected : `Overall: PASS` sur Windows et WSL (`0 zmm`, `symCount >= 20`, couverture `>= 90 %`).

- [ ] **Step 3: Commit**
  ```powershell
  git add CPU_new/cmd/fibcalc/default.pgo
  git commit -m "perf(cpu-new): generate and validate fresh default.pgo (J7.5)"
  ```

---

### Jalon `J8` — Go/No-Go & Bascule réversible `CPU_new/` → `CPU/` (`Tasks 44..47`)

### Task 44: Revue Go/No-Go bloquante (10 critères) et accord explicite de l'utilisateur

**Files:**
- Aucun fichier modifié (porte de décision humaine).

**Interfaces:**
- Consumes: preuves exécutées de `Tasks 1..43`.
- Produces: verdict Go/No-Go consigné et accord explicite de l'utilisateur avant toute modification de `CPU/`.

- [ ] **Step 1: Contrôler les 10 critères Go/No-Go bloquants (§8)**
  1. `CPU_new/scripts/check.ps1` PASS (`-race`, `0 zmm >= 20 sym`, `gosec -tags purego`, `golangci-lint`, `govulncheck`, couverture `>= 90 %`).
  2. `wsl bash CPU_new/scripts/check.sh` PASS.
  3. `TestArchitectureLayering` (7 prod + 2 test, 7 arêtes) et `11/11` `TestRepoInvariants` + témoins négatifs PASS.
  4. 6 cibles de compilation + `-tags purego -race` + 10 fuzzers `fuzz-smoke` PASS.
  5. Matrice différentielle 13 × 3 × 3, `sci`, `-list`/`-range`, JSON fixe et croisement bidirectionnel `TitanCert v1.1/v1.2` PASS.
  6. Oracles ADR-0017 `1B` et `10B` obligatoires conformes (`SHA-256` 64/64, calc `<= +2 %`, RAM `<= +5 %`, `gc=0`) ; résultats `50B`/`100B` consignés.
  7. ABBA bloquant §6 conforme (`0` delta `> +2 %` avec `p < 0,05`, `< 100 allocs/op` sur `NTT/*/32K_words`).
  8. Attribution BSD-3-Clause complète (`LICENSE`, `NOTICE`, `internal/arith/LICENSE`, 6 en-têtes Palier 2).
  9. `CPU_new/cmd/fibcalc/default.pgo` frais validé ABBA + `0 zmm`.
  10. `CPU/` strictement intact (`git diff CPU/` vide).

- [ ] **Step 2: Présenter le bilan chiffré à l'utilisateur et attendre son accord explicite**
  - Si un critère échoue → **No-Go**, arrêt immédiat, `CPU/` intact. Ne lancer `Task 45` qu'après autorisation explicite.

---

### Task 45: Archive git `CPU/` et transfert/actualisation config dev, `.env.example`, `README.md`, `CHANGELOG.md`, `bench-baseline.txt`

**Files:**
- Create: `CPU_new/.devcontainer/devcontainer.json`, `CPU_new/CONTRIBUTING.md`, `CPU_new/.env.example`, `CPU_new/README.md`, `CPU_new/CHANGELOG.md`, `CPU_new/docs/audits/INDEX.md`, `CPU_new/docs/audits/bench-baseline.txt`

**Interfaces:**
- Consumes: fichiers historiques dans `CPU/` + chiffres mesurés `J7`.
- Produces: tag d'archive réversible `archive/cpu-pre-rewrite-2026-12-30` + fichiers racine/dev/baseline prêts dans `CPU_new/`.

- [ ] **Step 1: Créer le tag git annoté d'archive sur `CPU/` actuel**
  ```powershell
  git status --short CPU/
  git tag -a archive/cpu-pre-rewrite-2026-12-30 -m "Archive CPU/ v5 avant bascule CPU_new/ (ADR-0019)"
  git rev-parse --verify archive/cpu-pre-rewrite-2026-12-30
  ```

- [ ] **Step 2: Transférer et adapter `.devcontainer/devcontainer.json`, `CONTRIBUTING.md`, `.env.example`**
  - `.devcontainer/devcontainer.json` : retirer `libgmp-dev` et sa mention.
  - `CONTRIBUTING.md` : actualiser sur 7 packages / 7 arêtes, `*fib.Runner`, 10 fuzzers, `check.ps1`/`check.sh` (`0 zmm`, `gosec -tags purego`), retrait `gmp`/TUI/calibration.
  - `.env.example` : exactement les **21 `FIBCALC_*`** de §5.5 (retirer les 6 variables supprimées et `fft` de `FIBCALC_ALGO`).

- [ ] **Step 3: Actualiser `README.md`, `CHANGELOG.md`, `docs/audits/INDEX.md` et régénérer `bench-baseline.txt`**
  - Run : `wsl bash -lc "cd /mnt/c/Github/Prospection/CPU_new && make bench-baseline"`
  - Vérifier que `CPU_new/docs/audits/bench-baseline.txt` contient uniquement `FastDoubling`/`MatrixExp` (`100K/1M/10M`, 0 `FFTBased`) en LF.

- [ ] **Step 4: Commit**
  ```powershell
  git add CPU_new/.devcontainer CPU_new/CONTRIBUTING.md CPU_new/.env.example CPU_new/README.md CPU_new/CHANGELOG.md CPU_new/docs/audits
  git commit -m "docs(cpu-new): transfer devcontainer, contributing, env example, and refresh baseline (J8.2)"
  ```

---

### Task 46: Conservation `docs/adr/0000..0018`, rédaction `ADR-0019`, réécriture/purge `docs/` et garde `TestMarkdownLinksValid`

**Files:**
- Create: `CPU_new/docs/adr/0000-template.md` .. `0018-ntt-asm-amd64-arm64.md` (copie intacte), `CPU_new/docs/adr/0019-native-uint64-stateless-rewrite.md`, `CPU_new/docs/{ARCH,BUILD,PERFORMANCE,PORTABILITY,REFERENCES,TESTING}.md`, `CPU_new/docs/algorithms/{BIGFFT,COMPARISON,FAST_DOUBLING,FFT,MATRIX,PROGRESS_BAR_ALGORITHM}.md`, `CPU_new/docs/architecture/{README,system-context,container-diagram,dependency-graph,component-diagram}.md`, `CPU_new/docs/architecture/flows/{config-flow,fastdoubling,fft-pipeline,matrix}.md`, `CPU_new/docs/architecture/patterns/{design-patterns,interface-hierarchy}.md`, `CPU_new/docs/architecture/validation/validation-report.md`
- Modify: `CPU_new/internal/invariants_test.go` (ajout `checkMarkdownLinksValid`, `TestMarkdownLinksValid` + témoin négatif)

**Interfaces:**
- Consumes: `CPU/docs/` (référence historique), `internal/arch_test.go`, résultats `J7`.
- Produces: corpus `docs/` synchronisé 7 packages sans les 4 guides retirés (`TUI_GUIDE.md`, `CALIBRATION.md`, `algorithms/GMP.md`, `architecture/flows/tui-flow.md`) + garde permanente 0 lien Markdown mort.

- [ ] **Step 1: Copier `docs/adr/0000..0018` intacts (SHA-256 vérifié) et rédiger `ADR-0019`**
  - `ADR-0019` liste exhaustivement les décisions antérieures déclarées caduques/remplacées (`ADR-0002`, `ADR-0003`, `ADR-0007`, parties TUI/calibration/GMP d'`ADR-0010`/`0011`/`0013`, `ADR-0014 D1/D2/D4`, `ADR-0016 D5`, `ADR-0017 D5`) et consigne les chiffres vérifiés de `J7`.

- [ ] **Step 2: Réécrire les guides `docs/`, `docs/algorithms/` et `docs/architecture/`**
  - Synchroniser tous les diagrammes Mermaid sur 7 packages prod + 2 test / 7 arêtes ; éliminer toute référence aux 4 fichiers retirés.

- [ ] **Step 3: Ajouter `checkMarkdownLinksValid` + témoin négatif dans `CPU_new/internal/invariants_test.go` et vérifier**
  - Parcourt tous `*.md` hors blocs de code ```` ``` ````, vérifie cible relative et `#anchor` (slug GitHub) ; allowlist historique nominative limitée à l'unique lien d'archive intact `("docs/adr/0015-perf-audit-2026-12-decisions.md", "../../internal/audit_ids_test.go")` (fichier legacy absent de `CPU_new/`, tout autre lien cassé y compris dans `docs/adr/` reste rejeté) ; témoin négatif `broken.md` vérifiant rejet sur fichier manquant et ancre absente.
  - Run : `cd CPU_new; go test -v -race -count=1 -run 'TestMarkdownLinksValid|TestRepoInvariants|TestInvariantCheckersRejectViolations' ./internal/`
  - Expected : PASS (`0` lien mort, `0` `\r`/BOM).

- [ ] **Step 4: Commit**
  ```powershell
  git add CPU_new/docs/ CPU_new/internal/invariants_test.go
  git commit -m "docs(cpu-new): preserve ADRs 0000-0018, add ADR-0019, rewrite guides, enforce 0 dead links (J8.3)"
  ```

---

### Task 47: Bascule réversible `CPU/` ← `CPU_new/` et double passe finale `check.ps1` + `check.sh`

**Files:**
- Modify: `CPU/` (remplacé intégralement par `CPU_new/`)
- Delete: `CPU_new/` (déplacé vers `CPU/`), `CPU/docs/{TUI_GUIDE,CALIBRATION,algorithms/GMP,architecture/flows/tui-flow}.md`, 17 anciens packages `CPU/internal/*`

**Interfaces:**
- Consumes: `CPU_new/` qualifié + tag `archive/cpu-pre-rewrite-2026-12-30` + accord explicite utilisateur (`Task 44`).
- Produces: `CPU/` en production validé Windows + WSL.

- [ ] **Step 1: Purger les artefacts non suivis et basculer par renommage réversible**
  ```powershell
  if (Test-Path c:\Github\Prospection\CPU_new\build) { Remove-Item -Recurse -Force c:\Github\Prospection\CPU_new\build }
  git status --short CPU_new/
  Rename-Item -Path c:\Github\Prospection\CPU -NewName CPU_legacy_backup
  Rename-Item -Path c:\Github\Prospection\CPU_new -NewName CPU
  ```
  - Vérifier que `CPU/go.mod` déclare `module github.com/agbruneau/Fib/CPU` et que les 4 fichiers retirés sont absents de `CPU/docs/`.

- [ ] **Step 2: Double passe finale obligatoire sur le nouveau `CPU/`**
  ```powershell
  powershell -NoProfile -File c:\Github\Prospection\CPU\scripts\check.ps1
  wsl bash -lc "cd /mnt/c/Github/Prospection/CPU && bash scripts/check.sh"
  wsl bash -lc "cd /mnt/c/Github/Prospection/CPU && make build && ./build/fibcalc --version && ./build/fibcalc -n 1000000 -algo all -q && make clean"
  ```
  - Expected : `Overall: PASS` sur Windows et WSL (`-race`, `0 zmm >= 20 sym`, `golangci-lint` 0, `gosec -tags purego` 0, couverture `>= 90 %`, `govulncheck` 0, `TestMarkdownLinksValid` PASS). En cas d'échec imprévu, retour arrière immédiat par renommage inverse.

- [ ] **Step 3: Supprimer `CPU_legacy_backup` et commiter la bascule**
  ```powershell
  Remove-Item -Recurse -Force c:\Github\Prospection\CPU_legacy_backup
  git status --short
  git add -A CPU CPU_new
  git commit -m "feat(cpu): switch CPU/ to native uint64 stateless rewrite (ADR-0019)"
  ```

---

## Verification Plan

### Portes automatisées par jalon (`J0..J8`)

| Jalon | Commande Windows PowerShell 5.1 | Commande WSL bash (quand applicable) | Critère de passage |
|---|---|---|---|
| `J0` | `powershell -NoProfile -File CPU_new\scripts\check.ps1` | `wsl bash -lc "cd /mnt/c/Github/Prospection/CPU_new && bash scripts/check.sh"` | `Overall: PASS` ; `9` packages / `7` arêtes ; `11/11` invariants + témoins négatifs ; `0 zmm` (`>= 5` sym) |
| `J1` | `cd CPU_new; go test -race -shuffle=on -count=1 ./internal/arith; go test -tags purego -race ./internal/arith; go test ./internal/arith -fuzz=^FuzzMul$ -fuzztime=30s; go test ./internal/arith -fuzz=^FuzzSqr$ -fuzztime=30s` + ABBA `BenchmarkArithTier1` + `.\scripts\check.ps1` | — | Parité `ForcePureGo` vs 11/10 noyaux ; ABBA `<= 543` limbs : 0 delta `> +2 %` (`p < 0,05`) ; `check.ps1` PASS |
| `J2` | `cd CPU_new; go test -race -shuffle=on ./internal/arith; go test ./internal/arith -fuzz=^FuzzNTTMulSqr$ -fuzztime=30s` + ABBA `BenchmarkNTT` + 6 cibles + `.\scripts\check.ps1` | — | Parité 31/30 noyaux ; ABBA 0 delta `> +2 %` (`p < 0,05`) ; `< 100 allocs/op` sur `32K_words` ; 6 fichiers BSD-3-Clause |
| `J3` | `cd CPU_new; go test -race -shuffle=on -count=1 -cover ./internal/fibc/...; go test -fuzz=^FuzzInspectStream$ -fuzztime=10s ./internal/fibc/` + `golangci-lint` + `gosec -tags purego` + `linux/386` | — | 26/26 `fibc_sha256` golden ; parité `"FIBC"`/`"LUCC"` vs `CPU/` ; Stage 1 `0 alloc` ; couverture `>= 90 %` |
| `J4` | `cd CPU_new; go test -race -shuffle=on -count=1 -cover ./cmd/generate-golden/... ./internal/fib/...` + 4 fuzzers + `-tags purego -race` + ABBA `BenchmarkFibonacci` | — | Golden `bee18603...` octet-identique ; `rapid` + NTT seuil `2048` Direct/Compact PASS ; ABBA bloquant §6 ; couverture `>= 90 %` |
| `J5` | `cd CPU_new; go test -race -shuffle=on -count=1 -cover ./internal/cert/...; go test -fuzz=^FuzzDecodeJSON$ -fuzztime=10s ./internal/cert/` + `golangci-lint` + `gosec -tags purego` | — | Parité `ComputeSHA256`+Ed25519 sur JSON figés ; croisement bidirectionnel `MATCH` ; 1 passe Merkle ; couverture `>= 90 %` |
| `J6` | `powershell -NoProfile -File CPU_new\scripts\check.ps1; cd CPU_new; go test -race -shuffle=on -count=1 ./test/e2e/...` + 6 cibles | — | `test/e2e` + `diff_test.go` 100 % PASS ; `ZeroAVX512ZMM` relevé à `>= 20` sym ; 6 cibles vertes |
| `J7` | Matrice 13×3×3 + oracles `1B`/`10B` + 6 cibles + ABBA froid-vs-froid `benchstat -ignore pkg` + PGO `default.pgo` + `.\scripts\check.ps1` | `wsl bash -lc "cd /mnt/c/Github/Prospection/CPU_new && bash scripts/check.sh && make fuzz-smoke"` | 10 critères Go/No-Go (§8) tous verts ; `0 zmm` post-PGO ; `CPU/` intact |
| `J8` | `powershell -NoProfile -File CPU\scripts\check.ps1` | `wsl bash -lc "cd /mnt/c/Github/Prospection/CPU && bash scripts/check.sh && make build && ./build/fibcalc --version && ./build/fibcalc -n 1000000 -algo all -q && make clean"` | `Overall: PASS` Windows + WSL sur `CPU/` final ; `TestMarkdownLinksValid` 0 lien mort ; tag `archive/cpu-pre-rewrite-2026-12-30` présent |

### Vérifications et décisions manuelles requises

1. **Oracles recommandés `50B` et `100B` (`Task 40`, jalon `J7`)** : sur station disposant de `>= 45 GiB` RAM libre et `>= 12 GiB` disque libre, exécuter `50B` Direct (`<= 41 GiB`), `100B` Direct (`<= 41 GiB`) et `100B` Compact `-memory-limit 44G` (`<= 32 GiB`) et contrôler la parité 64/64 avec les SHA-256 ADR-0017 ; si la station ne dispose pas de la RAM requise, consigner explicitement l'omission pour la revue `Task 44`.
2. **Décision de repli dernier recours `R1` (si applicable en `Task 9`)** : validation explicite de l'utilisateur avant toute réintroduction de `math/big` sur le Palier 1 de `internal/arith`.
3. **Accord Go/No-Go et autorisation de bascule (`Task 44`, jalon `J8`)** : revue humaine du bilan chiffré `J7` et feu vert explicite avant d'exécuter `Task 45`–`Task 47` (`CPU_new/` → `CPU/`).
