# R02 — struct returns past twelve fields (2027-01-01)

Scope on `main` after PR #208 (`533ad3e` merge) with PR #205 still
open; gates run locally before this log was committed.

## Findings

* A struct-returning make over 12 fields refused in native32
  ("a struct-returning make supports at most 12 fields in v1")
  where the C lanes accept 13, 16 and 17 fields alike. The limit
  was the kind-mask packing in `fn_retstr`: 2 bits per field in a
  24-bit mask under a 2^24 type stride.

## Probes (observed)

* Matching the C lane after the fix: 13 and 16 numeric fields,
  16 mixed-kind fields (numeric, string and double at every
  position class, consumed at the top level and re-wrapped by
  another struct-returning make).
* Refused by name, as a documented divergence past the packing
  limit: 17 fields. The shared return area holds 160 bytes;
  sixteen all-pair fields need 128, so the area needs no growth
  until the cap passes 20.

## Changes

* `tools/native32.sa`: the packing stride widens from 2^24 to
  2^32 (32-bit mask, cap 16 fields) at both pack sites (the
  header lift and the scan) and all five decode sites, and the
  header refusal names the 16-field limit. The packing is
  compile-time only: existing struct-return fixture images are
  byte-identical.
* Fixtures: new `struct_return_wide16` (i386 8977; arm64 22868,
  rv64 25256), gen2-oracle checked.
  `refuse/struct_return_too_many_fields` pinned 13 fields, legal
  now; it pins 17 fields instead, so the refusal matrix stays
  159.

## Gates (local)

* `test-native32` — run with this slice.
* `test-doc-claims`, `verify-entry` — run with the docs/manifest
  refresh in this slice.
* Refusal matrix 159; census 1,320 `.sa` / 9,858,313 B with this slice
  staged (rebased onto PR #210).
