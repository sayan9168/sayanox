# R02 increment — doubles and `%g` on native32

Date: 2026-11-30
Branch: `arena/9a8509bd-sayanox`
Base: `83f4c59` (merge of PR #119)

## The gap

Sayanox numbers are doubles. The C lanes print them with `printf("%g")`. The
strict native32 backend had **no double at all**: `refuse/fraction.sa`
(`show 1.5`) and `refuse/division.sa` (`show 7 / 2`) were both refused with
"this backend has no doubles", and `op_code`/`op_prec` had no `/` operator.

## What I found first, before writing anything

Two measurements changed the design:

1. **`%g` is the contract, not just a format.** `show 1000000` prints `1e+06` on
   the C lanes and `123456789` prints `1.23457e+08`. So this is not only about
   decimals — every numeric `show` on the C lanes goes through `%g`, including
   plain integers above `1e6` and everything at or above `2^31`.

2. **The compiler can do the formatting itself.** `tools/native32` is built by
   `./tools/sxc_native`, and `numstr` on that lane already implements `%g`
   exactly — the same routine the C lanes reach through `printf`. So a double
   that is knowable while compiling does not need *any* runtime code.

## The design this led to

Doubles enter a program only as a fractional literal or a `/`. Both are closed
under constant folding. So the compiler evaluates the expression with its own
double arithmetic, formats the result with `numstr`, and emits the finished text
as a **string literal** — a shape the backend already has for `show "..."`.

```
show 7 / 2      ->  the compiler computes 3.5, numstr gives "3.5",
                    the image contains the 4 bytes "3.5\n"
```

This is why there is no x87 runtime path and no 300-line machine-code `%g` in
the image. That alternative was started and abandoned (see *Dead ends*).

What it buys: the oracle is the C lane itself, the emitted image is 4 bytes per
`show` regardless of ISA, and no data layout changed — so **no pre-existing
fixture, golden or pinned image moved**.

## Implementation

`tools/native32.sa`:

- `fp_is_foldable` — the `show` target is text over `0-9 . + - * / % ( )` and
  contains a digit. Strict; a name, field, call, index or string never qualifies.
- `fp_needs_g` — would `%g` differ from the integer path? True for a decimal
  point, a `/`, or a value whose `%g` text contains `.` or `e`.
- `fp_eval_text` + `fp_parse_{sum,product,unary,primary}` — recursive-descent
  evaluator over the text in the compiler's own double arithmetic.
- The `show` dispatch gained one branch that emits `fp_fold_text` output as a
  literal. It runs only when `fp_needs_g` is true, **so a plain in-range integer
  keeps the integer path and every existing image stays byte-identical**
  (`expr` 8240 and `flow` 8272 are unchanged for exactly this reason — the first
  attempt folded them too and both sizes moved, which is how this was caught).
- A `d` token for fractional literals, and `/` as op 11 (precedence of `*`).
- An identical double in a variable or as an operand is refused by name:
  *"a double can only be `show`n or folded into an integer here; storing one in
  a variable needs the 8-byte memory model, which is not implemented yet"*.

## Fixtures and counts

| Fixture | Lanes | Lines |
| --- | --- | --- |
| `fp_show` (new) | 6 | 20 |
| `fp_show.want` | — | produced by **the C lane**, then compared |

`fp_show` covers: exact decimals (2.25), inexact (1/3, 2/3), the two `%g`
notation switches (`1e+06`, `1e-05`), negatives from a literal and from
subtraction, integer results of double arithmetic (`5`, `1`), and `2.14748e+09`
for `2147483648`.

**Refusal matrix 105 → 105**: `division` and `fraction` retired (2), and three
`fp_double_*` refusals added (3) to pin the limit below.

## Negative controls

| ID | Mutation | Result |
| --- | --- | --- |
| NC-1 | fold returns `v * 0.0 + 1` | **caught** — compile fails at `2^31` line |
| NC-2 | corrupt `fp_show.want` (`0.333333` → `0.33333`) | **caught** — independent oracle mismatch |
| NC-5 | fold returns `v - 0.5` (one-off error) | **caught** — `1.5`→`1`, `2.25`→`1.75`, `3.5`→`3`; size pin and oracle both fire |
| NC-6 | fold returns `0 - v` (sign flip) | **caught** — independent oracle mismatch |

NC-5 and NC-6 both mutate the *value* while keeping the code shape, which is the
failure mode a size pin alone would miss; NC-6 is caught by the `.want` oracle.

## Gates (exit 0)

`test-native32`, `test-native-arm64`, `test-native-riscv64`, `test-sxisaexec`
(33 six-way rows), `true-selfhost`, `test-native-sxdefs`, `doctor`,
`verify-entry`, `sha256sum -c` × 3 (0 FAILED).

## Dead ends, recorded so they are not repeated

- **x87 runtime path + hand-written `%g`** — I built the x87 encoding layer
  (`fldl`/`fstpl`/`faddp`/`fdivp`, verified against GNU `as` and against a
  hand-assembled image that correctly produced `3.5`), then started a ~300-line
  machine-code `%g`. It needs a bit-exact reimplementation of printf's
  half-to-even rounding plus fixed/scientific switching *per ISA* (x87 on i386,
  `d*` on AArch64, F/D on RV64IM), and nothing in the repo could check it except
  the C lane. The fold makes all of it unnecessary for values knowable at
  compile time, which is every double the current dialect can express.
- **`fp_hi`/`fp_lo` + a compile-time IEEE-754 builder** — written, verified
  bit-exact against C (`1.5` → 1073217536/0, `0.1` → 1069128089/2576980378),
  then deleted as unused once the fold existed. Removing those two globals also
  mattered: `tools/native32.sa` sits at the compiler's own 64-global ceiling.

## Honest limits

- **This is not "FP complete".** It covers doubles that are constant-foldable.
- A double **in a variable**, as an **operand**, in a **list**, as a **function
  parameter or return**, or a **runtime value** (`hold x = 1.5` then `show x
  * 2.0` where the input is not known) is **refused**, with the three
  `fp_double_*` fixtures pinning the message. Making those work is the 8-byte
  memory model: 8-byte slots, list strides and struct fields. That is the
  migration the user chose as the target, and it is **not** in this increment.
- **Integer arithmetic is still 32-bit.** `show 3000000000 + 1` is a
  compile-time error ("integer literal of 2^31 or more") where the C lanes would
  print `3e+09`. The `%g` fold fixed the *printing* of large values
  (`show 2147483648` now works) but not arithmetic beyond 32 bits.
- No `nan`/`inf` handling; `%g` on those is untested here.
- **R02 stays open**; **R04 (precise GC) stays open.**
