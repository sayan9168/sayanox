# R02 — wide struct returns (2027-01-01)

Scope on `main` after PR #200 (`7c8be172d592b8fda7626c91ba9fc8ed43009dfd`
merge); gates run locally before this log was committed.

## Findings

* A struct-returning make over 6 fields refused in native32 ("a
  struct-returning make supports at most 6 fields in v1") while the C
  lanes accept 7, 8, 12 and 13 fields alike. The cap came from the
  result packing: the field-kind mask (2 bits per field) shared
  `fn_retstr` with the type index at stride 4096, leaving 12 bits =
  6 fields.
* Non-return wide values already worked: a 12-field literal, copy and
  field assignment matched the C lane before the fix, so only the
  return packing needed widening.

## Probes (observed)

* After the fix: 7 numeric fields, 8 mixed-kind fields, 12 numeric
  fields and 12 all-double fields all match the C lane (mixed kinds at
  every position, in-body consumption included).
* 13 fields refuse by name (the packing's 24-bit mask limit); the C
  lane accepts -- a documented refusal divergence beyond the cap.
* Existing struct fixtures are byte-identical: `struct_return` 8826,
  `struct_copy` 8603, `struct_copy_return` 8404 (the packing is
  compile-time only).

## Changes

* `tools/native32.sa`: the struct-return packing stride widens
  4096 -> 16777216 (24-bit mask) at both pack sites and all three
  decode sites; the header cap lifts 6 -> 12 fields with the refusal
  message updated to match.
* Fixtures: new `struct_return_wide` (i386 8865; arm64 22868,
  rv64 25256) covers 7 numeric fields, 12 mixed-kind fields and an
  in-body consumer; new refusal
  `refuse/struct_return_too_many_fields`; refusal matrix 157 -> 158
  (the sxaudit p6 pin moved with it).

## Gates (local)

* `test-native32`, `test-native-arm64`, `test-native-riscv64` — PASS.
* `test-sxisaexec`, `test-fn-budget`, `test-doc-claims`, `verify-entry`
  — run with the docs/manifest refresh in this slice.
* Refusal matrix 158; census 1,275 `.sa` / 9,632,390 B with this slice
  staged (rebased onto PR #202).
