# Sayanox in context: an evidence-bounded review

> **Short version (Bangla):** Sayanox-এর maintained compiler, runtime, backend,
> build driver এবং core tools Sayanox source-এ লেখা; R07-এর তিনটি সীমিত Python
> support file আলাদাভাবে documented। এটাই যাচাইকৃত আসল পার্থক্য। “সব ভাষাকে
> হারায়”, “0 CVE”, “unhackable”, বা নির্দিষ্ট গুণগতি—এই
> দাবিগুলোর তুলনামূলক benchmark বা independent security evidence নেই, তাই সেগুলো
> প্রকল্পের claim নয়।

This page replaces an earlier promotional draft. It compares **documented,
executable contracts**, not marketing slogans. For normative support and exact
backend limits, use [STATUS](STATUS.md), [FEATURES](FEATURES.md),
[NATIVE](NATIVE.md), [NATIVE32](NATIVE32.md) and
[REMAINING_WORK](REMAINING_WORK.md).

## 1. What is distinctive and verified

| Area | Sayanox contract | Evidence and boundary |
| --- | --- | --- |
| Core implementation ownership | Maintained compiler, runtimes, native backends, bootstrap/build driver and core tools are `.sa`; three reviewed R07 Python support files are explicitly scoped (two test oracles, one Linux runtime socket relay) | `./sx target all-sayanox` checks the exact allowlist; generated C and host leaf tools remain explicit |
| Bootstrap | Pinned x86-64 native anchor reconstructs the native compiler and Sayanox C-output stages; compiler fixed points are checked | `./sx target test-native-bootstrap true-selfhost gen3`; anchor is still a trust input, not independent DDC |
| Published language | Published-language v1 C-output self-hosting has a normative 19-clause/43-builtin contract | `./sx target true-selfhost-full`; future proposals are outside that contract |
| Direct native output | `selfhost/native_aot.sa` emits Linux x86-64 ELF for its documented subset; `tools/native32.sa` emits bounded i386/AArch64/RV64IM images | `./sx target native-test test-native32 test-native-arm64 test-native-riscv64`; not full cross-platform parity |
| Memory | C-output and x86-64 native lanes have conservative mark-and-sweep collection with bounded heaps and stress/refusal tests | [GC](GC.md); precise root/type maps and native32 GC remain open |
| Tooling | Sayanox LSP, formatter, package tool, REPL, project runner, docs renderer, IR debugger/VM and ISA emulators are maintained | Each has its own `./sx target ...` gate and documented limits |
| Standard library | Numeric, text, Unicode, JSON, CSV, exact-decimal, crypto, relational, AI/LLM-building-block and utility modules exist in `.sa` | [STDLIB](STDLIB.md) separates maintained acceptance references from standalone/example-only modules |

## 2. Comparison without invented scores

Different languages optimize for different ecosystems and invariants. A helper
with a familiar name does not reproduce another language's semantics.

| Question | What Sayanox actually provides | What must not be inferred |
| --- | --- | --- |
| Native execution | Direct ELF emission on documented targets, plus generated-C compatibility | A universal speed advantage over C, Rust, Go, Java or Python |
| Memory safety | Checked language-level indexing/caps on supported lanes and conservative collectors on documented lanes | Rust-style compile-time ownership/borrow proofs or absence of all native/runtime faults |
| Concurrency | Process builtins and bounded `stdlib/task_pool.sa` child-process fan-out | Native threads, Go-style goroutines, preemptive scheduling or race freedom from string-encoded “channel/mutex” helpers |
| Data and AI | Bounded matrix/statistics/data modules and custom CPU model-building blocks | NumPy/Pandas/PyTorch breadth, BLAS/GPU acceleration or production model parity |
| Networking | A bounded GET-only `http_get` builtin, opted-in package transfers and loopback fixtures | A general HTTP client/server stack, arbitrary methods/headers, or production service maturity |
| Web/security helpers | Escaping, validation and pattern-scanning helpers in standalone modules | Automatic protection of arbitrary vulnerable programs, a complete WAF, zero vulnerabilities or an independent security audit |
| Quantum | A bounded five-qubit state-vector simulator and OpenQASM/REST payload helpers | Executed IBM hardware jobs: `http_get` cannot send the authenticated POST/header flow those jobs require |

Executable size and wall time depend on the source, compiler options, runtime,
host and workload. `tools/sxbench.sa` reports timings for a chosen Sayanox
program and checks output/determinism; it is not a cross-language benchmark
suite. Quote measured commands, commit, host and raw results for any performance
claim.

## 3. Example: what a security helper does—and does not do

HTML escaping or rejecting a suspicious path is useful only when the caller
uses the correct helper at the correct boundary. Sayanox does not rewrite an
arbitrary program's `show`, SQL string or `read_file` call into a safe program.
There is no repository-wide taint analysis, browser security model, SQL engine
isolation proof or independent penetration-test certification.

Likewise, `stdlib/supreme_real.sa` contains string/list-encoded models named
after boxes, pointers, objects, channels and mutexes. They are library data
structures, not new compiler ownership rules, raw-memory primitives, OS threads
or Java-compatible object semantics.

## 4. Honest evaluation checklist

When comparing Sayanox with another tool for a real task, check:

1. Does the exact program compile and run on every claimed backend?
2. Is there an independent expected-output or semantic oracle, including bad
   inputs and resource limits?
3. Are the compared workloads, versions, hardware and build options equivalent?
4. For security claims, was there an independent threat model and review?
5. For hardware or cloud claims, did the real external operation execute and
   return verifiable evidence?
6. Is the module in maintained acceptance, or only a standalone example?

## 5. Current verdict

Sayanox has a substantial verified self-hosting and tooling base and is suitable
for continued language/toolchain experiments within its documented bounds. It
is **not yet** a drop-in replacement for mature general-purpose ecosystems.
The highest-value next work is measured in [REMAINING_WORK](REMAINING_WORK.md):
native parity, precise memory contracts, IDE semantics, language modules,
standard-library acceptance depth, package assurance, independent bootstrap
trust and real-platform validation.
