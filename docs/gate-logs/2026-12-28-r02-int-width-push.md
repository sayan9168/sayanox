# R02 integer-width push-grown lists, push/set call sites and grouped mixed gives (native32) — gate log (2026-12-28)

## Slice

After the nested/grouped slice, three shapes still kept values on the
32-bit kind: a list grown only by pushes (`hold xs = []` then
`push(xs, a * a)` — the literal-element widening never sees a push), a
widened call consumed by `push(xs, f(...))` or stored by element
assignment (`xs[i] = f(...)` — not an eligible call site, so the callee
published integer results and every such store truncated), and a
call-mixed `give` with the call inside a plain group
(`give (big(n) + 1) * 2` — `dbl_mixed_give_ok` demanded bracket depth
0). Probing showed the emitter already stored push/element values
through the FP evaluator once the list and the callee were marked
double; only the scan blocked them. This slice relaxes the scan and
one emission branch:

- `tools/native32.sa`: new `dbl_push_value_ok` — a push value is a
  list-widening trigger when it is a guarded run-time arithmetic
  expression (`dbl_elem_fp_ok` / `dbl_elem_wide`, the literal-element
  shapes), or a whole call of a make that is not the containing body
  and cannot reach it (`fn_reaches` guard; top-level pushes have no
  containing make). The scope scan's push trigger marks the list `=2`
  from it, exactly like a literal element, and `emit_list_grow_init`
  already reserves the 8-byte element path for a marked list.
- Eligibility (`dbl_call_uses_show_or_top_level_store`) accepts a
  widened make consumed by `push(xs, ...)` or `xs[i] = ...` —
  whole-call stores unguarded, operand shapes under `fn_reaches`,
  storing sites under the `home_bad` guard (a body with an unguarded
  mixed give). The scan's existing triggers then mark the destination
  list double when the stored value is double, and a whole double
  call stored into a double list takes the pair path
  (`dbl_call_value`, beside the FP-walk/arithmetic routes, in both
  `emit_list_append` and `emit_list_set`).
- `dbl_mixed_give_ok` stacks one bracket kind per open bracket
  (group / call arguments / index) instead of demanding depth 0: a
  call inside a plain group evaluates like a depth-0 call, while a
  call inside another call's arguments or an index bracket still
  refuses, as does a recursive grouped give (`fn_reaches`).
- `selfhost/native32_tests/fp_int_width_push.sa` (+ frozen `.want`):
  an arithmetic push-grown list, a whole-call push into a fresh list,
  element assignment of a call, an arithmetic-over-call push, a
  grouped call-mixed give, and a struct-field-reading mixed give;
  wired through `xc_native_width_store` (C-lane oracle on i386,
  emulator output on AArch64/RV64IM; sizes 9160 / 22868 / 25256).

## Side effects (audited, accepted)

- `list_grow`: arithmetic pushes (`k + 100` in the fill loop, through
  both aliases) widen its lists to the double kind (i386 pin
  8316 -> 8848; AArch64/RV64IM goldens regenerated; joined the
  runtime-FP fixture family beside `list_set` — the pair growth path's
  data layout is target-specific). Output verified byte-identical to
  the frozen `.want` before the pins moved.
- `list_literal_grow_order`: `value` widens through its push site, so
  the literal and the push both store through the pair evaluator
  (i386 pin 8342 -> 8714; cross-ISA data compare exempted beside
  `string_compare_nested`; deterministic image, header and output
  oracle still checked). Output unchanged.
- `list_grow_extra`: `twice` widens through the push in `visit` and
  the arithmetic pushes widen the top-level lists (AArch64/RV64IM
  goldens regenerated). Output verified against the frozen `.want`
  through `sxisaexec` before regenerating.

## Still 32-bit in this slice

Recursive and mutually recursive call sites (the `fn_reaches`
guard), index consumption, call-mixed gives nested in call arguments
or indices, recursive grouped gives, calls in `exit(...)` contexts,
bare-name/literal/comparison list elements, struct-field *lists*, and
nested list literals (refused at emission, as before). The refusal
matrix stays 156.

## Verification (local, this slice)

`test-native32`, `test-native-arm64`, `test-native-riscv64`,
`test-sxisaexec` and `test-fn-budget` pass; `test-doc-claims` and
`./sx verify-entry` re-run at commit time. Census after staging:
1,145 tracked `.sa` files, 8,558,062 bytes.
