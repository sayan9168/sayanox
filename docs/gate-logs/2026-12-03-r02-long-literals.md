# 2026-12-03 — decimal literals of any length; an exact i386 `%g` routine (R02, native32)

## What landed

* **A decimal literal of any length is converted to the correctly rounded
  double.** `fp_literal` used to refuse a literal with more than 15 significant
  digits or more than 22 decimal places, because its conversion was one
  division (`mantissa / 10^places`) and that is no longer exact past those
  limits. Such a literal now goes to `fp_exact`, which builds the value by exact
  big-integer comparison — 24-bit limbs, the decimal exponent chosen by
  comparing against the powers of ten, one comparison per mantissa bit, ties to
  even, with the subnormal and overflow branches — so the answer is the double
  C's `strtod` returns. This covers every part of `fp_literal` (digits, places,
  significant digits, the value, and the two 32-bit halves of the IEEE word), so
  a folded expression on AArch64/RV64IM and a run-time literal on i386 agree.
* **The i386 `%g` routine was replaced.** The old 733-byte routine scaled the
  value by repeated multiplication and division and rounded through an integer
  store; it lost subnormals (`1e-308 * 0.01` printed `0.1e-309`) and rounded a
  seventh digit of 5 twice. The new routine is 1707 bytes with 38 absolute
  4-byte fixups and formats from the IEEE bits with a 64-limb working integer:
  `v = m * 2^e2` with a 53-bit mantissa, an exact shift and division by `10^4`
  for `e2 >= 0`, a multiply by `5^a` and a sticky shift (or one 64/32 division)
  for `e2 < 0`, seven digits rounded to nearest with ties to even, trailing
  zeros trimmed, fixed form for `-4 <= x < 6` and `d.dddddde±dd` otherwise.
  Non-finite values print as `inf`, `-inf`, `-nan`; zero prints as `0` or `-0`.
* **The routine's work area grew** from 90 to 216 bytes (value, digits, line,
  scratch, the `-inf`/`-nan` spellings and the limbs), and the comment blocks
  that still said the backend has "no floating-point code" and "no runtime
  double at all" were corrected.

## Why the refusal was wrong

A literal's value is a property of the literal. The C lanes hand the text to
`strtod` and print the result with `printf("%g")`; refusing the long ones made
`show 3.1415926535897931` a backend limitation instead of a number. The
15-digit limit was not a Sayanox rule — it was where the backend's own
single-division conversion stopped being exact.

## Defects found and fixed on the way

1. `big_cmp_pow10` multiplied the wrong side by `5^j` when the exponent
   difference was negative; the fixed expectations are `1 -1 -1 -1 1 -1 0 0 1 0
   1 -1 1 -1 0 0 0`.
2. The digit loop in `fp_g` ran while the remaining digit count was `<= 0`
   instead of `>= 0`, so the folded text either indexed outside its string or
   reported "double formatting exponent search did not converge".
3. `fp_g` classified non-finite values by comparison. Infinity cannot be
   classified that way in this lane (`inf - inf != 0.0` answers 0), so an
   infinite folded constant never left the scaling loop; the classification now
   reads the spelling `numstr` produces (`inf`, `-inf`, `nan`, `-nan`).
4. The folded subnormal literal was wrong on the two folding targets before
   this slice: `long_literal.sa` printed `0` where the C lane prints `1e-311`
   on AArch64 and RV64IM with the previous tool.
5. The C reference the routine was ported from had four defects of its own,
   each fixed and each covered by the 2,002,572-value run below: the right
   shift ORed every limb's low bits into the sticky bit instead of only limb
   0's; the integer path ignored the remainders older than the previous one;
   the value reached the routine through a C global instead of `fstpl`; and in
   the `a < 0`, shift `>= 32` branch the quotient belonged in the low half.

## Evidence

