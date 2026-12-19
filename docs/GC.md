# Sayanox memory management

## Empty-heap cache release (2026-10-31)

The C-output free lists no longer retain blocks while the managed heap is
empty. Previously `sx_gc_collect` returned before trimming whenever no block was
registered, so a program that dropped every value kept its cache forever: two
blocks per size class through 64 KiB, i.e. `2 x 32 x (2^15 - 1) = 2,097,152`
bytes across classes 0..14. An empty collection now still trims, and the trim
keeps nothing when `sx_gcall` is null, so that cache goes back to the allocator.

Measured by `tools/sxgc_pool_lib.sa`, which is generated from the actual emitted
runtime and compiled at O0, O2 and ASan+UBSan (leak detection off, plus a forced
fake-stack mode): before any managed allocation exists it injects four blocks in
each of the fifteen classes (4,194,176 cached bytes), collects, and asserts that
every free list is empty and every block was freed exactly once. The same probe
fails against the previous emitter - assertion `sx_gfree[c]==0`, exit 134 - so
it is a real control and not a restatement of the new code. The previous
cache-policy assertions (two per class through 64 KiB while a heap is live,
oversized classes always freed, warm reuse, alias survival, no double free) are
unchanged. `gc_runs()` now counts an empty collection, because it does work;
`gc_live()` accounting is untouched because cached blocks were never counted as
live bytes.

Still open, and not implied by this change: the collector is not precise, an
empty-heap release is not a bounded-heap guarantee for arbitrary live heaps, it
is not an RSS-return promise, and a program that keeps one live block keeps the
two-per-class cache. Allocator overhead, fragmentation, conservative false roots
and genuinely live data still count against the heap. See R04 in the
[remaining-work register](REMAINING_WORK.md).

## C-output free-pool limit (2026-10-29)

After sweeping and rebuilding membership, both C-output runtime branches now
trim their size-class free lists: retain at most two blocks per class through
64 KiB, release all larger free blocks with `free`. This bounds the cached
payload/header block sizes below 256 KiB, excluding allocator overhead, live
objects, registry/sort metadata and conservative false roots. It is not an RSS
return guarantee or an arbitrary-program bounded-heap claim. Seed and native
allocator policies are unchanged. `gc_live()` keeps its existing live-block
accounting; released cache bytes are not added to its public counters.

`test-gc` runs an actual-emitted-runtime probe maintained in
`tools/sxgc_pool_lib.sa`: intercept real frees for 60 blocks across 15 classes,
add an unrelated pre-existing warm block, check the sweep hook, per-class caps,
tracked-block free-versus-membership consistency, idempotence, exact warm reuse and live
list/data aliases at O0/O2 and ASan+UBSan (leak detection off). Both the full
and list-only runtime emitters are covered by focused development checks.

### ASan fake-stack root discovery (2026-10-30)

The remote sanitizer probe exposed a separate root-discovery bug: ASan can
move address-taken local roots (including the stack anchor and `jmp_buf`) to
its fake stack. Scanning only the apparent local-address interval could then
reclaim a live list and reuse its header as a string. This is reproducible
with `detect_stack_use_after_return=1`; it is not a free-pool cap violation.

