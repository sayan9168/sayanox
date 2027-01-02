# Multi-ISA Sayanox compiler: current boundary

`tools/native32.sa` is a pure-Sayanox source compiler that emits Linux ELF for:

- i386 / ELF32 (`EM_386`),
- AArch64 / ELF64 (`EM_AARCH64`), and
- RV64IM / ELF64 (`EM_RISCV`).

The backend emits instructions and ELF containers directly: no assembler, linker,
or C compiler is used to create a target image. The AArch64/RV64 images are
executed by the pure-Sayanox user-mode emulator `tools/sxisaexec.sa` on the
x86-64 test host. RV64GC as a whole is **not** implemented or claimed.

```sh
./sx tool native32
./sx tool sxisaexec
./tools/native32 selfhost/native32_tests/strings.sa /tmp/strings.rv64 riscv64
./tools/sxisaexec --arch riscv64 --out /tmp/strings.out /tmp/strings.rv64
```

## Implemented compiler subset

- 32-bit integer expressions: `+ - * %`, comparisons, parentheses, unary minus,
  decimal integer constants, global names, and `len(STRING_NAME)` to obtain a
  string variable's current byte length (including after runtime reassignment).
  `len("literal")` also works in integer expressions, conditions and indices: it
  folds the decoded byte length without allocating a target string or using the
  concat heap. Empty literals, raw UTF-8 bytes, and `\n`, `\t`, `\"` and
  `\\` escapes are supported. Interpolation, numeric/hex/Unicode escapes, NUL
  and arbitrary expressions inside `len()` are refused in this subset, except
  for the bounded `len(concat(...))` form described below. Variable
  lengths are still loaded at runtime, not folded from their initial value.
  **Fixed 2026-10-31 (R13):** the pure-min native decoder used to require
  full-language mode before mapping `\r` to CR, so `"a\rb"` kept its length
  while emitting the bytes `arb` and diverged from seed-min, gen2 and the
  published C-output contract. `tools/sxdata_lib.sa` now decodes `\r` in every
  mode, the pinned native anchor was rebuilt from source to the new fixed point
  (three-stage equality plus the DDC controls), and
  `selfhost/stdlib_text_test.sa` carries the `"a\rb"` / `"\r\t\r"` literals as
  the regression test on seed-min, gen2 and native AOT.
- Logical `&&` and `||`, in a condition and as a value (`show a && b`,
  `hold r = a || b`), on all three targets. Evaluation runs left to right and
  stops as soon as the left operand decides the answer, `&&` binds tighter than
  `||`, parentheses group, and the answer is 0 or 1. A term may be an integer
  expression or comparison, or a scalar floating-point value/comparison in the
  supported standalone condition contexts below; FP terms embedded in a
  compound `&&`/`||` chain are supported on all three targets (pinned by
  `fp_logic.sa`, 2026-12-28): a term may be a double value, a comparison
  over double arithmetic, a double list element, a double struct field, a
  double parameter or a call result. `!` is
  not part of this subset. Fixtures `logic.sa` and `logic_value.sa` pin the
  integer-chain behavior; AArch64/RV64IM images run under `sxisaexec`.
- Floating-point values have two explicitly bounded target scopes. Literal-only
  expressions fold at compile time on all three targets, and a decimal literal
  of any length is converted to the correctly rounded double the C lanes'
  `strtod` returns — past 15 significant digits or 22 decimal places by exact
  big-integer comparison, ties to even. On i386, x87 evaluates `+ - * / %`, the
  six comparisons, parentheses and a prefix minus over any mix of double
  literals, stored doubles, double parameters/results, double list elements and
  32-bit integers; the resulting 8-byte `(low, high)` pair can be shown, held,
  assigned, passed, returned, compared or used as an index. Fixtures
  `fp_expr.sa`, `fp_cmp.sa` and `long_literal.sa` pin that broader i386 scope.
- **Selected run-time doubles on all three targets (PR #151; current gate
  table):** i386 uses x87, AArch64 hardware FP and RV64IM an integer-only
  software-FP helper. The pinned scalar slice covers arithmetic, comparisons
  and truth tests; stored/reassigned values; selected double parameter/result
  call shapes; `chr`, run-time `exit`, `numstr`, and a double as the second
  `concat` operand. The 14-fixture positive table is
  `chr_expr_div`, `concat_num_double`, `fp_call`, `fp_call_prop`,
  `fp_double_arith`, `fp_double_assign_int`, `fp_double_call_arith`,
  `fp_double_chr`, `fp_double_cond`, `fp_double_condvar`,
  `fp_double_intvar`, `fp_double_param_arith`, `fp_runtime_smoke`, and
  `numstr_double`; `fp_stored.sa` and `fp_reassign.sa` are separate oracle
  cases. `fp_mod_zero.sa` and `exit_double_runtime.sa` also pin their runtime
  outcomes. Compiler-emitted ELF64 images execute under `sxisaexec` against
  C-lane oracles. This is not general double parity: AArch64/RV64IM still
  refuse double-element lists (including growth and aliases) and other
  uncovered combinations. Those targets support the tested double-call
  shapes, the composite `fp_expr.sa`/`fp_cmp.sa` programs and double-valued
  indices; i386 retains the broader call/list surface. `len(<double>)`,
  `string_eq(<double>, ...)` and cross-kind uses remain named refusals;
  double struct fields land 2026-12-22 (below).
- `%` follows the C lanes' `sx_mod`: truncating division, the remainder takes
  the sign of the dividend, and a double `%` truncates both operands to 64-bit
  integers first. A divisor of zero, integer or double, exits 1 with no output
  on every target; the C lanes print `division by zero` on stderr and exit 1.
  Fixtures `mod_zero.sa` and `fp_mod_zero.sa` run on all three targets.
- A list whose elements are doubles (i386) gives every element an 8-byte pair
  and doubles the index before the checked-index code runs: literal elements,
  computed elements, `push` into a growable list, an indexed store, an alias of
  a growable list and a double index (truncated toward zero, then
  bounds-checked) all work, and a growable one grows past its first block like
  any other. AArch64 and RV64IM refuse it by name. Fixtures `fp_list.sa` and
  `fp_list_grow.sa`.
- `hold` declarations and same-type assignment for numeric and static-string
  variables. Numeric globals occupy one 32-bit slot.
- Static string values backed by bytes in the image data segment. A string
  global stores a 32-bit pointer and the raw 32-bit string byte length. Literal
  reassignment updates both at runtime; `show` writes that span plus its
  newline. `len(STRING_NAME)` returns the raw byte length without the
  display newline. This permits different string lengths on distinct
  control-flow paths without a compile-time length assumption.
- `STRING_NAME[INDEX_EXPR]` reads one raw byte as an integer. Indices are
  zero-based; negative indices count back from the end, matching the language
  runtime. An out-of-range index exits with status 1. The index expression can
  use the numeric operators supported by this subset.
- `read_file(PATH)` and `write_file(PATH, TEXT)` reach the target's own Linux
  syscall ABI (`openat`, chunked `read` or `write`, `close`, `exit`), so a generated
  image needs no runtime. `PATH` is any string value the text operand accepts --
  a literal, a string variable, a `concat(...)`, a `chr(...)` or a `-> str` call
  -- and a number is refused. A literal is pooled with the NUL the syscall stops
  at; any other value is copied at run time into a 1024-byte scratch in the
  image and NUL-terminated there, and a path of 1024 bytes or more is treated as
  one the kernel cannot open (empty string / 0). `write_file`'s text must be a
  string, not a number. `read_file` reads the descriptor to EOF in 4096-byte
  chunks and returns the span up to the first NUL, so a file whose bytes contain a
  NUL reads back truncated and a file of any length below the heap's 60 KiB reads
  back whole (until 2026-12-08 it performed one bounded 4096-byte read, so a
  longer file lost its tail). The chunks land in the concat bump heap, so the
  result is an ordinary heap span that survives the call -- and so do the bytes of
  a second read -- and a file larger than the heap exits 1 with no output exactly
  like an oversized `concat`. A path that cannot be opened gives the empty string,
  and `write_file` answers 0 for a failure rather than faulting. Each image
  carries at most one routine per builtin and one lazily reserved 4129-byte data
  block holding the arguments, the descriptor, the counts and the payload header
  the read fills in (plus
  the 1024-byte path scratch, taken only by a program that names a non-literal
  path), so a program that never names a builtin emits neither. See
  [the gate log](gate-logs/2026-11-23-arm64-isa-coverage.md).
- `http_get(URL)` reaches the target's own socket ABI (`socket`, `connect`,
  `send`, `recv`, `close`; i386 via `socketcall 102`, AArch64/RV64IM via direct
  syscalls) so a generated image needs no runtime. `URL` must be a
  **string-literal** `http://a.b.c.d:port/path` where `a.b.c.d` is a dotted IPv4
  literal, `port` is decimal and `path` starts with `/`; the literal is pooled
  as `GET path HTTP/1.0\r\nHost: a.b.c.d\r\n\r\n` plus a 16-byte `sockaddr_in`
  at compile time, so a variable URL is refused. At run time the image does
  `socket(AF_INET,SOCK_STREAM,0)`, `connect`, `send`, one `recv` into an
  8192-byte buffer shared with the file builtins (a program that never names
  `http_get`/`read_file`/`write_file` emits neither the buffer nor the routine),
  `close`, then scans the buffer for `\r\n\r\n` and returns the body after it —
  headers are stripped, a missing terminator or any syscall failure returns the
  empty string, matching the file-API failure contract.
- `arg_count()`, `arg(i)` and `getenv(NAME)` (2026-12-08) read the process
  surface on all three targets. `arg_count()` answers the entry `argc` in the
  accumulator. `arg(i)` answers `argv[i]` as an ordinary string value: the
  index is range-checked against `argc` first, a negative index or one past
  the end publishes the shared empty cell (`len` 0, equal to `""` in
  `string_eq`, exactly what the C lanes answer for an absent argument), and an
  in-range pointer is measured and copied into the concat heap like any other
  runtime string, so the result survives the next call. The entry stack
  pointer is captured into a hidden data word before anything is pushed and
  every target reads the array back from that word -- never from the live
  stack pointer -- so an `arg(...)` nested inside a larger expression
  (`string_eq(arg(0), arg(0))` is the smallest case) still finds `argc` and
  the pointers when value-stack pushes sit below the entry point. The measure
  loop counts from zero, so a non-zero index publishes the length and not
  index + length. `getenv(NAME)` takes any string value for the name, walks
  the environment pointer array from the same captured word, compares bytes
  up to `=` and publishes the value after it, or the empty cell when the name
  is absent. An image that names none of the three allocates no capture word,
  no empty cell and no heap, so every other image stays byte-identical. On the
  ELF64 lanes `tools/sxisaexec.sa` builds the kernel-style
  `[argc][argv...][NULL][envp...][NULL]` stack for the guest before entry;
  i386 reads the real kernel stack. Fixtures `process_arg.sa` and
  `process_nest.sa` (the composition that used to fault RV64IM) answer the
  same bytes on the x86-64 lane, i386, AArch64 and RV64IM. `run_command` and
  `spawn` landed on all three targets the same day.
- `exit(n)` terminates the image with `n` as its status: any integer expression,
  including a call's result. The bytes already written are out (an image writes
  straight to fd 1, so there is nothing buffered to flush) and no statement after
  it runs. i386 keeps the status in `ebx`; the two 64-bit targets pass it in
  their first argument register. Fixtures `exit_code.sa` (status 3) and
  `exit_code_var.sa` (status 5), whose oracle is `native_aot` because the seed
  profile has no `exit`.
- `exit(<double>)` (2026-12-05) is accepted and truncated toward zero, which is
  what the C lanes do (`sx_exit` is `exit((int)(long)v)`): `exit(1.5)` is status
  1, `exit(0 - 2.9)` is 254 and `exit(3000000000 + 0.5)` is 0, the low byte of
  the 32-bit word the kernel is given. A literal-only status is folded by the
  compiler on every target, so the three targets agree without an x87 unit; a
  status computed at run time from a variable or supported scalar expression is
  evaluated on the target FP path and truncated toward zero: x87 `fistp qword`
  on i386, hardware conversion on AArch64 and the integer-only helper on
  RV64IM. A status that needs an unsupported call/list form is still refused on
  the non-i386 targets. A constant comparison or chain answers 0 or 1 and folds
  like any other constant. Before this, a fractional literal was read as the
  high word of its IEEE pattern and the status was whatever that word's low
  byte happened to be. Fixtures `exit_double.sa` (1), `exit_double_neg.sa`
  (254), `exit_double_big.sa` (0) and `exit_double_cmp.sa` (1) run on all three
  targets; `exit_double_runtime.sa` (status 4) was an i386/`refuse_no_x87` case
  on 2026-12-05 and is now a cross-target run-time oracle.
- `concat(STRING_ARG, STRING_ARG)` in a string declaration, an assignment or a
  `show`, where each argument is a previously declared string variable, a
  quoted string literal, a whole `chr(X)` value or another `concat(...)` call. Variables contribute their current runtime byte spans;
  literals are decoded into the image's static data segment. Each execution
  copies both spans into a bounded 60 KiB bump heap, writes a newline and NUL
  terminator after the bytes, then updates the destination's pointer and raw
  length. `len()` excludes the display newline. The heap is private to each
  generated image and is not reclaimed; exhaustion exits the generated program
  with status 1. This remains narrower than general dynamic string support:
  `concat` is also accepted directly inside `len(concat(...))` in numeric
  expressions, using the same heap and operand limits. A user call may be an
  operand in every position a `concat` is accepted -- `show`, `hold`, `=`,
  `give`, a `str` argument, `len(...)` and either `string_eq` argument -- and a
  `-> num` call inside `chr(...)` is accepted the same way: `emit_str_call`
  copies the callee's shared result pair into a fresh absolute scratch before
  anything else can run, so a call on either side, or on both, cannot overwrite
  the other operand or an enclosing concat's result. A string struct field
  selector (`p.text`) is an operand like a variable. `string_eq` arguments are
  no longer limited to a variable, a literal or a `chr(...)` value: a whole
  `concat(...)` or a whole `-> str` call is accepted there too (see *String
  equality over string expressions* below), and since 2026-12-04 a whole
  `numstr(...)` call as well (see *`numstr`* below), and since 2026-12-05 a
  number as the *second* operand (`concat("x", n)` prints `x5`, as the C lanes'
  `sx_cat` macro does; see *A number as the second `concat` operand* below).
  The positions that remain refused are the ones the C lanes reject as well
  (a string index assignment, and a number as the *first* operand);
  embedded-NUL literals remain refused because the existing backends disagree
  on their output semantics. Fixtures `concat_call.sa` (8613-byte i386) and
  `concat_call_chr.sa` (8464-byte i386) cover the call operands on all three
  targets with a C-lane oracle.
