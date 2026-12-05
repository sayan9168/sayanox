# 2026-12-05 — `exit(<double>)` truncates toward zero (R02, native32)

## What landed

* **`exit(<double>)` is accepted and truncated toward zero**, exactly as the C
  lanes truncate it (`sx_exit` is `exit((int)(long)v)`), so the status is the
  low 32 bits of the value truncated toward zero to 64 bits and the kernel
  keeps its low byte: `exit(1.5)` is status 1, `exit(2.9)` is 2, `exit(0 - 2.9)`
  is 254, `exit(0.5)` is 0 and `exit(3000000000 + 0.5)` is 0. This is the same
  rule the index of a list element or a string byte and `chr(<double>)` already
  followed on i386; `exit` was the one integer position that did not.
* **A literal-only status is folded by the compiler on every target**, as a
  constant `show` is. `fp_status_word` reads the correctly rounded double the
  constant folder produced: it normalises the magnitude into `[1, 2)`, takes
  the mantissa as an integer below 2^53, drops the fractional bits with `%`
  (the C remainder of two exact integers) and keeps the low 32 bits, so no step
  rounds. A constant comparison or `&&` / `||` chain answers 0 or 1 and folds
  through the existing `fp_fold_logic`.
* **A status computed at run time needs the x87 unit.** On i386 the double is
  evaluated by `emit_fp_expression` and truncated with `fistp qword`, whose low
  word is the `(int)` of the C cast; AArch64 and RV64IM refuse it by name
  (*"exit of a run-time double needs the x87 unit; only i386 has a floating-point
  unit"*). A double variable, a double-returning call, an arithmetic expression
  over them and a double list element all take this path.
* **The exit expression is evaluated once.** The action block used to call
  `emit_expression` again on the same text the generic expression block had
  already emitted, so every `exit(...)` carried its expression twice. The text
  is spent after the first evaluation; the two pre-existing exit fixtures keep
  their output and status and their text segment shrinks (`exit_code.sa` by
  7 / 16 / 24 bytes on i386 / AArch64 / RV64IM, `exit_code_var.sa` by
  27 / 68 / 108).
* **Fixtures.** `exit_double.sa` (status 1), `exit_double_neg.sa` (254),
  `exit_double_big.sa` (0) and `exit_double_cmp.sa` (1) run on all three
  targets; `exit_double_runtime.sa` (status 4) runs on i386 and is refused on
  the other two, so `refuse_no_x87/` is 7 -> 8. The oracles are `native_aot`,
  the lane the other exit fixtures use, because the seed profile has no `exit`
  and gen2 rejects a bare `exit(...)` statement.

## The defect this closed

`exit(<fractional literal>)` answered with the low byte of the high word of
the literal's IEEE pattern: `exit(1.5)` exited 0 and `exit(2.9)` exited 51
where both C lanes exit 1 and 2. A bare decimal literal is exempt from the
"this is a floating-point expression" classification (the actions that own a
double read it themselves), so `exit` emitted it through the integer emitter,
which pushed the 8-byte value on the stack and left the accumulator holding the
high word when the exit sequence ran. Found while listing what is still open in
R02; the index, string index, `chr` and condition positions were probed at the
same time and were already correct on i386.

## Other corrections made in the same commit

* `docs/NATIVE32.md` still said a literal of 2^31 or more in an integer context
  (`hold m = 3000000000`) is refused. It has been a double value since
  2026-12-04: i386 stores it and prints `3e+09`, the other two targets refuse
  the stored double by name.
* `docs/STATUS.md` still gave `numstr_dbl.sa` 18 output lines; it has 17.
* `docs/BUILTINS.md` said the native32 backend implements `numstr` "and none of
  the others"; it also implements `exit`.

## Evidence

* 26 status expressions compared with both C lanes (`native_aot` on the bare
  statement, gen2 on `hold z = exit(...)`): 16 constant ones agree on i386,
  AArch64 and RV64IM (`1.5` -> 1, `2.9` -> 2, `0 - 1.5` -> 255, `7 / 2` -> 3,
  `3000000000 + 0.5` -> 0, `2147483647.9` -> 255, `2147483648.5` -> 0,
  `0.5` -> 0, `1000000.5` -> 64, `(1.5 + 2.5) * 3` -> 12, `3000000000` -> 0,
  `0 - 3000000000` -> 0, `9000000000000000000.0` -> 0, `0.0 / 0.0` -> 0,
  `1.5 < 2.5` -> 1, `2.5 < 1.5` -> 0); 6 run-time ones agree on i386
  (`n + 1.5` for `n` = 3, -3 and 2147483647; a double variable; a
  double-returning call; a double list element) and are refused by name on the
  other two; `1.5 / 0` is refused by name on all three (the C cast is undefined
  for an infinity) and the integer statuses 3 and `0 - 1` are unchanged.
* Sweep: all 834 `(fixture, target)` pairs under `selfhost/native32_tests`
  compiled *and run* with the previous tool (the merged `69b7502`, rebuilt from
  its source) and with this one, comparing image bytes as well as size, output
  and status. 21 differences, all intended: the five new fixtures (15 pairs)
  and the two pre-existing exit fixtures (6 pairs), whose text segment is
  smaller because the expression is evaluated once. No other image changed and
  no golden, size pin or entry pin moved.
* Gates: `test-native32`, `test-native-arm64`, `test-native-riscv64`,
  `test-sxmod`, `test-fn-budget`, `test-doc-claims` (all exit 0).

## Not closed by this slice

The other process-control builtins (`arg_count` / `arg`, `getenv`,
`run_command`, `spawn`) are still outside the subset. A run-time double on
AArch64 or RV64IM is still a named refusal, `exit` included. Integer arithmetic
is still 32-bit. R02 is not closed.
