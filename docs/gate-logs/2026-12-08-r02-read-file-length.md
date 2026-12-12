# Gate log — R02 `read_file` of any length below the heap, 2026-12-08

This log records the increment that closed the next open R02 item: `read_file`
used to perform **one bounded 4096-byte read**, so a file longer than that read
back only its first 4096 bytes, and a file of exactly 4096 bytes consumed the
one byte the walk writes as `show`'s newline.

## Semantics

- `read_file(PATH)` reads the descriptor to end of file and answers the span up
  to the first NUL, exactly as before (`sx_read` returns the whole file and every
  consumer reads it as a C string, so the C lanes stop at a NUL too).
- The bytes land in the **concat bump heap**, not in the block's buffer, so the
  answer is an ordinary heap span: it survives the call, a second `read_file`
  does not overwrite the first's bytes, and the bump cursor moves two bytes past
  the span so the newline the walk writes at `[length]` and the NUL after it can
  never be overwritten by the next heap write.
- A file larger than the 60 KiB the heap maps is refused the way an oversized
  `concat` is: exit 1, no output.
- A path that cannot be opened still gives the empty string, and `write_file` is
  untouched (it already wrote the whole span).

## Implementation

- `tools/native32.sa`, `emit_io_read_routine`: `openat`, then a chunk loop —
  `read(fd, destination + count, 4096)`; a chunk below 4096 ends the loop (a
  short read, the 0 a regular file reports at EOF, or the negative word a failed
  open left behind); each full chunk commits its boundary by moving the bump
  cursor to `destination + count` and comparing it against the heap end,
  exiting 1 when it crosses. `close` runs after the loop, then the walk records
  `(pointer, length)` in the block and stops at the first NUL, leaving the
  newline. `heap_on` is set, so an image that reads a file reserves the heap
  even when it never concatenates.
- Register discipline across the emitted code (the accumulator carries syscall
  arguments and results): i386 `esi` destination / `edi` bytes so far / `ebp`
  chunk; AArch64 `x13` / `x12` / `x14`; RV64IM `t3`(x28) / `t4`(x29) /
  `t5`(x30).
- The block keeps its layout: `+32` payload pointer, `+36` payload length (the
  old 4096-byte buffer is still reserved, so no offset anywhere else moves).

## Defects found and fixed

The new loop was the first code to need these, and each was a real encoder or
emitter bug, not a typo in the fixture:

1. **i386 `jl` emitted as `mov %gs,(%eax)`.** The short-jump opcode was pushed
   as one byte where the sequence needs two, so every following instruction
   shifted by one and the routine's `patch_rel8` targets landed mid-instruction.
2. **Two i386 `lea` sites missing their SIB byte.** `[esi+edi]` and
   `[edx+edi]` need `ModRM` *and* `SIB`; with the SIB byte missing the ModRM's
   `rm` field named a register, so the load address was a garbage word and the
   image segfaulted.
3. **AArch64 load from `[x0]` instead of `[x13]`** (`3107979648` = `ldr w0,[x0]`)
   for the destination: `x0` was the `openat` result at that point, so the first
   byte written went to the descriptor's value as an address.
4. **Three AArch64 publishes read the block's own buffer** instead of the heap
   pointer the read filled in, so `len` was right and every byte was wrong.
5. **RV64IM cursor word stored the length**, not pointer + length (`rd` field
   carried `5` where the add was needed), so the second chunk landed on top of
   the first.
6. **`file_io` goldens regenerated.** The reader's code changed size, so the
   reviewed `golden/file_io.arm64.elf` and `golden/file_io.riscv64.elf` were
   regenerated from the new emitter and re-pinned by `test-native-arm64` /
   `test-native-riscv64`. Every **i386** image size is unchanged (the routine
   lives behind the bodies; the read buffer was already reserved).

## Verification

`selfhost/native32_tests/read_big.sa` over
`selfhost/native32_tests/read_big_data.txt` (5001 bytes cycling `A`..`Z`, so
every probe index is a letter). Four lanes, byte-identical, exit 0:

```
5001      len(s)
65        s[0]     = 'A'
70        s[5]     = 'F'
78        s[4095]  = 'N'
79        s[4096]  = 'O'   first byte of the second chunk
72        s[4999]  = 'H'
73        s[5000]  = 'I'   last byte of the file
```

Lanes: x86-64 `native_aot` (the C lane, and the oracle), i386 native ELF,
AArch64 and RV64IM under `tools/sxisaexec`. The `.want` is the four-lane
agreement, and `test-native32` additionally compiles the same program through
the seed lane and compares against `read_big.want`.

The pre-existing `file_io.sa` / `file_io_var.sa` rows re-ran on all four lanes
and still answer `1`, `cross-isa-io`, `12`, `1`, `cross-isa-io!`, `13`, `0`, `0`
and the variable-path row unchanged, so the change is additive for files that
fit one chunk.

## Gates

- `./sx target test-native32` → `[OK]` exit 0 (new `read_big` row included,
  C-lane oracle for the i386 target).
- `./sx target test-native-arm64` → `[OK]` exit 0.
- `./sx target test-native-riscv64` → `[OK]` exit 0.
- `./sx target test-sxisaexec` → every six-way row green except the
  pre-existing `http_get` row (`sxirexec: unknown IR builtin: id50`), the
  portable-IR-lane gap recorded in every gate log since 2026-12-03.
- `./sx target test-fn-budget` → `[OK]` exit 0.
- `./sx target test-trust-anchor` → `[OK]` exit 0.
- `./sx target test-doc-claims` → `[OK]` exit 0.
- `./sx target test-docsite` → `[OK]` exit 0.

## Not closed

GC (R04), run-time integers past 32 bits, run-time doubles on AArch64/RV64IM
and a list larger than the concat heap allow remain open, as tracked in
`REMAINING_WORK.md`.
