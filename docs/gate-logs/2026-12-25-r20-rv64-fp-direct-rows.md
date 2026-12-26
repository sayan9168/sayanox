# R20 direct RV64 M-extension rows and per-case AArch64 FP arithmetic (2026-12-25)

Closes R20 items 2 and 3, the last open items on the row. Items 1 (AArch64
64-bit divide) and 4 (`SMULH`/`UMULH` decode) closed on 2026-11-23/24.

## RV64: rows that name the operations directly

`tb_rv_mul_elf` in `tools/sxisaexec_test.sa` previously named `MULH`, `MULHU`,
`MUL` and `DIVU` only; `MULHSU`/`DIV`/`REM`/`REMU` shared the exercised
`rv_m64`/`rv_div64` code paths with no row of their own, and the OP-32
32-bit forms were unverified. The image now also pins, with expected values
derived from an independent Python model (64-bit signed/unsigned arithmetic
re-encoded as the probe's six 11-bit chunks; the model reproduces every
pre-existing row before being trusted for the new ones):

| row | operands | expected |
| --- | --- | --- |
| `DIV` | `0xdef09abc56781234 / 0x1111222233334444` (neg/pos) | `-1` |
| `REM` | same pair | `0xf001bcde89ab5678` (dividend's sign) |
| `REMU` | same pair | `0x0111deffbcdd9ac0` |
| `MULHSU` | swapped pair `0x1111222233334444 ×u 0xdef09abc56781234` | `0x0edce5fa8557dbe3` |
| `DIV` / `REM` | `INT64_MIN / -1` | `INT64_MIN` / `0` (architectured overflow case) |
| `MULW` | low halves `0x80000008 × 7` | `0xffffffff80000038` (sign-extended) |
| `DIVW` / `REMW` | `0x80000008 ÷ 7` signed | `-306783377` / `-1` |
| `DIVUW` / `REMUW` | same low halves unsigned | `306783379` / `3` |

Two operand choices are deliberate discriminators, found by computing both
answers before encoding anything:

- On the original pair `MULHSU` agrees with `MULH` (the unsigned operand is
  positive), so that row cannot distinguish the two decoders. The swapped
  pair makes them differ (`0x0edc…` vs `0xfdcb…`); a decoder that took the
  second operand's sign answers the `MULH` value and fails.
- The OP-32 pair uses low halves with bit 31 set in the dividend, so every
  signed row's answer differs from its unsigned counterpart; a decoder that
  ignored the sign bit of funct3 would pass `DIVW` only by also failing
  `DIVUW`.

## AArch64: per-case scalar FP arithmetic

`t_arm_isa_fp_elf` previously pinned loads, `FMOV` and `FCVTZS`/`FCVTZU` per
case, plus one whole-fixture `FADD`/`FSUB`/`FDIV` image where one wrong
result could hide behind another in a single output comparison. Five
per-case double rows now execute one operation each and compare the raw
result bits against the independently computed IEEE-754 pattern, adding
exactly one to the mismatch counter per wrong row:

- `FADD.D` 1.5 + 2.25 = 3.75
- `FSUB.D` 5.5 − 2.25 = 3.25
- `FMUL.D` −1.5 × 4.0 = −6.0
- `FDIV.D` 7.0 / 2.0 = 3.5
- `FDIV.D` 1.0 / 0.0 = +inf

Instruction words were generated from the ARM encodings and validated
against words already pinned in the same probe before use (`FADD.S`/`FADD.D`/
`FSUB.D` examples, the `MOVZ`/`MOVK` sequences and the `FMOV` transfers);
operand/result bit patterns are the exact binary64 encodings.

## Falsifiability (negative controls)

Both generated images were mutated after the fact and re-executed under
`./tools/sxisaexec`:

- RV64: XORing one bit of the first expected-chunk immediate after the `DIV`
  row makes the emulator exit 1 — exactly one counted mismatch — while the
  unmutated image exits 0.
- AArch64: changing the shift field of the expected-pattern `MOVK` in the
  `FADD.D`, `FMUL.D` and `FDIV.D` rows likewise exits 1 per mutated row, 0
  unmutated.

So every new row can fail, and does fail when its expectation is wrong; the
probe is not capable of passing vacuously.

## Gates

```sh
./sx target test-sxisaexec   # SXISAEXEC-PARITY-OK
```

Passes in full (6-way parity fixtures, negative-fault controls, syscall
probes, IEEE S/D fixture, AArch64 ISA coverage including the new FP rows,
RV64 M-extension image including the new direct rows, sayanox_next parity).
No emulator code changed: `rv_m64`, `rv_div64` and the AArch64 FP decoder
already implemented these operations; this increment supplies the missing
direct evidence and closes R20 as scoped. Unknown/unallocated-word refusals
are unchanged.
