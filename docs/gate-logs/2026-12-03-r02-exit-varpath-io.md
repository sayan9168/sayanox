# 2026-12-03 — `exit(n)` and a variable path for the file builtins (R02, native32, all three targets)

## What landed

* **`exit(n)`** terminates the image with the status of any integer expression,
  a call's result included. What was written before it is out — an image writes
  straight to fd 1, so there is nothing buffered to flush the way the C lanes
  flush — and no statement after it runs. A floating-point status has no 32-bit
  status to become and is refused by name. i386 moves the accumulator into
  `ebx` and traps with `eax = 1`; AArch64 and RV64IM pass the accumulator in
  their first argument register, which is where `exit` wants it.
* **A variable path for `read_file` / `write_file`.** The NUL the open syscall
  stops at used to be pooled with a literal, which made every other path a
  refusal. A non-literal path is now copied at run time into a 1024-byte
  scratch in the image (taken only by a program that names one, so no existing
  image moved) and NUL-terminated there; the same value forms the text operand
  accepts are accepted — a string variable, a `concat(...)`, a `chr(...)`, a
  `-> str` call. A path of 1024 bytes or more is not copied: the pointer is
  aimed at the scratch's first byte, which is still zero, so the open fails and
  the builtin answers the empty string / 0 exactly as for a path the kernel
  cannot open. A numeric path is refused, as a literal and as a variable.

## Evidence

* `selfhost/native32_tests/exit_code.sa` — prints `1`, exits 3.
  `selfhost/native32_tests/exit_code_var.sa` — prints `6` (a call's result),
  exits 5. Both are deterministic, header-checked images on all three targets,
  executed on i386 and under `tools/sxisaexec` on AArch64 and RV64IM. The
  oracle is `selfhost/native_aot`: the seed profile has no `exit`, and the
  status is half the contract, so the gate asserts the status as well as the
  bytes.
* `selfhost/native32_tests/file_io_var.sa` — a path held in a variable, the same
  path through a second name, a path built by `concat`, and a path the kernel
  cannot open: `1 var-path 8 1 var-path! 9 1 built 5 0 0`. Deterministic
  13704-byte i386 image, cross-ISA data comparison with the AArch64 and RV64IM
  images, oracle from the C lane (`sxc_seed_min` + `cc`), executed on all three
  targets.
* Refusal matrix 104 -> 105: `refuse/io_dynamic_path.sa` became a legal program
  and was deleted; `refuse/io_num_path.sa` and `refuse/io_num_path_var.sa`
  replaced it.
* Sweep: all 747 `(fixture, target)` pairs under `selfhost/native32_tests` were
  compiled with the previous tool (`f7f7f29`) and with this one and compared by
  exit status, diagnostic text and image hash. The only 15 differences are the
  three new fixtures and the two new refusal files.
* Gates: `test-native32`, `test-native-arm64`, `test-native-riscv64`,
  `test-sxmod`, `test-fn-budget`, `test-doc-claims` (all exit 0).

## Defects found and fixed on the way

1. The first i386 version stored the *word at* the scratch instead of the
   scratch's address into the block, so every open failed and every call
   answered 0 / the empty string.
2. The first AArch64 version used the register-offset `ldrb`/`strb` forms,
   which `tools/sxisaexec.sa` does not decode. Both pointers now advance and
   the immediate-offset forms are used.

## Still open on this row

An integer computed at run time from integers past 32 bits, a double literal
with more than 15 significant digits or more than 22 decimal places, a
run-time double on AArch64/RV64IM, growth past 16 elements, `push` into a
literal-declared list, aliasing a fixed list, list parameters and returns,
struct string/nested/list fields and a struct as a call result, a user call as
an operand of `concat` inside `len(...)`, a `read_file` longer than 4096 bytes,
the process-control builtins beyond `exit(n)` (`arg_count`/`arg`, `getenv`,
`run_command`, `spawn`) and GC. R02 is not closed.

## Known unrelated failure

`./sx target test-sxisaexec` still fails on `http_get: sxirexec failed` with
`sxirexec: unknown IR builtin: id50`, the portable-IR lane, at the base commit
`475917e` as well.
