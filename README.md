<div align="center">

<img src="assets/sayanox-logo-256.png" alt="Sayanox" width="120" height="120" />

# Sayanox

### A completely original systems programming language with its own self-hosting compiler

**File extension: `.sa`** · Bootstrap written in Sayanox itself · Native AOT (x86-64 Linux)

[![License: MIT OR Sayanox](https://img.shields.io/badge/License-MIT%20OR%20Sayanox-blue.svg)](LICENSE)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25321257.svg)](https://doi.org/10.5281/zenodo.25321257)
[![Language](https://img.shields.io/badge/Language-Sayanox-blue)](https://github.com/sayan9168/sayanox)
[![CI](https://github.com/sayan9168/sayanox/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/sayan9168/sayanox/actions/workflows/ci.yml)
[![full-bootstrap](https://github.com/sayan9168/sayanox/actions/workflows/full-bootstrap.yml/badge.svg?branch=main)](https://github.com/sayan9168/sayanox/actions/workflows/full-bootstrap.yml)
[![Status](https://img.shields.io/badge/Status-Active%20Development-orange)](docs/STATUS.md)

</div>

> Sayanox is designed to be **easy to read**, **easy to write**, and **powerful enough** for real systems work.  
> The compiler, tools, and most examples are written in Sayanox.

**Build/test operations use the native Sayanox driver, `./sx target <name>`**, and the gate is named
next to the claim. What is finished is in [Done](#done--and-the-gate-that-proves-it);
what is not is in [Remaining](#remaining--and-where-the-build-refuses-to-claim-it).
Nothing is listed as done unless a target proves it on a clean tree.

---

## Why Sayanox?

Most new languages are either:
- Too academic, or
- Thin wrappers around existing runtimes.

Sayanox aims for a clean middle ground:

- Simple, readable syntax
- Strong focus on **self-hosting** (the compiler is written in itself)
- Native code generation (AOT)
- Built-in tools: formatter + package manager written in Sayanox
- Educational + practical at the same time

---

## Sayanox build driver — Makefile removed

`Makefile` has been deleted, not renamed or wrapped. Use the native Sayanox
entry `./sx` from the repository root (Linux x86-64):

```sh
sha256sum -c bootstrap/sx.sha256
./sx doctor
./sx verify-entry
./sx target test-ported test-ported-more test-memory
./sx target test-driver
./sx migration  # 243 / 243 registered target names implemented
```

**All 243 registered target names are implemented in Sayanox: 236 frozen
original names plus seven added after the migration checkpoint.** Unknown targets
fail with exit 2, with no fallback. `./sx ci` runs the complete original
minimum-selfhost, gen3 and native acceptance chain; target registration alone
is not proof of acceptance. See the migration ledger for measured results.

`sx` is an intentionally checked-in generated executable, not a shell script.
The generated entry and pinned native compiler anchor are explicit binary trust
inputs. The maintained compiler/build/runtime/library core is Sayanox, with
three reviewed R07 Python support exceptions: two test-only oracle generators
and one Linux IPv4 socket relay. The final C seed and Makefile are retired.
Source retirement and guarded acceptance are recorded separately in the
migration report. Self-reproduction is not independent trust proof.
See [entry provenance and independent rebuild](bootstrap/README.md) and
[migration implementation and remaining obligations](docs/MAKEFILE_MIGRATION.md).

## Quick Start

```sh
git clone https://github.com/sayan9168/sayanox.git
cd sayanox
sha256sum -c bootstrap/sx.sha256
./sx target doctor gen2
./sx target native
./selfhost/native_aot examples/hello.sa hello
./hello
```

Missing compilers are bootstrapped by the Sayanox driver. `gen2` explicitly
rebuilds the seed/compiler chain; native tool builds install atomically.
`./sx target clean` removes disposable build outputs but preserves `./sx`, so
cleaning does not remove the entry needed to rebuild.

### Compile via C

```sh
./sx target gen2
./selfhost/gen2 examples/hello.sa hello.c
cc -o hello hello.c
./hello
```

### Teach or fine-tune another AI on Sayanox

The [Sayanox AI Teaching & Training Kit](ai-training/README.md) provides an injectable expert prompt, source-tagged RAG, English/বাংলা/Banglish SFT data, LoRA/QLoRA and provider exports, tokenizer material, SHA-256 provenance, and executable baseline-vs-fine-tuned evaluation:

```sh
./sx tool sxai
./tools/sxai validate
./tools/sxai export ai-training/dist
./sx target test-sxai
```

The seed kit specializes an existing code model; it does not claim trained weights or from-scratch foundation-model training. Held-out evaluation answers never enter training/context exports.

## CI/CD

| Workflow | Current behavior |
|---|---|
| [CI](.github/workflows/ci.yml) | Checks the entry/source pins and runs migrated suites; a separate mandatory full-acceptance job rejects incomplete migration or published-language v1 coverage |
| [full-bootstrap](.github/workflows/full-bootstrap.yml) | Clean source-to-native-entry reconstruction, followed by the full-acceptance blocker |
| [release](.github/workflows/release.yml) | Entry verification and full acceptance before packaging/publication; packaging is bound to the resolved tested commit id, an existing tag must already name it, and the published tag is re-read afterwards (`./sx release-identity` runs the check only) |

```sh
./sx ci  # fail-closed migration and complete acceptance chain
```

The original hard-gate chain (`doctor`, `true-selfhost`, `gen3`, `native-test`)
has not been replaced with just the migrated subset. Historical gate logs
below describe the dates on which they were recorded; use `./sx migration`,
`./sx ci` and [STATUS](docs/STATUS.md) for the current registration and
acceptance state.

---

## Language Features (Current Milestone)

The **pure-min** dialect currently supports:

| Feature | Status |
|---------|--------|
| `hold` / `show` | ✅ |
| `@budget(frames/locals/lists)` on a `make` | ✅ (checked by `native32`; erased on every other lane) |
| `when` / `while` | ✅ |
| `else` / `otherwise` | ✅ |
| Recursive functions (`make` / `give`) | ✅ |
| Integer + floating arithmetic | ✅ |
| Checked integer `%` | ✅ |
| Lists | ✅ |
| Nested structs | ✅ |
| List-valued struct fields + `for v in p.xs` | ✅ all three backends |
| Struct-typed `hold` with identity checks | ✅ all three backends |
| Struct-typed `make` parameters & returns | ✅ gen2 / gen3 / native · ❌ seed |
| Generic structs (`Box<T>`, `Pair<A, B>`) | ✅ all three backends |
| Nested generics (`Box<Box<num>>`, `Box<list>`) | ✅ since 2026-10-22 |
| Strings | ✅ |
| String interpolation (`${id}`) | ✅ gen2 / gen3 / native · ❌ seed |
| File / argument builtins | ✅ |
| Byte buffers + bitwise (`write_bytes`, `read_bytes`, `bit_*`, `shl`, `shr`) | ✅ gen2 / gen3 / `sxc_native` |
| Process & IPC builtins (`run_command`, `getenv`, `spawn`, `child_*`, `read_line`, `read_n`, `path_*`) | ✅ gen2 / gen3 / `sxc_native` (pure Linux x86-64 syscalls) |
| Modules (`use "file.sa"`) | ✅ textual splice, depth 8 |
| Transitive DAG modules & namespaces (`module ... from "..."`, `alias.member`) | ✅ `sxc_native`, `sxbuild`, and `sxmod --transitive` (multi-dir DAGs, singleton init, cross-module structs) |
| C-free self-compiling x86-64 ELF64 compiler (`tools/sxc_native.sa`) | ✅ compiles itself, all tools, and `compiler_min.sa` directly to static ELF64 with zero `cc` / zero libc |
| Native AOT (x86-64 Linux, written in Sayanox) | ✅ (`selfhost/native_aot.sa`, C backend deleted) |
| Portable IR VM (`tools/sxirexec.sa`) | ✅ executes `emit_to_ir` portable IR directly in Sayanox |
| i386 Linux ELF, emitted by a Sayanox program | ✅ integer expressions, static string spans, `len`, byte indexing, bounded variable-to-variable `concat`, and run-time doubles with `%g` output |
| aarch64 & riscv64 ELF64, emitted & user-mode executed in Sayanox | ✅ `tools/native32.sa` emits the bounded integer/string subset plus pinned scalar runtime-FP and scalar integer-width contexts; `tools/sxisaexec.sa` executes compiler-emitted images against cross-lane oracles |
| Doubles and runtime integer width | ✅ constant folding and a bounded scalar runtime-FP slice on all native32 targets: i386 uses x87, AArch64 hardware FP and RV64IM an integer-only helper. The 14 positive runtime-FP fixtures plus separate stored/reassigned oracles cover arithmetic, conditions, selected double call shapes, `chr`, `exit`, `numstr` and the second `concat` operand. No-call scalar integer arithmetic, holds/reassignment and eligible `make` returns/stores also preserve the C-lane double result on all three targets. Broader `fp_expr`/`fp_cmp` composites, double-valued indices and double-element lists remain named AArch64/RV64IM refusals; R02 remains open |
| Standard library systems/networking/format batch | ✅ `stdlib/{http_client,thread,channel,process,signal,sqlite,image_png,xml,yaml,toml,net,zlib,math_adv}` on their `test-stdlib-*` gates: pure modules three-lane identical (seed-min/gen2/native), capability modules seed-refuse and match gen2/native; HTTP/1.0 loopback, spawn-handle threads/channels, `sqlite3`-CLI SQLite (stubbed when absent), 8-bit PNG inflate; no TLS, no in-process threads, no `dlopen` |

See [docs/STATUS.md](docs/STATUS.md) for the full tested feature matrix and known limitations.

---

## Status

Each completed row names its executable proof target. The four hard gates above
must stay green, with gen3 and gen4 byte-identical. Open obligations live in the
[20-item work register](docs/REMAINING_WORK.md) rather than in a second,
duplicated status table.

### Done — and the gate that proves it

| # | What is done | Proof |
|---|---|---|
| 1 | **Self-hosting pure-min dialect.** seed → gen1 → gen2 → gen3, and **gen3 == gen4 byte-identical** | `./sx target true-selfhost`, `./sx target gen3` |
| 2 | **Full-language readiness probes 8/8** — concrete struct function arguments and returns, identifier interpolation, expression-valued struct fields, checked index calls (gen2/gen3) | `./sx target test-full-language-readiness` (runs inside `./sx target gen3`) |
| 3 | **Sayanox seed runtime profile** — traced strings/list headers/buffers preserve aliases; discarded-list churn fits 4 MiB and own-source C1 emission fits 64 MiB | `./sx target test-seed-collector`, `./sx target test-seed-gc`, `./sx target test-seed-borrow`, `./sx target test-seed-bootstrap-budget` |
| 4 | **Nested generic structs** — `Box<Box<num>>`, `Box<Box<Box<num>>>`, `Box<list>`, `Pair<Box<num>, str>` on seed, gen2 and native, with the typedef order C accepts, plus pinned type-argument and literal-agreement refusals | `./sx target test-generic-structs-nested`, `./sx target test-generic-struct-limits` |
| 5 | **Stdlib: nested JSON reader + writer/pretty-printer + symmetric & public-key cryptography** — `stdlib/json_deep.sa` reads/validates nested documents, `stdlib/json_write.sa` builds, updates (`jw_obj_set`/`jw_obj_del`), minifies and pretty-prints nested JSON, `stdlib/crypto.sa` implements SHA-256 and HMAC-SHA256, and `stdlib/pubkey.sa` implements Curve25519 (`GF(2^255 - 19)`) Schnorr-SHA256 public-key signatures. Byte-identical on all three backends | `./sx target test-stdlib-json-deep`, `./sx target test-stdlib-json-write`, `./sx target test-stdlib-crypto`, `./sx target test-sxpkg-pubkey` |
| 6 | **Package digests, provenance, HMAC signatures, and public-key package + index verification** — `pkg.meta` carries `sha256=`, `origin=`, symmetric `sig=`/`signer=`, and asymmetric Curve25519 `pubkey=`/`pubkeyid=`/`pubsig=`; `sxpkg sign-index` / `verify-index` signs and verifies `INDEX.sig` + listed package digests against `.sayanox/trusted_keys` with `.sec` deleted | `./sx target test-sxpkg-crypto`, `./sx target test-sxpkg-pubkey`, `./sx target test-sxpkg-transfer-hardening` |
| 7 | **LSP semantic + type-level hover & cross-file workspace resolution** — definition, references, rename, `hover` (parameter types, inferred call/struct/generic `Box<num>.val` types), and `signatureHelp` resolve across local scopes, `use "..."` imports, open overlays, and unopened indexed workspace `.sa` files | `./sx target test-lsp-semantic`, `./sx target test-lsp-workspace`, `./sx target test-lsp-types` |
| 8 | **A second machine target** — `tools/native32.sa`, written in Sayanox, emits **i386** Linux ELF for integer expressions, static string spans, `len(string)`, byte indexing, nested `concat`, string-value copy (`hold b = a`), `string_eq`, `chr(n)` (also nested inside those three calls), user functions with numeric and `str` parameters, numeric list literals with element reads and writes, empty-origin lists up to their 16-element cap (with aliasing), numeric structs with whole-struct `show`, and `read_file`/`write_file`; ELFCLASS32/EM_386 and determinism are pinned, with the supported boundary and explicit refusals tested | `./sx target test-native32` ([NATIVE32.md](docs/NATIVE32.md)) |
| 9 | **Third and fourth machine targets, emitted** — `tools/native32.sa` with `arm64` emits ELF64/EM_AARCH64 and with `riscv64` emits ELF64/EM_RISCV (RV64IM); containers, goldens, three-way data-segment agreement across i386/arm64/riscv64 (now `concat` programs included: their literal pointers and heap cursor are written at run time), the string-copy, `string_eq`, `chr`, nested-`chr`, `concat`-expression, `chr`-expression, list-alias, struct-`show` and file-I/O fixtures on all six execution paths and the refusals are pinned | `./sx target test-native-arm64`, `./sx target test-native-riscv64` |
| 10 | **Module namespacing, one layer out** — `tools/sxmod.sa` rewrites `module NAME from "path"` + `alias.member` into prefixed flat declarations. The gate first proves the flat dialect **cannot** compose two modules that both declare `add` (all three backends refuse it), then compiles the namespaced version to identical stdout, and pins 16 refusals | `./sx target test-sxmod` ([MODULES.md](docs/MODULES.md)) |
| 11 | **Explicit native trust anchor pinned and audited** — Sayanox SHA-256/size audit, source/anchor fixed point, isolated no-C/poisoned-compiler reconstruction and real own-source emission determinism; not independent trust proof | `./sx target test-trust-anchor`, `./sx target test-native-bootstrap` |
| 12 | **Phase D steps 1–10: the entire x86-64 native AOT backend is Sayanox (retired C backend deleted)** — `selfhost/native_aot.sa` + `tools/sx{enc,infer,data,emit,runtime,gc,link,pipeline}_lib.sa` + `tools/sxdefs.sa` + `tools/sxemit.sa` replace and delete the 4,598-line C backend cleanly as the sole producer of `./selfhost/native_aot` | `./sx target test-native-sxemit`, `./sx target test-native-emit-split`, `./sx target native-test` |
| 13 | **Stage-2 native parity** — concrete struct-typed `make` parameters & returns and `${id}` string interpolation work natively in `selfhost/native_aot.sa`, matching `gen2` byte-for-byte across 13 positive fixtures and 23 refusals | `./sx target test-native-stage2-parity` |
| 14 | **Portable IR virtual machine (`tools/sxirexec.sa`)** — loads and executes `emit_to_ir --strict --source-offsets` portable IR directly in Sayanox (including ELF-deleted `compile-and-run` and 4-way `seed-min == gen2 == native_aot == sxirexec` parity) | `./sx target test-ir-exec` |
| 15 | **Sayanox build/bootstrap/parity driver (`tools/sxbuild.sa`)** — `doctor`, `inventory`, `build`, `native`, `tool`, `parity`, and `bootstrap` written in Sayanox | `./sx target test-sxbuild` |
| 16 | **Sayanox-owned core with an explicit R07 host-support boundary** — the compiler, driver, library and gate implementations are `.sa`; Stage 3/5 use two Python-only test-oracle generators and Stage 4 uses one Python 3.9+ Linux IPv4 socket relay at runtime. No shell/awk/sed/node/ruby implementation or test driver is retained | `./sx target test-language-deps`, `./sx target test-stdlib-next` |
| 17 | **Documentation/source audits** — zero maintained C/header/scripts, explicit native trust boundary, no runnable Stage-2 placeholder and historical-doc banners | `./sx target test-doc-claims`, `./sx target all-sayanox` |
| 18 | **C-free native compiler and Sayanox seed bootstrap** — native compiler, C-output frontend and compatibility CLI build from Sayanox; no maintained C seed remains. Generated C compatibility output and its host compiler are retained | `./sx target test-sxc-native`, `./sx target test-native-bootstrap`, `./sx target verify-seed` |
| 19 | **Pure-Sayanox compiler suite runner (`tools/sxsuite.sa`)** — executes 6 compiler test suites (`stage2_interp`, `struct_fn`, `generic_struct_limits`, `full_lang_ready`, `compiler_features`, `ir_audit`) directly in C-free Sayanox | `./sx target test-sxsuite` |
| 20 | **User-mode ARM64 & RISC-V ELF64 emulator (`tools/sxisaexec.sa`)** — executes the tested AArch64/RV64IM integer and static-string compiler subset with 6-way parity; also probes scalar RV64F/D and AArch64 S/D arithmetic plus bounded `openat`/`read`/`write`/`close` syscalls. The AArch64 3-source multiply group decodes `SMULH`/`UMULH` (7 rows across all four sign combinations, with the three unallocated `op31` shapes refused), and RV64 executes the 64-bit `MUL`/`MULH`/`MULHSU`/`MULHU` and `DIV`/`DIVU`/`REM`/`REMU`; 7 deliberate breaks are each caught by a named row. RV64 direct rows now name `MULHSU`/`DIV`/`REM`/`REMU` (plus `INT64_MIN / -1`) and the 32-bit `MULW`/`DIVW`/`REMW`/`DIVUW`/`REMUW` words, and AArch64 scalar FP arithmetic has per-case `FADD`/`FSUB`/`FMUL`/`FDIV` bit-pattern rows. Not a full RV64GC ISA or full-language compiler claim. | `./sx target test-sxisaexec`, [evidence](docs/gate-logs/2026-11-24-aarch64-multiply-high.md), [direct rows](docs/gate-logs/2026-12-25-r20-rv64-fp-direct-rows.md) |
| 21 | **Transitive multi-directory `module` DAG binder (`tools/sxmod_lib.sa`)** — resolves multi-directory diamond/chain `module` graphs with cycle detection, topological ordering, singleton init, and cross-module `Mod_<mod>_<Struct>` types across `sxc_native`, `sxbuild`, and `sxmod --transitive` | `./sx target test-sxmod-deep` |
| 22 | **Module-aware LSP IDE features (`tools/sayanox_lsp.sa`)** — `module ... from "..."` hover/definition/signatureHelp, cross-module struct field resolution, multiline `signatureHelp`, lexical block-scoped shadowing, and `textDocument/prepareRename` | `./sx target test-lsp-ide` |
| 23 | **Extended 5-backend standard library** — `stdlib/map.sa`, `stdlib/sort.sa`, `stdlib/path.sa`, `stdlib/cli.sa`, and `stdlib/bytes.sa` (hex/base64/LE32/CRC-16) verified across 5 backends (`seed-min == gen2 == native_aot == sxc_native == sxirexec`) | `./sx target test-stdlib-extended` |
| 24 | **CSV row codec in the stdlib** — `stdlib/csv.sa` parses and writes RFC 4180-style rows (quoted fields, embedded commas/CR/LF, doubled quotes, three malformed-row refusals) with a packed-string row type; 44 hand-computed values identical on seed-min, gen2 and native | `./sx target test-stdlib-csv` |
| 25 | **URL / query-string codec (`stdlib/url.sa`)** — percent-encoding and decoding, packed query strings with parse/write/get/has, and refusal of malformed escapes and NUL bytes; 39 values pinned by an independent `urllib` oracle | `./sx target test-stdlib-next` |
| 26 | **Gregorian calendar arithmetic (`stdlib/datetime.sa`)** — Julian Day Numbers, leap years, weekday names, day-of-year, add-days, `YYYY-MM-DD` format/parse and the inverse conversion; 43 values pinned by Python `datetime`/`calendar` | `./sx target test-stdlib-next` |
| 27 | **Checksums and Luhn digits (`stdlib/hash.sa`)** — byte sums, rolling/djb2/sdbm/poly131 hashes, RFC 1950 Adler-32 and Luhn check-digit generation/validation; 24 values pinned by `zlib` and a hand-written Luhn oracle; explicitly non-cryptographic | `./sx target test-stdlib-next` |
| 28 | **First-use generic literal type safety** — gen2/gen3 now check the existing positional type-argument constraints before inferring a layout; 14 literal refusals plus strict O0/O2 positive parity retain seed/native agreement | `./sx target test-generic-struct-limits`, [types contract](docs/TYPES_ROADMAP.md#first-use-literal-constraints-2026-10-27) |
| 29 | **All-source native build/bootstrap migration** — all 236 frozen original targets plus seven added targets are implemented; Makefile and frozen C seed retired, with explicit pinned native trust inputs | `./sx target all-sayanox`, [migration acceptance](docs/ALL_SAYANOX_PHASE.md) |
| 30 | **Precise generic-head diagnostics** — gen2/gen3 report wrong counts, unsupported/unknown type arguments and bare templates; nine specific refusal checks retain fail-closed C output | `./sx target test-generic-struct-limits`, [diagnostics](docs/TYPES_ROADMAP.md#generic-head-diagnostics-2026-10-28) |
| 31 | **Published-language v1 C-output self-host** — current published language, not just the pure-min compiler implementation subset; complete post-merge main acceptance passed | `./sx target true-selfhost-full`, [contract](docs/FULL_LANGUAGE_CONTRACT_V1.md), [checkpoint evidence](docs/gate-logs/2026-10-30-gc-full-v1.md) |
| 32 | **GC: an empty managed heap releases the whole free-list cache** — the emitted C-output collector no longer returns before trimming when nothing is registered, and its trim keeps nothing while `sx_gcall` is null, so a program that dropped every value returns the up to 2,097,152 bytes it used to pin (two blocks per class through 64 KiB). The probe fills all fifteen classes (4,194,176 cached bytes) on an empty heap and requires every list empty and every block freed once; the previous emitter aborts it at `sx_gfree[c]==0` | `./sx target test-gc` (O0 / O2 / ASan+UBSan incl. fake-stack roots) |
| 33 | **Run-time doubles on i386** — `show` on a double computed at run time pushes the literal halves, `fld`s them, calls a 656-byte in-image `%g` formatter and writes the line it returns; 6 significant digits, trailing zeros stripped, scientific iff `\|x\| >= 1e6` or `\|x\| < 1e-4`, checked against `printf("%g")` on 42 values, while arm64/riscv64 keep folding the same literal to identical bytes | `./sx target test-native32`, `./sx target test-native-arm64`, `./sx target test-native-riscv64`, [evidence](docs/gate-logs/2026-12-01-fp-runtime-doubles.md) |
| 34 | **AI teaching/training kit** — compiler-checked 60-record English/বাংলা/Banglish SFT curriculum, 12 family-disjoint executable eval tasks, prompt/context/RAG assets, deterministic chat/Alpaca/pretrain/tokenizer/provider exports, LLaMA-Factory LoRA/QLoRA recipes, SHA-256 provenance, and paired baseline/fine-tuned judging; no trained weights claimed | `./sx target test-sxai`, [guide](ai-training/README.md) |
| 35 | **Missing stdlib batch: HTTP client, threads/channels, processes, signals, SQLite, PNG, XML, YAML, TOML JSON bridge, sockets+DNS, advanced math, zlib** — twelve new pure-Sayanox modules in `stdlib/` with a dedicated `test-stdlib-*` target each; pure modules (`math_adv`, `signal`, `xml`, `yaml`, `toml`) are byte-identical on seed-min/gen2/native, capability modules refuse on seed-min with the unknown-builtin diagnostic and match on gen2/native; HTTP runs against a spawned one-shot loopback server, channels frame messages over `/bin/cat`, `sqlite` branches on CLI availability and refuses cleanly without it, `image_png` decodes 8-bit RGB/RGBA fixtures built in-test; unsupported cases (no TLS/HTTPS, no in-process threads, no dlopen, optional sqlite3 CLI) are documented in each module header | `./sx target test-stdlib-http-client`, `./sx target test-stdlib-thread`, `./sx target test-stdlib-channel`, `./sx target test-stdlib-sqlite`, `./sx target test-stdlib-image-png`, `./sx target test-stdlib-process`, `./sx target test-stdlib-signal`, `./sx target test-stdlib-toml`, `./sx target test-stdlib-xml`, `./sx target test-stdlib-yaml`, `./sx target test-stdlib-net`, `./sx target test-stdlib-math-adv` |

### Remaining — and where the build refuses to claim it

(See [docs/STATUS.md](docs/STATUS.md) for the tested feature matrix and [docs/REMAINING_WORK.md](docs/REMAINING_WORK.md) for the complete, per-item remaining-work register.)

---

## Logo

<p align="center">
  <img src="assets/sayanox-logo-256.png" alt="Sayanox mark" width="96" height="96" />
</p>

The mark is a rounded-square badge on an indigo&nbsp;→&nbsp;cyan gradient,
carrying a geometric <strong>S</strong> built from two 270-degree circular arcs.
It is the boot chain made visible: a self-hosting compiler has to be folded out
of itself, and two arcs whose tangents meet eastward at the waist are the
smallest shape that says so without drawing a compiler.

The full set — vector masters, rasters, the wordmark lockup and a 1280×640
social card — lives in [`assets/`](assets/), with the palette, the exact
geometry and the usage notes in [`assets/README.md`](assets/README.md).

```html
<!-- the mark, at any size -->
<img src="assets/sayanox-logo.svg" alt="Sayanox" width="64" />

<!-- wordmark lockup, for a dark or coloured ground -->
<img src="assets/sayanox-lockup.svg" alt="Sayanox" height="48" />

<!-- browser tab icon -->
<link rel="icon" type="image/svg+xml" href="assets/favicon.svg" />
```

---

## Contributing

This is an active research + engineering project. Issues and pull requests are welcome.

```sh
./sx doctor
./sx target true-selfhost
./sx target native-test
```

A change lands with the gate that proves it: add a `./sx target test-*` target, keep
the four hard gates green with gen3 == gen4, update the two status tables
above, and leave a dated folder in `docs/gate-logs/`. If a claim cannot be
checked by a target, it belongs in the **Remaining** table instead.

---

## Cite Sayanox

Sayanox is archived in Zenodo. Cite the record with [DOI `10.5281/zenodo.25321257`](https://doi.org/10.5281/zenodo.25321257), or use the metadata in [`CITATION.cff`](CITATION.cff) via GitHub's **Cite this repository** feature.

---

## License

This project is **dual-licensed** under the [MIT License](LICENSE-MIT) **or** the [Sayanox License v1.1](LICENSE-SAYANOX).

You may choose either license.

© [Sayan Mahata](https://github.com/sayan9168) (sayan9168)

- [LICENSE](LICENSE) — dual license notice  
- [LICENSE-MIT](LICENSE-MIT) — full MIT text  
- [LICENSE-SAYANOX](LICENSE-SAYANOX) — full Sayanox License v1.1  
- License home: [sayanox-license](https://github.com/sayan9168/sayanox-license)

---

<div align="center">

**Built by [Sayan the researcher](https://github.com/sayan9168)**  
[Portfolio](https://sayan9168.github.io) · [GrokOSINT](https://github.com/sayan9168/GrokOSINT)

</div>
