# Status

**R07 current status — Stages 1–7 complete at the current head of
[PR #160](https://github.com/sayan9168/sayanox/pull/160).**

The final Stage 7 proof and current 1,064-file / 8,173,394-byte `.sa` census
are recorded in [R07_CLOSURE](R07_CLOSURE.md). These acceptance results do not
establish independent bootstrap trust or close R04.

## Stage 2 evidence snapshot (completed at checkpoint `3b017b5`)

Four maintained Unicode 17.0.0 modules now cover default sentence boundaries
(`usentence`, UAX #29 rev 47), line breaking (`uline`, UAX #14 rev 55),
bidirectional text (`ubidi`, UAX #9 rev 51) and untailored DUCET collation
(`uca`, UTS #10 rev 53). All 512 sentence rows, 19,338 line rows, 91,707
`BidiCharacterTest` rows plus 770,241 `BidiTest` invocations, and complete
208,070-row NON_IGNORABLE / 229,860-row SHIFTED UCA corpora pass with zero
conformance failures. Raw-UCD/DUCET table, sweep and normalization/implicit
weight depth fixtures pass on `seed-min`, `gen2` and `sxc_native`; compact
differential companions pass on all four backends. The compact focused gate
passed in **3m42.128s**, the full `test-stdlib-r07-unicode` aggregate passed in
**132m18.394s**, and `ep_r07_stage2()` is unconditionally wired into
`test-stdlib-next`. Seventeen payload identities and digests are pinned in
`selfhost/stdlib_r07_unicode_provenance.tsv`. Generation-tagged C string-length
caching for immutable strings—with collection-generation and explicit-release
invalidation—plus its ABA regressions also passed the Sayanox-only
`gen3.c == gen4.c` bootstrap fixed point in **3m46.284s**. At Stage 2 code
checkpoint `3b017b5`, cold guarded `./sx ci` completed in **101m17.102s** with
**594 `[OK]` / 0 `[FAIL]`** in the CI stream; separate guard arming and
`./sx ci-guard-check` also passed with zero forbidden invocations.
At that Stage 2 checkpoint, the inventory was **122 = 81 maintained + 41
standalone** and the source census was **1,051 `.sa` / 8,024,710 bytes**.
Those figures are historical, not the current prospective-worktree census.
See [STDLIB](STDLIB.md), [STDLIB_NEW_MODULES](STDLIB_NEW_MODULES.md) and the
[R07_CLOSURE](R07_CLOSURE.md) ledger for the current stage state and completed
exact-head/hosted proof.

**R07 Stage 1 — December utility promotion (completed increment).**

Five modules have maintained four-backend frozen acceptance: repaired `sxbn`,
`sxlog`, `sxretry`, `sxcli`, and extracted `sxcfg`. Focused
`./tools/sxbuild target test-stdlib-r07` passed in **36 s**. Fixtures cover 100
pinned CLDR Bengali cardinals, 155 logger expectations, 72 exact-integer retry
expectations, 733-byte bounded config output, 54 CLI unit expectations and 14
real-argv process invocations (2,590 bytes), each byte-identical on `seed-min`,
`gen2`, `native_aot` and `sxc_native`. At that checkpoint the inventory was
**118 = 77 maintained + 41 standalone** and the source census was **1,036 `.sa`
/ 7,368,955 bytes**. Cold guarded CI on `389ca92b` finished with **598 `[OK]` /
0 `[FAIL]`**.

**R01 current-documentation reconciliation and PR #151/#152 integration (pre-R07 Stage 2 snapshot).**

This increment reconciles the active guides with the current native-anchor /
Sayanox-source architecture rather than rewriting history into present tense.
Paired `historical-commands` blocks and narrowly scoped inline exemptions retain
authentic retired commands and dated measurements. The expanded native
`test-doc-claims` now checks README plus all 52 top-level `docs/*.md` guides
(53 active guides total), marker structure and 42 negative stale-claim controls.
It is a regression oracle for named claims and shapes, not a theorem about every
sentence.

* **Driver instructions:** fenced and inline `./sx` commands, plus example-source
  header commands, are collected and checked against the driver's own target
  registry. A trailing unknown sentinel makes `sxbuild` reject the complete argv
  before executing any target; **151 unique documented targets/tools** passed
  that non-executing preflight through the root `./sx` entry. A scratch-output
  `./sx tool sxpkg` build and an unknown-tool exit-2 control additionally verify
  the root tool-wrapper mapping rather than inferring it from target names. This covers `test-sxpkg`,
  `test-sxpkg-transfer-hardening`, `tools/sxpkg` and the other documented lanes.
  It exposed and removed the fictional `test-lsp-module-matrix` instruction, a
  retired scraper Makefile reference, an unsupported `target native --debug`
  flag and five example headers that used the nonexistent `run` subcommand;
  those examples now use `./sx native <in.sa> <out>`.
* **Standard library:** [STDLIB](STDLIB.md) once again has detailed contracts.
  At that checkpoint it separated **77 maintained-referenced** modules from
  **41 standalone/example-only** modules (118 total); those 41 were wired on
  2026-12-29, and the four encoding modules added afterwards (utf16, base85,
  varint, punycode), the second one (utf32, base45, quoted_printable, uuencode)
  and the legacy-cipher batch (md2, md4, rc4, tea) are gated the same way, so the
  current contract is **189 maintained / 0 standalone**, with the digest and
  Ascii85 batch (md5, sha1, sm3, ascii85), the xxtea/base91 pair and then
  `bignum` (arbitrary-precision integers) added on the same terms. A
  literal reference is not a claim that every helper or backend is tested; the
  four repaired December additions plus extracted `sxcfg` in
  [STDLIB_NEW_MODULES](STDLIB_NEW_MODULES.md) now carry four-backend frozen
  fixtures through `test-stdlib-next`. The gate recomputes that classification
  (excluding the auditor itself), validates every maintained/example path, checks eight advertised
  definition counts, 15 Unicode/CSV expectation rows and six group totals, and
  derives the JSON/INI/store/shared-oracle counts and backend labels from live
  files, including assertion-versus-multiline-output distinctions. This caught
  later fixture growth and stale prose: `jd_put_raw` now has 133 assertions /
  135 oracle lines, the shared JSON boundary fixture 103 initial + 78 later
  assertions (181 lines), the URL/datetime/hash oracles 425 lines in total,
  UTF-8/utext 1,445 output expectations, library-pack 1,617 assertions / 1,662
  lines, and `ini.sa` 53 definitions. It also caught prose-only references being
  treated as imports and the old `gen1_min` label where lane 3 now runs
  `sxc_native`. Candidate files are now parsed line-by-line to exclude `//`
  comments and prose strings while retaining genuine generated-fixture source;
  a comment-only `.sa` control makes eight negative inventory controls (with
  four positive controls). The `llm.sa` row additionally requires substantive
  block/model calls, its `ep_next` three-lane fixture wiring and both terminal
  oracle sentinels.
  Unicode word-boundary, identifier, normalization and streaming-CSV oracles
  now live under their own contracts instead of one mixed table. Dated compiler
  rules that no longer hold—missing forward prototypes and odd-quote comment
  failures—were moved back into history and tied to their current gates.
* **Native/R02 boundaries:** [NATIVE](NATIVE.md) no longer describes the full
  x86-64 compiler as a pure-min-plus-Stage-2-only prototype. The chronological
  R02 ledger and [NATIVE32](NATIVE32.md) now distinguish landed struct, string,
  file/process, list-growth and the bounded cross-target scalar-FP/call slice
  from the remaining integer-width contexts outside the new scalar boundary,
  non-i386 double-list/index and broad-expression gaps, aggregates, fixed heaps
  and GC. The 60 KiB concat/read heap and
  1 MiB list heap are stated separately, and already-fixed R20
  multiply/high-multiply decoding is no longer listed as missing.
* **Docsite, REPL and seed-collector boundaries:** [CI](CI.md) and
  [ALL_SAYANOX_PHASE](ALL_SAYANOX_PHASE.md) now distinguish the live three-lane
  docsite oracle and 52-document deterministic render gate from the dated
  48-file Node-renderer comparison. Direct compilation and `sxdiag` probes
  established that `native_aot` builds `sxrepl` and `sxbench` today: REPL parity
  is four lanes (`calc-backend: 4`), while `sxbench` intentionally defaults to
  the shipped full `tools/sxc_native` and offers `--native ./selfhost/native_aot`.
  [GC](GC.md) and [SYNTAX](SYNTAX.md) now describe current seed list-header,
  backing-buffer and transitive-payload tracing plus metadata compaction, while
  retaining the pre-2026-10-28 non-reclamation/no-shrink figures only as dated
  history.
* **LSP boundary:** duplicate dated sections in [LSP](LSP.md) were removed and
  the current capability summary now includes six-slot eviction, multiline
  `signatureHelp` and `prepareRename`. Source inspection also corrected R05:
  six-slot storage is not uniform six-slot request coverage—`references`,
  `workspace/symbol` and some shared lookup helpers still inspect four open
  overlays. R05 remains open; R01 does not claim an LSP implementation fix.
  (Superseded 2026-12-25: uniform six-buffer coverage landed — every helper
  and both dispatch cascades now take/scan all six overlays, pinned by twelve
  framed slot-5/slot-6 facts in `test-lsp`; see
  [the gate log](gate-logs/2026-12-25-r05-uniform-six-buffer.md). R05 stays
  open for workspace-wide diagnostic push, compiler-grade incremental
  re-parse and project-scale IDE behavior. Superseded in part 2026-12-25:
  workspace-wide diagnostic push landed — a `didChangeWatchedFiles` change
  now republishes open dependents after the changed files (buffers whose
  `use`/`module` targets changed; diagnostics read those targets from
  disk), pinned by seven framed facts in `test-lsp`
  including a module deleted mid-session; see
  [the gate log](gate-logs/2026-12-25-r05-watched-diagnostic-push.md). R05
  stays open for compiler-grade incremental re-parse, edit merging and
  project-scale indexing.)
* **Linguist and release truth:** the 2026-12-12 GitHub languages API result was
  `{}`, and the fetched upstream registry has neither `Sayanox:` nor an exact
  `.sa` mapping. Local preparation is not upstream eligibility. The R07 Stage 2
  PR-head checkpoint was **1,051 tracked `.sa` files / 8,024,710 bytes**;
  the current integrated tree after Native32 PR #154 is **1,055 / 8,033,764**
  (the Stage 1 checkpoint was 1,036 / 7,368,955 and the integrated R01
  baseline was 1,028 / 7,305,545; see [LINGUIST](LINGUIST.md)), **558**
  generated-attribute paths and **152** compiler bundle chunks; R11 still requires independent
  adoption, a separately licensed grammar and validated disambiguation/samples.
  Registration remains **243/243**, with **66 entry**, **300 contract** and one
  native-anchor pin. `v1.0.5` remains the latest release; R12 stays open for a
  freshly accepted post-`v1.0.5` publication.

**Pre-rebase R01 verification baseline (before PR #151/#152):**
registered `./sx target test-doc-claims` passed in **40.941 s**; `./sx target
test-docsite` passed in **14.980 s**, rendered all
**51** documents and matched its deterministic rerender. `./sx verify-entry`,
`./tools/sxfull verify` and checksum verification passed for **300 contract**,
**66 entry** and **one native-anchor** records. The `casing`, `graphemes`,
`normalization`, `unicode` and `words` examples compile, run and produce
byte-identical output under the real `gen2` C-output lane, `sxc_native` and
`native_aot`; the updated `./sx native` driver spelling was also executed for
`words.sa`. Live and guarded `sxdiag` runs both verified **four** REPL compiler
lanes and the bench suite.

A fresh complete `./sx ci` under `ci-guard`, using a clean `RUNNER_TEMP`,
finished with `./sx ci-guard-check` green in **6,014 s**. It reached
`TRUE-SELFHOST-MIN-OK`, the `gen3 == gen4` fixed point,
`SXC-NATIVE-SELFCOMPILE-OK`, `SXISAEXEC-PARITY-OK` and
`TRUE-SELFHOST-FULL-V1-OK`, including **76** positive full-contract executions,
**136** checked C refusals, **184** valid builtin-signature builds, **944**
builtin refusals and the runtime/import boundary suites. This is local
acceptance evidence for the R01 source state, not a claim that hosted checks for
a future commit have already run. This 6,014 s run predates the PR #151/#152
integration and is retained only as the R01 baseline, not as acceptance of the
rebased tree. No new cryptographic assurance, hardware execution, trained
weights, independent bootstrap or R02–R20 project closure is claimed.

**Rebased PR #151/#152 integration verification:** `./sx verify-entry` passed
in **5.482 s**. After its cold prerequisite build, the registered
`./sx target test-doc-claims` passed in **26.708 s** with **52** active guides,
**42** negative controls, **150** preflighted commands, **117 = 72 + 45**
stdlib modules, the **1,028 / 7,305,545-byte** `.sa` census and the live
Native32 boundary pins. With `seed-min` and `native` explicitly built,
`./sx target test-docsite` passed in **10.091 s**, rendered **51** documents
and matched its deterministic rerender. `./sx target test-native32`,
`test-native-arm64` and `test-native-riscv64` passed in **89.067 s**,
**88.701 s** and **100.867 s** respectively; `test-sxisaexec` passed in
**105.725 s** and `test-fn-budget` in **52.481 s**. Contract **300**, entry
**66** and native-anchor **one** checksum records verified. A fresh complete
guarded `./sx ci` on this integrated source state and the hosted PR checks are
required before merge; the older baseline above is not substituted for either.

**R02 current state — bounded native32 slices, not full parity (updated 2026-12-08)**

This rolling boundary began with the 2026-11-29 snapshot and incorporates the
later dated slices below. The strict native32 backend
(`tools/native32.sa`, i386/AArch64/RV64IM) has closed substantial bounded R02
slices, not full native parity. It compiles: integer expressions, static string spans, `len`, byte
indexing, nested `concat`, string-value copy, `string_eq`, `chr(<expr>)`, user
functions (numeric and `str` parameters, `-> str` results, 8 functions /
6 parameters / 64 live frames), numeric list literals with element reads and
writes, empty-origin lists that start with a 16-element block and grow past it
(2026-12-05), **`numstr`**
(2026-12-04), **a number as the second `concat` operand** (2026-12-05),
**list aliasing**
(`hold alias = xs`, landed `7b715fb`), numeric structs with field assignment and
whole-struct `show` (`92cddb4`), chunked `read_file`/`write_file`,
**constant-folded doubles** (2026-11-30), and **selected run-time doubles on all
three targets** (i386 from 2026-12-01; AArch64/RV64IM in PR #151). i386 uses x87
and its in-image `%g` routine; AArch64 uses hardware FP plus an embedded
integer-only formatter; RV64IM uses an embedded integer-only binary64 helper.
The cross-target oracles cover stored/reassigned static and frame-local values,
`+ - * /`, the pinned comparison/numeric-condition forms, `%` zero-divisor
behavior, `numstr`, a run-time second `concat` operand, `chr` of a double
expression, a run-time double `exit` status and run-time long literals.
The 14-fixture positive table is `chr_expr_div`, `concat_num_double`,
`fp_call`, `fp_call_prop`, `fp_double_arith`, `fp_double_assign_int`,
`fp_double_call_arith`, `fp_double_chr`, `fp_double_cond`,
`fp_double_condvar`, `fp_double_intvar`, `fp_double_param_arith`,
`fp_runtime_smoke` and `numstr_double`; `fp_stored.sa` and `fp_reassign.sa`
are separate oracle cases. `fp_mod_zero.sa` and `exit_double_runtime.sa` also
pin runtime outcomes. ELF64 images execute under `sxisaexec`.

A stored double has the same 8-byte `(low, high)` slot model on every target:
`hold x = 1.5`, `hold b = a` and supported reassignment preserve both words and
the slot kind (`1` = string pair, `2` = double). This scalar support is not the whole i386 FP surface: AArch64/RV64IM support
the tested double parameter/result call shapes, the composite `fp_expr`/`fp_cmp`
programs and double-valued indices (since 2026-12-19), double-element lists
with growth, aliases and indexed stores (since 2026-12-21) and scalar double
struct fields in initializers, assignments, reads and whole-struct `show`
(since 2026-12-22), and refuse other uncovered forms.

The itemized R02 remainder remains **open** after PR #151/#152 and the
2026-12-08 increments:

| Gap | Current boundary |
| --- | --- |
| Integer width | The 2026-12-08 scalar widening is cross-ISA: no-call run-time `+ - * / %` used directly by `show` or a numeric `when`/`while`, scalar holds/reassignment, and eligible arithmetic-only `make` results preserve the C lanes' double result on i386 (x87), AArch64 (hardware FP) and RV64IM (integer-only helper). A make return is widened only when every call site consumes the whole call in `show` or stores/assigns it directly to a top-level scalar slot. `fp_int_width.sa` and `fp_int_width_store.sa` check the supported contexts against the C oracle. Since 2026-12-22 the guarded rule also accepts top-level call-site forms that consume the result as an FP operand (`show f() + 1`, `hold y = f() * 2`, a top-level assignment, a `when`/`while` condition; `fp_call_width.sa`). Since 2026-12-28 a guarded call-mixed `give` also returns the double ABI (`fp_int_width_call_give.sa`): depth-0 numeric calls whose chain cannot re-enter the body, under the same call-site rule. Run-time arithmetic list elements also widen the whole literal to a double list on every target (`fp_int_width_list.sa`). In-body FP-operand call sites, multi-call lines and logic-chain conditions also widen under the same re-entrancy guard (`fp_int_width_body_calls.sa`), as do nested/grouped sites, widened-call elements in list literals and value-position logic chains (`fp_int_width_nested_calls.sa`). Push-grown lists widen when a pushed value is guarded run-time arithmetic or a widened call, a widened make consumed by `push(...)` or `xs[i] = ...` keeps the double result kind, and a call-mixed `give` inside a plain group publishes double (`fp_int_width_push.sa`). Index consumption (`xs[f(n) % 4]`, condition and string indices), call-mixed gives nested in call arguments or indices, recursive/mutually recursive first-operand sites and `exit(...)` contexts widen the same way (`fp_int_width_index_calls.sa`, `fp_int_width_exit.sa`). Bare-name/literal/comparison list elements and recursive sites behind a pending non-literal operand remain 32-bit (`fp_int_width_scope.sa` pins those boundaries); broader expression contexts are not promoted. A literal prefix before a recursive call also publishes double, a parameter the direct recursive call passes back unchanged widens too, as does a variable bound once to a numeric literal (`fp_int_width_held_literal.sa`), and a struct's list field widens like a named list at any nesting depth (`fp_int_width_struct_list.sa`, `fp_int_width_index_calls.sa`). Reassigning a list variable to a fresh literal re-kinds it by the new literal's elements (`fp_int_width_rebind.sa`), and a make may return a struct value in held form (`-> P`; `struct_return.sa`). Struct values copy by value (`hold q = r`, same-type `q = r`; `struct_copy.sa`, `struct_copy_return.sa`). Literal-only expressions still fold in double precision on all targets. |
| Non-i386 FP calls, lists and indices | AArch64/RV64IM support the pinned scalar runtime-FP slice and selected double parameter/result call shapes, including the tested `fp_call`, `fp_call_prop`, `fp_double_param_arith` and `fp_double_call_arith` forms, plus the composite `fp_expr`/`fp_cmp` programs and double-valued indices (truncated toward zero) since 2026-12-19, and double-element lists with growth, aliases and indexed stores since 2026-12-21; other call/expression combinations remain bounded. i386 retains the broader double-call surface. |
| Aggregates and fixed heaps | List parameters/results and struct-typed function returns remain open (scalar double struct fields, whole-list rebinding and nested/list struct fields landed 2026-12-22; struct call argument/result flows landed 2026-12-23). Growable lists have a separate 1 MiB `brk` heap (131072 32-bit elements in one list); strings and `read_file` share the bounded 60 KiB concat/read heap; neither heap reclaims outgrown/dead spans in native32. |
| Runtime breadth and GC | The bounded file/process surface is landed, but appending, directory APIs, larger inputs, broader language/runtime parity and a native32 collector remain outside the accepted subset. See [REMAINING_WORK](REMAINING_WORK.md) and [NATIVE32](NATIVE32.md); R02 is not closed. |

**2026-12-08 cross-ISA run-time integer-width slice.** No-call scalar arithmetic used directly by `show` or a numeric condition, scalar holds/reassignment, and eligible arithmetic-only `make` returns/stores now preserve the C lanes' double result on i386 (x87), AArch64 (hardware FP) and RV64IM (integer-only helper). The make-return ABI is widened only if every call site consumes the whole call in `show` or a top-level scalar store/assignment and no return path mixes arithmetic with a call. `fp_int_width.sa` and `fp_int_width_store.sa` check the positive cases against the C oracle; `fp_int_width_scope.sa` pins integer-list elements and call-mixed expressions/results to the existing 32-bit path. All three native target gates passed with deterministic images and output oracles; see [the gate log](gate-logs/2026-12-08-r02-runtime-int-width.md). Other call-site shapes, broader expressions, integer-list elements and call-mixed arithmetic remain outside the widening. R02 remains open.

**2026-12-22 call-site integer-width slice.** The guarded make-return rule now
also accepts a top-level arithmetic or comparison expression that consumes the
call as an FP operand -- `show f() + 1`, `hold y = f() * 2`, a top-level
`y = f() + 3`, and a top-level `when` / `while` condition -- so when every
other site of `f` is a whole-call `show` or top-level store, `f` returns the
double ABI and the site lowers through the target runtime-FP evaluator on i386
(x87), AArch64 (hardware FP) and RV64IM (integer-only helper). `fp_call_width.sa`
checks the forms against the C-lane oracle on all three targets and holds the
`twice` block moved out of `fp_expr.sa`, whose composite image then fit the
i386 two-page code budget again (its i386 pin is 9948). Calls nested in
another call's arguments or a group, logic chains, in-body arithmetic call
sites, a second call of the same make on one line, `exit(...)`/`push(...)`
contexts and integer-list elements keep the integer result kind, and a
call-mixed `give` is unchanged; `fp_int_width_scope.sa` still pins those.
See [the gate log](gate-logs/2026-12-22-r02-int-width-call-sites.md). R02
remains open.

**2026-12-28 call-mixed give integer-width slice.** A `give` that mixes
run-time arithmetic with a call now returns the double ABI when every call
sits at bracket depth 0, names a numeric callee (`len`/`string_eq` or a
numeric/double `make`), no comparison/logic/string operand is present, the
callee chain cannot reach back into the giving body (FP operand pairs are
per-site absolute slots, so only a re-entrant chain could overwrite a pending
operand), and every call site still passes the guarded rule.
`fp_int_width_call_give.sa` checks both operand orders against the C oracle
on all three targets (i386 8572); `fp_int_width_scope.sa` now pins only the
integer-list boundary. Nested and recursive mixed gives (including
`len(chr(...))` shapes), mixed gives reading a struct field, integer-list
elements, in-body arithmetic call sites and multi-call lines stay 32-bit.
Existing fixtures widened with the rule (`list_body` pick, `list_index`
choose, and the budget chains `chain2`/`chain3`/`chain8`; pins/goldens
refreshed and the budget data compare exempted for the chains, outputs
unchanged). See
[the gate log](gate-logs/2026-12-28-r02-int-width-call-give.md). R02 remains
open.

**2026-12-28 arithmetic list-element integer-width slice.** One guarded
run-time arithmetic element (`dbl_elem_wide`: an arithmetic operator, no
comparison token, and the scalar rule's no-call/no-logic/no-string guards)
widens the whole named list literal to a double list on i386, AArch64 and
RV64IM, at top level and in a body; a literal argument of that shape widens
its callee parameter the same way. Elements are then evaluated operand-wise
by the target FP evaluator (`dbl_elem_fp_ok`), so `a * b` keeps the C lane's
double value instead of wrapping through a 32-bit word, including beside a
decimal element in either order and through indexed assignment and `push`
into a double list. `fp_int_width_list.sa` checks all of those
against the C oracle (i386 9104; arm64 22868, rv64 25256);
`fp_int_width_scope.sa` shrank to pin the bare-name/literal boundary
(i386 8492). `list_expr`, `list_fixed_alias` and `list_literal_grow_reset`
widened with the rule (pins/goldens refreshed; the last two exempted from
raw cross-ISA data compare like the other runtime-FP fixtures; outputs
unchanged). Bare-name, literal, call and comparison elements, struct-field
lists and push-grown lists stay 32-bit. See
[the gate log](gate-logs/2026-12-28-r02-int-width-list-elements.md). R02
remains open.

**2026-12-28 in-body and multi-call integer-width slice.** The call-site
eligibility rule (`dbl_call_uses_show_or_top_level_store`) now also accepts
FP-operand consumption inside a body -- `show`, `hold`, assignment and
`when`/`while` conditions, the last also inside a logic chain
(`dbl_cond_operand_ok` splits terms at depth-0 `&&`/`||`) -- several calls
of the same make on one line (`dbl_fp_arith_operand_all`: every call at
bracket depth 0), and a guarded `give` handing the call on, provided the
callee chain cannot re-enter the containing body (`fn_reaches`). Whole-call
in-body stores copy the result out first and need no guard, which lets
recursive helpers widen (`list_set`'s `change`, `list_grow_local`'s
`collect`, `list_grow_extra`'s `visit`; pins/goldens refreshed, the first
two exempted from raw cross-ISA data compare, outputs unchanged).
`fp_int_width_body_calls.sa` checks the forms against the C oracle on all
three targets (i386 8892); `fp_int_width_scope.sa` now pins the recursive
and mutually recursive boundaries too. See
[the gate log](gate-logs/2026-12-28-r02-int-width-body-calls.md). R02 remains
open.

**2026-12-28 nested-call and call-element integer-width slice.** The
eligibility rule now also accepts a widened make's result inside a group,
another call's arguments, a list literal's elements (named, in a body, or
as a literal argument), a struct initializer, and a logic chain in value
position (`dbl_fp_arith_operand_inner`: every call outside an index
bracket -- literal brackets are told from index brackets by the previous
significant character; `dbl_value_operand_ok` reuses the per-term chain
rule for values). The `fn_reaches` re-entrancy guard still applies
in-body, and storing sites inside a body whose mixed give is unguarded
(`body_has_bad_mixed_give`) keep the callee integer, because such a body
publishes integer results the emitter cannot convert from. That guard
keeps `list_call`'s `add` integer (its `recur` body has a recursive
mixed give) while `fn`'s nested-call sites and `concat_call_chr`'s
`step` widen (pins/goldens refreshed, outputs unchanged).
`fp_int_width_nested_calls.sa` checks the forms against the C oracle on
all three targets (i386 9040); `fp_int_width_scope.sa` pins index
consumption too. See
[the gate log](gate-logs/2026-12-28-r02-int-width-nested-calls.md). R02
remains open.

**2026-12-28 push-grown list and push/set call-site integer-width slice.**
A push of guarded run-time arithmetic (or of a whole widened call, or
arithmetic over one) into a plain list marks the list double at scan time
(`dbl_push_value_ok`), and the descriptor growth path reserves the pair
element size for it. The eligibility rule accepts a widened make consumed
by `push(xs, ...)` or `xs[i] = ...` -- whole-call stores unguarded,
operand shapes under `fn_reaches`, storing sites under the `home_bad`
guard -- and both store sites evaluate a whole double call through the
pair path (`dbl_call_value`). `dbl_mixed_give_ok` stacks bracket kinds
(group / call arguments / index) instead of demanding depth 0, so
`give (big(n) + 1) * 2` publishes double while recursive grouped gives
and calls nested in arguments or indices stay integer. Ripples:
`list_grow` (8316 -> 8848), `list_literal_grow_order` (8342 -> 8714) and
`list_grow_extra` widened through their push sites -- pins updated,
AArch64/RV64IM goldens regenerated, cross-ISA data compares exempted for
the runtime-FP family, outputs unchanged. `fp_int_width_push.sa` checks
the forms against the C oracle on all three targets (i386 9160). See
[the gate log](gate-logs/2026-12-28-r02-int-width-push.md). R02 remains
open.

**2026-12-28 index-consumption, nested mixed give, recursive
first-operand and exit integer-width slice.** The operand scanner no
longer rejects a call inside an index bracket: every index emission
already FP-evaluates a double index text and truncates it, so index
consumption widens like any other operand site. The mixed-give rule
drops its bracket-kind rejection (calls nested in arguments or
indices publish double through the same conversions), keeping only
the re-entrancy guard, now shared with every eligibility site as
`dbl_reach_first_ok`: a chain reaching the containing body is safe
when its reaching call is the single first operand -- nothing is
pending while it runs -- so first-operand recursive and mutually
recursive gives widen, while a reaching call behind a pending operand
stays integer. `exit(...)` arguments consume the call through the
existing FP-truncation exit path. Ripples: `list_index` (8596 -> 8652;
`idxfn` widens through its index site -- pin and AArch64/RV64IM
goldens refreshed, output unchanged); `fp_int_width_scope` shrank to
the non-first recursive pins (i386 8500). `fp_int_width_index_calls.sa`
checks the forms against the C oracle on all three targets (i386
9035), and `fp_int_width_exit.sa` pins an exit-only make through its
status oracle (25). See
[the gate log](gate-logs/2026-12-28-r02-int-width-index-calls.md). R02
remains open.

**2026-12-28 literal-prefix recursive and struct-field list
integer-width slice.** The re-entrancy guard also accepts a reaching
call whose only preceding operands are number literals (`give 2 *
rec(n - 1)`): a re-entrant evaluation rewrites those pending slots
with identical bits. A struct's direct list field widens like a named
list when an element carries a double trigger (`dbl_scan_structlist`
marks `name.field`; the initializer stores pair elements at top level
and in a frame, and `text_has_dbl_name` reads the dotted field), so
decimal struct lists compile. Ripples: `struct_list_field` (8268 ->
8572; its in-body arithmetic field widens -- pin and AArch64/RV64IM
goldens refreshed, output unchanged); `fp_int_width_scope` pins the
name-prefix recursive forms and a nested struct's list field (i386
8516); `fp_int_width_index_calls` grew the literal-prefix pin (i386
9079). `fp_int_width_struct_list.sa` checks the field forms against
the C oracle on all three targets (i386 8712; the seed_min frontend
refuses arithmetic over a struct-field read, so elements are shown
one by one). See
[the gate log](gate-logs/2026-12-28-r02-int-width-struct-lists.md). R02
remains open.

**2026-12-31 nested struct-field list and invariant-parameter
integer-width slice.** The struct-list scan recurses into nested
struct literals under the full dotted prefix, so a list field at any
depth widens like a direct field (`dbl_scan_struct_expr`;
`text_has_dbl_name` accumulates the whole dotted path). The
re-entrancy guard also accepts a bare parameter operand before a
direct recursive call that passes the parameter back unchanged at its
position (`give k * rec(k, n - 1)` computes 2^40 at depth 40); a
changed argument or a mutually recursive prefix stays integer
(`fp_int_width_scope.sa` pins both; i386 8500). Nested forms joined
`fp_int_width_struct_list` (i386 8988; the nested-field pin left the
scope fixture as it now widens) and the invariant-parameter pin
joined `fp_int_width_index_calls` (i386 9119). See
[the gate log](gate-logs/2026-12-31-r02-int-width-nested-params.md). R02
remains open.

**2026-12-31 held-literal recursive-prefix integer-width slice.** A
variable bound once by a top-level `hold k = <number literal>` and
never assigned (`dbl_held_literal`) prefixes a reaching recursive or
mutually recursive call exactly like a literal operand and publishes
double (`fp_int_width_held_literal.sa`, i386 8632); a computed or
reassigned hold stays integer (`fp_int_width_scope.sa` pins both with
computed holds). Cross-scope list/field reads were probed and stay
refused in the C lane too, so they are a shared boundary, not a
native32 gap. See
[the gate log](gate-logs/2026-12-31-r02-int-width-held-literal.md). R02
remains open.

**2027-01-01 whole-list rebinding and struct-typed returns.** Reassigning
a list variable to a fresh literal now re-kinds the variable by the new
literal's elements, matching the C lanes' whole-program inference: an
integer list rebound to decimal or wide-arithmetic elements becomes a
double list (pushes after the rebind take the double path), an integer
rebind stays integer, and an empty rebind followed by a double push
widens at the push (`fp_int_width_rebind.sa`, i386 9556). A make may
declare `-> P` for a struct type `P` (at most 6 fields) and give a
variable built by a P literal: the giving side publishes the field
words into one shared return area and the caller copies them into its
own binding at once, so the result is an ordinary struct variable
(numeric fields one word, string/double fields their pairs;
`struct_return.sa`, i386 8826). The scan packs the field-kind mask from
the body's first struct give and every give re-verifies it against the
actual bindings, so give sites disagreeing on a field kind refuse
instead of miscompiling; a direct literal give, a wrong-typed give, a
nested-struct or list field at the give, and `mk(...).field` reads all
refuse (the held form and its refusals match the C lanes). Struct copy
assignment (`hold q = r`) was still refused by native32 at that point --
a pre-existing boundary the C lane does not share -- so a
struct-returning body gave the literal-built variable directly; the
copy slice below lifts it. See
[the gate log](gate-logs/2027-01-01-r02-rebinding-struct-returns.md). R02
remains open.

**2027-01-01 struct copy and assignment.** `hold q = r` copies a struct
value field by field into the destination's own storage -- numeric
fields one word, string/double fields their pairs, nested struct fields
recursively, a list field aliasing the source's element block exactly as
the C lanes share it -- and extracting a nested field (`hold h =
b.inner`) copies the same way (`struct_copy.sa`, i386 8603). `q = r`
between two variables of the same struct type copies into the existing
slots (a different type refuses in both lanes); an assignment whose type
has a list field refuses by name in native32, because the append-only
name tables cannot reseat the destination's block (the C lanes alias --
a documented refusal divergence). A copied value can be given from a
struct-returning make (`struct_copy_return.sa`, i386 8404). The refusal
matrix stays 156: `struct_nested_whole_value` became a legal program and
`struct_assign_list_field` took its place. See
[the gate log](gate-logs/2027-01-01-r02-struct-copy.md). R02 remains open.

**2027-01-01 recursive pending-operand soundness.** A recursive double
give behind a pending operand (`give 1.5` at the base, `give n *
rec(n - 1)` above it) printed garbage bits instead of refusing: the
scan kept the make on the integer shape, but the bare decimal give still
published half a double pair through the integer emitter. Emission now
refuses both shapes by name -- a bare double give in a make whose gives
keep the integer shape, and any floating-point expression with an
operand pending across a call that re-enters its make (the scan's
`dbl_reach_first_ok` predicate, applied in `emit_fp_arith` too). Sound
recursive forms keep working: call-first (`give rec(n - 1) * n`), an
invariant parameter passed back unchanged (`give m * rec(n - 1, m)`),
and literal prefixes (`fp_recursive_first.sa`, i386 8576). The refusal
matrix grows 156 -> 157 (`fp_recursive_pending_give`). See
[the gate log](gate-logs/2027-01-01-r02-recursive-pending-guard.md). R02
remains open.

**2027-01-01 wide struct returns.** A struct-returning make now
supports up to 12 fields (was 6): the field-kind mask packing widens
from a 4096 stride to 2^24, leaving 24 bits for the per-field kinds,
and 13 fields refuse by name (a documented divergence; the C lanes
accept more). Seven numeric fields and twelve mixed-kind fields check
against the C oracle, including a wide result consumed inside a body
(`struct_return_wide.sa`, i386 8865); existing struct fixtures keep
their pinned sizes byte-for-byte. The refusal matrix grows
157 -> 158 (`struct_return_too_many_fields`). See
[the gate log](gate-logs/2027-01-01-r02-struct-return-wide.md). R02
remains open.

**2027-01-01 struct assignment through dotted paths.** Assignment now
covers the rest of the C-lane surface: deep scalar field writes at any
depth (`b.inner.n = v`), whole nested-field assignment from a variable
or a struct-returning call (`b.inner = a`, `b.inner = mk(...)`, and
`a = mk(...)` at the top level), and element writes through a list
field (`r.xs[i] = v`), which retired the `struct_slot_assign` and
`struct_nested_chained_assign` refusals
(`struct_assign_flow.sa`, i386 8458; `struct_assign_list_elem.sa`,
i386 8508). A nested field assigned from a literal still refuses, as
does reassigning a whole list field. Whole-value assignment now
verifies per-field kind agreement before copying: a kind-mismatched
assignment previously published half a pair silently, and now refuses
by name (`struct_assign_kind_mismatch.sa` takes the retired fixture's
place, so the matrix stays 158). See
[the gate log](gate-logs/2027-01-01-r02-struct-assign-flow.md). R02
remains open.

**2027-01-01 nested struct values from variables.** A nested field
may now be built from an existing struct variable (`B { a, 2 }`,
named fields, any depth, string/double/list sources) through the same
copy registration a `hold` copy uses (`struct_nested_var.sa`, i386
8571; in-body frame builds in `struct_nested_var_body.sa`, i386
8248). The struct-return kind scan follows copy holds and call holds
(`hold q = mk(v); give q`, `hold r = q; give r`) to the source literal
or the callee mask, and mask writes feed the scan fixpoint, so a
caller scanned before its callee still converges
(`struct_return_hold.sa`, i386 8722). Giving a struct with a nested
field keeps its refusal, as does building a nested field from a call
(`struct_nested_call_init.sa` replaces the retired
`struct_nested_var_init.sa`, so the refusal matrix stays 158).
Existing struct fixture images are byte-identical. See
[the gate log](gate-logs/2027-01-01-r02-struct-nested-var.md). R02
remains open.

**2027-01-01 struct literal assignment.** A struct literal may now be
assigned whole (`a = P { ... }`, named fields included) and into a
nested field at any depth (`b.inner = A { ... }`,
`d.outer.mid = A { ... }`), at the top level and inside a make body.
The literal is built aside under a temp name and copied into the
destination's existing slots, so a field value that reads the
destination (`a = P { a.y, a.x }`) sees the old words, exactly as the
C lanes' copy does; list fields inside a literal reseat onto the
temp's fresh block. A list field itself reassigned (`a.xs = [7, 8]`,
or a variable, `a.xs = ys`) reseats the field's bindings onto the new
block -- a copy made earlier keeps reading the old block, matching
the C lanes. Field kinds must still agree (a kind change in a literal
refuses through the type table; an element-kind change on a
list-field rebind refuses by name), and an empty list literal keeps
its refusal. New fixtures `struct_literal_assign_flow` (i386 8288;
arm64/riscv64 16480) and `struct_literal_assign_list` (i386 8300;
arm64/riscv64 16492); `struct_list_field_assign.sa` and
`struct_nested_field_assign.sa` became legal programs and are
replaced by `list_field_rebind_double.sa` and
`struct_literal_assign_kind.sa`, while the `struct_mutation_refuse`
pin swaps `nested_literal_target.sa` for
`nested_literal_mismatch.sa` at count 6 -- the refusal matrix stays
158. Existing struct fixture images are byte-identical. See
[the gate log](gate-logs/2027-01-01-r02-struct-literal-assign.md).
R02 remains open.

**2027-01-01 empty struct list fields.** A list field may now be
empty (`P { [] }`, `a.xs = []`): the field keeps one placeholder
word plus a dynamic length word of 0 under its `#name` key, and
the `len()`/read/copy detection also accepts a `#` entry as list
evidence for a count-0 field, so `len(a.xs)`, reads, copies and
later rebinds behave as the C lanes do
(`struct_empty_list_field.sa`, i386 8556). Reading past the end of
an empty list stays a documented divergence (the C lane prints
its runtime index error; native32 exits silently -- the same on
named lists). `struct_list_field_empty.sa` became a legal program
and is replaced by `struct_string_list_field.sa` (string elements
refuse in both lanes), so the refusal matrix stays 158. Existing
struct fixture images are byte-identical. See
[the gate log](gate-logs/2027-01-01-r02-struct-empty-list-field.md).
R02 remains open.

**2027-01-01 list-field rebind from a call.** A list field may now
be rebound from a `-> list` call (`a.xs = getlist()`), at the top
level and in a frame: the field reseats onto a fresh three-word
descriptor holding the callee's published (capacity, length, base)
triple, exactly as a named list call-hold binds
(`struct_list_field_call.sa`, i386 8540). The element kind must
match the field's scan mark -- a double call onto an integer field
refuses by name (`list_field_call_kind.sa`; refusal matrix
158 -> 159). Existing struct fixture images are byte-identical.
See
[the gate log](gate-logs/2027-01-01-r02-struct-list-field-call.md).
R02 remains open.

**2027-01-01 numeric kind-changing struct assignment.** A numeric
field whose kind changes on a whole-value assignment (integer
destination receiving a double, or back) now reseats onto a fresh
pair/word slot with its kind entry, in the variable, call and
literal forms, at any depth and in a frame
(`struct_assign_kind_change.sa`, i386 8905) -- the refusal that
guarded the earlier half-pair wrong answer is lifted by moving the
binding instead of copying across kinds. A string-kind change
still refuses in both lanes; the two mismatch fixtures now pin
that form, so the refusal matrix stays 159. Existing struct
fixture images are byte-identical. See
[the gate log](gate-logs/2027-01-01-r02-struct-kind-change.md).
R02 remains open.

**2027-01-01 struct returns past twelve fields.** The
struct-return field cap lifts from 12 to 16: the kind mask packs
into 32 bits now (stride 2^32 at both pack sites and all five
decode sites), and the header refusal names the 16-field limit.
Probed first: the C lanes accept 13, 16 and 17 fields alike.
New fixture `struct_return_wide16` (i386 8977; arm64 22868,
rv64 25256) covers 16 mixed-kind fields and a re-wrapped result;
existing struct-return images are byte-identical (the packing is
compile-time only). Seventeen fields refuse by name -- a
documented divergence past the packing limit -- pinned by the
updated `refuse/struct_return_too_many_fields`, so the refusal
matrix stays 159. See
[the gate log](gate-logs/2027-01-01-r02-struct-return-16.md).
R02 remains open.

**2027-01-01 list-field reseat element-kind sync.** A list-field
rebind (from a `-> list` call or a variable) whose element kind
differs from the field's scan mark now syncs the mark to the new
value instead of refusing (`struct_list_field_reseat_kind.sa`,
i386 8612): an arithmetic-element double call onto an integer
field -- the common shape behind the earlier refusal -- a double
variable onto an integer field, and the reverse all reseat and
read back as the C lanes do. (The literal rebind form synced on
the same shape in the next slice.) A `-> list`
call returning string elements refuses in both lanes and replaces
the retired `list_field_call_kind.sa`, so the refusal matrix stays
159. Existing struct fixture images are byte-identical. See
[the gate log](gate-logs/2027-01-01-r02-struct-list-reseat-kind.md).
R02 remains open.

**2027-01-01 list-field literal rebind element kind.** A list
field rebound from a list literal now takes the literal's element
kind (`struct_list_field_literal_kind.sa`, i386 8868): a decimal,
bigint, double-variable, guarded-arithmetic, double-call or
double-field element onto an integer field syncs the field to a
double list instead of refusing, at any depth and in a frame.
The same probing found and fixed a wrong answer in the previous
slice: syncing a field back up to double after a sync down kept
the integer mark (append-only), so the round trip read garbage;
the mark now writes in place in both directions. A decimal point
is now recognized between two digits only, so a dotted integer
element (`[q.n + 1]`) is an integer element in named lists,
constructors and rebinds alike. A string variable as a list
element refuses in both lanes and replaces the retired
`list_field_rebind_double.sa`, so the refusal matrix stays 159.
See
[the gate log](gate-logs/2027-01-01-r02-struct-list-literal-kind.md).
R02 remains open.

**2026-12-22 nested/list struct fields.** A struct field may hold a nested
struct value or a list literal: `B { A { 2 } }` / `inner: A { n: 3 }` with
chained reads `b.inner.n`, and `P { 1, [4, 5, 6] }` / `xs: [9, 10]` with
`p.xs[i]` and `len(p.xs)`, at top level and in a body. `struct_nested` and
`struct_list_field` answer the frozen `.want` on all six execution paths with
reviewed AArch64/RV64IM goldens (i386 pins 8555/8268). The refusal matrix is
141 -> 149: `struct_nested_value` became a legal program and nine refusals
were added (whole-struct `show` of a nested/list field -- pinned on the C
lanes with the same wording -- field assignment, chained assignment, a whole
nested value, a struct variable as a field value, an empty list field and
`push` through a field). Whole struct values, whole-struct assignment and
struct-typed function returns remain open. See
[the gate log](gate-logs/2026-12-22-r02-struct-nested-list-fields.md).

`struct_call` (i386 8284) proves field and list-element reads as call
arguments and call results assigned into numeric fields (call, expression
and name right-hand sides) on all six execution paths, with reviewed
AArch64/RV64IM goldens. The refusal matrix is 149 -> 152: a whole struct
as a call argument and a field read on a function result are refused by
every compiler (no compiler gives a function result a struct type), and
an element write through a list field is accepted by gen2 and seed-min
but refused by native_aot and native32 (documented divergence). See
[the gate log](gate-logs/2026-12-23-r02-struct-calls.md).

`list_give` (i386 8608) and `list_give_call` (i386 8540) prove the `-> list`
call surface -- every `give` shape (literal, pushed local, `list` parameter,
nested call, early `when` give), binding with `hold a = f(...)`, `len(a)` and
`len(f(...))`, a push-grown result and double-element lists through the same
paths -- on i386, AArch64 and RV64IM with byte-identical data images, plus the
gen2 C lane and native AOT. The refusal matrix is 152 -> 154: `show f(...)`
for a `-> list` call (`refuse/listcall_show.sa`) and giving a program-level
list out of a body (`refuse/list_give_program.sa`) are refused with their own
diagnostics. Four i386-only defects were found and fixed while landing the
slice (slot number used as a block pointer, a dropped length word in the
bind, `len(f())` not pushing its result, and a frame base published without
the heap copy). See
[the gate log](gate-logs/2026-12-24-r02-list-call-give.md). R02 remains
open.

A second item, a double as a **list element**, closed on i386 on 2026-12-03
(below), and a third, a decimal literal of any length, with it: a literal past
15 significant digits or 22 decimal places is now converted to the correctly
rounded double the C lanes' `strtod` returns instead of being refused. At that 2026-12-03 step AArch64 and RV64IM refused run-time doubles; PR #151
later landed the scalar slice above, while double lists remain non-i386
refusals.

A fourth item, the **spelling of an integer printed at run time**, closed on
2026-12-03: all three targets now print a 32-bit integer the way the C lanes
print a number, `%g` of its double value -- the plain digits below 1000000
(`999999`) and six significant digits with an `e+XX` exponent from 1000000 up
(`1000000` → `1e+06`, `1234567` → `1.23457e+06`, `9999995` → `1e+07`,
`-2147483648` → `-2.14748e+09`), rounded to nearest with ties to even. Fixture
`int_g_print.sa` (8656-byte i386 image with x87 workspace; 8308 bytes on the
AArch64/RV64IM integer-only-expression paths; the oracle is the C lane). Its output remains byte-identical on
all three. The direct-display/condition widening leaves integer-typed stored values and
list elements unchanged, as well as arithmetic mixed with calls. The later
make-return slice retypes only eligible no-call arithmetic returns whose call
sites all show the whole result directly; other result shapes remain open.

A fifth item, an **integer literal of 2^31 or more**, closed on 2026-12-04:
such a literal is a double value everywhere, because the C lanes keep every
number as a double. `hold m = 3000000000` then `show m` prints `3e+09` on
i386, and every constant over such literals -- an arithmetic expression, a
comparison, a `when`/`while` condition, a `&&`/`||` chain -- folds on all three
targets. `big_literal_runtime.sa` remains i386-only because it combines a
stored big literal with double list and call forms, although scalar stored
doubles themselves now run on all three targets. The same work closed nine silent wrong answers on i386: a double can
no longer be stored in a numeric struct field, assigned to a string field,
passed to a `str` parameter, given by a `-> str` make, used as a `concat`
operand, or cross the two 8-byte kinds in a `hold`.

**2026-12-08: `run_command` and `spawn` — landed.** The two remaining
process-surface builtins now lower on i386/AArch64/RV64IM with the C lanes'
semantics: `run_command(cmd)` hands the command line to `/bin/sh -c` and
publishes the exit status as a number (`show run_command("exit 3")` prints
`3`; `-1` when the shell cannot start), with stdout/stderr inherited;
`spawn(path)` starts a program with no arguments over two pipes, returns a
handle in 1-8, and `child_send`/`child_recv`/`child_line`/`child_close`
answer `0`/`""`/`""`/`-1` for a dead or never-spawned handle instead of
crashing. The ELF64 lanes execute the children under `sxisaexec`'s single
shared ring and single child slot; a second live spawn fails the same way the
8-slot table refuses a ninth. Fixtures `file_io.sa` (write_file/read_file
over a variable path, on all three targets) and the four-lane `spm`/`sp3`
spawn probes answer the same bytes on the x86-64 lane, i386, AArch64 and
RV64IM. See [the gate log](gate-logs/2026-12-08-r02-run-command-spawn.md).

**2026-12-08: `read_file` of any length below the heap — landed.** The builtin
used to perform one bounded 4096-byte read, so a longer file lost its tail. It
now reads the descriptor to EOF in 4096-byte chunks into the concat bump heap,
so the result is an ordinary heap span that outlives the call (and a second
read's bytes survive too), the walk that stops at the first NUL leaves the
newline it always did, and a file larger than the 60 KiB heap exits 1 with no
output exactly like an oversized `concat`. Fixture `read_big.sa` over a
5001-byte data file answers the same seven values on the x86-64 lane, i386,
AArch64 and RV64IM. See
[the gate log](gate-logs/2026-12-08-r02-read-file-length.md).

**2026-12-08: `arg_count`/`arg` and `getenv` — landed.** The three
process-surface builtins now lower on i386/AArch64/RV64IM: `arg_count()`
answers the entry `argc`, `arg(i)` answers `argv[i]` as a string value (a
negative index or one past the end publishes the shared empty cell, the `""`
the C lanes answer for an absent argument), and `getenv(name)` takes any
string value and publishes the bytes after `=` or the empty cell when the name
is absent. The entry stack pointer is captured into a hidden data word before
anything is pushed and every target reads the array back from that word --
never from the live stack pointer. That closed a real RV64IM fault: the second
`arg(...)` inside `string_eq(arg(0), arg(0))` computed its base from a `sp`
still holding the first argument's pending value-stack pushes, walked into
those words and dereferenced address 0 (`unmapped memory access at vaddr 0`);
the same measurement loop counted from the index instead of zero, so a
non-zero index would have published index + length. On the ELF64 lanes
`sxisaexec` builds the kernel-style `[argc][argv...][NULL][envp...][NULL]`
stack for the guest before entry; i386 reads the real kernel stack. An image
that names none of the three allocates no capture word, no empty cell and no
heap, so every other image stays byte-identical. Fixtures `process_arg.sa`
and `process_nest.sa` answer the same bytes on the x86-64 lane, i386,
AArch64 and RV64IM. See
[the gate log](gate-logs/2026-12-08-r02-process-control.md).

**2026-12-04: `numstr` — landed.** `numstr(<number>)` answers the `%g`
spelling of a number as a STRING value on i386/AArch64/RV64IM, exactly as the
two full C lanes do: `show numstr(42)` → `42`, `show numstr(1000000)` →
`1e+06`, `show concat("x", numstr(99))` → `x99`, `hold s = numstr(n)`,
`s = numstr(n)`, `len(numstr(123456))` → `6`, `string_eq(numstr(5), "5")` →
`1`, a `-> str` body that gives one, a `str` parameter that receives one, and
a string struct field in its initializer or in an assignment. The result is an
ordinary (pointer, length) pair, so it also serves as the path of `read_file` /
`write_file` and under a string index. An integer argument is formatted by a
text routine the image carries (311 bytes on i386, 136 words on AArch64, 608
bytes on RV64IM): the print routine's algorithm with a different tail, placed
with the other late routines and reached only by patched calls, so no entry
point moves and no other image changes. A double argument (`numstr(1.5)`,
`numstr(7 / 2)`, `numstr(q)`, `numstr(3000000000)`, `numstr(f())` where `f`
returns a double) is formatted by the i386 dtoa routine, and the line that
routine leaves in the shared work area is copied into the site's own buffer at
once, so a later `show <double>` cannot overwrite the string; AArch64 and
RV64IM refuse it by name. Fixtures `numstr.sa` (9289 bytes on all three
targets, 49 output lines) and `numstr_dbl.sa` (9679 bytes on i386, 17 output
lines); the oracle for both is the gen2 C lane, because the seed profile has no
`numstr`. Seven programs that use the result where a number is required, or
hand it a string, are refused by name, so the refusal matrix is 114 → 121 and
`refuse_no_x87/` is 6 → 7. 819-pair sweep against the previous tool: 43
differences -- the ten new fixtures (28 pairs) and two diagnostic texts that
now name `numstr` (15 pairs). See
[the gate log](gate-logs/2026-12-04-r02-numstr.md).

**2026-12-04: an integer literal of 2^31 or more is a double value — landed.**
`hold m = 3000000000` is legal on i386/AArch64/RV64IM and `show m` prints
`3e+09`, as in the C lanes; before, the program was refused with *an integer
literal of 2^31 or more*. The literal is classified by comparing its digits
with 2147483647 as text, so any length is classified without overflowing the
32-bit accumulator, and the value is materialised from the literal's own text
and never passes through a 32-bit integer: `show 3000000000 * 2` → `6e+09`,
`show 0 - 3000000000` → `-3e+09`, `show 3000000000 % 7` → `4`, `show
2147483648` → the same `2.14748e+09` as `show 2147483647`. Every constant over
such literals folds on all three targets, so AArch64 and RV64IM answer them
without an x87 unit: a comparison (`show 3000000000 > 2147483647` → `1`), a
`when`/`while` condition and a `&&`/`||` chain with `&&` binding tighter and
every operand folding. A run-time value -- a variable, a parameter, a list
element, a reassignment, a `chr` argument, a condition with a name in it -- is
evaluated on the x87 stack on i386 and refused by name on the other two, like
every other run-time double. Fixtures `big_literal.sa` (8366 bytes on all three
targets, 30 output lines, every one a constant) and `big_literal_runtime.sa`
(8960 bytes on i386, 16 output lines), oracles from the C lane; 789-pair sweep
against the previous tool: 19 differences, all eleven new fixtures. See
[the gate log](gate-logs/2026-12-04-r02-big-literals.md).

**2026-12-04: a double is never a string or a struct field — landed.** A double
and a string are both 8-byte pairs and the name table records both kinds in
one place, so the tests that asked "is this a string value?" accepted either.
Nine programs were compiled on i386 and printed a wrong answer or exited 1 on a
pointer into the frame: a numeric struct field initialized from a decimal
literal (`1.5` printed as `1.07322e+09`), from a double variable or by
assignment; a string struct field assigned a double variable; a double
variable passed to a `str` parameter, given by a `-> str` make or used as a
`concat` operand; and a variable re-declared across the two kinds in either
direction (`hold q = 1.5` then `hold q = "x"` printed `2.18846e-314`). Each is
refused by name now, on all three targets, with one negative-control fixture
per site: the refusal matrix is 105 → 114. A struct field is one 32-bit word
(or a (pointer, length) pair), so a double in one stays a refusal rather than a
truncated store, and a double is not converted to text for a `concat` operand
-- the same number-to-text gap an integer operand has.

**2026-12-05: `exit(<double>)` truncates toward zero — landed.** A double
status is accepted and cut the way the C lanes cut it (`sx_exit` is
`exit((int)(long)v)`): `exit(1.5)` is status 1, `exit(0 - 2.9)` is 254 and
`exit(3000000000 + 0.5)` is 0. A literal-only status is folded by the compiler
on every target; a status computed at run time from a variable, a call or a
list element is evaluated on the x87 stack and truncated with `fistp qword`, so
i386 answers it and AArch64/RV64IM refuse it by name. A constant comparison or
chain answers 0 or 1 and folds like any other constant. Before this, a
fractional literal in `exit` was read as the high word of its IEEE pattern and
the status was that word's low byte: `exit(1.5)` exited 0 and `exit(2.9)` exited
51 where the C lanes exit 1 and 2. Fixtures `exit_double.sa` (1),
`exit_double_neg.sa` (254), `exit_double_big.sa` (0) and `exit_double_cmp.sa`
(1) run on all three targets, and `exit_double_runtime.sa` (status 4) runs on
i386 and is refused on the other two (`refuse_no_x87/` 7 → 8); the oracles are
`native_aot`. See
[the gate log](gate-logs/2026-12-05-r02-exit-double.md).

**2026-12-05: a number as the second `concat` operand — landed.** The C lanes'
`sx_cat` macro converts only its second argument (`_Generic((b), char*:
__sx_cat_text, const char*: __sx_cat_text, default: sx_numstr)(b)`), so
`concat("x", n)` prints `x5` there and a number in the first position is a C
compile error; native32 refused both. It now accepts the second, in every
position a `concat` is accepted: `show concat("x", n)`, `hold s = concat("x",
n)`, `s = concat("y", n)`, either `string_eq` argument, `len(concat("x", n))`,
a `-> str` `give` (`make label(v: num) -> str { give concat("v=", v) }`), a
string struct field in its initializer and in an assignment, and nested
(`concat("a", concat("b", n))`). The operand may be any integer expression: a
variable, a call, a list element, `len(...)`, a comparison. A literal-only
operand is folded to the `%g` text at compile time, so every target answers it
without an x87 unit (`concat("x", 1.5)` → `x1.5`, `concat("x", 7 / 2)` →
`x3.5`, `concat("x", 0.1 + 0.2)` → `x0.3`, `concat("x", 3000000000)` →
`x3e+09`, `concat("x", 2147483647)` → `x2.14748e+09`, `concat("x", 1234567)` →
`x1.23457e+06`); a run-time integer goes through the same text routine
`numstr(n)` uses, and a double computed at run time needs the x87 unit, so i386
answers `concat("x", n + 1.5)` → `x4.5` and AArch64/RV64IM refuse it by name.
The first position stays refused, exactly as the C lanes refuse it, so
`refuse/` stays 121 and `refuse_no_x87/` is 8 → 9. Fixtures `concat_num.sa`
(8649 bytes), `concat_num_const.sa` (8545) and `concat_num_field.sa` (8778) on
all three targets with cross-ISA data equality, and
`refuse_no_x87/concat_num_double.sa` on i386; the oracle is the gen2 C lane.
846-pair sweep against the previous tool: 12 differences, all four new fixtures
and nothing else. See
[the gate log](gate-logs/2026-12-05-r02-concat-number.md).

**2026-12-05: a double in an integer position — pinned.** The positions that
turn a double into an integer already followed the C lanes on i386, but no
fixture asserted it: an index (a list read, a list assignment and a string
byte), the argument of `chr`, a condition, a stored double in a condition, and
a numeric variable assigned a double. Five fixtures now pin them, with the gen2
C lane as the oracle, in `refuse_no_x87/` because AArch64 and RV64IM refuse
each by name. The index and the `chr` code are truncated toward zero and a
negative index is normalised from the end afterwards: `xs[1.5]` reads element
1, `xs[0 - 1.5]` the last one, `s[1.5]` is `b`, `chr(65.5)` is `A` and
`chr(0.5)` is empty. A condition is true when its value is not zero, so `0.5`
and `0 - 0.5` are true and both `0.0` and `0 - 0.0` are false. A numeric
variable assigned a double keeps an 8-byte slot from that point in its scope,
so it prints `1.5` and its arithmetic runs on the x87 stack. The compiler did
not change in this step. Fixtures `fp_double_index.sa` (8524 bytes on i386),
`fp_double_chr.sa` (8472), `fp_double_cond.sa` (8468),
`fp_double_condvar.sa` (8452) and `fp_double_intvar.sa` (8580);
`refuse_no_x87/` is 8 → 14 with the `concat` operand of the entry above. See
[the gate log](gate-logs/2026-12-05-r02-double-contexts.md).

**2026-12-05: `+` joins two strings — landed.** `a + b` now joins two strings
on i386/AArch64/RV64IM, as it does in the C lanes, in every position a `concat`
is accepted: `show a + "!"` → `ab!`, `hold s = "x" + "y"`, `s = s + t`, a
`-> str` `give`, a `str` argument, a `str` parameter of `read_file` /
`write_file`, either `string_eq` argument, `len(a + b)`, a `concat` operand
(`concat(a, b + "!")` → `abcd!`) and a string struct field in its initializer
and in an assignment. An operand is a string literal, a string variable, a
string struct field, a whole `chr(...)`, `concat(...)` or `numstr(...)` call, a
call of a declared `-> str` make, or a parenthesised string expression; a chain
is left-associative (`a + b + a` → `abcdab`). The chain is rewritten into the
`concat` calls it means before the position is lowered, so no runtime path is
new. A string and a number stay a refusal on every target (`s + 5`, `5 + s`,
`s + n`, `s + "x" + n`, `s + (1 + 2)`, `s + 1.5`), and so does an indexed string
(`s + s[0]`, which gen2 accepts and `native_aot` refuses) and any other operator
between two strings (`s - t`). A chain used as a number is refused by name
too: an index (`xs[s + t]`), an indexed result (`(s + t)[0]`) or an operand of
`==` (`s + t == "abcd"`). The refusal matrix is 121 → 127 --
`refuse/strvalue.sa` and `refuse/concat_expression.sa` became supported programs
and eight `str_plus_*` refusals took their place -- and the `len` matrix is
16 → 15. Seven fixtures run on all three targets with cross-ISA data equality:
`str_plus.sa` (8350 bytes), `str_plus_operands.sa` (8567), `str_plus_ctx.sa`
(8416), `str_plus_field.sa` (8305), `str_plus_hold.sa` (8254),
`str_plus_len.sa` (8254) and `str_plus_paren.sa` (8400); the oracle is the gen2
C lane, except `str_plus_paren.want`, which comes from `native_aot` because
gen2's parser refuses a string inside parentheses. 897-pair sweep against the
previous tool: 21 differences, the seven new fixtures on three targets and
nothing else. `==` between two strings is still refused by name (gen2 and
`native_aot` answer 0 or 1); `string_eq(a, b)` is the supported form. See
[the gate log](gate-logs/2026-12-05-r02-string-plus.md).

**2026-12-05: an empty-origin list grows past sixteen elements — landed.** The
17th `push` into `hold xs = []` used to exit 1; it is now an ordinary push. An
empty-origin list carries a descriptor — capacity, pointer, length — beside its
sixteen elements, and a push that finds the list full calls one shared routine
per image which moves the list to a block of twice the size on the concat heap,
copies the old block and updates the descriptor. Every read and write goes
through the pointer word, so elements written before the move are still there,
an alias (`hold alias = xs`) sees the move because it shares the descriptor,
and a list of doubles grows the same way on i386. The heap is a bump allocator
with no free, so the old block is abandoned: the list heap is the single 1 MiB
`brk` grant the image asks for, so one list of 32-bit elements holds 131072 of
them, and the push that would need a larger block exits 1 with no
output, like the concat heap and the index bounds. That bound is the backend's
and not the host's -- i386's `brk` would grant more, so the allocator compares
the block's end against the break it was given instead of raising it again, and
the out-of-memory answer is the same on all three targets; a block that ends exactly on
the heap's last byte fits, as a `concat` whose cursor lands there does. A
growable list in a frame
costs 19 words instead of 17 (the capacity and pointer words), which
`docs/BUDGET.md`, the independent budget model and `list_grow_fixed.sa` now
state. Fixtures `list_grow.sa` (8316 bytes on all three targets, past sixteen
through both names), `list_grow_exact.sa` (22732 bytes on all three, the exact
fit), `fp_list_grow.sa` (9072 bytes on i386; the empty-origin
forms moved out of `fp_list.sa`, now 8992) and `list_grow_heap.sa` (the 131073rd
push exits 1 with no output on all three targets);
`list_grow_capacity.sa` is gone. 966-pair sweep against the previous tool: 25
differences, every one a fixture with an empty-origin list that is pushed, and
no refusal changed. See
[the gate log](gate-logs/2026-12-05-r02-list-growth.md).

**2026-12-03: `concat` as general string operand — landed.** `concat(a,b)` now lowers as a general `str` value, not only as `show`/`len`/`string_eq` operand: it is accepted as a `hold`/`=` value, as a `-> str` argument and `give` value, as the text operand of `write_file`, and nested inside `len(...)` and `string_eq(..., ...)` compositions, on i386/AArch64/RV64IM. New fixture `concat_general.sa` (10 lines, `leftright!` etc.) is a six-way parity row with deterministic 8617-byte i386 image and reviewed AArch64/RV64IM goldens; `file_io.sa` already covers `write_file(..., concat(s,"!"))`. `read_file`/`write_file` variable paths remain refused (literal-only) — that is the next file-API slice, not this one.

**2026-12-03: `http_get` as bounded runtime API — landed.** `http_get(URL)` lowers to the target's own socket ABI (i386 via `socketcall 102`, AArch64/RV64IM via direct syscalls) and publishes a `(pointer, length)` pair like `read_file`: `URL` must be a string literal `http://a.b.c.d:port/path` where `a.b.c.d` is a dotted IPv4 literal, `port` is decimal and `path` starts with `/`; the request `GET path HTTP/1.0\r\nHost: a.b.c.d\r\n\r\n` and a 16-byte `sockaddr_in` are pooled at compile time. At run time the image does `socket(AF_INET,SOCK_STREAM,0)`, `connect`, `send`, one `recv` into an 8192-byte buffer shared with the file builtins (a program that never names `http_get`/`read_file`/`write_file` emits neither the buffer nor the routine), `close`, then scans the buffer for `\r\n\r\n` and returns the body after it — headers are stripped, an empty string is returned on any syscall failure or on a missing header terminator. New fixture `http_get.sa` is a deterministic 16582-byte i386 image with reviewed AArch64/RV64IM goldens; on i386 it hits a loopback `127.0.0.1:18080/hello.txt` → `hello world` (11 bytes, `len` 11) and `127.0.0.1:18081` → empty (`len` 0), matching the file-API failure contract. **Failure spacing on i386 (2026-12-04):** `show s` writes
the span plus one trailing `\n` byte at `buffer + len`, and the shared syscall-failure target of the
body walk did not write that byte, so a failed `http_get` printed a one-byte NUL string on i386 where
the C lanes print an empty line; the failure target now stores the newline (re-reading the pointer
from the result pair it just wrote), mirroring `read_file`'s failure path, and the i386 image's output
is byte-identical to the C lane on the same no-listener host. Process control remains the only open
runtime API gap.

Four R02 items were open before this; now two remain.

**2026-12-03: reassigning a double — landed.** `hold a = 1.5` then `a = 0.125` and `a = b` where both hold doubles now works on i386 (AArch64/RV64IM still refuse any stored double, as before). The assignment path is now kind-aware: a double slot (`kind 2`) accepts a decimal literal or another double, a string slot (`kind 1`) accepts the string forms, and a numeric slot accepts only numeric expressions; any cross-kind `a variable cannot change between numeric and string values` is still refused. New fixture `fp_reassign.sa` (11 lines: literal reassignment, alias copy, frame-local reassignment, re-show after call) is deterministic 8464-byte i386 on all three encoders with the same 11-line oracle (`1.5`, `0.125`, etc.) — on i386 it runs and prints those bytes, on AArch64/RV64IM it is refused by name (`storing a double is not supported on this target yet; only i386 has a floating-point unit`). The old `refuse/fp_double_rebind.sa` became a legal program and was deleted, so the refusal matrix is 106 -> 105.

Three R02 items were open before this; now two remain.

**2026-12-03: a double as a parameter or a return value — landed.** A `num`
parameter is an 8-byte double when at least one call site passes a double-valued
argument for it, and a `-> num` result is one when at least one `give` produces
one; an integer argument or an integer `give` at every other site is converted
with x87 `fild`, so one function has one calling shape. The kinds come from a
whole-program scan that runs before anything is emitted, which is why
`outer(inner(1.5))` makes `outer`'s `n` a double parameter, why the order of the
sites does not matter, and why a `str` parameter is never re-kinded. A double
parameter is pushed as a pair (high word first) and copied into a compact local
pair by the same prologue a `str` parameter uses; a double-returning body
publishes its `(low, high)` pair in the shared return slot the caller copies out
immediately, so `f(g(x))` and recursion are sound with one slot. Six forms are
refused by name instead of being truncated to one word: a double parameter in
arithmetic, a double result as an integer operand, a string argument for a double
parameter, a `-> str` make giving a double, a double result assigned to an
integer variable, and a double result passed to a `str` parameter (matrix
105 -> 111). AArch64 and RV64IM refuse a double parameter or result by name,
naming the function or the parameter. New fixtures `fp_call.sa` (8610-byte i386)
and `fp_call_prop.sa` (8440-byte i386) are deterministic and their oracles come
from the C lane, which has no pair model at all; all three ISA gates pass.

**2026-12-03: a double as a number, a list of doubles, `&&` / `||` — landed.**
On i386 a double can now be computed with and compared: `+ - * / %`, the six
comparisons, parentheses and a prefix minus over any mix of double literals,
stored doubles, double parameters and results, double list elements and 32-bit
integers (converted with x87 `fild`). The result is the same 8-byte `(low, high)`
pair a stored double uses, so it can be shown, held, assigned, passed, returned,
compared or used as an index, and a variable assigned a double anywhere in its
scope is a double from its declaration (`hold n = 3`, `n = f`, `show n + 1` →
`2.5`). `%` follows the C lanes' `sx_mod` (truncating division, the remainder
takes the sign of the dividend, both operands truncated to 64-bit integers for a
double `%`), and a zero divisor — integer or double — exits 1 with no output on
all three targets. A **list of doubles** gives every element 8 bytes and doubles
the index before the checked-index code runs: literal elements, a computed
element with a double parameter, `push` into a growable list, an indexed store,
an alias of a growable list and a double index (truncated toward zero, then
bounds-checked). `&&` and `||` work in a condition **and as a value** on all
three targets, left to right and short-circuiting, with 0 or 1 as the answer;
on i386 a term may be a floating-point comparison or a double value (true when
not zero). New fixtures `fp_expr.sa` (9886-byte i386), `fp_cmp.sa` (9220),
`fp_list.sa` (9270), `fp_mod_zero.sa` (8418), `logic.sa` (8353, all three
targets), `logic_value.sa` (8244, all three) and `mod_zero.sa` (8248, all
three). Every oracle comes from the C lane except `logic_value.want`, which
comes from `native_aot` because the seed profile has no value-position chain.
The AArch64/RV64IM images of the three all-target fixtures are executed under
`sxisaexec`, so the short-circuit and the zero-divisor exit are checked there
too. The refusal matrix went 111 → 104 on every target plus 6 in the new
`refuse_no_x87/`, which only AArch64 and RV64IM run; six AArch64/RV64IM goldens
(`expr`, `flow`, `fp_show`) were regenerated for the `%` zero-divisor check and
re-verified under the emulator. See
[the gate log](gate-logs/2026-12-03-r02-doubles-complete.md).

**2026-12-03: user calls as `concat` operands everywhere, and string struct fields take any string value — landed.**
A user call may now be an operand of a `concat` in every position a `concat` is
accepted — `show`, `hold`, `=`, `give`, a `str` argument, `len(...)` and either
`string_eq` argument — and a `-> num` call inside `chr(...)` is accepted the
same way; a `-> str` call inside `len(concat(...))` or `string_eq(concat(...),
…)` used to be a named refusal. The reason it was refused ("could overwrite the
absolute scratch pairs of an enclosing concat") was already untrue: `emit_str_call`
copies the callee's shared result pair into a fresh absolute scratch before
anything else can run, so a call on either side, or on both, cannot overwrite
the other operand. A string struct field now takes any string value in its
initializer (a literal, a variable, another field, a `concat(...)`, a `chr(...)`
or a `-> str` call) and `p.text = <string value>` stores both words of the same
forms; a number is refused for a string field because the C lanes reject it as
a type error. A field selector is an operand of `concat` like a variable.
Fixtures `concat_call.sa` (8613-byte i386), `concat_call_chr.sa` (8464) and
`struct_string_assign.sa` (8484), all with a C-lane oracle, executed on i386
and under `sxisaexec`. `len_refuse/concat_call.sa` and two
`struct_string_refuse/` programs (`computed_string`, `string_write`) became
legal and were deleted, so those two matrices are 16 and 7; the main refusal
matrix stays 105 and the diagnostic of `string_write_number` became the precise
one. No pre-existing image moved (747-pair sweep against the previous tool: 12
differences, all of them the three new fixtures and that one diagnostic). See
[the gate log](gate-logs/2026-12-03-r02-concat-calls-string-fields.md).

**2026-12-03: `exit(n)` and a variable path for the file builtins — landed.**
`exit(n)` terminates the image with the status of any integer expression,
including a call's result: what was written before it is out, nothing after it
runs, and a floating-point status was refused by name until 2026-12-05, when it
became a truncated one (see the `exit(<double>)` entry above). It is the
process-control
builtin every lane has; `arg_count`/`arg`, `getenv`, `run_command` and `spawn`
are not part of the subset. `read_file` / `write_file` now take any string value
as their path, not only a literal: a literal keeps its pooled NUL, and any other
value (a variable, a `concat(...)`, a `chr(...)`, a `-> str` call) is copied at
run time into a 1024-byte scratch in the image and NUL-terminated there, with a
path of 1024 bytes or more treated as one the kernel cannot open. A numeric path
is refused. New fixtures `exit_code.sa` (status 3), `exit_code_var.sa` (status 5)
and `file_io_var.sa` (13704-byte i386), all three executed on i386 and under
`sxisaexec`; the exit oracles come from `native_aot` (the seed profile has no
`exit`) and the variable-path oracle from the C lane. `refuse/io_dynamic_path.sa`
became a legal program and was deleted, and `refuse/io_num_path.sa` /
`refuse/io_num_path_var.sa` took its place, so the refusal matrix is 104 → 105.
No pre-existing image moved. See
[the gate log](gate-logs/2026-12-03-r02-exit-varpath-io.md).

The count of open R02 items moves from three to two: the list-element row
closed on i386.

Also still refused: nested/list **struct fields** (a string field is no longer
part of this list — it takes any string value since 2026-12-03, see above — but
nested and list fields are still refused by name), a struct as a call result,
passing or returning a list, aliasing a fixed (literal) list, `len(<double>)`
and `string_eq(<double>, ...)` (the C lanes reject both as well). **R04 (precise
GC) stays open.**

**2026-11-25: checked resource-budget contract (`@budget`)**

`@budget(frames: 8, locals: 24, lists: 16)` on the line before a `make` declares
a compile-time upper bound. `tools/native32.sa` checks it against the two facts it
already owns -- `fn_frame_words[]` for locals and the `call_patch` graph for
frames -- so the accounting agrees with the emitter instead of replacing it, and
never guesses: any cost it cannot establish is a line-numbered refusal.

Measured accounting, bisected before the checker was written: a `str` costs 2
words, a `num` 0, a list literal one word per element, and an **empty-origin
growing list 16 for `lists` but 19 for `locals`** (the latent capacity, its
name slot and the two descriptor words the growth path needs; 17 until
2026-12-05, when an empty-origin list gained its capacity and pointer words).
That last distinction was wrong in the first draft of
`docs/BUDGET.md` and in the independent model -- the compiler was refused by its
own spec, the spec was corrected, and both now agree on every fixture.

**Frames.** `native32` already had a 64-deep call guard; §2 turns it into a
stated rule: any recursion cycle makes reachable depth the cap, so a recursive
function declaring `frames` below 64 is refused, and an acyclic chain is costed
exactly (a leaf reaches 1). A callee's own requirement is charged to the caller
through the call site, and the diagnostic names the callee and both numbers.

**Erasure.** The annotation is removed before any parser sees it, at four
separate choke points: `selfhost/modules/compiler_text.sa` for the C lanes,
`tools/sxinfer_lib.sa` for `native_aot` and `sxc_native`, and `tools/sxdefs.sa`
(plus `tools/native32.sa`). All four substitute a comment rather than deleting the
line, so line numbers in diagnostics and line tables are unchanged. `plain` and
`plain_twin` are byte-identical on every lane, the six-way gate covers AArch64 and
RV64IM, and the four pre-existing i386 pins (`fn` 8265, `recursion` 8259,
`list_expr` 8252, `strfn` 8608) are unchanged.

**Evidence.** New gate `./sx target test-fn-budget`: 12 accepted fixtures on three
ISAs with frozen `.want`, a determinism rebuild and cross-ISA data equality each;
22 refusal fixtures with 22 named diagnostic rows; the model gate bisects the
compiler's own verdict to recover the proven cost and requires
`selfhost/budget_model.sa` to agree on locals and lists for every fixture. Cross-lane
parity runs the same `.want` on seed-min, gen2, `native_aot`, `sxc_native` and the
IR VM; `test-sxisaexec` adds six-way rows for i386/arm64/riscv64. Six negative
controls each flip a named row, and `tools/native32.sa` was restored byte-exact
(`ad75a1c0…`). See [the gate log](gate-logs/2026-11-25-fn-budget.md).

**Honest limits.** This is a static upper bound over the constructs the current
subset can cost. It is not memory safety, not termination, not WCET, and not a
heap/RSS bound for the conservative collector: allocation beyond the fixed caps
and C-lane allocator overhead are outside it. Recursion cycles are refused rather
than analysed. **R04 (precise GC) and R02 (full native parity) stay open**, and
`@budget` is checked only by `native32` -- on the other lanes it is erased and an
unsatisfied annotation is not reported.

**2026-11-24 local R20 increment: `SMULH`/`UMULH` decode and the RV64 64-bit M extension**

The AArch64 3-source multiply group decoded `SMULH` as `SMADDL`: block 5 tested
bit 23 where the discriminator is bit 22, so `SMULH x10, x7, x8` multiplied the
two 32-bit halves and answered bits 63:0 of the product where the architecture
asks for bits 127:64. `UMULH` was refused outright. Both now decode through
`a64_mulh` on bit 22 with `Ra == 11111` and `sf == 1`; `op31 = 011 / 100 / 111`
are refused explicitly by clauses that keep `op31 = 101` (`UMADDL`) working.
R20 item 4 was originally written as "refuse the shape" -- the probe showed these
are real instructions with a silently wrong answer, so the increment decodes them,
and **no refusal-matrix count moves**.

The same fixture covers RV64, which had no 64-bit M-extension at all: `rv_m64`
and `rv_div64` implement `MUL`/`MULH`/`MULHSU`/`MULHU` and
`DIV`/`DIVU`/`REM`/`REMU`, with an RV64 twin image covering `MULH`, `MULHU`,
`MUL`, `DIVU`. The AArch64 image pins 7 rows across all four sign combinations
(a wrong sign rule cannot pass adjacent rows); the unallocated control pins 5
refused shapes, each image ending in a real `exit(0)` so acceptance is
observable. Seven deliberate breaks were applied and each was caught by a named
row. Three of the seven did not fire on their first attempt -- one because the
fixture had no negative `Rm`, one because "accepted then fell off the end" and
"refused" both exited non-zero, and one because the RV image exited 0
unconditionally -- and the fixture was corrected each time rather than the control
being recorded as passing. Those two RV defects (`rv_m64` transposing the high
half, `signd` inverted so `DIVU`/`REMU` read as signed) were found by making the
probe falsifiable and never shipped. See
[the gate log](gate-logs/2026-11-24-aarch64-multiply-high.md).

Closed on R20 by the 2026-12-25 increment: the RV64 probe now names
`MULHSU`/`DIV`/`REM`/`REMU` directly (signed/unsigned-discriminating operand
pairs, plus the architectured `INT64_MIN / -1` case) and pins the 32-bit
`MULW`/`DIVW`/`REMW`/`DIVUW`/`REMUW` words on OP-32, and the AArch64 FP image
gains per-case `FADD`/`FSUB`/`FMUL`/`FDIV` rows that compare raw result bits
one operation at a time. Mutating one expected pattern in either image makes
`./tools/sxisaexec` exit 1 with exactly one counted mismatch. See
[the gate log](gate-logs/2026-12-25-r20-rv64-fp-direct-rows.md).

**2026-11-24 main CI repair: native32 global budget and full-contract pins**

`tools/native32.sa` had 66 module-level `hold` declarations after the file-I/O
increment, above native_aot's 64-variable phase-1 limit. That made
`test-native-sxdefs` fail before it could write `expand.sa`, which in turn
failed `test-driver` in the clean no-Makefile integration and both CI jobs on
`main`. Seven state holders are now scoped to where they are used: the four
`string_eq` placement words and the final unused `rc` live only in `run()`,
`fn_depth_cap` is local to `emit_fn_prologue`, and the two call-patch lists are
one flat `[site, fn, ...]` list. The module now has 59 top-level holders and
emits byte-identical i386/AArch64/RV64 images. `test-native-sxdefs`, the three
ISA gates, `test-sxisaexec` and fresh `test-driver` (including the no-Makefile
nested chain) pass; the failing pre-fix gate is the regression control.

The second CI failure was `true-selfhost-full`: `docs/full-language-v1.sha256`
still pinned six pre-increment files (`REMAINING_WORK.md`, `native32.sa`,
`sxenc_lib.sa`, `sxisa_gates_lib.sa`, `sxisaexec.sa`, `sxisaexec_test.sa`), so
`sxfull verify` failed. The six rows and the manifest's own row in
`bootstrap/sx.sha256` are refreshed to the current accepted sources; both
manifests and `sxfull verify` now pass. This is a pin refresh, not a change to
the published-language v1 clause inventory. The long full-acceptance chain was
still running without a failure when this note was written; guarded remote CI
remains the final proof.

**2026-11-23 local R02 increment: `read_file`/`write_file` on the three native32
targets, AArch64 ISA coverage in `sxisaexec`, and the 64-bit divide that coverage
exposed**

`tools/native32.sa` lowers the two file builtins into the target's own Linux
syscall ABI -- `openat`, one `read` or `write`, `close` -- behind one lazily
reserved 4129-byte data block and one shared routine per builtin placed after the
`make` bodies, so arguments and results never touch the value stack, a program that
does not name a builtin emits neither the block nor the routine, and the data
segment stays arch-neutral (R14). `write_file` answers
`(count == len) && (close == 0)`; `read_file` does one bounded 4096-byte read and
returns the span up to the first NUL, which is the span rule every other string
value in the dialect already follows, and a failed open answers the empty string.
Two shapes are refused instead of approximated: a variable path (the NUL has to be
pooled with the literal) and a numeric text. `selfhost/native32_tests/file_io.sa`
runs on all six execution paths with an independent `.want`, reviewed AArch64 and
RV64IM goldens and a pinned 12735-byte i386 image, and both refusals are in
`refuse/`. Getting there needed the emulator: on `main`, `tools/sxisaexec.sa`
refused most of the AArch64 forms the file-I/O lowering emits and computed wrong
answers where it did decode. Each area was settled by running one instruction and
comparing the emulator against QEMU user-mode ARM64 (Unicorn) and a hand-written
expectation, with emulator-vs-QEMU as the arbiter -- three of those expectations
were the wrong column. Added now: `SBFM`/`UBFM`/`BFM`/`EXTR` (with `EXTR`'s 6-bit
amount at 15:10 and `Rn` as the high half of the pair), the full
`CSEL`/`CSINC`/`CSINV`/`CSNEG` group at both widths and their
`CINC`/`CNEG`/`CSET`/`CSETM` aliases, `FMOV` between the general and FP registers,
`FCVTZS`/`FCVTZU` at all four shape combinations with saturation, `LDRH`/`LDRSH`/
`LDRSB`/`LDRSW`, `BR`/`BLR`/`RET` and `ADR`/`ADRP`. Fixed in what `main` did decode:
its 3-source block multiplied the low halves only and zero-extended, so a 64-bit
`MADD` lost everything above 2^32 and `SMADDL` was indistinguishable from `UMADDL`
(the pair-domain helper this replaces had its own trap -- folding the carry out of
bit 63 back into the high word answers `(-2) * (-4)` = `00020000_00000008`),
`LDR S` filled `V<n><63:32>` with ones instead of zeroes, and `CSETM` was swallowed
by the `CSINC` shape and answered `+1`.
Unallocated shapes *inside* decoded groups (the 3-source base, out-of-range bit-field
immediates, `EXTR` with o1 set) now refuse instead of executing; refusal of words no
decoder claims was already in place and was re-checked against twelve such encodings.
71 single-instruction probes in six images, each seeding its own registers and
accumulating a mismatch count in `w20`, are committed as image builders in
`tools/sxisaexec_test.sa`; seven deliberate breaks of the decoders each make exactly
one image fail, so the probes are not passing by construction. Running the six
images against the `main` build is itself the regression evidence: it refuses at the
first `LSR`-as-`UBFM`, the first 64-bit `CSEL`, the first `LDRH`, the first
`FMOV` and the first `ADRP`, and finishes the multiply image with six of nine probes
wrong. `tools/sxisaexec.sa` also compiles under `SXBUILD_VIA_C=1` now, which `main`
does not: two registers were held inside one `when` branch and read after it. `test-sxisaexec`,
`test-native32`, `test-native-arm64` and `test-native-riscv64` pass, and
`./sx migration` reports 241/241.

The coverage work then found a silently wrong answer rather than a missing one: the
emulator executed `UDIV`/`SDIV` through the 32-bit path at *both* widths, accepting
the word and returning a wrong quotient above 2^32. `a64_div`/`a64_sdiv` now divide
in the `(lo, hi)` pair domain, pinned by 25 rows that the gate itself generates from
a hex table and checks against an independent limb model, with 15 deliberate breaks
of the divide path each caught by a named row. See
[the divide gate log](gate-logs/2026-11-23-aarch64-64bit-divide.md). What stays open
is named in R20 (per-case FP arithmetic probes, and the RV64 forms that no row
names directly -- `SMULH`/`UMULH` and the 64-bit RV64 M extension were closed on
2026-11-24) and in R02
(structs, growing lists, FP lowering, GC). See
[the coverage gate log](gate-logs/2026-11-23-arm64-isa-coverage.md).

**2026-11-22 local R07 increment: INI/TOML-lite configuration, gated by an independent oracle**

`stdlib/ini.sa` reads a `.ini`/`pyproject`-shaped document into a packed
`stdlib/csv_table.sa` table of (section, key, value) and writes one back out: 22
entry points over the 19 rule helpers they are built from, under nine documented
rules - LF and CRLF alike, `;`/`#` commenting a whole line and never part of a
value, `[name]` headers refused when empty because the default section is spelled
by writing its members first, the first `=` splitting a member line, exactly five
escape pairs inside a quoted value, a repeated key or section refused instead of
resolved, and `ini_max_bytes()` (65536) on top of the csv_table caps - with
malformed text answered by chr(33) rather than a partly-parsed table and
`ini_write` quoting a value exactly when its raw bytes would not survive those
rules. It is pinned by two frozen fixtures whose expected bytes were computed by
a host-side model written from that rule text and never from a Sayanox run
(`selfhost/stdlib_ini_test.sa` with 1,026 expectations and
`selfhost/stdlib_ini_write_test.sa` with 335), every accepted document re-parsed
by Python's `configparser` (32 of 33 agreeing member for member, the one
divergence the documented default section). Two files because bounded
`native_aot` pays one variable slot per top-level name and one patch slot per
call site and the single fixture passed neither limit. Writing the oracle also
measured a cost that keeps one boundary out of the pins: `ini_parse` checks every
new member by scanning the table built so far, which the table-as-a-string
representation copies as it walks, so the check is cubic in members (0.52 s at
32, 3.60 s at 64, 26.09 s at 128) and a document large enough to reach the
csv_table 1,024-row cap never finishes - the row cap stays pinned where it is
imposed, and linearizing the member check is open work on this module rather than
a claim this increment makes. `test-stdlib-next` runs both halves on seed-min,
gen2, `native_aot` and `gen1_min` and requires all four to match the pinned bytes
and each other, and six negative controls (header-row scan reading row 0,
`ini_valid` ignoring its marker, the writer's quote clause disabled, a carriage
return left undecoded, `ini_set` appending a default member behind every section,
`ini_has_header` made unconditional) each make a family fail. Stdlib depth (R07)
stays open: inline comments, value types, multi-line values, TOML tables and
arrays and comment-preserving edits are not modelled.

**2026-11-21 local R07 increment: CSV dialect sniffing and JSON path creation**

Two stdlib gaps closed with frozen independent oracles. `stdlib/csv.sa` now
answers which single-byte delimiter a sample was written with
(`csv_sniff`, `csv_sniff_list`, `csv_parse_row_sniff`, plus the `csv_sep_count`,
`csv_line_cut`, `csv_first_line` and `csv_sniff_lines` pieces they are built
from): a mechanical rule over at most 4096 bytes and 64 non-empty lines,
unquoted-separator agreement on every line, the densest candidate winning, ties
kept in candidate order, and an explicit `-1` for a one-column or ambiguous
sample instead of a guess. `stdlib/json_deep.sa` gained `jd_put_raw`, which
creates the containers a dotted path is missing and sets the leaf, inferring
array versus object from whether the segment is all digits, refusing sparse
index creation and every scalar-in-the-way case with `""`, and leaving unrelated
bytes untouched. Both are pinned by new fixtures whose expected bytes were
computed outside Sayanox - `selfhost/stdlib_csv_sniff.want` (106 rows) and
`selfhost/stdlib_json_put.want` (116 rows) - and `test-stdlib-next` now requires
seed-min, gen2, `native_aot` and `gen1_min` to produce those exact bytes and to
agree with each other. Sniffing rows are additionally cross-checked against
Python's `csv` module with seven documented divergences, all of them
unterminated-quote inputs this codec refuses by contract. Stdlib depth (R07)
stays open; this is two more operations, not a closed data layer.

**2026-11-21 local R08 increment: three published packages, one index-driven registry gate**

`registry/` published three more packages - `text`, `numfmt` and `kv`, the last
depending on the first - and `test-registry-sums` was rewritten to read
`registry/INDEX` instead of a package list hard-coded inside the gate. It now
checks `pkg.meta` name/version/sum against the tree, re-derives every `sum=`
with `sxpkg sum`, refuses a `registry/` directory that is missing from the
index, and compiles and runs a one-line probe per package with gen2 from inside
a project holding its own `.sayanox/registry` copy, so a package that no program
can build - or that reaches for a helper it never declared - fails here. The
gate caught one of its own wrong expectations (`pkgtext_words("a bb  c")` is 3,
not 2) before it caught any code, and three negative controls (index entry with
no package, package directory outside the index, tampered `sum=`) each fail it.
Authenticated transport, key distribution and trust roots (R08) are untouched
and stay open.

**2026-11-19 local R02 increment: string-field initializer parity**

A bounded change allows `Row { ..., a.text }` in gen2 and defers unresolved
string-field types during x86-64 inference until the strict pass. Numeric
selector initializers remain a separate documented refusal. The expanded
independent oracle covers top-level and function-local copies; unknown fields,
wrong kinds and non-struct selectors have explicit refusal fixtures. The
native compiler was rebuilt at a compiler2/compiler3 fixed point with unchanged
688128-byte size; this is not independent trust evidence. Acceptance for this
increment passed fresh `true-selfhost`, `gen3`, `test-struct-string`,
`test-native32`, `test-native-arm64`, `test-native-riscv64`, `test-sxisaexec`,
`test-native-sxinfer` and `test-generic-structs` gates, with the mandatory i386,
IR and full-native oracles. Repeatable i386 images have a pinned size of 8328
bytes and ARM/RV goldens are checked. Full CI for this increment is pending.

Before this change, the fresh local `./sx ci` for the string-index increment
completed successfully, including published-language v1 acceptance. This does
not establish remote guarded CI or full native parity.

**2026-11-19 local R02 increment: string-field byte indexing**

The seed and gen2 C emitters now use the typed postfix walker for string-field
indexes, including `hold` and `show`; previously `show` silently discarded the
index and `hold` was refused. The independent byte oracle exercises variables,
arithmetic and a function-local index on seed, gen2, both x86-64 compilers, the
IR VM and all three native32 ISAs. Wrong-type and unclosed indices are refused; high and low bounds faults exit 1
without output. The native32 expression parser now also rejects an unmatched
opening bracket.
Repeatable i386 images have a pinned size and ARM/RV images have goldens. The
C lanes also passed a local nested-field index probe; nested native32 structs
remain unsupported. The string-index-specific, native32 ISA and sxisaexec gates
passed locally; the bootstrap passed true-selfhost and gen3 with this C-emitter
change. Full parity is not established.

Before this indexing increment, fresh local `./sx ci` completed successfully,
including the published-language v1 acceptance chain. This is local evidence
for that earlier source state, not guarded remote CI or acceptance of later
changes. Full guarded CI remains required for R02.

**2026-11-19 local R02 increment: bounded string struct fields**

The i386, AArch64 and RV64IM emitter accepts string literals or existing string
values in untyped struct fields, alongside numeric fields. Fields may be read,
shown, copied or used in `len`/`string_eq`; layouts and recursive frames are
bounded and a field's inferred kind must agree across instances. Assignment to
string fields and computed string initializers remain refused. Seven new
refusals include kind mismatch, wrong operands, unsupported writes/expressions
and the 60-word frame cap; the former string-field refusal now checks numeric
misuse instead. The shared fixture has an independent oracle across seed-min,
gen2, native AOT, full native, IR VM and all three native32 targets. The
20-string-field frame boundary agrees with seed and native32. `test-struct-string`,
the three ISA gates and `test-native-sxdefs` passed locally, including repeatable
images and ARM/RV goldens.

At this checkpoint, gen2 and x86-64 still rejected a string field selector
as another field's initializer. The later increment above addresses that bounded form. Full structs and R02 remain open.

**2026-11-19 local R02 increment: numeric struct field-assignment parity**

The x86-64 native AOT and full native compilers now accept numeric field writes
on bound struct variables, including function-local recursive values and RHS
calls; struct-parameter and nested-target writes remain refused. The existing
`struct_mutation` and new `struct_mutation_scope` independent oracles agree
across seed-min, gen2, native AOT, full native, IR VM, i386, AArch64 and
RV64IM. Six explicit refusal fixtures run on both x86-64 profiles and all
three native32 targets; recursive frame isolation and the native32 64-frame
fault are tested. Deterministic ISA images, i386 sizes and new ARM/RV goldens
are gated. `test-struct-mutation` requires i386 execution instead of silently
skipping it. That gate, the three ISA gates, `test-native-sxdefs`, and
`test-native-sxemit` passed locally. The local `./sx ci` run passed
`true-selfhost`, `gen3` and `native-test`, but failed the final published-language
contract integrity check: seven reviewed-source hashes did not match. The
`tools/native32.sa` pin was already stale in the branch base. The affected
source pins have been refreshed; the later full local CI passed as noted above. The native anchor was
source-rebuilt at an identical compiler2/compiler3 fixed point and its size is
unchanged; this is not an independent trust proof. Full guarded CI and the
remaining struct features are not established by this increment. R02 remains
open.

**2026-11-19 local R02 increment: bounded growing numeric lists**

Empty-origin numeric lists now support runtime length and checked `push`, reads
and writes on i386, AArch64 and RV64IM, with a 16-element cap and exit 1 on
capacity or bounds faults. Tests cover recursion, loop resets, side effects,
reference output, deterministic images and refusals. This is not general dynamic
list support: aliases, list parameters/returns and growth from nonempty literals
remain open. R02 still requires general aggregates, floating-point, file/runtime
APIs, GC, general string expressions and complete guarded CI.

**2026-11-19 local R02 increment: fixed-list element writes**

The three native32 targets now lower checked numeric list element assignment,
including negative/nested indices and function-local recursive frames. List
literal initialization inside a loop runs on each iteration. Independent output
oracles, bounds faults, refusal cases, deterministic images and applicable
seed/gen2/full-native comparisons pass locally alongside the three ISA gates,
`test-sxisaexec` and `test-native-sxdefs`. The native_aot subset refuses list
assignment, the full native compiler faults on negative list indices, and the
C lanes reject some nested-index assignment forms. General dynamic lists and the rest
of R02 remain open; complete guarded CI has not run.


**2026-11-19 local R02 increment: bounded numeric structs**

Numeric struct declarations, field initializers, reads and assignments lower to fixed
words for i386, AArch64 and RV64IM, including recursive function-local values.
The shared fixture agrees with seed-min, gen2, native AOT, the portable IR VM,
and the three native32 targets; an additional seed/native32 fixture covers
forms currently rejected by gen2/native AOT. At that stage, field assignment agreed with the
seed and gen2 but was refused by the x86-64 native compilers; the increment
above resolves the bounded numeric-variable case. Twenty-two new malformed and bound
refusals run per ISA. The ISA gates, `test-sxisaexec` and `test-native-sxdefs`
passed locally. General struct semantics and the rest of R02 remain open;
complete guarded CI has not been run.


**2026-11-19 local R02 increment: runtime indexing of fixed lists**

Fixed numeric lists now support checked runtime index expressions on i386,
AArch64 and RV64IM, including recursive frame-local lists. Negative indices
count from the end as on the C-output lanes; both x86-64 native compilers
currently fault on those indices, an outstanding cross-backend discrepancy.
Same-named lists in different functions are scoped separately, fixing a silent
length miscompile. Unsafe list rebinding/type changes are explicitly refused.
The three ISA gates, `test-sxisaexec`, and `test-native-sxdefs` passed locally,
including independent output oracles and high/low out-of-range faults. This is
not growing-list support, full native parity or guarded complete CI.


**2026-11-19 local R02 increment: list elements containing calls**

The native32 list-element scanner now respects nested parentheses, brackets,
quoted strings and escaped quotes when finding separators. Multi-argument and
nested numeric calls can therefore initialize fixed numeric lists, including
function-local and recursive lists. A hand-calculated oracle, deterministic
ISA images, cross-backend execution, and malformed/arity refusals cover the
change. `./sx target test-native32 test-native-arm64 test-native-riscv64
test-sxisaexec` passed locally; a native-only string-literal separator case is
separate because seed-min rejects that syntax. This is not full native parity
or guarded complete CI: R02 remains open.

**2026-11-17 update: a debugger for the portable IR VM — same interpreter, stop test on**

`tools/sxirexec debug` / `debug-bundle` make the portable IR virtual machine
steppable: breakpoints by the source offset `prog.ir` itself prints or by
instruction index, `step [k]`, `next` (step over a call), `continue`,
`where`/`src`, `bt`, `regs`/`reg <name>`, `mem <addr> [len]`,
`info`/`delete`/`clear`, `help` and `quit`. A session is a command file, or `-`
to read commands from stdin; comments and blank lines are skipped on both paths,
one command is consumed per stop, and a session always stops at the first
instruction because that is where a script sets its breakpoints.

The point is what it is *not*: not a second interpreter. `execute_ir` takes the
script path, and with it empty the interpreter prints nothing and takes no
debugger branch, so the run a gate compares four ways and the run a user steps
through are the same loop. Every stop line leads with the source offset and
then the VM instruction index and call depth, because the listing's `I<n>` label
and the VM's index are different numbering schemes and pretending otherwise
would be the first lie in a debugging session.

It is honest about its limits too: no variable names or types (the portable IR
carries no debug information, so stack slots are what the machine offers), and
no reverse execution or machine-binary debugging. Source-line tables,
conditional breakpoints, register/memory watchpoints and a per-line retired
instruction profiler (`prof`) have since landed;
each remaining limit is written down in [DEBUGGER.md](DEBUGGER.md) rather than
approximated.

Evidence: `./sx target test-ir-exec` pins two sessions byte for byte
(`selfhost/debug_tests/fact.session` and the stdin `stdin.session`), compares the
debugged program's own output with a native build, and requires a missing session
file to fail the run; the pre-existing four 4-way parity cases and five
`native == IR VM` cases still pass unchanged.

**2026-11-17 update: byte regular expressions — a bounded engine, not a guess**

`stdlib/regex.sa` (`rx_*`) answers "does this text contain that shape, and
where" in Sayanox, over bytes: literals, `.`, ASCII classes with ranges and the
`\d`/`\w`/`\s` complements, `\xHH` and control escapes, capturing and `(?:`
groups, alternation, greedy and lazy `*` `+` `?` `{m}` `{m,}` `{m,n}`, and
`^` `$` `\A` `\Z` `\b` `\B`. Matching is a backtracking VM over a flat code
list, and its preference order is Python's: `a|ab` on `"ab"` matches `"a"`, `a*`
is greedy, and fullmatch backtracks until the match covers the subject. `.` is
one byte and never matches LF; `$` also matches before a trailing LF. Because a
Sayanox list holds numbers only, the API returns spans and one group's text at a
time (`rx_find`, `rx_span`, `rx_groups`, `rx_group`, `rx_text`, `rx_match`,
`rx_full`, `rx_search`, `rx_find_all`, `rx_count`, `rx_replace`,
`rx_replace_first`, `rx_escape`) rather than a list of strings.

The interesting part is what it refuses. Backreferences, lookaround, inline
flags, named groups, possessive quantifiers, POSIX classes, unknown letter
escapes, a range whose end is below its start, an unterminated class or group, a
quantifier with nothing to repeat, `{m,n}` with `m > n`, and — the one that
matters most — an **unbounded** repetition whose body can match the empty string
(`(a*)*`, `(a?)+`) all make `rx_valid` answer 0 and every matcher answer -1. A
bounded engine that says "no" is useful; one that silently reinterprets
`[[:alpha:]]` as a class of `[`, `:`, `a`, `l`, `p`, `h` is not, and the first
draft did exactly that until the fuzz corpus caught it. The limits are equally
explicit: 200-byte patterns, 1024-byte subjects, 16 groups, 256 matches per
find-all/replace, and a 250,000-step budget per anchored attempt that reports
exhaustion as -1 instead of hanging on a pathological pattern.

Verification is **288 frozen expectations** in
`selfhost/stdlib_regex_test.sa` / `.want`: 64 acceptance rows, 92 first-match
span-and-capture rows, 20 anchored/full rows, 24 non-overlapping-match and count
rows, 32 replacement rows, 24 escaping rows, and two hand-written contract
sections (20 refusals, 12 limits) because Python accepts forms this engine
refuses. Everything outside the contract sections is computed outside Sayanox
with Python 3.11's own `re` in `re.ASCII` mode. Behind the fixture, the engine
was differentially fuzzed against that oracle on 3,520 generated
pattern/subject rows and 720 replacement rows with zero disagreements — and that
fuzz found four real defects the curated corpus missed: a class after a group
reset the group count to zero, unset groups started at 0 instead of -1, a
`{m,n}` parse error fell back to literal text, and `rx_full` could not
backtrack into a longer alternative. The empty-match rule is Python's post-3.7
one (resume at the same offset with an empty match refused), which is why
`.*?` on `"ab"` yields `(0,0)`, `(0,1)`, `(1,1)`, `(1,2)`, `(2,2)`. The fixture
matches byte for byte on seed-min, gen2 and `native_aot` through
`test-stdlib-next`, and `examples/regex.sa` agrees on seed-min, gen2,
native_aot and the full native compiler. **Not** modelled: Unicode-aware
classes, case-insensitive and multiline modes, lookaround, backreferences,
splitting into a list of strings (that list type does not exist), and streaming
a subject larger than the cap. So R07 stays open.

**2026-11-16 update: word boundaries — UAX #29**

`stdlib/uword.sa` (`uwb_*`) answers where words begin and end, which is the
question a reader's "select word" and a tokenizer both actually ask: `don't` is
three grapheme clusters and one word, `3.14` is four clusters and one number, and
CJK text has no spaces, so only the standard's rules can say where a word ends.
It implements WB1-WB999 of UAX #29 for Unicode 17.0.0 from the Character
Database itself: 1,432 `WordBreakProperty.txt` entries merged into 1,100 class
ranges over 19 classes, plus 451 `emoji/emoji-data.txt` entries merged into 156
`Extended_Pictographic` ranges for WB3c (`ZWJ` x pictograph), all searched by
bisection. WB4 is handled the way the rule is written rather than by rewriting
the text: the engine keeps a previous/next significant index per position, so
`Extend`, `Format` and `ZWJ` are looked past on both sides of a candidate
boundary. The API is the text layer's shape — `uwb_class`/`uwb_is_extpict` for
one code point (-1 for a non-scalar), `uwb_breaks_cp`/`uwb_count_cp` over a code
point list, `uwb_breaks`/`uwb_count` over a string in **byte** offsets, and
`uwb_word_start`/`uwb_word_end`/`uwb_slice`/`uwb_take`/`uwb_drop` for the words
themselves; malformed UTF-8 and text over 4,096 code points give `[]`, -1 and
`""`.

Verification is **all 1,944 cases of the official `WordBreakTest.txt`**, read at
run time, and every case is judged **twice**: once over its code points and, when
it does not contain U+0000 (a string cannot carry a zero byte), once over a
string built from them, where the expected byte offsets are the official
code-point offsets mapped through UTF-8 lengths rather than through the module's
own offset helper. The same fixture then cross-checks the generated tables
element by element against `WordBreakProperty.txt` and `emoji-data.txt` (sorted,
merged and compared, so a missing, extra or mis-classed range fails even where no
test case reaches it) and sweeps both lookups at every 257th scalar — 4,328
points. The 67-line depth oracle matches on seed-min, gen2 and the full native
compiler, and a 27-expectation compact companion carrying one verbatim official
case per rule matches on **all four backends** including the bounded
`native_aot`.

Two rule bugs were found by the oracle and are worth recording. WB3 (`CR` x `LF`)
has to win over WB3a/WB3b, so the "nothing joins to a newline" test must run
first and be overridden, not the other way round. WB13a/WB13b include
`ExtendNumLet` on *both* sides, so `a__b` is one word — leaving it out of the left
set split a run of underscores. Two backend facts were also forced by this
module: `native_aot` has no list element assignment, so the three scratch lists
are built with `push` alone (and the backwards pass is reversed by a second
pass), and `/` is float division, so every integer division goes through
`u8_div`. **Not** modelled by this word-boundary module: sentence boundaries
(the SB rules of the same UAX), line breaking (UAX #14), locale tailoring and
collation. At this 2026-11-16 checkpoint, bidi and collation were still open;
R07_CLOSURE records their later Stage 2 implementation and the remaining
Stage 7 proof.

**2026-11-16 update: identifier syntax — UAX #31 XID properties**

`stdlib/uident.sa` adds the Unicode identifier properties a lexer, linter or
rename tool needs, so a name can be checked against the standard instead of
against ASCII. `uid_xid_start` and `uid_xid_continue` answer one code point from
the 779 `XID_Start` and 1,422 `XID_Continue` ranges of Unicode 17.0.0
`DerivedCoreProperties.txt`; `uid_valid` answers a whole string and
`uid_valid_list` a code point list. Verification sweeps **all 1,114,112 code
points** (surrogates included, where the contract is -1) twice — once per
property — against run-length output frozen from an independent Python
reference, and the 3,058-line depth fixture plus its 34-expectation compact
companion run on **all four backends** from one oracle. U+005F is the case worth
naming: LOW LINE is `XID_Continue` but not `XID_Start`, yet every language using
these properties lets an identifier *begin* with an underscore, so `uid_valid`
accepts exactly one leading U+005F and nothing else outside the properties; the
compact companion pins `start _ 0` next to `continue _ 1`. Two readings of
"valid" are kept apart on purpose: UAX #31 asks an identifier to be in NFKC, but
CPython's `str.isidentifier` does not enforce it (it answers `True` for
`e` + U+0301 while rejecting the ZWJ join the newer UCD allows), so `uid_valid`
is the Python-agreeing, property-only answer and `uid_valid_nfkc` is the stricter
one a compiler canonicalising tokens wants. Getting this wrong in the other
direction first — the header claimed CPython enforced NFKC — is worth recording
because the sweep is what disproved it. The failure contract is the text layer's:
-1 for a non-scalar, malformed UTF-8 or input over the shared 64 KiB cap, 0 for
well formed but not an identifier. **Not** modelled: identifier equivalence
(`uid_valid_nfkc` plus case folding), the Pattern_Syntax/Pattern_White_Space
profiles as separate APIs, and any script restriction. At this 2026-11-16
checkpoint bidi, collation and real sockets were still open; later R07 Stage 2
and Stage 4 entries record those additions. Stage 7 exact-head proof remains.

**2026-11-13 update: both Unicode conformance payloads are run-time data files**

The grapheme and normalization fixtures each carried their official
conformance corpus as one enormous source literal. That cost the gen2 and
seed-min emit step on every gate run for no coverage: bytes in a literal are
not bytes in a program. Both are now read at run time --
`selfhost/stdlib_ugraph_cases.txt` (766 rows, one case per line: code points,
then expected byte offsets) and `selfhost/stdlib_unorm_cases.txt` (20,034 rows:
source, NFC, NFD) -- and both `.want` files are byte-identical to before, so
nothing about the oracle changed. The ugraph fixture's emit step fell from
about 24 seconds to 9 on gen2, half of what buys the headroom in the 90-minute
acceptance job.

**2026-11-13 update: canonical normalization — NFC and NFD**

`stdlib/unorm.sa` adds UAX #15 canonical normalization, so two spellings of the
same text compare equal. NFC composes, NFD decomposes and canonically orders,
`un_equal` answers "do these say the same thing", `un_is_nfc`/`un_is_nfd`
answer "is this already in that form", and the list API (`un_nfc_list`,
`un_nfd_list`, `un_ccc`, `un_decomp`, `un_compose_pair`, `un_excluded`) exposes
the tables directly. Verification is **1,544 expectations**: the depth fixture
runs **all 20,034 cases of the official Unicode 17.0.0 `NormalizationTest.txt`**
through the real NFC/NFD and adds an API layer checked against an independent
Python reference that reproduces every column of those 20,034 rows before any
expectation is frozen, and the compact companion carries the same rules to the
bounded `native_aot` profile — **all four backends** on one oracle. The payload
is a 588 KB run-time data file rather than a literal, which took the gen2 build
from minutes to four seconds. Four negative controls confirm coverage rather
than assuming it: disabling canonical ordering changes 4 expectations, the
blocked-mark test 4, Hangul composition 10, and one-step-only decomposition 6;
each module version was restored byte-exact afterwards. Building it also
re-found a real rule: composition must try the pending starter for starters as
well as marks, because 961 pairs include 59 whose second element has combining
class 0 (Indic vowel signs such as U+0B47 + U+0B3E), and blocking must be
decided by the last *non-composing* mark, not by the last character seen. The
first version of both was wrong and the official file is what caught it.
`examples/normalization.sa` is a runnable tour and agrees on gen2, native_aot
and the full native compiler. `unorm.sa` itself does not implement case folding
(`ucase.sa` does), collation (`uca.sa` does) or bidi (`ubidi.sa` does); R07's
current stage state and final proof are tracked in `R07_CLOSURE.md`.

**2026-11-13 update: Unicode casing — upper, lower, title and case folding**

`stdlib/ucase.sa` adds UAX #44 default case conversion, so text can be
uppercased, lowercased, titlecased and case-folded the way Unicode means it
rather than the way ASCII means it. One code point may map to several:
`uc_upper("ß")` is `SS`, `uc_title("ß")` is `Ss`, `uc_upper("ﬁ")` is `FI`, and a
Greek iota-subscript form uppercases to two code points. `uc_fold` is case
folding, a different operation from lowercasing (`uc_lower("ß")` is unchanged,
`uc_fold("ß")` is `ss`), and `uc_fold_equal` is the caseless comparison built on
it, alongside the two UAX #44 properties `uc_cased` and `uc_case_ignorable`.
Verification is **4,241 expectations** in two fixtures: the depth fixture pins
one row per simple-casing group (read back out of the module's own compressed
table, not just its effect), every one of the 1,585 case folds, all three
directions of all 103 unconditional `SpecialCasing` entries, the shape of the
four packed tables, and the property, invariant and failure-contract sweeps; the
57-expectation compact companion carries the same rules to the bounded
`native_aot` profile, so all four backends answer to one oracle. The tables come
from `UnicodeData.txt`, `SpecialCasing.txt` and `CaseFolding.txt` themselves, and
the independent Python reference is cross-checked against CPython's tables on
206 mapping directions and 1,530 folds before anything is frozen — which caught
a real bug: `SpecialCasing.txt` writes `lower; title; upper` while
`UnicodeData.txt` writes `upper; lower; title`, so the parser had `ß` and `İ`
swapped until the cross-check failed. **Not** modelled, deliberately: the sixteen
conditional entries (Turkish/Azeri dot rules, `Final_Sigma`, Lithuanian, Dutch
`ij`), `NFKC_Casefold`, sentence titlecasing and collation. `examples/casing.sa`
is a runnable tour and agrees on gen2, native_aot and the full native compiler.
At this pre-Stage-4 checkpoint, bidi, collation and the public real-socket API
were still open. Later R07 entries record the socket implementation; R07 itself
remains open until its remaining acceptance and exact-head proof pass.

**2026-11-13 update: native32 string parameters and string-valued functions**
The multi-ISA machine-code backend (`tools/native32.sa`, i386/AArch64/RV64IM)
accepted only `num` parameters and `num` results. A parameter may now be
`name: str` and a body may return `-> str`, including a mixed `num, str, num`
list. A string is a `(pointer, length)` pair and so occupies two pushed words
where a num occupies one; every parameter displacement is computed from those
widths. Because a 64-bit push is 16 bytes while a pair's fields are 4, the
prologue copies each string argument into a compact local pair instead of
reading it in place. A `-> str` body publishes one shared absolute pair that the
caller copies out before any other call can run, which makes `f(g(x))` and
recursion sound with a single slot. Three new fixtures agree byte-for-byte on all
**seven** distinct execution paths across the two ISA gates (seed-min, gen2,
native_aot/x86-64, the IR virtual machine, i386, AArch64, RV64IM) with
reviewed ARM64/RV64 goldens and pinned i386 sizes; the refusal matrix grew
52 -> 64 and two old refusals became legal programs. Every pre-existing golden
and all eleven pinned i386 sizes are unchanged. Three real defects surfaced:
a `-> str` call as a numeric operand was silently accepted, a returned literal
lacked the trailing newline `show` writes, and the result copy used the frame
store path for an absolute destination inside a body, losing every nested
result. **R02 is not closed:** aggregates, FP, file/runtime APIs, GC and `concat`
in general expressions remain open.

**2026-11-13 update: grapheme clusters and display width — the reader's unit**
`stdlib/ugraph.sa` implements UAX #29 extended grapheme clusters (GB1–GB999,
including the Unicode 15.1 Indic conjunct rule GB9c, the emoji ZWJ rule GB11 and
GB12/13 regional-indicator pairing) and `stdlib/uwidth.sa` answers the separate
question of terminal columns (0 for `Mn`/`Me`/`Cf`, 2 for East Asian `W`/`F`, 1
otherwise, Ambiguous treated as 1). A cluster count now says one for क्ष, for a
Hangul L+V+T syllable and for a family emoji, where the code-point layer says
three, three and five. Slicing, reversing and truncation are expressed in cluster
boundaries, so no operation can strand a combining mark or half a flag.
Verification is **5,463 frozen expectations** in three fixtures: all **766 cases
of the official Unicode 17.0.0 `GraphemeBreakTest.txt`**, a sweep of **all
1,114,112 code points** through the real bisection for width and for the
class/`Extended_Pictographic`/`InCB` lookups (frozen as run-length transitions, so
a million checks cost about a thousand oracle lines), and the cluster/text API
against an independent rule-regex reference that is itself proven against all 766
official cases first. The two large fixtures exceed `native_aot`'s bounded 64-slot
profile, so a 61-expectation compact companion runs on **all four** backends;
the large ones match on seed-min, gen2 and the full native compiler through
`test-stdlib-next`. Tables are generated from the Unicode 17.0.0 UCD files
themselves, not from a host library — and that mattered: the `regex` module
reports `East_Asian_Width=W` for *every* unassigned code point, so a table built
from it wrongly gave two columns to 814,042 scalars until the whole-range sweep
caught it, and neither
`regex`'s `\X` nor `uniseg` passes the official conformance file (16 and 9
failures). Three negative controls confirm the oracles bite: disabling GB9c
changes 8 expectations, breaking the bisection midpoint back to exact `/` changes
835, and dropping the GB11 picture flag across ZWJ changes 18 including official
cases 741–743; each module was restored byte-exact afterwards. One portability
defect was found by the cross-backend run and fixed: gen2 rejects `give` and `}`
on the same source line, so the 17 one-line class-constant bodies in `ugraph.sa`
were expanded. `examples/graphemes.sa` is a runnable tour and agrees on gen2,
native_aot and the full native compiler. **Not** normalization (NFC/NFD), bidi,
collation or Unicode casing — those limits are stated in `docs/STDLIB.md`.

**2026-11-13 update: Unicode text layer — UTF-8 codec and code-point text**
`stdlib/utf8.sa` and `stdlib/utext.sa` add the scalar-value layer the byte-oriented
text modules never had. Validation is strict RFC 3629: overlong forms, UTF-16
surrogates and anything above U+10FFFF are refused. `u8_sanitize` repairs with the
Unicode maximal-subpart rule (one U+FFFD per longest valid prefix), matching
Python's `errors="replace"`. `utext` counts code points, so slicing and truncation
never split a sequence, and trimming uses the exact Unicode `White_Space` set.
Two frozen fixtures carry **1,447 expectations** computed outside Sayanox from
Python's UTF-8 codec and the `White_Space` property, including randomized
malformed-byte and round-trip vectors; both match byte-for-byte on seed-min, gen2
and native_aot through `test-stdlib-next`. `examples/unicode.sa` shows a byte
slice producing invalid UTF-8 where a code-point slice does not. **Not** grapheme
clustering, normalization, display width or Unicode casing — those limits are
stated in `docs/STDLIB.md`. `ut_index_of`/`ut_count` walk byte boundaries in a single pass: the
first version re-sliced from byte 0 per candidate, which took 7.6 s on a 6 KB
string and would have been minutes at the 64 KiB cap; the same search now takes
0.014 s with identical output, pinned by boundary-alignment and non-overlapping
count cases. Two portability defects were found and fixed by the
cross-backend run: `%` inside a list literal emits invalid C on seed-min, and a
diamond `use` declares every function twice, so `utext` follows the existing
caller-composes convention. Also repaired: `docs/REMAINING_WORK.md` had 33 literal
backslash-n sequences that collapsed its work-register table into one
26,920-character line; `test-doc-claims` now pins the table shape.

**2026-11-13 checkpoint: JavaScript and library-pack Python generator retired**
At that checkpoint, every tracked implementation file was Sayanox. The later
R07 Python support exceptions listed above supersede that statement for the
current worktree. `tools/docsite.mjs` (JavaScript) was ported to
`tools/docsite.sa` + `tools/sxdoc_lib.sa`; rendering the original
`docs/` with the Sayanox renderer reproduces the retired Node renderer's output
**byte-for-byte on all 48 files** (only the generator credit in the footer
changes), and 2,000 generated adversarial Markdown cases agreed exactly before
the JS was deleted. `selfhost/stdlib_library_pack_oracle.py` (Python) was retired
with its 1,617 expectations kept as frozen `.want` oracles. `cmd_all_sayanox` now
classifies every tracked path instead of globbing four suffixes, so a new
language cannot reappear unnoticed; `test-docsite` runs the renderer's frozen
oracles on seed-min, gen2 and native_aot and is wired into the migrated
acceptance aggregate. The Vercel CLI remains an external publishing boundary in
`docs.yml`, not tracked source. GitHub's language bar will show nothing until
Linguist registers Sayanox — see `docs/GITHUB_LANGUAGE.md`.

**2026-12-29 Python-oracle removal:** `selfhost/stdlib_toml_oracle.py` and
`selfhost/stdlib_store_sql_oracle.py` are gone. Their replacements
(`selfhost/stdlib_toml_oracle.sa`, `selfhost/stdlib_store_sql_oracle.sa`) are
Sayanox programs that re-derive the same frozen `.want` text and report a stale
pin instead of passing silently; the TOML one is compiled and run by
`test-stdlib-r07-stage5`, the SQL one by `test-stdlib-store`, so both ports are
gated rather than trusted. `tools/sxnet_socket_relay.py` is the only remaining
Python support file, and the reason is mechanical: the `foreign` ABI subset is
scalar-only (no pointers, structs or buffers) and no backend exposes a socket
builtin, so the relay is not expressible in Sayanox yet.

**2026-12-12 R07 external-support correction:** Stage 3/5 acceptance now uses
`selfhost/stdlib_store_sql_oracle.py` and `selfhost/stdlib_toml_oracle.py` as
host-side independent test-oracle generators; Stage 4's public IPv4 socket API
uses `tools/sxnet_socket_relay.py` at runtime. These are explicit Python support
exceptions, not a return of the retired library-pack generator or docsite
renderer. The socket API is therefore not a pure-Sayanox / no-Python deployment
claim; see [ONLY_SAYANOX](ONLY_SAYANOX.md) and [R07_CLOSURE](R07_CLOSURE.md).

**2026-11-15 update: library pack — collections, graph, integer math, text, codecs, templates, money**
Ten new stdlib modules landed: `stdlib/set.sa`, `stdlib/heap.sa`,
`stdlib/intmath.sa`, `stdlib/graph.sa`, `stdlib/text_metric.sa`,
`stdlib/text_wrap.sa`, `stdlib/base32.sa`, `stdlib/net.sa`,
`stdlib/template.sa` and `stdlib/money.sa`. They provide persistent numeric
sets/heaps, checked exact integer arithmetic over `result.sa`, bounded weighted
graph algorithms, byte-string similarity and wrapping, RFC 4648 base32,
IPv4/CIDR/hostname validation, safe `{name}` templates over `map.sa`, and exact
decimal money allocation/tax/discount helpers over `decimal.sa`. At this
2026-11-15 checkpoint the nine split fixtures carried **1,617 frozen oracle
expectations** computed outside Sayanox (Python `ipaddress`/`base64`/`Decimal`)
and pinned as `.want` bytes; they were then wired into `test-stdlib-next` on
seed-min, gen2 and native_aot. The generator was retired, leaving the frozen
expectations. This dated profile predates the R07 process-backed socket API:
today the `net` fixture runs on gen2/native_aot, and real sockets are separately
gated on gen2/full-native. `examples/library_pack.sa` is a runnable tour. The
`sx` entry and pin manifests were refreshed for the gate change.

**2026-11-15 update: CSV dialects (TSV, semicolon, pipe)**
`stdlib/csv.sa` and `stdlib/csv_table.sa` now support an explicit delimiter byte
alongside the unchanged comma API: `csv_parse_row_d`, `csv_is_valid_row_d`,
`csv_write_row_d`, `csv_needs_quote_d`, `csv_delim_ok`, `ct_parse_d` and
`ct_write_d`. One RFC 4180 quoting engine serves comma, TAB, semicolon and pipe;
quoting is decided per dialect, so a comma is data in TSV and a tab is data in
CSV. The packed table format is delimiter-independent, so tables convert
between dialects with every cell preserved. The comma functions now delegate to
the same cores with delimiter 44, and the existing `test-stdlib-csv` and
`test-stdlib-next` oracles are unchanged and still pass.
`selfhost/stdlib_csv_dialect_test.sa` pins **473 checks** against Python's own
`csv` module on seed-min, gen2 and native_aot through `test-stdlib-next`;
`examples/csv_dialect.sa` converts one TSV export to semicolon and comma CSV.
The `sx` entry and **both** pin manifests (`bootstrap/sx.sha256`,
`docs/full-language-v1.sha256`) were refreshed for the gate change. This is CSV
dialect maturity, not a streaming parser, not Unicode-aware text, and not
JSON/CSV closure overall.

**2026-11-15 audit: the recorded gen2 condition miscompile does not reproduce**
The vNext notes recorded `while i < len(x) and f(x,i) != k` miscompiling to
`while (i < (sx_len(x) && ...))`, with a `hold n = len(x)` workaround in
`stdlib/winpath.sa`. On this tree the shape emits correct C
(`while (i < sx_len(s) && char_at(s, i) != k)`), the un-hoisted `winpath` variant
produces identical output, and a 21-check precedence sweep (comparison mixed
with `and`/`or`, user calls, inline `len()`, `and`-before-`or`) matches an
independent oracle on gen2 and native_aot. The workaround is therefore left in
place as harmless, and **no compiler fix is claimed**. The earlier observation
is not reproducible with these shapes. The sweep is now a tracked gate oracle,
`selfhost/stdlib_condition_precedence_test.sa` (21 checks), so a future change
that reintroduces the defect fails `test-stdlib-next` instead of silently
changing a loop.


**2026-11-13 update (second increment): mature exact-decimal surface**
`stdlib/decimal.sa` now provides a complete exact-decimal API beyond the earlier
add/sub/mul/div/round core: `dec_abs`, `dec_sign`, `dec_is_zero`,
`dec_is_negative`, `dec_is_integer`, the ordering predicates `dec_eq`/`dec_lt`/
`dec_le`/`dec_gt`/`dec_ge`, `dec_min`/`dec_max`, `dec_trunc`/`dec_floor`/
`dec_ceil`, `dec_mod` (truncated-division remainder with the dividend's sign),
`dec_pow` (exact integer power by repeated squaring), and `dec_to_fixed` (round
then pad to exactly N fractional digits for money/display). All reuse the exact
digit primitives, never convert through IEEE doubles, and keep the 256-digit
bound. `selfhost/stdlib_decimal_mature_test.sa` pins **201 checks** against an
independent Python-`Fraction` oracle on seed-min, gen2 and native_aot through
`./sx target test-stdlib-next`; `examples/decimal_money.sa` shows an invoice that
splits to the exact cent. Irrational/transcendental ops are explicitly out of
scope. The `sx` entry and `bootstrap/sx.sha256` were rebuilt/reviewed for the gate
change; `./sx verify-entry` passes. This matures the decimal third of R07; it is
not JSON/CSV closure, precise GC, or complete guarded CI.

**2026-11-13 update: vNext stdlib, executable decimal controls, and LSP completion**
`stdlib/result.sa`, `stdlib/deque.sa`, `stdlib/fs_safe.sa`, `stdlib/task_pool.sa`
and `stdlib/winpath.sa` add explicit numeric results, a persistent ring deque,
checked filesystem helpers, a bounded child-process pool, and lexical
Windows/POSIX path helpers. `selfhost/stdlib_vnext_test.sa` runs the portable
subset on seed-min, gen2 and native_aot; `selfhost/stdlib_vnext_io_test.sa` runs
the filesystem/process subset on gen2 and the full native compiler. Both are
wired into `./sx target test-stdlib-next` with byte-for-byte oracles.

The earlier decimal-negative-control claim was not executable: the fixture used
nonexistent `decimal_*` aliases and was not run by the named gate. It is now
rewritten against the real `dec_*` API and executed by `test-stdlib-next` on
seed-min, gen2 and native_aot. This is a focused regression repair, not closure
of R07 or full guarded CI.

LSP completion now adds document/import symbols and namespaced module members
with prefix filtering, while preserving the standard keyword/builtin list.
`test-lsp-ide` pins module-member completion and prefix filtering. The checked-in
`sx` entry and `bootstrap/sx.sha256` were rebuilt/reviewed for the gate change;
`./sx verify-entry` and `./sx doctor` pass on this source.

**2026-11-07 (fifteenth increment) — R02 step 11: recursion is legal because
every invocation owns a frame.**

Step 10 left the call graph acyclic on purpose: a `make` body stored its
parameters in one fixed slot per parameter, so a second live invocation would
have overwritten the caller's argument while it was still needed. This increment
removes that whole refusal class by giving each invocation its own frame.

The frame, as emitted for all three targets:

* the **caller** evaluates the arguments left to right and pushes them on the
  value stack; they stay there across the call and the caller pops them after
  the return, so the result register is never clobbered;
* the **prologue** checks a shared depth word against the cap of 64, saves the
  caller's frame base in the frame, records the new base in the same data word
  (no register is dedicated — the i386 `concat` copy sequence uses every general
  register), zero-fills the body's local words and increments depth;
* the **frame slots** are `frame_base + disp` through that word, parameters at
  positive displacements and locals below the base, so `hold`/assignment inside
  a recursive body touch only the current frame;
* the **epilogue** restores the stack pointer from the frame, loads the caller's
  frame base, restores the return address, decrements depth and returns.

The bounds are unchanged in kind and now stated for recursion too: at most 8
declarations, 6 parameters, 60 words of locals per frame and 64 live frames;
the 65th call jumps to one shared overflow stub that exits 1 without writing any
output, the same contract as heap exhaustion and out-of-range indexing.

Refusals that this supersedes are gone rather than weakened:
`refuse/fn_recursion.sa`, `refuse/fn_mutual_recursion.sa` and
`refuse/fn_recursion_in_operand.sa` were deleted because those programs are
accepted now, and three bound refusals replace them:
`refuse/fn_bigframe.sa` (61 locals), `refuse/fn_many.sa` (9 declarations) and
`refuse/fn_many_params.sa` (7 parameters). The matrix stays 52 and every entry is
still an actual refusal with a line diagnostic.

**A real RV64 encoder defect surfaced while adding the fixture.** The RV64
prologue stored `ra` at `8(sp)` while the epilogue reloaded displacement `0` and
did not restore `ra` at all. One-level calls hid it: `x1` was still live at
`ret`. The first body-to-body call did not — `jal` overwrites `x1`, and the
outer `ret` jumped through an uninitialised word (`unmapped memory access at
vaddr 0` in `sxisaexec`). The prologue now stores `ra` at `0(sp)` and the
epilogue reloads it through `ld ra,0(sp)` before `addi sp,sp,16`. The previous
tool reaches `[FAIL] sxisaexec_test: fn: sxisaexec riscv64 failed`; the current
one runs `fn` and `recursion` on all six paths.

Fixtures and gates:
