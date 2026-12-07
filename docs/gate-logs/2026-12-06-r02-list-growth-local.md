# 2026-12-06 — local growable-list relocation and literal-list growth (R02)

## Scope

Frame-local growable list elements now ascend in both the initial frame block
and relocated heap blocks. Previously the initial elements descended in memory
but the heap copy and later accesses used incompatible directions: after push
17, `[11, 22, ...]` read back as `[11, 0, ...]` on each of the three targets.
The i386 local double-list descriptor's last word also overlapped the next local
variable, now corrected. Aliases share the descriptor, and recursive calls use
separate frame blocks.

Literal lists which are later pushed directly or through an alias are emitted
as descriptor-backed lists, initialized in source order through checked appends.
The existing bounded allocator handles their growth, including literals longer
than 16 elements. Lists not pushed retain their fixed layout. Self-referencing
initializers are refused; initializer code size grows with element count, so the
existing two-page code limit can refuse larger programs. The allocator's heap
cap and 60-word frame budget still apply. i386 supports double lists; AArch64
and RV64IM refuse runtime doubles by name. Whole-list rebinding, list arguments
and results and other R02 work remain open.

## Evidence

* `list_grow_local` checks two local lists, aliases, mutation, recursive frames,
  two relocations, earlier and later values, and surrounding locals; output
  matches native AOT, seed-min C and gen2 C on i386 and emulated AArch64/RV64IM.
* `fp_grow_local` checks corresponding double elements and recursive frames;
  `fp_grow_frame_cap` exercises exactly 60 frame words after a relocation.
  Their i386 output matches gen2 C, and the first also matches native AOT.
  `fp_grow_frame_overflow` is refused. Both positive double fixtures are
  refused on AArch64/RV64IM.
* `list_literal_grow` and `list_literal_grow_long` cover literal and alias
  pushes, computed values, growth beyond 16, recursion and initialization of
  an 18-element literal; `list_literal_grow_reset` checks repeated declarations
  in a loop. Gen2 C and native AOT agree with all three ISAs.
  `list_literal_grow_order` verifies once-only left-to-right evaluation against
  native AOT. The C generators on this host evaluate those C function arguments
  right-to-left, so they are not used as that fixture's order oracle.
  `fp_literal_grow` matches native AOT and gen2 C on i386, and is refused on the
  other two targets. A self-referencing initializer is refused on all three.
* The old fixed-push refusal became supported. The refusal matrix is 141, and
  the no-x87 matrix is 21. All three complete native ISA gates passed after the
  changes; pre-existing oversized C literal tests emitted two overflow warnings.
* A pre/post compile sweep of 963 existing fixture/ISA pairs found five changed
  images, all from the intended frame-local growable layout (three ISA images
  for `list_grow_extra` and two i386 double-list programs). The other 958 pairs
  had identical status, output, diagnostics and image bytes. This was a compile
  sweep, not execution of all 958 images. Full guarded CI was not run.
* `test-doc-claims`, `test-fn-budget`, the `bootstrap/sx.sha256` manifest,
  `sx verify-entry` and `git diff --check` also passed locally.
