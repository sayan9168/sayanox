# 2026-12-05 — an empty-origin list grows past its first block (R02, native32)

> **Superseded in part (2026-12-08).** The 4096-element bound below was the
> `brk` allocator asking for another 512 KiB whenever a block did not fit,
> which made the refusal point depend on the host kernel — and made it
> unreachable on i386, where `brk` always succeeds. The list heap is now the
> single 1 MiB `brk` grant, so one list of 32-bit elements holds 131072 and
> the 131073rd push exits 1 on all three targets. Fixture sizes also moved:
> `list_grow` and `list_grow_exact` are 8316/22732 and `fp_list_grow` is
> 9072. See
> [2026-12-08-r02-list-heap-bound](2026-12-08-r02-list-heap-bound.md).

## What landed

* **The seventeenth `push` into `hold xs = []` is an ordinary push.** Until this
  step an empty-origin list had one fixed 16-element block and the seventeenth
  append exited 1, while the C lanes reallocate and keep going (18 pushes print
  `18 17`). A list that fills its block is now moved to a block of twice the
  size on the concat heap, so what bounds a list is the heap and not its first
  block.
* **The list carries a descriptor** — capacity, pointer, length, in that
  address order — beside its sixteen elements. At top level it follows the
  inline element words (two more data words per list); in a frame it precedes
  them, so a growable list in a frame costs 19 words (16 elements, the name
  slot, capacity and pointer) where it cost 17.
* **Every read and write goes through the pointer word**, so what was written
  before a move is still there afterwards, an indexed store into the new block
  works, and an alias (`hold alias = xs`, which copies all four `listnames`
  entries) sees the move because it shares the descriptor rather than the
  element area.
* **One shared routine per image** does the move. Each push site calls it with
  the element size — 4, or 8 for a list of doubles — so a growable list of
  doubles grows past its first block on i386 too.
* **The old block is abandoned.** The heap is a bump allocator with no free, so
  one list of 32-bit elements holds 4096 of them; the push that would need a
  larger block exits 1 with no output, like the concat heap and the index
  bounds.
* **An exact fit is allowed on all three targets**: a block that ends on the
  heap's last byte fits, as a `concat` whose cursor lands there does. The first
  build of this slice refused it on RV64IM alone; see *How it is built*.
* **Budget.** `docs/BUDGET.md` §3 and §4 now state 19 words (was 17) for an
  empty-origin list in a frame; the independent model
  (`selfhost/budget_model.sa`) and `selfhost/budget_tests/list_grow_fixed.sa`
  (`@budget(locals: 20, lists: 16)`) agree, and `test-fn-budget` accepts all 12
  fixtures on three ISAs and refuses all 22.