* `selfhost/native32_tests/long_literal.sa` (8565-byte i386) — 17 and 25
  significant digits, a tie that rounds to even (`9007199254740993.0`), one
  that rounds up (`0.99999999999999995` -> `1`), a seventh digit of 5 that must
  not be rounded twice, a 313-character subnormal, a 103-character power of ten
  and a 311-digit overflow, plus two constants computed from long literals.
  The last four lines are differences, so the rounding itself is what is
  printed: `2^53 + 1 - 2^53` is `0`, `2^53 + 3 - 2^53` is `4` (a tie that
  rounds up to even), `0.99999999999999995 - 1` is `0`, and the 17-digit pi
  minus the 16-digit one is `0`. Every line is a constant, so all three targets
  fold it; the oracle is the C lane (`sxc_seed_min` + `cc`, asserted in the
  gate; `gen2` agrees).
* `selfhost/native32_tests/long_literal_runtime.sa` (9020-byte i386) — the same
  literals multiplied by a variable, so the image's own routine formats them,
  with a subnormal divided by 10 and multiplied by `10^6`. Oracle: the C lane,
  asserted in the gate. AArch64 and RV64IM refuse it by name (no x87 unit),
  and the gate asserts that refusal.
* Both images are deterministic and header-checked; the folded one is executed
  on i386 and under `tools/sxisaexec` on AArch64 and RV64IM.
* One-time checks that are not tracked in the repository:
  * the eight IEEE bytes of all 111 literals of a generated corpus equal the C
    lane's for every literal (888 byte lines);
  * the C reference of the routine: 2,002,572 values, 0 wrong; cross-checked
    against glibc `printf("%g")` on 501,899 values, 0 differences;
  * 10 generated `show` programs (12 literals each, bare and `* 2.0`), 12
    run-time programs and 10 random expression programs agree with the C lane
    on i386; the `show` programs also agree on AArch64 and RV64IM;
  * a run-time subnormal probe (`1e-308` times `10^-2` … `10^-15`, halved,
    doubled, divided by 3, and scaled back up by `10^300` and `10^600`) matches
    the C lane on all 16 lines, down to `9.88131e-324`.
* Sweep: all 753 `(fixture, target)` pairs under `selfhost/native32_tests`
  compiled with the previous tool (`e5dbac0`) and with this one. The 21
  differences are the 11 `fp_*` i386 images and the 6 `refuse_no_x87/` i386
  images that carry the new routine (their output is byte-identical to the
  previous tool's), and the two new fixtures — refused by the old tool on i386,
  and with a different image on AArch64/RV64IM where the subnormal line was
  wrong. No other image moved.
* The i386 size pins moved with the routine: `fp_show` 8434 -> 8560,
  `fp_runtime` 8435 -> 8561, `fp_stored` / `fp_reassign` / `fp_mod_zero` 8418 ->
  8544, `fp_call` 8612 -> 8738, `fp_call_prop` 8450 -> 8576, `fp_expr` 9886 ->
  10012, `fp_cmp` 9220 -> 9346, `fp_list` 9270 -> 9396. `fp_with_make` is not
  pinned and measured 8346 -> 8472. No image exceeds the two-page code cap.
* Gates: `test-native32`, `test-native-arm64`, `test-native-riscv64`,
  `test-sxmod`, `test-fn-budget`, `test-doc-claims` (all exit 0).

## Not closed by this slice

Exponent notation (`1e30`, `1.5e3`) is still refused by every lane, so a long
literal has to be written out. Integer literals of 2^31 or more are still
refused, and an integer computed at run time from integers still wraps at 32
bits. A run-time double on AArch64 or RV64IM is still a named refusal. `numstr`
is still absent from the native32 subset. R02 is not closed.

## Known unrelated failure

`./sx target test-sxisaexec` still fails on `http_get: sxirexec failed` with
`sxirexec: unknown IR builtin: id50`, the portable-IR lane, at the base commit
`475917e` as well.
