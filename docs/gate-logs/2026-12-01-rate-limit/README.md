# Caller-clocked token bucket — 2026-12-01

## Increment

`stdlib/rate_limit.sa` supplies a persistent token bucket for a program that
already has a monotonic integer tick. A bucket's capacity is 1 through
1,000,000,000 and its refill rate is zero through capacity. `rl_take` returns
the next bucket, an allow flag and a whole-tick retry value; a zero-rate empty
bucket reports `-1` because it cannot refill.

The refill path compares elapsed ticks with the ceil-divided time-to-full before
performing a product. It therefore saturates without computing an enormous
`elapsed * rate`, while the only product it evaluates is below capacity and
stays exact in the published numeric range.

## Oracle

`selfhost/stdlib_rate_limit_test.sa` with
`selfhost/stdlib_rate_limit.want` checks:

* construction limits and malformed-state refusal;
* token spend, state persistence, deterministic refill and saturation;
* denied requests with the exact retry tick count;
* backwards/fractional request preservation, reset and explicit refill;
* zero-rate, one-shot behavior; and
* a large elapsed tick that must saturate without overflow.

## Local evidence

The same focused fixture was compiled and run on seed-min, gen2 and native AOT,
and every output matched the frozen one-line oracle:

```text
stdlib-rate-limit-ok
```

The aggregate `./sx target test-stdlib-next` includes this fixture. Its existing
Unicode/INI portion is longer than the local command budget, so this note
records the focused portable-lane result and does not claim a full aggregate
run.
