# Remaining work — executable acceptance, not completion by checklist

This register covers the projects requested after the 2026-10-31 audit. It does
**not** mark all of them implemented. Code, negative controls and fresh guarded
acceptance are required for each increment. An external dependency is not a
passing gate. All maintained implementation/test changes must remain Sayanox;
C-output compatibility, pure-min bootstrap, gen3/gen4 equality, existing caps,
sanitizers, aliases and CI recording guards must remain intact.

## Accepted baseline

Main checkpoint `0fca5622713db82df308f8f77d9589b414c1a901` passed both jobs and
final guard audits in [run 41162923167](https://github.com/sayan9168/sayanox/actions/runs/41162923167).
All-maintained-Sayanox migration, published-language v1 C-output self-hosting,
conservative-collector reliability and the bounded multi-ISA literal `len`
increment are accepted there. This does not pre-accept later edits.

The current documentation-consistency increment corrects stale guides, restores
the overwritten standard-library inventory with a maintained-vs-standalone
coverage audit, and adds Sayanox regression checks to `test-doc-claims`. Its
implementation/testing status is tracked in [STATUS](STATUS.md); it is not an
implementation of the remaining compiler/runtime/tooling projects below.

## Local increment: validated nested value replacement

`jd_set_raw` replaces an existing dotted-path value after validating both JSON
inputs, preserving the surrounding bytes and exact numeric text. Missing paths
and malformed inputs return an empty string. `jd_delete_raw` removes an
existing non-root value; `jd_object_put_raw` inserts or replaces a member of
an existing object using a JSON-encoded key. `jd_array_insert_raw` inserts at
a validated index in an existing array or appends at its length. Creation of
missing intermediate objects is supported by `jd_object_ensure_raw`; creating
missing arrays or inferring container types was subsequently closed by
`jd_put_raw`: its 133 `show` assertions are frozen in
`selfhost/stdlib_json_put.want` and run on seed-min, gen2 and `native_aot`
through `./sx target test-stdlib-next`. Dot-bearing
keys still require the raw-object APIs. This increment alone is not closure of
R07.

## Local increment: bounded exact decimal arithmetic

`stdlib/decimal.sa` provides a separate string representation with exact
comparison, addition, subtraction, multiplication, rounded division and
half-away rounding for up to 256 digits. Invalid inputs, division by zero and
oversized results are refused. Hand-calculated boundaries and independent Python-decimal vectors
pass
`test-stdlib-next` on seed-min, gen2 and native. This increment is not complete
guarded CI or closure of R07.

## Local increment: exact decimal JSON updates

`stdlib/json_decimal.sa` reads and updates existing JSON numbers using the
bounded exact-decimal representation, preserving other source bytes and
rejecting malformed input, absent/nonnumeric paths and exponent notation.
Its independent boundary oracle runs on seed-min, gen2 and native through
`test-stdlib-next`. This does not close R07 or replace complete guarded CI.

## Local increment: CSV document tables

`stdlib/csv_table.sa` parses and writes multi-row CSV, validates packed frames,
updates cells, filters and projects rows with explicit byte/row/field caps.
The independent boundary and round-trip oracle passes `test-stdlib-next` on
seed-min, gen2 and native. This does not close stdlib depth or replace complete
guarded CI.

## Local increment: bounded CSV queries

`stdlib/csv_query.sa` provides stable joins, distinct, bytewise sorting and
exact decimal sums, means and grouping over CSV tables. Boundary, invalid-input
and cross-backend output oracles run through `test-stdlib-next`. This does not
close stdlib depth or replace complete guarded CI.

## Local R02 increment: whole string equality (2026-12-06)

On i386, AArch64 and RV64IM, a **whole** `==` or `!=` comparison of two
string values is lowered to the existing `string_eq` runtime. String literals,
variables, fields, string calls and `+` chains are supported where that
runtime accepts them. A zero-argument string-returning call also now works as
a direct `string_eq` argument. The fixture is checked against `native_aot`,
including equal strings with distinct storage, and mixed string/number
comparisons are refused. The three ISA gates and `test-fn-budget` passed
locally; see [the gate log](gate-logs/2026-12-06-r02-string-equality.md).
This is a bounded increment, not complete guarded CI or closure of R02. A
follow-up now handles parenthesised integer operands; other expression contexts
and the remaining parity gaps still need implementation.

## Local R02 increment: nested string comparisons (2026-12-06)

A parenthesised whole string comparison is now an integer expression operand on
i386, AArch64 and RV64IM, e.g. `(a == b) + 1`. Two fixtures use the x86-64
`native_aot` output oracle, including an equality used only inside a function
body; they passed locally on all three targets. Two mixed-type refusals and one floating-point refusal were
added. A 915-pair compile sweep found no changes to pre-existing fixtures.
This increment and the prior local R02 work do not complete R02 or guarded CI;
floating-point and unparenthesised comparison contexts remain limited. See
[the gate log](gate-logs/2026-12-06-r02-nested-string-equality.md).

## Local R02 increment: fixed-list aliases and double-list frames (2026-12-06)

Fresh fixed-list aliases share their source storage and static length on all
three native32 ISAs, including chains and recursive locals. i386 double-list
frame allocation was corrected for both fixed and empty-origin lists, preventing
the first element from overwriting a preceding local or parameter. Existing-name
alias collisions and inconsistent double-element inference are refused. A
follow-ups now propagate double kinds backwards and support bounded literal
list growth. Whole-list rebinding remains open. The three ISA gates passed locally; see
[the gate log](gate-logs/2026-12-06-r02-fixed-list-alias.md). This is not R02
completion or full guarded CI.

## Local R02 increment: alias double-kind propagation (2026-12-06)

An i386 list now gets double-width elements when a double is stored or pushed
through any fixed or growable alias, including sibling aliases and chains longer
than the old 64-round limit. Inference runs to convergence and keeps function
scopes separate; conflicts remain refused. AArch64 and RV64IM still refuse
runtime doubles. All three ISA gates passed locally; details and limits are in
[the gate log](gate-logs/2026-12-06-r02-alias-kind-propagation.md). This does
not complete R02 or the remaining language work.

## Local R02 increment: literal list growth and local relocation (2026-12-06)

Nonempty literal lists that are pushed now use a shared growable descriptor,
including pushes through aliases. Frame-local growable storage uses a consistent
ascending layout before and after heap moves, fixing corrupted values after a
seventeenth push; an i386 double descriptor overlap with later locals was also
fixed. The three native ISA gates passed. Existing heap, frame and image-size
limits remain, along with whole-list rebinding and list parameters/results. The
C generators and native AOT differ in evaluation order for side-effecting list
initializer calls; that fixture uses native AOT. Details:
[gate log](gate-logs/2026-12-06-r02-list-growth-local.md). This is not closure
of R02 or guarded CI.

## Local R02 increment: `show` of a whole struct value (2026-11-25)

`tools/native32.sa` now prints a whole struct value bound by a struct literal,
one line per field (`p.x=3`), on i386, AArch64 and RV64IM. The output is built
from two constructs the emitter already had — a string literal for the
`name.field=` label and the existing decimal print — so no new output shape was
invented and a field's value comes from the slot `name.field` already resolved
to. A struct with a **string** field is refused by name rather than flattened,
because a string operand is a pair and one decimal print consumes one scalar; a
field whose inferred kind is unknown is likewise refused by name.

`refuse/struct_whole_value.sa` became the acceptance fixture `struct_show.sa`
with a frozen `.want`, two new refusals were added, and the matrix moved
105 → 106. `test-native32`, `test-native-arm64`, `test-native-riscv64` and
`test-sxisaexec` pass with an independent oracle, deterministic i386 images and
reviewed ARM/RV goldens at 8284 bytes.

**The C lanes now print this form too.** `seed-min`, `gen2`, `native_aot`,
`sxc_native` and the Portable IR VM all emit one `name.field=<value>` line per
numeric field, in declaration order, matching the native32 lanes, so
`struct_show` is a full `verify_six_way` row with the frozen `.want` as the
oracle on every lane. The refusal list shrank by one fixture in the original
native-test matrix: `native_showstruct` moved from the refusal list to the
output-oracle list and is pinned to `q.x=1`.

What stays open in R02: a function returning a struct value is not
implemented on any compiler (field and list-element reads as call
arguments and call results assigned into numeric fields landed
2026-12-23), whole-struct values and whole-struct assignment stay
refused, and there is no format control. String fields landed
2026-11-19/12-03, nested/list struct fields landed 2026-12-22 and struct
call flows landed 2026-12-23 (below). R02 is not closed.

## Local R02 increment: string-field initializer parity (2026-11-19)

The bounded string selector initializer is being extended to gen2 and x86-64;
numeric selector initialization remains refused. Top-level and function-local
oracles and unknown-field, wrong-kind and non-struct controls are in place.
Fresh `true-selfhost`, `gen3`, `test-struct-string`, all three ISA gates,
`test-sxisaexec`, `test-native-sxinfer` and `test-generic-structs` passed.
The independent oracle executes on seed, gen2, native AOT, full native, the
IR VM and all three native32 ISAs; repeatable i386 image size is 8328 bytes
and ARM/RV goldens are checked. Before this increment, fresh local `./sx ci`
passed for the string-index state; this new state needs its own full CI. Full
guarded CI and complete R02 parity remain open.

## Local R02 increment: string-field byte indexes (2026-11-19)

Seed-min and gen2 now support indexed string fields in `show` and `hold` via
the typed postfix parser. A hand-calculated byte oracle, function-local use,
type/unclosed-index refusals, high/low bounds faults and deterministic
i386/AArch64/RV64IM images are checked across the applicable execution lanes. C-emitter nested selectors were
also manually checked, without claiming nested native32 support. The local
bootstrap and dedicated ISA/IR gates passed. This fixes one discrepancy only;
structs and R02 remain incomplete. Before this increment, a fresh local
`./sx ci` passed the full acceptance chain; it is not fresh acceptance for this
new source state and is not guarded remote CI.

## Local R02 increment: bounded string struct fields (2026-11-19)

Native32 struct values now accept string literals and already-bound string
values as fields, next to numeric fields. The inferred kind is consistent across
instances; a string pair has separate global/frame storage. Field reads, show,
copy, `len`, `string_eq`, recursion and the 60-word frame boundary are tested.
String field assignment and computed string initializers remain refused. The
old `struct_string_field` refusal was narrowed to string-as-number misuse after
its initializer became legal; seven additional unsupported/type/arity/frame
refusals run on each ISA.

The independent `struct_string` oracle agrees on seed-min, gen2, native AOT,
full native, the IR VM, i386, AArch64 and RV64IM. Repeated images, a pinned
i386 size and reviewed ARM/RV goldens are gated. `struct_string_frame` tests
20 string fields at the 60-word frame limit on seed and all three native32
ISAs. `struct_string_extra` tests a field selector as a field initializer on
seed and native32; gen2 and x86-64 refused that form at this checkpoint.
The later increment above addresses this initializer form. A later local fix
routes string-field byte indexing through the typed C-emitter path; the updated
independent oracle matches all execution lanes, and wrong-type and unclosed
indices are refused. Nested native32 structs and complete parity remain open.

Fresh local gates passed: `test-struct-string`, `test-native32`,
`test-native-arm64`, `test-native-riscv64` and `test-native-sxdefs`. List and
nested fields, string-field writes, computed field values, struct parameters,
returns, whole values and generics remain open. Complete guarded CI is not
established; R02 is not closed.

## Local R02 increment: numeric struct field-assignment parity (2026-11-19)

The shared x86-64 native emitter accepts `p.field = numeric_expression` for a
bound numeric-struct variable at top level and inside function-local recursive
frames. RHS calls preserve the target pointer across evaluation. Numeric field
writes to parameters, nested targets and nonnumeric fields remain refused;
whole-value, string/list/nested and generic struct parity remains open.

`struct_mutation` and `struct_mutation_scope` have hand-calculated output
oracles and execute on seed-min, gen2, native AOT, full native, the IR VM,
i386, AArch64 and RV64IM. Six malformed/type/unsupported fixtures are refused
by both x86-64 profiles and all three native32 targets. Recursive frames and
the native32 depth-cap fault are exercised. Each ISA image is built twice;
i386 sizes are pinned and new ARM/RV goldens are checked. The dedicated
`test-struct-mutation` requires i386, full native and IR VM execution.

Local gates passed: `test-struct-mutation`, `test-native32`,
`test-native-arm64`, `test-native-riscv64`, `test-native-sxdefs` and
`test-native-sxemit`. A local `./sx ci` run passed `true-selfhost`, `gen3`
and `native-test`, but failed the final published-language contract integrity
check on seven reviewed-source hashes; `tools/native32.sa` was already stale
in the branch base. The affected source pins have been refreshed, but a fresh
chain run is still required. The regenerated native anchor has unchanged size and a
byte-identical source-built compiler2/compiler3 fixed point; the entry and
integrity manifests were refreshed. This does not claim independent bootstrap
trust, completed guarded CI, complete structs or R02 closure.

## Local R02 increment: calls in numeric list elements

The multi-ISA emitter now splits list elements only at top-level commas, so
numeric calls with multiple arguments and nested calls work as list elements,
including in recursive bodies. Quotes and escaped quotes are respected by the
separator scanner. `list_call` has a hand-calculated output oracle, cross-ISA
fixtures and malformed-call refusals; `list_call_strings` tests numeric `len`
expressions containing commas separately because seed-min rejects that form.
This bounded fix does not implement dynamic lists, structs, FP, file APIs or GC,
and does not close R02 or substitute for guarded CI.

## Local R02 increment: checked runtime indices for fixed lists

Fixed numeric list elements now accept runtime expressions, including nested
indices and calls; indices from `-len` through `len - 1` are checked and
negative indices count from the end. Global and recursive frame-local lists
use opposite storage directions. Function-local list names no longer leak
between functions: the previous first-match table silently returned the wrong
length for same-name lists of different sizes. List rebinding/type changes are
refused instead of risking slot corruption. Positive literal out-of-bounds
indices remain compile-time refusals; runtime high and low bounds exit 1.

`list_index` has an independent oracle and cross-backend execution; separate
negative fixtures agree with seed-min and gen2. The x86-64 native AOT and full
native compiler instead fault for negative list indices, so they cannot serve
as an oracle for that case. Existing ISA goldens remain unchanged. This does
at that stage did not implement growing lists, structs, floating-point,
file/runtime APIs or GC. The numeric struct subset below has since been added.
The three native-ISA gates, `test-sxisaexec` and `test-native-sxdefs` passed
locally; complete guarded CI has not been run.

## Local R02 increment: bounded numeric structs

The three-ISA compiler now accepts inline or multiline struct declarations,
fully initialized numeric struct values, numeric field reads and numeric field assignments at top level
and inside recursive functions. Named and positional initializers are supported
separately; all fields are required. A 32-type/32-field cap and the existing
60-word frame cap are enforced. `struct_num` has a hand-calculated oracle and
cross-backend execution; `struct_extra` exercises compound/reordered fields on
the seed and three native32 targets, because gen2/native_aot reject several of
those forms. At that stage numeric field assignments agreed with seed-min and
gen2 but both x86-64 native compilers refused them; the bounded numeric-variable
case is resolved by the later increment above. Twenty-two new malformed, type,
arity, scope and bound refusals run on
each ISA; pre-existing machine-code goldens remain unchanged. The three ISA
gates, `test-sxisaexec`, and `test-native-sxdefs` passed locally. The initial
implementation exceeded native_aot's 64-global limit; packing the declaration
table and scoping instance tags in the existing list table restored the gate.

This was not full struct support: at that stage string/list/nested fields,
typed/generic structs, whole-struct assignment/values and broader semantics
remained open. The bounded string-field increment above has since landed. Full R02 parity, growing lists, FP, file/runtime APIs, GC, and guarded
complete CI remain open.

## Local R02 increment: fixed-list element assignment

The three-ISA compiler now supports `xs[index] = numeric_expression` for its
existing fixed-size numeric lists. Indices are evaluated once, checked before
the store and may be negative or nested; recursive calls keep their local list
storage separate. Literal lists declared in blocks are reinitialized on every
execution, including each loop iteration. High/low out-of-bounds writes exit 1;
malformed targets and nonnumeric values are refused. Five independent-output
fixtures, deterministic images, cross-ISA data comparison, a pinned i386 size,
ARM/RV goldens, C-output/full-native comparisons where applicable, and separate
negative/nested controls cover the change. The bounded native_aot profile
refuses indexed assignment, full native currently rejects negative indices,
and seed/gen2 cannot emit nested-index assignment in the tested form. Existing
ISA goldens remain unchanged. The three ISA gates, `test-sxisaexec`, and
`test-native-sxdefs` passed locally; complete guarded CI has not run.

At that stage this did not implement list growth, empty lists, whole-list reassignment,
aliasing, general structs, floating-point lowering, file/runtime APIs or GC;
R02 remains open.

## Local R02 increment: bounded empty-origin list growth

`hold xs = []` reserves 16 numeric slots and a live length on i386, AArch64
and RV64IM. Both `push(xs, value)` and `xs = push(xs, value)` append once;
`len`, indexed reads and writes use the live length, with negative indices.
Reads and writes beyond the live length exit 1. Declaration
reset in loops, recursive frame isolation, the 16-element boundary, side-effectful
values, deterministic images, cross-ISA data, goldens, seven refusals and
independent oracles are covered. The seventeenth push also exited 1 until
2026-12-05, when a full block moved to twice the size on the 60 KiB concat heap
(4096 32-bit elements in one list). Since 2026-12-08 list growth instead uses
a dedicated 1 MiB `brk` grant (131072 32-bit elements in one list), so the first
block is not the limit and the concat/read heap remains separate. The shared fixture also runs through seed-min,
gen2, native_aot and full x86-64; negative-index cases use seed/gen2 because the
x86-64 compilers fault on them. At that increment this was not general dynamic-list parity: nonempty-literal
`push` landed separately on 2026-12-06, while list parameters/returns,
whole-list values and reclamation of an outgrown block (the heap is a bump
allocator) remain open.
Subsequent dated slices and the PR #151/#152 merges added bounded
numeric/string structs, scalar runtime doubles on all three targets (i386 x87,
AArch64 hardware FP and RV64IM integer-only soft-float), chunked `read_file`
below the 60 KiB concat heap, bounded file/process builtins, 1 MiB list-heap
growth/aliases and broader string expressions. Those labels are not blanket-open
items. The exact current R02 remainder is full double-width behavior for
integer-typed stored/list/call-mixed results and run-time all-integer
expressions on AArch64/RV64IM outside constant folding; double
parameters/results and double lists/indexing on those two targets; files and
lists beyond their fixed heaps; whole-list rebinding and list
parameters/results; struct-typed function returns; native32 collection; and the
remaining x86-64/backend differences. (Double struct fields, whole-list
rebinding and nested/list struct fields landed 2026-12-22; struct call
argument/result flows landed 2026-12-23.)
Fresh complete guarded CI is required for each new slice; R02 is not closed.

## Local increment: missing stdlib batch (2026-12-19)

`stdlib/` gains twelve modules, each with its own `test-stdlib-*` target:
`http_client` (HTTP/1.0 `http_get_response`/`http_post_response` over
`stdlib/net` sockets), `thread` (`thread_spawn`/`thread_join` over `spawn`
handles), `channel` (framed `chan_send`/`chan_recv` over `/bin/cat`),
`process` (`process_spawn`/`process_wait`/`process_kill` via `/bin/sh`),
`signal` (`signal_set`/`signal_ignore` shell-`trap` backends), `sqlite`
(`sqlite_open`/`exec`/`query`/`close` over the optional `sqlite3` CLI),
`image_png` (8-bit RGB/RGBA IHDR + IDAT decode with the new `stdlib/zlib`),
`xml`, `yaml`, `toml` (with a `stdlib/toml_json` JSON bridge), `math_adv`
(complex/matrix/statistics) and `zlib` (RFC1950/1951 inflate + adler32).
Pure modules run three-lane identical on seed-min, gen2 and `native_aot`;
capability modules refuse on seed-min with the unknown-builtin diagnostic and
match gen2/native. Known limits carried forward as open obligations: no
TLS/HTTPS (refused), no in-process threads (spawn-handle concurrency), no
`dlopen` (SQLite needs the `sqlite3` CLI, stubbed when absent), `channel` has
no poll/timeout or partial reads, `process` cannot capture exit statuses of
non-child jobs, and `signal` cannot install process-local C handlers. This
increment does not close R07.

## Work register

| ID | Project and current state | Required completion evidence |
|---|---|---|
| R01 | **Current documentation consistency — current R01 slice** | Keep active guides/register aligned with the native-anchor architecture, restore honest stdlib coverage classification, preserve dated history, and enforce stale-claim/inventory controls plus fresh guarded CI. |
| R02 | **Full native parity — open; many bounded slices landed** | Close the remaining per-backend gaps with independent oracles, execution parity, named refusals, deterministic images and fresh guarded CI. The detailed landed/open ledger below governs; no single slice closes R02. |
| R03 | **Independent bootstrap — externally blocked; recheck harness landed** | Supply and independently review a genuinely independent reference compiler/verifier and provenance, then execute real diverse double-compilation. Fixed points and hashes do not close R03. |
| R04 | **Precise GC and stronger memory contracts — open** | Add precise root/type maps and exact pointer-bearing field contracts while preserving alias/interior-root behavior, cycles, sanitizers and failure bounds. Conservative collectors already exist. |
| R05 | **IDE-complete LSP — open; incremental and multi-buffer slices landed, uniform six-buffer coverage landed 2026-12-25** | Complete compiler-semantic reuse, invalidation and project-scale IDE behavior with UTF-16 framed-session tests, negative controls and resource budgets. |
| R06 | **Language-level modules — open language design** | Specify and implement canonical identities, visibility/exports, qualified binding, caching and cycle policy across functions/types/fields/generics and every promised backend. |
| R07 | **Stdlib depth — open; R07 Stages 1–2 oracle-gated modules landed, plus the 2026-12-19 systems/networking/format batch (12 modules)** | Deepen data/text/decimal/systems coverage with independent positive/negative oracles and backend matrices. All 41 former standalone modules are now wired: each has a `selfhost/stdlib_<name>_test.sa` oracle fixture and a frozen `.want`, and `./sx target test-stdlib-standalone` requires byte-identical seed-min/gen2/native_aot output for all 41 as of 2026-12-29 (inventory 189 maintained / 0 standalone, [STDLIB](STDLIB.md); ledger [R07_CLOSURE](R07_CLOSURE.md) follow-up section). The batch above ships with its own gates; its documented limits (no TLS, spawn-handle threads, optional sqlite3 CLI, no signal handlers) remain open obligations. |
| R08 | **Package transport, key distribution and crypto assurance — open; security review needed** | Define trust-root distribution, rotation/revocation and downgrade policy; test hostile inputs and obtain independent cryptographic/security review beyond the implemented checksum/HMAC/public-key mechanisms. |
| R09 | **Broader platforms and hardware — open; execution environments needed** | Implement promised OS/ABI paths and execute on real OS/CPU environments. Emulators and goldens are not hardware certification. |
| R10 | **Syntax-aware formatter — token mode and linear render landed; parser/Unicode layout open** | Add parser-backed structure and Unicode display-column layout while preserving malformed-source refusals, token/meaning parity, idempotence and performance budgets. |
| R11 | **GitHub language recognition — externally gated** | Establish qualified independent `.sa` adoption, publish a licensed grammar and validate disambiguation/samples before requesting upstream Linguist acceptance. |
| R12 | **Updated public release — pending for post-`v1.0.5` work** | Choose a freshly accepted commit after `v1.0.5` (`2c56a1bacfc9362f83fc82ff332d5214e46f71a1`), run the unchanged gated release path, and verify tested-commit tag identity, assets and exact included features. |
| R13 | **Native backend `\\r` escape divergence — FIXED 2026-10-31** | Retain the shared CR decoding contract and cross-backend refusal/output regression evidence detailed below. |
| R14 | **`concat` data image is not cross-ISA identical — FIXED 2026-11-02** | Retain relative/rebased data references and the cross-ISA image/output checks detailed below; architecture-specific absolute pointers must not leak into shared bytes. |
| R15 | **`sxbuild inventory` counted gitignored default outputs — FIXED 2026-11-02** | Retain generated-artifact classification for all compiler/tool default outputs and the whole-tree inventory controls detailed below. |
| R16 | **AArch64 64-bit add/subtract flags — FIXED 2026-11-01** | Retain N/Z/C/V correctness on 64-bit immediate/register arithmetic and the independent ISA regression controls detailed below. |
| R17 | **Emitted C identifiers — C23-safe mangling landed (2026-12-28)** | Retain `sxgen_` mangling of C-keyword/C23/`main` identifiers and `true`/`false` binder refusal across seed, gen2 and native lanes under both C dialects; see the R17 cell. |
| R18 | **Release publication identity — FIXED 2026-11-04** | Keep every publication path bound to the tested full commit, including existing/moved-tag and dispatch-mismatch refusals and recording-mock evidence. |
| R19 | **Developer loop — REPL, scaffolding, project tests, profiler and bounded debugger landed** | Retain the documented tool/oracle matrix while extending source-level debugging/profiling only with explicit VM/native boundaries and fresh guarded evidence. |
| R20 | **`sxisaexec` AArch64/RV64 coverage — items 1–4 closed; direct RV64 M-extension rows and per-case FP arithmetic rows landed 2026-12-25** | Add independent per-instruction models, single-case probes and named negative-control matrices for the remaining multiply/divide and scalar-FP operations; retain unknown/unallocated-word refusals. |

## Detailed register state and acceptance evidence

Each subsection below preserves the full register cell text from the working
ledger, including superseded measurements alongside their dated corrections.
The summary table above is the navigable index; it does not replace these
exact scope boundaries.

### R01 — preserved register cell

**State at last register edit:** **Current documentation consistency — current increment**

**Required evidence and increment ledger:**

Correct current README/bootstrap/milestone/LSP/start guides; preserve clearly labelled historical records. Actual current-source `test-doc-claims` with stale-command/architecture negative controls, source audit and fresh guarded complete CI. A prose sentinel is not a proof of every documentation claim. **R01 implementation slice (2026-12-12):** native checks now cover README + 52 top-level guides, 42 stale-claim controls, historical/inline marker validity, root-entry registry preflight of 151 documented targets/tools plus example header commands and a real root tool build/refusal control, live migration/manifest counts, the 20-row register, 118-module maintained-vs-standalone stdlib classification, live stdlib definition/oracle counts, comment/prose-aware import classification, substantive LLM fixture/oracle wiring, and the live Linguist census. Exact focused, wrapper, pin, contract and fresh guarded-CI evidence is recorded in [STATUS](STATUS.md); the prose sentinel does not substitute for those runs.

### R02 — preserved register cell

**R01 current-boundary correction (2026-12-12):** the long state/ledger cell
below is chronological. Its early phrases such as “still open: doubles”,
“file/runtime APIs” and “general string expressions” describe the point at
which each slice started, not a blanket statement about 2026-12-12. Use the
current itemized remainder above and [NATIVE32's **Still open**
list](NATIVE32.md) for the open boundary; full parity remains open.

**Current R02 boundary (2026-12-08):** The strict Native32 compiler has a
bounded scalar runtime-FP subset on i386 (x87), AArch64 (hardware FP) and
RV64IM (integer-only software-FP helper). Its 14 positive runtime-FP fixtures
and separate `fp_stored`/`fp_reassign` oracle cases check arithmetic,
comparisons/conditions, stored values, selected double parameter/result call
shapes, `chr`, `exit`, `numstr` and the second `concat` operand against C-lane
oracles. This is not general double parity: the composite `fp_expr.sa`/
`fp_cmp.sa` programs, double-valued indices and double-element lists
(including growth, aliases and indexed stores) are supported on all three
targets since 2026-12-21, but combinations such as `len(<double>)` and
`string_eq(<double>, ...)` remain refused (the C lanes refuse them too, so
parity already holds there); double struct fields landed 2026-12-22 and FP
terms inside logic chains landed 2026-12-28. The 2026-12-08 integer-width extension also preserves the
C lanes' double result on all three targets for no-call scalar arithmetic used
directly by `show`/numeric conditions, scalar holds/reassignment, and eligible
arithmetic-only `make` results consumed as a whole-call `show` or top-level
scalar store/assignment, and since 2026-12-22 top-level call-site forms that
consume the call as an FP operand (`show f() + 1`, `hold y = f() * 2`, a
top-level assignment, a `when`/`while` condition; `fp_call_width.sa`). What
remains 32-bit: bare-name/literal/comparison list elements, and
recursive/mutually recursive call sites whose reaching call follows a
pending non-literal operand (a name-, string- or call-valued prefix,
other than a parameter the direct recursive call passes back unchanged
at its own position or a variable bound once to a numeric literal).
The list heap is bounded at
131072 32-bit elements per list; whole-list rebinding, list parameters/results,
broader aggregate/runtime parity and native32 GC remain open. Implemented
file/process APIs are bounded slices, not full runtime parity. R02 remains
open; see [NATIVE32](NATIVE32.md) and the dated
[integer-width gate log](gate-logs/2026-12-08-r02-runtime-int-width.md).

**State at last register edit:** **Full native parity — open implementation project; string-value copy landed 2026-10-31, `string_eq` landed 2026-11-01, general string expressions and `chr(<integer expression>)` in every `chr` position landed 2026-11-02, bounded numeric user functions landed 2026-11-02, calls between functions landed 2026-11-02 (acyclic call graph at that step; the cycle refusal is superseded), and a call as an operand of any integer expression landed 2026-11-03 (bounded recursion with per-depth frames landed 2026-11-07; string parameters and string-valued functions landed 2026-11-13; whole-struct `show` on all six lanes landed 2026-11-28; still open: **doubles** (on i386: *shown* at run time through an emitted `%g` routine, *stored* in an 8-byte variable slot, *reassigned*, *crossed over a call boundary* as a parameter or a `-> num` result, *computed with* (`+ - * / %`, the six comparisons, parentheses, a prefix minus, mixed with 32-bit integers converted by `fild`), *collected into a list* (8-byte elements) and *used in a `&&`/`||` chain*; a variable assigned a double anywhere in its scope is a double from its declaration; `&&`/`||` work in a condition and as a value on all three targets; AArch64/RV64IM fold a literal-only expression and refuse every run-time double by name; an integer literal of 2^31 or more is a double value on every target since 2026-12-04, folded when it is constant -- an expression, a comparison, a `when`/`while` condition or a `&&`/`||` chain over literals -- and a named refusal where it is a run-time double on a target without an x87 unit); still open: integer width outside the direct-expression and show-only make-return slices (`show` and numeric `when`/`while` on i386 use x87 for no-call run-time `+ - * / %`; a no-call arithmetic `give` from an otherwise-integer `make` uses the double return ABI only when every call site consumes the whole call in `show`; `fp_int_width.sa` checks `square(46341)` and the direct product against the C lane; AArch64/RV64IM retain the documented 32-bit run-time wrap; integer-typed stores/list elements, call-mixed arithmetic, and make results consumed outside direct `show` remain on the prior 32-bit path, while already-double slots retain the existing x87 path; all three targets print the 32-bit value they have with the C lanes' `%g` spelling since 2026-12-03), a run-time double on AArch64/RV64IM, a list larger than the list heap allows (131072 32-bit elements in one list, since 2026-12-08, when the heap became one 1 MiB `brk` grant; it was 4096 on the 60 KiB concat heap from 2026-12-05), the runtime API beyond `exit(n)`, the two file builtins, `arg_count`/`arg` and `getenv` (all landed, the process surface on 2026-12-08), leaving GC)**

**Required evidence and increment ledger:** Start with bounded numeric user functions in `native32`, then aggregates/general strings, FP lowering, file/runtime APIs and GC. Each stage needs independent output oracles, cross-backend execution, deterministic images, type/arity/unsupported-form refusals, recursion/stack/cap tests where applicable, and complete guarded CI. ARM/RV emulator FP/syscalls alone do not close compiler lowering. Do not label one bounded function slice full parity. **Landed:** `hold b = a` / `b = a` copy a string variable's `(pointer, length)` pair on i386/AArch64/RV64IM, with a six-way parity fixture, cross-ISA data comparison, reviewed goldens and three new refusals. **Landed 2026-11-01:** `string_eq(A, B)` compiles to one shared comparison routine per image (length test, then a byte loop) returning 0/1, works in `when`/`while` conditions and composes with numeric operators, with its own six-way fixture, cross-ISA data comparison, reviewed goldens and four new refusals (matrix 22). Adding it exposed and fixed a real AArch64 emulator defect (64-bit add/subtract never set N/Z/C/V). **Landed 2026-11-01 (second step):** `chr(X)` builds a one-byte string from an integer literal or a numeric variable in the three whole-value positions (`hold s = chr(X)`, `s = chr(X)`, `show chr(X)`), with the C backend's low-byte rule, `chr(0)` as empty text, per-occurrence data cells, six-way parity and four more refusals (matrix 26). That step also moved the text segment to two pages (the `streq` image had consumed the first page exactly, leaving zero code bytes) and widened the emulator's image window to `0x400000..0x424000`. **Landed 2026-11-02 (third step):** `chr(X)` now also lowers as one whole argument of `concat`, `string_eq` and `len` (`concat(chr(a), \"x\")`, `concat(chr(a), chr(b))`, `string_eq(chr(65), s)`, `string_eq(chr(a), chr(b))`, `len(chr(65))`) by hoisting the existing cell/`udiv`/`cell + 1 - length` sequence into a hidden `(pointer, length)` slot before the existing push paths run, with five more refusals (matrix 26 -> 31; the old `concat_call` refusal became a legal program and was removed). Fixture `chr_nested.sa` (hold, assign and `when`-condition forms) runs on all six execution paths with reviewed AArch64/RV64IM goldens; its data segment is pinned by size rather than byte equality because a `concat` literal still stores an arch-specific pointer in the data image (R14). **Landed 2026-11-02 (fourth step):** the integer expression emitter became one function (`emit_expression`), and `chr(<expression>)` now works in *every* position `chr` is accepted: `concat`, `string_eq` on either side and `len(chr(...))` find the matching parenthesis (`paren_close`), render the inner tokens (`tok_range_text`) and compile them (`emit_chr_expr_slot` into the shared `chr_acc_slot`). Matrix 39 -> 40 (two now-legal programs deleted, three refusals added), fixture `chr_expr.sa` extended to 18 lines / i386 8515 bytes on all six execution paths. `chr` as an operand of anything else and `concat` inside another expression still have no lowering. **Landed 2026-11-07 (step 11): bounded recursion with per-depth frames.** Every `make` invocation now owns a frame: the caller pushes the arguments and pops them after the return, the callee saves the caller's frame base in its frame, records the new base in one data word, zero-fills its locals and bumps a shared depth word, and the epilogue restores the stack pointer, the frame base and the return address before decrementing depth. Frame slots are addressed as `base + disp` through that data word, so no register is dedicated. Self and mutual recursion compile, capped at 64 live frames; the 65th call jumps to a shared overflow stub that exits 1 with no output. The old acyclic-call-graph check and its three refusal fixtures are gone, replaced by three bound refusals (more than 60 local words in one frame, more than 8 declarations, more than 6 parameters; matrix stays 52). New fixtures: `recursion` (six execution paths, reviewed AArch64/RV64IM goldens) and `fn_depth_cap` (exit 1 and an empty output file on i386/AArch64/RV64IM). `fn` and `recursion` are now in `test-sxisaexec`'s six-way list. A real RV64 encoder defect was found by the new fixture: the prologue stored `ra` at displacement 8 while the epilogue reloaded displacement 0 and never restored `ra` at all, so the first body-to-body call returned through an uninitialised word; the prologue now stores `ra` at 0 and the epilogue reloads it. The old build fails `test-sxisaexec` on `fn`; the current one passes. **Landed 2026-11-13 (step 12): string parameters and string-valued functions.** A parameter may be `name: str` and a body may return `-> str`, including a mixed `num, str, num` list. A pair occupies two pushed words against a num's one, so every parameter displacement is computed from pushed-word widths; the caller pushes length-first so the pointer sits lower, and because a 64-bit push is 16 bytes while a pair's fields are 4, the prologue copies each string argument into a compact local pair rather than reading it in place. A `-> str` body publishes one shared absolute pair that the caller copies out before any other call can run, which is what makes `f(g(x))` and recursion sound with a single slot. Accepted: `show f()`, `hold s = f()`, `s = f()`, `len(f())`, either concat operand, a str argument, `give f()`. New fixtures `strfn`, `strrec` and `strarity` agree byte-for-byte on all seven distinct execution paths across the two ISA gates (seed-min, gen2, native_aot/x86-64, the IR virtual machine, i386, AArch64, RV64IM) with reviewed ARM64/RV64 goldens and pinned i386 sizes; `str_depth_cap` shows the 64-frame cap still exits 1 with no output when frames carry pairs. Two old refusals (`fn_str_param`, `fn_string_return`) became legal programs and were deleted, their forms moved into `strfn`; 13 type refusals were added, so the matrix is 52 -> 64. Every pre-existing arm64/riscv64 golden and all eleven pinned i386 sizes are unchanged. Three real defects were found by this work: a `-> str` call used as a numeric operand was silently accepted and pushed a pointer as a number; a literal bound as an argument or returned from a body lacked the trailing newline `show` writes, printing one byte of garbage; and the result copy used the frame-store path for an absolute destination inside a body, which lost every nested and recursive result. Aggregates, FP, file/runtime APIs and GC remain open, so R02 stays open. **Landed 2026-11-17 (step 13): string equality over string expressions.** A `string_eq` argument no longer has to be one token: the emitter finds the matching `)` of an argument that opens a multi-token string expression and accepts `concat(<operand>, <operand>)` and a `-> str` call on either side, alongside the existing `chr(<expr>)` form. A `concat` argument materializes its pair in the data segment and pushes `(pointer, length)` exactly like the `chr` path, so nested `concat`, `chr` operands and empty operands share one argument shape; a `-> str` call reuses its result pair. Literal arguments are now pooled by the ordinal counted from the expression text, so a literal that follows an argument carrying its own literals indexes the right entry (this was wrong before any argument could hold a literal). New fixture `streq_expr` agrees on the six execution paths (i386 8664 bytes, reviewed AArch64/RV64IM goldens, output compared with the x86-64 native AOT lane); the refusal matrix stays 64 — `refuse/concat_streq_arg.sa` became a legal program and was deleted, its form moved into the fixture, and `refuse/streq_in_body.sa` was added. The same work found and closed a **silent miscompile**: a `string_eq` inside a `make` body left its call site unpatched — the shared routine is placed after the main program while the bodies are emitted after it, and the sites are patched when the routine is placed — so a body comparison printed the two operand lengths instead of 0/1 (no fixture used that form). It was first a refusal on all three targets. **Landed 2026-11-17 (step 14): string equality inside `make` bodies.** The link order is fixed instead: the shared comparison routine keeps its place (behind a jump after the main program) but its call sites are patched after the bodies are walked, and a program whose only comparisons are in bodies places the routine after the bodies behind a jump over the exit sequence. Body comparisons with `concat(...)`/`-> str` arguments, a body local built by `concat`, `when`/`while` conditions in a body and a recursive body comparing at its base case all answer 0/1 on i386, AArch64 and RV64IM, matching the x86-64 native AOT lane. No pinned image moved: every pre-existing fixture keeps its exact i386 size and reviewed AArch64/RV64IM golden. The new `streq_body` fixture (i386 8361 bytes, arch-neutral data image) is the only one whose routine is reachable only from a body, and the refusal matrix is 64 -> 63 because `refuse/streq_in_body.sa` became a legal program and was deleted. **Landed 2026-11-17 (step 15): numeric list literals.** `hold xs = [7, 8, 9]` stores the elements in the data segment at compile time (Sayanox has no element assignment, so the declaration emits no code), `xs[<integer literal>]` lowers to one variable load at `base + 4*index`, and `len(xs)` pushes the element count as an immediate. Indices are compile-time checked, so an index past the end is a refusal and a runtime index is refused (a list is a fixed set of words here). Empty lists, non-integer elements, whole-list values and list literals inside a `make` body are refused with their own diagnostics. New fixture `list_num` agrees on the six execution paths (i386 8272 bytes, reviewed AArch64/RV64IM goldens, arch-neutral data image, output equal to the x86-64 native AOT lane); `refuse/list.sa` became legal and was replaced by `refuse/list_dynamic_index.sa` and `refuse/list_index_past_end.sa`, so the matrix stays 64. **Landed 2026-11-17 (step 16): list literals inside `make` bodies.** The step-15 slice is no longer top-level only: a body list reserves frame words growing downward from the reserved slot and stores each element at run time with the existing push-immediate/store-variable pair, a read is `slot - 4*index`, `len` stays compile-time, and two lists in one body plus a recursive body sharing a list are covered by the new `list_body` fixture (i386 8244 bytes, reviewed AArch64/RV64IM goldens, arch-neutral data image, output equal to the x86-64 native AOT lane; refusal matrix stays 64). **Landed 2026-11-17 (step 17): signed list elements.** A negative element is parsed explicitly (`-` plus digits, never through the numeric token reader, which treats a sign ambiguously) and stored as its 32-bit two's complement word in the data segment or, inside a body, through the push-immediate/store-variable pair, so signs survive in frame lists too; the new `list_neg` fixture (mixed signs, a large negative, arithmetic in both orders, `len`, a conditional and two body lists) agrees on the six execution paths (i386 8276 bytes, reviewed AArch64/RV64IM goldens, arch-neutral data image, output equal to the x86-64 native AOT lane) and the matrix stays 64. **Landed 2026-11-17 (step 18): literal-or-expression list elements.** An element that is not an integer literal is compiled as an integer expression where the list is declared and stored through the same slot path, so `[n, n + 1, n * 2]` works in a body and `[k, k * k, k - 10]` at top level (literals keep the data-word/immediate fast path and the data image stays zero-initialized and arch-neutral); the new `list_expr` fixture (two parameter-built body lists, a negative computed element, a variable-built top-level list, `len`) agrees on the six execution paths (i386 8252 bytes, reviewed AArch64/RV64IM goldens, arch-neutral data image, output equal to the x86-64 native AOT lane) and the matrix stays 64. Structs, growing/dynamic lists, FP expressions and file APIs remain open, so R02 stays open. **R02 remaining plan (ordered, each stage keeps the same evidence bar).** (1) *Structs*: extend the bounded numeric-field slice to other field types, whole-struct assignment/values, nesting, generics and remaining cross-backend differences. (2) *Growing/dynamic lists*: a runtime length word, allocation/growth and alias policy; fixed-size lists now have checked indexing and element writes on all three ISAs, but cannot grow. (3) *FP expressions*: `/` and fractional literals need a double representation, per-ISA encoding (x87/SSE2, `fdiv`, RV64 `fdiv.d`) **and** a double formatter for `show`, because today the print path is integer-only; the emulator already executes the S/D subset (`test-sxisaexec` proves it), so the compiler lowering is the open part. (4) ~~*File APIs*~~ **Landed 2026-11-28 (whole-struct `show`, list aliasing):** `show <name>` prints one `name.field=<value>` line per numeric field, in declaration order, on all six execution paths, with the frozen `struct_show.want` as the oracle and `struct_show` promoted from `verify_native_only_list` to `verify_six_way`; the C lanes find field kinds through env tag 7 keyed by the struct TYPE name (digits: 0 number, 1 string, `2:<Type>` nested, 3 list), a non-numeric field is refused **by name**, and a struct returned by a call is refused because it has no field lvalues. That step also retired one original native-test refusal (`native_showstruct` moved to the output-oracle list, 12 -> 11 refusals, 21 -> 22 oracles) and added `verify_c_lane_refusal`, because nothing pinned the C-lane refusal text: a mutant that accepted a string field passed the whole `test-sxisaexec` suite. **Landed 2026-11-29 (list aliasing):** `hold alias = xs` where `xs` is a growable list binds the new name to the same element slots and the same length word instead of being refused as "a whole list is not a value", matching the C lanes, which alias rather than deep-copy; a push through either name is visible through the other, the 16-element cap and its `list_grow_capacity` refusal are shared, and a fixed (literal) list is refused by name because it has no length word to share. `refuse/list_grow_alias.sa` became legal and was deleted, so the matrix is 105. The `list_grow` fixture now fills the shared allocation to the cap through both names, which is what makes a wrong-length-word alias fail; the two pinned goldens were regenerated and the i386 size moved 8296 -> 8300 for the added print site. **Still a divergence, not closed:** native32 caps a growable list at 16 elements and exits 1 on the 17th push, while the C lanes reallocate and keep growing — that is the remaining `dynamic/growing lists` gap. **Landed 2026-11-23 (step 17) for the two builtins**: `read_file` and `write_file` lower to the target's own `openat`/`read`/`write`/`close` sequence behind one lazily reserved 4129-byte data block, with `file_io.want` as the independent oracle, reviewed AArch64 and RV64IM goldens, a pinned i386 image size and two refusals. A variable path, a numeric text, appending and a read longer than 4096 bytes are outside the slice, so the stage is closed for what the dialect exposes and not for a general file API. String list elements are **not** a gap: every published backend refuses them (*list elements must be numbers*). **Landed 2026-12-03 (concat as general string operand):** `concat(a,b)` is now a general `str` value on i386/AArch64/RV64IM: accepted as a `hold`/`=` value, as a `-> str` argument and `give` value, as the `write_file` text operand, and inside `len(...)`/`string_eq(...)` compositions, with no new refusal. New fixture `concat_general.sa` (10 lines, `leftright!` etc.) is a six-way parity row with deterministic 8617-byte i386 image and reviewed AArch64/RV64IM goldens; `file_io.sa` already covers `write_file(..., concat(s,"!"))`. Variable-path file I/O remains the next slice, not this one. **Landed 2026-12-03 (http_get):** `http_get("http://a.b.c.d:port/path")` lowers to the target's own socket ABI (i386 `socketcall`, AArch64/RV64IM direct syscalls) with pooled request + sockaddr, one 8192-byte recv buffer shared with the file builtins, header stripped at CRLF CRLF, empty string on any syscall failure. Fixture `http_get.sa` is deterministic 16582 bytes (all three ISAs) with reviewed AArch64/RV64IM goldens; on i386 it hits loopback `127.0.0.1:18080/hello.txt` → `hello world` (11) and `127.0.0.1:18081` → empty (0). **Landed 2026-12-03 (reassigning a double):** `hold a = 1.5` then `a = 0.125` or `a = b` (both doubles) now works on i386 — static or frame-local, literal or alias — with a kind-aware store that writes both words at `slot`/`slot+4`; AArch64/RV64IM still refuse any stored double by name. New fixture `fp_reassign.sa` is deterministic 8464-byte i386 (all three encoders, same 11-line oracle) and the old `refuse/fp_double_rebind.sa` was deleted (matrix 106 -> 105). **Landed 2026-12-03 (a double as a parameter or a return value):** a `num` parameter is an 8-byte double when any call site passes a double-valued argument and a `-> num` result is one when any `give` produces one; every other site is converted with x87 `fild`, so one function has one calling shape. The kinds come from a whole-program scan that runs before emission (`dbl_infer`), which is why `outer(inner(1.5))` makes `outer`'s `n` a double parameter and why the order of the sites does not matter; a `str` parameter is never re-kinded, so a double result passed to it stays a refusal. The pair is pushed high word first and copied into a compact local pair by the same prologue a `str` parameter uses, and a double-returning body publishes its `(low, high)` pair in the shared return slot the caller copies out immediately, so `f(g(x))` and recursion are sound. Six forms are refused by name rather than truncated: a double parameter in arithmetic, a double result as an integer operand, a string argument for a double parameter, a `-> str` make giving a double, a double result assigned to an integer variable, and a double result passed to a `str` parameter (matrix 105 -> 111). AArch64/RV64IM refuse a double parameter or result by name, naming the function or parameter. New fixtures `fp_call.sa` (8610-byte i386) and `fp_call_prop.sa` (8440-byte i386) are deterministic, their oracles come from the C lane, and all three ISA gates pass. Three real defects were found and fixed on the way: `str_call_index` accepted any non-zero result kind, so a double-returning call was routed through the string result paths and read a wild pointer; `arg_token_text` rebuilt a fractional-literal argument as `d1.5`, which the tokenizer then read as a struct field; and the frame/absolute test in `materialize_dbl_value` was inverted, so `give <double parameter>` loaded the frame slot as an absolute address. Process control remains the only open runtime API gap. **Landed 2026-12-03 (doubles as a number; `&&`/`||` on all three targets):** on i386 a double can now be computed with and compared (`+ - * / %`, the six comparisons, parentheses, a prefix minus, any mix of double literals, stored doubles, double parameters and results, double list elements and 32-bit integers), the 8-byte pair result can be shown, held, assigned, passed, returned, compared or used as an index, and a variable assigned a double anywhere in its scope is a double from its declaration. `%` follows the C lanes' `sx_mod` (truncating division, remainder of the dividend's sign, both operands truncated to 64-bit integers for a double `%`) and a zero divisor, integer or double, exits 1 with no output on all three targets. A list of doubles gives every element 8 bytes (literal, computed element, `push` into a growable list, indexed store, alias of a growable list, double index truncated toward zero). `&&` and `||` work in a condition and as a value on i386/AArch64/RV64IM, left to right, short-circuiting, `&&` binding tighter, answer 0 or 1. Fixtures `fp_expr.sa` (9886-byte i386), `fp_cmp.sa` (9220), `fp_list.sa` (9270), `fp_mod_zero.sa` (8418), `logic.sa` (8353, all three targets), `logic_value.sa` (8244, all three) and `mod_zero.sa` (8248, all three), oracles from the C lane except `logic_value.want` (`native_aot`, because the seed profile has no value-position chain); the AArch64/RV64IM images run under `sxisaexec`. Refusal matrix 111 -> 104 on every target plus 6 in `refuse_no_x87/` (AArch64/RV64IM only); six AArch64/RV64IM goldens (`expr`, `flow`, `fp_show`) regenerated for the `%` zero-divisor check. Three real defects were found by running the new fixtures under the emulator: the AArch64 `||` branch was encoded as `b.ne +8` instead of `b.ne +4`, the RV64IM zero-divisor branch targeted the `jal` after the stub, and the AArch64 `cbz` form is not decoded by `tools/sxisaexec.sa`. **Still divergent:** an integer computed at run time from integers wraps at 32 bits, and a double literal past 15 significant digits or 22 decimal places is refused. See [the gate log](gate-logs/2026-12-03-r02-doubles-complete.md). **Landed 2026-12-03 (decimal literals of any length; exact `%g`):** a decimal literal of any length is converted to the correctly rounded double the C lanes' `strtod` returns (exact big-integer comparison past 15 significant digits or 22 decimal places, ties to even), on all three targets for a folded expression and on i386 for a run-time value, and the i386 `%g` routine was replaced by a 1707-byte one that formats from the IEEE bits, so subnormals and half-to-even ties match the C lanes. Fixtures `long_literal.sa` (8565-byte i386, all three targets) and `long_literal_runtime.sa` (9020-byte i386), C-lane oracles; the i386 pins of the fixtures that carry the routine moved with its size (`fp_show` 8434 -> 8560) and no other image changed (753-pair sweep: 21 differences, all intended). See [the gate log](gate-logs/2026-12-03-r02-long-literals.md). **Landed 2026-12-03 (a run-time integer prints with the C lanes' spelling):** an integer printed at run time is now spelled like the C lanes spell a number -- `printf(\"%g\")` of its double value -- on i386/AArch64/RV64IM: plain digits below 1000000, six significant digits rounded to nearest with ties to even and an `e+XX` exponent from 1000000 up (`1000000` -> `1e+06`, `1234567` -> `1.23457e+06`, `9999995` -> `1e+07`, `-2147483648` -> `-2.14748e+09`). The signed-decimal routine was replaced by a 319-byte one on i386 (5 fixups), 128 words on AArch64 and 145 words on RV64IM, checked on 4111 values per target against a model that matches `printf(\"%g\", (double)i)` exactly. New fixture `int_g_print.sa` (8308 bytes on all three targets, oracle from the C lane); no other image changed size or output. See [the gate log](gate-logs/2026-12-03-r02-int-g-print.md). **Landed 2026-12-03 (process control and a variable file path):** `exit(n)` terminates the image with the status of any integer expression (a call's result included) on all three targets, and `read_file` / `write_file` accept any string value as their path -- a variable, a `concat(...)`, a `chr(...)` or a `-> str` call is copied at run time into a 1024-byte scratch and NUL-terminated there, while a literal keeps its pooled NUL and a numeric path is refused. Fixtures `exit_code.sa` (status 3) and `exit_code_var.sa` (status 5), oracle `native_aot`, and `file_io_var.sa` (13704-byte i386), oracle the C lane; all three run on i386 and under `sxisaexec`. Refusal matrix 104 -> 105 (`refuse/io_dynamic_path.sa` became legal and was deleted; `io_num_path` and `io_num_path_var` replaced it). No pre-existing image moved. See [the gate log](gate-logs/2026-12-03-r02-exit-varpath-io.md). **Landed 2026-12-03 (calls as concat operands; string struct fields take any string value):** a user call is now an operand of `concat` in every position a `concat` is accepted (`show`, `hold`, `=`, `give`, a `str` argument, `len(...)`, either `string_eq` argument), and a `-> num` call inside `chr(...)` likewise; a string struct field takes any string value in its initializer and in `p.text = <string value>`, with a number refused, and a field selector is a `concat` operand like a variable. Fixtures `concat_call.sa` (8613-byte i386), `concat_call_chr.sa` (8464) and `struct_string_assign.sa` (8484), C-lane oracles, executed on i386 and under `sxisaexec`. `len_refuse/concat_call.sa`, `struct_string_refuse/computed_string.sa` and `struct_string_refuse/string_write.sa` became legal and were deleted (those matrices 17 -> 16 and 9 -> 7; the main matrix stays 105). No pre-existing image moved (747-pair sweep: 12 differences, all intended). See [the gate log](gate-logs/2026-12-03-r02-concat-calls-string-fields.md). **Landed 2026-12-04 (an integer literal of 2^31 or more; a double is never a string or a struct field):** a literal of 2^31 or more is a double value on i386/AArch64/RV64IM, as in the C lanes, which keep every number as a double: `hold m = 3000000000` then `show m` prints `3e+09`, `show 3000000000 * 2` prints `6e+09`, and `show 2147483648` prints the same `2.14748e+09` as `show 2147483647`. The value is built from the literal's own text and never passes through a 32-bit integer, and every constant over such literals folds on all three targets -- an arithmetic expression, a comparison, a `when`/`while` condition and a `&&`/`||` chain with `&&` binding tighter -- so the two targets without an x87 unit answer them as i386 does; a run-time value is evaluated on i386 and refused by name on the other two. Fixtures `big_literal.sa` (8366 bytes on all three targets, 30 output lines, every one a constant) and `big_literal_runtime.sa` (8960 bytes on i386, 16 output lines), oracles from the C lane. The same work closed nine silent wrong answers on i386, where a double was taken for a string or stored in a one-word slot: a numeric struct field initialized from a decimal literal, from a double variable or by assignment; a string struct field assigned a double variable; a double variable passed to a `str` parameter, given by a `-> str` make or used as a `concat` operand; and a variable re-declared across the two 8-byte kinds in either direction. Each is a named refusal now, on all three targets, with one negative control per site, so the refusal matrix is 105 -> 114. 789-pair sweep against the previous tool: 19 differences, all eleven new fixtures. See [the gate log](gate-logs/2026-12-04-r02-big-literals.md). **Landed 2026-12-04 (`numstr`):** `numstr(<number>)` answers the `%g` spelling of a number as a string value on i386/AArch64/RV64IM, as the two full C lanes do (the seed profile still has none): `show numstr(42)` -> `42`, `show numstr(1000000)` -> `1e+06`, `show concat(\"x\", numstr(99))` -> `x99`, and the result is an ordinary (pointer, length) pair, so `hold`/`=`, `len`, either `string_eq` argument, either `concat` operand, a `str` argument, a `-> str` `give`, a string struct field and a file path all accept one. An integer is formatted by a text routine the image carries (311 bytes on i386, 136 words on AArch64, 608 bytes on RV64IM), placed with the other late routines and reached by patched calls, so no entry point moves and no other image changes; a double argument goes through the i386 dtoa routine and its line is copied into the site's own buffer at once, and AArch64/RV64IM refuse it by name. Fixtures `numstr.sa` (9289 bytes on all three targets, 49 output lines, cross-ISA data equality) and `numstr_dbl.sa` (9679 bytes on i386, 17 output lines), gen2 C-lane oracles. Refusal matrix 114 -> 121 plus `numstr_double` in `refuse_no_x87/` (6 -> 7). 819-pair sweep against the previous tool: 43 differences -- the ten new fixtures (28 pairs) and two diagnostic texts that now name `numstr` (15 pairs). A number as the *first* `concat` operand is still refused, as the C lanes refuse it; the second position takes one since 2026-12-05. See [the gate log](gate-logs/2026-12-04-r02-numstr.md). **Landed 2026-12-05 (`exit(<double>)`):** a double status is truncated toward zero, the way the C lanes truncate it (`sx_exit` is `exit((int)(long)v)`): `exit(1.5)` -> 1, `exit(0 - 2.9)` -> 254, `exit(3000000000 + 0.5)` -> 0. A literal-only status folds on every target; one computed at run time from a variable, a call or a list element needs the x87 unit, so i386 answers it and AArch64/RV64IM refuse it by name. This closed a silent wrong answer: a fractional literal used to be read as the high word of its IEEE pattern, so `exit(1.5)` exited 0 and `exit(2.9)` exited 51. Fixtures `exit_double.sa` (1), `exit_double_neg.sa` (254), `exit_double_big.sa` (0) and `exit_double_cmp.sa` (1) on all three targets, `exit_double_runtime.sa` (4) on i386; `refuse_no_x87/` 7 -> 8. See [the gate log](gate-logs/2026-12-05-r02-exit-double.md). **Landed 2026-12-05 (a number as the second `concat` operand):** the C lanes' `sx_cat` macro converts only its second argument, so `concat(\"x\", n)` prints `x5` there and a number in the first position is a C compile error; native32 refused both and now accepts the second in every position a `concat` is accepted -- `show`, `hold`, `=`, either `string_eq` argument, `len(...)`, a `-> str` `give`, a string struct field in its initializer and in an assignment, and nested. A literal-only operand is folded to the `%g` text at compile time on every target; a run-time integer goes through the same text routine `numstr(n)` uses; a double computed at run time needs the x87 unit, so i386 answers `concat(\"x\", n + 1.5)` -> `x4.5` and AArch64/RV64IM refuse it by name. Fixtures `concat_num.sa` (8649 bytes), `concat_num_field.sa` (8778) and `concat_num_const.sa` (8545) on all three targets with cross-ISA data equality, `refuse_no_x87/concat_num_double.sa` on i386; `refuse/` stays 121 and `refuse_no_x87/` is 8 -> 9. 846-pair sweep against the previous tool: 12 differences, all four new fixtures. See [the gate log](gate-logs/2026-12-05-r02-concat-number.md). **Landed 2026-12-05 (a double in an integer position, pinned):** the positions that turn a double into an integer already followed the C lanes on i386, but no fixture asserted it. Five fixtures in `refuse_no_x87/` (9 -> 14) now pin them with the gen2 C lane as the oracle and the other two targets refusing by name: an index (list read, list assignment, string byte; truncated toward zero, a negative index normalised from the end afterwards), the argument of `chr` (truncated toward zero, so `chr(65.5)` is `A` and `chr(0.5)` is empty), a condition (true when the value is not zero, so `0.0` and `0 - 0.0` are false), a stored double in a condition, and a numeric variable assigned a double (an 8-byte slot from that point, so it prints `1.5` and its arithmetic runs on the x87 stack). The compiler did not change in this step. See [the gate log](gate-logs/2026-12-05-r02-double-contexts.md). **Landed 2026-12-05 (string `+`):** `a + b` joins two strings on i386/AArch64/RV64IM, as it does in the C lanes, in every position a `concat` is accepted -- `show`, `hold`, `=`, a `-> str` `give`, a `str` argument, a `str` parameter of the two file builtins, either `string_eq` argument, `len(...)`, a `concat` operand and a string struct field in its initializer and in an assignment. An operand is a string literal, a string variable, a string struct field, a whole `chr(...)`, `concat(...)` or `numstr(...)` call, a call of a declared `-> str` make, or a parenthesised string expression; a chain is left-associative. The chain is rewritten into the `concat` calls it means before the position is lowered, so no runtime path is new. A string and a number stay a refusal on every target, and so does an indexed string and any other operator between two strings. The refusal matrix is 121 -> 127 (`refuse/strvalue.sa` and `refuse/concat_expression.sa` became supported programs) and the `len` matrix is 16 -> 15. Seven fixtures on all three targets with cross-ISA data equality, gen2 C-lane oracles and a `native_aot` oracle for the parenthesised forms; 897-pair sweep against the previous tool: 21 differences, the seven new fixtures and nothing else. At that step `==` between two strings was still refused; whole string `==` and `!=` landed in the 2026-12-06 local increment above. See [the gate log](gate-logs/2026-12-05-r02-string-plus.md). **Landed 2026-12-08 (process control: `arg_count`/`arg`, `getenv`):** the three process-surface builtins lower on i386/AArch64/RV64IM -- `arg_count()` answers the entry `argc`, `arg(i)` answers `argv[i]` as a string value with the shared empty cell for an out-of-range index, and `getenv(name)` takes any string value and publishes the bytes after `=` or the empty cell when absent. The entry stack pointer is captured into a hidden data word before anything is pushed and every target reads `argc`, argv and envp back from that word rather than the live stack pointer, which closed a real RV64IM fault (the second `arg(...)` of `string_eq(arg(0), arg(0))` computed its base from a `sp` holding the first argument's pending value-stack pushes and dereferenced address 0) and a latent wrong length (the measure loop counted from the index, so a non-zero index would have published index + length). On the ELF64 lanes `sxisaexec` builds the kernel-style `[argc][argv...][NULL][envp...][NULL]` stack before entry; i386 reads the real kernel stack. An image that names none of the three allocates no capture word, no empty cell and no heap. Fixtures `process_arg.sa` and `process_nest.sa` answer the same bytes on the x86-64 lane, i386, AArch64 and RV64IM; seed-min has no `arg`/`getenv`, so the row is a four-lane oracle rather than a six-way row. See [the gate log](gate-logs/2026-12-08-r02-process-control.md). **Landed 2026-12-08 (second step): `run_command` and `spawn`.** The last two process-surface builtins lower on i386/AArch64/RV64IM with the C lanes' semantics: `run_command(cmd)` runs `/bin/sh -c cmd` and publishes the exit status as a number (`show run_command("exit 3")` -> `3`, `-1` when the shell cannot start), stdout/stderr inherited; `spawn(path)` starts a program with no arguments over two pipes and returns a handle in 1-8, `child_send`/`child_recv`/`child_line`/`child_close` answer `0`/`""`/`""`/`-1` for a dead or never-spawned handle, and the 8-slot table refuses a ninth live child. The ELF64 lanes run the children under `sxisaexec`'s single shared ring and single child slot, with a file slot that stays distinct from a closed descriptor. This step also fixed three RV64IM encoding sites (`OP`/`OP-32` immediates and one `LUI`/`ADDIW` pair), the AArch64 spawn return word, 21 AArch64 `LDR`/`STR` word displacements in the spawn/child routines, and the emulator's `SRLI`/`SRAI` decode and `ANDS` flag writeback. **Landed 2026-12-08 (third step): `read_file` reads a file of any length below the heap.** The builtin used to perform one bounded 4096-byte read, so a longer file lost its tail and a file of exactly 4096 bytes had no terminator byte left. It now reads the descriptor to EOF in 4096-byte chunks written straight into the concat bump heap, so the result is an ordinary heap span that survives the call and a second read does not overwrite the first; a file larger than the 60 KiB heap exits 1 with no output exactly like an oversized `concat`. The read loop keeps its destination, its running count and its chunk in registers the accumulator never uses (i386 `esi`/`edi`/`ebp`, AArch64 `x13`/`x12`/`x14`, RV64IM `t3`/`t4`/`t5`) and the walk that stops at the first NUL and leaves the newline runs over the finished span, so the terminator bytes never touch the heap. An image that reads a file now reserves the heap even when it never concatenates. Fixture `read_big.sa` (5001-byte data file, length plus the bytes at offsets 0, 5, 4095, 4096, 4999 and 5000) answers the same seven values on the x86-64 lane, i386, AArch64 and RV64IM; the `file_io` AArch64/RV64IM goldens were regenerated for the new reader and every i386 image size is unchanged. Five real encoding defects were found and fixed on the way: an i386 `jl` emitted as `mov gs,(%eax)` (one byte short, so the whole routine shifted), two missing i386 SIB bytes, an AArch64 load that read `[x0]` instead of `[x13]`, three AArch64 publishes that read the block's own buffer instead of the heap pointer, and an RV64IM cursor word that stored the length instead of pointer plus length. See [the gate log](gate-logs/2026-12-08-r02-read-file-length.md). Four-lane verification (x86-64, i386, AArch64, RV64IM): `file_io`/`file_io_var` byte-identical to the C oracle (one value per line, ending `13`, `0`, `0`), `spm` printing `1` then `0`, and `sp3` (n=6) printing `1`, `1`, `r=[hello` + one newline + `]`, `0`, `0`, `-1` on every lane, all exit 0. See [the gate log](gate-logs/2026-12-08-r02-run-command-spawn.md). **Landed 2026-12-19 (runtime-FP composites and double-valued indices on AArch64/RV64IM):** the 64-bit targets map four text pages (`0x400000..0x404000`, data at `0x404000`), so `fp_expr.sa` and `fp_cmp.sa` build on all three targets with the runtime-FP oracle (C lane + emulated run; i386 sizes 10012/9346 unchanged) and a double-valued index (list read, list assignment, string byte) lowers everywhere -- x87 `fistp` on i386, `fcvtzs` on AArch64, soft-float helper op 14 on RV64IM -- truncated toward zero with a negative index normalised from the end. `fp_double_index.sa` moved from `refuse_no_x87/` to the all-target runtime-FP set (`refuse_no_x87/` nine -> eight, sxaudit pins updated); `fp_list.sa`/`fp_list_grow.sa` stay refused by name on AArch64/RV64IM. All reviewed AArch64/RV64IM goldens were regenerated for the new data base (each image exactly +8192 bytes) and every pinned i386 size is unchanged. See [the gate log](gate-logs/2026-12-19-r02-fp-composites.md). **Landed 2026-12-21 (double-element lists on all three targets):** the push, growth, indexed-store and literal paths for 8-byte list elements now lower on AArch64/RV64IM -- `emit_checked_index` kinds 5/6 add the eight-byte stride (a descending negation first for frame-local lists, mirroring the i386 SIB), the read/store copies move both words through `w1`/`a1`, and the RV64 growth routine keeps the element size across the allocator call in a widened 32-byte frame so the move copies every byte. The four `arch != 0` double-list refusals are gone: `fp_list`/`fp_list_grow` join the runtime-FP oracle on every target, the eight `refuse_no_x87/` controls and `big_literal_runtime` build and run everywhere against their C-lane oracles, and `fp_double_list.want` (1.5) was added. `refuse/` stays 144 and `refuse_no_x87/` goes from eight refusals to eight positive controls. See [the gate log](gate-logs/2026-12-21-r02-double-lists.md). **Landed 2026-12-22 (double struct fields):** a struct field holds a double in its initializer (literal or double variable), by assignment (a field on its one word upgrades to the 8-byte pair; a later integer converts to `(value, 0)`), in a field read (`show p.x`, `p.x + p.y` via the runtime-FP path) and in whole-struct `show p` (`p.x=1.5`). The field's pair lives in its own slot like a string field's and the name table records the double kind, so reads take the runtime-FP path. The three `struct_double_field*` controls moved from `refuse/` (144 -> 141) to the runtime-FP oracle with gen2 C-lane wants (`1.5`, `1.5`, `1.5|2`), i386 sizes 8476/8476/8484, seed/gen2/native C lanes agreeing. `len(<double>)`, `string_eq(<double>, ...)` and a string field assigned a double stay named refusals (the C lanes' `sx_len`/`sx_eq` are type errors on a double). Three defects were found on the way: the first act number tried (34) was already the `numstr` bind handler, an integer assigned to a double field left the previous high word behind, and `materialize_dbl_value`'s bare-name shape rejected the dot in `p.x`. See [the gate log](gate-logs/2026-12-22-r02-double-struct-fields.md). **Landed 2026-12-22 (whole-list rebinding):** an assignment to an existing list name matches the C lanes' pointer copy -- `b = a` shares a's descriptor (fixed sources share element slots and constant length), `b = [..]`/`b = []` re-point b at a fresh growable literal, in a body as well as at top level, and a read compiled before the rebinding keeps the old storage because the name table re-points in source order. A double list carries its kind both ways (`db = da`). The growth pre-scan follows `b = a` as an alias (a literal behind a grows when pushed through b) and the double-kind fixed point retypes both names. A non-list value, a redeclaration and a `hold` changing a scalar to a list stay refused. Two fixtures: `list_rebind` (i386 8784, cross-ISA data compared) and `list_rebind_double` (runtime-FP oracle, i386 8824), both answering the gen2 C lane on all three targets with the seed lane agreeing. Two defects found: bare helper calls violate the "hold call results first" rule (the first build failed with a scope error), and both whole-program pre-scans initially missed assignment edges, so an in-body push through a rebound fixed list hit "push requires a descriptor-backed list" and `db = da` refused a kind match. See [the gate log](gate-logs/2026-12-22-r02-list-rebind.md). **Landed 2026-12-22 (integer-width call-site forms):** the guarded make-return rule accepts a top-level arithmetic/comparison expression that consumes the call as an FP operand -- `show f() + 1`, `hold y = f() * 2`, a top-level `y = f() + 3`, a top-level `when`/`while` condition -- so a make with a no-call arithmetic `give` returns the double ABI when every other site is a whole-call `show` or top-level store, and the site lowers through the target runtime-FP evaluator. New fixture `fp_call_width.sa` (C-lane oracle, runtime-FP family on all three targets) holds the task forms plus the `twice` block moved out of `fp_expr.sa`, whose widened `twice` sites pushed that composite past the i386 two-page code budget; `fp_expr`'s i386 pin is 9948 (was 10012). Calls nested in another call's arguments or a group, logic chains, in-body arithmetic call sites, multi-call lines, `exit(...)`/`push(...)` contexts, integer-list elements and call-mixed `give`s keep the integer result kind (`fp_int_width_scope.sa` still pins them); the refusal matrix stays 141. See [the gate log](gate-logs/2026-12-22-r02-int-width-call-sites.md). **Landed 2026-12-22 (nested/list struct fields):** a struct field holds a nested struct value (`B { A { 2 } }`, positional and named, top level and in a body; the nested initializer runs the same routine under the full `name.field` key, so chained reads `b.inner.n` and a string field inside a nested value work) or a fixed list literal (`P { 1, [4, 5, 6] }`, `xs: [9, 10]`, element block in fresh storage under `name.field`, so `p.xs[i]` and `len(p.xs)` take the existing list paths). `list_element_end` now tracks braces so a nested value's inner commas never split the outer field list. Two fixtures (`struct_nested` i386 8555, `struct_list_field` i386 8268) answer their frozen `.want` on all six execution paths with reviewed AArch64/RV64IM goldens; the two whole-struct-show refusals are pinned on the C lanes with the same wording. Refusal matrix 141 -> 149: `refuse/struct_nested_value.sa` became a legal program and was deleted (its form moved into `struct_nested.sa`), nine refusals added (show of a nested/list field, nested/list field assignment, chained assignment, whole nested value, struct variable as a field value, empty list field, push through a field). Whole struct values, whole-struct assignment and struct call results remain open. See [the gate log](gate-logs/2026-12-22-r02-struct-nested-list-fields.md). **Landed 2026-12-23 (struct calls):** field reads and list-element reads work as call arguments (`add(b.n, 1)`, `add(p.a, 2)`, `add(b.m, p.a)`, `add(p.xs[1], 5)`, `add(bb.inner.n, 3)`) and a call result assigns into a numeric field with a call, expression or name on the right (`b.n = add(40, 2)`, `b.m = 6 + 1`, `b.m = c`) on all four compilers and all three native32 targets. New fixture `struct_call` (i386 8284, reviewed AArch64/RV64IM goldens) answers its frozen `.want` on all six execution paths; `native_aot` refuses a list-element argument in a `hold` right-hand side, so element reads stay inside `show`. A struct variable in an arithmetic or argument expression now reports `struct variable 'b' cannot be used in an arithmetic expression; read a field instead` instead of the wrong `unknown name 'b'`. Refusal matrix 149 -> 152: a whole struct as a call argument and a field read on a function result are refused by every compiler (seed-min `call argument type mismatch` / `field selector requires a struct`, native_aot `takes numbers` / `cannot access a field of a a number`, gen2's C fails to compile, native32 with the messages above -- no compiler gives a function result a struct type, so `give A { ... }` stays unimplemented everywhere), and an element write through a list field is accepted by gen2 and seed-min but refused by native_aot and native32 (documented divergence). See [the gate log](gate-logs/2026-12-23-r02-struct-calls.md). **Landed 2026-12-24 (list-valued functions: give/hold/len over `-> list` calls):** a `-> list` body publishes one shared `(base, length, cap)` triple from every give shape -- a literal (`give [4, 5]`), a body local (`give x`, including one grown by `push`), a `list` parameter (republishing the caller's block) and a nested `-> list` call (`give lit()`, `give f(…)`) -- with an early give inside a `when` branch; the caller binds it with `hold a = f(…)` / `a = f(…)` and the ordinary index and `len` paths read the bound name, including `len(f(…))` evaluated directly. A frame-resident block is copied into the heap through the shared growth routine (capacity set equal to length so the first request always copies) before the triple is published, so a frame base never escapes the call; double-element lists keep their 8-byte stride through every path, including a double literal local and a double list passed as an argument. Two new fixtures: `list_give` (i386 8608) and `list_give_call` (i386 8540), each answering its frozen `.want` on i386, AArch64, RV64IM (emulated), the gen2 C lane and native AOT, with byte-identical cross-ISA data images and repeatable encodes. Refusal matrix 152 -> 154: `refuse/listcall_show.sa` (`show f(…)` for a `-> list` call, also `show <list name>`) and `refuse/list_give_program.sa` (giving a program-level list out of a body) -- the program-level diagnostic is chosen by consulting the main program's listname snapshot, because the body walk swaps in a scope where only the body's own names exist. Four i386-only defects were found and fixed on the way: a give that stored the descriptor's frame slot *number* instead of its runtime address as the block pointer (every copy read a bogus absolute address), an act-38 pop/store order that dropped the length word, `len(<list call>)` loading the triple without pushing it (so `show len(f())` popped a stale stack word), and a body give of a growable local publishing its frame base directly instead of forcing the heap copy. See [the gate log](gate-logs/2026-12-24-r02-list-call-give.md). **Landed 2026-12-28 (FP terms in logic chains):** a `&&`/`||` term may be a double value (true when nonzero), a comparison over double arithmetic, a double list element, a double struct field, a double parameter or a call result, on i386, AArch64 and RV64IM alike -- `emit_chain_term` routes FP terms through `emit_fp_expression` (value terms as `!= 0.0`) so chains keep their short-circuit jumps and the answer stays 0/1. Probing found the support already present end to end on all three targets (including short-circuited `d / 0.0` terms, which are never evaluated); this slice pins it instead of changing the emitter: new fixture `fp_logic` (i386 9116, reviewed AArch64/RV64IM goldens, cross-ISA data compare, native_aot oracle because the seed profile has no value-position chain) joins the logic family in `test-sxisaexec`, and two refusals (`fp_logic_string`, `fp_logic_len_double`; matrix 154 -> 156) pin the string-term and `len(<double>)` boundaries. One divergence was found and left documented, not fixed here: a parenthesised chain used as an operand (`(a && b) + 1`) compiles on native32 but is refused by the native_aot frontend (`expected )`). See [the gate log](gate-logs/2026-12-28-r02-fp-logic-chains.md).
**Landed 2026-12-28 (integer-width call-mixed give):** a `give` mixing run-time arithmetic with depth-0 numeric calls (`len`/`string_eq` or a numeric/double make) returns the double ABI when the callee chain cannot re-enter the giving body (`fn_reaches` over the static call graph; FP operand pairs are per-site absolute slots, so only a re-entrant chain could overwrite a pending operand) and every call site passes the guarded rule. New fixture `fp_int_width_call_give` (i386 8572; arm64 22868, rv64 25256; C-lane oracle through the store checker on all three targets) checks `n * n + identity(n)` in both operand orders at whole-call `show` and top-level store sites; `fp_int_width_scope` shrank to pin only integer-list elements (i386 8240). `list_body` (`pick`), `list_index` (`choose`) and the budget chains `chain2`/`chain3`/`chain8` widened with the rule -- i386 pins 8500 -> 8544 and 8564 -> 8596, AArch64/RV64IM goldens regenerated, the three chains exempted from raw cross-ISA data compare in the budget gate (helper-load headers instead), outputs unchanged; `concat_len`, the recursive fixtures, `struct_string_frame` (string-field reads trip the existing string-value guard) and both `@budget` refusal fixtures verified unchanged. Nested/grouped and cyclic mixed gives, field-reading mixed gives, in-body arithmetic call sites, multi-call lines and integer-list elements stay 32-bit; refusal matrix stays 156. See [the gate log](gate-logs/2026-12-28-r02-int-width-call-give.md).
**Landed 2026-12-28 (integer-width arithmetic list elements):** one guarded run-time arithmetic element (`dbl_elem_wide` -- an arithmetic operator, no comparison token, and the scalar rule's `needs_fp_arith` guards: no call, no logic, no string value, no multi/nested comparison) widens the whole named list literal to a double list on i386/AArch64/RV64IM at top level and in a body, and a literal argument of that shape widens the callee's list parameter in `dbl_scan_calls`; `emit_list_arg_literal` takes the same trigger for its local element size. Elements and values stored into an already-double list are evaluated operand-wise by the target FP evaluator (`dbl_elem_fp_ok`: arithmetic present, still no comparison/logic/string) at every store site -- named literal, literal argument, `push`, indexed assignment -- so `a * b` keeps the C lane's double value instead of wrapping through a 32-bit intermediate, beside a decimal element in either order. New fixture `fp_int_width_list` (i386 9104; arm64 22868, rv64 25256; C-lane oracle through the store checker on all three targets, including indexed assignment and `push` of a product into a double list); `fp_int_width_scope` shrank to the bare-name/literal boundary (i386 8492; arm64 22868, rv64 25256). `list_expr` (i386 8876), `list_fixed_alias` (8652) and `list_literal_grow_reset` (8713) widened with the rule -- pins and the `list_expr` AArch64/RV64IM goldens refreshed, the latter two exempted from raw cross-ISA data compare beside `list_literal_grow` (deterministic image, header and output oracle still checked), outputs unchanged. Bare-name, literal, call and comparison elements, struct-field lists and push-grown (`[]` then `push`) lists stay 32-bit; refusal matrix stays 156. See [the gate log](gate-logs/2026-12-28-r02-int-width-list-elements.md).
**Landed 2026-12-28 (integer-width in-body and multi-call sites):** the call-site eligibility rule (`dbl_call_uses_show_or_top_level_store`) accepts FP-operand consumption inside a body -- `show`, `hold`, assignment, `when`/`while` conditions, the last also inside a logic chain (`dbl_cond_operand_ok` splits at depth-0 `&&`/`||` and requires the operand shape in every calling term) -- several calls of the same make on one line (`dbl_fp_arith_operand_all`: every call at bracket depth 0 joined by an arithmetic/comparison operator, replacing the old one-call-per-line rejection), and a `give` handing the call on. In-body FP-operand sites require `fn_reaches(callee, containing body) == 0` (a pending static operand pair must not be overwritten by a re-entrant evaluation of the same site); whole-call in-body stores copy the result out first and need no guard, which widens recursive helpers whose sites are whole-call holds. New fixture `fp_int_width_body_calls` (i386 8892; arm64 22868, rv64 25256; C-lane oracle through the store checker on all three targets) checks in-body show/hold/assignment/whole-hold, a logic-chain body condition, call-mixed and double-call gives, top-level multi-call lines with same- and other-make calls, and a top-level logic-chain condition; `fp_int_width_scope` grew pins for a recursive arithmetic give (`grow`, wraps) and a mutually recursive chain whose callee reaches the host body (`host`/`callee`, wraps; i386 8500). `list_set`'s `change` (8268 -> 8540), `list_grow_local`'s `collect` (8258 -> 8530) and `list_grow_extra`'s `visit` widened with the rule -- pins and the `list_set`/`list_grow_extra` AArch64/RV64IM goldens refreshed, `list_set` and `list_grow_local` exempted from raw cross-ISA data compare (helper-load/deterministic/output checks remain), outputs unchanged; the budget chains and `fp_call_width` verified unchanged. Nested/grouped calls joined the widened shapes on 2026-12-28 (next entry); recursive/mutually recursive sites and mixed gives reading a struct field stay 32-bit; refusal matrix stays 156. See [the gate log](gate-logs/2026-12-28-r02-int-width-body-calls.md).
**Landed 2026-12-28 (integer-width nested/grouped sites, call elements and value chains):** the eligibility rule accepts a widened make's result inside a group (`(f() + 1) * 2`, `(f())`), another call's arguments (`g(f() + 1)` -- the fixed-point parameter marking gives the outer parameter the double kind, so argument conversion agrees with the C lanes), list-literal elements (named, in-body, and literal arguments -- the scan's double-list trigger already sees double-returning calls via `dbl_expr_is_double`), struct initializers (direct and nested fields, top level and in-body), and logic chains in value position (`dbl_value_operand_ok`). The one new scanner, `dbl_fp_arith_operand_inner`, requires every call of the make to sit outside an **index** bracket: a `[` only opens an index bracket when the previous significant character ends an operand (name, `)`, `]`), so literal brackets in elements and arguments do not reject, while `xs[f()]` keeps the integer kind. In-body sites keep the `fn_reaches` guard, and storing sites (hold/assignment/give/elements) inside a body with an unguarded call-mixed give (`body_has_bad_mixed_give` -- such a body publishes integer results the emitter cannot convert from) keep the callee integer; `show` sites there stay safe. New fixture `fp_int_width_nested_calls` (i386 9040; arm64 22868, rv64 25256; C-lane oracle through the store checker on all three targets); `fp_int_width_scope` grew the index-consumption pin (i386 8512). Ripples: `fn` (8597 -> 9169; `add`/`twice`/`inc` widen through nested/grouped/argument sites -- budget pre-existing pin updated too, goldens regenerated) and `concat_call_chr` (8464 -> 8660; `step` widens through chr-nested sites, joined the runtime-FP fixture family, goldens regenerated), outputs unchanged; `list_call` verified unchanged (`add` stays integer because `recur`'s body has a recursive mixed give). Nested-list literals stay refused; refusal matrix stays 156. See [the gate log](gate-logs/2026-12-28-r02-int-width-nested-calls.md). **Landed 2026-12-28 (integer-width push-grown lists, push/set call sites and grouped mixed gives):** a push of a guarded run-time arithmetic value -- or of a whole call / arithmetic over a call -- into an otherwise-plain list marks the whole list double at scan time (`dbl_push_value_ok`, the same trigger shapes literal elements use), and the growth initializer reserves the 8-byte element path for it. The call-site eligibility rule accepts a widened make consumed by `push(xs, ...)` or by an element assignment `xs[i] = ...` (whole-call stores need no re-entrancy guard; operand shapes keep the `fn_reaches` guard, and storing sites keep the `home_bad` guard), so the callee takes the double result kind and both store sites evaluate a whole double call through the pair path (`dbl_call_value` beside the existing FP-walk/arithmetic routes in `emit_list_append` and `emit_list_set`). `dbl_mixed_give_ok` now stacks bracket kinds instead of demanding depth 0: a call inside a plain group publishes double (`give (big(n) + 1) * 2`), while a call inside another call's arguments or an index bracket still refuses, as do recursive grouped gives. New fixture `fp_int_width_push` (i386 9160; arm64 22868, rv64 25256; C-lane oracle through the store checker on all three targets) covers an arithmetic push-grown list, whole-call and arithmetic pushes, element assignment of a call, a grouped mixed give, and a struct-field-reading mixed give. Ripples: `list_grow` (8316 -> 8848; arithmetic pushes widen its lists -- pins updated, AArch64/RV64IM goldens regenerated, joined the runtime-FP fixture family beside `list_set`), `list_literal_grow_order` (8342 -> 8714; `value` widened through its push site -- pin updated, cross-ISA data compare exempted beside `string_compare_nested`), and `list_grow_extra` (AArch64/RV64IM goldens regenerated; `twice` widened through the push in `visit`), outputs unchanged. Recursive/mutually recursive sites, index consumption, `exit(...)` contexts, bare-name/literal/comparison elements and struct-field lists stay 32-bit; refusal matrix stays 156. See [the gate log](gate-logs/2026-12-28-r02-int-width-push.md). **Landed 2026-12-28 (integer-width index consumption, nested mixed gives, recursive first-operand sites and exit contexts):** `dbl_fp_arith_operand_inner` no longer rejects a call inside an index bracket -- every index emission already FP-evaluates a double index text and truncates it (`emit_index_expression`, the same path a double variable index takes), so `xs[f(n) % 4]`, a condition index and a string index all keep the double kind. `dbl_mixed_give_ok` drops its bracket-kind rejection entirely: a call-mixed give may nest the call in another call's arguments (`give wrap(big(n)) + 1` -- the argument converts through the fixed-point parameter kinds) or in an index (`give xs[big(n) % 4] + 1`); the one remaining give guard is re-entrancy. That guard becomes `dbl_reach_first_ok`, shared by the mixed-give rule and every eligibility site: a chain that reaches the containing body is safe when its reaching call is the single first operand token (nothing is pending while it runs, and its result is copied out of the shared return pair only after it returns), so first-operand recursive (`give rec(n - 1) * 2`) and mutually recursive gives publish double, while the same call behind a pending operand (`give 2 * rec(n - 1)`, `hold y = 46341 * callee(n)`) stays integer. An `exit(...)` argument consumes the call like a double index (the exit emission already truncates the FP walk), with no `home_bad` guard -- the value never reaches a give. New fixtures `fp_int_width_index_calls` (i386 9035; arm64 22868, rv64 25256; C-lane oracle through the store checker on all three targets) and `fp_int_width_exit` (status oracle: an exit-only make truncates to status 25); `fp_int_width_scope` shrank to the non-first recursive pins (i386 8500). Ripple: `list_index` (8596 -> 8652; `idxfn` widens through `xs[idxfn(0)]` -- pin updated, AArch64/RV64IM goldens regenerated), outputs unchanged. Bare-name/literal/comparison elements, struct-field lists and non-first recursive sites stay 32-bit; refusal matrix stays 156. See [the gate log](gate-logs/2026-12-28-r02-int-width-index-calls.md). **Landed 2026-12-28 (integer-width literal-prefix recursive sites and struct-field lists):** `dbl_reach_first_ok` also accepts a reaching call whose only preceding operands are number literals (`give 2 * rec(n - 1)`, a literal-prefixed mutual give): a re-entrant evaluation rewrites those pending slots with the identical bits, so the values the outer activation resumes with are unchanged, while a name/string/call prefix still materializes a value the nested evaluation may change and keeps the integer kind. A struct's direct list field widens the same way a named list does: the scan (`dbl_scan_structlist`) marks `name.field` double when an element carries a double trigger (decimal, guarded run-time arithmetic, a widened call -- the named-literal shapes), positionally or by name, and `emit_struct_value` stores 8-byte elements through the pair path at top level and in a frame (frame pairs descend exactly like a named double literal's), so decimal struct lists compile and widened-call elements stop refusing; `text_has_dbl_name` learned the dotted `p.xs[i]` read so mixed gives over a widened field publish double instead of refusing. New fixtures `fp_int_width_struct_list` (i386 8712; arm64 22868, rv64 25256; C-lane oracle -- the seed_min frontend refuses arithmetic over a struct-field read, so the fixture shows elements one by one) and a literal-prefix recursive pin in `fp_int_width_index_calls` (i386 9079); `fp_int_width_scope` pins the name-prefix recursive forms and a nested struct's list field (i386 8516). Ripple: `struct_list_field` (8268 -> 8572; its in-body `[v, v + 1]` field widens -- pin updated, AArch64/RV64IM goldens regenerated), output unchanged. Bare-name/literal/comparison elements, nested struct-field lists and non-literal-prefix recursive sites stay 32-bit; refusal matrix stays 156. See [the gate log](gate-logs/2026-12-28-r02-int-width-struct-lists.md). **Landed 2026-12-31 (integer-width nested struct-field lists and invariant-parameter recursive sites):** the struct-list scan walks nested struct literals (`dbl_scan_struct_expr` recurses under the full dotted prefix), so a list field at any depth widens under its `a.b.xs` key exactly like a direct field -- decimal, arithmetic and call elements at top level and in a frame, and `text_has_dbl_name`'s dotted read now accumulates the whole path. The re-entrancy guard also accepts a bare parameter operand before a DIRECT recursive call when the call passes that parameter back unchanged at its own position (`give k * rec(k, n - 1)`): the parameter value is read from the activation's own frame and every nested activation receives the identical bits, so the pending slot is rewritten unchanged (`dbl_pend_ok`/`dbl_call_arg_ok` check the argument text and that no argument re-enters the host); a parameter passed changed (`rec(k + 1, ...)`) or prefixed on a mutually recursive call keeps the integer kind. New pins: nested forms (positional/named/three-deep/in-body/mixed-give) in `fp_int_width_struct_list` (i386 8988), an invariant-parameter pin in `fp_int_width_index_calls` (i386 9119), and the changed-argument/mutual-parameter boundary pins in `fp_int_width_scope` (i386 8500; the nested-field pin moved to the struct-list fixture as it now widens). Bare-name/literal/comparison elements and the remaining recursive prefixes stay 32-bit; refusal matrix stays 156. See [the gate log](gate-logs/2026-12-31-r02-int-width-nested-params.md). **Landed 2026-12-31 (integer-width held-literal recursive prefixes):** the re-entrancy guard also accepts a held variable bound once by a top-level `hold k = <number literal>` and never assigned anywhere in the body (`dbl_held_literal` proves it from the body text): every activation materializes the identical literal bits, so a reaching recursive or mutually recursive call behind it publishes double exactly like a literal prefix. A computed hold (`hold k = 46341 + 0`) or a reassigned one keeps the integer kind (both pinned in `fp_int_width_scope`, whose earlier literal-hold pins moved here as they now widen). New fixture `fp_int_width_held_literal` (i386 8632; arm64 22868, rv64 25256; C-lane oracle) covers a direct recursive, a mutually recursive and a decimal held-literal prefix. Cross-scope reads stay refused in both lanes (probed: the C lane refuses them too). Bare-name/literal/comparison elements and the remaining recursive prefixes stay 32-bit; refusal matrix stays 156. See [the gate log](gate-logs/2026-12-31-r02-int-width-held-literal.md). **Landed 2027-01-01 (whole-list rebinding):** reassigning a list variable to a fresh literal re-kinds it by the new literal's elements -- the C lanes' whole-program inference that native32 previously refused with the 32-bit-word message. The scan (`dbl_scan_scope`) marks a whole-list rebinding double when any element carries a double trigger (decimal literal or guarded wide arithmetic), the emission decimal refusal now fires only for unmarked lists, and pushes after the rebind take the double path through the existing `!` kind entries; an integer rebind stays integer, a kind change in either direction follows the new literal, and an empty rebind followed by a double push widens at the push. Probed forms: top-level and in-body decimal rebinds, wide-arithmetic rebinds, integer rebinds, push-after-rebind, alias-visible rebinds, empty-then-push, and string-list rebinds (refused by both lanes). New fixture `fp_int_width_rebind` (i386 9556; arm64 22868, rv64 25256; C-lane oracle through the store checker on all three targets). Bare-name/literal/comparison elements and the remaining recursive prefixes stay 32-bit; refusal matrix stays 156. See [the gate log](gate-logs/2027-01-01-r02-rebinding-struct-returns.md). **Landed 2027-01-01 (struct-typed returns):** a make may declare `-> P` for a struct type with at most 6 fields and give a variable built by a P literal; the giving side publishes the field words into one shared return area (address in `fn_names` under `$retstruct`, allocated once per program) and the caller copies them into its own binding at once -- numeric fields one word, string/double fields their pairs -- so the held result is an ordinary struct variable (field assignment after return works). The kind mask (2 bits per field) is packed into `fn_retstr` as `10 + ti*4096 + mask` by the scan (`dbl_struct_ret_mask`, mirroring the emitter's field tests -- `expr_fp_walk` for doubles, the literal/`chr(...)`/`-> str` call/string-parameter/local-string-hold checks for strings) from the body's first struct give, and `emit_struct_give` re-verifies the actual bindings at every give: give sites disagreeing on a field kind refuse (the C lane accepts them -- a documented refusal divergence, never a miscompile), as do a wrong-typed or non-struct give, a direct literal give, and a nested-struct or list field at the give. `mk(...).field` reads stay refused in both lanes. Declaring the return type needs the struct registry first, so `lift_structs` now runs before `lift_functions` (declaration lines are blanked either way; all existing size pins held). New fixture `struct_return` (i386 8826; arm64 22868, rv64 25256; C-lane oracle) covers numeric/double/string fields (including a string field from a parameter through a local hold and from a local literal hold), a struct result re-wrapped by another struct-returning make, and multi-give bodies. Bug-hunt probes also matched a recursive struct-returning make and a give inside a loop; a make declared before its struct type compiles here where the C lane refuses (an accepted-more divergence). Struct copy assignment (`hold q = r`) remained refused by native32 at that point (pre-existing; the C lane accepts it -- lifted by the next slice), and a recursive pending-operand field evaluation still shares the deferred absolute-slot spill boundary. Refusal matrix stays 156. See [the gate log](gate-logs/2027-01-01-r02-rebinding-struct-returns.md). **Landed 2027-01-01 (struct copy and assignment):** `hold q = r` copies a struct value field by field into fresh destination storage (`emit_struct_copy`): numeric fields one word, string/double fields their pairs into a fresh pair slot, nested struct fields recursively, and a list field aliasing the source's element block plus its double marking, exactly as the C lanes share it; extracting a nested field (`hold h = b.inner`) copies the same way, which retired the `struct_nested_whole_value` refusal fixture. `q = r` between two variables of the same struct type copies into the existing slots (`emit_struct_assign`, recursive for nested fields); a different type refuses in both lanes. An assignment whose type has a list field refuses by name in native32 -- the append-only name tables (first-match `slot_of`) cannot reseat the destination's element block as the C lanes' alias does -- pinned by the replacement refusal fixture `struct_assign_list_field`, so the matrix stays 156 (one fixture legalized, one added). Copied values give from struct-returning makes like literal-built ones. Deep field assignment (`r.inner.n = v`) and list-field element assignment (`r.xs[i] = v`) stay refused as before (a recorded native_aot-common-denominator boundary, verified unchanged on unmodified main). New fixtures `struct_copy` (i386 8603; arm64 22868, rv64 25256) and `struct_copy_return` (i386 8404; arm64 16596, rv64 16596), both C-lane-oracle checked on all three targets; the two are separate files because the seed lane refuses the combined source (a struct-returning make followed by an inline list in a nested literal). Refusal matrix stays 156. See [the gate log](gate-logs/2027-01-01-r02-struct-copy.md). **Landed 2027-01-01 (recursive pending-operand soundness):** a recursive double give behind a pending operand printed garbage instead of refusing -- the scan kept the make on the integer shape, but the bare decimal base give published half a double pair through the integer emitter (which pushes a double as two words), and the FP evaluator's static pending slots carry the mirror re-entrancy hazard. Emission now refuses both shapes by name: a bare double give in an integer-shaped make (every give in one make publishes one shape), and, in `emit_fp_arith`, any expression with an operand pending across a call that re-enters the emitting body (the scan's `dbl_reach_first_ok` predicate applied at emission too). Sound forms keep working and are pinned by `fp_recursive_first` (i386 8576; arm64 22868, rv64 25256): call-first (`give rec(n - 1) * n`), an invariant parameter passed back unchanged (`give m * rec(n - 1, m)`), and literal-constant prefixes. Mutually recursive and group-pending forms refuse likewise (probed); sibling bare-double contexts (hold, call argument, condition, index, assignment) already matched the C lane. Refusal matrix 156 -> 157 (`fp_recursive_pending_give`). See [the gate log](gate-logs/2027-01-01-r02-recursive-pending-guard.md). **Landed 2027-01-01 (wide struct returns):** the struct-return field cap lifts from 6 to 12: the kind-mask packing in `fn_retstr` widens from stride 4096 to 2^24 (24 bits = 12 fields at 2 bits each), at both pack sites and all three decode sites, and the header refusal now names the 12-field limit. Probed first: the C lanes accept 7, 8, 12 and 13 fields alike, while non-return wide values (a 12-field literal, copy, field assignment) already matched before the change -- only the return packing was narrow. New fixture `struct_return_wide` (i386 8865; arm64 22868, rv64 25256) covers 7 numeric fields, 12 mixed-kind fields (numeric, double and string at every position class) and a wide result consumed inside a body; existing `struct_return`/`struct_copy`/`struct_copy_return` images are byte-identical (the packing is compile-time only). Thirteen fields refuse by name -- a documented divergence past the packing limit -- pinned by `refuse/struct_return_too_many_fields`; refusal matrix 157 -> 158. See [the gate log](gate-logs/2027-01-01-r02-struct-return-wide.md). **Landed 2027-01-01 (struct assignment through dotted paths):** the field-assignment dispatch now walks the full dotted path -- deep scalar writes at any depth (`b.inner.n = v`, including in-body frame slots), whole nested-field assignment from a variable or a struct-returning call (`b.inner = a`, `b.inner = mk(...)`), top-level call-result assignment (`a = mk(...)` via the new `emit_struct_call_assign`), and element writes through a list field (`r.xs[i] = v`, integer and double lists, nested list fields included) all match the C lanes. A nested field assigned from a literal and whole list-field reassignment keep their refusals. The slice also fixes a wrong answer in the merged assignment path: a kind-mismatched whole-value assignment (numeric destination field, double source) copied by the source kind only and published half a pair; `emit_struct_assign` now verifies per-field kind agreement recursively and refuses by name (the append-only name tables cannot reseat a slot, the same boundary as list-field assignment -- a documented divergence). New fixtures `struct_assign_flow` (i386 8458; arm64 16650, rv64 16650) and `struct_assign_list_elem` (i386 8508; arm64 22868, rv64 25256), split because the seed lane refuses the combined source; `refuse/struct_slot_assign.sa` and `refuse/struct_nested_chained_assign.sa` became legal and are replaced by `refuse/struct_assign_kind_mismatch.sa` and `refuse/struct_assign_call_kind_mismatch.sa`, so the refusal matrix stays 158. Existing struct fixture images are byte-identical. See [the gate log](gate-logs/2027-01-01-r02-struct-assign-flow.md). **Landed 2027-01-01 (nested struct values from variables and copy/call-held struct returns):** a nested field may be built from an existing struct variable (`B { a, 2 }`, named, any depth, string/double/list sources), routed through `emit_struct_copy` under `name.field` exactly like a `hold` copy, at the top level and in a frame. The struct-return kind scan (`dbl_struct_mask_of`) follows copy holds recursively and call holds to the callee's packed mask, and mask writes now set the scan fixpoint's changed flag, so `hold q = mk(v); give q` and `hold r = q; give r` publish the source's field kinds instead of refusing at the give verification. Giving a struct with a nested field keeps its refusal (the 2-bit mask has no nested code; reads of the unregistered inner fields refuse too), as does building a nested field from a call. New fixtures `struct_nested_var` (i386 8571; arm64 22868, rv64 25256), `struct_nested_var_body` (i386 8248; arm64 16440, rv64 16440) and `struct_return_hold` (i386 8722; arm64 22868, rv64 25256); `refuse/struct_nested_var_init` became legal and is replaced by `refuse/struct_nested_call_init`, so the refusal matrix stays 158. Existing struct fixture images are byte-identical. See [the gate log](gate-logs/2027-01-01-r02-struct-nested-var.md). **Landed 2027-01-01 (struct literal assignment):** a struct literal assigned whole (`a = P { ... }`, named fields included) or into a nested field at any depth (`b.inner = A { ... }`, `d.outer.mid = A { ... }`) works at the top level and in a frame: the literal builds aside under a temp name and copies into the destination's slots (`emit_struct_literal_assign`/`emit_struct_literal_copy`), so a field value reading the destination (a swap `a = P { a.y, a.x }`) sees the old words exactly as the C lanes' copy does, and list fields inside the literal reseat onto the temp's block. A list field reassigned directly (`a.xs = [7, 8]` or `a.xs = ys` from a variable) reseats the field's name/count/dynamic entries onto the new block (`emit_list_field_reseat`, the named-list rebind move), leaving earlier copies on the old block as the C lanes do. A kind change inside the literal refuses through the type table at build time, a list-field rebind with a different element kind refuses by name, and an empty list literal keeps its refusal. New fixtures `struct_literal_assign_flow` (i386 8288; arm64 16480, rv64 16480) and `struct_literal_assign_list` (i386 8300; arm64 16492, rv64 16492), both C-lane-oracle checked; `struct_list_field_assign.sa` and `struct_nested_field_assign.sa` became legal and are replaced by `list_field_rebind_double.sa` and `struct_literal_assign_kind.sa`, while the `struct_mutation_refuse` pin swaps `nested_literal_target.sa` for `nested_literal_mismatch.sa` at count 6 -- refusal matrix stays 158. Existing struct fixture images are byte-identical. See [the gate log](gate-logs/2027-01-01-r02-struct-literal-assign.md). **Landed 2027-01-01 (empty struct list fields):** a list field may be empty (`P { [] }` at construction, `a.xs = []` at a rebind -- direct and nested fields, top level and in a frame): the field reserves one placeholder word plus a dynamic length word of 0 under its `#name` key (zero-stored at runtime in a frame), and list recognition in the `len()` path, the expression index-read path and the struct copy/assign/mirror passes now accepts a `#` entry as list evidence for a count-0 registration (`emit_struct_copy` transfers the `#` entry). Reading or writing past the end of an empty list exits silently where the C lanes print a runtime index error -- the same divergence as named empty lists. New fixture `struct_empty_list_field` (i386 8556; arm64 22868, rv64 25256); `struct_list_field_empty.sa` became legal and is replaced by `struct_string_list_field.sa` (string elements refuse in both lanes), so the refusal matrix stays 158. Existing struct fixture images are byte-identical. See [the gate log](gate-logs/2027-01-01-r02-struct-empty-list-field.md). **Landed 2027-01-01 (list-field rebind from a `-> list` call):** `a.xs = getlist()` works at the top level and in a frame: the field reseats onto a fresh three-word descriptor holding the callee's published (capacity, length, base) triple (`emit_list_field_call_reseat`, the named list call-hold binding under the field's name/`@`/`#`/`!` entries). The element kind must match the field's scan mark (checked against the callee's scanned return kind): a double call onto an integer field refuses by name. New fixture `struct_list_field_call` (i386 8540; arm64 22868, rv64 25256); refusal matrix 158 -> 159 (`list_field_call_kind`), with the sxisa pin and sxaudit boundary text updated to match. Existing struct fixture images are byte-identical. See [the gate log](gate-logs/2027-01-01-r02-struct-list-field-call.md). |

**Native32 reconciliation evidence (2026-12-08):** the three target gates
check the 14 runtime-FP positive fixtures and separate stored/reassigned and
runtime-outcome oracles on i386, AArch64 and RV64IM. Eight named
`refuse_no_x87/` controls retain the double-list/growth/alias
boundaries. `fp_int_width.sa` and `fp_int_width_store.sa` match the C-lane
oracle on all three targets; `fp_int_width_scope.sa` keeps bare-name/literal
elements, recursive/mutually recursive sites and index consumption pinned
to 32-bit behavior;
guarded arithmetic elements widen the
whole list since 2026-12-28 (`fp_int_width_list.sa`), guarded call-mixed
gives match the C oracle since 2026-12-28
(`fp_int_width_call_give.sa`), in-body/multi-call/logic-chain sites
match it since 2026-12-28 (`fp_int_width_body_calls.sa`), and
nested/grouped sites, call elements and value chains match it since
2026-12-28 (`fp_int_width_nested_calls.sa`). R02 remains open.

### R03 — preserved register cell

**State at last register edit:** **Independent bootstrap — externally blocked; returned-evidence recheck and submission package landed 2026-11-04**

**Required evidence and increment ledger:**

Supply and independently review a reference compiler, verifier and build provenance that do not descend from the repository anchor; execute the actual conditional DDC protocol and independently check final bytes. The selected reference-supply path has no supplied reference. No C/Rust reference implementation exception is authorized. Harness controls, renaming a binary and same-anchor fixed points are not substitutes. **Landed 2026-11-04:** `./tools/sxddc verify EVIDENCE_DIR [REFERENCE]` makes step 7 executable — it recomputes the reference and review digests, requires the receipt's recorded source/entry manifest digests to equal the current pinned manifests, and repeats both final byte comparisons with host `cmp`; it refuses `INCOMPLETE`/`FAILED` receipts, a reference record that disagrees with the receipt, a review edited after the receipt, a missing artifact and a reference that does not match the recorded digest. Eight controls in `./tools/sxddc self-test` cover a consistent synthetic receipt plus every refusal, and run in `test-native-bootstrap`. The exact external ask, provenance material and acceptance record are specified in [DDC_REFERENCE_REQUEST](DDC_REFERENCE_REQUEST.md). This does not establish independence: a receipt can be fabricated by anyone who can write its directory, so the checker proves only that the recorded bytes agree. Closure still needs a supplied, independently built `T` and a reviewed run.

### R04 — preserved register cell

**State at last register edit:** **Precise GC and stronger memory contracts — open design/implementation; one bounded fix landed 2026-10-31**

**Required evidence and increment ledger:**

Define root/type maps and exact pointer-bearing fields for the selected runtime; retain aliases/interior-root policy, cycles and children under O0/O2 and ASan+UBSan including forced fake-stack mode. Test failure/recovery and resource limits. State bounded workloads/allocator assumptions explicitly: arbitrary unbounded live programs cannot have an unconditional finite heap/RSS guarantee. Existing conservative GC is implemented, not absent. **Landed:** an empty managed heap now releases the whole free-list cache instead of retaining two blocks per class (up to 2,097,152 bytes), with a negative control that fails on the previous emitter. **Earlier checkpoint — implemented 2026-12-12 (native-x64 heap-field map; bootstrap measurements superseded below):** the `r_mark` contract now matches the runtime's actual `r_malloc` tags and payload accesses: byte strings and numeric words are leaves; numeric lists trace only their payload+8 growth-forward edge (`0` means no forward block); structs carry a 1–16-field bitmap derived from resolved `num/str/list/struct` declarations, with pointer slots zeroed before initializer expressions and only declared pointer fields traced. Unknown tags, reserved bits, undersized struct payloads, invalid counts and bits beyond the declared field count fail closed. **Fresh local validation:** a stage-3-built native AOT runner executed the native-only list/struct fixture, including collection during the first pointer-field initializer; the gate decoded and asserted exact descriptor maps for `str`, `(num, str)`, and `(str, num, list, struct)` layouts. All six malformed descriptor mutations exited nonzero with exactly `sx: unsupported native GC layout` on stderr and empty stdout. Native zero-field and field-kind-conflict compilation refusals passed. `./tools/sxgates test-native-sxgc`, `test-native-mem`, `test-native-sxruntime` and `test-native-sxlink` passed with tools built from current sources. A freshly stage-3-built `tools/sxemit` also emitted a byte-identical executable and output to freshly built native AOT for the struct-initializer fixture. An attempt at `./tools/sxgates test-list-struct-fields` stopped in its gen2 prerequisite: `./selfhost/gen2` is absent (exit 127), so the full cross-lane gate did not complete; guarded CI has not run. Rebuilt from the current transitive compiler sources, native stage 1 is 757,760 bytes (SHA-256 `b9f971196bd6bcf5a710740c5f1c097ed0d8a53f29502d828e745dfe301bf545`); stages 2 and 3 are byte-identical at 757,760 bytes (SHA-256 `c048d88c2611165f5ae02a76943ccdfc3b58cdb1951f071fd302055b2a4c08e8`) but still differ from the worktree anchor (753,664 bytes; SHA-256 `afd16211a1450fe4c28d1de996912d778d0f0206ad99e3a43d58b985e31a4120`). The anchor's own `bootstrap/native.sha256` check passes and its audit matches its bytes, but `sha256sum -c bootstrap/sx.sha256` fails for six changed sources (`selfhost/compiler_min.sa`, `selfhost/native_aot.sa`, `tools/sxemit_lib.sa`, `tools/sxgc_lib.sa`, `tools/sxpipeline_lib.sa`, `selfhost/seed/seed_runtime_lib.sa`). I did not re-pin the anchor or source manifest: the source graph also contains unrelated pending changes, including the `tools/sxenc_lib.sa` builtin-50 (`httpget`) addition, and these trust inputs need review before the standard bootstrap path can pass. A separate direct stage-3 attempt to compile `selfhost/compiler_min.sa` failed at `sxroot_sync_prefix may fall through without give`. Native global and active-frame roots are precise, while transient stack-gap/register-derived values remain conservative; sanitizer/fake-stack coverage and complete precise stack maps remain open. See [GC](GC.md). This is a bounded increment, not R04 closure or an arbitrary bounded-heap claim.

**Follow-up verification (2026-12-12; updates the local gate/bootstrap status above):** The earlier missing-`gen2` result and `sxroot_sync_prefix` emitter error were superseded. A manual current-source seed-min chain produced gen1/gen2 C at 879,180 bytes with matching SHA-256 `1e8929cddaf3f440cfbcc151ed508d51bab1a392c355204947d5fcdbb6f9da7d`, then gen3/gen4 C at 874,923 bytes, byte-identical with SHA-256 `9737861a73f02c4d724ebc13a94afbda9733b08992c8107722a722054e40d13b`. At that intermediate state, `./sx target test-list-struct-fields` passed both gen2 and native lanes; subsequent compiler-source changes made the standard bootstrap check fail closed again, as recorded below. A standalone seed-runtime root probe had exposed an undeclared `sx_list` dependency and pointer-vector fixtures mislabeled as kind 1; the runtime now traces a list header's first pointer word without depending on that typedef, and the fixtures use kind 3. `test-seed-collector` and `test-seed-sanitize` now pass at O0/O2 and ASan+UBSan, including forced fake-stack mode. The focused seed typed-function/for-call gates and native `test-native-sxgc`, `test-native-mem`, `test-native-sxruntime`, `test-native-sxlink`, and `test-native-sxemit` passed; `test-sxc-native` also passed its 757,760-byte C-free same-source fixed point and execution-parity suite. This did not establish native-anchor equivalence or a precise native stack map at that intermediate state.

**Status at the previous intermediate checkpoint (superseded by the bootstrap update below):** `./sx target test-native-bootstrap` still failed at the source/anchor fixed-point check, and `bootstrap/sx.sha256` had six changed-source entries. The full `native-test` aggregate and guarded `./sx ci` remained unrun. Native AOT mapped active generated-function parameters and locals precisely, while transient stack gaps and top-level roots remained conservative; sanitizer/fake-stack coverage and fully precise stack maps remained open. This did not close R04 or promise a finite heap for arbitrary live programs.

**Implemented 2026-12-12 (native-x64 active-frame root maps):** each generated `make` frame links through `OFF_FRAME_TOP`, records a descriptor for pointer-typed parameters/locals, and unlinks on every `give` and fallthrough return. The collector marks those slots precisely and excludes each mapped fixed-frame range from its conservative scan; temporary expression values, outgoing arguments, runtime spills and the top-level stack remain conservative. `selfhost/native_stack_map_gc_test.sa` exercises recursive parameter/local roots across an explicit collection and frame-chain return. The active-frame gate pins the output lines `4` and `frame-chain-returned`, decodes both emitted frame descriptors (including typed-slot distances), clears their root counts in a copied ELF and requires the map-disabled program's output to differ; the observed negative control prints `148` followed by `frame-chain-returned`. The standalone `tools/sxgc` emitter reproduced the collector bytes in the linked test image, and the existing native list/struct GC fixture still prints its pinned output. At that intermediate stage, the standard `./sx target test-list-struct-fields` command stopped before its target at the native source/anchor check. I manually built `gen1_min`/`gen2` and `tools/sxgates`; the focused direct gates passed. The later bootstrap update below supersedes that workaround. Sanitizer/fake-stack coverage and complete precise roots remain open; this was not R04 closure.

**Native-bootstrap fixed-point repair (2026-12-12):** Reviewed the `tools/sxc_native.sa` source graph and its direct compiler libraries. The pending differences were the intended native struct-layout/frame-map collector changes (`sxemit_lib`, `sxgc_lib`, `sxpipeline_lib`) and the encoder's builtin-50 name, with focused gates passing; the associated C-output/seed sources were separately covered by the seed collector/sanitizer gates. Rebuilt from the old anchor: stage 1 is 765,952 bytes (SHA-256 `d67456aabae385e4b1a48b784e2929a31d9cf449e5ca920a6d25b59214175805`), stages 2 and 3 are byte-identical at 802,816 bytes (SHA-256 `aa5ce1a8c114c919ac11006bcc800fc2ffac9f8fe3fd7c0b5012bd1823e0e1e1`), and the stage-3 compiler reproduces itself as stage 4. After that source-graph review, the native anchor, audit and integrity manifests were refreshed, and `sx` was rebuilt from the reviewed sources (425,984 bytes; SHA-256 `17413ff9a948865dfaddc8c92bfdca72abda417f9d9fb37aac1c03e32879e068`). Fresh checks pass: `sha256sum -c bootstrap/native.sha256`, `sha256sum -c bootstrap/sx.sha256`, `./sx verify-entry`, `./sx target native-bootstrap`, `./sx target test-native-bootstrap` (including isolated no-C reconstruction and DDC refusal controls), and `./sx target test-list-struct-fields` (including the map-disabled negative control). This closes the source/anchor fixed-point blocker, not R04: the full `native-test`, guarded `./sx ci`, sanitizer/fake-stack coverage for the native AOT collector and fully precise transient-stack roots remain open. Self-reproduction is not independent trust proof.

### R05 — preserved register cell

**State at last register edit:** **IDE-complete LSP — open implementation project; incremental sync landed 2026-10-31, six-buffer support landed 2026-12-02**

**Required evidence and increment ledger:**

Reuse compiler semantics where supported; incremental UTF-16 edits, multi-file diagnostics, invalidation and scalable bounded indexing need real protocol/session tests, disk/open-overlay precedence, malformed-request and resource-limit controls. Existing four-buffer and bounded workspace behavior must stay green. **Landed:** `didChange` range splicing with clamping, a capability of `change: 2`, and up to eight change objects per notification applied in order (2026-10-31), driven by real framed sessions in `test-lsp` (47 facts). **Landed 2026-12-02:** open-document table expanded from four to six slots (pure Sayanox, `tools/sayanox_lsp.sa`, no host fallback), including seventh-open eviction and workspace manifest/watched-file handling; native tool builds via `./sx target lsp`. **R01 source audit correction:** six-slot storage is not uniform six-slot request coverage—`references` and `workspace/symbol` still scan only slots 0–3 directly, and shared `open_or_disk`/`ws_find_top_decl` paths accept four overlays. Add framed slot-5/slot-6 tests per method before claiming uniform six-buffer semantics. **Landed 2026-12-25 (uniform six-buffer coverage):** every shared helper (`open_or_disk`, `ws_find_top_decl`, `source_for_uri`, `ws_find_struct_field`, `lsp_infer_type`, `use_uri_on_line`, `module_uri_on_line`) now takes all six overlays, and the `references`/`workspace/symbol` dispatch cascades scan slots 0–5 (rename already did); 33 call sites extended mechanically, no signature retains a four-overlay form. Framed proof is session 9 (`run_probe_part5`, 12 facts) in `test-lsp`: six buffers that exist only in memory (no disk files), with hover, definition, signature help, references, struct-field hover, workspace/symbol and use-import completion answered from slot 4 (`cap5.sa`) and slot 5 (`cap6.sa`); the pre-fix server answers the slot-5/6 facts from the empty workspace index instead. `./sx target test-lsp`, `test-lsp-robust` and `test-lsp-budget` pass; see [the gate log](gate-logs/2026-12-25-r05-uniform-six-buffer.md). **Landed 2026-12-25 (workspace-wide diagnostic push):** a `workspace/didChangeWatchedFiles` change now republishes diagnostics for every open dependent after the changed files themselves — buffers whose `use`/`module` targets name a changed file, because `diagnostics()` reads those targets from disk; a dependent whose module was fixed, broken or removed on disk gets fresh diagnostics (including a new `SX1005` "cannot read module") without being edited, while unrelated open buffers are left alone. Pinned by session 10 (`run_probe_part6`, 7 facts) in `test-lsp`: the probe's phased driver reads the clean open publish, deletes the used module from disk, sends the watched change, and requires the changed-file publish, the dependent's `SX1005` republish after it, and exactly one republish; the pre-fix server fails the session at the missing-module fact. Still open: compiler-grade incremental re-parse, edit merging beyond sequential rule — server is still not IDE-complete.

### R06 — preserved register cell

**State at last register edit:** **Language-level modules — open language design**

**Required evidence and increment ledger:**

Specify canonical module identities, scopes, visibility/export and import caching/cycle policy; implement qualified binding across functions/types/fields/generics and all promised backends. Add collision/privacy/cycle/import tests. `sxmod` rewriting and path renaming do not establish these semantics. Preserve the current bootstrap splice dialect.

### R07 — preserved register cell

**State at last register edit:** **Stdlib depth — open implementation project; R07 Stage 1 utilities and Stage 2 Unicode boundary/bidi/DUCET modules landed with frozen oracles; full-expanded stages 3–7 remain open**

**Required evidence and increment ledger:**

Extend nested JSON updates/round trips with explicit number-precision policy, malformed/boundary inputs and cross-backend output oracles. Preserve the published IEEE-double contract; exact decimal facilities require an explicit separate representation, not a silent numeric-semantic change. Existing reader/crypto/data/time modules are not missing. **Landed:** `t_count_char`, `t_starts_with`, `t_ends_with`, `t_normalize_ws` in `stdlib/str_text.sa`, checked against a hand-written `selfhost/stdlib_text.want`, plus the 43-line JSON boundary/precision oracle `selfhost/stdlib_json_boundary.want` (minification, key prefixes, deletion cases, nested paths, number policy, escaping, malformed refusals) — both on seed-min, gen2 and native AOT by `test-stdlib-next`. Depth remains open: the local JSON mutations and bounded exact-decimal string arithmetic are implemented, but broader nested writes, additional decimal operations and acceptance remain open. **Landed 2026-11-09:** `stdlib/store.sa`, an in-memory relational store (`db_*`) — typed table shape, insert, filtered update and delete, projection, stable sort, comparison/text predicates, per-row arithmetic filters and packed-row/frame round trips — with a 150-line fixture (`selfhost/stdlib_store_test.sa`) checked byte for byte against an independently written Python reference (`selfhost/stdlib_store.want`) on seed-min, gen2 and native AOT by the new `test-stdlib-store` gate. It is a bounded in-memory engine with no persistence, transactions, secondary indexes or SQL parser, so R07 stays open. **Second step (same day):** `stdlib/store_index.sa` adds derived indexes over those tables — a distinct-key hash index and a binary-searched ordered index, with `ix_range`/`ix_between` predicates and `ix_stale`/`ix_valid` staleness detection — gated by the same `test-stdlib-store` target against a second independent Python oracle (89 lines). **Third step (same day):** `stdlib/store_rel.sa` adds relational algebra — exact-key inner and left joins, five grouping aggregates, whole-column and whole-row distinct, and union/intersect/except/same-rows — against a third independent oracle (104 lines), so nine backend/oracle combinations now agree. **Landed 2026-11-13 (Unicode text layer):** `stdlib/utf8.sa` (strict RFC 3629 validation, scalar encode/decode, byte-offset/code-point-index navigation, slicing, list and byte round trips, BOM strip, maximal-subpart repair) and `stdlib/utext.sa` (code-point length/slice/take/drop/reverse, ASCII-only case mapping, exact Unicode `White_Space` trimming, non-splitting truncation, search/count/prefix/suffix), gated by two frozen fixtures carrying 1,447 expectations computed outside Sayanox from Python's UTF-8 codec and the `White_Space` property; both match on seed-min, gen2 and native_aot through `test-stdlib-next`, and `examples/unicode.sa` agrees on gen2 and native_aot. This is the code-point layer only: grapheme clustering, NFC/NFD normalization, display width, Unicode casing and streaming CSV are still open, so R07 stays open. **Landed 2026-11-13 (grapheme clusters and display width):** `stdlib/uwidth.sa` (Unicode 17.0.0 terminal columns: 0 for `Mn`/`Me`/`Cf`, 2 for East Asian `W`/`F`, 1 otherwise with Ambiguous as 1; string width, monospace test, column padding and non-splitting column truncation) and `stdlib/ugraph.sa` (UAX #29 extended grapheme clusters GB1–GB999 including GB9c Indic conjuncts via `InCB`, GB11 emoji ZWJ and GB12/13 regional-indicator pairing; boundary offsets, count, at/slice/take/drop, reverse, cluster truncation and cluster width). Gated by three frozen fixtures carrying 5,463 expectations: all 766 cases of the official Unicode 17.0.0 `GraphemeBreakTest.txt`, whole-range sweeps of all 1,114,112 code points for width and for the class/`Extended_Pictographic`/`InCB` lookups frozen as run-length transitions, and API expectations from an independent rule-regex reference validated against the same 766 cases. The two large fixtures match on seed-min, gen2 and the full native compiler; a 61-expectation compact companion matches on all four backends including the bounded `native_aot`, all through `test-stdlib-next`. `examples/graphemes.sa` agrees on gen2, native_aot and native. Tables come from the UCD text files themselves; the whole-range sweep caught a host-library defect that had wrongly given two columns to 814,042 scalars, and three negative controls (GB9c off, exact-division bisection, GB11 flag dropped) confirm the oracles detect regressions. Normalization (NFC/NFD), Unicode casing, bidi, collation, streaming CSV and real sockets are still open, so R07 stays open. | **Landed 2026-11-13 (canonical normalization):** `stdlib/unorm.sa` implements UAX #15 NFC/NFD from the Unicode 17.0.0 UCD files themselves (`UnicodeData.txt` canonical decompositions and combining classes, `DerivedNormalizationProps.txt` Full_Composition_Exclusion): 968 combining classes in 403 ranges, 2,081 canonical decompositions, 961 primary composites including 59 with a class-0 second element, 73 exclusion ranges over 1,120 code points, recursive decomposition, stable canonical ordering, blocked composition with a held-back starter, and Hangul L+V/LV+T arithmetic in both directions. Verified by **all 20,034 cases of the official `NormalizationTest.txt`** plus an API layer from an independent Python reference that reproduces those 20,034 rows first (1,321 expectations), and by a 112-expectation compact companion that matches on all four backends including the bounded `native_aot`, both through `test-stdlib-next`. The 588 KB conformance payload is read at run time, not compiled in. Four negative controls (ordering, blocked marks, Hangul composition, recursive expansion) each change expectations, so the oracle is not vacuous. `examples/normalization.sa` agrees on gen2, native_aot and native. **Landed 2026-11-16 (compatibility forms):** `stdlib/unorm.sa` now also implements UAX #15 NFKC and NFKD from the same Unicode 17.0.0 UCD files: 3,833 tagged compatibility mappings held in an `[cp, start, len]` index over a 5,613-code-point pool (the longest record, U+FDFA, is 18 code points, so a fixed-stride table would have paid 19 numbers for every entry), recursive compatibility expansion, and the existing canonical ordering and blocked-composition rules reused instead of reimplemented -- ordering and composition were extracted into `un_order_marks` and `un_compose_marks`, which NFC, NFD, NFKC and NFKD now share. Verified by **all 20,034 cases of the official `NormalizationTest.txt`**, every row checked through all four columns (nfc/nfd/nfkc/nfkd) with the payload split into two files read at run time, plus an API layer from the independent Python reference that reproduces all five official columns of those 20,034 rows before any expectation is frozen (401 expectations), and an 82-expectation compact companion that matches on all four backends including the bounded `native_aot`; both run through `test-stdlib-next`. `un_compat` exposes the tagged mapping of one code point, `un_is_nfkc`/`un_is_nfkd` are the predicates and `un_compat_equal` is the compatibility-equivalence test (ligature, fullwidth, superscript and no-break space fold; case still does not). Bidi, collation, streaming CSV and real sockets stay open, so R07 stays open. **Landed 2026-11-13 (Unicode casing):** `stdlib/ucase.sa` implements the UAX #44 default case conversion and case folding from the Unicode 17.0.0 UCD files themselves: 1,368 simple-casing groups over 2,989 code points, 103 unconditional `SpecialCasing` entries (48 with multi-code-point uppercase, 1 with multi-code-point lowercase), 691 simple-fold groups plus 104 full folds, and 449 `Case_Ignorable` ranges over 2,777 code points. `uc_upper`/`uc_lower`/`uc_title` map one code point to up to three (`ß` -> `SS`, `fi` ligature -> `FI`), `uc_fold` is folding rather than lowercasing (`ß` -> `ss` while `uc_lower` leaves it), and `uc_fold_equal` is the caseless comparison, with `uc_cased` and `uc_case_ignorable` as the properties it needs. Gated by **4,184 expectations** in a depth fixture -- one row per simple-casing group read back out of the module's own compressed table, every one of the 1,585 folds, all three directions of all 103 `SpecialCasing` entries, all four packed table shapes, the property and invariant sweeps, and the failure contract -- on seed-min, gen2 and the full native compiler, plus a 57-expectation compact companion on all four backends including the bounded `native_aot`. The independent Python reference is cross-checked against CPython on 206 mapping directions and 1,530 folds before any expectation is frozen; that cross-check caught a real column-order bug (`SpecialCasing.txt` is `lower; title; upper`, `UnicodeData.txt` is `upper; lower; title`). The sixteen conditional entries (Turkish/Azeri, `Final_Sigma`, Lithuanian, Dutch `ij`), `NFKC_Casefold`, sentence titlecasing and collation are deliberately not modelled and documented as limits. `examples/casing.sa` agrees on gen2, native_aot and native. **Landed 2026-11-16 (streaming CSV):** `stdlib/csv_stream.sa` adds incremental RFC 4180 reading (`cs_*`) over `stdlib/csv.sa`, so a document no longer has to be materialised: `cs_feed`/`cs_feed_d` take a chunk and return status, leftover state and the completed rows, and memory is bounded by the longest single record rather than by the document. Quoted CRLF, CR LF and doubled quotes may be split across any chunk boundary (the pending record is re-scanned, so the cost bound is that record), CRLF and bare LF terminate identically, `cs_flush` refuses an unterminated quoted field instead of inventing a record, a record past `cs_max_bytes()` (64 KiB) is refused with the buffer dropped instead of growing without bound, and the delimiter byte is the same explicit dialect the rest of the CSV layer takes. Because a Sayanox list cannot hold a string, the result is one status byte plus a two-element bundle in csv.sa's own packed form (state, rows), which `csv_count`/`csv_at`/`csv_ok` already read. Verified by `selfhost/stdlib_csv_stream_test.sa` (**96 expectations**): one document fed at 1, 2, 3, 5, 7, 13, 64 and whole-byte chunks must produce identical rows, and every row and field is checked against Python's own `csv` module over the same bytes, plus the boundaries (quoted CRLF spanning chunks, unterminated quote, stray quote, invalid delimiter, the 64 KiB cap, writer round trip) on seed-min, gen2 and the full native compiler; a 20-expectation compact companion matches on all four backends including the bounded `native_aot`. **Landed 2026-11-16 (identifier syntax):** `stdlib/uident.sa` answers UAX #31 identifier questions from the Unicode 17.0.0 `DerivedCoreProperties.txt` tables: 779 XID_Start ranges (145,893 code points) and 1,422 XID_Continue ranges (149,221) as flat `[lo, hi]` pairs searched by bisection. `uid_xid_start`/`uid_xid_continue` answer one code point and return -1 for a non-scalar; `uid_valid` answers a whole string under the explicit leading-underscore rule (U+005F is XID_Continue but not XID_Start, so one leading underscore is allowed and nothing else outside the properties); `uid_valid_nfkc` is the stricter UAX #31 reading that also requires the text to be NFKC; `uid_same` is same-after-NFKC and `uid_valid_list` is the list form. Verified by `selfhost/stdlib_uident_test.sa` (**3,058 expectations**): both properties swept over all 1,114,112 code points and frozen as run-length transitions from the data file (a surrogate is -1, which is the module's contract rather than the raw property), plus the underscore rule, the property-only versus NFKC reading, non-scalars, malformed UTF-8 and the shared 64 KiB refusal, on seed-min, gen2 and the full native compiler; a 34-expectation compact companion matches on all four backends including `native_aot`. Writing it corrected a documentation claim before it shipped: CPython's `str.isidentifier` tests the XID properties only and leaves the NFKC requirement to the parser, so `uid_valid` -- not `uid_valid_nfkc` -- is the function that agrees with it, and the identifier cases are cross-checked against CPython wherever its Unicode 14.0 database agrees with 17.0 (U+200C..U+200D joined XID_Continue later, so that row is the documented version difference). **Landed 2026-11-16 (word boundaries):** `stdlib/uword.sa` implements UAX #29 word segmentation (`uwb_*`) for Unicode 17.0.0 from `WordBreakProperty.txt` and `emoji/emoji-data.txt` themselves: 1,432 property entries merged into 1,100 class ranges over 19 classes and 451 emoji entries into 156 `Extended_Pictographic` ranges, searched by bisection, with WB1-WB999 including WB3c, WB4 skipping of `Extend`/`Format`/`ZWJ` on both sides of a candidate boundary, WB7a/b/c Hebrew quotes, WB11/WB12 decimals, WB13a/b `ExtendNumLet` and WB15/16 regional-indicator pairing. All **1,944 official `WordBreakTest.txt` cases** pass, each judged twice — over its code points and over a string built from them, with the byte offsets derived from the official code-point marks — and the generated tables are additionally compared element by element against the data files and swept at every 257th scalar. The 67-line depth oracle matches on seed-min, gen2 and the full native compiler; a 27-expectation compact companion matches on all four backends including `native_aot`. Sentence boundaries (the SB rules), line breaking, locale tailoring and collation are still not modelled, and bidi, collation and real sockets stay open, so R07 stays open. **Landed 2026-11-17 (bounded regular expressions):** `stdlib/regex.sa` adds byte-oriented pattern matching (`rx_*`) with Python `re` spelling and preference order: literals, `.`, ASCII classes with ranges and the `\d`/`\w`/`\s` complements, `\xHH` and control escapes, capturing and non-capturing groups, alternation, greedy and lazy `*` `+` `?` `{m}` `{m,}` `{m,n}`, and `^` `$` `\A` `\Z` `\b` `\B`. It is a backtracking VM over a flat code list with a capture arena and an explicit alternative stack, so recursion depth is the pattern's, not the subject's. The API returns spans and one group's text at a time because a list cannot hold a string: `rx_find`, `rx_span`, `rx_groups`, `rx_group`, `rx_text`, `rx_match`, `rx_full`, `rx_search`, `rx_find_all`, `rx_count`, `rx_replace`, `rx_replace_first`, `rx_escape`, `rx_valid`. Refusals are explicit (backreferences, lookaround, inline flags, named groups, possessive quantifiers, POSIX classes, unknown letter escapes, inverted ranges, unterminated class/group, dangling quantifiers, `{m,n}` with m > n, and an unbounded repetition of an empty-matching body), and so are the limits: 200-byte patterns, 1024-byte subjects, 16 groups, 256 matches, and a 250,000-step per-attempt budget reported as -1 rather than a hang. Gated by `selfhost/stdlib_regex_test.sa` with **288 frozen expectations** whose oracle is Python 3.11 `re` in `re.ASCII` mode, except two hand-written contract sections that pin the refusals and limits; it matches on seed-min, gen2 and `native_aot` through `test-stdlib-next`, and `examples/regex.sa` agrees on seed-min, gen2, native_aot and the full native compiler. Differential fuzzing against the same oracle (3,520 pattern/subject rows and 720 replacement rows, untracked) found four defects the curated corpus missed. Unicode-aware classes, case-insensitive and multiline modes, lookaround, backreferences and streaming subjects stay open, so R07 stays open. **Landed 2026-11-21 (CSV dialect sniffing, JSON path creation):** `stdlib/csv.sa` adds `csv_sniff(sample)`, `csv_sniff_list(sample, cands)`, `csv_parse_row_sniff(line, sample)` and the four helpers they are built from (`csv_sep_count`, `csv_line_cut`, `csv_first_line`, `csv_sniff_lines`): a mechanical, not statistical, rule -- LF lines with a trailing CR dropped, at most 4096 bytes and 64 non-empty lines examined, a candidate accepted only when every line holds the same non-zero count of unquoted separator bytes and parses as a valid row, the densest candidate winning on the first line, ties kept in candidate order, and `-1`/`""` for a one-column, unterminated-quote or disagreeing sample rather than a defaulted comma. `stdlib/json_deep.sa` adds `jd_put_raw(doc, path, raw_val)` (with `jd_replace_at`, `jd_new_container`, `jd_build_tail`, `jd_check_path`, `jd_append_child`), which creates the containers a dotted path is missing and sets the leaf: an all-digit segment indexes an array and any other segment is an object key, a missing array is created with exactly one element at index 0, appending to an existing array at its length is allowed and past it is not, existing members are replaced whole, a scalar is never retyped, unrelated bytes (spacing, `1e2`, `1.50`, `-0`, `\u0062`, trailing whitespace, duplicate keys) survive, and a non-digit segment used against an array, an index past the end of an existing array, an index above 0 where a new array must be created, a scalar in the middle of a path, invalid JSON on either side and a scalar root below itself all return `""` (leading zeros in an index are read as the number, matching the reader, and that is pinned too); an empty path replaces the document. Verified by two new frozen fixtures whose expected bytes were computed outside Sayanox -- `selfhost/stdlib_csv_sniff_test.sa`/`.want` (106 rows) and `selfhost/stdlib_json_put_test.sa`/`.want` (116 rows, every accepted document re-read through the existing `jd_valid`/`jd_num`/`jd_text`/`jd_len`/`jd_flag` readers) -- where the JSON oracle is produced twice, once by parsing/editing/re-serialising with Python's `json` module and once by splicing bytes out of the original document, and both must agree before anything is frozen; the CSV rows are cross-checked against Python's `csv` module with seven documented divergences, every one an unterminated-quote input this codec refuses by contract. `test-stdlib-next` now compiles and runs both fixtures on seed-min, gen2, `native_aot` and `gen1_min` and requires all four to match the pinned bytes and each other. Broader nested writes, number-precision policy, wider decimal operations and the remaining text layers stay open, so R07 stays open. **Landed 2026-11-22 (configuration files):** `stdlib/ini.sa` reads and writes INI and TOML-lite configuration text as a packed `csv_table.sa` table of (section, key, value), under nine documented rules: LF and CRLF parse identically, `;`/`#` start a comment only at the beginning of a line and never inside a value, `[name]` headers are named by the bytes up to the first `]` with an empty one refused because the default section is spelled by writing its members before any header, the first `=` splits a member line and both sides are trimmed, a value that begins and ends with a quote decodes exactly the five escape pairs and any other backslash is refused, a repeated key or section is refused instead of resolved, and the input cap is `ini_max_bytes()` (65536) on top of the `csv_table.sa` row and byte caps. Malformed text gives chr(33) rather than a partly-parsed table, the lookups answer the empty string or -1 for something that is not a table, `ini_set`/`ini_unset`/ `ini_drop_section` are functional, `ini_write` quotes a value exactly when its raw bytes would not survive those rules, and `ini_round_trips` is the save-over-the-file promise. Nothing lower-cases a key or a section. Sections are enumerated with the default section first, which is why `ini_set` inserts a new default member at the head of the table instead of appending it behind every section, and why a table that did not come from `ini_new` -- one handed over by `ct_filter_eq`, say -- is enumerated from its member rows alone with no section invented for it. Gated by `selfhost/stdlib_ini_test.sa` with **1,026 frozen expectations** and its writer companion `selfhost/stdlib_ini_write_test.sa` with **335 more** — two fixtures because bounded `native_aot` pays a slot per top-level name and a patch slot per call site and the single file passed neither — whose oracle is a host-side model written from that rule text and never from the module's output, with every accepted document re-parsed by Python's `configparser` (33 accepted, 32 agreeing member for member, the one divergence the documented default section that `configparser` refuses with `MissingSectionHeaderError`). The byte cap is pinned at both boundaries (65,536 bytes accepted, 65,537 refused with chr(33) rather than a truncated table) and a generated 32-member document is pinned member for member; writing the oracle turned up a cost that keeps the row cap out of reach here, and it is a defect rather than a design choice — `ini_parse` pays for every member a scan of the table it has built so far, which the table-as-a-string representation copies as it walks, so runtime is cubic in members (0.5 s at 32, 3.6 s at 64, 26 s at 128) and a document big enough to reach the `csv_table.sa` 1,024-row cap never finishes. The row cap therefore stays pinned where it is imposed (`stdlib/csv_table.sa`), and linearizing the member check is open work on this module. `test-stdlib-next` compiles and runs both fixtures on seed-min, gen2, `native_aot` and `gen1_min`, requires all four to match the pinned bytes and each other, and six negative controls (header-row scan off, `ini_valid` ignoring its marker, the writer's leading-space quote clause disabled, a carriage-return escape left undecoded, `ini_set` appending a new default member instead of inserting it at the head, `ini_has_header` made unconditional) each make a family fail. `examples/ini_config.sa` reads, asks, changes and saves one file on every backend. Parsing, canonical writing and the CSV query layer over a config are therefore mature; inline comments, key/value types, multi-line values, TOML tables and arrays and comment-preserving edits are not modelled, and JSON/CSV maturity, number precision, wider decimal operations and the remaining text layers stay open, so R07 stays open.
**Landed 2026-12-02 (Semantic Versioning):** `stdlib/semver.sa` implements SemVer 2.0.0 core (`MAJOR.MINOR.PATCH`) with prerelease (`-alpha.1`) and build (`+001`) metadata: `sv_valid`, `sv_major`/`minor`/`patch`, `sv_prerelease`/`sv_build`, `sv_cmp`/`sv_eq`/`sv_lt`/`sv_gt`/`sv_lte`/`sv_gte` and `sv_to_str`. Numeric identifiers refuse leading zeros, build leading zeros are allowed and ignored for precedence, per-spec dot-separated identifier rules and precedence (numeric < alphanumeric, longer prerelease after equal prefix, build ignored). Capped at 128 bytes and 2147483647 per field. Verified by 90 expectations from a hand-written spec oracle plus API edge cases, byte-identical on seed-min, gen2 and native_aot via `test-stdlib-next` (sixth module in the `ep_next` loop). `examples/semver.sa` demonstrates version ordering.

**R07 Stage 1 (December utilities and flat config):** `stdlib/sxbn.sa`, `stdlib/sxlog.sa`, `stdlib/sxretry.sa`, `stdlib/sxcli.sa` and the extracted `stdlib/sxcfg.sa` are now maintained modules. Their old wrong-output / global-state / bare-callback contracts were repaired, demos were migrated, and six independent frozen fixtures cover all 0–99 CLDR Bengali cardinals, logger levels/escaping/caps, exact-integer retry saturation and refusal, bounded flat configuration (including duplicate/section refusal and byte/member/table boundaries), CLI unit semantics and 14 real-argv shell cases. All fixtures match byte for byte on `seed-min`, `gen2`, `native_aot` and `sxc_native` through `ep_r07_stage1` in `test-stdlib-next`; focused acceptance is `test-stdlib-r07`. `sxcfg` uses a single validated frame pass plus the O(N log N) INI duplicate path rather than cubic repeated table scans. The CLDR table is pinned to commit `3d45043d9cb2a93992c9970b38285bf6800a6e0c` with `LICENSE-UNICODE`. This promotes four standalone modules and adds one maintained config facade (Stage 1 inventory 118 = 77 maintained + 41 standalone); it does not close full-expanded R07. Durable store/transactions/bounded SQL, real public sockets, advanced regex/TOML and disposition/evidence for the remaining standalone modules are tracked stage by stage in [R07_CLOSURE](R07_CLOSURE.md).


**R07 Stage 2 (Unicode boundaries, bidi and DUCET):** `stdlib/usentence.sa`,
`stdlib/uline.sa`, `stdlib/ubidi.sa` and `stdlib/uca.sa` are maintained
Unicode 17.0.0 implementations over the existing `utf8.sa` layer. They implement
UAX #29 rev 47 default sentence boundaries (SB1–SB11/SB998), UAX #14 rev 55
default line breaking (LB1–LB31 and property-driven LB1 resolution), UAX #9 rev
51 bidi (BD1–BD16/P1–P3/X1–X10/W1–W7/N0–N2/I1–I2/L1–L2, brackets, mirroring,
paragraph/line/document records) and UTS #10 rev 53 untailored DUCET (recursive
NFD, partial/discontiguous contractions, implicit weights, strengths 1–5,
Non-ignorable/Shifted flat numeric keys). Public scalar caps and refusal values
are explicit; numeric UCA accepts the full `0..0x10FFFF` domain including
surrogates, while string APIs remain strict NUL-free UTF-8. Locale/CLDR
tailoring, dictionaries, hyphenation, rich-text/L3 shaping, HL2–HL6, NFKC
collation, backwards accents, case-first and Blanked/Shift-Trimmed remain
non-goals rather than silently approximated features. Seventeen first-party
payloads are pinned by commit/blob/bytes/SHA256 in
`selfhost/stdlib_r07_unicode_provenance.tsv` under `LICENSE-UNICODE`.

Acceptance covers all 512 sentence rows, all 19,338 line rows, all 91,707
`BidiCharacterTest` rows plus 770,241 `BidiTest` invocations, and complete
NON_IGNORABLE/SHIFTED SHORT UCA corpora (208,070 and 229,860 rows), with zero
conformance failures. Independent raw-UCD/DUCET table re-derivation, class and
range-edge sweeps, implicit/NFD/CCC/Hangul depth controls and malformed/cap
contracts accompany compact differential fixtures. Compact fixtures pass on
`seed-min`, `gen2`, `native_aot` and `sxc_native`; official/depth fixtures pass
on `seed-min`, `gen2` and `sxc_native`. Focused targets are
`test-stdlib-r07-unicode-compact` and `test-stdlib-r07-unicode`, and
`ep_r07_stage2` is called by `test-stdlib-next`. Generation-tagged C two-slot
string-length caching for immutable strings uses collection generations and
explicit-release invalidation to remove quadratic lookup scans without
allocator-address ABA bugs; its four-backend regression, seed metadata
GC/release probes and `gen3.c == gen4.c` bootstrap fixed point pass. Live
inventory is 122 = 81 maintained + 41 standalone; durable store/SQL, real
sockets, advanced regex/TOML, standalone dispositions and final R07 proof stay
open in [R07_CLOSURE](R07_CLOSURE.md).

**R01 oracle-count reconciliation (2026-12-12):** the landing entries above are
kept as dated history, not current inventory. Later shared-fixture growth means
the old 43-line JSON boundary, 116-row JSON-put, 1,447 UTF-8/utext, 5,463
width/grapheme, 61-case Unicode-compact and 112-case normalization-compact
numbers are superseded. Also, the store's 150 lines are its `.want` output, not
its source-line count, and current lane 3 is `sxc_native` (not the old
`gen1_min` spelling). [STDLIB](STDLIB.md) is the live-gated authority for all
current counts and backend cells; R07 remains open.

### R08 — preserved register cell

**State at last register edit:** **Package transport, key distribution and crypto assurance — open; security review needed**

**Required evidence and increment ledger:**

Define authenticated trust-root/key rotation/revocation and transport policy; execute malicious index/archive/key/path/downgrade/offline controls. Optional HTTP is not a bootstrap dependency. Any transport replacement must preserve verification before installation. A constant-time claim additionally needs an appropriate integer/runtime design and independent security review; passing ordinary arithmetic/timing smoke tests does not certify it. Current pinned-key offline signatures already work. **Landed 2026-11-21 (published packages, index-driven gate):** `registry/` published three more packages -- `text` (byte-level slice, word count, flatten, repeat, title, prefix test), `numfmt` (exact decimal text for whole numbers, comma grouping, left padding, fixed-width field) and `kv` (`a=1;b=22` pair lists: count, value, presence, integer value), the last with `deps=text@0.1.0`, so a dependency package is now exercised by the published index and not only by `calc`. `test-registry-sums` no longer iterates a package list written inside the gate: it reads `registry/INDEX`, requires `pkg.meta` name/version to agree with the tree, re-derives every `sum=` with `sxpkg sum`, refuses a `registry/` directory missing from the index, and writes a one-line probe per package, compiles it with gen2 from a project carrying its own `.sayanox/registry` copy, and compares the running program's stdout against expectations written down beside the probe. Three negative controls fail it as required (index entry with no package, package directory outside the index, tampered `sum=`), and the gate rejected one of its own hand-written expectations before it rejected any code. Trust roots, key rotation/revocation, transport policy, malicious index/archive/key/downgrade controls and a security review are untouched, so R08 stays open. **Landed 2026-12-25 (key revocation):**
`sxpkg trust-revoke` records a key in `.sayanox/revoked_keys`
(`revoked_keys_path`); `check_pubsig`/`verify_index_dir` consult it before the
trust pin, so a revoked key fails verify/verify-pub/verify-index/sync even when
also pinned — the rotation primitive (pin new, revoke old), idempotent,
malformed/off-curve refused, shown by `trust-list`. Pinned by
`test-sxpkg-pubkey` section 5; falsified against the pre-slice binary.
Still open: transport/key-distribution policy, malicious archive/index/
downgrade controls beyond the existing refusal suite, and the independent
security review itself.

### R09 — preserved register cell

**State at last register edit:** **Broader platforms and hardware — open; execution environments needed**

**Required evidence and increment ledger:**

Define OS/ABI support and implement the required runtime/object/container paths. Run actual native programs on each promised OS/CPU, including syscall/error/resource and bootstrap tests. Existing x86-host ARM/RV emulation is not real-hardware evidence. Do not add a CI matrix that merely skips unsupported binaries.

### R10 — preserved register cell

**State at last register edit:** **Syntax-aware formatter — token-aware `--syntax` mode and linear render landed 2026-11-06/08; parser structure and Unicode column layout still open**

**Required evidence and increment ledger:**

Use token/parser structure with explicit malformed-source behavior; preserve strings/comments and program meaning. Require idempotence, formatting oracles and compile/execute parity, including multiline/Unicode/nested cases. Existing brace/whitespace formatter remains supported. **Landed 2026-11-06:** `tools/sxfmt_syntax_lib.sa` scans the file as tokens — one bracket stack over `(`/`[`/`{` with closer matching and EOF balance, strings (escapes and `${...}` holes) and `//` comments copied byte for byte, a raw newline in a string refused instead of copied through to invalid C, and whitespace normalized without adding, dropping or reordering a token. `sxfmt --syntax INPUT [OUTPUT]` formats, `sxfmt --check INPUT` writes nothing and exits 1 (2 on malformed source), and the plain `sxfmt` mode is unchanged, so the legacy pin and the LSP port stay valid. `test-sxfmt-syntax` runs in CI beside `test-sxfmt`: canonical oracle, idempotence, token preservation, eight refusals with exact diagnostics, an untouched output on refusal, the `--check` 0/1/2 contract, and gen2 compile/execute parity (byte-identical C, identical stdout); the gate fails against the previous formatter. **Landed 2026-11-08 (linear render):** the \\\"scanning is quadratic\\\" note was the right symptom and the wrong cause. The token scan never rewrote a whole buffer per byte: an early-stop measurement put the scan of the first 3,200 lines of a 149 KB file at 2 ms. The quadratic term was `sf_slice`, which appended `chr(sx_index(...))` once per byte; because `concat` copies both operands that is quadratic in the span, and `sf_text(result)` calls it on the whole formatted output, so 43 s of a 43.5 s run was inside that one slice. `sf_slice` now halves the span and joins the halves, making the concat count logarithmic in the span. Measured with the same fixtures on this tree: 8 KB 0.124 s -> 0.005 s, 34 KB 1.855 s -> 0.019 s, 149 KB 33.703 s -> 0.108 s, and the output is byte-identical to the previous implementation (`cmp` clean on both fixtures) as well as to the gate's pinned oracle, legacy pin and `--check` contract. `test-sxfmt-syntax` now pins the behaviour instead of only the bytes: a 25,000-line (308 KB) fixture must equal an independently rebuilt expectation, preserve every token, be idempotent and match `./tools/sxfmt --syntax`; four sizes 2x apart (58/121/246/496 KB) are rendered through the shipped binary with the measured bytes/milliseconds printed to the CI log and an absolute 60 s budget asserted per render. The gate's own wall time fell from about 600 s to about 300 s. **Landed 2026-12-25 (Unicode evidence):** `fx_unicode` in `test-sxfmt-syntax` pins multibyte text (Bengali, CJK, emoji, accented Latin) in comments, strings and an interpolation hole: a hand-built oracle (indentation is bracket depth only -- the formatter computes no columns, so there is no width to be aware of), idempotence, token preservation, and gen2 parity (byte-identical C, identical stdout). The earlier note that a multi-line list literal is formatted although the parser refuses it is stale: the parser now accepts multi-line list literals (the canonical oracle fixture already formats one), so that example no longer shows a lexical/parser gap. **Still open:** the scan is lexical rather than a parse, so source the parser refuses for structural (non-bracket) reasons can still be reformatted; embedding parser structure in the formatter remains the open item. The performance item is closed with the measurements above.

### R11 — preserved register cell

**State at last register edit:** **GitHub language recognition — externally gated**

**Required evidence and increment ledger:**

Gather legitimate independent in-the-wild `.sa` use and follow upstream Linguist requirements. Open an evidence-backed contribution only when qualified; upstream review/acceptance is not controlled by this repository. No language-bar relabelling or spam PR.

### R12 — preserved register cell

**State at last register edit:** **Updated public release — publication pending**

**Required evidence and increment ledger:**

Choose a version for an accepted checkpoint, run the unchanged gated Sayanox release path, verify published tag/assets/evidence and state exact included features. Release `v1.0.5` was published on 2026-12-07 at commit `2c56a1bacfc9362f83fc82ff332d5214e46f71a1` and predates the later accepted roadmap work (including PR #150). Re-resolve the actual latest release at publication time; neither an older tag nor a release plan authorizes labeling unfinished work complete or bypassing fresh acceptance.

### R13 — preserved register cell

**State at last register edit:** **Native backend `\\r` escape divergence — FIXED 2026-10-31**

**Required evidence and increment ledger:**

`tools/sxdata_lib.sa` gated CR decoding on full-language mode, so a pure-min program printed `arb` for `\"a\\rb\"` while seed-min, gen2 and the C-output contract printed `a`, CR, `b`. CR now decodes in every mode; the pinned native anchor was rebuilt from source to a three-stage fixed point and both manifests/audits were regenerated; `selfhost/stdlib_text_test.sa` keeps the source literals as the regression test on all three backends. Reopen only if a new mode is added that bypasses this decoder.

### R14 — preserved register cell

**State at last register edit:** **`concat` data image is not cross-ISA identical — FIXED 2026-11-02**

**Required evidence and increment ledger:**

The emitter used to write the literal temp slot's pointer (`literal_base + offset`) into the **data** segment at layout time, and the bump pointer's initial value the same way, so every `concat` program's data image differed between i386 (`134520832`) and AArch64/RV64IM (`4202496`). Both are now runtime values: a literal argument's `(pointer, length)` pair is stored by the program at the call site (the slot stays zero in the image), and the 4-byte bump-pointer slot at data offset 32 is initialised once by the entry code with the target's own base. Data segments are byte-identical on all three targets, so `chr_nested` (the first accepted `concat` program) is back on the full cross-ISA byte comparison and the temporary layout-only pin is deleted. Pinned image sizes grew by 4 bytes (data) with unchanged execution output on all six paths.

### R15 — preserved register cell

**State at last register edit:** **`sxbuild inventory` counted gitignored default outputs — FIXED 2026-11-02**

**Required evidence and increment ledger:**

`is_generated_c_artifact` knew the checked-in generator names plus a \"has a `.sa` peer\" rule, but not the gitignored default output paths of the compiler (`selfhost/mini_out.c`, `_smoke.c`, `_out.c`, `hello_out.c`, `boot.c`, `boot2.c`), so any ad-hoc compiler run left the inventory reporting stray C files. Those six names are now listed in `is_known_selfhost_c`, documented as \"keep in step with the `selfhost/*.c` entries in .gitignore\". `test-sxbuild` grew a real regression: it measures the non-anchor count, creates all six files and asserts the count is unchanged, then creates a genuine stray `.c` and asserts the count rose by exactly one (so the fix is not a blanket ignore), then removes them — the pre-fix compiler fails that gate with a delta of six. The assertions are relative, so the gate also works in a tree another step has already populated with generated C files.

### R16 — preserved register cell

**State at last register edit:** **AArch64 64-bit add/subtract never set flags — FIXED 2026-11-01**

**Required evidence and increment ledger:**

`tools/sxisaexec.sa` computed 64-bit ADD/SUB (immediate and shifted register) results but updated `N`/`Z`/`C`/`V` only in the 32-bit paths, so any 64-bit `cmp` followed by `b.cond` branched on stale flags. The `streq` fixture reproduced it (`string_eq` on AArch64 printed `0,1,1,1,…` instead of `1,1,1,0,…`), and `test-sxisaexec` fails on the previous emulator and passes on the fixed one, so the regression is pinned. Reopen only if a new flag-consuming 64-bit form is added.

### R17 — preserved register cell

**State at last register edit:** **Emitted C identifiers are C23-clean — FIXED 2026-12-28 (mangling landed, literal binders refused)**

**Required evidence and increment ledger:**

The C backends write a Sayanox identifier straight into C, so a struct field or variable named `true`, `false` or `bool` is a legal C17 identifier but a reserved keyword in C23. The gates now compile generated C with an explicit dialect (`-std=gnu11`, the same way `sxbootstrap_lib` already pinned `gnu99`) so a compiler whose *default* dialect moved to C23 cannot reinterpret our identifiers; the runner image that exposed this is gcc 15.2.0 on Ubuntu 26. Required completion evidence for closing it as a language feature: identifier mangling (or a documented refusal) in every C emitter, with a program that uses `true`/`false`/`bool`/`int`-like names as fields, locals, parameters and function names, compiled by seed, gen2 and native anchors under both `-std=gnu11` and `-std=gnu23`, plus a gate that pins both dialects.

**Completion (2026-12-28):** `sxseed_c_names` in `selfhost/compiler_min.sa` renames whole-word C keywords, the C23 additions (`bool`, `_BitInt`, `typeof_unqual`) and `main` to the `sxgen_` form before lowering (after use-splicing, before `sxffi_normalize`/gxscan, so `foreign make` names keep their refusal paths and the struct table sees final names). Type positions (after `:`, `[` or `->`, e.g. the foreign `double` ABI type) and string/comment contents are exempt. The prefix is alphabetic because the struct-field scanner requires an alpha-first name. `true`/`false` are Sayanox literals and cannot be mangled: binders with those names are refused at function, parameter (including generic), `hold`, `for`-binder and struct-field sites with pinned diagnostics. Pinned in `selfhost/c23_names_test.sa` (bool/int/main function names, int/bool parameters, a `long` local, bool/int fields; prints 62 on seed, gen2 and both native lanes), five `c23_refuse_*.sa` fixtures, and a dialect pin inside `test-ir-exec` that recompiles the gen2 lane's C under `-std=gnu23` (gnu2x fallback where the toolchain predates the gnu23 spelling). The `-std=gnu11` build pins are unchanged: mangled output is valid under both dialects, so a future dialect switch is unblocked but not taken. Known edges: a reserved-word identifier interpolated into a string is not renamed inside the string, and a user identifier spelled like the mangled form next to the reserved word would collide. Reopen only if a new C emitter appears.

### R18 — preserved register cell

**State at last register edit:** **Release publication identity — FIXED 2026-11-04**

**Required evidence and increment ledger:**

`tools/sxrelease_lib.sa` tested and packaged `HEAD` and called `gh release create` without binding a new tag to the tested commit, so a dispatch could tag the default branch instead of the accepted checkout, and an existing tag was never checked. The tested commit is now resolved to a full 40-character id before packaging: the checkout must equal `GITHUB_SHA` when it is set, any existing remote tag (`git ls-remote --tags`) must already name that commit, an unreadable remote fails closed, the archive is cut from the resolved id (`git archive ... <commit>`, never `HEAD`), a new tag is created with `--target <commit>`, an existing or pushed tag is only verified (`--verify-tag`), and the remote tag is re-read after publication so a moved tag fails the run. The decisions and argv live in `tools/sxrelease_identity_lib.sa`; `./sx release-identity` runs the same resolution without packaging or calling `gh`. Evidence: `./sx target test-release-identity` executes 3 wiring facts, 30 pure decision/argv/parser facts and 9 real `./sx release-identity` sessions against a recording mock `git`/`gh` PATH (new tag, dispatch mismatch, tag mismatch, matching tag, annotated tag, tag-push event, unreadable remote, unresolvable HEAD, no dispatch commit), including \"the identity audit never runs `gh`\" and \"no archive/publish command is printed on failure\"; `test-ci-shape` now requires acceptance before publication, identity before packaging, and the argv in the identity module. Reopen only if a new publication path is added that bypasses `rl_identity_problem`/`rl_published_problem`.

### R19 — preserved register cell

**State at last register edit:** **Developer loop: REPL, project scaffolding, project tests — landed 2026-11-10; profiler landed 2026-11-12; debugger landed 2026-11-17; source line table, conditional breakpoints and inline SYSCALL VM support landed 2026-11-22; register/memory watchpoints landed 2026-12-25; per-line debugger profiler landed 2026-12-25; bounded core dumps landed 2026-12-25; per-function debugger profiler landed 2026-12-25; reverse execution landed 2026-12-27; memory profiler landed 2026-12-27; variable names landed 2026-12-28**

**Required evidence and increment ledger:**

`tools/sxrepl.sa`, `tools/sxcli.sa`, `tools/sxbench.sa` and `tools/sxirexec.sa` (`debug` / `debug-bundle`) cover the interactive/scripted developer loop. **Fifth step (2026-11-22):** `tools/sxemit_lib.sa` / `tools/sxpipeline_lib.sa` emit `SX_LINE_MAP` (`lines.map` + `lines.map.src`) with zero code/data byte overhead when unset; `sxirexec debug` loads the line table automatically for `line` (`l`) and `break line <n>`, supports register-conditional breakpoints (`if <reg> <op> <val>`), and executes inline `SYSCALL` (`SYS_write` fd 1/2, `SYS_exit`) plus `JP`/`JNP` in user IR (`mode == 1`). Pinned in `selfhost/debug_tests/cond_line.session.want` while keeping `fact.session.want` and `stdin.session.want` byte-for-byte unchanged. **Sixth step (2026-12-25):** `sxirexec debug` watchpoints — `watch <reg>` and `watch mem <addr>` snapshot a register (hi/lo) or 8 VM bytes, stop before the first instruction after the value changes (snapshot refreshed on fire, so `continue` cannot retrigger), with `unwatch` and `watches` for management; up to 16 slots. Pinned in `selfhost/debug_tests/watch.session.want` under `test-ir-exec`; the three earlier sessions remain byte-for-byte unchanged. **Seventh step (2026-12-25):** per-line profiler in `sxirexec debug` — with a line table loaded, every visited instruction is bucketed by source line (`dq_prof_counts`, indexed by 1-based line) and `prof`/`profile` prints the total plus the top 10 lines (ties keep the smaller line); counts are exact retired-instruction counts, so they pin byte-for-byte. Pinned in `selfhost/debug_tests/prof.session.want` under `test-ir-exec`; all four earlier sessions remain byte-for-byte unchanged, and plain (non-debug) runs are untouched. **Eighth step (2026-12-25):** bounded core dumps — `core` writes `<workdir>/core.txt` (`sxcore 1`): ip/source offset/depth/retired/stop counters, flags, return stack innermost-first, all twenty registers as 64-bit hex, and per region (data/stack/heap) length + byte sum + first 256 bytes in hex. Sums cover every byte; hex previews are capped, so dumps stay small and deterministic. Pinned in `selfhost/debug_tests/core.session.want` + `core.dump.want` under `test-ir-exec`; all five earlier sessions byte-for-byte unchanged. **Ninth step (2026-12-25):** per-function profiler — the IR loader records a function table from the `; --- make NAME[i] at ... ---` markers `emit_to_ir` writes (name + instruction index at parse time; slot 0 is the entry code), every visited instruction is bucketed by the last function whose start is <= its ip, and `proff` prints the total plus every nonzero function (ties keep IR order). Names travel as one newline-joined blob because Sayanox lists hold numbers only (`dbg_fn_name_at` extracts the nth). Pinned in `selfhost/debug_tests/proff.session.want` under `test-ir-exec` (fact 243 / total 147 / main 16 / entry 5 at the line-25 stop, summing to the line profiler's 411 visits); all six earlier sessions byte-for-byte unchanged. **Tenth step (2026-12-27):** reverse execution — while debugging, every visit snapshots its pre-execution state (ip, flags, 20 registers, return stack) into a 4,096-entry ring (110 numbers/snapshot; depth > 64 not recorded); `back [n]` restores the state n visits ago, truncates newer history, and re-executes (breakpoints refire on replay). Memory writes and program output are not undone — register-level rewind for inspection; re-executed visits count in the visited/profiler counters. Compiler quirk found en route: plain-variable assignments deep inside the command loop do not reliably reach the execution-loop head, so the handler only stashes the target slot in `dq_dbg_st[9..10]` and the restore runs in the post-loop block (see the gate log). Pinned in `selfhost/debug_tests/rev.session.want` under `test-ir-exec` (entry-stop refusal; ip4→ip2 rewind replayed twice; 426 = 421 base + 5 replay visits); all seven earlier sessions byte-for-byte unchanged. **Eleventh step (2026-12-27):** memory profiler — byte counters per region (data/stack/heap x read/write) in the VM byte helpers, gated by the global `vm_mem_on` (on only while an instruction executes under the debugger; off inside the stop block so watch checks and `mem`/`core` reads are not counted; plain runs pay nothing). `profmem` prints the total plus per-region read/written counts; qword accesses count as their 8 byte accesses. Pinned in `selfhost/debug_tests/mem.session.want` under `test-ir-exec` (1,408 bytes at the line-25 stop: data 64/120, stack 608/616, heap 0/0); all eight earlier sessions byte-for-byte unchanged. **Twelfth step (2026-12-28):** variable names — `native_aot` gains an env-gated `SX_VAR_MAP` seam: at each function end the emitter sweeps params (fn table) and locals (g table, param slots skipped) as `func name rbp-offset kind` lines to `vars.map`; recording never touches `est`, so codegen is byte-identical. The debugger loads the map in the work dir, resolves `print <var>`/`vars` against the current function (later records win; globals excluded), and reads `BP+offset` (numbers as f64 values, other kinds as raw bits in `reg` format). Two bugs found en route: locals are allocated inline by the `hold` emitter as well as `for_slot_em` (hence the end-of-function sweep, the single complete point), and `dbg_num` double-negated negative tokens (`parse_signed_dec` already applies the sign) — latent until signed frame offsets were parsed. Because `sxc_native`'s closure includes the emitter, the anchor was rebuilt through the 3-stage fixed point and `bootstrap/native.sha256` refreshed; `./sx verify-entry` passes on the new anchor. Pinned in `selfhost/debug_tests/vars.session.want` under `test-ir-exec`; all nine earlier sessions byte-for-byte unchanged. **Still open on this row:** variable types are recorded (`kind`) but not yet shown per-variable, no machine-binary debugger, and no `readline` keybindings in the REPL.

### R20 — preserved register cell

**State at last register edit:** **`sxisaexec` AArch64/RV64 coverage gaps the 2026-11-23 probe work located (opened 2026-11-23; item 1 FIXED 2026-11-23; items 2 PARTLY and 4 FIXED 2026-11-24)**

**Required evidence and increment ledger:**

Four, each found while pinning the AArch64 ISA and deliberately not folded into the increment that found it. (1) *Fixed 2026-11-23:* the AArch64 divide was 32-bit in both widths -- block 6 read only the low halves of `Rn`/`Rm`, divided with `div_u32`/`div_s32_arm` and wrote through `set_arm_w`, so `UDIV`/`SDIV` with `sf = 1` answered the low half and left the high one clear, and it was *accepted* rather than refused. `a64_div`/`a64_sdiv` now divide in the `(lo, hi)` pair domain (see [the gate log](gate-logs/2026-11-23-aarch64-64bit-divide.md)), pinned by 25 generated rows with an independent limb model and 15 negative controls. (2) *Partly fixed 2026-11-24:* RV64 executed `mulw`/`divuw`/`remuw` only and had no 64-bit `mul`/`mulh`/`div`/`rem`. `rv_m64` and `rv_div64` now implement `MUL`/`MULH`/`MULHSU`/`MULHU` and `DIV`/`DIVU`/`REM`/`REMU`, with an RV64 twin image (`isa_rvmul.riscv64.elf`) covering `MULH`, `MULHU`, `MUL` and `DIVU` (see [the multiply-high gate log](gate-logs/2026-11-24-aarch64-multiply-high.md)). Still open: `MULHSU`/`DIV`/`REM`/`REMU` share exercised code paths but no row names them directly, and the 32-bit `MULW`/`DIVW`/`REMUW` words are unchanged. (3) The scalar FP probes pin loads, `FMOV` and `FCVTZS`/`FCVTZU` per case; `FADD`/`FSUB`/`FDIV` keep the older whole-image fixture, where one wrong result can hide behind another. (4) *Fixed 2026-11-24:* `SMULH`/`UMULH` were not decoded. Block 5 tested bit 23 instead of bit 22, so `SMULH x10, x7, x8` ran as `SMADDL` and returned bits 63:0 instead of 127:64 -- a silently wrong answer, the same class as item (1) -- while `UMULH` was refused outright. Both words now decode through `a64_mulh` on bit 22 with `Ra == 11111`, `sf == 1`, pinned by a 7-row image covering all four sign combinations, with `op31 = 011/100/111` refused explicitly. The original 'refuse it' framing was superseded: these are real instructions and the evidence supported decoding them. See [the gate log](gate-logs/2026-11-24-aarch64-multiply-high.md). Refusal of unknown words was checked directly and is in place on both `main` and this branch (patching word 0 of a fixture with each of `UDF`, `0xFFFFFFFF`, `MRS`, `BRK`, `DSB`, `LDXR`, `STP`, `LDP`, `ORR v.16b`, `FCMP`, `FMADD`, `RBIT` exits 1 with an `illegal or unsupported instruction word` diagnostic), as is the refusal of unallocated shapes *inside* decoded groups, which `main` lacked. Each remaining item needs the evidence bar item (1) used: an independent model of the operation, a per-case probe the generator can also emit one case at a time, and a negative-control matrix in which every deliberate break is caught by a named case. **Closed 2026-12-25 (items 2 and 3):** `tb_rv_mul_elf` now names `DIV`/`REM`/`REMU` on the original 64-bit pair, `MULHSU` on the swapped pair (where it differs from `MULH` — the first pair cannot discriminate the two), the architectured `INT64_MIN / -1` DIV/REM pair, and the OP-32 forms `MULW`/`DIVW`/`REMW`/`DIVUW`/`REMUW` on low halves `0x80000008`/`7` chosen so signed and unsigned answers differ in every row; expected values were derived with an independent Python model (11-bit chunk tables) before encoding. `t_arm_isa_fp_elf` gains five per-case `FADD`/`FSUB`/`FMUL`/`FDIV` double rows (including `1.0 / 0.0 = +inf`) that compare raw result bits one operation at a time, generated from encodings validated against the probe's existing known words. Falsifiability was checked by mutating one expected pattern in each generated image: `./tools/sxisaexec` then exits 1 with exactly one counted mismatch, and exits 0 on the unmutated image. `./sx target test-sxisaexec` passes (`SXISAEXEC-PARITY-OK`); see [the gate log](gate-logs/2026-12-25-r20-rv64-fp-direct-rows.md). R20 is closed as scoped; unknown/unallocated-word refusals remain in place.

### Increment log - 2026-11-24 (`SMULH`/`UMULH` and the RV64 M extension, R20 items 2 and 4)

- Scope: AArch64 `SMULH`/`UMULH` decode, and the RV64 64-bit integer M extension.
  This was originally planned as a *refusal* of the two AArch64 words; the probe
  showed they are real instructions with a silently wrong answer today, so the
  increment decodes them instead. **No refusal-matrix count moves.**
- The defect: block 5 tested bit 23 where the discriminator is bit 22, so `SMULH`
  ran as `SMADDL` and answered bits 63:0 of the product instead of 127:64, and
  `UMULH` was refused. `op31 = 100` was also silently answerable and is now
  refused explicitly, in a clause that keeps `op31 = 101` (UMADDL) working.
- Three negative-control lessons, all recorded in the gate log because the first
  version of each control was a claim rather than coverage: NC1 (`Rm`
  correction) could not fire until the fixture gained a positive x negative row;
  NC4 (`op31 = 100` refusal) could not fire until the control images ended in a
  real `exit(0)`, because "accepted then ran off the end" and "refused" both
  exited non-zero; and NC5 (RV64 `MULH`) could not fire at all until the RV image
  was made to move its failure counter into `a0` -- it had been exiting 0
  unconditionally, so the whole RV half was unfalsifiable.
- Two emulator defects in code written for this increment were found by making the
  probe able to fail: `rv_m64` transposed the two words of the high half, and
  `signd` was inverted so `DIVU`/`REMU` behaved as signed. Neither shipped.
- Still open on R20 after this: `MULHSU`/`DIV`/`REM`/`REMU` have no row that names
  them directly, the 32-bit `MULW`/`DIVW`/`REMUW` words are unchanged, and item 3
  (per-case FP arithmetic) is untouched.

### Increment log - 2026-11-23 (64-bit `UDIV`/`SDIV` in `sxisaexec`, R20 item 1)

* **The divide gap was a silent-wrong, not a refusal.** `tools/sxisaexec.sa` decoded
  `UDIV`/`SDIV` at both widths but executed both through `div_u32`/`div_s32_arm` and
  `set_arm_w`, so a 64-bit quotient above 2^32 and any negative 64-bit quotient came
  back wrong while the image still exited 0 -- every quotient at or above 2^32 and
  every negative 64-bit quotient's sign. `main` behaves identically; the probe
  work that opened R20 is what located it.
* **`a64_div` / `a64_sdiv`.** Restoring long division over `(lo, hi)` u32 pairs, one
  dividend bit per iteration, so no value needing more than 53 bits is ever held as
  one `num`;
  signed is magnitudes plus a sign fix-up, which is why the most-negative quotient
  (`INT64_MIN / -1`) and a zero divisor need no special case beyond the architectured
  zero. `sf == 0` keeps the old
  32-bit path and the zero-extend. `native32` needed no change: it refuses `/`
  outright and never emits a divide, so this is emulator coverage, not a lowering.
* **The probe is generated by Sayanox, from Sayanox source, in the gate file.** The
  language has no hex literal and a `num` cannot hold 2^64 - 1, so operands are hex
  text parsed into 16-bit limbs; 25 rows carry their own expectation and an
  independent limb model (`t_dv_uq`/`t_dv_sq`) re-derives every quotient and refuses
  the file unless `q * d + r == n` and `r < d`, and the row's operands are 64-bit
  pairs the model itself assembles. The gate image and the 25 single-row
  images come from one walk (`t_div_rows(code, want)`), and `t_div_table_walk` proves
  the rows tile the image, so attribution cannot drift from what is run.
* **Negative control, 15 mutants.** Every deliberate break of the divide path is now
  caught by a named row. The first 22-row table missed two of them outright: dropping
  the borrow in the divide subtract changes no quotient in that set, so both borrow
  mutants ran green -- which is what the three searched borrow-sensitive rows (20, 21,
  22, each measured firing the borrow) are for.
* **A branch proven dead, then deleted.** The shift-overflow carry in `a64_div` never
  fires, because after each shift the running value is a *prefix* of the dividend and
  the subtract only lowers it, so it cannot exceed 2^64 - 1 whatever the divisor is.
  Measured as well: every operand pair at 6, 8 and 10 bits, 256x255 at 8 bits, 200k
  random 12-bit pairs, 400k structured 64-bit pairs -- zero firings. The branch is
  gone and a comment states the bound instead, because a branch no probe can reach is
  a claim, not coverage.
* `test-sxisaexec`, `test-native32`, `test-native-arm64` and `test-native-riscv64`
  pass and `./sx migration` reports 241/241. Full evidence, including the mutant
  table: [the gate log](gate-logs/2026-11-23-aarch64-64bit-divide.md).

### Increment log - 2026-11-23 (native32 file I/O; AArch64 ISA coverage in the emulator)

* **`read_file` / `write_file` on i386, AArch64 and RV64IM.** One shared routine
  per builtin, reached by `call` from every call site, with arguments and results
  in one lazily reserved 4129-byte data block (path, text, descriptor, counts, a
  4096-byte read buffer and a newline byte), so no call site needs a frame and a
  program that never names a builtin emits neither block nor routine. The read
  stops at the first NUL like every other string value, so `sx_read` and the
  generated image agree; a failed open gives the empty string and a failed write
  gives 0. Two refusals cover what the target cannot express: a variable path and
  a numeric text. Fixture `selfhost/native32_tests/file_io.sa` (six execution
  paths, `file_io.want`, reviewed AArch64/RV64IM goldens, i386 12735 bytes).
* **AArch64 coverage in `tools/sxisaexec.sa`.** `main` refused most of what the
  new lowering emits -- any `UBFM`/`SBFM`/`BFM`/`EXTR`, `CSEL` at 64 bits, every
  `H`/`B`- or signed load, `FMOV` between the general and FP registers, `ADRP`,
  `BR`/`BLR` -- and where it did decode it was sometimes wrong: the 3-source block
  multiplied the low halves only, so `MADD` lost everything above 2^32 and
  `SMADDL` looked like `UMADDL`; `CSETM` was swallowed by the `CSINC` shape and
  answered `+1`; `LDR S` filled `V<n><63:32>` with ones. This step adds the missing
  decoders (bit-field and `EXTR` with the wrapping form's clip-extend-shift order,
  the whole `CSEL` group with its aliases, half/byte and signed accesses, `FMOV`
  both ways, `FCVTZS`/`FCVTZU` at four shapes with saturation, `BR`/`BLR`/`RET`,
  `ADR`/`ADRP`) and fixes those three.
* **Method and pinning:** 71 single-instruction probes in six images, each compared
  against QEMU user-mode ARM64 (Unicorn) with the hand-written expectation as the
  third column and emulator-vs-QEMU as the arbiter -- three of those expectations
  turned out to be the wrong ones. The images are now committed as
  `t_arm_isa_*_elf()` builders in `tools/sxisaexec_test.sa`, run by
  `test-sxisaexec`, with seven negative controls (one per decoder group) each
  making exactly one image fail, and the `main` build failing the same images for
  the reasons above. The compiler's own `cset` encoding and every AArch64 golden are
  unchanged: `main` already computed `CSINC` as "Rn on the true arm, Rm + 1 on the
  false one", which is the rule this step generalises, and the committed
  `file_io.arm64.elf` run under the new emulator prints exactly `file_io.want`.
* `test-sxisaexec`, `test-native32`, `test-native-arm64` and
  `test-native-riscv64` pass; `./sx migration` reports 241/241. R02 stays open
  (structs, growing lists, FP lowering, GC) and R20 records what this increment
  deliberately left undone; R20 item (1), the 32-bit-only AArch64 divide, was closed
  on 2026-11-23 by the step below.

### Increment log - 2026-11-22 (Sayanox-original constructs across 8 execution paths; O(N log N) INI; json_deep unquotable-key refusal; debugger line table & conditional breakpoints)

* **Four Sayanox-original language constructs across all backends:** value
  pipelines (`EXPR |> CALLEE(ARGS...)` with `_`), lexical state transactions
  (`trial` / `rewind` / `otherwise`), bounded fixed-point loops (`converge VAR
  within BOUND`), and self-healing `invariant` contracts compile and execute
  identically across `compiler_min --seed-profile`, `gen2`/`gen3`, `native_aot`,
  `sxc_native`, `sxirexec` (portable IR VM), and `native32` (`i386`, `arm64`,
  `riscv64`), pinned against `selfhost/sayanox_next_parity.want` in
  `test-ir-exec` and `test-sxisaexec`. Supported in `sxfmt --syntax`,
  `sayanox_lsp` (including diagnostic-scoped quick fixes for `SX1002`--`SX1004`
  and `SX1006`), and `grammars/sayanox.tmLanguage.json`.
* **R07 — `stdlib/ini.sa` O(N log N) rewrite & 1,023/1,024 scale oracle:**
  replaced quadratic byte-by-byte string accumulation with balanced binary-tree
  slicing and chunked assembly, and added `selfhost/stdlib_ini_scale_test.sa` +
  `selfhost/stdlib_ini_scale.want` into `test-stdlib-ini`.
* **R07 — `stdlib/json_deep.sa` unquotable-key creation refusal:** `jp_set_str`,
  `jp_set_raw`, `jp_set_num`, and `jp_set_bool` now verify `jw_can_quote` on
  every newly created object key before materializing missing intermediate or
  leaf objects, pinned in `selfhost/stdlib_json_put.want`.
* **R19 — debugger source-line table, conditional breakpoints & inline SYSCALL:**
  `SX_LINE_MAP` maps emitted code offsets to 1-based source lines without
  changing emitted code/data bytes; `sxirexec debug` gains `line` (`l`),
  `break line <n>`, and `if <reg> <op> <val>` conditional breakpoints, pinned by
  `selfhost/debug_tests/cond_line.session.want`.

### Increment log - 2026-11-17 (source-level debugger over the portable IR VM)

* **R19 — the debugger the row listed as missing:** `tools/sxirexec debug` /
  `debug-bundle` run the *same* interpreter the 4-way parity gates use, with a
  stop test, breakpoints (by `prog.ir` source offset or instruction index),
  stepping, step-over-a-call, register and memory reads, a call-stack backtrace
  and a per-session instruction count. The debugger state is a small number
  list and a preallocated breakpoint table, so the loop only ever writes list
  elements and the debugger cannot shadow the program's own registers.
* **One loop, not two:** the stop test is guarded by `dbg_on`, which is 0 when no
  script is given; the plain `run`/`compile-and-run` paths are byte-identical
  before and after (the existing 4-way parity and `native == IR VM` cases in
  `test-ir-exec` are unchanged and still pass).
* **Two transcripts are pinned, plus a negative control:** `fact.session` and
  `stdin.session` (stdin mode, ending in `quit`) are compared with reviewed
  `.want` files, the debugged program's output is compared with a native build,
  and a session path that does not exist must fail the run.
* **Two honest limits found while writing it:** a session cannot report source
  lines because the emitter records byte offsets, and it cannot report variable
  names because the portable IR has no debug information. Both are written down
  in [DEBUGGER](DEBUGGER.md) instead of being approximated.
* **One compiler hazard found by the debugger's own hex formatter:** `x = x / 16`
  is floating-point division, so a digit loop that divides without subtracting
  the digit first does not terminate on a double. The module's own hex printer
  now subtracts first (`(x - d) / 16`), the same rule `stdlib/regex.sa` already
  follows, and the comment says why.

### Increment log - 2026-11-13 (native32 string parameters and results)

* **R02 — string parameters and `-> str` results:** the largest single gap in the
  native32 subset after recursion. Mixed `num`/`str` parameter lists work because
  displacements are computed from pushed-word widths (a pair is two words), and
  string arguments are copied into compact local pairs by the prologue because a
  64-bit push is 16 bytes while a pair's fields are 4.
* **One shared return pair is enough:** the caller copies it out immediately
  after the call, before any other call can run, so `f(g(x))` and recursion are
  sound without a per-call result area. `strrec` pins recursion; `str_depth_cap`
  pins that the 64-frame cap still exits 1 with no output.
* **Six-way agreement:** `strfn`, `strrec` and `strarity` match byte-for-byte on seed-min,
  gen2, native_aot/x86-64, the IR virtual machine, i386, AArch64 and RV64IM —
  seven distinct paths, because the fixtures are in both `test-native32`'s
  container lane and `test-sxisaexec`'s six-way emulator list. Reviewed ARM64/RV64 goldens, pinned
  i386 sizes (8608 / 8433 / 8572), refusal matrix 52 -> 64. Every pre-existing golden and
  all eleven pinned i386 sizes are byte-identical, so the change is additive.
* **Three real defects this increment exposed:** a `-> str` call in a numeric
  operand position was silently accepted and pushed a pointer as a number; a
  literal used as an argument or return value lacked the trailing newline that
  `show` writes (it prints length + 1 bytes), so it printed a byte of garbage;
  and the result copy used `abs_pair_to_frame` for an absolute destination, which
  inside a body routes through the frame and lost every nested result. The first
  two were invisible to the positive fixtures and only appeared when the type
  matrix and the recursion fixture were written.
* **Still open in R02:** aggregates (lists/structs), FP lowering, file/runtime
  APIs, GC, and `concat` in general expression positions.

### Increment log - 2026-11-13 (Unicode text layer; work-register repair)

* **R07 — Unicode text layer:** `stdlib/utf8.sa` and `stdlib/utext.sa` add strict
  RFC 3629 UTF-8 and code-point-aware text over it. Overlong forms, UTF-16
  surrogates and scalars above U+10FFFF are refused. `u8_sanitize` implements the
  Unicode maximal-subpart rule, so a truncated `E0 A0` yields one U+FFFD while the
  surrogate `ED A0 80` yields three; this matches Python's
  `errors="replace"`, which produced the frozen oracle. `ut_trim` uses the exact
  `White_Space` property (NBSP/NEL/ideographic space trim; ZWSP and BOM do not).
  Two fixtures, 1,447 expectations, three backends, all byte-identical.
* **Limits stated rather than implied:** a character is one code point, not a
  grapheme cluster; case mapping is ASCII-only; there is no normalization and no
  display width. Strings stay NUL-free, with a byte-list escape hatch.
* **Search is single-pass:** `ut_index_of`/`ut_count` first re-sliced from byte 0
  for every candidate index, costing 7.6 s on a 6 KB string and, being quadratic,
  minutes at the 65536-byte cap. They now walk byte boundaries once and compare
  bytes in place: 0.014 s for the same input, identical results, with
  boundary-alignment and non-overlapping-count cases frozen into the oracle.
* **Two portability defects the cross-backend run exposed:** `%` inside a list
  literal is emitted as `double % double` by seed-min (invalid C), so `u8_bytes`
  computes each byte into a `hold` first; and a diamond `use` declares every
  function twice, so `utext` names its dependency without importing it, matching
  `money.sa` over `decimal.sa`. gen2 and native_aot accepted both forms, so only
  the three-backend rule caught them.
* **R01 — work-register repair:** `docs/REMAINING_WORK.md` contained 33 literal
  backslash-n sequences where markdown structure was intended, collapsing the
  entire work register into a single 26,920-character line that rendered as one
  paragraph instead of a table. All 19 rows are separate lines again, the
  legitimate `\r` escape reference is untouched, and `test-doc-claims` now pins
  both the absence of literal backslash-n and the presence of the R01/R07/R19
  rows. The same sequences in `STDLIB.md`, `NATIVE32.md` and `REGISTRY.md` are
  real escape examples inside code spans and were deliberately left alone.

### Increment log - 2026-11-15 (CSV dialects; condition-miscompile audit)

* **R07 - CSV dialect maturity:** `stdlib/csv.sa` gains `csv_delim_ok`,
  `csv_parse_row_d`, `csv_is_valid_row_d`, `csv_write_row_d` and
  `csv_needs_quote_d`; `stdlib/csv_table.sa` gains `ct_parse_d`/`ct_write_d`.
  The comma API delegates to the same cores with delimiter 44, so existing
  behaviour and oracles are unchanged. Delimiters are TAB or printable ASCII
  33..126 except the quote byte; space, CR and LF are refused. Quoting is
  per-dialect and the packed table format is delimiter-independent, so tables
  convert between comma/TAB/semicolon/pipe with cells preserved.
  `selfhost/stdlib_csv_dialect_test.sa` pins 473 checks against Python's own
  `csv` module on seed-min/gen2/native_aot through `test-stdlib-next`;
  `examples/csv_dialect.sa` demonstrates a TSV export rewritten as semicolon
  and comma CSV. Two divergences are documented rather than hidden: a
  sole-empty-field row writes as the empty string (Python writes `""`), and
  Python's writer only quotes CR/LF when its terminator contains them, so the
  oracle writes full records and strips CRLF. Still open for CSV: streaming
  parse, Unicode-aware text, and dialect sniffing.
* **Audit, no fix claimed:** the gen2 `while i < len(x) and f(x,i) != k`
  miscompile recorded during the vNext increment **does not reproduce** on this
  tree. The shape emits correct C, the un-hoisted `winpath` variant agrees with
  the hoisted one, and a 21-check precedence sweep matches an independent
  oracle on gen2 and native_aot. The `hold n = len(...)` workaround is left in
  place as harmless. The sweep is promoted to a tracked gate oracle,
  `selfhost/stdlib_condition_precedence_test.sa` (21 checks on seed-min/gen2/
  native_aot via `test-stdlib-next`), so a reintroduction fails a gate. No
  compiler change and no correctness claim beyond those checks.

### Increment log - 2026-11-13 (mature exact-decimal surface)

* **R07 — decimal maturity:** `stdlib/decimal.sa` gains `dec_abs`, `dec_sign`,
  `dec_is_zero`/`dec_is_negative`/`dec_is_integer`, ordering predicates
  (`dec_eq`/`dec_lt`/`dec_le`/`dec_gt`/`dec_ge`), `dec_min`/`dec_max`,
  `dec_trunc`/`dec_floor`/`dec_ceil`, `dec_mod`, `dec_pow` and `dec_to_fixed`.
  All are exact (no IEEE conversion), reuse the existing digit primitives, and
  keep the 256-digit bound. `selfhost/stdlib_decimal_mature_test.sa` pins 201
  checks against an independent Python-`Fraction` oracle on seed-min/gen2/
  native_aot through `test-stdlib-next`; `examples/decimal_money.sa` reconciles an
  invoice split to the exact cent. Irrational/transcendental operations are out
  of scope by design. This matures the decimal third of R07; JSON/CSV maturity,
  precise GC and complete guarded CI remain open.

### Increment log - 2026-11-13 (vNext stdlib and executable decimal controls)

* **R07 — focused stdlib depth:** `stdlib/result.sa`, `stdlib/deque.sa`,
  `stdlib/fs_safe.sa`, `stdlib/task_pool.sa` and `stdlib/winpath.sa` add explicit
  numeric results, a persistent ring deque, checked filesystem helpers, a bounded
  child-process pool, and lexical Windows/POSIX path helpers. The portable oracle
  runs on seed-min/gen2/native_aot; the filesystem/process oracle runs on
  gen2/full native because seed-min and bounded native_aot lack those runtime
  builtins. Both are wired into `test-stdlib-next`. This is not mature
  threads/async, atomic filesystem replacement, or a Windows/macOS/Android runtime.
* **R07/R02 — decimal negative controls repaired:** the 2026-11-12 fixture was
  inert/invalid (nonexistent `decimal_*` aliases, no entry-point execution) and
  was not run by the claimed gate. It now uses the real `dec_*` API and is
  executed by `test-stdlib-next` on seed-min/gen2/native_aot with an exact oracle.
  This repairs the missing regression; it does not close R07 or replace complete
  guarded CI.
* **R19/tooling — LSP completion:** completion now includes document/import
  symbols and namespaced module members with prefix filtering, pinned by
  `test-lsp-ide`. It is still lexical completion, not a semantic completion
  engine, debugger, or profiler.

### Increment log - 2026-11-12 (decimal negative controls) (superseded by the 2026-11-13 repair above)

* **R07/R02 — decimal negative controls (division-by-zero and 256-digit overflow) added:**
  `selfhost/full_language_tests/decimal_negative_controls.sa` and
  `selfhost/full_language_tests/decimal_negative_controls.want` now pin the
  refusal behavior of `stdlib/decimal.sa`. The gate `test-full-language-readiness`
  (or `test-stdlib-next`) executes these controls. `selfhost/full_language_tests/README.md`
  is updated with the increment log. This completes the missing regression tests
  identified in the earlier review. The documentation consistency increment (R01)
  now tracks these files in the `test-doc-claims` suite.

### Increment log - 2026-11-04 (release publication identity)

* **R03 — returned-evidence recheck (external supply still missing):**
  `tools/sxddc.sa` now has `verify EVIDENCE_DIR [REFERENCE]`, the executable
  form of protocol step 7: it refuses complete-looking receipts whose artifacts
  disagree (`stage2` vs `bootstrap/sxc_native.bin`, `entry` vs `sx`), whose
  review changed after the receipt, whose own reference record disagrees with the receipt.

### Increment log - 2026-11-15 (library pack)

* **R07 — stdlib breadth:** ten new modules (`set`, `heap`, `intmath`, `graph`,
  `text_metric`, `text_wrap`, `base32`, `net`, `template`, `money`) add
  persistent collections, checked integer math, bounded graph algorithms,
  byte-text metrics/wrapping, RFC 4648 base32, IPv4/CIDR/hostname validation,
  safe templates and exact decimal money helpers. Nine split fixtures carry 1,617 frozen
  expectations computed outside Sayanox and pinned as `.want` bytes; all match
  on seed-min, gen2 and native_aot through `test-stdlib-next`. `examples/library_pack.sa` demonstrates the pack. This is
  bounded in-memory/library depth, not sockets, Unicode text, transactions,
  precise GC, or closure of R07.

### Increment log - 2026-11-17 (bounded byte regular expressions)

* **R07 - patterns without a host engine:** `stdlib/regex.sa` is a backtracking
  VM over a flat code list, not a recursive matcher, so matching depth is the
  pattern's nesting and never the subject's length. Code is emitted with
  relative jumps computed from each fragment's own size, which avoids
  backpatching in a language whose lists cannot be assigned element by element
  on every backend. Captures live in an append-only arena of fixed-width
  vectors: a save appends a copy with one slot changed and the alternative
  stack stores only the arena offset, so backtracking restores captures without
  mutating anything.
* **Python's preference order, not POSIX's:** alternatives are tried left to
  right, `a*` is greedy, `a*?` is lazy, and `rx_full` compiles an end-of-subject
  test *inside* the program so the VM backtracks out of a shorter alternative
  (`a|ab` fullmatches `"ab"`). `rx_find_all` implements Python's post-3.7
  empty-match rule: after an empty match the search resumes at the same offset
  with an empty match refused, which the first implementation got wrong and the
  fuzz corpus caught on `.*?`.
* **Refusals are the feature.** Backreferences, lookaround, inline flags, named
  groups, possessive quantifiers, POSIX classes, unknown letter escapes,
  inverted ranges and unterminated constructs are refused instead of
  reinterpreted; `[[:alpha:]]` silently becoming a class of `[`, `:`, `a`, `l`,
  `p`, `h` was a real defect in the first draft. An unbounded repetition whose
  body can match the empty string is refused too, because that is the shape
  that loops forever in a backtracking engine.
* **Limits, stated:** 200-byte pattern, 1024-byte subject, 16 groups, 256
  matches per find-all/replace, 250,000 steps per anchored attempt. Budget
  exhaustion answers -1, apart from "no match" (0), and a whole search costs up
  to `len(subject)+1` attempts, which the documentation says rather than hides.
* **Oracle:** 288 frozen expectations; 256 computed outside Sayanox with Python
  3.11 `re` in `re.ASCII` mode and 32 hand-written contract rows for the
  refusals and limits. Fuzzing beyond the fixture (3,520 pattern/subject rows
  and 720 replacement rows, not tracked) found four defects: a class after a
  group reset the group count, unset groups started at 0 instead of -1, an
  invalid `{m,n}` fell back to literal text, and fullmatch could not backtrack
  into a longer alternative.
* **Portability:** the fixture is plain portable Sayanox - no list element
  assignment, no parenthesised string index in a condition, no `%` inside a
  list literal - so seed-min, gen2 and `native_aot` produce identical bytes.
  Three seed-min restrictions were hit while writing the module and are recorded
  by the code itself: an index by a call result inside a condition, a
  parenthesised expression whose first token is a string or list, and a
  parenthesised index inside a numeric expression.