- **String `+`** (2026-12-05): `a + b` joins two strings, as it does in the C
  lanes, in every position a `concat` is accepted -- `show`, `hold`, `=`, a
  `-> str` `give`, a `str` argument, a `str` parameter of `read_file` /
  `write_file`, either `string_eq` argument, `len(...)`, a `concat` operand and
  a string struct field in its initializer and in an assignment. Each operand is
  a string literal, a string variable, a string struct field, a whole
  `chr(...)`, `concat(...)` or `numstr(...)` call, a call of a declared
  `-> str` make, or a parenthesised string expression (`a + (b + "!")`,
  `(a) + b`, and a parenthesised chain as the whole value, `(a + b)`); a chain
  is left-associative, so `a + b + a` is `concat(concat(a, b), a)`. The chain is
  rewritten into those `concat` calls before the position is lowered, so no
  runtime path is new and the concat heap limits apply. A string and a number
  stay a refusal on every target (`s + 5`, `5 + s`, `s + n`, `s + "x" + n`,
  `s + (1 + 2)`, `s + 1.5`), and so does an indexed string (`s + s[0]`, a byte
  value), any other operator between two strings (`s - t`), and a chain used as
  a number -- an index (`xs[s + t]`), an indexed result (`(s + t)[0]`, as
  `concat(a, b)[i]` has always been a refusal) or an operand of `==`
  (`s + t == "abcd"`). Fixtures `str_plus.sa`, `str_plus_operands.sa`,
  `str_plus_ctx.sa`, `str_plus_field.sa`, `str_plus_hold.sa` and
  `str_plus_len.sa` (gen2 C-lane oracles) and `str_plus_paren.sa` (a
  `native_aot` oracle, because gen2's parser refuses a string in parentheses)
  run on all three targets with cross-ISA data equality; see *String `+`* below.
- **General string expressions** (2026-11-02): `show concat(A, B)` prints a
  concatenation without naming a variable, and a `concat` operand may itself be
  a `concat(...)` call, so `concat(concat(a, "-"), b)`,
  `concat("pre-", concat(a, "!"))` and
  `concat(concat("1", "2"), concat("3", "4"))` all lower. A nested call is
  emitted first into a hidden `(pointer, length)` slot in the data segment; that
  slot then stands in for the operand, so the emitter keeps one copy routine
  whatever the mixture of variables, literals, `chr(...)` values and nested
  calls. Nesting is limited to seven levels (one hidden pair slot per level);
  deeper nesting, a numeric operand, a numeric variable operand and a
  one-argument call are all refused with a line-numbered diagnostic. The
  `concat_expr` fixture exercises all of these forms on the six execution paths
  with reviewed AArch64/RV64IM goldens. `concat_len` additionally exercises
  nested concat lengths, escaped literals and function-local strings on all six
  execution paths. Local slots use a negative frame displacement; string and
  `chr` lowering recognizes those slots rather than treating them as absolute
  data offsets.
- **String-value copy** (2026-10-31): `hold b = a` and `b = a`, where `a` is an
  already-declared string variable, copy the 8-byte `(pointer, length)` pair
  through the accumulator. It is a value copy, not an alias: reassigning `a`
  afterwards leaves `b` at its old bytes, an empty string copies as length 0,
  and the copy allocates nothing, so it cannot consume the 60 KiB concat heap.
  Both variables must already be string variables - a numeric source into a
  string destination, or the reverse, is refused with "a variable cannot change
  between numeric and string values", and an undeclared source is refused as an
  unknown name. Arbitrary string expressions are still not sources: only a
  literal, `concat(...)`, or another string variable.
- **String equality over string expressions** (2026-11-17): a `string_eq`
  argument is no longer just one token. The emitter finds the matching `)` of an
  argument that opens a multi-token string expression and accepts
  `concat(<operand>, <operand>)` and a `-> str` call in either position, in
  addition to the existing `chr(<expr>)` form, so
  `string_eq(concat(a, c), "alphabeta")`,
  `string_eq("alphabeta", concat(a, c))`,
  `string_eq(concat(a, c), concat("alpha", "beta"))`,
  `string_eq(concat(concat(a, "-"), c), "alpha-beta")`,
  `string_eq(concat(chr(65), "lpha"), "Alpha")` and
  `string_eq(wrap(a), "[alpha")` all compile and answer 0 or 1. A `concat`
  argument materializes its pair in the data segment (the same
  `(pointer, length)` push the `chr` path uses), so nested `concat`, `chr`
  operands and empty operands keep one argument shape, and a `-> str` call
  reuses its result pair. An argument that is a plain literal is pooled by the
  ordinal counted from the expression text, so a literal *after* an argument
  that carries literals of its own (`string_eq(concat(a, "x"), "abx")`) still
  indexes the right literal. The new `streq_expr` fixture covers these forms on
  the six execution paths (i386 8664 bytes, reviewed AArch64/RV64IM goldens,
  output compared against the x86-64 native AOT lane). The refusal matrix
  stays 64: `refuse/concat_streq_arg.sa` (a `concat` inside `string_eq`) became
  a legal program and was deleted, its form moved into `streq_expr`, and
  `refuse/streq_in_body.sa` was added.

  The same increment fixed a **silent miscompile**: a `string_eq` inside a
  `make` body emitted its argument pushes and left the call site unpatched — the
  shared comparison routine is placed after the main program, but the bodies are
  emitted after it and the call sites are patched when the routine is placed —
  so a body comparison printed the two operand lengths instead of 0 or 1. No
  fixture used that form, which is why the suite stayed green. Step 14 replaced
  that refusal with a correct link (see *String equality inside `make` bodies*
  below).

- **String equality inside `make` bodies** (2026-11-17, step 14): the body
  miscompile from step 13 is fixed by link order instead of a refusal. The
  shared comparison routine is placed exactly where it was (behind a jump after
  the main program), but its call sites are now patched *after* the `make`
  bodies are walked, and a program whose only comparisons are in bodies places
  the routine after the bodies, behind a jump over the exit sequence. So
  `show string_eq(x, "ab")` inside a body answers 0 or 1, as do body
  comparisons with `concat(...)`/`-> str` arguments, comparisons of a body
  local built by `concat`, comparisons in `when` and `while` conditions inside
  a body, and recursive bodies that compare at their base case. No pinned image
  moved: every pre-existing fixture keeps its exact i386 size and its reviewed
  AArch64/RV64IM golden, because the routine stays at the same offset when the
  main program compares and the extra patching only rewrites existing
  displacements. The new `streq_body` fixture is the only one whose routine is
  reachable only from a body (i386 8361 bytes, reviewed AArch64/RV64IM goldens,
  arch-neutral data image, output compared with the x86-64 native AOT lane) and
  the refusal matrix is 63 (`refuse/streq_in_body.sa` became a legal program and
  was deleted, its forms moved into `streq_body`).

- **Numeric list literals** (2026-11-17, step 15; historical, runtime
  indexing and body lists below supersede the original restrictions): the first aggregate slice.
  `hold xs = [7, 8, 9]` writes the elements into the data segment at compile
  time (this initial subset had no element assignment), `xs[<integer literal>]` lowers to one variable load at
  `base + 4*index`, and `len(xs)` pushes the element count as an immediate.
  Indices are compile-time checked against that count, so `xs[2]` on a
  two-element list is a refusal rather than a fault, and a runtime index is
  refused because a list here is a fixed set of words. Two elements or a
  hundred work; the same list can be read in arithmetic, in `when`/`while`
  conditions and next to `len`. The new `list_num` fixture covers reads, `len`
  in arithmetic, a conditional, a one-element list, a second list and values
  used as loop counters, and agrees on the six execution paths (i386 8272
  bytes, reviewed AArch64/RV64IM goldens, arch-neutral data image, output equal
  to the x86-64 native AOT lane). `refuse/list.sa` became a legal program and
  was replaced by `refuse/list_dynamic_index.sa` and
  `refuse/list_index_past_end.sa`, so the refusal matrix stays 64. Structs, FP
  expressions and file APIs are still open.

- **Numeric list literals inside `make` bodies** (2026-11-17, step 16): the
  step-15 slice is no longer top-level only. A body list reserves its words in
  the frame, growing *downward* from the slot the name path hands out (a frame
  local lives below the frame base), and each element is stored at run time with
  the ordinary `push immediate` + `store variable` pair, so no new encoder is
  involved; a read is one variable load at `slot - 4*index` and `len(xs)` stays
  the compile-time count. Two lists in one body share the frame, a recursive
  body can compare against its own list, and a top-level list in the same
  program keeps the data-segment layout. The new `list_body` fixture covers
  those forms and agrees on the six execution paths (i386 8244 bytes, reviewed
  AArch64/RV64IM goldens, arch-neutral data image, output equal to the x86-64
  native AOT lane); every pre-existing fixture keeps its exact size and golden,
  and the refusal matrix stays 64.

- **Signed list elements** (2026-11-17, step 17): an element may be negative.
  `-` and digits are parsed explicitly (never through the numeric token reader,
  which treats a sign ambiguously) and the value is stored as the 32-bit two's
  complement word, so `hold xs = [-5, 0, 7]` reads back `-5`, `0`, `7`, and
  `xs[0] + xs[2]` is `2` — the same answers as the C backend. Inside a body the
  element goes through the ordinary push-immediate/store-variable pair, so a
  frame list carries signs too. The new `list_neg` fixture covers mixed signs,
  a large negative, arithmetic in both orders, `len`, a conditional on a
  negative element and two body lists, and agrees on the six execution paths
  (i386 8276 bytes, reviewed AArch64/RV64IM goldens, arch-neutral data image,
  output equal to the x86-64 native AOT lane). Every pre-existing fixture keeps
  its exact size and golden and the refusal matrix stays 64.

- **Literal-or-expression list elements** (2026-11-17, step 18): an element no
  longer has to be an integer literal. Anything that is not a literal is
  compiled as an integer expression where the list is declared and stored
  through the slot path a literal uses, so `hold xs = [n, n + 1, n * 2]` works
  inside a body and `hold top = [k, k * k, k - 10]` works at top level, with the
  same literal fast path (data word or immediate) still used for constants and
  the data image still zero-initialized, which keeps the data segment
  arch-neutral. The new `list_expr` fixture covers two body lists built from
  parameters, a negative computed element and a top-level list built from a
  variable, and agrees on the six execution paths (i386 8252 bytes, reviewed
  AArch64/RV64IM goldens, arch-neutral data image, output equal to the x86-64
  native AOT lane). Every pre-existing fixture keeps its exact size and golden
  and the refusal matrix stays 64.

- **String equality** (2026-11-01): `string_eq(A, B)` where each argument is a
  declared string variable, a quoted literal or a whole `chr(X)` value. It is a numeric expression that
  yields `1` or `0`, so it can drive `when` and `while` conditions, feed `show`,
  and compose with the numeric operators (`string_eq(a, b) == 1`,
  `string_eq(a, b) == string_eq(c, d)`). The emitter pushes the two
  `(pointer, length)` pairs and calls one comparison routine emitted once per
  image: it rejects different lengths first, then compares bytes. Literal
  arguments are appended to the data segment and addressed through the per-arch
  load base, so the data image stays arch-neutral; nothing is allocated, so
  equality cannot consume the concat heap.
- **`chr(X)`** (2026-11-01): a one-byte string from a numeric code, accepted
  exactly where a whole string value is expected — `hold s = chr(X)`,
  `s = chr(X)` and `show chr(X)` — with `X` an integer literal, a declared
  numeric variable, or (since 2026-11-02) any integer expression this subset
  accepts: `chr(n + 1)`, `chr(len(s) + 62)`, `chr((n + 60) + 1)`. A literal or a
  bare name keeps the direct lowering; an expression is compiled first and its
  value parked in a shared 4-byte scratch word, then read back through the same
  numeric-slot path, so the per-occurrence byte cell keeps its
  `[byte][newline][0][0]` layout. Since 2026-11-02 the expression form works in
  **every** position `chr` is accepted in — as a `concat` operand
  (`concat(chr(n + 1), "x")`), as a `string_eq` argument
  (`string_eq(chr(n + 61), "A")`, `string_eq("A", chr(n + 61))`,
  `string_eq(chr(n + 61), chr(n + 62))`) and inside `len(chr(n + 61))`. That is
  possible because the integer expression emitter is one function: the calls
  whose arguments are scanned as tokens find the matching parenthesis, render
  the inner tokens back into text and compile them, which is the same path the
  statement-level form uses. The low byte is kept (`chr(300)` is byte 44, `chr(-1)`
  through a variable is byte 255), which is what the C backend's
  `(char)(long)v` does, and `chr(0)` is empty text with length 0, as the
  published runtimes define it. Each source occurrence owns a 4-byte cell in the
  data segment: the byte is written with a one-byte store, the following byte
  stays a newline (the invariant `show` relies on for every string in this
  backend), and the stored pointer is `cell + 1 - length`, so an empty `chr`
  points at that newline and prints exactly one line break. Sites never share a
  cell, so two live `chr` results are independent; nothing is allocated, so
  `chr` cannot consume the concat heap, and the cells are zero-filled in the
  image, which keeps the data segment arch-neutral.
- **Nested `chr`** (2026-11-02): `chr(X)` is now a first-class value inside the
  three calls that take string arguments, so `concat(chr(65), "x")`,
  `concat("x", chr(65))`, `concat(chr(65), chr(66))`, `string_eq(chr(65), "A")`,
  `string_eq("A", chr(65))`, `string_eq(chr(65), chr(66))` and `len(chr(65))`
  all compile. No new push form was added: the backend materialises each
  argument into a hidden `(pointer, length)` slot in the data segment with the
  same cell/`udiv`/`cell + 1 - length` sequence the whole-value form uses, then
  feeds that slot to the existing `concat`/`string_eq` push paths, so the
  argument is a plain pair by the time those paths run. Every address is an
  absolute immediate (the data base is fixed per target), so no fixup is
  involved and nothing is allocated. `emit_chr_value` takes five parameters
  because the published language allows at most six per `make` — the per-site
  values travel in a `chr_spec(kind, value, src)` list, and `test-native-sxdefs`
  (which compiles this emitter with `native_aot`) is what enforces the limit. The argument inside `chr(...)` is still
  one integer literal or one declared numeric variable: `chr(n + 1)`,
  `chr("A")`, `chr(nope)` and a numeric variable are refused in the nested
  positions exactly as they are in the whole-value positions, and a `chr`
  argument is not accepted anywhere else (it is not a general string
  expression).
- `when`, `otherwise`, `while`, comments, and blank lines.
- **Numeric user functions (2026-11-02):** `make NAME(a: num, b: num) -> num { … }`
  with up to 6 `num` parameters and one `num` result, called as a whole value
  (`hold x = f(1, 2)`, `x = f(…)`, `show f(…)`, a `when`/`while` condition, an
  argument of another call) and **as an operand of any integer expression**
  (`f(1) + 1`, `2 * f(3) - 1`, `f(1) * g(2)`, `add(inc(1) + 1, inc(2))`,
  `when f(1) + 1 == 3`). A body is lifted
  out of the program text, emitted after the main program behind a jump and
  reached with a real `call`, so `call`/`ret` are the only new control-transfer
  instructions per ISA (i386 `E8`/`C3`, AArch64 `BL`/`RET`, RV64IM
  `JAL`/`JALR x0,0(x1)`). `give` returns; it may also sit inside a `when` branch
  for an early return, and every body must end with a top-level `give`. Refused,
  each with its own diagnostic: a call to an undeclared name, wrong arity, a
  string argument, an untyped or non-`num` parameter, a non-`num` return type, a
  duplicate name, a body without a `give`, a body that does not end with one,
  more than 8 functions, more than 6 parameters, more than 60 words of locals in
  one frame, and `give` outside a body. A call result can feed a call, an
  operator or a condition, but not a `concat` argument.
  **Since 2026-11-02 a body may also call another function**, and **since
  2026-11-07 every invocation owns its own frame**, so direct and mutual
  recursion are legal:
  * The caller evaluates the arguments left to right and pushes them on the
    value stack; they stay there across the call and the caller pops them after
    the return, so the result register is never clobbered. A callee reads
    argument *k* relative to its own frame base, never through a global slot.
  * The prologue saves the caller's frame base in the frame, records the new
    base in one data word, zero-fills the body's local words (so a local read
    before its first assignment sees zero on every invocation, as on the C
    backends) and bumps a shared depth word. The epilogue restores the stack
    pointer, the caller's frame base and the return address, then decrements
    depth.
  * Frame slots are addressed as `frame_base + disp` through that one data
    word, never through a dedicated register: the i386 `concat` copy sequence
    already uses every general register.
  * **Recursion is bounded, not unbounded:** a call that would open the 65th
    live frame jumps to a shared overflow stub that exits 1 without writing any
    output, the same contract as the other native32 runtime bounds. The cap is
    a depth counter, not a timer, and a refused program produces no partial
    output.
  * i386 uses `push`/`pop` on the same stack as `ret`; AArch64 and RV64IM save
    the link register and the caller's frame base in 16-byte slots below it,
    because `bl`/`jal` overwrite the link register. The RV64 prologue stores
    `ra` at displacement 0 of its slot and the epilogue reloads it: an earlier
    `sd ra,8(sp)` left the reloaded slot empty, which stayed invisible until one
    body called another (the nested `jal` clobbered `x1`, and the outer `ret`
    then jumped through the uninitialised word — `unmapped memory access at
    vaddr 0` in the emulator). The `fn` and `recursion` fixtures fail on that
    build and pass on the current one.
  **Since 2026-11-03 a call is also an operand.**
  The call is emitted where the token stands and its result is pushed like any
  other value, so `f(1) + 1`, `2 * f(3) - 1`, `f(1) * g(2)`, a call inside a
  call's argument expression and a call in a condition all lower; the value
  stack stays balanced because a call pops its own arguments before `call` and
  the callee's expression leaves one value in the accumulator.

