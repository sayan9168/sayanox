# Sayanox vNext — Repository Audit & Status (Phase 1)

> **The entry points named in this file do not exist.** There is no `make stage2` <!-- historical-command -->
> target, and no `selfhost/bootstrap_production.sh`,
> `bootstrap_full_selfhost.sh` or `bootstrap_full_language_selfhost.sh`. The
> placeholder scaffolding those documents leaned on — `selfhost/stage2_template.c`,
> `selfhost/stage2_src/`, `selfhost/sxc_full.c`, `selfhost/sxc_full_minimal.c`,
> `selfhost/restore_stage2.sh`, `selfhost/restore_stage2_template.sh`,
> `selfhost/restore_sxc.sh`, `selfhost/restore_sxc_full.sh` and the `selfhost/sx`
> CLI wrapper — was **deleted on 2026-10-21**, so it cannot pretend to be one.
> The supported path is
> `./sx ci` (or `./sx target doctor true-selfhost gen3 native-test`);
> `docs/FULL_LANGUAGE_SELFHOST.md` says what actually runs and
> `./sx target test-doc-claims` keeps this banner honest.

## Historical record — not the current supported milestone

The dated descriptions below retain superseded architecture and commands.
Published-language v1 C-output self-hosting and the Sayanox-core migration
were accepted at the checkpoints in [STATUS](STATUS.md); the current R07
worktree separately documents three Python support exceptions. Use
[COMPLETE](COMPLETE.md) and [BOOTSTRAP_ROADMAP](BOOTSTRAP_ROADMAP.md) for current
instructions; historical missing-feature descriptions below are not new blockers.

<!-- historical-commands:start -->

Date: 2026-09-25. This was a point-in-time audit of the repository at that
commit. **It is historical, not the current status:** the compiler, native
backend, tests and CI have since changed substantially. Use
[`STATUS.md`](STATUS.md) for the current verified feature matrix and
[`COMPLETE.md`](COMPLETE.md) for the current milestone. The audit below is
kept only as a record of the earlier vNext plan.

## Current architecture (as found)

| Component | File(s) | Reality |
|---|---|---|
| Seed compiler ("sxc_full") | `selfhost/sxc_full.c` (30 lines) | Minimal C subset compiler: only `hold x = NUMBER`, `show NAME`, `show "string"`. It does **not** contain `sx_chr` or any of the runtime helpers the scripts grep for. |
| Pure-Sayanox mini compiler | `selfhost/compiler_min.sa` (350 lines) | Hand-written `.sa` scanner/codegen for the same tiny subset. Uses builtins `arg_count arg read_file len sx_index chr concat str write_file show hold when while give`. |
| Larger .sa compiler sources | `selfhost/compiler.sa lexer.sa parser.sa codegen.sa ...` | Written against a **richer builtin set that no binary in this repo implements** (`list_get push string_len make`). They are not wired into any build/test path. |
| Native AOT | `selfhost/native_aot.c` (90 lines) | Linux x86-64 ELF emitter, but it **interprets** `.sa` at compile time and emits the output bytes as a static `write()` blob. Supports `hold/show/when/while` on integers only. No functions, lists, strings-as-values, calls. |
| Runtime | `selfhost/rc_runtime.h` | Tiny refcounted-string header (`sx_rc_new/retain/release/concat`). Not linked from any working pipeline; most generated C uses plain doubles/puts. |
| CLI | `selfhost/sx` (bash, deleted 2026-10-21), `tools/sxpkg.sh` (deleted 2026-10-22), `tools/sayanox-lsp.sh` | Bash wrappers around nonexistent binaries in most paths. The package tool is one Sayanox binary now (`tools/sxpkg`). |
| CI | `.github/workflows/ci.yml` | Contains `|| echo "skip"` soft-failures everywhere; pure-gen2 step is optional and its script fakes Gen2 (see below). |

## Working features (verified)

- `cc -O2 selfhost/sxc_full.c` compiles; seed compiles `hold x = 42 / show x` to C that prints 42.
- `make subset` passes (`SUBSET-SELFHOST-OK`) — but only the smoke part runs; the gen1 path is skipped because the seed lacks `sx_chr`.
- `native_aot` produces a runnable ELF for integer examples (`examples/native_hello.sa` → prints 42).
- `rc_runtime_stress.c` builds and prints `gc-rc-ok` (`make gc-test` passes).

## Fake / broken things found (must be fixed)

1. **[FIXED 2026-09-29] Fake Gen2**: `bootstrap_true_pure_gen2.sh` did
   `cp selfhost/gen1.c selfhost/gen2.c` and then printed `TRUE-PURE-GEN2-OK`.
   That script is deleted. `selfhost/bootstrap_gen2.sh` (used by
   `make gen2`/`make pure-gen2` and CI) builds the chain
   seed → gen1 → boot → boot2 without copying a translation unit and checks
   `boot.c == boot2.c` with `cmp`. The chain is honest but partial: see
   `docs/STATUS.md`, section "GEN2 limits".
2. **Seed too weak**: `sxc_full.c` cannot compile `compiler_min.sa`
   (no `arg_count/read_file/len/index/chr/str/write_file`, no expressions,
   no `give`, no blocks). Therefore no genuine generation chain exists today.
3. **CI dishonesty**: `make native-test || echo "native skip"`,
   `make gc-test || echo "rc skip"`, pure-gen2 guarded by greps that can
   never pass, and `restore_sxc_full.sh` references missing files
   (`install_sxc_full.py`, split parts) and falls back silently.
4. **Dead/duplicated artifacts**: dozens of base64/gz/hex chunk directories
   (`codegen_a.b64`, `stage2_blob/`, `native_src/n*.b64`, `sxc_full_lines/`,
   `sxc_out_c/`, ...) restoring files that already exist in plaintext;
   ~60 stage docs describing abandoned architectures.
5. **Docs overclaim**: `README.md` says "make stage2 / make sx" — neither
   target exists in the Makefile. `docs/STATUS.md` claims markers that the
   scripts fake. `gc()` is documented honestly as non-collecting, good,
   but several examples still call it expecting collection.
6. **No conformance suite, no std library, no formatter, no test runner,
   no project tooling** despite docs mentioning them.

## Bootstrap dependencies (actual)

- clang/gcc only to build the seed `sxc_full` and each generated C file.
- Everything above the seed must come from Sayanox-compiled compilers.

## Recommended implementation order (adopted)

1. Phase 1: this audit (`docs/VNEXT_STATUS.md`).
2. Phase 2: real seed compiler `selfhost/seed/sxc_seed.c` (C bootstrap only)
   supporting the full language subset needed to compile a real compiler
   written in Sayanox; genuine Gen1.
3. Phase 3: pure `compiler_min.sa` (Sayanox compiler in Sayanox) + true
   Gen2/Gen3 reproducibility tests (byte-diff + behavioral diff), removing
   the `cp gen1.c gen2.c` fake.
4. Phase 4: scanner/indexing/runtime helpers regression tests.
5. Phase 5-6: language core + type-checked frontend (`src/frontend`) with
   precise diagnostics (file:line:col, category, snippet, caret).
6. Phase 7: module system with cycle detection.
7. Phase 8: memory/ownership runtime + leak/double-release/stress tests.
8. Phase 9: backend-independent IR + textual dump.
9. Phase 10: honest native backend (real compilation, clear diagnostics).
10. Phase 11-13: stdlib, unified CLI (`sayanox`), manifest, formatter, test runner.
11. Phase 14: editor/tooling notes.
12. Phase 15: honest CI (no `|| echo skip`).
13. Phase 16: documentation rewrite + release prep.

<!-- historical-commands:end -->
