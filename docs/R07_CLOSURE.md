# R07 closure ledger (stdlib depth)

Status: **complete through Stage 7 on the current head of PR #160**, plus the
2026-12-29 follow-up that wired the 41 modules Stage 6 had retained. This is the
execution ledger: each row closes only when its implementation, independent
positive and negative expectations, documented limits, maintained gate wiring
and promised backend/platform runs are covered. Dated prose in
`REMAINING_WORK.md` is historical when it disagrees with the current source and
this ledger. The **current** inventory is 189 `stdlib/*.sa` modules, **189
imported by maintained acceptance sources and 0 standalone** (the last eight
encoding additions are `base85`, `punycode`, `utf16`, `varint`, `base45`,
`quoted_printable`, `utf32` and `uuencode`, and the newest four are the legacy
ciphers and digests `md2`, `md4`, `rc4` and `tea`); see the
follow-up section at the end for the evidence, and read every "41 standalone"
figure below as the Stage 2/6 checkpoint value.

Baseline at merged `main` commit `9ed1c1f8e334e63d7257c88629b44529d3dbd7d1`:
117 stdlib modules (72 maintained, 45 standalone/example-only), 1,028 `.sa`
files / 7,305,545 bytes, and bootstrap pins 300 / 66 / 1.

## Stage gates

