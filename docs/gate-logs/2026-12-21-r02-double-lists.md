# R02 slice: double-element lists on all three targets (2026-12-21)

## Scope

Double-element lists (8-byte `(low, high)` elements) now compile and run on
i386, AArch64 and RV64IM: literal lists, `push`, growth past the first block
and the move to the list heap, indexed stores, aliases (including
recursive-frame locals) and `big_literal_runtime`'s mixed list. The four
`arch != 0` refusals in `tools/native32.sa` are gone.

## Compiler changes (`tools/native32.sa`)

- `emit_checked_index` kinds 5/6 (double element address) on AArch64/RV64IM:
  the two common doublings make the four-byte byte-offset, kind 5 adds one
  more doubling for the eight-byte stride, and kind 6 negates first then
  doubles (descending frame-local list), sign-extends (`SXTW X12, W12`;
  the RV `W` ops already sign-extend) and joins the base exactly as the i386
  SIB scaling (`base + ((-idx)*2)*4`) does.
- `emit_dbl_list_read` / `emit_store_indexed_pair`: i386 byte sequences kept
  verbatim inside `when arch == 0`; AArch64 pops the address into `x0`, puts
  the pair's address in `x9` (`a_abs`) and copies both words through `w1`
  (`LDR/STR W1,[X0/X9]`); RV64IM mirrors it with `a0`/`a5` (`LW/SW`).
  The first arm64/rv draft swapped the load/store registers and copied
  pair -> element (zeroing the element on every read); the four words were
  corrected to element -> pair.
- The four refusals removed: push path (`:9617`), `emit_list_grow_init`
  (`:11044`), `emit_list_set` (`:11123`) and the double-list literal
  (`:11499`); all downstream code was already arch-generic.
- RV64IM growth defect fixed: the copy's byte count hardcoded four bytes per
  element because the allocator clobbers `a2` (the element size). The frame
  is now 32 bytes (16-byte aligned) with the size spilled at `16(sp)` and
  loaded back before `MUL` -- the same pre-call computation arm64 makes in
  `w17`. Symptom: after the move, elements past the first half read 0
  (`fp_list_grow` lines 7+, `fp_grow_local` line 5 on RV64IM only).

## Gate changes

- `tools/sxisa_gates_lib.sa`: the `refuse_no_x87/` refusal call (8) is
  replaced by an all-target loop over the eight controls that builds each
  fixture and, away from i386, runs it under `sxisaexec --arch` against its
  `.want`; `fp_list`/`fp_list_grow` leave the must-refuse branch and join
  `xc_runtime_fp_oracle`; `big_literal_runtime`'s non-i386 refusal becomes
  `xc_runtime_fp_oracle`; `fp_double_list` joins the i386 C-lane oracle list.
- `tools/sxaudit_gates_lib.sa`: the `xa_native32_boundary_controls` anchors
  follow (guide sentence, gate string, `144/8` show line -> `144 refusals +
  8 all-target double-list controls`).
- Fixtures: header comments on `fp_list`, `fp_list_grow`, `fp_double_list`,
  `list_fixed_alias_double`, `big_literal_runtime` no longer claim AArch64/
  RV64IM refusals; `refuse_no_x87/fp_double_list.want` added (`1.5`, the C
  lane / i386 output).

## Evidence

- arm64 + riscv64, all ten fixtures (`fp_list`, `fp_list_grow` and the eight
  `refuse_no_x87/` controls): compile, run under `sxisaexec`, byte-equal to
  their `.want` (nine existing wants + `fp_double_list` = `1.5`).
- `big_literal_runtime` matches its want on arm64 and riscv64.
- i386: unchanged byte paths; the C-lane cross-check now also covers
  `fp_double_list`.
- Refusal counts: `refuse/` stays **144**; `refuse_no_x87/` goes from
  **8 refusals to 8 positive controls** on AArch64/RV64IM.
- Pinned i386 sizes unchanged (`fp_list` 8992, `fp_list_grow` 9072,
  `big_literal_runtime` 8960, `big_literal` 8366/16558 ELF64).
