# 2026-12-06 — fixed-list aliases and local double-list frames (R02)

## Scope

On i386, AArch64 and RV64IM a fresh `hold alias = xs` can bind a fixed
literal list, sharing its element slots and static length. Chains, indexed
mutation and recursive frame-local lists are supported. Empty-origin aliases
continue to share the length, pointer and capacity descriptor. Aliases cannot
reuse an existing name; a mismatch in inferred double element kind between
source and alias is refused rather than producing an incorrectly laid-out list.
At this increment inference propagated source to alias, not backward. A later
[follow-up](2026-12-06-r02-alias-kind-propagation.md) implements the backward
propagation. A subsequent [increment](2026-12-06-r02-list-growth-local.md)
implements bounded literal-list growth; general rebinding remains open.

Separately, i386 frame-local fixed and empty-origin double lists now reserve two
words for their first element, preventing its high word from overwriting a
previous local or parameter. Both the element area and descriptor are counted
against the 60-word frame limit.

## Evidence

* `list_fixed_alias.sa` covers integer aliases, mutations, dynamic indexes,
  chains and recursive locals. Its native AOT, seed-min C and gen2 C outputs
  agree; the ISA gate pins deterministic builds, shared data, an 8272-byte
  i386 image and execution on all three targets.
* `refuse_no_x87/list_fixed_alias_double.sa` covers fixed double aliases,
  local and recursive fixed and growable double lists, and prior local and
  parameter preservation. i386 output matches native AOT and gen2 C; AArch64
  and RV64IM refuse it because they lack runtime double support.
* `fp_fixed_frame_cap.sa` verifies 30 double elements at the exact 60-word
  frame limit; the 31-element overflow fixture is refused. Seven alias
  negative controls cover fixed push, collisions and mismatched double kinds.
  The general refusal matrix is now 141; the no-x87 matrix is 16.
* Before the double-frame correction, 930 pre-existing fixture/ISA compile
  pairs had identical exit status, stdout, diagnostics and ELF bytes against
  the previous compiler. This was a compile sweep, not execution of all images.
* `./sx target test-native32 test-native-arm64 test-native-riscv64` passed
  after all changes, including the earlier nested string-comparison increment.
  Two C compiler warnings on oversized floating literals were emitted by the
  pre-existing literal tests. Full guarded CI and all remaining language work
  were not run or completed.

* After the toolkit parity gate was added, the driver entry was rebuilt and
  the source/entry checksum manifest updated. `sha256sum -c bootstrap/sx.sha256`,
  `./sx verify-entry`, and `./sx target test-doc-claims` passed. An earlier
  doc-claims attempt failed because the entry was stale; rebuilding resolved it.
* `./sx target test-stdlib-next` subsequently passed with the new toolkit
  fixture on seed-min C, gen2 C and x86-64 native AOT. An earlier attempt had
  timed out; this later result is the complete local target, not guarded CI.
