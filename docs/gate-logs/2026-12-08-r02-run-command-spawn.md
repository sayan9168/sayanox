# Gate log — R02 process surface complete (`run_command`, `spawn`), 2026-12-08

This log records the increment that closed the last two open items of the
R02 process surface: `run_command(cmd)` and `spawn(path)` (with
`child_send`/`child_recv`/`child_line`/`child_close`) now lower on
i386/AArch64/RV64IM with the C lanes' semantics.

## Semantics (as published in `docs/BUILTINS.md`)

- `run_command(cmd)` runs `/bin/sh -c cmd`, inherits stdout/stderr and
  publishes the exit status as a number printed through `%g`
  (`show run_command("exit 3")` prints `3`), `-1` when the shell cannot be
  started.
- `spawn(path)` starts a program with **no arguments** over two pipes and
  returns a handle in 1-8. At most eight children are live at once; a
  never-spawned or dead handle answers `0` / `""` / `""` / `-1` for
  `child_send`/`child_recv`/`child_line`/`child_close`, and a write to an
  exited child fails instead of killing the caller (`SIGPIPE` ignored).

## Implementation

- `tools/native32.sa`: `emit_run_command_inline` (fork/`execl("/bin/sh",
  "-c", cmd)`/`waitpid` → `WEXITSTATUS`), `emit_spawn_inline` (8-slot
  handle table, two `pipe()`s, `CLOEXEC`, `fork`, child `dup2`/`close`/
  `execl`, parent keeps `A_w(pin[1])`/`B_r(pout[0])`), `emit_child_inline`
  (send/recv/line/close over the table), `emit_envp` (argv/envp walk from
  the captured entry stack pointer).
- `tools/sxisaexec.sa`: the ELF64 lanes run the guest's children through
  one global ring buffer and one child slot with **shared** child memories;
  `execve` is delegated to a host `run_command` of the target path with the
  ring as stdin/stdout snapshot, `wait4` publishes `status * 256`. The file
  descriptor table distinguishes stdio (kind 0), ring (kind 1), the single
  file slot (kind 3) and closed (kind 2), so `close`/`read`/`write` route
  the file slot to the `vm_fd_*` file routines (open-at 577, mode `rw`,
  flush on close) and `sim_fd_alloc` never hands out fd 3.

## Defects closed by this increment

RV64IM encoder: 29 `rv_i(..., 2, ..., 19)` immediate-vs-function-field
sites and 6 wrong-field `ADDI` sites (spawn/child/open paths), plus one
`LUI`/`ADDIW` pair for syscall constants. AArch64: the spawn return used
`MOV W0, W13` instead of `ADD W0, W13, #1`, and 21 `LDR`/`STR` word
displacements in the spawn/child/getenv area were counted in bytes where
the field units are words. Emulator: `SRLI`/`SRAI` needed `f3 == 5` on
`op == 19`, `ANDS` never wrote `nf`/`zf`, `close`/`read`/`write` rejected
the file slot as a closed descriptor (`-9` on every `write_file`), and the
descriptor allocator started at fd 3 and collided with the file slot.

## Verification

Four-lane runs (x86-64 `native_aot`, i386 native, AArch64 and RV64IM under
`sxisaexec`), every lane byte-identical and exit 0:

| fixture | output |
| --- | --- |
| `file_io.sa` / `file_io_var.sa` | `1`, `cross-isa-io`, `12`, `1`, `cross-isa-io!`, `13`, `0`, `0` (== `.want`) |
| `spm` (run_command + spawn probe) | `1`, `0` |
| `sp3` (n=6 recv probe) | `1`, `1`, `r=[hello\n]`, `0`, `0`, `-1` |
| `process_arg` / `process_nest` | `1`×6 / `1`×3 (see the process-control log) |

`file_io_var` also re-ran on the i386 lane after the descriptor-table
change; the `handle → slot` arithmetic, the parent's close of `A_r`/`B_w`
and the runtime `A={3,5}` / `B={6,9}` ring fds are unchanged from the
i386 increment.

## Gates

- `./sx target test-native32` → `[OK]` exit 0.
- `./sx target test-native-arm64` → `[OK]` exit 0.
- `./sx target test-native-riscv64` → `[OK]` exit 0.
- `./sx target test-sxisaexec` → every six-way row green except the
  pre-existing `http_get` row (`sxirexec: unknown IR builtin: id50`), which
  every gate log since 2026-12-03 records as a portable-IR-lane gap, not a
  native32 defect.
- `./sx target test-fn-budget` → `[OK]` exit 0.
- `./sx target test-trust-anchor` → `[OK]` exit 0.
- `./sx target test-doc-claims` → `[OK]` exit 0.
- `./sx target test-docsite` → `[OK]` exit 0.

## Not closed

GC (R04), run-time integers past 32 bits, run-time doubles on
AArch64/RV64IM, lists past the concat heap and `read_file` past 4096 bytes
remain open, as tracked in `REMAINING_WORK.md`.