- **String parameters and string-valued functions (2026-11-13):** a parameter may
  be `name: str` and a body may return `-> str`, so `make wrap(s: str) -> str`
  and a mixed `make pad(n: num, s: str, k: num) -> str` both lower on all three
  targets. A string is a `(pointer, length)` pair and therefore occupies **two**
  pushed words where a `num` occupies one; every parameter displacement is
  computed from those widths, which is what makes a mixed parameter list work.
  The caller pushes a pair length-first so the pointer lands at the lower
  address. A 64-bit push is 16 bytes while a pair's fields are 4, so the prologue
  copies each string argument into a compact local pair and the body then reads
  it like any other string local — no string parameter is read in place.
  A `-> str` body publishes its result in one shared absolute pair which the
  caller copies out **immediately**, before any other call can run; that
  ordering is what makes `f(g(x))` and recursion sound with a single slot.
  Accepted positions for a `-> str` call: `show f(…)`, `hold s = f(…)`,
  `s = f(…)`, `len(f(…))`, either `concat` operand, a `str` argument of another
  call, and `give f(…)` in a `-> str` body. A `give` in a `-> str` body takes a
  literal, a string name, `chr(…)`, `concat(…)` or another `-> str` call.
  A string value's storage carries a trailing newline because `show` writes
  length + 1 bytes, so a literal bound as an argument or returned from a body is
  pooled with that newline; a `concat` operand is not, which is why every
  pre-existing image stayed byte-identical.
  The 6-parameter maximum is pinned with alternating `num`/`str` (9 pushed words) and with six `str` parameters.
  Refused with a line-numbered diagnostic: a number or numeric variable as a
  `str` argument, a string as a `num` argument, a number as a `-> str` result, a
  string as a `-> num` result, `f() + 1` or any other numeric use of a `-> str`
  call, a `-> str` result assigned to a numeric variable, a num-returning call as
  a `concat` operand, and any parameter or result type other than `num`/`str`.

**List-valued functions (`-> list`) — give, hold, len (2026-12-24):** a body
may return a whole list. `give [4, 5]`, `give x` (a body local or a `list`
parameter) and `give f(…)` (another `-> list` call) all publish the same
`(base, length, cap)` triple in the shared return slot, and the caller binds it
with `hold a = f(…)` (or `a = f(…)`), which registers the `@a` / `#a` / `!a`
rows so the ordinary index and `len` paths read the result like any other list.
A `when` branch may give early, a body may give the result of a call directly
(`give lit()`), and a give of a frame-resident block is copied into the heap
through the shared growth routine with capacity equal to length before the
triple is published — the frame base must not escape the call. A `list`
parameter shares its caller's triple, so `give r` in a `-> list` body
republishes the same block. Double-element lists keep their 8-byte stride
through every one of those paths, including a double literal local and a
double list passed as an argument. Accepted positions for a `-> list` call:
`hold a = f(…)`, `a = f(…)`, `len(f(…))`, `show f(…)[i]` after binding, a
`list` argument of another call, and `give f(…)` in a `-> list` body. A whole
list is never a value: `show f(…)`, `show a` for a list name and `give a` of a
program-level list out of a body are refused with their own line-numbered
diagnostics ("a whole list is not a value in native32 (index it, or take
len(...))", "giving a program-level list is not supported in native32 (bind it
to a local first)"). The new `list_give` fixture (literal, parameter-share,
local, pushed local, tail, `when`-conditional, double local and double
parameter gives, plus `len(<list call>)`; i386 8608 bytes) and `list_give_call`
fixture (push-grown result, `len` of a bound result, double parameter, computed
elements; i386 8540 bytes) answer their frozen `.want` on i386, AArch64,
RV64IM, the gen2 C lane and native AOT, with byte-identical cross-ISA data
images and repeatable encodes; the refusal matrix is 152 -> 154
(`refuse/listcall_show.sa`, `refuse/list_give_program.sa`).

**Bounded numeric structs** (2026-11-19, local increment): declarations such
as `struct Point { x, y }` may be inline or multiline. A `hold` may initialize
all fields positionally or by name, with integer expressions; `p.x` reads a
field in arithmetic, conditions and indices; `p.x = <integer expression>`
updates a numeric field. Global fields occupy data words;
function-local fields occupy per-invocation frame words, so recursive calls do
not share their locals. At most 32 types and 32 fields per type are accepted,
and body fields count against the existing 60-word frame cap. Empty, duplicate,
missing, extra, mixed positional/named and invalid fields are refused. Whole
struct values and whole-struct assignment, generics, and typed fields are not
implemented by this subset; string fields landed 2026-11-19/12-03 and
nested/list fields landed 2026-12-22 (below). Numeric
field mutation agrees with seed-min and gen2, but native_aot and the full
native compiler currently refuse that statement form. Initializers
with reordered named fields or compound field expressions run in the seed and
native32 fixtures, but gen2 and native_aot reject some of them; the shared
`struct_num` fixture sticks to their common subset. These differences are not
full struct parity.

**String struct fields** (2026-11-19; any string value and assignment
2026-12-03): a struct field whose initializer is a string holds a
`(pointer, length)` pair in two words of its own, next to numeric fields, and
its kind has to agree across every instance of the type. The initializer takes
any string value -- a literal, a string variable, another instance's field
(`q.text`), a `concat(...)`, a `chr(...)` or a `-> str` call -- and
`p.text = <string value>` stores both words of the same forms, so a field can be
rebuilt from itself (`p.text = concat(p.text, "!")`). A number is refused for a
string field ("a string struct field takes a string value, not a number"): the
C lanes reject it as a type error rather than coercing it. The selector is an
operand of `concat` like a variable, and `p.text[i]` reads a byte. Fields are
frame-resident inside a `make` body and the name table is restored around a
body, so a local instance may shadow a top-level one. Fixtures
`struct_string.sa`, `struct_string_extra.sa`, `struct_string_index.sa`,
`struct_string_frame.sa` and `struct_string_assign.sa` (8484-byte i386,
reviewed AArch64/RV64IM goldens, C-lane oracle) cover them; the two refusals in
`struct_string_refuse/` that became legal (`computed_string.sa`,
`string_write.sa`) were deleted and that matrix is 7. `native_aot` refuses a
string-field assignment ("field assignment requires a resolved numeric field"),
so the fixture is in the write group of the gate rather than the four-backend
parity group. Whole-struct assignment, struct parameters and returns, and list
or nested fields remain refused.

**Bounded empty-origin numeric list growth** (2026-11-19, local increment):
`hold xs = []` (also `[ ]`) reserves 16 numeric element words and a runtime
length word. `push(xs, VALUE)` and `xs = push(xs, VALUE)` append one numeric
expression; `len(xs)`, checked reads, and indexed writes use the live length.
The seventeenth append and an index outside the live length exit 1. The list
is reset at each declaration execution and local storage belongs to the call
frame (at that stage 17 words of the 60-word frame budget). Value expressions
run once; negative indices count from the end. At that stage general dynamic
allocation, growth beyond 16 elements, aliases, list parameters/returns,
whole-list copying or rebinding, and pushing into nonempty literal lists were
not supported; later increments below add bounded growth and aliases. The common fixture
has an independent oracle and runs across the reference and native ISA lanes;
a separate fixture tests frame recursion, declaration reset, maximum capacity,
negative indexing and side effects. The full x86-64 compilers currently fault
on negative list indices; those tests use the C reference lanes instead.

**Empty-origin list growth past the first block** (2026-12-05, local
increment): an empty-origin list now carries a descriptor -- capacity, pointer,
length, in that address order -- beside its sixteen elements, and a `push` that
finds the list full calls one shared routine per image which moves the list to a
block of twice the size on the concat heap, copies the old block and updates the
descriptor. Every read and write already went through the element area, and now
goes through the pointer word, so nothing else changed: the 17th push is an
ordinary push, elements written before the move are still there, an alias sees
the move because it shares the descriptor, and a list of doubles grows the same
way (its element size is passed to the routine). The old block is abandoned --
the heap is a bump allocator with no free -- and the list heap is the single
1 MiB `brk` grant the image asks for, so one list of 32-bit elements holds
131072 of them before the heap is exhausted, and the push that needs a block of
1048576 more exits 1 with no output, like the concat heap and the index bounds.
That number is the backend's, not the host's: i386's `brk` would grant more, so
an allocator that asked for a larger break would refuse at a machine-dependent
point -- and on a Linux host with overcommit it would effectively never refuse
at all. The allocator compares the block's end against the break it was given
instead of raising it a second time, so the out-of-memory answer is the same on
all three targets. A block that
ends exactly on the heap's last byte fits, as a `concat` whose cursor lands
there does. A growable
list in a frame costs 19 words (16 elements, the name slot and the two new
descriptor words). Fixtures `list_grow.sa` (past sixteen through both names),
`list_grow_exact.sa` (the exact fit, on all three targets),
`fp_list_grow.sa` (doubles, i386) and `list_grow_heap.sa` (the 131073rd push);
`list_grow_capacity.sa`, which pinned the 17th push as a fault, is gone. See
[the gate log](gate-logs/2026-12-05-r02-list-growth.md).

**Fixed-list element assignment** (2026-11-19, local increment):
`xs[INDEX] = VALUE` checks the integer index, then stores the numeric value
into the existing fixed-size list on i386, AArch64 and RV64IM. The index is
evaluated once, negative indices count from the end, and local lists remain
per-frame under recursion. Each execution of a block-local list declaration
reinitializes its literal elements, including on loop iterations. Bounds faults
exit 1. The common positive fixture agrees with seed-min, gen2 and the full
x86-64 compiler; the bounded native_aot profile refuses list assignment. The
full x86-64 compiler currently faults on negative list indices, and seed/gen2
cannot emit some nested-index assignment forms, so those cases have separate
oracles and only the applicable reference lanes. At this stage whole-list rebinding,
aliases, `push`/growth and empty lists were unsupported; see the increment above.

