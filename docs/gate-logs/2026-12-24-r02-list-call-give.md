# R02 list-valued functions: give / hold / len over `-> list` calls (2026-12-24)

## What changed

`tools/native32.sa` now lowers the whole `-> list` call surface:

- **Give shapes (act 37)** all publish one shared `(base, length, cap)` triple
  in `fn_retlist`: a literal (`give [4, 5]`, materialized then mirrored
  upward), a body local (`give x`, including a growable local whose `@` word
  holds a frame base -- published through the shared growth routine with
  capacity set equal to length so the first request always copies the block
  into the heap), a `list` parameter (republishing the caller's block), and a
  nested `-> list` call (`give lit()`, `give f(...)`). An early give inside a
  `when` branch works; double-element lists keep the 8-byte stride on every
  path (double literal local, double parameter).
- **Bind (act 38)** pops the triple the caller pushed and stores base ->
  `@name` (slot+4), length -> `#name` (slot+8), cap -> slot, then registers
  `|name=1|`, `@`, `#`, `!` so the ordinary index and `len` paths read the
  bound name. `len(f(...))` evaluates the call and reads `retlist+4`.
- **Refusals (matrix 152 -> 154)**:
  | fixture | diagnostic |
  | --- | --- |
  | `refuse/listcall_show.sa` (`show lit()`, also `show <list name>`) | `a whole list is not a value in native32 (index it, or take len(...))` |
  | `refuse/list_give_program.sa` (`give a` of a program-level list) | `giving a program-level list is not supported in native32 (bind it to a local first)` |

  The program-level diagnostic is selected by consulting a snapshot of the
  main program's `listnames` (`toplevel_listnames`, taken right after the
  top-level `emit_statements`), because the body walk swaps in a scope where
  only the body's own names exist; without the snapshot the generic
  "give needs a list name" shape refusal fires first.

- **Fixtures**: `list_give` (i386 8608; literal, parameter-share, local,
  pushed local, tail, `when`-conditional, double local and double parameter
  gives, `len(<list call>)` and `len(<list var>)`) and `list_give_call`
  (i386 8540; push-grown result, `len` of a bound result, double parameter,
  computed elements) answer their frozen `.want` on i386, AArch64, RV64IM
  (emulated), the gen2 C lane and native AOT, with byte-identical cross-ISA
  data images and repeatable encodes. Registered in `xc_containers` through
  the runtime-FP family (`fx_names` with i386 pins 8608 / 8540), following
  `list_rebind_double`: their doubles give the 64-bit images an FP-helper
  third load beyond the brk grant, which the shared-data byte compare of
  `xc_text_oracle` cannot read, while the runtime-FP oracle accepts the
  two-or-three-load layout and checks the output on every target instead.

## Defects found and fixed (all i386-only; a64/rv64 lanes passed throughout)

1. **Slot number used as a block pointer**: the give published the
   descriptor's frame slot *number* (e.g. 655344) as `desc.ptr` instead of
   its runtime address (`emit_slot_addr`), so the growth routine's copy read
   a bogus absolute address and segfaulted before any output.
2. **Act-38 pop/store order**: the stores were written as base -> slot+4,
   len -> slot+8 with a stray store and a dropped pop, so `#name` held the
   base and the length word was lost. The caller pushes cap, len, base (base
   on top); the pops now land cap -> slot, len -> slot+8, base -> slot+4 in
   the order the a64/rv64 lanes already ran.
3. **`len(<list call>)` did not push**: the path loaded `retlist+4` into the
   accumulator and left it there, so `show len(f())` popped a stale stack
   word (first call printed a leftover `1`, later calls garbage). Both
   list-call `len` sites now push the accumulator.
4. **Frame base published without the heap copy**: a body give of a growable
   local published its frame-resident `@` base directly; the frame dies on
   return. The local give now always publishes through the growth routine
   with `cap == len`, which copies a frame block up (and re-copies a heap
   block harmlessly).

A related real collision was fixed earlier in the slice: a top-level
`hold a = <listcall>` allocated only 4 data bytes for a 3-word descriptor,
overwriting `depth_slot`/`fp_slot` allocated later at the gate; the hold now
allocates 12 (`islistcall_hold` gives `fwords = 3`).

## Lanes

| lane | list_give | list_give_call |
| --- | --- | --- |
| i386 (native32) | ok, 8608 bytes | ok, 8540 bytes |
| AArch64 (sxisaexec) | ok | ok |
| RV64IM (sxisaexec) | ok | ok |
| gen2 C lane (gcc) | ok | ok |
| native AOT (x86-64) | ok | ok |
| cross-ISA data image | byte-identical | byte-identical |
| repeatable encode | yes | yes |

## Gates

Run serially on this branch after the final build; every lane returned `[OK]`.
The branch then merged `origin/main` (PR #170: FFI tests, `compiler_min`
superset, 156-chunk bundle) and all four gates were re-run serially on the
merged tree, green again; the census repinned to 1,131 tracked `.sa` files /
8,442,439 bytes and the bundle was re-verified with `pack-compiler`
(156 parts, byte-identical round trip).

| gate | result |
| --- | --- |
| `./sx target test-doc-claims` | `[OK]` — census 1,110 tracked `.sa` files / 8,415,659 bytes pre-merge, 1,131 / 8,442,439 post-merge; boundary "154 refusals + 8 all-target double-list controls + 3 double-struct-field controls" |
| `./sx target test-native32` | `[OK]` (after moving both fixtures to the runtime-FP family; the first run passed with the `xc_text_oracle` registration, the rerun with the final one; green again post-merge) |
| `./sx target test-native-arm64` | `[OK]` (first run failed the shared-data compare on the FP-helper third load; fixed by the runtime-FP registration, rerun green; green again post-merge) |
| `./sx target test-native-riscv64` | `[OK]` (green pre- and post-merge) |
