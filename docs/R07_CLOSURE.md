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
| 1 | Promote `sxlog`, `sxretry`, `sxcli`, `sxbn`; extract the flat `sxcfg` facade so logging does not require configuration dependencies. Repair argv0/indexing, integer domains, persistent logger state, genuine Bengali cardinals and malformed-input behavior. Freeze independent `.want` files, run seed-min, gen2, native_aot and sxc_native, and wire the guarded aggregate. | Complete at `389ca92b`; focused/demo/doc gates and cold guarded CI 598/0 green |
| 2 | Unicode depth: official UAX #9 bidi, UAX #14 line-break, UAX #29 sentence-break and UCA/DUCET collation payloads; generated bounded tables, explicit normalization/casing/tailoring decisions, full conformance on full backends plus compact four-backend companions. | Complete at code checkpoint `3b017b5`; compact, full aggregate and cold guarded CI 594/0 green |
| 3 | Durable store: crash/restart persistence, atomic replacement/recovery, explicit transactions/rollback, bounded SQL parser/executor, negative controls and gen2 + full-native filesystem acceptance. | Pending |
| 4 | Real sockets: public Sayanox socket API backed by genuine kernel operations (not the fixed `sxnet_io_lib` HTTP fixture), explicit platform/refusal matrix, bounded IPv4 loopback stream/datagram acceptance and hostile-I/O controls. | Pending |
| 5 | Advanced regex and TOML: documented syntax/feature closure, bounded execution, independent cross-implementation oracles, malformed/catastrophic-input controls and four-backend compact coverage. | Pending |
| 6 | Audit every baseline standalone module below: either wire it to the same acceptance standard or explicitly retain it as standalone with a technical reason and honest capability boundary. Reconcile inventory, census, Linguist and pins in contract -> entry order. | Pending |
| 7 | Final proof: every focused gate, cold complete `./sx ci`, `./sx ci-guard-check`, clean tree and successful hosted PR CI/Docs checks on the exact head. | Pending |

## Stage 1 evidence snapshot

At the pre-CI checkpoint, the rebuilt checked-in root entry passed
`./sx verify-entry` and `./sx target test-stdlib-r07` (36 s in the focused
`tools/sxbuild` run). All six frozen fixtures matched on all four backends,
including 14 real-argv CLI invocations and the coexistence probe. All four
updated/new demos compiled and ran byte-identically on seed-min, gen2,
native_aot and sxc_native (the CLI demo used real flags, an option, positional
arguments and `--`). `test-doc-claims` passed with 53 active guides, 151
preflighted root commands, 118 = 77 + 41 stdlib modules and 1,036 tracked
`.sa` files / 7,368,955 bytes; `test-docsite` rendered 52 documents
deterministically. The subsequent cold guarded `./sx ci-guard` run on Stage 1
commit `389ca92b5f2455ab6585975453e3295e91a4d6d0` finished with **598 `[OK]`
and 0 `[FAIL]`**, closing Stage 1 without closing stages 2–7.


## Stage 2 evidence snapshot

