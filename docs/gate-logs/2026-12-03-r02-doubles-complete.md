# 2026-12-03 — doubles complete on i386, `&&` / `||` on all three targets (R02, native32)

## What landed

The double story of `tools/native32.sa` is no longer "a double can be shown,
stored, reassigned and passed": it is a number. On i386 a double can now be
computed with, compared, indexed, collected into a list and used in a logical
chain. On AArch64 and RV64IM every run-time double is still refused by name,
because those targets have neither an x87 unit nor the `%g` formatter; a
literal-only expression still folds at compile time on all three.

* **Floating-point expressions (i386).** `+ - * / %`, the six comparisons,
  parentheses and a prefix minus over any mix of double literals, stored
  doubles, double parameters and results, double list elements and 32-bit
  integers. An integer operand is converted with x87 `fild`; the result is the
  same 8-byte `(low, high)` pair a stored double uses, so it can be shown,
  held, assigned, passed, returned, compared or indexed. NaN compares false
  against everything but `!=`; `inf`, `-inf` and `-nan` print as the C lanes
  print them.
* **`%`.** Integer `%` keeps the C lanes' `sx_mod` rule (truncating division,
  the remainder takes the sign of the dividend). A double `%` truncates both
  operands to 64-bit integers first, as `sx_mod` casts to `long`. A divisor of
  zero — integer or double — exits 1 with no output on all three targets; the
  C lanes print `division by zero` on stderr and exit 1.
* **A variable assigned a double anywhere in its scope is a double from its
  declaration.** `hold n = 3` then `n = f` then `show n + 1` prints `2.5`,
  because the whole-scope scan marks `n` before anything is emitted.
* **A list of doubles (i386).** A list whose elements are doubles gets 8-byte
  elements and the index is doubled before the checked-index code runs: a
  literal (`[1.5, 2.5, 3.5]`), a computed element with a double parameter
  (`[k, 1]`), a growable list filled by `push`, an indexed store of a double
  or of an integer, an alias of a growable list, a double index (truncated
  toward zero, then bounds-checked) and `chr` of an element all work.
* **`&&` and `||` on i386, AArch64 and RV64IM.** Both in a condition and as a
  value (`show a && b`, `hold r = a || b`): evaluated left to right, the right
  operand is not evaluated when the left one decides the answer, `&&` binds
  tighter than `||`, parentheses group, and the answer is 0 or 1. On i386 a
  term may be a floating-point comparison or a double value (true when it is
  not zero, so NaN is false). `!` is not part of the subset.

Still refused by name, never truncated: `len(<double>)`, `string_eq(<double>,
...)`, a string operand of a floating-point expression, a double on AArch64 or
RV64IM, and a double literal with more than 15 significant digits or more than
22 decimal places.

## Evidence

* New fixtures, every `.want` produced by a lane that has no 8-byte-pair model
  and no x87 path:

  | Fixture | i386 image | Targets | Oracle |
  | --- | --- | --- | --- |
  | `fp_expr.sa` | 9886 bytes | i386 | C lane |
  | `fp_cmp.sa` | 9220 bytes | i386 | C lane |
  | `fp_list.sa` | 9270 bytes | i386 | C lane |
  | `fp_mod_zero.sa` | 8418 bytes | i386 (exit 1, no output) | C lane |
  | `logic.sa` | 8353 bytes | all three | C lane |
  | `logic_value.sa` | 8244 bytes | all three | `native_aot` |
  | `mod_zero.sa` | 8248 bytes | all three (exit 1, no output) | C lane |

  The gate compiles each one twice (determinism), pins the i386 size, checks
  the ELF header, builds and runs the oracle lane and compares it with `.want`,
  and runs the image against `.want` — directly on i386, under
  `tools/sxisaexec` on AArch64 and RV64IM. The three all-target fixtures also
  have reviewed AArch64/RV64IM goldens and a cross-ISA data comparison with the
  i386 image. `logic.sa` pins the short-circuit claim directly: a guarded index
  would exit 1 and a guarded call would print its argument if the right operand
  ran.
* `logic_value.sa` is the one fixture whose oracle is not the seed lane: the
  seed profile has no value-position chain, so the oracle comes from
  `selfhost/native_aot`, the full language and the lane this repository's own
  tools are compiled with.
* **Refusal matrix 111 -> 104 on every target, plus 6 on the two targets with
  no x87 unit.** `refuse/andor.sa` became a supported program on all three
  targets and was deleted. Six programs became legal on i386 and moved to the
  new `selfhost/native32_tests/refuse_no_x87/`, which only AArch64 and RV64IM
  run and which the i386 lane asserts to *compile*: `chr_expr_div`,
  `fp_double_arith`, `fp_double_param_arith`, `fp_double_call_arith`,
  `fp_double_assign_int`, `fp_double_list`. `fp_expr.sa`, `fp_cmp.sa` and
  `fp_list.sa` are the positive fixtures for the same forms.
