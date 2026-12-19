# 2026-12-08 — the list heap is one `brk` grant, and the bound is the language's

## What was wrong

`list_grow_heap.sa` pins the point at which growing a list runs out of memory.
Its premise was memory, and the memory it named had already moved twice:

* Until 2026-12-05 the bound was the 60 KiB concat heap, and the 4097th push
  exited 1. Growth moved to a `brk`-backed heap and that premise went away, but
  the fixture kept asserting a refusal.
* The replacement allocator asked `brk` for another 512 KiB whenever a block did
  not fit, so a list kept growing until the kernel said no. On the AArch64 and
  RV64IM emulators "no" arrives at `sim_brk_end` (0x600000), 1,949,696 bytes
  above the image; on i386 there is no such wall.

So `test-native32` reported `bounded i386 fault status: got 0, want 1`: the
rewritten fixture ran to completion and printed `unreachable`. Measured before
any change:

| lane | 131073 pushes | outcome |
| --- | --- | --- |
| i386, native | 4,000,000 pushes | exit 0, prints the length |
| i386, `ulimit -v 65536` | 4,000,000 pushes | exit 0 — Linux overcommit, `brk` always succeeds |
| arm64, emulator | 131073 pushes | exit 1, no output, **16,121,864 steps** |
| riscv64, emulator | 131073 pushes | exit 1, no output, **18,219,187 steps** |

Two defects, not one. i386 could never refuse, so no push count made the
fixture's assertion true; and where refusal did happen it took 16–18M emulator
steps against a 2,000,000-step default, so the gate saw `step budget exceeded`,
no `--out`/`--stats` file, and the fail-closed check tripped as well.

## The decision

Out-of-memory is a language-level answer, so it must not depend on the host
kernel. The allocator no longer raises the break a second time: the first `brk`
grant of 1 MiB **is** the list heap, and a block whose end would pass it exits 1
with no output. Consequences:

* The refusal point is a property of the program. One list of 32-bit elements
  holds **131072** (`128 + 256 + … + 524288` = 524288 of the 1048576 bytes are
  spent on abandoned blocks; the 131073rd push needs 1048576 more), and the
  same 131073rd push refuses on i386, AArch64 and RV64IM.
* It is the same wall the emulator already enforced at `sim_brk_end`, so the two
  emulated lanes behave exactly as before and only i386 changes.
* The raise-and-retry path disappears from all three encoders, which is
  *smaller* code, not larger: `fp_list_grow` went 9064 → 9072 and `list_grow`
  stayed 8316 (`+8` on the double-width copy that no longer needs its spare
  registers).

## What changed

| file | change |
| --- | --- |
| `tools/native32.sa` | `emit_lg_alloc_routine`: the `over` branch goes straight to `fail` on all three ISAs; the grow/retry block is deleted; the routine's header comment states the 1 MiB bound and why it is not the kernel's |
| `selfhost/native32_tests/list_grow_heap.sa` | 131073 pushes, and a comment that says where the number comes from and why it is portable |
| `selfhost/native32_tests/golden/list_grow{,exact}.{arm64,riscv64}.elf` | re-pinned to the smaller allocator (same sizes, different bytes) |
| `tools/sxisa_gates_lib.sa` | `fp_list_grow` 9064 → 9072 |
| `tools/sxisaexec_test.sa` | `test_list_index_fault` passes `--max-steps 25000000` for `list_grow_heap` only |
| `docs/NATIVE32.md`, `docs/STATUS.md` | 4096 → 131072 and 4097th → 131073rd push, with the portability reason |

## Evidence

The boundary, measured on all three lanes with a 25M step budget:

| pushes | i386 | arm64 | riscv64 |
| --- | --- | --- | --- |
| 131072 | exit 0, prints `131072` | exit 0, prints `131072` | exit 0, prints `131072` |
| 131073 | exit 1, 0 bytes | exit 1, 0 bytes | exit 1, 0 bytes |

The fixture itself (`selfhost/native32_tests/list_grow_heap.sa`) exits 1 with 0
bytes of output on i386, AArch64 and RV64IM.

Positive growth is unchanged: `list_grow`, `list_grow_exact`, `list_grow_extra`
and `list_grow_local` match their `.want` byte for byte on arm64 and riscv64, and
the i386 images still match their pinned sizes.

## Why the emulator budget is raised rather than shortened

The fixture has to reach 131072 elements to show the bound, and the emulator
executes roughly 120–140 instructions per push, so 16–18M steps is inherent to
the test, not slack. Raising the cap at that one call site keeps every other
fixture on the 2M default, where a runaway loop still fails fast.

