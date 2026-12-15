# R07 closure ledger (stdlib depth)

Status: **in progress** on the expanded scope selected for R07. This is the
execution ledger, not a claim that a stage is complete. A row closes only when
its implementation, independent positive and negative expectations, documented
limits, maintained gate wiring and promised backend/platform runs all exist.
Dated prose in `REMAINING_WORK.md` is historical when it disagrees with the
current source and this ledger.

Baseline at merged `main` commit `9ed1c1f8e334e63d7257c88629b44529d3dbd7d1`:
117 stdlib modules (72 maintained, 45 standalone/example-only), 1,028 `.sa`
files / 7,305,545 bytes, and bootstrap pins 300 / 66 / 1.

## Stage gates

| Stage | Scope and objective closure evidence | State |
| --- | --- | --- |
| 1 | Promote `sxlog`, `sxretry`, `sxcli`, `sxbn`; extract the flat `sxcfg` facade so logging does not require configuration dependencies. Repair argv0/indexing, integer domains, persistent logger state, genuine Bengali cardinals and malformed-input behavior. Freeze independent `.want` files, run seed-min, gen2, native_aot and sxc_native, and wire the guarded aggregate. | Implemented; focused, demo and documentation gates green; full guarded CI pending |
| 2 | Unicode depth: official UAX #9 bidi, UAX #14 line-break, UAX #29 sentence-break and UCA/DUCET collation payloads; generated bounded tables, explicit normalization/casing/tailoring decisions, full conformance on full backends plus compact four-backend companions. | Pending |
| 3 | Durable store: crash/restart persistence, atomic replacement/recovery, explicit transactions/rollback, bounded SQL parser/executor, negative controls and gen2 + full-native filesystem acceptance. | Pending |
| 4 | Real sockets: public Sayanox socket API backed by genuine kernel operations (not the fixed `sxnet_io_lib` HTTP fixture), explicit platform/refusal matrix, bounded IPv4 loopback stream/datagram acceptance and hostile-I/O controls. | Pending |
| 5 | Advanced regex and TOML: documented syntax/feature closure, bounded execution, independent cross-implementation oracles, malformed/catastrophic-input controls and four-backend compact coverage. | Pending |
| 6 | Audit every baseline standalone module below: either wire it to the same acceptance standard or explicitly retain it as standalone with a technical reason and honest capability boundary. Reconcile inventory, census, Linguist and pins in contract -> entry order. | Pending |
| 7 | Final proof: every focused gate, cold complete `./sx ci`, `./sx ci-guard-check`, clean tree and successful hosted PR CI/Docs checks on the exact head. | Pending |

## Stage 1 evidence snapshot

Before the full guarded run, the rebuilt checked-in root entry passed
`./sx verify-entry` and `./sx target test-stdlib-r07` (36 s in the focused
`tools/sxbuild` run). All six frozen fixtures matched on all four backends,
including 14 real-argv CLI invocations and the coexistence probe. All four
updated/new demos compiled and ran byte-identically on seed-min, gen2,
native_aot and sxc_native (the CLI demo used real flags, an option, positional
arguments and `--`). `test-doc-claims` passed with 53 active guides, 151
preflighted root commands, 118 = 77 + 41 stdlib modules and 1,036 tracked
`.sa` files / 7,368,955 bytes; `test-docsite` rendered 52 documents
deterministically. These are Stage 1 prerequisites, not closure of stages 2–7.

## Standalone-module disposition audit

The baseline 45 rows are intentionally listed one by one so an inventory edit
cannot silently drop a module. `Retain` is a supported disposition only with a
specific non-goal or duplication reason; `Wire` requires maintained fixtures
and backend execution, not merely an import or demo.

| Module | Disposition | Required/landed evidence | State |
| --- | --- | --- | --- |
| `adv_calendar` | Pending | Compare against maintained `datetime` | Open |
| `adv_color` | Pending | Integer/range/color-model audit | Open |
| `adv_compress` | Pending | RLE round-trip/adversarial ratio controls | Open |
| `adv_crypto_lite` | Pending | Toy-only security boundary | Open |
| `adv_encode` | Pending | Compare against maintained codecs | Open |
| `adv_finance` | Pending | Domain/cross-backend audit | Open |
| `adv_geometry2` | Pending | Domain/cross-backend audit | Open |
| `adv_graph_plus` | Pending | Domain/cross-backend audit | Open |
| `adv_matrix` | Pending | Domain/cross-backend audit | Open |
| `adv_ml` | Pending | Domain/cross-backend audit | Open |
| `adv_net_plus` | Pending | Lexical-only boundary vs socket stage | Open |
| `adv_parse` | Pending | Domain/cross-backend audit | Open |
| `adv_physics` | Pending | Domain/cross-backend audit | Open |
| `adv_pipeline` | Pending | Domain/cross-backend audit | Open |
| `adv_search` | Pending | Domain/cross-backend audit | Open |
| `adv_stats` | Pending | Compare against maintained `statistics` | Open |
| `adv_structures` | Pending | Compare against maintained containers | Open |
| `adv_text2` | Pending | Compare against maintained text layers | Open |
| `adv_timex` | Pending | Compare against maintained `datetime` | Open |
| `adv_validate` | Pending | Lexical-only negative controls | Open |
| `ai_real` | Pending | Model/numerics/persistence/HTTP boundary | Open |
| `blockchain_real` | Pending | Ledger/PoW/persistence boundary | Open |
| `crypto_real` | Pending | Educational-only security boundary | Open |
| `data_analysis` | Pending | Compare against statistics/data toolkit | Open |
| `db_real` | Pending | Reconcile with durable store/SQL stage | Open |
| `fortress_real` | Pending | Caller-applied security boundary | Open |
| `game_real` | Pending | Deterministic ECS/save boundary | Open |
| `guardian_real` | Pending | Scanner bypass/negative controls | Open |
| `hug` | Pending | 103-function convenience-surface audit | Open |
| `ibm_quantum_real` | Pending | Unauthenticated payload-only boundary | Open |
| `legal_pentest_real` | Pending | Authorized-checklist boundary | Open |
| `media_real` | Pending | Plan/simulation vs codec boundary | Open |
| `os_real` | Pending | Linux `/proc` host-dependent matrix | Open |
| `pentest_real` | Pending | Authorized bounded GET boundary | Open |
| `pynuke` | Pending | Non-parity numerical/data boundary | Open |
| `quantum` | Pending | Five-qubit mathematical oracle | Open |
| `spiderx` | Pending | Parser/frontier/robots controls | Open |
| `spiderx_fetch` | Pending | GET-only inherited limits | Open |
| `supreme_real` | Pending | Data-model vs language-semantics boundary | Open |
| `sxbn` | Wire | Stage 1 CLDR 0–99 oracle and four backends | Focused gate green; full CI pending |
| `sxcli` | Wire | Stage 1 real-argv matrix and malformed controls | Focused gate green; full CI pending |
| `sxlog` | Wire | Stage 1 persistent logger + `sxcfg` oracles | Focused gate green; full CI pending |
| `sxretry` | Wire | Stage 1 delay/domain/saturation oracle | Focused gate green; full CI pending |
| `vector_real` | Pending | Embeddings/persistence/GET boundary | Open |
| `web_real` | Pending | In-memory web model vs real sockets | Open |

Count check: 20 `adv_*`, 19 domain/convenience rows from `ai_real` through
`supreme_real`, 4 December `sx*` rows, and 2 rows from `vector_real` onward =
45. The new maintained `sxcfg.sa` is an extraction from `sxlog.sa`, not an
additional baseline standalone row.
