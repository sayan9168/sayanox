# R02 integer-width call-mixed give (native32) — gate log (2026-12-28)

## Slice

The guarded make-return rule widened arithmetic-only `give`s to the
double ABI, but a `give` mixing arithmetic with a call stayed on the
32-bit integer path (`fp_int_width_scope.sa` pinned the wrap:
`n * n + identity(n)` at 46341 printed `-2.14743e+09` instead of the C
lanes' `2.14753e+09`). The stated hazard was reentrancy: FP operand
pairs are absolute data slots. Reading the evaluator shows every
operand/result pair is a fresh per-site data slot (`fp_copy`,
`fp_binop`, `emit_int_to_dbl_pair` all allocate), so a pending operand
can only be overwritten if the call chain re-enters the same body and
re-evaluates the same slots. This slice widens exactly the acyclic
shape:

- `tools/native32.sa`: new `dbl_mixed_give_ok` guard (arithmetic with
  calls; no comparison/logic/string operand; every call at bracket
  depth 0 naming a numeric callee -- `len`/`string_eq` or a numeric or
  double `make`; `fn_reaches` proves the callee chain cannot reach
  back into the giving body). `dbl_scan_scope` accepts such a give
  under the existing call-site rule; an unguarded mixed give still
  keeps the whole function integer (`body_has_bad_mixed_give`).
  `emit_dbl_give` routes guarded mixed gives through
  `emit_fp_expression` instead of the wrapping integer path.
- `selfhost/native32_tests/fp_int_width_call_give.sa` (+ frozen
  `.want`): `n * n + identity(n)` in both operand orders, whole-call
  `show` and top-level stored call sites, wired through
  `xc_native_width_store` (C-lane oracle on i386, emulator output on
  AArch64/RV64IM; sizes 8572 / 22868 / 25256).
- `fp_int_width_scope.sa` shrinks to the remaining boundary it now
  pins alone: integer-list elements (`[a * b]` still wraps,
  `-2.14748e+09`; sizes 8240 / 16432 / 16432).

## Side effects (audited, accepted)

Existing fixtures that widened with the rule because their makes give
a call beside arithmetic under whole-call `show` sites: `list_body`
(`pick`, i386 pin 8500 -> 8544) and `list_index` (`choose`, 8564 ->
8596), with AArch64/RV64IM goldens regenerated (both were already in
the runtime-FP family, so no cross-ISA data compare applied); and the
budget chain fixtures `chain2`/`chain3`/`chain8` (`give c() + 1`
acyclic chains, i386 8236 -> 8496), which joined the seven
runtime-width fixtures exempted from raw cross-ISA data comparison in
`bg_cross_isa_data` (ELF64 helper-load headers validated instead, as
for the four earlier no-call widenings). Outputs are unchanged
everywhere (small values). Verified unchanged: `concat_len` (the
`chr(...)` call sits inside `len(...)` arguments -- depth rule),
`recursion`, `struct_num`, `struct_string`, `list_call` (cyclic gives
-- reachability rule), `struct_string_frame` (its give reads string
fields, which the existing string-value guard flags), and both
`@budget` frame-refusal fixtures (same diagnostics).

## Still 32-bit in this slice

Nested or grouped calls in a give, cyclic/helper-recursive shapes,
mixed gives reading a struct field, integer-list elements, in-body
arithmetic call sites, multi-call lines and logic-chain sites. The
refusal matrix stays 156 (no shape became refused; guarded shapes
that were legal-but-wrapped are now legal-and-double).

## Evidence

- `./sx target test-native32` PASS, `./sx target test-native-arm64`
  PASS, `./sx target test-native-riscv64` PASS (includes the new
  fixture on all three targets, its C-oracle/store checks, the
  regenerated goldens, and the shrunken boundary fixture).
- `./sx target test-sxisaexec` PASS (SXISAEXEC-PARITY-OK).
- Probes on all three targets and the native_aot oracle agreed
  line-for-line before the pins were written.
- Docs: STATUS.md integer-width row + dated note, NATIVE32.md width
  paragraphs, REMAINING_WORK R02 ledger and reconciliation paragraph.
