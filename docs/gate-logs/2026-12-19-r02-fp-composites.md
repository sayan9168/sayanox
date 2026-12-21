# R02 gate log — runtime-FP composites and double-valued indices on AArch64/RV64IM (2026-12-19)

## What landed

1. **Four text pages on the 64-bit targets.** `tools/native32.sa` now maps
   `0x400000..0x404000` as the ELF64 code region with the writable data
   segment at `0x404000` (`dva_of`, `dva_of_arch`, the finalisation `dva`, the
   nine direct `4202496` bases, the `elf64_em` program headers/helper offsets
   and padding, and the size check `code_room`). i386 keeps two text pages at
   `0x08048000`/data `0x0804A000` and the `8192 - 116` budget unchanged. The
   image still ends at `0x404000 + 126976 = 0x423000`, inside the emulator
   window `0x400000..0x424000` (36 pages), so `tools/sxisaexec.sa` needed no
   change.
2. **Double-valued indices lower on every target.** The `arch != 0` refusal in
   `emit_index_expression` is gone: a double index (list read, list assignment,
   string byte) is evaluated as a pair and truncated toward zero — x87 `fistp`
   on i386, `fcvtzs` on AArch64, soft-float helper op 14 on RV64IM — with a
   negative index normalised from the end by the existing integer path.
   The truncation machinery (`fp_trunc_pair_to_int`) already had all three
   backends; only the index-context gate was missing.
3. **Gate flips.** `fp_expr.sa` and `fp_cmp.sa` now build and run on
   AArch64/RV64IM through `xc_runtime_fp_oracle` (deterministic image,
   `xc_runtime_fp_header`, C-lane oracle, emulated run vs `.want`); i386 keeps
   its size pins. `fp_list.sa`/`fp_list_grow.sa` (double-element lists) stay
   refused by name on the ELF64 targets. `fp_double_index.sa` moved from
   `refuse_no_x87/` to the all-target runtime-FP set (`rfp_names`), so
   `refuse_no_x87/` is **nine -> eight** controls (`xc_refusals` pin and the
   sxaudit `p7` pin updated; sxaudit `p2`/`show` and the NATIVE32.md phrase
   updated in step with them).
4. **Shared ELF64 size pins split per architecture** (they were arch-equal
   only while ELF64 data sat at file offset 8192): `fp_int_width` 14676/17064
   -> 22868/25256, `fp_int_width_store` same, `int_g_print` same,
   `fp_int_width_scope` 8252 -> 16444 (i386 keeps 8252), `big_literal` 8366 ->
   16558, `numstr` 9289 -> 17481. `xc_data`/`xc_header`/`xc_runtime_fp_header`
   now derive the writable-segment offset/base from the ELF class
   (`xc_data_off`, data vaddr `4210688`, helper offset `16384 + data_mem +
   1052672`).
5. **All98 reviewed AArch64/RV64IM goldens regenerated** — every image exactly
   `old + 8192` bytes (deterministic double-build checked per file); the six
   budget goldens (`plain`, `plain_twin`, `locals_exact`, `list_grow_fixed`,
   `chain3`, `strings_sixty`) were refreshed to current builds and executed
   under `sxisaexec` against their frozen `.want` (the three runtime-width
   goldens had been stale since before the helper segment existed; only their
   output is gated, not their bytes).

## Verification (all exit 0 on this state)

| Gate | Result |
| --- | --- |
| `./sx target test-native32` | green — i386 size pins 10012 / 9346 / 8992 / 9072 unchanged; refusal matrix 144 + `refuse_no_x87/` **8**; i386 builds of all eight controls; `fp_double_index` via the runtime-FP oracle |
| `./sx target test-native-arm64` | green — all goldens byte-match; `fp_expr`/`fp_cmp` build + header + C-lane + emulated-run oracles; split size pins; `xc_data` i386-vs-arm64 cross-ISA compare with per-class offsets |
| `./sx target test-native-riscv64` | green — same, including the soft-float helper layout (op-14 index) |
| `./sx target test-sxisaexec` | green — `SXISAEXEC-PARITY-OK`, six-way rows incl. the budget goldens and `http_get` |
| `./sx target test-fn-budget` | green — 12 accepted fixtures on three ISAs, ELF64 helper-load headers validated |
| `./sx target test-trust-anchor` | green — sxaudit boundary pins (`144/8`, NATIVE32 phrase, STATUS row) |
| `./sx target test-doc-claims` | green (after `git add`, the stdlib inventory reads the staged index) |

## Direct spot checks

- `fp_expr` arm64 22868 B / riscv64 25256 B, output == `fp_expr.want` (39 lines).
- `fp_cmp` arm64 / riscv64, output == `fp_cmp.want` (includes the `xs[1.5]`,
  `xs[0 - 1.5]` and `s[1.5]` index forms).
- `fp_double_index` arm64 / riscv64, output == `.want` (9 lines: `20 30 10 30
  20 99 30 98 99`).
- i386 images for `fp_expr`/`fp_cmp`/`fp_list`/`fp_list_grow` byte-size pinned
  values unchanged (10012 / 9346 / 8992 / 9072).
