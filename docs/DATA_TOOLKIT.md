# Sayanox Data Toolkit

`stdlib/data_toolkit.sa` is a small, bounded **pure Sayanox** toolkit for
header-based CSV analysis. It composes the existing CSV table/query, exact
decimal, JSON writer and UTF-8 modules; it does not duplicate them or call an
external data-processing library. It is not a database, streaming engine,
spreadsheet or replacement for `stdlib/data_analysis.sa`'s numeric-list API.

## Getting started

```sayanox
use "stdlib/csv.sa"
use "stdlib/csv_table.sa"
use "stdlib/decimal.sa"
use "stdlib/csv_query.sa"
use "stdlib/json_write.sa"
use "stdlib/utf8.sa"
use "stdlib/data_toolkit.sa"

hold sales = sdt_load("team,amount\nred,0.1\nblue,2\nred,0.2\n")
show sdt_count(sales)
show sdt_summary(sales, "amount", 2)
show sdt_json(sdt_filter(sales, "team", "red"))
```

See `examples/data_toolkit.sa`. For example, `./sx native
examples/data_toolkit.sa /tmp/data-demo` builds it with the repository's
x86-64 native AOT toolchain. `show` adds a newline to each result.

## API

A **table** is the packed representation from `csv_table.sa`, not raw CSV.
It must have a nonempty first row with nonempty, unique column names; every
data row must have the same number of cells. Names and text comparisons are
case-sensitive byte comparisons. All operations leave their input unchanged.

| Function | Result |
| --- | --- |
| `sdt_load(csv)` / `sdt_load_d(text, delimiter)` | Parse CSV or an explicit single-byte CSV dialect; return `!` on error. |
| `sdt_valid(table)` | 1 for a valid table, otherwise 0. |
| `sdt_count(table)` / `sdt_column(table, name)` | Data-row count or zero-based column index; -1 on invalid/missing input. |
| `sdt_csv(table, delimiter)` | Serialize with the chosen delimiter and CRLF separators; `!` on error. |
| `sdt_filter(table, name, value)` | Exact-match rows, preserving the header and input order; `!` on error. |
| `sdt_distinct(table, name)` | First row for each distinct key, preserving order; `!` on error. |
| `sdt_select(table, names)` | Select named columns in order; pass a packed field sequence such as `csv_parse_row("amount,team")`. Missing/duplicate names and malformed selections return `!`. |
| `sdt_sort(table, name, descending)` | Stable **bytewise**, not numerical or locale-aware, sorting; `descending` is 0 or 1. `!` on error. |
| `sdt_group_sum(table, key, value)` | Stable first-seen grouping with exact decimal sums; `!` on error. Key and value must be different columns. |
| `sdt_summary(table, name, places)` | JSON object with `column`, `count`, `sum`, `min`, `max`, `mean`; empty string on error or no data rows. |
| `sdt_json(table)` | JSON array of objects; every cell is a JSON **string**, without type inference. Empty string on error; a header-only table produces `[]`. |

A header-only table is valid. In particular, `sdt_filter` with no matches
returns that header-only table. Check the documented sentinel before using a
result: an empty string is not a valid summary or JSON array, and `!` is not a
valid packed table. Empty CSV input, duplicate or empty headers, malformed
frames, malformed CSV and unequal row widths are errors.

`summary` and `group_sum` accept only `decimal.sa`'s decimal grammar: optional
minus, digits, and optional fractional digits. There is no exponent, `+`,
whitespace trimming, implicit null handling or binary floating-point
conversion. The maximum is 256 decimal digits; invalid input or overflowing
arithmetic fails. Mean accepts 0–255 integer decimal places and uses nearest,
ties-away-from-zero rounding. JSON summary numbers contain the exact decimal
text, but a downstream JSON consumer might round them when parsing.

## Bounds and portability

Tables inherit `csv_table.sa`'s caps: **1024 rows including the header**, 1024
columns and 262144 packed bytes. CSV/JSON serialization is also capped at
262144 bytes. JSON output requires valid UTF-8; each JSON key and value, and a
summary's column name, must pass `utf8.sa`'s 65536-byte validation limit.
Other table operations are byte-oriented and do not require UTF-8. No NUL-byte
support is claimed. Repeated scans and string copies make this an in-memory
small-data API, not a large-file or constant-memory implementation.

The source and its dependencies are Sayanox. The acceptance fixture
`selfhost/stdlib_data_toolkit_test.sa` has a checked-in hand-calculated oracle
and is wired into `test-stdlib-next` for seed-min, gen2 and x86-64 native AOT.
The full target passed locally on 2026-12-06, including the toolkit on all
three lanes; an earlier attempt had timed out. This library is not claimed to
run on `native32`: that backend still has R02 limitations, including
list parameters/results and double-call/list/index support on AArch64/RV64IM
(whose scalar run-time-FP slice does not make the toolkit's full surface
native32-compatible).

A separate local integration probe also compared CSV parsing, JSON export and
exact sums/means/grouping against Python's `csv`, `json` and `decimal` modules;
Python was used only as a test oracle, not as a library dependency.