**Fixed-list runtime indices** (2026-11-19, local increment): an index is
computed once and bounds-checked, with negative values counting from the end.
Global lists grow upward in the data image; function-local lists grow downward
in each call frame, including under recursion. Runtime bounds faults exit 1;
literal positive out-of-range indices remain compile-time refusals. The list
name table is now scoped per function, fixing a miscompile when functions use
the same list name with different lengths. Rebinding an existing list or
turning an existing numeric variable into a list is refused rather than
potentially overwriting other slots. This remains fixed-size, not a growing
list implementation. Seed-min and gen2 accept negative list indices, but both
x86-64 native compilers currently exit on them; therefore the negative-index
fixtures compare against the C lanes and independent expected output, not the
x86-64 lane. The shared nonnegative fixture runs across all lanes.

Numeric **list literals** are supported in a bounded form:
`hold xs = [7, 8, 9]` stores the elements in the data segment, `xs[<integer
literal>]` is one variable load at base + 4*index, and `len(xs)` is the
compile-time element count. An element is a signed integer literal or an ordinary integer expression (a
literal is baked into the data segment or pushed as an immediate; anything else
is compiled where the list is declared and stored through the same slot path;
note that v1 lists are numeric only -- the published backends refuse
`hold names = ["ab", "cd"]` with *list elements must be numbers*, so string
elements are not a missing native32 feature),
calls with multiple arguments and nested calls are also accepted as numeric
elements (commas inside a call are not element separators). The scanner also
keeps commas and escaped quotes within string literals together for supported
numeric forms such as `len("a,b")`; the seed grammar rejects that particular
form. An index may be an integer expression, including nested indexing and
calls; negative values count from the end. A positive literal past the end is a
compile-time refusal; runtime out-of-range values exit 1. Empty-origin lists
have the separate bounded growth support documented above. A fresh binding
`hold alias = xs` shares a fixed list's element storage and static length, or
an empty-origin list's descriptor and storage. Alias chains and recursive
frame-local lists are supported; rebinding an existing name remains refused.
A literal that is pushed directly or through an alias is descriptor-backed,
so it can grow; see the 2026-12-06 increment below. Double-list aliases are supported on i386
with bidirectional element-kind inference across alias chains; conflicting
scalar/list kinds are refused rather than reinterpreted. A list literal
also works inside a `make` body: elements live below the frame base, grow
downward and are stored at run time. Each integer element costs one frame word,
and each i386 double element two, against the same 60-word budget. Top-level literal elements are
placed in the data image; computed elements and body-local elements emit runtime
initialization. General dynamic lists remain unsupported by native32; whole-list
rebinding lands 2026-12-22 (below).
Structs have the bounded numeric, string-field, double-field (2026-12-22) and
nested/list-field (2026-12-22) support above; whole-struct assignment/call
results and the other itemized struct gaps remain unsupported. General file APIs and garbage collection remain outside
this compiler. Run-time FP has the cross-target scalar and selected call slice
documented above; double lists/indices and broader expression fixtures remain
i386-only. Recursion is supported but capped at 64 live frames, so an unbounded recurrence is a
runtime exit, not a compile-time guarantee. `chr(<integer expression>)` works
in the documented whole-string positions, including `concat`, `string_eq`,
`len` and string `+`; it is not a general numeric operand. String equality,
including body and nested forms, follows the later dated sections rather than
the earlier single-token restriction.
Cross-type assignment and using a string as a numeric value are rejected. `/`
and fractional literals are floating-point: literal-only expressions fold on
all targets, and the gated scalar runtime-FP contexts use the target paths
above. Call-mixed arithmetic, bare-name/literal/comparison list
elements, index consumption and other ineligible call shapes retain their
documented 32-bit behavior, while a guarded run-time arithmetic element
or a widened call element widens the whole list to a double list (see
*Target and runtime
limits*). Broader double lists and uncovered composite expressions remain
bounded by the refusals above.

## Verification

`./sx target test-native32`, `./sx target test-native-arm64`, and
`./sx target test-native-riscv64` check image formats, deterministic output, data
layout and the documented refusal boundary. `./sx target test-sxisaexec` runs the
AArch64 and RV64 output, and includes a six-way parity fixture for static string declaration,
reassignment, positive and negative string indexing (including arithmetic
indices and indexed concatenation results), `concat` allocation and
reassignment, branch- and loop-dependent lengths, `len()` results, integer
output, and literal output. The gate also checks out-of-range indexing and
bounded-heap exhaustion on all runnable targets, retains integer parity, and
exercises emulator safety negatives plus scalar FP and Linux syscall probes.
The latter are emulator tests, not native compiler features.

The `file_io.sa` fixture covers both file builtins on all six execution paths
(i386 image pinned at 12735 bytes, reviewed AArch64/RV64IM goldens, and
`file_io.want` as an independent expectation of the printed span), and runs a write
and a read of a path under a directory that does not exist, which must answer 0 and
the empty string rather than fault. `file_io_var.sa` is the same contract with
the path held in a variable, copied through another name and built by `concat`
(13704-byte i386, cross-ISA data comparison, C-lane oracle, executed on i386 and
under `sxisaexec`). The refusals are `refuse/io_num_text.sa`,
`refuse/io_num_path.sa` and `refuse/io_num_path_var.sa`.

The reviewed `http_get.sa` fixture pins a deterministic 16582-byte i386 image
and byte-exact AArch64/RV64IM network ELF goldens. Both ISA gates also generate
a temporary source with an ephemeral loopback port and check a live fetch of
`/hello.txt` → `hello world` (body only, headers stripped) plus `len` 11 and a
failed connection → empty with `len` 0 against the independent output
`hello world\n11\n0\n`. `test-native32` executes that source on seed-min, gen2,
x86-64 native AOT and the raw-socket i386 image; `test-sxisaexec` additionally
covers the Portable IR VM and `sxc_native`. Curl-backed host runtimes resolve
only the harness-private Sayanox loopback transport, ahead of the still-armed
CI guards. AArch64/RV64IM retain deterministic image and reviewed-golden checks
because `sxisaexec` intentionally has no socket syscalls. URL must be a literal
`http://a.b.c.d:port/path`; a variable path or non-literal URL is refused at
compile time.

The `strcopy.sa` fixture covers the string-value copy on all six execution
paths (seed-min, gen2, x86-64 native AOT, i386, AArch64, RV64), and its data
segment is compared across the three ISA images. Every fixture in the list now
has a byte-identical data segment on all three targets, `concat` programs
included: the arch-specific values such a program needs (literal argument
pointers and the heap bump pointer) are written at run time instead of being
baked into the image (R14, fixed 2026-11-02, see the
[remaining-work register](REMAINING_WORK.md)).

The `streq.sa` fixture covers `string_eq` on the same six execution paths and in
the same cross-ISA data comparison: literal/literal, variable/variable,
mixed, unequal lengths, a differing middle byte, empty strings, a copied value,
composition with `==`, a `when` branch, an equality test inside a loop body, and
one equality test as the loop condition itself. While adding it, a real defect
in the AArch64 emulator surfaced: the 64-bit Add/Subtract (immediate and shifted
register) forms computed their result but never updated `N`/`Z`/`C`/`V`, so a
64-bit `cmp` followed by `b.cond` branched on stale flags. `tools/sxisaexec.sa`
now sets those flags; the six-way `streq` run fails on the previous emulator and
passes on the fixed one, so the fix is pinned by the same fixture.

The `chr.sa` fixture covers `chr` on the same six execution paths and in the
same cross-ISA data comparison: literal and variable codes, an out-of-range code
(300 becomes byte 44), a negative code built through a variable (byte 255),
`chr(0)` as empty text, assignment into an existing string variable, `len`,
byte indexing, copy and `string_eq` of a `chr` value, two live results that must
not share a cell, and a `chr` built inside a loop. The independent oracle is the
agreement between the seed-min, gen2, x86-64 native AOT, i386, AArch64 and RV64
outputs, not the emitter's own expectation.

The `chr_nested.sa` fixture covers the nested forms on the same six execution
paths: `chr` on the left, on the right and on both sides of `concat`, `chr` of a
variable, an empty `chr(0)` as a `concat` operand, `string_eq` with a `chr`
argument on either side and with two `chr` arguments, `len(chr(...))`, and the
`len`/index of a `concat` result built from `chr`. It is the first accepted
`concat` program, so it is also the fixture that proves the *data segment* is
byte-identical across i386, AArch64 and RV64IM for a program with `concat`
(R14, fixed 2026-11-02). Nested `chr` raised the refusal matrix from 26 to 31:
`concat(chr(65, 66), "x")` (wrong `chr` arity), `chr("A")` and `chr(nope)` as
`string_eq`/`concat` arguments, `chr(n + 1)` as a `concat` argument,
`string_eq(chr(65), n)` with a numeric second argument, and `len(chr(t))` with a
string argument. The `concat_expr` increment raised it further to 36: a numeric
variable as a `concat` operand, a numeric literal operand, a one-argument
`concat`, eight-level nesting, and `concat(...)` used inside `string_eq` (that last one became a legal program in the *string equality over string expressions* step and its fixture, `refuse/concat_streq_arg.sa`, was deleted). The
`chr`-of-expression increment took the matrix to 39: `refuse/chr_expression.sa`
(`chr(n + 1)`) was deleted because that program is now accepted, and four
refusals were added — a string variable in the `chr` expression, an unknown
name, a two-argument `chr(n, 1)`, and `string_eq(chr(n + 1), "A")`. The
argument-position increment moved it to 40: `refuse/chr_nested_expression.sa`
and `refuse/chr_expr_streq.sa` were deleted because those programs are accepted
now, and three refusals were added — a string variable, an unknown name and a
division inside the `chr` argument of `concat`, `len` and `string_eq`. The old
`concat_call` refusal (`concat(text, chr(121))`) is gone because that program is
now accepted by this backend - the `chr_nested` fixture is its replacement.

The `fn.sa` fixture is the numeric-function contract: whole-value and operand
calls, a body calling another body, a three-level chain and a call inside a
condition, run through seed-min, gen2, x86-64 native AOT, i386, AArch64 and
RV64IM. `recursion.sa` is the step-11 contract: `fact`, `fib`, mutual
`even`/`odd`, a recursive accumulator whose per-depth locals would collapse if a
frame were shared, a recursive body that reassigns its parameter, and recursion
inside an operand and a condition — identical output on all six execution paths,
with reviewed AArch64/RV64IM goldens. `fn_depth_cap.sa` is the negative control
for the cap: `give down(n + 1)` runs until the 65th live frame and exits 1 with
an empty output file on i386, AArch64 and RV64IM. Both goldens are pinned by
byte equality, so the old RV64 prologue (`sd ra,8(sp)` with no `ld ra`) fails
`test-sxisaexec` on `fn` instead of passing silently.

The additional `len_literals.sa` fixture has an independent tracked byte-output
oracle and runs through the same multi-backend execution comparisons. Each ISA
gate also checks deterministic images and 16 malformed/type/unsupported literal
refusals (48 across the three targets). Existing reviewed golden images and
refusal matrices remain unchanged. See STATUS for this increment's acceptance.

The string fixture compares seed-min, gen2, x86-64 native AOT, the Portable IR
VM when available, i386 when the host kernel supports it, AArch64 under
`sxisaexec`, and RV64 under `sxisaexec`. It is end-to-end evidence for this
compiler slice, not a claim of complete language or ABI coverage.

## Target and runtime limits

- **Run-time integer width (2026-12-08, bounded scalar subset on all three
  targets).** A no-call run-time `+ - * / %` expression used directly by
  `show` or a numeric `when`/`while` condition preserves the C lanes' double
  result: x87 on i386, hardware FP on AArch64 and the integer-only helper on
  RV64IM. Scalar holds initialized or reassigned by no-call arithmetic use the
  same target FP path. An otherwise-integer `make` may return a double for a
  no-call arithmetic-only `give` when every call site consumes the whole call
  in `show` or stores/assigns it directly to a top-level scalar slot, and no
  return path mixes arithmetic with a call. `fp_int_width.sa` and
  `fp_int_width_store.sa` check the supported contexts against the C-lane
  oracle on all three targets; since 2026-12-28 a guarded call-mixed `give`
  (depth-0 numeric calls that cannot re-enter the body) is widened too
  (`fp_int_width_call_give.sa`); guarded run-time arithmetic list elements
  widen the whole literal to a double list (`fp_int_width_list.sa`); since
  2026-12-28 in-body FP-operand sites, several calls on one line and
  logic-chain conditions widen too, under the `fn_reaches` re-entrancy
  guard (`fp_int_width_body_calls.sa`); nested/grouped sites, call
  elements in list literals and value-position logic chains widen too
  (`fp_int_width_nested_calls.sa`), and `fp_int_width_scope.sa` pins
  the remaining 32-bit boundary: bare-name and literal elements,
  recursive/mutually recursive sites, index consumption and ineligible
  shapes. Other call-site shapes and
  broader expression contexts remain outside the widening. This is not
  whole-scope integer retyping; existing double slots retain their established
  target-specific behavior. See [the gate log](gate-logs/2026-12-08-r02-runtime-int-width.md).
- **Run-time integer width, call-site forms (2026-12-22, all three targets).**
  The guarded make-return rule now also accepts a top-level
  arithmetic/comparison expression that consumes the call as an FP operand:
  `show f() + 1`, `hold y = f() * 2`, a top-level `y = f() + 3`, and a
  top-level `when` / `while` condition. When every other site of `f` is a
  whole-call `show` or top-level store, `f` returns the double ABI and the site
  lowers through the target's runtime-FP evaluator, so the C lanes' double
  result survives past 32 bits (`fp_call_width.sa`, C-lane oracle, runtime-FP
  family). A call nested in another call's arguments or a parenthesised group
  and `exit(...)` / `push(...)` contexts keep the integer result kind.
  (Logic chains, in-body arithmetic call sites and further calls of the
  same make on one line joined the widened shapes on 2026-12-28; see the
  next bullet.) The `twice` block moved out of
  `fp_expr.sa` into `fp_call_width.sa` when its sites widened and pushed that
  composite past the i386 two-page code budget. See
  [the gate log](gate-logs/2026-12-22-r02-int-width-call-sites.md).