Both C-output emitters now map a fake-stack anchor back to its real frame,
scan the real caller frames plus the saved registers, and use ASan's public
fake-stack interface to scan referenced live fake frames. Poisoned words are
still skipped and actual loads remain instrumented. The existing sanitizer
mode is unchanged; an additional mandatory probe forces fake-stack mode on.
No sanitizer suppression, root pinning in the probe, cap relaxation or
ci-guard change is used. Full CI acceptance subsequently passed on main
`7e1bfec` (run [41017856651](https://github.com/sayan9168/sayanox/actions/runs/41017856651));
see the [checkpoint evidence](gate-logs/2026-10-30-gc-full-v1.md).

Sayanox has two runtimes, and which one a program gets depends on which
backend compiles it.

## Seed fake-stack root reliability (2026-10-30)

The seed collector now uses the same real-stack/fake-stack distinction as the
C-output collectors, without changing heap tracing or public GC counters.
`tools/sxseed_roots_lib.sa` generates a regression directly from the maintained
Sayanox seed-runtime generator. An 8 KiB address-taken frame prevents the test
from accidentally succeeding because ASan fake-stack size classes happened to
lie between the old register buffer and anchor. The old implementation misses
a live root in the forced-fake-stack mode; removing discovery from the fixed
runtime produces a real ASan heap-use-after-free.

The collector maps a fake anchor back to its real frame, scans the saved
register buffer and real stack including prologue spills, and uses ASan's
public interface to scan referenced live fake frames. All loads remain
instrumented and poisoned words remain skipped. The heap-edge scanner does
not use fake-frame discovery: numeric buffers remain pointer-free leaves.

`./sx target test-seed-collector` now requires both the new alias/interior-root/
cycle/child-string probe and the existing metadata/failure/regrowth/numeric-leaf
probe at O0/O2 and existing ASan+UBSan settings, plus an additional mode forcing
`detect_stack_use_after_return=1`. No existing sanitizer mode or assertion was
removed. Fresh full PR CI passed on implementation checkpoint `83a0740`; see
[the evidence](gate-logs/2026-10-30-seed-fake-stack.md) and STATUS. Documentation
and post-merge CI are tracked separately in PR #50; earlier main CI was not
used to accept this increment. Conservative false roots remain possible; this is not
precise GC, bounded live memory, RSS return or independent bootstrap proof.

## Current seed profile (2026-10-28)

The native-origin seed is maintained in
`selfhost/seed/seed_runtime_lib.sa`. It traces **strings, list headers and
backing buffers**, including transitive non-string payload edges. Payloads do
not move; aliases are not released on assignment. The dated seed measurements
below describe older implementations, not the current list lifetime policy,
thresholds or sanitizer scanning mechanism. Current stack scanning skips ASan
poisoned words rather than disabling instrumentation on the entire scanner.

Numeric backing buffers (`kind == 2`) are now **pointer-free leaves** in the
seed collector. List headers (`kind == 1`) still trace the backing-buffer
pointer; generic pointer-bearing payloads and their cycles remain traced.
Numeric words are no longer interpreted as heap edges, even if their bits
happen to equal a managed pointer. Strings remain leaves. This change applies
to the seed compatibility runtime, not the separate gen2/native collectors.
Stack/register roots are still conservative: this is not fully precise GC.

The metadata probe explicitly marks a real list header and runs the actual
heap-trace phase with pointer-shaped bits in its numeric buffer. The referenced
object must stay unmarked until a genuine generic pointer edge is marked.
No sweep is performed in this isolated precision check; subsequent real
collections check list/buffer survival, aliases and buffer growth. It fails
against the old scan-all-buffer behavior and passes at O0/O2 and ASan+UBSan.

After a complete sweep, registry buckets are now compacted when occupancy is
below one quarter. For nonempty heaps, the power-of-two bucket table has a 1,024-entry floor.
Collector scratch (sorted allocation pointers and mark bytes) also shrinks
below one-quarter occupancy, to `max(live allocations, 1024)` entries. When the registry is empty, collection frees the bucket table, sorted-pointer
array and bitmap, resetting all pointers/capacities to zero without allocating.
This releases the otherwise retained 17 KiB minimum metadata on x86-64 (not an
RSS-return guarantee). Repeated empty collections remain allocation-free; the
next allocation rebuilds the registry and later collection regrows scratch. Empty
collection also avoids passing NULL scratch to `qsort`/`memset`. No live object is
relocated and no trim runs while marking or sweeping uses the scratch arrays.

Compaction is **best effort**: a failed bucket allocation leaves the old table
and chains intact. A failed pointer-array realloc retains both old capacities;
if the pointer array shrinks but the bitmap realloc fails, the common capacity
is reduced to the smaller array while the larger old bitmap remains valid.
Later growth can retry both allocations. Metadata, fragmentation, genuinely
live heaps and conservative false roots still consume memory. This is not
precise GC, a guaranteed RSS decrease, or bounded memory for arbitrary programs.

`./sx target test-seed-collector` now also builds a compatibility-C probe from
the **actual seed-emitted runtime**, with the probe maintained as Sayanox source
in `tools/sxseed_metadata_lib.sa`. It grows over 8,192 live allocations, drops
most, and asserts bucket/scratch compaction, live alias/cycle identity, exact
registry membership, foreign/interior pointer rejection, and regrowth. Four
cases exercise ordinary compaction and injected bucket, pointer-array and
bitmap allocation failures, including growth after the partial bitmap failure.
An initially empty collection is checked separately. Three additional rounds
explicitly empty the registry with the runtime free helper (so conservative
stack remnants cannot make the test nondeterministic), assert zero metadata
under forced allocation failure, repeat empty collection and regrow past 8,192
allocations. These probes run at O0/O2 and with ASan+UBSan in the collector gate. The existing 64 MiB
seed/gen2 churn and native parity fixtures remain required. The optional
`./sx target test-seed-sanitize` includes this probe as its sixth ASan/UBSan
fixture; **leak detection remains disabled**, not a leak-free claim.

At that dated checkpoint the focused collector/sanitizer gates and guarded
`./sx ci` passed locally before the
[PR #42 remote acceptance](https://github.com/sayan9168/sayanox/pull/42).
Later source or claim changes still require their own fresh guarded CI.

## 1. gen2-compiled programs: conservative mark & sweep (the default)

Programs compiled by `selfhost/gen2` — and by `gen1_min`, which emits the same
prelude — link a **non-moving, conservative mark & sweep collector**. The
collector lives in `selfhost/compiler_min.sa` as part of the emitted prelude,
so it is exercised by every `./sx target gen2`.

### What is managed

* every string byte buffer (`chr`, `concat`, `read_file`, `read_line`,
  `read_n`, `numstr`, ...)
* `sx_list` headers and their element buffers (list literals, `push`, growth)

Allocations go through `sx_gc_alloc(kind, payload)`: 26 size classes from
32 bytes up to 1 GiB (`SX_NCLS`, size `32 << class`), each with its own free
list, plus a sorted block list for interior-pointer lookups and a hash table
for O(1) "is this a block?" checks.

### How it runs

* `sx_gc_init(&sx_gcanchor)` runs at the top of `main`; the collector scans the
  machine stack between that anchor and its own frame, plus the `jmp_buf` it
  spills the caller-saved registers into (`setjmp`). Anything that looks like a
  pointer into (or into the interior of) a live block keeps that block alive.
* Marking recurses into list element buffers; sweeping pushes dead blocks onto
  the per-class free lists and updates the live-byte counter.
* A collection triggers automatically when the live bytes since the last
  collection reach `1.5 * reclaimed + 4 MiB`, and on demand from the language.

### Language surface

| call | meaning | C runtime name |
|------|---------|----------------|
| `gc()` | collect now, returns the bytes reclaimed | `sx_gc_run` |
| `gc_live()` | bytes currently held by the managed heap | `sx_gc_live` |
| `gc_runs()` | number of collections so far | `sx_gc_count` |

`./sx target test-gc` compiles a Sayanox program that concatenates in a loop, and
asserts that the heap stays bounded, that a collection happened, that `gc()`
runs, and that the surviving string is still intact.

### Honest boundaries

* **Non-moving**: block addresses are stable, so interior pointers are found by
  binary search over the sorted block list. No compaction, no handle
  indirection, no moving/fragmenting collector.
* **Conservative**: a word that merely looks like a pointer pins a block. This
  can only delay reclamation, never cause a false reclamation.
* **Stop the world, single threaded**: no concurrent marking, no background
  threads, no finalizers, no weak references.
* The collector costs about 5 KB of C in every emitted program, and the prelude
  now emits `#include <setjmp.h>` unconditionally.

Peak RSS of the compiler itself dropped from 218.6 MB to 32.6 MB once the
collector was in place (see the table in [`STATUS.md`](STATUS.md)).

## 2. Native AOT and the seeds

### The native collector

`selfhost/native_aot.sa` and its Sayanox runtime/GC libraries — the x86-64
direct backend — have a real mark & sweep collector, not a bump-only arena.
Tracing makes cycles safe. Global roots, generated function-frame roots and
heap-field layouts are precise, but temporary stack values and unmodelled
runtime spills remain conservative, so this is not fully precise GC. A shadow
frame chain carries a descriptor for every active generated `make`; its map
lists pointer-typed parameters and locals. The collector skips those fixed
frame ranges during its conservative pass, while scanning transient stack gaps
and the top-level stack to retain values live across an explicit `gc()` inside
an expression. The native collector currently accepts only exact payload-start
pointers; interior pointers are not supported as roots.

**Blocks.** Every value the runtime allocates gets a 32-byte header in front of
a 16-byte-aligned payload:

```
  +0   size | FREE   bit 0 marks a free block; bits 1-3 are always 0
  +8   magic         SX_BLK_MAGIC, so a stray integer never looks like a block
  +16  mark / next   mark bit during a collection, free-list link otherwise
  +24  kind/layout descriptor (defined below)
  +32  payload
```

The `kind` word is the second argument to the native `r_malloc(size, kind)`;
it is not the source-language type number. Its checked native contract is:

* `0` — byte string. The payload is a NUL-terminated byte sequence and is a
  leaf, even when aligned bytes happen to resemble an address.
* `1` — numeric list. Payload words are `length` at +0, `forward-or-0` at +8,
  `capacity` at +16 and binary64 elements from +24. Only +8 is a heap edge;
  `0` is the no-forward sentinel, otherwise +8 points to the next list payload.
  Numeric elements are leaves.
* `2 + 4*mask + 262144*count` — struct with 1–16 declared 8-byte fields.
  Bits 2–17 of the descriptor are the field-pointer bitmap and bits 18–22 are
  the field count. Payload field `i` is at `+8*i`; compiler-resolved `str`,
  `list` and `struct` fields set bit `i`, while `num` fields leave it clear.
  Pointer slots are zeroed before field expressions run, so a collection while
  a literal is only partly initialized sees safe, declared edges.
* Kind 3, any unsupported kind, reserved descriptor bits, a count/extent
  mismatch, or bitmap bits beyond `count` terminates with
  `sx: unsupported native GC layout`. Empty structs are refused by the
  compiler because the allocator exposes no payload bytes for a zero-sized
  object.

The descriptor is emitted from the native compiler's actual field kinds and
`struct` declaration order. It is not inferred from the separate C-output
compiler's structures.

**Chunks.** Blocks live in `mmap`ped chunks (64 KiB, or page-rounded `need +
64 KiB + 4 KiB + header` for a big request). Chunks are linked through their
first 8 bytes, so the collector can walk every block it ever handed out, and
`[OFF_HLO, OFF_HHI)` records the whole window so a candidate pointer can be
rejected with two compares.

**Allocation.** `r_malloc` is first-fit over the free list, splitting a block
when at least 48 bytes are left over; otherwise it hands the block out whole
(keeping its real size, so the walk stays in step). If nothing fits it bumps
the cursor of the current chunk, and if that is exhausted it maps a new chunk.

**Roots.** `r_gc` combines three sources:

* *precise globals* — a root table at `OFF_ROOTS`, filled in after codegen when
  the kind of every global is final, listing the data-segment offset of every
  string, list and struct slot plus the literal scratch word;
* *precise function frames* — `OFF_FRAME_TOP` links active generated `make`
  frames. Each frame stores its previous link at `rbp-8`, its static descriptor
  at `rbp-16`, and pointer-typed parameters/locals at compiler-assigned slots.
  The descriptor records the fixed frame size and positive `rbp` distances for
  every mapped slot. There is no liveness pruning: every pointer-typed slot in
  an active frame remains a root until that frame returns. `r_gc` marks these
  slots and excludes the complete fixed frame ranges from the conservative scan;
* *conservative transient stack* — words in the gaps between mapped frames and
  the whole top-level stack when no generated frame is active. Expression
  temporaries, outgoing arguments, runtime spills and saved registers can be
  live there, including across `gc()` in an expression. A word that merely
  *looks* like a pointer can delay reclamation but cannot cause false
  reclamation: candidates must be exact payload starts behind a matching magic
  word.

`r_mark` sets the block's mark bit before following any edge, so repeated
aliases, list-forward chains and any future cyclic object graph terminate.
Kind 0 strings and numeric words are leaves. Kind 1 follows only the declared
list-forward field at payload+8, retaining the newest list through any old
alias. Kind 2 follows only the set bits in its compiler-emitted field map; it
does not scan numeric fields, string bytes or allocator padding as addresses.
A list-valued struct field marks the list header, whose forward edge then keeps
the latest grown list reachable.

**Sweep.** Three passes over every chunk: free unmarked blocks (reclaiming
their bytes) and coalesce adjacent free runs; hand the runs back to the free
list; then `munmap` any chunk that is now entirely free and is not the chunk
the bump cursor lives in — without that, a program whose live set keeps
growing would keep every chunk it ever mapped.

**Trigger.** `r_gccheck` is emitted at every statement boundary and collects
once the bytes allocated since the last collection pass `max(2 * live, 64 KiB)`.
At those points the root set is the precise global table, precise mapped
parameters/locals for active functions, and conservative transient stack gaps.

**Language surface.** `gc()`, `gc_live()` and `gc_runs()` are real on native:
`gc()` collects now and returns the bytes it reclaimed, `gc_live()` reports the
bytes the last sweep saw alive (plus whatever has been allocated since), and
`gc_runs()` counts the collections.

`./sx target test-native-mem` pins that contract:

* a string doubled 18 times (262144 bytes, far above one 64 KiB chunk) is
  served whole and its last byte reads back correctly;
* a 100000-element `push` loop (growth crosses many chunks) keeps every value:
  `len` 100000, `xs[0]` 0, `xs[99999]` 99999;
* a 200000-iteration churn loop — roughly 8 MB of allocation, nothing
  retained — **finishes inside a 4 MiB `ulimit -v` cap**, running 200+
  collections. This is the assertion the old bump allocator failed, and the
  reason the backend has a collector at all;
* `gc_runs()` is greater than zero after 5000 allocating iterations, `gc()`
  returns a positive number of reclaimed bytes, and `gc_live()` reports a
  positive live count;
* strings, list elements and struct fields still read back correctly after
  30000 allocating iterations, so nothing reachable is reclaimed;
* `test-list-struct-fields` forces a collection while evaluating the first
  pointer-field initializer and requires `gc_runs()` to increase from its
  pre-literal baseline. It then grows `p.xs` through an alias and retains the
  original field pointer through 6000 allocating iterations, iterates the
  current list, and checks the string, numeric and nested-struct fields. The
  metadata probe also decodes the emitted descriptors and asserts the exact
  bitmaps for `str`, `(num, str)` and `(str, num, list, struct)` layouts. These
  checks pin early pointer-slot initialization, the struct field map and the
  list growth-forward path. The same target runs `native_stack_map_gc_test.sa`
  through recursive collection and frame-chain return, decodes the emitted
  frame sizes/root offsets, then clears those map root counts in a copied ELF
  and requires its output to change. Native refusal probes mutate the compiled
  descriptor and require nonzero exit, the exact fail-closed diagnostic, and
  empty stdout for an unknown kind, a bitmap bit beyond the field count,
  zero/oversized counts, reserved bits, and an allocation extent too small for
  the declared fields; zero-field structs are refused before code generation.
* a program that genuinely *retains* more than 4 MiB (a string doubled 20
  times, 8 MiB live) still dies with the documented `out of memory` message and
  a non-zero exit status, keeping the output it wrote first.

### Honest boundaries (native)

* The collector is not compacting and not generational: blocks never move, so
  a long-running program can still fragment.
* The conservative half of the root set can retain garbage — a stale stack
  word that happens to point into the heap keeps that block alive until the
  word is overwritten. That costs memory, never safety.
* Chunks are only handed back when a sweep empties one completely; a chunk
  holding one small live block stays mapped.
* Native is still not a full-language backend. Its tested subset includes
  `for`, `break` and `continue`; unsupported forms must keep producing a
  backend diagnostic rather than x86 code with guessed semantics. See the
  Stage-2 slice in [`STATUS.md`](STATUS.md).

### Historical seed measurements (before the 2026-10-28 profile)

The measurements and C implementation names below predate the current seed
list tracing and metadata compaction above. Preserve them as dated evidence,
not as the current seed-min lifetime policy.

<!-- historical-commands:start -->

Both seeds are compilers that emit C with a runtime prelude. `./sx target test-seed-gc`
measures what they actually do, under `ulimit -v` address-space caps (4 MiB is
the floor for a dynamically linked binary: below it `libc.so.6` itself cannot
be mapped).

**`selfhost/seed/sxc_seed_min` — the bootstrap seed: a conservative collector
since 2026-10-22.** Its prelude still uses malloc/free and the exact, resizable
builder allocation registry added on 2026-10-15: the registry decides whether a
pointer owns a builder without dereferencing bytes before a string literal, and
`sx_sb_free` removes an owning entry when a variable is reassigned. What is new
is that the same registry is now also the collector's block list — see
[A collector in the bootstrap seed](#a-collector-in-the-bootstrap-seed-2026-10-22)
below. The old magic-header probe caused an ASan global-buffer-overflow and has
been removed.

* Strings produced by `concat` / `chr` / `read_file` carry a hidden header
  `{len,cap,next,data[]}`. Each concat allocates a fresh buffer and copies its
  arguments. Earlier “in-place, amortised O(1)” documentation was incorrect;
  repeated append still copies accumulated bytes.
* Reassignment evaluates the RHS before releasing the old LHS. This keeps
  tested self-reassignment/alias patterns safe; it is not a complete ownership
  model for arbitrary programs.
* Read-only string parameters are now borrowed. A conservative lexical scan
  keeps entry copies for parameters that might be rebound by assignment,
  annotation or a for binder, even in nested control flow. String locals and
  returned strings retain their existing copy behavior. No calling convention
  change or free-at-every-return transformation was introduced.

`test-seed-gc` still proves the existing 200k churn, 2000-step accumulation and
temporary loop fit a 4 MiB address-space cap — on the freeing assignment alone,
below the collector's 8 MiB threshold — and that an oversized *retained* string
still fails loudly without losing preceding stdout: collecting cannot reclaim a
live set. `gc()`, `gc_live()` and `gc_runs()` now answer in seed-min too, with
the same meaning they have on gen2 and native.

New `test-seed-borrow` pins seed alias/reassignment/recursive return/binder
cases and a shared seed/gen2/native stress fixture: 30,000 reads of a 16 KiB
string with a live list. Optional Linux `wait4`/`ru_maxrss` measurements:

| Seed-generated program | Before (KiB) | Final (KiB) |
|---|---:|---:|
| gen1-min compiling compiler_min.sa into gen2 C | 3,823,428 | 704,184 |
| read-only string stress | 482,992 | 1,468 |

The compiler outputs compared byte-identical. Stress failed at a 128 MiB
address-space cap before and passed after. Those two numbers predate the
collector; the current ones are in the 2026-10-22 section below. Dropped string
locals, unused string results and string temporaries are reclaimed now —
**lists are not**: `sx_list` headers and their element buffers are plain
`malloc` in the seed runtime and are never freed, and the registry's bucket
capacity still does not shrink.

`seed_builder_registry_test.c` exercises the actual emitted runtime with 4096
live builders, table growth, release/reallocation, interior/foreign pointers
and overlapping concat inputs. The alias and registry probes pass ASan/UBSan
with **leak detection disabled**. These optional measurements/sanitizers are
not bootstrap dependencies; logs are `ten-memory.log` and `ten-borrow-asan.log`.
The legacy full seed below was not changed by this optimization.

**`selfhost/seed/sx_runtime.h` — the full seed: a reference-counted
representation that does not reclaim.** The runtime has `SxStrHdr` string
headers, retain/release functions, an object table (`SX_TAB_CAP` 2097152) and
`gc()` kept as a documented no-op alias that returns `0.0`; `gc_live()` and
`gc_runs()` do not exist there at all. Measured with `SX_GC_DEBUG=1`, which
prints a live-object count at exit:

| program | objects alive at exit |
| --- | --- |
| `hold s = "x"` / `show len(s)` | 1 |
| 2000 iterations of `hold t = concat("aaa…", "b")`, nothing retained | **6000** |
| 2000 concats accumulating into one retained string | **4001** |

Three objects per iteration stay registered, so the release path does not fire
in a loop: memory grows with *total* allocation, not with the live set. The
same churn that leaves seed-min flat inside 4 MiB needs 64 MiB here, and a
1M-iteration version dies with `sx: out of memory` (or
`sx: runtime object table overflow` once the 2097152-entry table is full).
Because the object table is a static array, a 4 MiB cap cannot even start a
full-seed program — it faults in the loader — so `test-seed-gc` measures this
backend under a 64 MiB cap. Two further measured facts: values it prints use a
different format (`8388608` where the other three backends print
`8.38861e+06`), and a program using `%` needs `-lm` *after* the sources on the
link line, because `sx_modv` calls `fmod`.

* `selfhost/rc_runtime_stress.sa` is the maintained pure-Sayanox model of the
  retired C reference-counting experiment. `./sx target gc-test` natively
  compiles and runs it, checking 2,000 concatenations, deterministic slot reuse
  and `gc-rc-ok`. The deleted `rc_runtime.h` / `rc_runtime_stress.c` pair is no
  longer a build input, and this model is not a tracing cycle collector.

<!-- historical-commands:end -->

## Stress tests

```sh
./sx target gc-test         # Sayanox reference-counted pool model (2000 concats + reuse)
./sx target test-gc         # gen2 mark & sweep: bounded heap, collections, gc()/gc_live()
./sx target test-native-mem # native mark & sweep: churn inside a 4 MiB cap, no UAF
./sx target test-list-struct-fields # seed/native list-field aliases + native GC root probe
./sx target test-seed-gc    # seed-min collector counters/churn/caps; full-seed
                     # no-op gc(), live-object counts and its 64 MiB cap
./sx target test-seed-collector # 4,000,000-temporary seed/gen2/native parity
                     # plus metadata compaction/failure probes at O0/O2 and
                     # ASan+UBSan, with borrowed/live-string retention checks
```

`test-seed-gc` also pins gen2's behaviour under address-space pressure: its
first collection only fires at 8 MiB of managed heap (`sx_gc_thresh` starts at
`8u << 20`, afterwards `live * 1.5 + 4 MiB`), so the 200k churn that native runs
inside 4 MiB needs 64 MiB there and cannot run in 16 MiB. That used to be a
segfault, because the collector ignored the results of its own `calloc` (block
hash table) and `malloc` (sort array, new block); all three sites now exit 1
with `sx: out of memory`, and the target asserts the three checks are present
in the generated C.

CI runs these as part of `./sx target test`. Since 2026-10-22 the `.sa -> gen1`
bootstrap path *does* include a collector: `gen1_min` is a seed-emitted program
like any other, so it collects while it compiles. The gate that keeps that
honest is `./sx target true-selfhost` plus `test-seed-bootstrap-budget` — the C it
emits must stay byte-identical to the uncapped gen2 C.

## What is not implemented

* No concurrent or incremental collector.
* No moving/compacting collector.
* No finalizers or weak references.
* No cycle problem *for the tracing collectors* (tracing reclaims cycles); the
  retired C RC experiment and the maintained `rc_runtime_stress.sa` pool model
  are not cycle-collecting runtimes.
* No compacting or generational collector on either backend: blocks never
  move, so a long-running program can fragment.
* Not every allocation made by host leaf tools or outside a generated
  runtime's managed registry is covered by Sayanox's collector contract.
* No collector in the compatibility **full** seed (`sxc_seed`): its reference
  counts are measured not to release in loops. The current `sxc_seed_min`
  profile does collect builder strings, list headers and backing buffers,
  including transitive non-string payload edges; roots remain conservative.
* No heap-threshold tuning knob: gen2's 8 MiB first-collection threshold is a
  constant in the emitted runtime, which is why it needs more address space
  than native for the same churn.

## Historical implementation notes

The dated sections below preserve earlier measurements and commands. Where
they say a seed list is never freed, a registry never shrinks, or full-language
self-hosting is not claimed, later sections and [STATUS](STATUS.md) supersede
them. They are evidence for their dates, not the current boundary.

<!-- historical-commands:start -->
### Finite no-GC bootstrap budget and repeatable sanitizers (2026-10-16)

This increment deliberately keeps the seed runtime unchanged: no RC, freelist,
collector, implicit list release, or new ownership convention. The bootstrap
root remains seed-min. Gen2 and native retain their existing mark/sweep.
Stronger executable evidence is available instead:

* `make test-seed-borrow` now runs the 30,000-read / 16 KiB source fixture
  under a **128 MiB address-space cap**, checking all output and the retained
  list. The shared gen2/native output checks remain.
* `make test-seed-gc` now includes `test-seed-list-budget`: **20,000 pushes**
  through a list parameter/return, with a second live alias, under **32 MiB**.
  It verifies length, first value, appended endpoints and alias identity through
  multiple reallocations. It allocates one growing list, **not** 20,000 dropped
  lists; this is not evidence of list reclamation.
* The emitted-runtime registry probe now repeats **32 cycles of 4,096 live
  builders**. Each cycle asserts zero remaining registered builders after
  explicit releases and unchanged bucket capacity. This tests explicit release
  and table reuse; it does not add generated cleanup of locals or temporaries.
* Optional `make test-seed-sanitize` compiles the actual seed-emitted borrow,
  read-stress and list-budget C plus the emitted-runtime registry harness with
  ASan/UBSan. It fails on sanitizer errors and compares program stdout to the
  ordinary builds. **Leak detection is explicitly disabled**; it is not a
  leak-free claim or an audit of the seed compiler's own C implementation.
  Sanitizer support is not required by the four bootstrap gates. The default
  flags use non-PIE executables; `SANITIZER_FLAGS` is overridable. No virtual
  address-space cap is applied to ASan's shadow mappings.
* After `make true-selfhost`, optional `make test-seed-bootstrap-budget`
  reruns the **real no-GC gen1-min compiling the current compiler source**
  under **1,536 MiB virtual address space**, then compares its output byte for
  byte with the uncapped gen2 C. It passed on this Linux sandbox. This is a
  fixed-input process budget, not a measured peak RSS or a bound for arbitrary
  source sizes/programs. Cap recipes use the existing Linux `ulimit -v` model.
  *(That cap is 64 MiB as of 2026-10-22, and gen1-min is no longer no-GC —
  see the next section.)*

The intentional operating model is a finite, short-lived bootstrap process;
process exit returns unreleased allocations to the OS. Dropped lists, unused
results, temporaries and some locals still accumulate. The legacy full seed
still has no effective collection path. Do not use either as a long-running
bounded-heap runtime on the strength of these tests.

All four required gates passed in order (`doctor`, `true-selfhost`, `gen3`,
`native-test`), including byte-identical gen3/gen4. Actual combined stdout/stderr:
[`2026-10-16 seed budget logs`](gate-logs/2026-10-16-seed-budget/).
`sanitize.log` and `bootstrap-budget.log` record the optional evidence. At
this checkpoint the recipes used generated C, the Makefile and shell utilities;
the maintained C/Makefile implementation was retired later. Full-language
self-hosting was not yet claimed at this date.

### A collector in the bootstrap seed (2026-10-22)

`selfhost/seed/sxc_seed_min` now emits a **non-moving conservative mark &
sweep** for builder strings. The exact allocation registry it already kept is
reused as the collector's block list, so this is roughly 55 lines of extra C in
the prelude rather than a new allocator.

**How it finds roots.** The C stack, and nothing else. The seed used to emit
the whole program body inside `main`; it now emits

```c
static int sx_prog(void){ /* every Sayanox variable is a local here */ }
int main(int argc,char **argv){ g_argc=argc; g_argv=argv;
  volatile unsigned char sx_gcanchor=0;
  int (*volatile sx_entry)(void)=sx_prog;
  sx_gc_init((void*)&sx_gcanchor);
  return sx_entry(); }
```

so `main`'s frame — which holds the anchor — always sits above every Sayanox
variable, and the volatile function pointer keeps the call indirect so the body
cannot be inlined back into `main`. `sx_gc_collect` then `setjmp`s to spill the
registers and scans every aligned word between its own frame and that anchor.
That is sufficient because **no heap object in this runtime holds a string
pointer**: lists hold doubles, struct values are C locals, and the only globals
are `g_argc`/`g_argv` and the registry itself.

**The rest of the mechanism.**

* Interior pointers keep their block alive: the blocks are sorted by address at
  the start of each collection and a candidate word is matched by binary search
  against the whole block (header through `data[cap]`). A cursor into the middle
  of a string, such as the ones the runtime's own helpers hold while they
  allocate, is a root.
* Nothing moves and no object is copied, so borrowed read-only parameters
  (see `test-seed-borrow`) stay valid across a collection.
* Sweeping frees the unmarked blocks and rebuilds the registry's buckets from
  the survivors, so the registry and the collector cannot disagree about what
  exists.
* First collection at 8 MiB of live builder bytes, afterwards
  `live * 1.5 + 8 MiB`. `gc()` collects on demand, and a failing `malloc`
  retries once after a collection instead of exiting immediately.
* The scan function carries `no_sanitize_address` behind a feature test
  (`__SANITIZE_ADDRESS__` / `__has_feature`). Without it ASan reports a
  stack-buffer-overflow on the first root scan, because reading other frames'
  redzones is exactly what a conservative collector does; `test-seed-sanitize`
  runs a collecting fixture under ASan/UBSan to keep that opt-out honest.
* The freeing assignment wrapper is unchanged and still runs first. It reclaims
  the common case immediately; the collector only has to find what the wrapper
  cannot see — dropped temporaries, discarded results, locals never reassigned.

**Language surface.** `gc()`, `gc_live()` and `gc_runs()` now exist on all three
backends with the same meanings as §1 (`sx_gc_run` returns the bytes freed by
that collection, `sx_gc_live` the live builder bytes, `sx_gc_count` the number
of collections). `gc(1)` is still a compile-time error with a `seed_min:`
diagnostic.

**Measured on this machine (gcc 12.2, same input, back to back).**

| measurement | before | after |
|---|---:|---:|
| gen1-min compiling `compiler_min.sa`, peak RSS | 1,278,704 KiB | 29,768 KiB |
| the same compile, wall clock | 255 s | 272 s |
| the same compile, address-space cap it passes | 1,536 MiB (gate) | 48 MiB measured, **64 MiB** gated |
| `seed_gc_drop.sa` churn (4,000,000 dropped temporaries), peak RSS | 346,872 KiB | 17,556 KiB |
| the same churn under `ulimit -v 65536` | `sx: out of memory` | runs in 0.5 s |

Both compiles emitted **byte-identical gen2 C**, which is the real argument
that the collector is correct: a three-minute compile that allocates gigabytes
and collects dozens of times produced the same 2.9 MB of C as the version that
never freed anything.

**What did not change.** Seed lists (`sx_list` headers and their element
buffers) are still plain `malloc` and are never freed. The registry's bucket
array still never shrinks. The full seed (`sx_runtime.h`) is untouched and its
reference counts still do not release in loops. gen2 and native keep their own
collectors; nothing in their emitted runtimes changed.

**Honest boundaries.** This is not a bounded-heap claim for arbitrary programs:
a genuinely live set still dies loudly (`test-seed-gc` keeps the 8 MiB retained
string failing with `sx: out of memory` inside a 4 MiB cap), conservative roots
can retain garbage until the stack word is overwritten, and the collector
itself needs a little memory to run — if its two arrays cannot be allocated it
skips the collection and raises the threshold rather than failing. Stack-only
roots are sound *because* of the shape the seed emits; a future seed that
stored strings in heap objects would have to trace them.

**Gates.** `make test-seed-collector` (new: the three-backend fixture),
`make test-seed-gc`, `make test-seed-borrow`, `make test-seed-sanitize`,
`make test-seed-bootstrap-budget`, and above all `make true-selfhost` and
`make gen3`, which now run the collector inside the bootstrap itself.

<!-- historical-commands:end -->