* Pinned i386 sizes that moved with the emitter: `fp_show` 8424 -> 8434,
  `fp_runtime` 8425 -> 8435, `fp_stored` 8456 -> 8418, `fp_reassign`
  8464 -> 8418, `fp_call` 8610 -> 8612, `fp_call_prop` 8440 -> 8450. No other
  pin moved.
* Six AArch64/RV64IM goldens were regenerated because integer `%` gained its
  zero-divisor check on those targets: `expr`, `flow` and `fp_show` for both.
  Each regenerated golden was executed under `sxisaexec` and compared with the
  seed lane's output before it replaced the old one.
* Sweep: every `(fixture, target)` pair under `selfhost/native32_tests` — 735
  pairs — was compiled with the previous tool (`72f52ca`) and with this one and
  compared by exit status, diagnostic text and image hash. The 44 differences
  are the seven new fixtures (15 pairs), the six moved refusal files (12 pairs),
  the two refusal texts that changed on AArch64/RV64IM
  (`refuse/fp_double_operand.sa`), and the fifteen existing images that
  legitimately changed (`expr`, `flow`, `fp_show` on all three targets;
  `fp_runtime`, `fp_stored`, `fp_reassign`, `fp_call`, `fp_call_prop`,
  `fp_with_make` on i386).
* Gates run in this tree: `./sx target test-native32`,
  `test-native-arm64`, `test-native-riscv64`, `test-sxmod`, `test-fn-budget`,
  `test-doc-claims` (all exit 0). All 32 pre-existing fixtures that have a
  `.want` still produce it on i386.

## Defects found and fixed on the way

1. **AArch64 `||`:** `emit_chain_jnz` encoded `b.ne` as `54000002` instead of
   `54000001`, so a true `||` group branched into the middle of the join and
   `show b || b` printed 1. Found by running `logic_value.sa` under
   `sxisaexec`, not by inspection.
2. **RV64IM `%` by zero:** the zero-divisor branch was patched to the `jal`
   that follows it rather than to the stub, so `17 % 0` printed 17 and kept
   running. Found by running `mod_zero.sa` under `sxisaexec`.
3. **AArch64 `%` by zero:** the first version used `cbz`, which
   `tools/sxisaexec.sa` does not decode (`AArch64 illegal or unsupported
   instruction word`). It is now `cmp w1,#0` + `b.eq`, which the emulator and
   every AArch64 core decode.
4. **Lists of doubles:** `dbl_scan_scope` treated a list literal containing a
   decimal as a double *variable* and `slot_of` returned the first entry for a
   name, so a list was never marked as a list of doubles and the old refusal
   fired. The literal is now excluded from the variable rule and a mark is
   written once.
5. **A fractional index** used to compile to an image that exited 1 with no
   output; every index now goes through `emit_index_expression`.
6. **i386 integer `%`:** dropping `cdq` turned `idiv` into an unsigned divide
   (wrong sign, and a trap for a negative divisor), and an inner `push eax`
   double-pushed because `emit_op` already ends with one.

## Still open on this row

* **Computed integer arithmetic past 32 bits.** Literal arithmetic is folded in
  double precision and agrees with the C lanes (`show 2147483647 + 1` prints
  `2.14748e+09` on both), but an integer computed at run time from integers is
  32-bit: `hold n = 2147483647` then `show n + 1` prints `-2147483648` where
  the C lanes print `2.14748e+09`, and `n * n * n` for `n = 100000` prints
  `-1530494976` where they print `1e+15`. Closing this needs a tagged result,
  not a wider add.
* **Double literal precision.** A literal with more than 15 significant digits
  or more than 22 decimal places is refused; the C lanes accept it and round.
* **Doubles on AArch64 and RV64IM.** Refused by name. Soft-float plus a
  formatter on those targets is a separate slice.
* Everything else the R02 row still lists: growth past 16 elements, list
  parameters and returns, struct nesting and string fields, variable-path file
  I/O, process control and GC.

Two probe results that look like gaps are not: `@budget(locals: 2.5)`, a
top-level `@budget(locals: 2)` and a `push` into a literal-declared list are
refused by native32 and accepted by the seed lane, and `docs/BUDGET.md` (values
are positive integer literals; the annotation precedes a `make`) and the list
section of the R02 row (list growth) say that is the specified behaviour.

## Known unrelated failure

`./sx target test-sxisaexec` still fails on `http_get: sxirexec failed` with
`sxirexec: unknown IR builtin: id50`. That is the portable-IR lane, not
native32, and it fails the same way at the base commit `475917e`. The tracked
AArch64/RV64IM goldens it executes first — including the six regenerated ones —
pass.