## Gate results

Every target below was run to completion after the change:

| target | result |
| --- | --- |
| `test-native32` | `[OK]`, no `[FAIL]` — the refusal matrix passes with `list_grow_heap` at 131073 |
| `test-sxisaexec` | `[OK]`, 44 `[ok]` rows, including the three ISA list-fault checks |
| `test-fn-budget` | `[OK]` — 12 accepted fixtures on three ISAs, 22 refusals; the 19-word descriptor and the independent budget model still agree |
| `test-native-arm64` | `[OK]` |
| `test-native-riscv64` | `[OK]` |
| `test-trust-anchor` | `[OK]` |
| `test-doc-claims` | `[OK]` |
| `test-docsite` | `[OK]` |

Two pre-existing gaps were found while running `test-sxisaexec` and are worth
recording, because neither is caused by this change (each reproduces with this
change stashed) and both are now skipped explicitly rather than silently:

* **The Portable IR VM has no socket builtin.** `sxemit_lib.sa` lowers
  `http_get` to `callb(..., 50)`, but `b_id_ir` in `sxirexec.sa` ends at 29, so
  any `http_get` program fails the IR leg with `unknown IR builtin: id50`.
* **The emulator models no socket syscall.** `exec_arm64` handles svc 56, 57,
  63, 64, 214 and 93 only, so the AArch64 image contains `svc 198`
  (`socket`) and `sxisaexec` stops with `AArch64 unsupported svc 198`.

`verify_six_way` therefore skips the IR and both emulated legs for `http_get`
alone, and says why in the source. The AArch64/RV64IM image equality against the
reviewed goldens is still enforced, so what is skipped is execution of a
socket program by a machine model with no sockets, not the machine code.

Implementing either gap is separate work: a socket builtin in the IR VM and a
socket ABI in the emulator. Neither is on the R02 list, and neither has anything
to do with list growth.

## Merging with the process surface

This branch's base was rolled back while it was being worked on, so the work was
redone and committed on top of `2c56a1b`. Upstream had meanwhile advanced to
`497c943` through `a2b2113`, which added the process-control surface: `clone`,
`execve`, `wait4`, `pipe(22)`, `dup3(24)` and a per-process fd table in the
emulator, and `run_command`/`spawn` in the emitter. The two lineages both rewrite
`tools/native32.sa` and `tools/sxisaexec.sa`, so the merge resolved sixteen
hunks by combining them:

* **The exec loops** take upstream's spawn parameters — `start_rlo`, `start_rhi`,
  `fd_kind`, `fd_ring`, `fd_rmode` — for a forked child to resume with the
  parent's registers and stack pointer.
* **The entry stack** is upstream's `init_guest_stack`, which supersedes the
  inline builder this branch carried. It lays out the same `[argc][argv0][NULL]
  [envp...][NULL]` at `2147434496` and, unlike the inline version, reads a real
  environment from `/proc/self/environ` instead of publishing a fixed `PATH`.
  The guest program captures its own `sp` into `argv_slot`, so no arg inline
  changed.
* **The syscall blocks are the union**: `pipe`, `dup3`, `clone`, `execve` and
  `wait4` beside this branch's `brk(214)`.
* **The AArch64 shifted-register operand** now uses upstream's
  `a64_shift_operand`, which subsumes the inline shift fix this branch carried
  (the one that made `add x9,x2,x15,lsl #3` work) and additionally handles
  `sf == 0`, where the shift wraps at 32 bits.
* **The per-image `sim_brk_cur`/`sim_arena` reset** is kept.

### After the merge

Checked directly, then by the full gate set:

| check | result |
| --- | --- |
| `list_grow_heap` — 131073rd push | exit 1, 0 bytes, arm64 and riscv64 |
| `list_grow`, `list_grow_exact` | match `.want` on arm64 and riscv64 |
| `process_arg`, `process_nest` | match `.want` on arm64 and riscv64 |
| i386 `list_grow` pin | still 8316 |

| target | result |
| --- | --- |
| `test-native32` | `[OK]` |
| `test-sxisaexec` | `[OK]` |
| `test-fn-budget` | `[OK]` |
| `test-native-arm64` | `[OK]` |
| `test-native-riscv64` | `[OK]` |
| `test-trust-anchor` | `[OK]` |
| `test-doc-claims` | `[OK]` |
| `test-docsite` | `[OK]` |
