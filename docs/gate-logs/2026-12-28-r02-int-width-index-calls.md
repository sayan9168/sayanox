# R02 integer-width index sites, nested mixed gives, recursive first-operand sites and exit contexts (native32) — gate log (2026-12-28)

## Slice

After the push slice, four shapes still kept a widened make on the
32-bit kind: a call consumed as an index (`xs[big(n) % 4]` — the
operand scanner rejected any call inside an index bracket), a
call-mixed give nesting the call in another call's arguments or an
index (`give wrap(big(n)) + 1`, `give xs[big(n) % 4] + 1` — the
bracket-kind rule), a recursive or mutually recursive call as an
operand (`give rec(n - 1) * 2` — the blanket `fn_reaches` guard), and
a call in `exit(...)`. Probing showed the emitter already handled
all four once the make was widened (index emission FP-evaluates and
truncates a double index text — the path a double variable index
takes; argument conversion follows the fixed-point parameter kinds;
the exit emission truncates the FP walk); only the scan blocked
them. This slice relaxes the scan:

- `tools/native32.sa`: `dbl_fp_arith_operand_inner` no longer gates
  call counting on index-bracket depth — a call at any bracketing
  (group, call arguments, literal, index) counts as operand
  consumption, because every index emission route truncates the FP
  walk. `dbl_mixed_give_ok` drops its bracket-kind stack rejection
  entirely; the remaining give guard is re-entrancy. New
  `dbl_reach_first_ok` — a call chain reaching the containing body is
  safe when the reaching call is the single first operand token:
  operands materialize left to right into static pair slots, and a
  re-entrant evaluation would overwrite a pending slot, but nothing
  is pending while the first operand runs, and its result is copied
  out of the shared return pair only after it returns. Groups and
  prefix operators before it materialize nothing. The guard is
  shared by the mixed-give rule and every eligibility site
  (show/hold/assignment/condition/give/push/set), replacing the
  blanket reach rejection. A new eligibility branch accepts
  `exit(...)` arguments (whole-call unguarded, operand shapes under
  the reach guard, no `home_bad` — the value never reaches a give).
- `selfhost/native32_tests/fp_int_width_index_calls.sa` (+ frozen
  `.want`): index consumption in show, condition, string index and
  arithmetic; an argument-nested mixed give; first-operand recursive
  and mutually recursive doubling gives; wired through
  `xc_native_width_store` (C-lane oracle on i386, emulator output on
  AArch64/RV64IM; sizes 9035 / 22868 / 25256).
- `selfhost/native32_tests/fp_int_width_exit.sa` (empty `.want`):
  an exit-only make takes the double kind through its exit site and
  truncates to status 25; wired through `xc_runtime_fp_oracle` with
  expected status 25 beside `exit_double_runtime`.
- `fp_int_width_scope.sa` shrank to the remaining boundaries: the
  recursive and mutual pins now put a pending operand before the
  reaching call (`give 46341 * grow(n - 1)`,
  `hold y = 46341 * callee(n)`), which still wraps on every target;
  the index pin moved to the new fixture. Sizes 8500 / 22868 / 25256.

## Side effects (audited, accepted)

- `list_index`: `idxfn` widens through its index site
  (`xs[idxfn(0)]`), so the index evaluates through the FP trunc path
  (i386 pin 8596 -> 8652; AArch64/RV64IM goldens regenerated).
  Output verified byte-identical to the frozen `.want` before the
  pin moved.

## Still 32-bit in this slice

Recursive/mutually recursive sites whose reaching call follows a
pending operand (`give 2 * rec(n - 1)` — the pending pair slot the
nested evaluation would overwrite), bare-name/literal/comparison
list elements, struct-field *lists*, and nested list literals
(refused at emission, as before). The refusal matrix stays 156.

## Verification (local, this slice)

`test-native32`, `test-native-arm64`, `test-native-riscv64`,
`test-sxisaexec` and `test-fn-budget` pass; `test-doc-claims` and
`./sx verify-entry` re-run at commit time. Census after staging:
1,147 tracked `.sa` files, 8,563,069 bytes.