* **Fixtures** (deterministic images; the i386 size is pinned in the gate, the
  AArch64/RV64IM images are reviewed goldens, and the data segment is compared
  across the three ISAs):

  | fixture | bytes | lines | oracle |
  | --- | --- | --- | --- |
  | `list_grow.sa` (rewritten: alias, fill to 16 through both names, past 16 to 19) | 8308, all three | 24 | gen2 C lane |
  | `list_grow_exact.sa` (new: a block that ends on the heap's last byte) | 22724, all three | 5 | seed-min, gen2, `native_aot` |
  | `list_grow_heap.sa` (new: the 4097th push) | 8320, all three | fault | exit 1, no output |
  | `fp_list_grow.sa` (new: doubles past the first block, i386) | 9064, i386 | 19 | gen2 C lane |
  | `fp_list.sa` (the empty-origin forms moved out) | 8992, i386 (was 9396) | — | gen2 C lane |
  | `selfhost/budget_tests/list_grow_fixed.sa` | 8236, all three (same size, new bytes) | 1 | — |

  `list_grow_capacity.sa`, which pinned the seventeenth push as a fault, is
  gone; `list_grow_heap.sa` takes its place in the fault list of the gate and in
  `tools/sxisaexec_test.sa`.

## How it is built

* `emit_list_grow_init`, at the declaration, writes the descriptor: pointer =
  the address of the first element's word (`emit_slot_addr`), capacity = the
  block the list starts with (16), length = 0. `emit_list_base_named` then
  loads the pointer word instead of computing an element address, so every
  read, indexed write and push follows the list.
* `emit_list_grow_call(cap_slot, esize)`, once per push site, leaves the
  descriptor's address in the accumulator, puts the element size in `ecx`
  (i386: `push esize` / `pop ecx`), `w15` (AArch64) or `a2` (RV64IM), and emits
  a `call` whose target is patched at the end. The site is appended to `lg_st`.
* `emit_list_grow_routine(code, arch)` is emitted once, after every body and
  behind a jump that skips it, like the file routines; the driver patches every
  site to it once the code length is final.
* The routine returns at once unless `length == capacity`. Otherwise the new
  capacity is twice the old one and the new block is `2 * capacity * esize`
  bytes at the heap cursor; if `cursor + size` is past the heap end
  (`data + 126976`) it exits 1. It bumps the cursor, stores the new pointer and
  capacity, and copies the old block (`capacity * esize` bytes). On i386 the
  two words are stored *before* `rep movsb`, which leaves `edi` at the end of
  the new block; RV64IM keeps the new capacity in `t4` across its copy loop.
* **Sizes.** The routine with its exit sequence is 80 bytes on i386 (68 + a
  12-byte `exit 1` stub), 144 bytes on AArch64 and 128 bytes on RV64IM, each
  behind a 4-byte jump (5 on i386). Measured against the previous tool on four
  probes that differ only in how many pushes they write
  (`/tmp/fpx/g/lgp/pk/p0..p3.sa`):

  | extra code | i386 | AArch64 | RV64IM |
  | --- | --- | --- | --- |
  | one `hold xs = []` declaration | +18 | +32 | +24 |
  | each push site | +13 | +24 | +24 |
  | the routine, once per image that pushes | +85 | +148 | +132 |

  One top-level list with one push therefore grows by 116 / 204 / 180 bytes,
  which is what the sweep shows for `list_grow_heap.sa` and `list_grow_oob.sa`.
* **Data segment.** A top-level empty-origin list takes 8 more bytes (the two
  descriptor words); a list in a frame takes none, because its words come out
  of the frame. The data segment's `memsz` becomes 126976 for every program
  that pushes into an empty-origin list — the routine touches the heap — where
  before it was the data size unless the program used `concat`.
* **Code page.** An image is refused when `len(code) + 116 > 8192` (i386) or
  `len(code) + 176 > 8192` (AArch64, RV64IM). `fp_list.sa` on i386 had 7957
  bytes of code, 119 under the limit; with the routine it was refused (*the
  emitted code is 8240 bytes*, then 8143), so its two empty-origin lists moved
  to `fp_list_grow.sa` and `fp_list.sa` is the fixed list literal alone.
* **The exact fit.** The first build compared the new end with the heap end
  with `bgeu` on RV64IM — a fault when `new_end >= heap_end` — where i386 uses
  `ja` and AArch64 `b.hi`, a fault when `new_end > heap_end`. The routine now
  uses `bltu heap_end, new_end`, and the only difference in every RV64IM image
  is that one instruction word (`02bffe63` → `03f5ee63`).

## The gap this closed

`docs/REMAINING_WORK.md` listed "growth past the 16-element list cap" as an
open R02 item: the seventeenth push exited 1 where the C lanes reallocate. That
row now names the heap instead (4096 32-bit elements in one list), and
`docs/STATUS.md` lists one open R02 item, integer width, instead of two.

## Evidence

* 11 probes (`/tmp/fpx/g/lgp/g01..g08`, `d1`, `d2`, run through `lanes.sh`) on
  the gen2 C lane, `native_aot` and native32 on i386, AArch64 and RV64IM:
  * `g01` — 100 pushes of a computed value, reads at 0, 15, 16, 99, `-1`,
    `-100`, an indexed store at 16 and a read at 17: gen2 and all three targets
    print `100 0 45 48 297 297 0 1000 51` (`native_aot` stops at `xs[-100]`, as
    it does on negative indices).
  * `g02` — 20 pushes, an alias, a push through the alias, reads through both
    names, a second list of 40: all five lanes agree.
  * `g03` — lists in a `make` body (`build(20)`, `build(3)`, `build(50)`) and a
    summing function: all five lanes agree.
  * `g04` — 20000 pushes: exit 1 with no output on all three targets; the C
    lanes print `20000`.
  * `g05` — fill to 16, then the 17th and 18th push: all five lanes print
    `16 15 17 16 15 18 17`.
  * `g06`, `d1` — lists of doubles that grow past the first block, and `d2`, a
    three-element control: i386 agrees with gen2 and `native_aot`; AArch64 and
    RV64IM refuse them by name.
  * `g07` — a list of 40 and a string built by 50 `concat`s sharing the heap:
    all five lanes agree.
  * `g08` — `xs[40]` after 40 pushes: exit 1 with no output on all three
    targets.
* The heap boundary, on all three targets (`/tmp/fpx/g/lgp/b0..b5`, `c0..c2`).
  A `concat` pad of 28798 bytes leaves the block for 4096 elements ending two
  bytes before the heap end (all three print `2049 2048`); a pad of 28800
  leaves it ending exactly on the last byte — i386 and AArch64 printed
  `2049 2048`, RV64IM exited 1 until the `bltu` fix, and all three print it
  now; a pad of 28802 leaves it two bytes past, and all three exit 1 with no
  output, as they do for 40000. `list_grow_exact.sa` is the committed form of
  the middle case, and its output is the same on seed-min, gen2, `native_aot`
  and the three targets: `28798 2049 0 2047 2048`.
* `list_grow_heap.sa`: exit 1 with 0 bytes of output on i386, AArch64
  (503530 emulator steps) and RV64IM (569111).
* Sweep (`/tmp/fpx/g/sweep_r.py`): all 966 `(fixture, target)` pairs under
  `selfhost/native32_tests`, its seven refusal directories and
  `selfhost/budget_tests` compiled *and run* with the
  previous tool (`n32s.aot`, the build of `8394ab0`) and with this one,
  comparing image bytes as well as size, output and status. The previous tool
  reproduces all 82 goldens committed at `HEAD` when given the `HEAD` sources.
  25 differences, all intended: the eight fixtures with an empty-origin list
  that is pushed, on all three targets, plus `fp_list_grow.sa` on i386.
  `list_grow_extra` and `list_grow_fixed` print the same bytes as before;
  `list_grow.sa`, `fp_list_grow.sa` and `list_grow_exact.sa` now run to the end
  where the previous tool stopped at the seventeenth push; the four fault
  fixtures still exit 1 with no output. No refusal changed status or text.
* Refusal matrices re-run by the gates: `refuse/` 127 of 127 refused with a
  `native32: ` diagnostic, `len_refuse/` 15, `refuse_no_x87/` 14 on AArch64 and
  RV64IM (all 14 accepted on i386), `struct_mutation_refuse/` 6,
  `struct_string_refuse/` 7, `struct_string_initializer_refuse/` 3,
  `budget_refuse/` 22.
* Gates: `test-native32`, `test-native-arm64`, `test-native-riscv64`,
  `test-sxmod`, `test-fn-budget`, `test-doc-claims` (all exit 0).
  `tools/sxisaexec_test` runs the three targets of `list_grow_exact.sa` and
  fails only on `http_get` (below).

## Not closed by this slice

* **A top-level list cannot be pushed from inside a `make`.** Probes `h1.sa`
  and `h2.sa`: native32 refuses with *push requires a list declared as [] in
  native32* and gen2 with *push statement: 'xs' is not a list*, while
  `native_aot` runs it. Pushes at top level, and lists declared in the body,
  work. This is older than this slice.
* **Nothing is reclaimed.** A block a list outgrew stays on the heap, and a
  `concat` result does too; a program that grows and shrinks repeatedly runs
  out of the 60 KiB. There is no collector (R04).
* **List parameters and returns, whole-list values and pushing into a nonempty
  literal list** are still refused, as is a list of doubles on AArch64 or
  RV64IM. Integer arithmetic is still 32-bit. R02 is not closed.
* **Programs near the code-page limit.** Every program that pushes into an
  empty-origin list carries the routine (85 to 148 bytes), so a program that
  fitted before can now be refused; `fp_list.sa` was one.
* **`http_get` in `tools/sxisaexec_test`.** The six-way row fails with
  `sxirexec: unknown IR builtin: id50`: the IR names the builtin by id, and
  `tools/sxirexec.sa` (`b_id_ir`, line 426) knows neither `http_get` nor an
  `idNN` spelling, so no build of that source passes the row. It fails the same
  way on the base commit and is unrelated to list growth; with that one
  `verify_six_way` call removed the rebuilt test passes (`SXISAEXEC-PARITY-OK`).
* **The AArch64 `concat` heap limit is 4096 bytes lower than on i386 and
  RV64IM.** `tools/native32.sa:2584-2585` compares the new cursor with `0x420000`
  where the other two compare with the heap end (`0x8069000` and `0x421000`);
  the instruction words are in 29 AArch64 fixture images. A `concat` whose
  cursor lands in the last 4096 bytes of the heap therefore exits 1 on AArch64
  and runs on the other two (probe `c1.sa`: 30400 on i386 and RV64IM, exit 1 on
  AArch64; `c0.sa` and `c2.sa` agree on all three). This is older than this
  slice, the constant is not in the list-growth path, and it is left for its
  own change.
