# Bounded persistent LRU cache — 2026-12-01

## Increment

`stdlib/lru.sa` adds a portable, persistent LRU cache for safe integer numeric
keys and numeric values. It stores entries in MRU-to-LRU order and offers
insertion/overwrite, promoted lookup, non-promoting peek, eviction, removal,
reset and clear operations, along with hit/miss counters. Capacity is bounded
to 1 through 256.

## Oracle

`selfhost/stdlib_lru_test.sa` exercises the contract with a frozen successful
output in `selfhost/stdlib_lru.want`:

* capacity and malformed-frame refusal;
* MRU ordering after inserts, fetch promotion and overwrite;
* single LRU eviction when a full cache receives a new key;
* hit/miss accounting and non-mutating historical cache values;
* remove/missing-remove, stats reset and clear; and
* one-slot and maximum-capacity boundaries.

## Local evidence

The focused fixture was compiled and executed on all three portable lanes:

```sh
./selfhost/gen1_min selfhost/stdlib_lru_test.sa /tmp/sayanox-lru/seed.c
cc -std=gnu11 -O2 -o /tmp/sayanox-lru/seed /tmp/sayanox-lru/seed.c -lm
/tmp/sayanox-lru/seed

./selfhost/gen2 selfhost/stdlib_lru_test.sa /tmp/sayanox-lru/gen2.c
cc -std=gnu11 -O2 -o /tmp/sayanox-lru/gen2 /tmp/sayanox-lru/gen2.c -lm
/tmp/sayanox-lru/gen2

./selfhost/native_aot selfhost/stdlib_lru_test.sa /tmp/sayanox-lru/native
/tmp/sayanox-lru/native
```

Every lane produced exactly:

```text
stdlib-lru-ok
```

The rebuilt `sx` entry was checked with `sha256sum -c bootstrap/sx.sha256` and
`./sx verify-entry`. A local invocation of the aggregate
`./sx target test-stdlib-next` exceeded the 30-minute command budget in its
existing large Unicode/INI workload, so this log deliberately does not claim a
complete run of that aggregate target; the focused three-lane oracle above is
the recorded evidence for this increment.
