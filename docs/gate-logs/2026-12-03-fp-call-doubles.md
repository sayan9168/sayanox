# 2026-12-03 — a double as a parameter or a return value (R02, native32, i386)

## What landed

A `num` parameter is an 8-byte double when at least one call site passes a
double-valued argument for it, and a `-> num` result is one when at least one
`give` produces one. Every other site of the same function is converted with x87
`fild`, so a function has exactly one calling shape for the whole program.

The kinds are decided by `dbl_infer`, a whole-program scan that runs after
`lift_functions`/`lift_structs` and before `io_scan` and the statement walk, so
it sees only user functions and never the file/network builtins. It is a
monotone fixed point (a kind only moves integer -> double), so it terminates; a
program with no doubles never changes a kind and emits byte-identical images.

* **Parameter push** (`emit_call_tokens`): a double parameter is pushed as a
  pair, high word first, so the low word lands at the lower address the callee
  copies from — the same order a `str` pair uses. The pair comes from
  `materialize_dbl_value` (decimal literal, double variable, another double
  result) or from `emit_expression` + `emit_int_to_dbl_pair` (`fild`/`fstp`) for
  any integer expression.
* **Prologue**: `body_parm_names` already allocated a compact local pair for a
  `str` parameter; it now does the same for kind `2`, and `emit_strparm_copies`
  copies it unchanged. `parm_words`/`parm_disp` count two pushed words for it.
* **Result** (`emit_dbl_give`, acts 27/28/29): a double-returning body publishes
  its `(low, high)` pair in the shared return slot a `-> str` body uses
  (`dbl_retpair`), and the caller copies it out immediately — into a variable
  (`hold x = f(...)` / `x = f(...)`), into the `%g` work area (`show f(...)`) or
  into the argument pair of another double parameter. That is what makes
  `f(g(x))` and recursion sound with a single slot.

AArch64 and RV64IM refuse the program by name (`dbl_check_arch`), naming the
function or the parameter, because they have neither the x87 unit nor the `%g`
routine.

## Evidence

* `selfhost/native32_tests/fp_call.sa` — deterministic **8610**-byte i386 image,
  22 output lines: literal / integer / double-variable arguments, `show` / `hold`
  / `=` of a double result, a double parameter beside a `str` and an integer
  parameter, one body giving a double at one site and an integer at another, a
  nested double call as an argument, a reassigned double target, and recursion
  through a double parameter with an integer control parameter.
* `selfhost/native32_tests/fp_call_prop.sa` — deterministic **8440**-byte i386
  image, 7 output lines: a double flowing through a parameter the program never
  marks (`outer(inner(1.5))`), an integer site of the same parameter, and a
  double parameter beside an integer one that stays an integer.
* Oracles: both `.want` files come from the **C lane** (`sxc_seed_min` + `cc`),
  which has no 8-byte-pair model, no x87 path and no kind scan. The gate builds
  and runs that lane for both fixtures on i386 and compares it with `.want`, so
  the oracle is independent of this backend.
* Gates run in this tree: `./sx target test-native32` (exit 0),
  `./sx target test-native-arm64 test-native-riscv64` (exit 0),
  `./sx target test-fn-budget test-sxmod` (exit 0). The two call fixtures are
  asserted to be *refused* on arm64 and riscv64, and the i386 images are rebuilt
  and compared for determinism.
* Refusal matrix 105 -> 111, every one asserted on all three targets:
  `fp_double_param_arith` (a double parameter in arithmetic),
  `fp_double_call_arith` (a double result as an integer operand),
  `fp_double_param_string` (a string argument for a double parameter),
  `fp_double_ret_as_str` (a `-> str` make giving a double),
  `fp_double_assign_int` (a double result assigned to an integer variable),
  `fp_double_param_as_str` (a double result passed to a `str` parameter).
* No pre-existing artifact moved: all 717 `(fixture, target)` pairs under
  `selfhost/native32_tests` — every positive fixture, every golden's source,
  every fault fixture and all 105 old refusals — were compiled with the previous
  and the new tool and compared by exit status, diagnostic text and image hash.
  The only 24 differences are the eight new fixtures on three targets.

## Defects found and fixed on the way

1. `str_call_index` accepted any non-zero result kind, so a double-returning
   call was routed through the *string* result paths: `show one()` emitted an
   `abs_pair_copy` from an unallocated return pair and printed nothing, and
   `hold a = passthru(1.5)` read a wild pointer and faulted. It now requires
   kind `1`.
2. `arg_token_text` rebuilt a fractional-literal argument as `d1.5` (it stripped
   the kind byte for `n`/`v`/`o` tokens only), which the tokenizer then read as
   the struct field `d1.5` — the old "a double in argument position is refused as
   `unknown numeric struct field 'd1.5'`" message. Kind `100` is now stripped too.
3. `materialize_dbl_value` had the frame/absolute test inverted, so `give <double
   parameter>` loaded a frame slot as an absolute address. The line is
   `slot >= fn_frame_mark - 256` inside a body, matching `push_pair_field` and
   `dbl_load_word`.

## Still open on this row

A double as a **list element** (a list element is one 32-bit word), stored
doubles on AArch64/RV64IM, FP expression lowering, list growth past 16, struct
nesting / struct params and returns, variable-path file I/O, process control and
GC. R02 is not closed.

## Known unrelated failure

`./sx target test-sxisaexec` fails on `http_get: sxirexec failed` with
`sxirexec: unknown IR builtin: id50`. That is the portable-IR lane, not native32:
`./tools/sxirexec compile-and-run selfhost/native32_tests/http_get.sa <dir>` fails
the same way with every file involved (`tools/sxirexec.sa`, the IR emitter and
the fixture) at the base commit `475917e`, untouched by this increment.
