# 2026-12-06 — whole string equality (R02, native32)

## Implementation

A whole `a == b` or `a != b` string comparison is rewritten to the existing
bytewise `string_eq` operation on i386, AArch64 and RV64IM. Operands are
classified with the existing string-`+` classifier, and chains are lowered to
`concat`. The rewrite requires two complete string operands and preserves
mixed-type refusals; it does not rewrite a prefix of a larger expression.
Logical condition terms can reach the same lowering after short-circuit
splitting. Numeric equality and indexed string bytes retain their existing
path.

This exposed an existing `string_eq` bug: `string_eq(word(), word())` could
recognise zero-argument string calls in its parser but treated each three-token
call as a variable in its emitter. It now emits a valid zero-argument string
call through the existing call path, without treating malformed empty calls as
valid functions.

## Evidence

* `string_compare.sa` and `.want`: equal and unequal strings, empty strings,
  independently allocated equal strings, string `+`, parenthesised values,
  `chr`, calls (including no-argument calls), function-body `give`, assignment,
  conditions and numeric comparison controls. `native_aot` independently
  checks the complete oracle; it is used because gen2 rejects the string `+`
  comparison and parenthesised string forms. A reduced probe without those
  forms matched gen2 and `native_aot` locally. A separate string-field
  equality probe matched `native_aot` on all three targets.
* `test-native32`, `test-native-arm64` and `test-native-riscv64` passed locally.
  The gate checks deterministic images, a pinned 8425-byte i386 image,
  cross-ISA data equality and the independent oracle on all three targets.
* Three new refusal fixtures cover string/number comparison in both orders and
  a mixed string/number `+` operand; the main refusal matrix is 127 → 130.
* `test-doc-claims` passed. `test-fn-budget` first failed because a clean
  checkout lacked `tools/emit_to_ir`; after `./sx tool emit_to_ir` it passed.
  These are local runs, not a complete guarded CI run.

## Remaining boundary

The rewrite covers a complete comparison, not an arbitrary comparison inside
another arithmetic expression: `(a == b) + 1` remains a refusal. The
statement-level classifier can also reject some larger expressions before the
numeric emitter sees them. Other R02 gaps, including runtime doubles on
AArch64/RV64IM, 32-bit integer overflow, broader runtime APIs, bounded
allocation and garbage collection, remain open. This increment does not claim
full native parity.
