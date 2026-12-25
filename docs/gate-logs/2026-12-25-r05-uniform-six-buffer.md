# R05 uniform six-buffer LSP coverage (2026-12-25)

## What changed

`tools/sayanox_lsp.sa` kept a six-slot open-document table but only four-slot
request coverage: the `textDocument/references` and `workspace/symbol`
dispatch cascades scanned `txt0`–`txt3` directly, and the shared helpers
`open_or_disk`, `ws_find_top_decl`, `source_for_uri`, `ws_find_struct_field`,
`lsp_infer_type`, `use_uri_on_line` and `module_uri_on_line` accepted only
four overlays (a helper cannot capture the globals in this dialect, so the
table is passed explicitly). Declarations living in the fifth or sixth open
buffer were therefore invisible to those paths unless the workspace disk
index happened to serve the same URI from a stale file.

The fix extends all seven helper signatures to six overlays
(`u4, t4, u5, t5`, or `u4, u5` for the URI-only helpers), adds the slot-4 and
slot-5 arms inside `open_or_disk`, `source_for_uri` and `ws_find_top_decl`
(including its workspace-manifest exclusion list), and adds the `txt4`/`txt5`
arms to the references and workspace/symbol cascades in the framing loop.
`completion_items`, `hover_typed`, `definition_typed` and `sig_help_ws`
already carried six overlays and now pass all six through instead of four.
Rename already scanned six slots and is unchanged. No helper retains a
four-overlay signature.

## Evidence

- New framed session 9 in `tools/sxlsp_probe.sa` (`run_probe_part5`, wired
  into the `probe` subcommand after part 4): six documents are opened that
  exist only as open buffers (no file is written for `cap5.sa`/`cap6.sa`), an
  origin document in slot 0 mentions `f5`, `f6` and `Vec6` without declaring
  them, and twelve facts assert answers sourced from slot 4 (`cap5.sa`) and
  slot 5 (`cap6.sa`):
  - slot-5 hover resolves across open buffers (`defined in cap5.sa`)
  - slot-5 / slot-6 definition jumps to `cap5.sa` / `cap6.sa`
  - slot-5 signature help resolves across open buffers
  - slot-5 / slot-6 references span the open documents (range-pinned to the
    `show f5(1)` / `show f6(1)` occurrences in the fifth/sixth buffers, a
    shape no other reply in the session produces)
  - slot-6 struct-field hover resolves across open buffers (`Vec6.x: num`,
    defined in `cap6.sa`) — exercises `lsp_infer_type` → `ws_find_struct_field`
    → `source_for_uri` on the sixth overlay
  - slot-5 / slot-6 workspace symbol finds `f5` / `f6`
  - slot-5 / slot-6 completion offers `f5` / `f6` through `use` imports —
    exercises `open_or_disk` on both new overlays (the files are not on disk)
- `tools/sxlsp_gate_lib.sa` expected-stdout contract extended with the twelve
  new fact labels (49 → 61 facts); the `sx` entry was rebuilt from
  `tools/sxbuild.sa` with the pinned anchor and the two changed pins in
  `bootstrap/sx.sha256` refreshed (`sx`, `tools/sxlsp_gate_lib.sa`), after
  which `./sx verify-entry` passes.

## Gates

```sh
./sx target test-lsp          # includes the 12 new slot-5/slot-6 facts
./sx target test-lsp-robust test-lsp-budget
./sx verify-entry
```

All pass. R05 remains open for workspace-wide diagnostic push,
compiler-grade incremental re-parse, edit merging beyond the sequential
rule, and project-scale indexing/invalidation; uniform six-buffer coverage
itself is closed.

## Negative control

Against the pre-fix server the same session fails: slot-4/slot-5 arms absent
means hover/definition/signature-help fall back to local/workspace answers
(empty index here), references miss the `cap5.sa`/`cap6.sa` ranges, the
struct-field hover answers the generic document blurb, and completion offers
only builtins because `open_or_disk` cannot serve the imported buffers. The
probe was developed against exactly this failure shape (first run stopped at
the struct-field fact with the generic blurb) before the quoting of the
origin document's `use` lines was corrected.