- **Run-time integer width, in-body and multi-call sites (2026-12-28, all
  three targets).** The guarded rule also accepts FP-operand consumption
  inside a body -- `show`, `hold`, assignment and `when`/`while`
  conditions, the last also inside a logic chain -- several calls of the
  same make on one line (`big(n) + big(n)`, at top level, in a body and in
  a guarded `give`), and a `give` that hands the call on. Every call must
  sit at bracket depth 0 joined by an arithmetic/comparison operator, and
  an in-body FP-operand site additionally requires that the callee chain
  cannot re-enter the containing body (`fn_reaches`): the pending operand
  pair is a static slot a re-entrant evaluation would overwrite.
  Whole-call in-body stores copy the result out before anything else runs
  and need no guard, which also lets recursive helpers widen
  (`list_set`'s `change`, `list_grow_local`'s `collect`,
  `list_grow_extra`'s `visit`). `fp_int_width_body_calls.sa` checks the
  forms against the C oracle on all three targets (runtime-FP family);
  recursive and mutually recursive sites stay pinned in
  `fp_int_width_scope.sa`. See
  [the gate log](gate-logs/2026-12-28-r02-int-width-body-calls.md).
  Emission re-checks the same predicate in `emit_fp_arith`: an
  FP-classified expression inside a body whose result stays on the
  integer shape never passes the scan-side guard, so a pending operand
  across a re-entering call refuses there instead of evaluating with
  the nested activation's bits. A bare double give (decimal literal or
  stored double) in such a make refuses by name as well -- the integer
  emitter would publish half a pair -- so every give in one make
  publishes one shape (`fp_recursive_first.sa` pins the sound
  call-first and invariant-parameter forms;
  `refuse/fp_recursive_pending_give.sa` the pending form). See
  [the gate log](gate-logs/2027-01-01-r02-recursive-pending-guard.md).
- **Run-time integer width, push contexts and grouped mixed gives
  (2026-12-28, all three targets).** A push of a guarded run-time
  arithmetic value -- the same trigger shapes a literal element uses --
  into an otherwise-plain list marks the whole list double at scan time
  (`dbl_push_value_ok`), and the growth initializer reserves 8-byte
  elements for it, so `[]` followed by `push(xs, a * a)` keeps the C
  lane's double value. The eligibility rule accepts a widened make
  consumed by `push(xs, ...)` or by `xs[i] = ...`: whole-call stores need
  no re-entrancy guard, operand shapes keep `fn_reaches`, and storing
  sites in a body with an unguarded mixed give keep the integer kind
  (`home_bad`); both store sites evaluate a whole double call through
  the pair path (`dbl_call_value`). `dbl_mixed_give_ok` stacks bracket
  kinds (group / call arguments / index) instead of demanding depth 0:
  `give (big(n) + 1) * 2` publishes double, and a mixed give reading a
  struct field does too, while a call inside another call's arguments
  or an index keeps the integer kind. (Argument- and index-nested
  mixed gives joined the widened shapes on 2026-12-28; see the next
  bullet.) `fp_int_width_push.sa` checks the
  forms against the C oracle on all three targets (runtime-FP family,
  i386 9160). See
  [the gate log](gate-logs/2026-12-28-r02-int-width-push.md).
- **Run-time integer width, index sites, nested mixed gives, recursive
  first-operand sites and exit contexts (2026-12-28, all three
  targets).** The operand scanner no longer rejects a call inside an
  index bracket: every index emission route evaluates the index text
  through `emit_index_expression`, which FP-evaluates a double index
  text and truncates it to the bound check -- the same path a double
  variable index takes -- so `xs[f(n) % 4]`, a condition index and a
  string index all keep the double kind. The mixed-give rule drops
  its bracket-kind rejection: a call nested in another call's
  arguments converts through the fixed-point parameter kinds, and a
  call nested in an index truncates through the index emission. The
  one remaining re-entrancy guard, `dbl_reach_first_ok`, is shared by
  the mixed-give rule and every eligibility site: a pending operand
  pair lives in a static slot, so a chain that re-enters the
  containing body is safe only when its reaching call is the single
  first operand token (nothing is pending while it runs; the result
  is copied out of the shared return pair after it returns) -- groups
  and prefix operators before it materialize nothing. First-operand
  recursive and mutually recursive gives therefore publish double
  (`give rec(n - 1) * 2` computes the C lane's 2^40 at depth 40),
  while the same call behind a pending non-literal operand (a name,
  string or call before it) stays integer, pinned in
  `fp_int_width_scope.sa`; a literal-only prefix widens too, as does
  a parameter the direct recursive call passes back unchanged (see
  the 2026-12-31 bullet below). An `exit(...)`
  argument consumes the call through the existing FP-truncation exit
  path, with no `home_bad` guard (the value never reaches a give).
  `fp_int_width_index_calls.sa` checks the index, nested-give and
  recursive forms against the C oracle on all three targets (i386
  9035); `fp_int_width_exit.sa` pins an exit-only make through its
  status oracle (status 25). See
  [the gate log](gate-logs/2026-12-28-r02-int-width-index-calls.md).
- **Run-time integer width, literal-prefix recursive sites and
  struct-field lists (2026-12-28, all three targets).** The
  re-entrancy guard also accepts a reaching call whose only preceding
  operands are number literals (`give 2 * rec(n - 1)`, a
  literal-prefixed mutually recursive give): operands materialize
  left to right into static pair slots, and a re-entrant evaluation
  rewrites a literal's slot with the identical bits, so the pending
  values the outer activation resumes with are unchanged. A name,
  string or another call before the reaching call still materializes
  a value the nested evaluation may change, so those shapes (pinned
  in `fp_int_width_scope.sa` with a held-variable prefix) stay
  integer -- with one exception (next bullet). A struct's direct
  list field widens the same way a named list does: the scan marks
  `name.field` double when an element carries a double trigger
  (decimal, guarded run-time arithmetic, a widened call -- the
  named-literal shapes), positionally or by name, and the initializer
  stores 8-byte elements through the pair path at top level and in a
  frame (frame pairs descend exactly like a named double literal's);
  `text_has_dbl_name` recognizes the dotted `p.xs[i]` read, so gives
  over a widened field publish double instead of refusing. Decimal
  struct lists therefore compile, and a widened call as a field
  element no longer refuses. `fp_int_width_struct_list.sa` checks the
  field forms against the C oracle on all three targets (i386 8712;
  the seed_min frontend refuses arithmetic over a struct-field read,
  so the fixture shows elements one by one). See
  [the gate log](gate-logs/2026-12-28-r02-int-width-struct-lists.md).
- **Run-time integer width, nested struct-field lists and
  invariant-parameter recursive sites (2026-12-31, all three
  targets).** The struct-list scan recurses into nested struct
  literals under the full dotted prefix (`dbl_scan_struct_expr`), so
  a list field at any depth -- `B { A { [1.5] } }` under `bb.inner.xs`,
  positional or named -- widens exactly like a direct field, and
  `text_has_dbl_name` accumulates the whole dotted path when it
  recognizes a field read. The re-entrancy guard also accepts a bare
  parameter operand before a DIRECT recursive call when the call
  passes that parameter back unchanged at its own position (`give k *
  rec(k, n - 1)`): the operand is read from the activation's own
  frame, and the unchanged argument makes every nested activation
  rewrite the pending slot with the identical bits (the check also
  refuses when another argument re-enters the host). A parameter
  passed changed (`rec(k + 1, ...)`) or prefixed on a mutually
  recursive call keeps the integer kind (both pinned in
  `fp_int_width_scope.sa`). `fp_int_width_struct_list.sa` grew the
  nested forms (i386 8988) and `fp_int_width_index_calls.sa` the
  invariant-parameter pin (i386 9119). See
  [the gate log](gate-logs/2026-12-31-r02-int-width-nested-params.md).
- **Run-time integer width, held-literal recursive prefixes
  (2026-12-31, all three targets).** A variable bound once by a
  top-level `hold k = <number literal>` and never assigned anywhere
  in the body prefixes a reaching call exactly like a literal
  operand (`dbl_held_literal` proves the single literal binding from
  the body text): every activation materializes the identical bits
  into the pending slot, so recursive and mutually recursive gives
  behind it publish double. A computed hold or a reassigned one
  keeps the integer kind (pinned in `fp_int_width_scope.sa`).
  `fp_int_width_held_literal.sa` checks direct, mutual and decimal
  held-literal prefixes against the C oracle on all three targets
  (i386 8632). See
  [the gate log](gate-logs/2026-12-31-r02-int-width-held-literal.md).
- **Run-time integer width, whole-list rebinding (2027-01-01, all three
  targets).** Reassigning a list variable to a fresh literal re-kinds
  the variable by the new literal's elements, the C lanes'
  whole-program inference: an integer list rebound to decimal or
  wide-arithmetic elements becomes a double list (and pushes after the
  rebind take the double path), an integer rebind stays integer, and
  an empty rebind followed by a double push widens at the push. The
  scan (`dbl_scan_scope`) marks a whole-list rebinding when any
  element carries a double trigger (decimal literal, guarded
  run-time arithmetic), and the emission decimal refusal now fires
  only for unmarked lists. `fp_int_width_rebind.sa` checks top-level
  and in-body rebinds against the C oracle on all three targets
  (i386 9556). See
  [the gate log](gate-logs/2027-01-01-r02-rebinding-struct-returns.md).
- **Struct-typed returns (2027-01-01, all three targets).** A make
  may declare `-> P` for a struct type `P` with at most 16 fields and
  give a variable built by a P literal. The giving side publishes
  the field words into one shared return area (its address rides in
  `fn_names` under `$retstruct`); the caller copies them into its
  own binding at once -- numeric fields one word, string and double
  fields their pairs -- so the result is an ordinary struct variable
  at the call site. The field-kind mask (2 bits per field) is packed
  into `fn_retstr` by the scan from the body's first struct give and
  re-verified against the actual bindings at every give, so give
  sites that disagree on a field's kind refuse instead of
  miscompiling. The result must be held in a variable (`mk(5).x`
  refuses, as on the C lanes), a direct literal give refuses, and a
  struct field holding a nested struct or a list refuses at the
  give. `struct_return.sa` checks numeric, double and string fields,
  a struct result consumed by another struct-returning make, and
  multi-give bodies against the C oracle on all three targets
  (i386 8826). The cap is the 32-bit kind mask in the packing
  (stride 2^32): `struct_return_wide.sa` (i386 8865) checks 7 numeric
  and 12 mixed-kind fields and `struct_return_wide16.sa` (i386 8977)
  checks 16 mixed-kind fields, and 17 fields refuse by name
  (`refuse/struct_return_too_many_fields.sa`). See
  [the gate log](gate-logs/2027-01-01-r02-rebinding-struct-returns.md),
  [the gate log](gate-logs/2027-01-01-r02-struct-return-wide.md) and
  [the gate log](gate-logs/2027-01-01-r02-struct-return-16.md) and
  [the gate log](gate-logs/2027-01-01-r02-struct-list-reseat-kind.md).
- **Struct copy and assignment (2027-01-01, all three targets).**
  `hold q = r` copies a struct value field by field into the
  destination's own storage (`emit_struct_copy`): numeric fields one
  word, string/double fields their pairs, nested struct fields
  recursively, and a list field aliasing the source's element block
  exactly as the C lanes share it. Extracting a nested field (`hold h
  = b.inner`) copies the same way. `q = r` between two variables of
  the same struct type copies into the existing slots
  (`emit_struct_assign`); a different type refuses in both lanes. An
  assignment whose type has a list field refuses by name in native32
  -- the append-only name tables cannot reseat the destination's
  element block, where the C lanes alias -- pinned by
  `struct_assign_list_field.sa` in the refusal matrix. A copied value
  can be given from a struct-returning make. `struct_copy.sa` (i386
  8603) and `struct_copy_return.sa` (i386 8404) check the forms
  against the C oracle on all three targets. Assignment through a
  dotted path covers the remaining forms (2027-01-01): deep scalar
  fields at any depth (`b.inner.n = v`), whole nested fields from a
  variable or a struct-returning call, a call result assigned at the
  top level, and element writes through a list field (`r.xs[i] = v`).
  A nested field assigned from a literal still refuses, as does
  reassigning a whole list field, and whole-value assignment requires
  matching field kinds on both sides (a fresh `hold` copy is the
  workaround; the refusals are pinned by
  `struct_assign_kind_mismatch.sa` and
  `struct_assign_call_kind_mismatch.sa`). `struct_assign_flow.sa` (i386
  8458) and `struct_assign_list_elem.sa` (i386 8508) check the forms
  against the C oracle. A nested field may also be built from an
  existing struct variable (`B { a, 2 }`, named or three levels deep,
  with string, double or list fields inside the source) through the
  same copy registration a `hold` copy uses, and the struct-return
  kind scan follows copy and call holds to the source literal or the
  callee mask (mask writes feed the scan fixpoint), so
  `hold q = mk(v); give q` and `hold r = q; give r` return the
  source's field kinds (`struct_nested_var.sa`,
  `struct_return_hold.sa`). Giving a struct that itself has a nested
  field keeps its refusal, as does building a nested field from a
  call (`struct_nested_call_init.sa`). A struct literal may also be
  assigned whole (`a = P { ... }`) or into a nested field at any
  depth (`b.inner = A { ... }`): it is built aside under a temp name
  (`$stmp<stmts>`) and copied into the destination's slots, so a
  field value reading the destination (`a = P { a.y, a.x }`) sees the
  old words, and a list field inside the literal reseats onto the
  temp's fresh block (`struct_literal_assign_flow.sa`,
  `struct_literal_assign_list.sa`). A list-field reassignment
  (`a.xs = [7, 8]`, or from a variable, `a.xs = ys`) reseats the
  field's bindings onto the new block through the same
  `name_set_slot`/`listnames_set` move a named list rebind uses; a
  copy made earlier keeps the old block, as the C lanes do. Field
  kinds must agree on every landing spot: a kind change inside the
  literal refuses through the type table. A list-field rebind from
  a literal takes the literal's element kind (a decimal, bigint,
  double-variable, guarded-arithmetic or double-field element
  syncs an integer field to a double list, as a named list literal
  is kinded; `struct_list_field_literal_kind.sa`). An empty list field literal
  (`P { [] }`, and `a.xs = []` at a rebind) keeps one placeholder
  word plus a dynamic length word of 0 under the field's `#` key;
  the `len()`, index-read and struct-copy detection accepts a `#`
  entry as list evidence for a count-0 registration, and a copy
  transfers the `#` entry (`struct_empty_list_field.sa`). Reading
  past the end of an empty list exits silently where the C lanes
  print a runtime index error (the same on named lists). A list
  field may also be rebound from a `-> list` call (`a.xs =
  getlist()`): the field reseats onto a fresh three-word
  descriptor holding the callee's published (capacity, length,
  base) triple, as a named list call-hold binds, top level and in
  a frame (`struct_list_field_call.sa`). A rebind (call or
  variable) whose element kind differs from the field's scan mark
  syncs the mark to the new value instead of refusing
  (`struct_list_field_reseat_kind.sa`); a `-> list` call returning
  string elements refuses by name (`list_field_call_str.sa`,
  refusal matrix 159). The mark sync writes the entry in place in
  both directions, so a field can sync down to integer and back up
  (the round trip is in `struct_list_field_literal_kind.sa`); a
  string variable as a list element refuses in both lanes
  (`list_field_rebind_string.sa`). A numeric
  field whose kind changes on a whole-value assignment (integer
  destination, double source, or back) reseats onto a fresh
  pair/word slot with its `strnames` kind entry in the variable,
  call and literal forms (`struct_assign_kind_change.sa`); the
  pre-change reads keep the old slot, post-change reads take the
  new binding. A string-kind change still refuses by name in both
  lanes. See
  [the gate log](gate-logs/2027-01-01-r02-struct-copy.md),
  [the gate log](gate-logs/2027-01-01-r02-struct-assign-flow.md),
  [the gate log](gate-logs/2027-01-01-r02-struct-nested-var.md),
  [the gate log](gate-logs/2027-01-01-r02-struct-literal-assign.md),
  [the gate log](gate-logs/2027-01-01-r02-struct-empty-list-field.md)
  and
  [the gate log](gate-logs/2027-01-01-r02-struct-list-field-call.md)
  and
  [the gate log](gate-logs/2027-01-01-r02-struct-kind-change.md)
  and
  [the gate log](gate-logs/2027-01-01-r02-struct-list-literal-kind.md).
