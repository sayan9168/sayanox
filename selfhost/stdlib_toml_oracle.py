#!/usr/bin/env python3
"""Regenerate the TOML subset oracle with Python's independent tomllib parser."""

from pathlib import Path
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
CANONICAL_PATH = ROOT / "selfhost/stdlib_toml_canonical.toml"
WANT_PATH = ROOT / "selfhost/stdlib_toml.want"
source = (ROOT / "selfhost/stdlib_toml_fixture.toml").read_bytes()
data = tomllib.loads(source.decode("utf-8"))
server = data["server"]


def toml_kind(value: object) -> str:
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    raise AssertionError(f"fixture value outside the documented subset: {type(value)}")


def quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    escaped = escaped.replace("\b", "\\b").replace("\t", "\\t")
    escaped = escaped.replace("\n", "\\n").replace("\f", "\\f").replace("\r", "\\r")
    return f'"{escaped}"'


def render(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return quote(value)
    if isinstance(value, list):
        return "[" + ", ".join(render(item) for item in value) + "]"
    raise AssertionError(type(value))


# Build a small independent canonical representation from tomllib's parsed data.
# The result is re-parsed by tomllib, then compared byte-for-byte with toml_write.
lines = [f"{key} = {render(value)}" for key, value in data.items() if key != "server"]
lines.append("")
lines.append("[server]")
lines.extend(f"{key} = {render(value)}" for key, value in server.items())
canonical = "\n".join(lines) + "\n"
assert tomllib.loads(canonical) == data

names = data["names"]
tags = server["tags"]
entries = len(data) - 1 + len(server)
assert entries == 17
assert [toml_kind(item) for item in names] == ["string", "string", "integer", "boolean"]
assert data["empty"] == "" and data["empty_array"] == []

# Unsupported syntax and resource-limit controls are deliberately refused even
# when a more complete TOML implementation accepts a particular construct.
negative_controls = [
    "refuse.duplicate-key",
    "refuse.duplicate-table",
    "refuse.empty-table",
    "refuse.quoted-key",
    "refuse.dotted-key",
    "refuse.array-table",
    "refuse.float",
    "refuse.leading-zero",
    "refuse.nested-array",
    "refuse.unclosed-string",
    "refuse.surrogate-escape",
    "refuse.empty-string-nul",
    "refuse.string-limit",
    "refuse.array-limit",
    "refuse.integer-max-overflow",
    "refuse.integer-min-underflow",
    "refuse.line-limit",
    "refuse.file-limit",
]

out = [
    "toml.valid=1",
    f"toml.entries={entries}",
    f"toml.title.type={toml_kind(data['title'])}",
    f"toml.title={data['title']}",
    f"toml.enabled.type={toml_kind(data['enabled'])}",
    f"toml.enabled={str(data['enabled']).lower()}",
    f"toml.count.type={toml_kind(data['count'])}",
    f"toml.count={data['count']}",
    f"toml.negative={data['negative']}",
    f"toml.big={data['big']}",
    f"toml.minimum={data['minimum']}",
    f"toml.literal={data['literal']}",
    f"toml.names.count={len(names)}",
    f"toml.names.0={toml_kind(names[0])}:{names[0]}",
    f"toml.names.2={toml_kind(names[2])}:{names[2]}",
    f"toml.names.3={toml_kind(names[3])}:{str(names[3]).lower()}",
    f"toml.escaped.bytes={len(data['escaped'].encode('utf-8'))}",
    f"toml.escaped={data['escaped']}",
    f"toml.unicode={data['unicode']}",
    f"toml.label={data['label']}",
    f"toml.rocket.bytes={len(data['rocket'].encode('utf-8'))}",
    f"toml.empty.type={toml_kind(data['empty'])}",
    f"toml.empty={data['empty']}",
    f"toml.empty_array.type={toml_kind(data['empty_array'])}",
    f"toml.empty_array.count={len(data['empty_array'])}",
    f"toml.server.host={server['host']}",
    f"toml.server.port={server['port']}",
    f"toml.server.tags.count={len(tags)}",
    f"toml.server.tags.1={tags[1]}",
    "toml.write.valid=1",
    "toml.write.matches-independent=1",
    f"toml.roundtrip.entries={entries}",
    f"toml.roundtrip.title={data['title']}",
    f"toml.roundtrip.escaped.bytes={len(data['escaped'].encode('utf-8'))}",
    f"toml.roundtrip.unicode={data['unicode']}",
    f"toml.roundtrip.empty.bytes={len(data['empty'].encode('utf-8'))}",
    f"toml.roundtrip.empty_array.count={len(data['empty_array'])}",
    f"toml.roundtrip.names.3={str(names[3]).lower()}",
    "toml.crlf=1",
    "toml.crlf.value=true",
    "toml.empty.document=1",
    "toml.string.max=1",
    "toml.array.max=64",
]
out.extend(f"{name}=1" for name in negative_controls)
out.append("toml-done")

text = "\n".join(out) + "\n"
if len(sys.argv) == 2 and sys.argv[1] == "--check":
    if not CANONICAL_PATH.is_file() or CANONICAL_PATH.read_text(encoding="utf-8") != canonical:
        raise SystemExit("TOML canonical fixture is stale; rerun without --check")
    if not WANT_PATH.is_file() or WANT_PATH.read_text(encoding="utf-8") != text:
        raise SystemExit("TOML oracle is stale; rerun without --check")
elif len(sys.argv) == 1:
    CANONICAL_PATH.write_text(canonical, encoding="utf-8")
    WANT_PATH.write_text(text, encoding="utf-8")
else:
    raise SystemExit("usage: stdlib_toml_oracle.py [--check]")
print(text, end="")
