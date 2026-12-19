#!/usr/bin/env python3
"""Independent SQLite-backed oracle for the intentionally small store SQL API.

Run from any directory with Python 3: this writes the pinned fixture beside the
Sayanox test. SQLite supplies the positive SELECT/INSERT/UPDATE/DELETE results;
the explicitly unsupported/invalid cases are pinned as refusals because SQLite
is intentionally more permissive than the Sayanox subset.
"""

from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]


def rows_text(rows: list[tuple[str, str]]) -> str:
    return "\n".join(f"{a},{b}" for a, b in rows)


con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE rows (c0 TEXT NOT NULL, c1 TEXT NOT NULL)")
con.executemany(
    "INSERT INTO rows VALUES (?, ?)",
    [("1", "Ana"), ("2", "Bob"), ("3", "O'Reilly")],
)

all_before = con.execute("SELECT rowid, c0, c1 FROM rows ORDER BY rowid").fetchall()
insert_rows = [(c0, c1) for _, c0, c1 in all_before]
ge_rows = con.execute(
    "SELECT rowid FROM rows WHERE c0 >= '2' ORDER BY rowid"
).fetchall()
all_hits = con.execute("SELECT rowid FROM rows ORDER BY rowid").fetchall()
first_name = con.execute(
    "SELECT c1 FROM rows WHERE c0 >= '2' ORDER BY rowid LIMIT 1"
).fetchone()[0]

con.execute("UPDATE rows SET c1 = 'Bobby' WHERE c0 = '2'")
updated = con.execute("SELECT c0, c1 FROM rows ORDER BY rowid").fetchall()
con.execute("DELETE FROM rows WHERE c0 = '1'")
after_delete = con.execute("SELECT c0, c1 FROM rows ORDER BY rowid").fetchall()
quoted = con.execute(
    "SELECT c0, c1 FROM rows WHERE c1 = 'O''Reilly' ORDER BY rowid"
).fetchall()
quoted_index = next(i for i, row in enumerate(after_delete) if row in quoted)

# The Sayanox API is functional: query a fresh copy of the initial table for
# these observations, just as its source state `t` remains unchanged.
source_rows = [(c0, c1) for _, c0, c1 in all_before]
no_match_rows = con.execute("SELECT COUNT(*) FROM rows WHERE c0 = '99'").fetchone()[0]
assert len(source_rows) == 3 and no_match_rows == 0

# These exact statements are deliberately outside the documented grammar,
# exceed a documented bound, or use a cell encoding the backing row format cannot
# represent. They are refusal controls, not requests for SQLite compatibility.
negative_controls = {
    "refuse.input-limit": "SELECT " + "x" * 4100,
    "refuse.literal-limit": "SELECT * FROM rows WHERE c0='" + "x" * 1025 + "'",
    "refuse.control-cell": "INSERT INTO rows VALUES ('4','line\nbreak')",
    "refuse.lowercase": "select * from rows",
    "refuse.table": "SELECT * FROM other",
    "refuse.delete.no.where": "DELETE FROM rows",
    "refuse.multi": "SELECT * FROM rows WHERE c0='2'; DELETE FROM rows WHERE c0='3'",
    "refuse.or": "SELECT * FROM rows WHERE c0='2' OR c0='3'",
    "refuse.unclosed": "SELECT * FROM rows WHERE c1='Bob",
    "refuse.column": "SELECT * FROM rows WHERE c9='2'",
    "refuse.arity": "INSERT INTO rows VALUES ('4')",
    "refuse.comma-cell": "INSERT INTO rows VALUES ('4','a,b')",
    "refuse.invalid-op": "SELECT * FROM rows WHERE c0 <> = '1'",
}
assert len(negative_controls) == 13

lines = [
    f"insert.rows={len(insert_rows)}",
    f"insert.data={rows_text(insert_rows)}",
    "select.ge.hits=" + ",".join(str(rowid - 1) for (rowid,) in ge_rows),
    f"select.first.name={first_name}",
    "select.all=" + ",".join(str(rowid - 1) for (rowid,) in all_hits),
    f"update.data={rows_text(updated)}",
    f"delete.rows={len(after_delete)}",
    f"delete.data={rows_text(after_delete)}",
    f"select.escaped-quote={quoted_index}",
    f"functional.source.rows={len(source_rows)}",
    f"functional.source.first={source_rows[0][1]}",
    f"delete.no-match.rows={len(source_rows)}",
]
lines.extend(f"{name}=1" for name in negative_controls)
lines.append("sql-done")
output = "\n".join(lines) + "\n"
(ROOT / "selfhost/stdlib_store_sql.want").write_text(output, encoding="utf-8")
print(output, end="")