- **Recursion and stack budget.** Every live `make` invocation costs its own
  frame: the caller-pushed arguments (4 bytes each on i386, 16 on AArch64 and
  RV64IM), the saved linkage (4 bytes of caller base on i386, 32 on the 64-bit
  targets) and at most 60 words of locals. At most 64 frames can be live, so a
  recursive program's stack use is bounded by construction and the 65th call is
  a clean exit 1, not a stack overflow.
- Numeric and string globals are stored in the writable data segment, addressed
  using the backend's fixed image layout. String pointers fit in the low 4 GiB
  because both ELF64 targets use the fixed `0x400000` base.
- **Image layout (2026-11-01, second code page; 2026-12-19, four pages on the
  64-bit targets).** i386 maps two text pages at
  `0x08048000` with the writable data segment at `0x0804A000`; AArch64/RV64IM map
  four text pages at `0x400000` with data at `0x404000`. Generated code may use up
  to `8192 - 116` bytes on i386 and `16384 - 176` (or `16384 - 232` with the
  soft-float helper) on the 64-bit targets (the backend diagnoses overflow),
  because the previous one-page ceiling was
  completely consumed (the `streq` image ended exactly at `4096 - 116`). Static
  strings and globals enlarge the data segment. A run-time-FP AArch64/RV64IM
  image can additionally carry a separate RX helper `PT_LOAD` above the 1 MiB
  list-heap reservation; `xc_runtime_fp_header` validates that third segment.
  Data offsets `0..31` are the
  print buffer the integer routine writes into and `32..35` hold the `concat`
  bump pointer, which the
  entry code initialises from the target's own data base, so no data address is
  baked into the image. `tools/sxisaexec.sa` therefore maps
  `0x400000..0x424000` (36 pages) so the 60 KiB concat heap still fits above the
  moved data segment.
- The emulator supports only the exercised instruction subsets. It currently
  executes the native32 integer/string images, scalar IEEE-754 F/D arithmetic
  probes, and bounded Linux `openat`/`read`/`write`/`close`/`exit` calls (the
  syscall probes in `tools/sxisaexec_test.sa` stay hand-written images; the
  file-I/O lowering above is what puts the same syscalls in compiler output).
  AArch64 coverage now also includes the
  bit-field and `EXTR` forms, the whole `CSEL`/`CSINC`/`CSINV`/`CSNEG` group with
  its aliases, full 64-bit multiplies and the `*ADDL`/`*SUBL` forms, signed
  integer accesses with the scaled immediate, `FMOV` in both directions,
  `FCVTZS`/`FCVTZU` at both widths, and `BR`/`BLR`/`RET` — pinned case by case by
  `test-sxisaexec` (see
  [the gate log](gate-logs/2026-11-23-arm64-isa-coverage.md)). A word no decoder
  claims is a refusal, not a skip. The 64-bit divide that used to answer from the
  32-bit path is executed properly now (`a64_div`/`a64_sdiv`, pinned case by case by
  25 generated rows and 15 negative controls; see
  [the divide gate log](gate-logs/2026-11-23-aarch64-64bit-divide.md)). The
  the R20 evidence gaps for direct per-case RV64
  `MULHSU`/`DIV`/`REM`/`REMU` rows (their shared 64-bit routines landed on
  2026-11-24 alongside `MUL`/`MULH`/`MULHU`/`DIVU`) and per-case scalar-FP
  arithmetic probes closed on 2026-12-25; see
  [the gate log](gate-logs/2026-12-25-r20-rv64-fp-direct-rows.md). AArch64 `SMULH`/`UMULH` also decode through the fixed
  high-multiply path since 2026-11-24; they no longer fall through to
  `MADD`/`SMADDL`. Note that an integer
  divide is still not reachable from `native32` output: `/` is a double
  operation in Sayanox, not an integer divide instruction: the backend emits
  x87 `fdiv` on i386, hardware FP division on AArch64 and an integer-only
  soft-float call on RV64IM. Separate `sxisaexec` probes check the integer
  divide decoders. Integer `%` does emit `idiv` (i386),
  `sdiv`+`msub` (AArch64) and `rem` (RV64IM) with a zero-divisor exit.
- `tools/sxisaexec.sa` is written in Sayanox and enforces ELF, memory,
  alignment, instruction, syscall, and step-budget checks. See its source and
  `tools/sxisaexec_test.sa` for the exact emulator boundary.

## Roadmap status

This work is an incremental step toward full AArch64 and RV64GC native compiler
and runtime support; it does not complete that roadmap item.

**Landed through 2026-11-29.** Integers, static strings, `len`, byte indexing,
nested `concat`, string-value copy, `string_eq`, whole-value `chr(<expr>)`, user
functions (numeric and `str` parameters, `-> str` results), numeric list literals
with element reads and writes, empty-origin lists growing to a 16-element cap,
**list aliasing** (`hold alias = xs` shares the element slots and the length word
— the C lanes alias rather than deep-copy, and this matches them), numeric structs
with field assignment and whole-struct `show`, and `read_file`/`write_file`.

**Landed 2026-11-30.** Doubles that fold at compile time, with `%g` output
identical to the C lanes: `show 1.5`, `show 7 / 2` → `3.5`, `show 1000000` →
`1e+06`, `show 2147483648` → `2.14748e+09`. The compiler evaluates the
expression with its own double arithmetic and emits the finished text as a
string literal, so no runtime formatter, x87 path or data-layout change is
involved and no pre-existing image moved.

**Landed 2026-12-01.** A double is now a real run-time value on i386. `show
1.5` pushes the literal's two 32-bit words, stores them in a work area, loads the
qword with `fld`, calls a `%g` formatter emitted into the image and writes the
line it returns. That first formatter was 656 bytes with 29 data references, all
ordinary 4-byte fixups, and its output was compared against `printf("%g")` on 42
values across two harnesses — ordinary, both notation switches, and the
half-to-even rounding ties that a truncating implementation gets wrong. It was
replaced on 2026-12-03 by the exact routine described below.

The other two targets fold the same literal instead, and all three are gated to
print identical bytes: i386 by execution on this host, AArch64 and RV64IM by
`sxisaexec`. `fp_show` (folded) and `fp_runtime` (run-time) are the two fixtures,
and they are the only ones whose *data* blocks are deliberately arch-specific,
because only the i386 image carries the work area.