| Stage | Scope and objective closure evidence | State |
| --- | --- | --- |
| 1 | Promote `sxlog`, `sxretry`, `sxcli`, `sxbn`; extract the flat `sxcfg` facade so logging does not require configuration dependencies. Repair argv0/indexing, integer domains, persistent logger state, genuine Bengali cardinals and malformed-input behavior. Freeze independent `.want` files, run seed-min, gen2, native_aot and sxc_native, and wire the guarded aggregate. | Complete at `389ca92b`; focused/demo/doc gates and cold guarded CI 598/0 green |
| 2 | Unicode depth: official UAX #9 bidi, UAX #14 line-break, UAX #29 sentence-break and UCA/DUCET collation payloads; generated bounded tables, explicit normalization/casing/tailoring decisions, full conformance on full backends plus compact four-backend companions. | Complete at code checkpoint `3b017b5`; compact, full aggregate and cold guarded CI 594/0 green |
| 3 | Durable store: crash/restart persistence, atomic replacement/recovery, explicit transactions/rollback, bounded SQL parser/executor, negative controls and gen2 + full-native filesystem acceptance. | Complete at PR #160 final proof: Linux helper/durability profile remains bounded; lock/race, five SIGKILL cuts, and simulated post-rename sync-failure semantics pass. |
| 4 | Real sockets: public Sayanox socket API backed by genuine kernel operations (not the fixed `sxnet_io_lib` HTTP fixture), explicit platform/refusal matrix, bounded IPv4 loopback stream/datagram acceptance and hostile-I/O controls. | Complete at PR #160 final proof: real IPv4 loopback gate passes; the Linux x86-64/Python helper boundary is documented and other OSes/architectures remain unvalidated. |
| 5 | Advanced regex and TOML: documented syntax/feature closure, bounded execution, independent cross-implementation oracles, malformed/catastrophic-input controls and four-backend compact coverage. | Complete at PR #160 final proof: focused regex/TOML oracle gate passes on all four configured backends; feature and resource boundaries remain explicit. |
| 6 | Audit every baseline standalone module below: either wire it to the same acceptance standard or explicitly retain it as standalone with a technical reason and honest capability boundary. Reconcile inventory, census, Linguist and pins in contract -> entry order. | Complete at PR #160 final proof: 45/45 dispositions (4 Wire, 41 Retain); inventory, current source/Linguist census and contract-before-entry pins reconciled. **Superseded 2026-12-29:** all 41 retained modules were wired to oracle fixtures through `test-stdlib-standalone` (inventory 170 = 170 maintained + 0 standalone); see the follow-up section. |
| 7 | Final proof: every focused gate, cold complete `./sx ci`, `./sx ci-guard-check`, clean tree and successful hosted PR CI/Docs checks on the exact head. | Complete at the current head of [PR #160](https://github.com/sayan9168/sayanox/pull/160); detailed evidence follows. |

## Stage 7 final proof

The exact-head acceptance recorded above is the current head of
[PR #160](https://github.com/sayan9168/sayanox/pull/160):

* **Focused gates:** `./sx target test-stdlib-r07-stage5`,
  `./sx target test-stdlib-r07-sockets`, `./sx target test-doc-claims` and
  `./sx target test-docsite` pass on the final tree. The socket gate is run
  outside the poisoned-Python guard; the full `./sx ci` invocation skips only
  its duplicate socket lane after that focused pass.
* **Cold full chain and guard:** a fresh detached worktree starts without
  ignored compiler/test products. From that state, `./sx ci-guard`,
  `SAYANOX_SKIP_R07_SOCKETS=1 ./sx ci` and the final `./sx ci-guard-check`
  pass. The CI command itself begins before any build/test target has warmed
  that worktree.
* **Hosted exact-head checks:** the PR's `Sayanox entry and migrated
  acceptance gates`, `Complete original acceptance` (including `./sx ci` and
  its final `./sx ci-guard-check`) and `Docs` checks pass on this same head.
  The Docs workflow reports that `VERCEL_TOKEN` is not configured and skips
  posting a preview URL; this records a green Docs check, not a claim that a
  Vercel preview was published.
* **Clean tree and census:** `git status --short` is empty on the final branch
  worktree; the committed source census is **1,064 `.sa` files / 8,173,394
  bytes**. The Linguist audit reports 559 generated paths, including 153
  compiler-bundle chunks.

These results close the defined R07 acceptance scope. They do **not** establish
independent bootstrap trust or close R04; native-bootstrap checks prove only
their documented acceptance behavior.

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

## Stage 3 implementation and acceptance snapshot

The worktree now has two Stage 3 modules beyond the existing in-memory store:
`stdlib/store_persist.sa` implements bounded two-slot generation snapshots,
read-back validation, checksum/shape refusal, reload across separate process
invocations, functional transactions, sequential stale-snapshot refusal and
rollback. To provide replacement on the current Linux profile, it writes and
reads back a same-directory temporary file, requests `/usr/bin/sync -f` before
replacement, uses `/usr/bin/mv -fT` for the same-filesystem kernel rename, then
requests a second `sync -f` on the parent directory. These fixed commands are
shell-quoted and their GNU/Linux dependency is documented in the module.
`stdlib/store_sql.sa` implements a deliberately small SQL subset over one
`rows` table (SELECT/INSERT/UPDATE/DELETE, one predicate, quoted literals and
bounded inputs). Its positive expected rows were originally regenerated with
Python's `sqlite3` and are frozen in the `.want`; since 2026-12-29 the oracle is
`selfhost/stdlib_store_sql_oracle.sa`, a Sayanox table model of the documented
subset that reproduces that text and reports `sql.want=stale` if it cannot.
Fixed syntax, limit, and backing-format refusal controls are in the same
`.want`. The Stage 3
extension to `./sx target test-stdlib-store` checks the SQL oracle on gen2 and
full `sxc_native`, with syntax/limit negative controls and separate persistence
modes wired into the target. The test also leaves a valid next-generation temp
file, exits, then proves a fresh process ignores it and loads the prior committed
generation. The persistence gate now uses a dedicated
`selfhost/seed_tests/stdlib_store_persist` scratch directory, cleans it before
each run, and removes/checks the shell-injection sentinel so runs cannot inherit
an earlier store or poison the neighboring store/SQL suite.

A shared `sd_atomic_replace_cut` acceptance seam now stops the exact production
replacement path after each completed external-operation boundary: temp write,
read-back, payload `sync -f`, same-directory `mv -fT`, and parent-directory
`sync -f`. For each boundary the fixture sends SIGKILL to the Sayanox writer
immediately after the cut, with no application cleanup; a fresh process then
reloads the slot pair on gen2 and full `sxc_native`. Before rename,
the reader selects valid generation 1 and ignores the valid generation-2 temp;
after rename it selects generation 2, with the temp consumed. The five-cut
fixture is wired into `test-stdlib-store` and passed on both backends. Both
backends also matched every prior persistence and SQL fixture.

The mutation path now holds a nonblocking `/usr/bin/flock` lock on the
persistent `<path>.sxd-lock` sidecar across create or commit validation and slot
replacement. A direct lock-holder/probe fixture proves that a second writer
refuses while the lock is held. A barrier-synchronized pair of transactions,
both derived from generation 2, proves exactly one commits generation 3, the
other refuses, and the old generation-2 slot remains a valid rollback point.
This protects cooperating API writers; the advisory lock does not protect
against direct edits or callers that bypass the high-level mutation API.

**Supported capability decision:** Stage 3's filesystem profile is Linux with
`/bin/sh`, GNU `/usr/bin/mv` supporting `-fT`, GNU `/usr/bin/sync` supporting
`-f`, util-linux `/usr/bin/flock`, Sayanox child-process support, and a writable
parent directory on one filesystem. Temporary slots are siblings so `mv -fT`
uses same-filesystem rename. Missing helpers, unsupported flags, lock contention,
or nonzero helper exits refuse the mutation; there is no weaker fallback. This
profile is accepted for the R07 claim. Other OSes/filesystems are not promised.

**Durability boundary:** pre-rename payload and post-rename parent directory
use `sync -f` (the GNU/Linux `syncfs` request). The guarantee is atomic path
visibility plus process-crash recovery when the kernel/filesystem/device honors
those requests. It is not a claim of power-loss durability against a dishonest
cache, controller failure, physical media loss, or filesystem bugs. The five
SIGKILL cuts are between completed operations; they do not test partial writes
or interruption inside `write_file`, `sync`, or `mv` syscalls.

The post-rename failure contract is now explicitly tested on gen2 and full
`sxc_native`. `sd_tx_commit_cut(..., 6)` uses the production lock/reload/slot
path, stops after rename, and returns refusal as though the final sync command
had failed. The fixture proves the result is indeterminate: the commit returns
empty, reload discovers valid generation 2 and its row, both generation-1/2
slots remain valid, and retrying the old generation-1 transaction refuses.
This is a controlled return-path seam, **not** injection of a real syncfs error;
callers must reload and rebase before retrying after any final-sync failure.
The focused `test-stdlib-store` gate passes these semantics, locks/races, and all
five SIGKILL cuts on both backends. Stage 3 is complete at the final Stage 7
proof head; readers still fail closed on malformed state and select the prior
valid generation when the newest slot is damaged.

## Stage 4 implementation and acceptance snapshot

`stdlib/net.sa` now exposes a general bounded IPv4 TCP/UDP surface while keeping
address parsing and CIDR math pure. `net_tcp_connect`, `net_tcp_listen`,
`net_tcp_accept`, `net_udp_connect`, `net_udp_bind`, `net_socket_send`,
`net_udp_sendto`, `net_socket_recv`, `net_udp_recvfrom`, and
`net_socket_close` use the existing Sayanox child-process/pipe API. The helper
`tools/sxnet_socket_relay.py` creates real AF_INET kernel sockets and uses
length-framed stdin/stdout messages; this is independent of the fixed HTTP
fixture bridge emitted by `tools/sxnet_io_lib.sa`. Caller payloads, including
NUL/newline bytes, are never shell arguments. Receive results use a length-
checked string frame so the interface remains compatible with the numeric-list
profile: status 1=data, 0=TCP EOF, -1=error, -2=malformed frame.

The documented supported profile is Linux x86-64 with gen2/full-native child
processes, Python 3.9+ on `PATH`, the executable helper in the current repository
checkout, IPv4 AF_INET permission, and no external network policy blocking the
operation. `SAYANOX_SOCKET_RELAY` can select another executable helper. Missing
helper/process support fails closed. Only numeric IPv4 is accepted; DNS, IPv6,
TLS, nonblocking I/O, multiple TCP accepts and explicit receive deadlines are
out of scope. TCP connect has a 5-second timeout; accept and receive calls block.
The data cap is 4096 bytes, and `recvfrom` truncates to its requested maximum.
Other OSes/architectures are unvalidated and outside the current claim.

`./sx target test-stdlib-r07-sockets` passed on gen2 and full `sxc_native`.
The independent frozen `.want` checks TCP request/reply, one-peer accept,
pre-accept cancellation, UDP request/reply and peer address, binary/NUL/newline
framing, the exact 4096-byte datagram boundary, over-cap refusal, malformed
address/port refusal, shell-metacharacter rejection and missing-helper failure.
Both backends produced identical output. The target is included in
`test-stdlib-next` by default. GitHub's full-acceptance job reruns this focused
target before arming the job-wide Python guard, then sets
`SAYANOX_SKIP_R07_SOCKETS=1` only for the duplicate invocation inside guarded
`./sx ci`; local `test-stdlib-next` and `./sx ci` still run it by default. Stage 4
is complete at the exact-head/hosted Stage 7 proof; other platforms remain
outside the documented profile.

## Stage 5 evidence snapshot (focused acceptance passed)

`stdlib/regex.sa` and the new `stdlib/toml.sa` now have a focused aggregate,
`./sx target test-stdlib-r07-stage5`, which composes the existing bounded-regex
runner with the TOML runner. The TOML module is deliberately a subset rather
than a claim of full TOML 1.0: bare ASCII keys and single-component bare tables,
comments, single-line basic/literal strings, standard basic-string escapes
(including Unicode scalar escapes), signed 64-bit decimal integers, booleans,
and flat mixed scalar arrays with optional trailing commas. It refuses duplicate
keys/tables, empty named tables, dotted/quoted keys, arrays of tables, nested
arrays, floats, dates/times, radix/separator integers and malformed UTF-8 or
values. Resource ceilings are 65,536 document bytes, 4,096 source-line bytes,
64 key bytes, 1,024 decoded string bytes, 1,023 entries and 64 array elements.
The functional API provides parse/validation, typed lookup, array accessors and
a canonical writer.

`selfhost/stdlib_toml_fixture.toml` was originally parsed independently by
Python's `tomllib`, and the results are frozen in `stdlib_toml.want` and
`stdlib_toml_canonical.toml`. Since 2026-12-29 the checker is
`selfhost/stdlib_toml_oracle.sa`, a Sayanox program that re-derives the same text
from `stdlib/toml.sa`, renders the canonical writer fixture, asserts the
value-level invariants (17 entries, the two exact 64-bit integers, the 22-byte
escape, the 4-byte emoji, the array kinds, an absent-key probe) and reports
`toml.want=stale` / `toml.canonical=stale` instead of rewriting them. The Stage
5/Stage 7 aggregate therefore no longer requires Python 3.11 or `tomllib`. The Sayanox suite compares the writer
byte-for-byte with that Python-generated canonical TOML, checks decoded
escaped/unicode values and parser/writer round-trip, and pins syntax/limit
refusals. `ep_r07_toml()` checks oracle
reproducibility, then compiles and compares seed-min, gen2, native_aot and
sxc_native against both the oracle and each other. The regex half does the same
four-backend comparison against its frozen Python `re` oracle and includes its
catastrophic-input/parser-limit refusals.

The initial focused rerun used the refreshed root entry after
`./sx verify-entry`: **`./sx target test-stdlib-r07-stage5` returned `[OK]` in
24.640 seconds**, exercising the regex and TOML aggregate on all four configured
backends. The expanded TOML suite additionally checks empty
document/string/array, LF/CRLF, mixed arrays, signed 64-bit extremes, exact
1,024-byte string and 64-item array acceptance, over-limit refusals, and
document/line bounds. The exact-head hosted acceptance reran this focused gate;
Stage 5 closes with the final Stage 7 proof.

## Standalone-module disposition audit

The baseline 45 rows are intentionally listed one by one so an inventory edit
cannot silently drop a module. `Retain` is a supported disposition only with a
specific non-goal or duplication reason; `Wire` requires maintained fixtures
and backend execution, not merely an import or demo.

| Module | Disposition | Technical basis / R07 evidence | Status |
| --- | --- | --- | --- |
| `adv_calendar` | Retain | Leap/month/quarter helpers duplicate maintained `datetime`; no separate calendar contract or timezone model. | Standalone; not counted as covered |
| `adv_color` | Retain | Three 8-bit channel formulas only; no gamma, alpha, color-space, or clipping policy to justify a public color API. | Standalone; not counted as covered |
| `adv_compress` | Retain | Single-byte count-pair RLE has no escaping/framing for arbitrary payloads and is not a general compression format. | Educational only; not counted as a codec |
| `adv_crypto_lite` | Retain | Single-key XOR plus simple checksums are intentionally insecure demonstrations; no cryptographic use is claimed. | Demo only; not counted as crypto |
| `adv_encode` | Retain | Lowercase hex and binary-text helpers overlap maintained `hex_text`/`bytes`; they add no independent codec contract. | Standalone; not counted as covered |
| `adv_finance` | Retain | Basic numeric formulas and truncated splitting do not provide exact decimal, currency, tax, or accounting semantics; use `decimal`/`money`. | Standalone; not counted as covered |
| `adv_geometry2` | Retain | Distance/midpoint/rectangle arithmetic overlaps `geometry`; no finite-value or coordinate-system contract. | Standalone; not counted as covered |
| `adv_graph_plus` | Retain | ≤64-node adjacency-matrix degree/BFS convenience overlaps bounded `graph`; not a second graph representation contract. | Standalone; not counted as covered |
| `adv_matrix` | Retain | Row-major list arithmetic trusts caller-supplied dimensions and has no matrix-shape validation or checked indexing. | Standalone; not counted as covered |
| `adv_ml` | Retain | ReLU/leaky-ReLU/dot/sum/mean snippets are not a tensor, training, or optimizer API and overlap `ai.sa`. | Standalone; not counted as covered |
| `adv_net_plus` | Retain | First-byte/dot-count lexical heuristics are not strict IPv4 validation; maintained `net.sa` supplies checked address helpers. | Lexical demo only; no socket claim |
| `adv_parse` | Retain | ASCII byte predicates and integer accumulation are not a general parser; `ap_is_alpha` accepts a broad range, not just letters. | Standalone; not counted as covered |
| `adv_physics` | Retain | Five algebra formulas have no units, physical-domain, precision, or simulation contract. | Educational formulas only |
| `adv_pipeline` | Retain | Fixed scale/threshold/sum/take list operations are not lazy or callback pipelines and overlap maintained list helpers. | Standalone; not counted as covered |
| `adv_search` | Retain | Byte substring search and ASCII-whitespace counting are not linguistic tokenization and overlap `text_search`. | Standalone; not counted as covered |
| `adv_stats` | Retain | Descriptive/statistical helpers duplicate the maintained `statistics` surface; no distinct missing behavior is claimed. | Standalone; not counted as covered |
| `adv_structures` | Retain | List-encoded stack/queue helpers copy the queue on pop (O(n)); maintained `deque`/`heap` carry bounded container contracts. | Convenience only; no complexity promise |
| `adv_text2` | Retain | ASCII slug/word/uppercase snippets overlap maintained text modules and do not operate on Unicode graphemes or define a URL slug spec. | Standalone; not counted as covered |
| `adv_timex` | Retain | Basic calendar/HMS helpers overlap `datetime`; no timezone, locale, or date-parse contract. | Standalone; not counted as covered |
| `adv_validate` | Retain | Email/phone/URL-like predicates are shallow lexical checks, not RFC validation, deliverability, or security decisions. | Lexical demo only |
| `ai_real` | Retain | List-based linear/MLP routines, local model files and optional GET dataset fetch are not a tensor/ML framework or reproducible dataset pipeline. | Example only; host/network boundaries remain |
| `blockchain_real` | Retain | In-process chain/Merkle/PoW helpers, local persistence and GET-shaped peer calls are not consensus or authenticated P2P. | Educational ledger model only |
| `crypto_real` | Retain | Homegrown stream/key/entropy helpers use host state and network calls; no independent security audit or production cryptography assurance. | Security-sensitive demo; not a crypto claim |
| `data_analysis` | Retain | Numeric-list and CSV convenience functions overlap `statistics`/`data_toolkit`; no typed DataFrame, missing-value, or NaN policy. | Standalone; not counted as covered |
| `db_real` | Retain | String-backed tables, ad hoc local files and GET wrappers do not offer a database server or durable/concurrent transaction contract; Stage 3 uses `store_*`. | Legacy model; not a SQL-server claim |
| `fortress_real` | Retain | Caller-invoked string checks, headers, tokens and templates are not a WAF or automatic protection; no security certification. | Caller-applied demo only |
| `game_real` | Retain | Entity/physics/path/save helpers model game data but do not provide a renderer, real-time engine, or multiplayer runtime. | Data model only |
| `guardian_real` | Retain | Source-pattern scans and state flags are heuristic and caller-driven; they neither rewrite code nor automatically secure a site. | Scanner demo only; no shield guarantee |
| `hug` | Retain | 103 mixed-domain convenience definitions duplicate mature modules and lack a single bounded, exhaustively reviewed contract. | Convenience surface; not counted as covered |
| `ibm_quantum_real` | Retain | Config/QASM and request-payload helpers do not perform authenticated IBM job submission or execute on quantum hardware. | Payload/model only |
| `legal_pentest_real` | Retain | Consent/scope/checklist/report helpers support workflow data, not a pentest engine, legal opinion, or compliance certification. | Authorized-workflow model only |
| `media_real` | Retain | Catalog/player/metadata and transform-plan data do not decode, transcode, or stream media codecs. | Plan/state model only |
| `os_real` | Retain | Linux `/proc`/`/etc` readers and filesystem wrappers are host/permission dependent, not a portable OS abstraction. | Host-specific example only |
| `pentest_real` | Retain | GET probes, local host reads and named brute/fuzz helpers are not an audited, bounded authorized-testing engine. | Example only; no exploitation/security claim |
| `pynuke` | Retain | Array/DataFrame, HTTP, filesystem, environment and timing wrappers do not implement NumPy/Pandas/Requests or Python parity. | Broad demo surface only |
| `quantum` | Retain | Five-qubit state-vector and circuit calculations are a bounded simulator, not hardware access or a general quantum SDK. | Mathematical simulation only |
| `spiderx` | Retain | URL/robots/HTML/frontier helpers are offline parsing/state; the separate fetch layer is GET-only and does not provide Scrapy parity. | Parser/frontier model only |
| `spiderx_fetch` | Retain | Thin `http_get` adapter inherits curl/backend URL limits; native AOT refuses `http_get`, and no concurrent crawler is promised. | Opt-in GET adapter only |
| `supreme_real` | Retain | Box/borrow/mutex/channel/goroutine names manipulate encoded data; they do not implement another language's ownership or concurrency runtime. | Data-model demonstration only |
| `sxbn` | Wire | Stage 1 independently reviewed CLDR exact-integer 0–99 oracle and four-backend gate. | Complete; Stage 1 cold CI 598/0 |
| `sxcli` | Wire | Stage 1 real-argv matrix, malformed-spec refusals and four-backend unit/argv coverage. | Complete; Stage 1 cold CI 598/0 |
| `sxlog` | Wire | Stage 1 persistent event/logger state and escaping/cap oracles; flat config is separated into `sxcfg`. | Complete; Stage 1 cold CI 598/0 |
| `sxretry` | Wire | Stage 1 integer domain, saturation, plan and refusal oracle on four backends. | Complete; Stage 1 cold CI 598/0 |
| `vector_real` | Retain | Numeric embedding-like lists, local collection files and GET fetching are not a trained embedding model or hosted vector database. | Local model only; not a DB claim |
| `web_real` | Retain | Router/session/template helpers are in-memory; Stage 4 sockets do not turn this module into an HTTP listener or production framework. | In-memory model only |

Count check: 20 `adv_*`, 19 domain/convenience rows from `ai_real` through
`supreme_real`, 4 December `sx*` rows, and 2 rows from `vector_real` onward =
45 total: **4 Wire, 41 Retain**. The new maintained `sxcfg.sa` is an extraction
from `sxlog.sa`, not an additional baseline standalone row. Retained modules
remain explicitly unaccepted standalone/example-only sources; this decision is
not test coverage and does not promote their behavior into the standard-library
contract.

> **Superseded 2026-12-29.** The 41 Retain rows above are now `Wire`: each has a
> `selfhost/stdlib_<name>_test.sa` oracle fixture plus a frozen `.want`, and
> `./sx target test-stdlib-standalone` requires byte-identical output from
> seed-min, gen2 and native_aot for all 41. The disposition table stays as the
> Stage 6 record; the follow-up section carries the current state, and the
> capability boundaries quoted in the right-hand column are still true of the
> modules (they describe what the code does, not whether it is gated).

### Stage 6 inventory, census and pin-order evidence

The final tracked tree at Stage 6 contained **136** `stdlib/*.sa` modules: **95**
referenced by maintained acceptance sources and **41** standalone/example-only.
(The current tree has **189** modules, all maintained; the 2026-12-29 follow-up
wired the 35 modules added after Stage 6 as well as the 41 retained here, and the
later batches added `base85`, `punycode`, `utf16`, `varint`, `base45`,
`quoted_printable`, `utf32`, `uuencode`, `md2`, `md4`, `rc4` and `tea` with the
same fixture-plus-`.want` gate.)
The baseline disposition table is exactly the 41 current standalone rows plus
the four promoted December modules (`sxbn`, `sxcli`, `sxlog`, `sxretry`), with
no missing, duplicate, or pending names. Four are wired to Stage 1 oracles;
41 are retained with the source-level technical boundaries above. Retention is
not acceptance coverage.

The rechecked tracked source census at the final R07 closure snapshot is
**1,131 `.sa` files / 8,442,439 bytes**. The Linguist attribute audit reports
**563 generated paths**, including 153 compiler-bundle chunks; no tracked C/H
or shell implementation is present.
The only foreign-language support paths are the two test-only Python oracle
scripts and the Linux/Python runtime socket relay listed in
[ONLY_SAYANOX](ONLY_SAYANOX.md). The exact allowlist is reported separately by
`all-sayanox`; an additional foreign-language path is rejected. The TOML oracle
raises the full Stage 5/7 Python floor to 3.11+; the socket relay itself needs
3.9+.

Pin update order was contract first, entry second: updated
`docs/full-language-v1.sha256` for the changed R07 driver/docs inputs, then
`bootstrap/sx.sha256` for those inputs and the reviewed root `sx` rebuild.
`sha256sum -c docs/full-language-v1.sha256`,
`sha256sum -c bootstrap/sx.sha256`, `./sx verify-entry`, and the 243/243 driver
migration check passed. `test-doc-claims` and `test-docsite` both returned
`[OK]`, and `all-sayanox` reported 0 unreviewed foreign sources / 3 reviewed
support files.

**Final-index qualification:** the initial audits used a throwaway
`GIT_INDEX_FILE` to include the pending R07 paths. The final changes were then
reconciled into the real index and committed; `test-doc-claims`, `test-docsite`
and the focused cached-diff whitespace check passed. The final tracked-tree
census was recomputed from `HEAD` after that commit. Stage 7's fresh-worktree
cold CI, guard, clean-tree and exact-head hosted CI/Docs proof is recorded above.

## Follow-up (2026-12-29): the encoding batches

Four new modules widen the standard library instead of only re-gating it, and
they were built under the same rule: an oracle that is independent of the code
under test, honest limits, and one three-lane fixture each.

* `stdlib/utf16.sa` (`u16_*`) — UTF-16 code units, LE/BE byte lists, surrogate
  validation, BOM kind. Oracle: Python's `utf-16-le`/`utf-16-be` codecs
  (`"aé€😀"` = 10 bytes, U+1F600 as the pair 55357/56832).
* `stdlib/base85.sa` (`b85_*`) — RFC 1924 base85 over byte lists. Oracle: an
  independent Python model of the same RFC (4 bytes → 5 characters, the zero and
  all-ones boundary groups, short tails, alphabet rejection, overflow refusal).
* `stdlib/varint.sa` (`vi_*`) — LEB128 unsigned plus zig-zag signed. Oracle: an
  independent Python LEB128 model (300 = `0xAC 0x02`, 3000000 =
  `0xC0 0x8D 0xB7 0x01`, zig-zag of -150 = 299).
* `stdlib/punycode.sa` (`pc_*`) — RFC 3492 Bootstring for one IDNA label.
  Oracle: Python's `punycode` codec (`münchen` → `mnchen-3ya`, `日本語` →
  `wgv71a119e`) and its inverse.

A second batch follows the same rules with four more encodings:

* `stdlib/utf32.sa` (`u32_*`) — UTF-32 code points in both byte orders, scalar
  validation and BOM kind. Oracle: Python's `utf-32-le`/`utf-32-be` codecs.
* `stdlib/base45.sa` (`b45_*`) — RFC 9285 base45. Oracle: the RFC 9285 section 4
  vectors reproduced with an independent Python model.
* `stdlib/quoted_printable.sa` (`qp_*`) — RFC 2045 quoted-printable with the
  76-column soft break. Oracle: Python's `quopri` module.
* `stdlib/uuencode.sa` (`uu_*`) — classic uuencode, the `binascii` flavour.
  Oracle: `binascii.b2a_uu`/`a2b_uu` over the same 45-byte chunks.

A third batch adds the legacy ciphers and digests, each stating its own security
boundary in its header:

* `stdlib/md2.sa` (`md2_*`) — RFC 1319 MD2, with the pi-derived S-box stored as
  a hex string because three of its entries are 0x00. Oracle: all seven RFC 1319
  vectors, reproduced with an independent Python model.
* `stdlib/md4.sa` (`md4_*`) — RFC 1320 MD4 plus the 32-bit AND/OR/XOR/NOT/shift
  primitives that no backend exposes, rebuilt from arithmetic and kept local so
  the module stays loadable next to `tea.sa`. Oracle: the eight RFC 1320 vectors
  including the 1,000-byte case.
* `stdlib/rc4.sa` (`rc4_*`) — RC4 with the KSA and PRGA separated and the empty
  or over-long key refused. Oracle: the RFC 6229 keystream blocks for the key
  01 02 03 04 05 and the three textbook vectors.
* `stdlib/tea.sa` (`tea_*`) — TEA and XTEA single blocks. Oracle: the published
  all-zero vectors (41EA3A0A94BAA940 and DEE9D4D8F7131ED9), keyed vectors from an
  independent Python model, the delta*32 decrypt sum and round-trip identities.

None of these four is blessed for security use: the headers say so, and the pins
prove byte compatibility with published vectors rather than strength. Each one is
gated by `./sx target test-stdlib-standalone`, which now runs 60 fixtures through
the seed-min, gen2 and native_aot lanes. Byte lists, not
strings, carry the byte-level output of UTF-16 and varints, because a Sayanox
string cannot hold byte 0x00; the string wrappers that do exist refuse and return
the empty value instead of truncating.

## Follow-up (2026-12-29): the 41 retained modules are wired

Stage 6 retained 41 modules with written technical boundaries. A later batch
(PR #198) kept every one of those boundaries and still gave the modules
executable acceptance, by pinning behavior instead of claims:

* Each module has `selfhost/stdlib_<name>_test.sa` plus a frozen
  `selfhost/stdlib_<name>.want`. Every pin is an oracle value — textbook
  arithmetic, a rule stated in the module header, an independent Python model of
  an in-tree digest (`adler32`, djb2, poly131), or a documented invariant such as
  XOR involution, MAC tamper refusal or `q_fidelity(|0>,|0>) = 1`. No expected
  value was copied out of a module's own output.
* `./sx target test-stdlib-standalone` (`xq_test_standalone`, registry index 41)
  runs all 41 fixtures through `xr_three`: seed-min → C → `gcc` with
  `-Werror=implicit-function-declaration -Werror=incompatible-pointer-types`,
  gen2 → C → the same compile, and native_aot. All three lanes must reproduce
  the `.want` bytes.
* The fixtures exposed real defects, all fixed in that batch: thirteen truncated
  `adv_*` modules that did not compile; the `x - x % 1` non-floor idiom
  (`hug_isqrt`, the `adv_stats`/`data_analysis` percentiles and histograms,
  quarters, `at_secs_to_hms`, `af_split`, `pk_eye`, multi-qubit gates);
  `acm_rle_enc` looping forever on long runs; `gp_*` crashing on an empty graph;
  `pk_strip` and `pk_json_get_field` stubs; `web_trim` and `web_cookie_parse`;
  `da_fill_mean`; `guard_path_normalize`.
* Offline and host-dependent behavior stays unpinned and stated: the `os_real`
  fixture writes under `/tmp/sx_os_real_*` and never pins `/proc` or `/etc`
  values, and the network-shaped helpers keep their documented GET-only,
  host/toolchain-dependent limits. Wiring a fixture does not upgrade any of the
  boundaries in the Stage 6 table into a security, portability or parity claim.
* `test-doc-claims` now reports **189 tracked / 189 maintained / 0 standalone**;
  the census is 1,309 tracked `.sa` files / 9,829,013 bytes, re-pinned in
  `docs/LINGUIST.md`, `bootstrap/sx.sha256` and `docs/full-language-v1.sha256`.
  `test-stdlib-standalone`, `test-stdlib-platform`, `test-stdlib-growth`,
  `test-stdlib-modules`, `test-doc-claims`, `test-docsite`, `test-ci-shape` and
  `./sx verify-entry` all return `[OK]` at the merged head.