Four maintained modules now implement the Unicode 17.0.0 default algorithms
without ICU/host-locale calls: `usentence.sa` (48,784 bytes; UAX #29 rev 47),
`uline.sa` (48,961 bytes; UAX #14 rev 55), `ubidi.sa` (58,895 bytes; UAX #9 rev
51) and `uca.sa` (182,480 bytes; UTS #10 rev 53). All require `utf8.sa` first,
accept at most 4,096 input scalars and keep their locale/tailoring/shaping
non-goals explicit. Seventeen first-party payloads are pinned by upstream
commit, Git blob, byte count and SHA256 in
`selfhost/stdlib_r07_unicode_provenance.tsv`.

The frozen oracles record zero conformance failures on:

* **Sentence:** all 512 `SentenceBreakTest` rows / 1,855 scalars (454 UTF-8
  rows; 58 NUL-only scalar rows), all 2,495 generated ranges and a 4,328-point
  class sweep; the compact companion has 20 differential cases.
* **Line:** all 19,338 `LineBreakTest` rows / 60,487 scalars (18,790 UTF-8
  rows; 548 NUL-only scalar rows), independent reconstruction of every
  LB/`@missing`/SA-CM/PI/PF/CN-EP/EAW table, 4,328 class-sweep and 12,436
  table-edge probes; the compact companion has 57 differential cases.
* **Bidi:** all 91,707 `BidiCharacterTest` character and string rows plus
  490,846 `BidiTest` rows / 770,241 invocations; depth covers 47 scalar cases,
  46 strings, 10 paragraphs, 7 wrapped lines, all five generated tables, 4,328
  sweep and 8,657 edge points; compact covers 28 scalars, 27 strings, 5 L4
  checks and 67 malformed inputs.
* **UCA:** complete NON_IGNORABLE (208,070 rows / 208,069 comparisons / 4,346
  canonical ties / 208,035 strings) and SHIFTED (229,860 / 229,859 / 4,396 /
  229,825), with 35 documented UTF-8 skips per file (30 surrogate + 5 NUL rows)
  still exercised through numeric APIs. Depth independently parses all 39,749
  DUCET mappings, 964 contractions and 45,860 CEs, all 40,575 UnicodeData rows
  and 40 First/Last records, then checks 117,600 implicit weights, 13,585 NFD,
  10,575 CCC and 11,172 Hangul cases. Compact covers 440 keys, 88 CEs, 420
  strings and 121 API checks.

Official and depth fixtures pass on `seed-min`, `gen2` and `sxc_native`;
compact fixtures pass on all four including bounded `native_aot`.
`test-stdlib-r07-unicode-compact` completed in **3m42.128s**, including the
five-import coexistence probe. The full `test-stdlib-r07-unicode` aggregate
completed in **132m18.394s** with every compact, official and depth oracle and
backend parity check green. Direct source recomputation confirmed that each UCA
corpus's **35** UTF-8 skips are exactly **30 surrogate rows + 5 NUL rows**, with
no overlap. At code checkpoint `3b017b5`, cold guarded `./sx ci` (which invokes
the full aggregate through `test-stdlib-next`) completed in **101m17.102s** with
**594 `[OK]` / 0 `[FAIL]`** in the CI stream. Separate guard arming and
`./sx ci-guard-check` passed with zero forbidden invocations (596 `[OK]` lines
including those two wrapper steps).

Large generated Unicode lookups exposed repeated C `strlen` scans. The gen2 and
seed C runtimes now use two generation-tagged, size-class string-length cache
slots. Strings are immutable, so no mutation-invalidation hook is needed:
collection advances the GC generation, while explicit managed release clears a
matching cache entry even when no collection occurs. Together those rules
prevent stale lengths and allocator-address ABA reuse.
`runtime_strlen_cache_test` passes on all four backends with different-length
post-collection replacements. The seed metadata C probe covers explicit-release
reuse and forces same-address reuse after collection for both slots at O0/O2,
plus generation checks under ASan including forced fake-stack roots. Removing
either slot's generation check makes that probe fail at both O0 and O2. The
final Stage 2 Sayanox-only bootstrap reached `gen3.c == gen4.c` with native
anchor/source-entry verification in **3m46.284s**.

At the Stage 2 acceptance checkpoint, the regenerated compiler recovery archive
had **152** byte-verified chunks, the Linguist audit counted **556** generated
paths, and the source census was **1,051 `.sa` / 8,024,710 bytes**. The Stage 2
inventory is **122 = 81 maintained + 41 standalone**. Stage 2 does not close
stages 3–7.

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
| `sxbn` | Wire | Stage 1 CLDR 0–99 oracle and four backends | Complete; Stage 1 cold CI 598/0 |
| `sxcli` | Wire | Stage 1 real-argv matrix and malformed controls | Complete; Stage 1 cold CI 598/0 |
| `sxlog` | Wire | Stage 1 persistent logger + `sxcfg` oracles | Complete; Stage 1 cold CI 598/0 |
| `sxretry` | Wire | Stage 1 delay/domain/saturation oracle | Complete; Stage 1 cold CI 598/0 |
| `vector_real` | Pending | Embeddings/persistence/GET boundary | Open |
| `web_real` | Pending | In-memory web model vs real sockets | Open |

Count check: 20 `adv_*`, 19 domain/convenience rows from `ai_real` through
`supreme_real`, 4 December `sx*` rows, and 2 rows from `vector_real` onward =
45. The new maintained `sxcfg.sa` is an extraction from `sxlog.sa`, not an
additional baseline standalone row.