**Stored doubles landed 2026-12-02 (i386).** `hold x = 1.5` now allocates an
8-byte slot: the low word at `slot`, the high word at `slot + 4`, exactly the
shape a string variable already uses for its `(pointer, length)` pair. A kind
marker stored beside the name says which of the two a slot holds (`1` = string
pair, `2` = double), so `show x` loads both words into the work area and calls
the same `%g` routine the run-time path uses — no second formatter. Frame
locals and static data are addressed identically, because a slot is a byte
displacement in both, so one `slot + 4` rule covers both forms; `hold b = a`
copies the kind with the value. AArch64 and RV64IM refuse a stored double by
name (*"storing a double is not supported on this target yet; only i386 has a
floating-point unit"*) instead of emitting an image that would print nonsense.
Fixture `fp_stored.sa` covers a static double, a frame-local one, a negative
literal, a copy alias with a negative value, and a double read after a `make`
call; its 7 lines match `./bootstrap/sxc_native.bin` byte for byte.

**Reassigning a double landed 2026-12-03 (i386).** `hold a = 1.5` then `a = 0.125` (a decimal literal) or `a = b` where `b` holds a double now works on i386 — static or frame-local — with a kind-aware assignment path that writes both words at `slot`/`slot+4`. A string slot (`kind 1`) still only accepts string forms and a numeric slot only numeric expressions; any cross-kind `a variable cannot change between numeric and string values` is still refused. AArch64 and RV64IM still refuse any stored double by name. New fixture `fp_reassign.sa` (11 lines: literal reassignment, alias copy, frame-local reassignment, re-show after call) is deterministic 8464-byte i386 with the same 11-line oracle; the old `refuse/fp_double_rebind.sa` was deleted (matrix 106 -> 105).

**Doubles across a call boundary landed 2026-12-03 (i386).** A `num` parameter
is an 8-byte double when at least one call site passes a double-valued argument
for it, and a `-> num` result is one when at least one `give` produces one; an
integer argument or an integer `give` at every other site is converted with x87
`fild`, so every site of one function agrees on the shape the callee reads. The
kinds are decided by a whole-program scan that runs before anything is emitted
(`dbl_infer`), so the order of the sites does not matter and a double flows
through a parameter the source never marks: `outer(inner(1.5))` makes `outer`'s
`n` a double parameter. A parameter is pushed as a pair, high word first, and the
prologue copies it into a compact local pair exactly as a `str` parameter does;
a double-returning body publishes its `(low, high)` pair in the same shared
return slot a `-> str` body uses, and the caller copies it out before any other
call can run, which is what makes `f(g(x))` and recursion sound with one slot.
Accepted: `show f(1.5)`, `hold x = f(1.5)`, `x = f(1.5)`, a double literal /
double variable / integer expression / another double result as the argument of
a double parameter, `give` of a double / double variable / integer expression /
another double result, and a double parameter beside `str` and integer
parameters. Still refused by name, never truncated: a double parameter in
arithmetic, a double result as an integer operand, a string passed to a double
parameter, a `-> str` make giving a double, a double result assigned to an
integer variable, and a double result passed to a `str` parameter. AArch64 and
RV64IM refuse a double parameter or result by name, naming the function or the
parameter, because they have neither the x87 unit nor the formatter. Fixtures
`fp_call.sa` (8610-byte i386) and `fp_call_prop.sa` (8440-byte i386) are
deterministic and their oracles come from the C lane, which has no pair model at
all; the refusal matrix goes 105 -> 111.

**Doubles as a number landed 2026-12-03 (i386).** A double can now be computed
with and compared: `+ - * / %`, the six comparisons, parentheses and a prefix
minus over any mix of double literals, stored doubles, double parameters and
results, double list elements and 32-bit integers (converted with `fild`), with
the 8-byte pair as the result, so it can be shown, held, assigned, passed,
returned, compared or used as an index. A variable assigned a double anywhere
in its scope is a double from its declaration. `%` follows the C lanes'
`sx_mod` (truncating division, the remainder takes the sign of the dividend,
both operands truncated to 64-bit integers for a double `%`), and a zero
divisor — integer or double — exits 1 with no output on all three targets. A
list of doubles gives every element 8 bytes (literal, computed element, `push`
into a growable list, indexed store, alias of a growable list, double index).
`&&` and `||` work in a condition and as a value on **all three** targets, left
to right and short-circuiting, with 0 or 1 as the answer and floating-point
terms allowed on all three targets. Fixtures `fp_expr.sa` (9886-byte i386), `fp_cmp.sa`
(9220), `fp_list.sa` (9270), `fp_mod_zero.sa` (8418), `logic.sa` (8353, all
three targets), `logic_value.sa` (8244, all three) and `mod_zero.sa` (8248, all
three); every oracle comes from the C lane except `logic_value.want`, which
comes from `native_aot` because the seed profile has no value-position chain.
The refusal matrix went 111 -> 104 on every target plus 6 in
`refuse_no_x87/`, which only AArch64 and RV64IM run; see
[the gate log](gate-logs/2026-12-03-r02-doubles-complete.md).

**A double in an integer position, pinned 2026-12-05.** The positions that turn
a double into an integer already followed the C lanes on i386, but nothing
asserted it: an index (a list read, a list assignment and a string byte), the
argument of `chr`, a condition, a stored double in a condition and a numeric
variable assigned a double. Five fixtures now pin each one with the gen2 C lane
as its oracle, in `refuse_no_x87/` because AArch64 and RV64IM refuse them by
name. The index and the `chr` code are truncated toward zero, and a negative
index is normalised from the end afterwards (`xs[1.5]` reads element 1,
`xs[0 - 1.5]` the last one, `s[1.5]` is `b`, `chr(65.5)` is `A`, `chr(0.5)` is
the empty string); a condition is true when its value is not zero, so `0.5` and
`0 - 0.5` are true and both `0.0` and `0 - 0.0` are false; a numeric variable
assigned a double keeps an 8-byte slot from that point in its scope, so it
prints `1.5` and its arithmetic runs on the x87 stack (`n + 1` is `2.5`). The
compiler did not change in this step; the fixtures and the gate lib did.
Fixtures `fp_double_index.sa` (8524 bytes on i386, 9 output lines),
`fp_double_chr.sa` (8472, 6), `fp_double_cond.sa` (8468, 9),
`fp_double_condvar.sa` (8452, 4) and `fp_double_intvar.sa` (8580, 5);
`refuse_no_x87/` is 9 -> 14.

**Long literals and an exact formatter landed 2026-12-03.** A decimal literal of
any length is now converted to the double C's `strtod` returns: past 15
significant digits or 22 decimal places the value is built by exact big-integer
comparison (24-bit limbs, the decimal exponent chosen by comparing against the
powers of ten, one comparison per mantissa bit, ties to even, with the subnormal
and overflow branches), so `0.99999999999999995` is `1`, `9007199254740993.0`
is 2^53, and a 313-character subnormal is `1e-311` — a literal the old path
refused on i386 and printed as `0` on the two folding targets. The i386 `%g`
routine was replaced by a 1707-byte one (38 absolute 4-byte fixups) that formats
the value from its IEEE bits with a 64-limb working integer instead of scaling
by repeated multiplication, so subnormals (`1e-311`, `9.88131e-324`), the
half-to-even ties and both notation switches print exactly as the C lanes print
them. Fixtures `long_literal.sa` (8565-byte i386, folded on all three targets)
and `long_literal_runtime.sa` (9020-byte i386, every literal multiplied by a
variable so the image's own routine formats it); both oracles come from the C
lane. The i386 pins of the fixtures that carry the routine moved by the size
difference (`fp_show` 8434 -> 8560, `fp_expr` 9886 -> 10012, and so on) and no
other image changed; see
[the gate log](gate-logs/2026-12-03-r02-long-literals.md).

**Integer printing landed 2026-12-03.** An integer computed at run time is now
printed the way the C lanes print a number -- `printf("%g")` of its double value
-- on all three targets: the plain decimal digits below 1000000, and from
1000000 up six significant digits rounded to nearest with ties to even,
trailing zeros dropped and an `e+XX` exponent (`1000000` -> `1e+06`, `1234567`
-> `1.23457e+06`, `9999995` -> `1e+07`, `1234565` -> `1.23456e+06`, `1234575` ->
`1.23458e+06`, `-2147483648` -> `-2.14748e+09`). The routine that used to print
a signed decimal was replaced by one that does this: 319 bytes with 5 absolute
4-byte fixups on i386, 128 words on AArch64, 145 words on RV64IM. It takes the
magnitude as an unsigned word, so the most negative value needs no case of its
own on i386 and AArch64; RV64IM has neither a 32-bit unsigned compare nor
`SRLI` in the emulator, so there the one magnitude that is still negative after
the negate is folded onto 2147483647, which prints the same six digits. Both
paths share the 32-byte buffer at data + 0. The spelling was checked on 4111
values per target against a model that matches `printf(\"%g\", (double)i)`
exactly (the four powers of ten where the form changes, both ends of the 32-bit
range, the halfway cases, 4000 seeded values). Fixture `int_g_print.sa` is 8656
bytes on i386 (its run-time subtractions now use the x87 workspace) and 8308 on
AArch64/RV64IM; the oracle is the C lane, asserted in the gate. The `fp_int_width.sa` and `fp_int_width_store.sa` regressions pin the direct,
condition, scalar-hold/reassignment and eligible make-return/store cases against
the C oracle on all three targets. `fp_int_width_scope.sa` verifies that
bare-name/literal elements remain 32-bit, `fp_int_width_list.sa` checks the
guarded arithmetic-element widening, and `fp_int_width_call_give.sa` checks
the guarded call-mixed give widening against the C oracle on all three
targets. The
ELF64 images use the runtime-FP helper paths and run under `sxisaexec`. See
[the gate log](gate-logs/2026-12-08-r02-runtime-int-width.md).

**Integer literals of 2^31 or more landed 2026-12-04.** A literal the 32-bit
integer path cannot hold is a double value on all three targets, because the C
lanes keep every number as a double: `hold m = 3000000000` then `show m` prints
`3e+09`, `show 3000000000 * 2` prints `6e+09`, and `show 2147483648` prints the
same `2.14748e+09` as `show 2147483647`. The value is built from the literal's
own text and never passes through a 32-bit integer. Every constant over such
literals folds on all three targets -- an arithmetic expression, a comparison,
a `when`/`while` condition and a `&&`/`||` chain with `&&` binding tighter -- so
AArch64 and RV64IM, which have no x87 unit, answer them exactly as i386 does. A
condition or chain that also holds a name, a call or an index is a run-time
double, which i386 evaluates and the other two refuse by name. Fixtures
`big_literal.sa` (8366 bytes on all three targets, 30 output lines, every one a
constant) and `big_literal_runtime.sa` (8960 bytes on i386, 16 output lines: a
variable, a parameter, a list element, a `chr` argument and a condition), both
with the C lane as oracle; see
[the gate log](gate-logs/2026-12-04-r02-big-literals.md).

**A double is never a string or a struct field (same day).** A double and a
string are both 8-byte pairs and the name table records both kinds in one
place, so the tests that asked "is this a string value?" accepted either. Nine
programs that the C lanes refuse, or answer with a number, were compiled on
i386 and printed a wrong answer or exited 1 on a pointer into the frame: a
numeric struct field initialized from a decimal literal, from a double variable
or by assignment; a string struct field assigned a double variable; a double
variable passed to a `str` parameter, given by a `-> str` make or used as a
`concat` operand; and a variable re-declared across the two kinds in either
direction. Each is refused by name now, on all three targets, and pinned by one
negative control, so the refusal matrix is 105 -> 114. A struct field is one
32-bit word (or a (pointer, length) pair), so a double in one stays a refusal
rather than a truncated store.

**`numstr` landed 2026-12-04.** `numstr(<number>)` answers the `%g` spelling of
a number as a string value on i386/AArch64/RV64IM, exactly as the two full C
lanes do; the seed profile still has no `numstr`, so the oracle for the fixtures
is the gen2 lane. The result is an ordinary (pointer, length) pair, so every
whole-value string position accepts one: `show numstr(n)`, `hold s = numstr(n)`,
`s = numstr(n)`, `len(numstr(n))`, either `string_eq` argument, either `concat`
operand (nested ones included), a `str` argument, a `-> str` `give`, a string
struct field in its initializer or in an assignment, and the path of
`read_file` / `write_file`. The argument may be any integer expression -- a
literal, a variable, a list element, a call, `len(...)`, a parenthesised
expression. An integer is formatted by a text routine the image carries (311
bytes on i386, 136 words on AArch64, 608 bytes on RV64IM): the print routine's
algorithm with a different tail, which writes the digits and a newline into a
32-byte buffer the call site owns and answers the length in the accumulator with
the text pointer in the second register. It is placed with the other late
routines -- behind a jump, before the exit sequence, reached only by calls that
are patched once its address is final -- so no entry point moves, and it is
emitted only when the program names `numstr(` at all, so no other image changes.
A double argument (`numstr(1.5)`, `numstr(7 / 2)`, `numstr(q)`,
`numstr(3000000000)`, `numstr(f())` where `f` returns a double) goes through the
i386 dtoa routine, and the line it leaves in the shared work area is copied into
the site's own buffer at once, so a later `show <double>` cannot overwrite the
string; AArch64 and RV64IM refuse it by name. Seven programs are refused by
name on every target -- the call inside an expression, a string literal and a
string variable as its argument, a second argument, a `num` parameter, a
`-> num` `give` and a comparison operand -- so the refusal matrix is 114 -> 121,
and `numstr_double` joins `refuse_no_x87/` (6 -> 7), which only the two targets
without an x87 unit run. Fixtures `numstr.sa` (9289 bytes on all three targets,
49 output lines, cross-ISA data equality) and `numstr_dbl.sa` (9679 bytes on
i386, 17 output lines); see
[the gate log](gate-logs/2026-12-04-r02-numstr.md).

**A number as the second `concat` operand landed 2026-12-05.** The C lanes'
`sx_cat` macro converts only its second argument -- `_Generic((b), char*:
__sx_cat_text, const char*: __sx_cat_text, default: sx_numstr)(b)` -- so
`concat("x", n)` prints `x5` there and a number in the *first* position is a C
compile error (*incompatible type for argument 1 of 'sx_cat'*). native32 refused
both; it now accepts the second, in every position a `concat` is accepted: a
`show`, a `hold`, an assignment, either `string_eq` argument, `len(...)`, a
`-> str` `give`, a string struct field in its initializer and in an assignment,
and nested (`concat("a", concat("b", n))`). The operand may be any integer
expression -- a literal, a variable, a list element, a call, `len(...)`, a
comparison. A literal-only operand is folded to the `%g` text `sx_numstr` prints
at compile time, so no target needs a routine for it and the three agree by
construction (`concat("x", 1.5)` -> `x1.5`, `concat("x", 7 / 2)` -> `x3.5`,
`concat("x", 3000000000)` -> `x3e+09`, `concat("x", 0.1 + 0.2)` -> `x0.3`).
Anything else is the `numstr` site: a run-time integer goes through the same
text routine `numstr(n)` uses, and a double computed at run time needs the x87
unit and the dtoa routine, so i386 answers `concat("x", n + 1.5)` -> `x4.5` and
AArch64 and RV64IM refuse it by name (*"a double as a concat operand needs the
x87 unit; only i386 has a floating-point unit"*). A number in the first
position stays a refusal, with the diagnostic it had before, so the refusal
matrix stays 121 and `concat_num_double` joins `refuse_no_x87/` (8 -> 9).
Fixtures `concat_num.sa` (8649 bytes on all three targets, 7 output lines),
`concat_num_field.sa` (8778 bytes, 8 output lines) and
`concat_num_const.sa` (8545 bytes, 13 output lines), each with cross-ISA data
equality and a gen2 C-lane oracle; see
[the gate log](gate-logs/2026-12-05-r02-concat-number.md).

**String `+` landed 2026-12-05.** `+` joins two strings in the C lanes, and
native32 refused every such expression until this step: `s + "!"` was *string
variable 's' used as a number*, `hold s = "x" + "y"` was *only a string literal
may initialize a native32 string value*, `len("a" + "b")` was *len() expects a
string variable, string literal, chr(...), concat(...), numstr(...) or a `-> str`
call*, and `concat(left, right + "!")` was *concat arguments must be string
variables, string literals or chr(...) values*. A chain is now rewritten into
the `concat` calls it means -- left-associative, as the C lanes parse it -- and
lowered by the existing paths, so it is accepted in every position a `concat`
is accepted: `show`, `hold`, `=`, a `-> str` `give`, a `str` argument, a `str`
parameter of the two file builtins, either `string_eq` argument, `len(...)`, a
`concat` operand and a string struct field in its initializer and in an
assignment. An operand is a string literal, a string variable, a string struct
field, a whole `chr(...)`, `concat(...)` or `numstr(...)` call, a call of a
declared `-> str` make, or a parenthesised string expression; `native_aot` is
the oracle for the parenthesised forms, because gen2's parser refuses a string
inside parentheses (*unexpected '"' in a parenthesized expression*). A string
and a number stay a refusal on every target, as the C lanes refuse them: `s +
5`, `5 + s`, `s + n`, `n + s`, `s + "x" + n`, `s + (1 + 2)`, `s + 1.5`; so does
an indexed string (`s + s[0]`, which gen2 accepts as `ab97` and `native_aot`
refuses) and any other operator between two strings (`s - t`). The refusal
matrix is 121 -> 127 -- `refuse/strvalue.sa` and `refuse/concat_expression.sa`
became supported programs (`str_plus_hold.sa`, `str_plus_ctx.sa`) and the eight
`str_plus_*` refusals took their place -- and the `len` matrix is 16 -> 15,
`len_refuse/expression.sa` becoming `str_plus_len.sa`. Seven fixtures run on
all three targets with cross-ISA data equality: `str_plus.sa` (8350 bytes),
`str_plus_operands.sa` (8567), `str_plus_ctx.sa` (8416), `str_plus_field.sa`
(8305), `str_plus_hold.sa` (8254), `str_plus_len.sa` (8254) and
`str_plus_paren.sa` (8400). 897-pair sweep against the previous tool: 21
differences, the seven new fixtures on three targets and nothing else. See
[the gate log](gate-logs/2026-12-05-r02-string-plus.md).

**Whole string equality (2026-12-06).** A complete string `==` or `!=`
expression is rewritten to the existing bytewise `string_eq` operation on
all three targets. The operands may be literals, variables, string fields,
string-returning calls, `chr`, `concat`, `numstr`, parenthesised string values
or string `+` chains. Whole comparisons work in the numeric expression paths,
including `show`, `hold`, assignment, a `give`, and condition terms. This is
not general comparison-expression support: an unparenthesised comparison
embedded in a larger expression and floating-point expressions containing a
string comparison can still be refused. Mixed string/number comparisons remain refusals. Direct
`string_eq` now accepts a zero-argument string-returning function call as an
operand. `string_compare.sa` checks the slice against `native_aot` and runs on
all three ISAs; three additional mixed-type refusal fixtures protect the
boundary. See [the gate log](gate-logs/2026-12-06-r02-string-equality.md).

**Parenthesised string equality as an integer operand (2026-12-06).**
`(a == b) + 1`, `3 * (a != b)`, numeric arguments, indices and integer
struct-field assignments can use a parenthesised whole string comparison on
all three targets. The emitter compiles the comparison with the existing
`string_eq` routine and pushes its 0/1 result as one operand; grouping and
short-circuiting continue to use the existing paths. Mixed string/number
comparisons and adding a comparison result to a string remain refusals.
`string_compare_nested` and `string_compare_nested_body` use a `native_aot`
oracle and have been run on i386 and under the AArch64/RV64IM emulator.
This does not add floating-point lowering for `(a == b) + 1.5` or make every
unparenthesised combination legal. See [the gate log](gate-logs/2026-12-06-r02-nested-string-equality.md).

**Runtime-FP composites and double-valued indices landed 2026-12-19.** The
64-bit targets now map four text pages (`0x400000..0x404000`, data at
`0x404000`), so `fp_expr.sa` and `fp_cmp.sa` build on AArch64/RV64IM and their
images run under `sxisaexec` against the same C-lane oracles as i386 (i386
sizes unchanged: 10012 and 9346 bytes). A double-valued index (list read, list
assignment and string byte) lowers on every target: x87 `fistp` on i386,
`fcvtzs` on AArch64 and soft-float helper op 14 on RV64IM, truncated toward
zero with a negative index normalised from the end. `fp_double_index.sa` moved
out of `refuse_no_x87/` into the all-target runtime-FP set (nine controls ->
eight); `fp_list.sa`/`fp_list_grow.sa` (double-element lists) stay refused by
name on AArch64/RV64IM. Every reviewed AArch64/RV64IM golden was regenerated
for the new data base and all pinned i386 sizes are unchanged. See [the gate
log](gate-logs/2026-12-19-r02-fp-composites.md).

**Double-element lists landed 2026-12-21.** A list whose elements are doubles
gives every element an 8-byte (low, high) pair on all three targets: the
literal, `push`, growth past the first block (including the move to the list
heap), indexed store, aliases and recursive-frame locals all lower on i386
(x87), AArch64 and RV64IM. `emit_checked_index` kinds 5/6 compute the element
address with the eight-byte stride everywhere -- negated first for a descending
frame-local list, mirroring the i386 SIB scaling -- and the read/store copies
move both words through `w1`/`a1`. The RV64 growth routine now keeps the
element size across the allocator call (a 16 -> 32-byte frame, 16-byte aligned)
so a double list's move copies all of its bytes instead of four per element.
`fp_list.sa`/`fp_list_grow.sa` join the runtime-FP oracle on every target, the
eight `refuse_no_x87/` controls and `big_literal_runtime.sa` build and run
everywhere with their C-lane oracles, and the AArch64/RV64IM double-list
refusals are gone (`refuse/` stays 144; `refuse_no_x87/` goes from eight
refusals to eight positive controls). See [the gate log](gate-logs/2026-12-21-r02-double-lists.md).

**Double struct fields landed 2026-12-22.** A struct field can hold a double in
its initializer (`Point { 1.5, 2 }` or from a double variable), by assignment
(`p.x = 1.5`, where a field still on its one word upgrades to the 8-byte pair
and an integer after that converts to `(value, 0)` the way the C lanes do), in a
field read (`show p.x`, `p.x + p.y` through the runtime-FP path) and in the
whole-struct `show p`, which prints `p.x=1.5` beside the numeric fields. The
field's pair lives in its own slot the way a string field's pair does and the
name table records the double kind, so every read takes the runtime-FP path.
The three `struct_double_field*` controls moved out of `refuse/` (144 -> 141)
into the runtime-FP oracle with their gen2 C-lane `.want` files (`1.5`, `1.5`,
`1.5|2`), i386 sizes 8476 / 8476 / 8484, and the seed, gen2 and native C lanes
all agree. `len(<double>)`, `string_eq(<double>, ...)` and a string field
assigned a double stay named refusals: the C lanes' `sx_len`/`sx_eq` are type
errors on a double. See [the gate log](gate-logs/2026-12-22-r02-double-struct-fields.md).

**Nested and list struct fields landed 2026-12-22.** A struct field may hold
a nested struct value (`struct B { inner }` with `B { A { 2 } }` or
`inner: A { n: 3 }`, positional and named, top level and in a body) or a list
literal (`P { 1, [4, 5, 6] }`, `xs: [9, 10]`). The nested initializer runs
the same routine under the full `name.field` key, so chained reads
(`b.inner.n`, in arithmetic and in a `give`) resolve like any other field,
and a string field inside a nested value works too. A list field keeps its
fixed element block in fresh storage under `name.field`, so `p.xs[i]` and
`len(p.xs)` take the existing list paths. A decimal list element and an
empty list literal stay refused, `push(p.xs, ...)` needs a bare list name
exactly as the C lanes require, and `struct_nested` plus `struct_list_field`
answer the frozen `.want` on all six execution paths with reviewed
AArch64/RV64IM goldens and i386 pins 8555/8268. The refusal matrix is
141 -> 149: `refuse/struct_nested_value.sa` became a legal program and was
deleted (its form moved into `struct_nested.sa`), and nine refusals were
added -- whole-struct `show` of a nested or list field (pinned on the C
lanes too, same wording), nested/list field assignment, a chained field
assignment, a whole nested value in an expression, a struct variable as a
field value, an empty list field and `push` through a field. Whole struct
values, whole-struct assignment and struct-typed function returns remain
open. See [the gate log](gate-logs/2026-12-22-r02-struct-nested-list-fields.md).

**Struct calls landed 2026-12-23.** Field reads and list-element reads work
as call arguments (`add(b.n, 1)`, `add(p.a, 2)`, `add(b.m, p.a)`,
`add(p.xs[1], 5)`, `add(bb.inner.n, 3)` -- nested fields too) and a call
result assigns into a numeric field with a call, expression or name on the
right (`b.n = add(40, 2)`, `b.m = 6 + 1`, `b.m = c`), on all four
compilers and all three native32 targets. The fixture `struct_call` (i386
8284, reviewed AArch64/RV64IM goldens) answers the frozen `.want` on all
six execution paths; `native_aot` refuses a list-element argument in a
`hold` right-hand side, so the fixture keeps element reads inside `show`.
A struct variable in an arithmetic or argument expression now says
`struct variable 'b' cannot be used in an arithmetic expression; read a
field instead` instead of the wrong `unknown name 'b'`. The refusal
matrix is 149 -> 152: a whole struct passed as a call argument (seed-min
`call argument type mismatch`, native_aot `takes numbers`, gen2's C fails
to compile), a field read on a function result (seed-min `field selector
requires a struct`, native_aot `cannot access a field of a a number`,
gen2's C fails to compile -- no compiler gives a function result a struct
type, so `give A { ... }` stays unimplemented everywhere) and an element
write through a list field (`p.xs[0] = 9`: gen2 and seed-min accept it,
native_aot refuses it and native32 follows native_aot -- documented
divergence, not a shared refusal). See
[the gate log](gate-logs/2026-12-23-r02-struct-calls.md).

**Whole-list rebinding landed 2026-12-22.** An assignment to an existing list
name now works the way the C lanes' pointer copy does: `b = a` points b at a's
storage, so b and a are one shared list and a later push through either name
grows the same descriptor (a fixed source shares its element slots and
constant length), and `b = [..]` / `b = []` point b at a fresh growable
literal -- the list `hold b = [..]` would have declared -- inside a `make`
body as well as at top level. A read compiled before the rebinding keeps the
old storage, because the walk re-points the name table in source order. A
double list carries its kind through the assignment both ways, so `db = da`
shares da's eight-byte descriptor. The two pre-scans follow the new edges: the
growth pre-scan treats `b = a` as an alias, so a literal behind a grows when
pushed through b, and the double-kind fixed point retypes both names. A list
given a non-list value, a redeclaration and a `hold` that changes a scalar to
a list stay refused. `list_rebind.sa` (top level, body, fixed and growable
sources, empty literal; i386 8784 bytes, cross-ISA data compared) and
`list_rebind_double.sa` (runtime-FP oracle; i386 8824 bytes) answer the gen2
C lane on every target; the seed lane agrees too. See [the gate log](gate-logs/2026-12-22-r02-list-rebind.md).

**Still open.** Runtime-FP formatting and the pinned scalar evaluation/call
slice are supported on all three targets, but this is not general double parity.
Double-element lists, their growth/alias cases, double-valued indices and scalar
double struct fields are supported everywhere; other uncovered combinations
remain. The tested double-call shapes and the composite `fp_expr.sa`/
`fp_cmp.sa` programs are supported.
`len(<double>)` and `string_eq(<double>, ...)` remain named refusals (the C
lanes' `sx_len`/`sx_eq` are type errors on a double). The 2026-12-08 integer-width extension preserves the C lanes'
double result on all three targets for no-call scalar arithmetic used by direct
`show`/numeric conditions, scalar holds/reassignment, and eligible arithmetic-
only make results consumed by whole-call `show` or a top-level scalar store.
`fp_int_width.sa` and `fp_int_width_store.sa` check that subset against the C
oracle; `fp_int_width_scope.sa` pins bare-name/literal elements to the
existing 32-bit path; since 2026-12-28 guarded run-time arithmetic elements
widen the whole list to a double list on all three targets
(`fp_int_width_list.sa`), and guarded call-mixed gives (depth-0 numeric
calls that cannot re-enter the body) also preserve the double result
(`fp_int_width_call_give.sa`); in-body FP-operand sites, multi-call lines
and logic-chain conditions widen under the same re-entrancy guard
(`fp_int_width_body_calls.sa`); nested/grouped sites, call elements in
list literals and value-position logic chains widen too
(`fp_int_width_nested_calls.sa`); push-grown lists widen on a guarded
arithmetic or widened-call push, `push(...)` and element-assignment call
sites keep the double result kind, and a call-mixed `give` inside a plain
group publishes double (`fp_int_width_push.sa`); index consumption,
call-mixed gives nested in call arguments or indices, recursive/mutually
recursive first-operand sites and `exit(...)` contexts widen too
(`fp_int_width_index_calls.sa`, `fp_int_width_exit.sa`); a literal
prefix before a recursive call and a struct's direct list field widen
too (`fp_int_width_struct_list.sa`), while
bare-name/literal/comparison list elements and recursive sites behind a
pending operand that is neither a literal, a held literal, nor a parameter
passed back unchanged stay 32-bit. Whole-list rebinding re-kinds a list by
its new literal (`fp_int_width_rebind.sa`). Other
call-site forms and broader expression contexts remain open. The eight `refuse_no_x87/` controls build and run on every target as positive
double-list fixtures. A list larger than the
131072-element list-heap bound,
list parameters/results, a native32 collector and broader
end-to-end ISA parity remain open. Struct-typed returns are supported in
held form since 2027-01-01 (`struct_return.sa`): the giving side publishes
the field words into a shared area and the caller copies them out at once;
direct `mk(...).field` reads and struct fields holding a nested struct or
a list at the give remain refused. Struct copy (`hold q = r`) and
same-type struct assignment are supported since 2027-01-01; assignment
whose type has a list field remains a named refusal. Native file I/O reads files that fit the
separate 60 KiB concat/read heap; appending, directory listing and larger files
remain outside the subset. The 1 MiB `brk` grant is the distinct list heap. Do
not count emulator-only FP probes as compiler support.

The legacy seed/gen2 reference grammar does not accept a spaced `len (` call or
`len("literal")` directly inside an index. The six-way harness uses
`len_literals_common.sa` (ordinary call spacing and a held numeric index) for
that shared grammar, then separately executes the original native-only forms
on ARM64/RV64 and on i386 when the kernel supports IA32. Both compare with the
same independent `len_literals.want`; these native cases are not discarded or
claimed as new legacy frontend support.

**Fixed-list aliases and double-list frames (2026-12-06).** Fresh aliases of
fixed literal lists now share their source storage and length, including alias
chains and recursive locals, on all three ISAs. Reusing an existing name or
binding an alias whose inferred double kind disagrees with its source is
refused. On i386, both fixed and empty-origin frame-local double lists now
reserve the first element's two words correctly: previously its high word could
overwrite the preceding local or parameter. At that increment fixed-list
`push` was refused; the later growth increment implements it. See [the gate log](gate-logs/2026-12-06-r02-fixed-list-alias.md).

**Double-list alias kind propagation (2026-12-06).** On i386, a double written
through a fixed or empty-origin alias promotes the shared list and all aliases,
including sibling and long chains, to eight-byte elements. Scope-local kinds
remain separate. The inference now runs to a fixed point rather than stopping
after 64 rounds, and invalid extra call arguments do not keep it running.
AArch64 and RV64IM continue to refuse runtime double lists. List
arguments/results and whole-list rebinding remain unsupported. See
[the gate log](gate-logs/2026-12-06-r02-alias-kind-propagation.md).

**Literal list growth and local-list relocation (2026-12-06).** A nonempty
literal later pushed directly or through an alias now starts with a shared
growable descriptor; its elements are initialized in source order. Initial
capacity is 16; a full list moves to the bounded concat heap, including literals
longer than 16. The same applies to i386 double lists. Self-referencing list
initializers are refused. A frame-local growable list now uses ascending storage
both in its initial block and after relocation; formerly a seventeenth push
copied a descending block as if it were ascending and silently lost values.
The double descriptor is also kept clear of following local variables. Recursive
frames, aliases, two relocations and the 60-word frame boundary are tested.
The existing heap, frame and image-size limits still apply, and initializer
code size grows with the number of elements. C output may evaluate literal
element calls in a different order; the order fixture uses native AOT. See
[the gate log](gate-logs/2026-12-06-r02-list-growth-local.md).

**Process control: `arg_count`, `arg`, `getenv` (2026-12-08).** The three
process-surface builtins the C lanes already had now lower on i386, AArch64
and RV64IM: `arg_count()` answers the entry `argc`, `arg(i)` answers `argv[i]`
as an ordinary string value (a negative index or one past the end publishes
the shared empty cell, matching the C lanes' `""` for an absent argument), and
`getenv(name)` takes any string value, walks the environment pointer array and
publishes the bytes after `=` or the empty cell when the name is absent. The
entry stack pointer is captured into a hidden data word before anything is
pushed, and every target reads `argc`, the argv pointers and the envp array
back from that word rather than from the live stack pointer -- the defect this
slice closed: on RV64IM the second `arg(...)` of `string_eq(arg(0), arg(0))`
used to compute its base from a `sp` that still held the first argument's
pending value-stack pushes, walked into those words and dereferenced address 0
(`unmapped memory access at vaddr 0`); the same measurement loop also counted
from the index instead of zero, so a non-zero index would have published
index + length. An image that names none of the three allocates no capture
word, no empty cell and no concat heap, so every other image stays
byte-identical. On the ELF64 lanes `tools/sxisaexec.sa` builds the
kernel-style `[argc][argv...][NULL][envp...][NULL]` stack for the guest before
entry; i386 reads the real kernel stack. `run_command` and `spawn` landed
on all three targets the same day. Fixtures `process_arg.sa` and
`process_nest.sa` answer the same bytes on
the x86-64 lane, i386, AArch64 and RV64IM. See
[the gate log](gate-logs/2026-12-08-r02-process-control.md).
