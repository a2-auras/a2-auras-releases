"""Build an unsigned A2 Auras data pack offline with Python 3.11+."""
import argparse
from datetime import date
import gzip
import io
import json
from pathlib import Path
import re
import tomllib


ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = "A2-Auras-data.gz"
TABLES = ("abnormals.json", "skill_icons.json") + tuple(
    f"i18n/{kind}/{lang}.json"
    for kind in ("npcs", "skills", "abnormals") for lang in ("ru", "en")
)
LOCAL = ("durations.json", "observations.json", "search_aliases.json", "supplement.json")
INPUTS = {
    **{key: f"data/a2tools/{key}" for key in TABLES + LOCAL},
    "consumables.json": "data/consumables.json",
    "picker.json": "app/src/lib/picker.json",
    "effectGroups.json": "app/src/lib/effectGroups.json",
    "profile.toml": "protocol/profiles/default.toml",
}
CONFIG = "data/local/pack.json"
ADD = "data/local/additions.json"
FIX = "data/local/corrections.json"
SOURCES = (*INPUTS.values(), CONFIG, ADD, FIX, "tools/gamedata/build_pack.py")
PICKER = ("skills", "passives", "effects")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def parse(text, path):
    if isinstance(text, bytes):
        text = text.decode("utf-8")

    def unique(pairs):
        result = {}
        for key, value in pairs:
            check(key not in result, f"Duplicate key {key} in {path}")
            result[key] = value
        return result

    def invalid(value):
        raise ValueError(f"Invalid number {value} in {path}")

    try:
        return json.loads(text, object_pairs_hook=unique, parse_constant=invalid)
    except json.JSONDecodeError as error:
        raise ValueError(f"{path}: {error}") from error


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True,
                      allow_nan=False)


def validate_config(config):
    check(isinstance(config, dict) and config.keys() == {"version", "app"}, f"Invalid {CONFIG}")
    version = config["version"]
    check(isinstance(version, str) and re.fullmatch(r"[1-9][0-9]{3}(\.[1-9][0-9]*){3}", version),
          "Expected a data version YYYY.M.D.N")
    year, month, day, revision = map(int, version.split("."))
    date(year, month, day)
    check(revision <= 0xffffffff, "Revision too large")
    check(isinstance(config["app"], str)
          and re.fullmatch(r"\^(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", config["app"]),
          "Expected an app requirement ^X.Y.Z")


def number(value):
    return type(value) is int and 0 < value <= 0xffffffff


def valid_id(key):
    return bool(re.fullmatch(r"[1-9][0-9]{0,9}", key)) and number(int(key))


def label(value):
    return isinstance(value, str) and bool(value.strip())


def changes(sources):
    additions, corrections = (parse(sources[key], key) for key in (ADD, FIX))
    for edits in (additions, corrections):
        check(isinstance(edits, dict) and all(isinstance(v, dict) for v in edits.values()),
              "Expected changes keyed by table and ID")
    return additions, corrections


def conflicts(rows, additions, corrections):
    # Compare JSON types too. In Python the values true and 1 compare equal.
    for key, edit in corrections.items():
        check(isinstance(edit, dict) and edit.keys() == {"from", "to"},
              f"Expected from and to for correction {key}")
    return {key for key in additions if key in rows or key in corrections} | {
        key for key, edit in corrections.items()
        if key not in rows or compact(rows[key]) != compact(edit["from"])
    }


def check_ids(ids):
    check(isinstance(ids, list) and all(map(number, ids)) and ids == sorted(set(ids)),
          "Expected unique, sorted picker and group IDs")


def merge(tables, additions, corrections):
    """Apply edits to rows by ID. Nested picker lists act as membership tables."""
    touched = set()
    for table in sorted(additions.keys() | corrections.keys()):
        filename, _, kind = table.partition(":")
        if filename == "picker.json" and kind in PICKER:
            check_ids(tables[filename][kind])
            rows = {str(code): True for code in tables[filename][kind]}
        elif table == "abnormals.json":
            rows = tables[table]["abnormals"]
        elif table in TABLES + ("durations.json", "observations.json", "effectGroups.json"):
            rows = tables[table]
        else:
            raise ValueError(f"Unknown editable table {table}")
        extra, edits = additions.get(table, {}), corrections.get(table, {})
        problems = conflicts(rows, extra, edits)
        check(not problems, f"Conflicts in {table}: {', '.join(sorted(problems))}")
        rows.update(extra)
        for key, edit in edits.items():
            if edit["to"] is None:
                del rows[key]
            else:
                rows[key] = edit["to"]
        if kind:
            for key, value in rows.items():
                check(valid_id(key) and value is True, f"Invalid picker membership {table} {key}")
            tables[filename][kind] = sorted(map(int, rows))
        touched.add(filename)
    return touched


def validate_rows(tables):
    for table in TABLES + ("durations.json", "observations.json"):
        rows = tables[table]
        if table == "abnormals.json":
            rows = rows["abnormals"]
        check(isinstance(rows, dict) and (rows or table not in TABLES), f"Invalid {table}")
        for key, row in rows.items():
            check(valid_id(key), f"Invalid ID {key} in {table}")
            if table.startswith("i18n/npcs/"):
                valid = (isinstance(row, dict) and label(row.get("name"))
                         and row.keys() <= {"name", "isBoss", "isDummy", "tier", "category", "dungeonId"}
                         and all(type(row.get(k, False)) is bool for k in ("isBoss", "isDummy"))
                         and all(k not in row or label(row[k]) for k in ("tier", "category"))
                         and ("dungeonId" not in row or number(row["dungeonId"])))
            elif table == "abnormals.json":
                valid = (isinstance(row, dict) and bool(row) and row.keys() <= {"stacks", "icon"}
                         and ("icon" not in row or label(row["icon"]))
                         and ("stacks" not in row or number(row["stacks"]) and row["stacks"] > 1))
            elif table == "observations.json":
                valid = (isinstance(row, dict) and number(row.get("skill"))
                         and row.keys() <= {"skill", "duration_ms", "variant"}
                         and number(row.get("duration_ms", 1))
                         and number(row.get("variant", 1)) and row.get("variant", 1) <= 255)
            elif table == "durations.json":
                valid = (isinstance(row, dict) and all(valid_id(ms) and number(n)
                                                       for ms, n in row.items())
                         and sum(row.values()) >= 3)
            elif table == "skill_icons.json":
                valid = len(key) == 4 and label(row)
            else:
                valid = label(row)
            check(valid, f"Invalid record {table} {key}")
    for kind in ("skills", "abnormals", "npcs"):
        ru, en = (tables[f"i18n/{kind}/{lang}.json"] for lang in ("ru", "en"))
        missing = ru.keys() ^ en.keys()
        check(not missing, f"Unpaired translations in {kind}: {sorted(missing)[:10]}")
        if kind == "npcs":
            for key in ru:
                for flag in ("isBoss", "isDummy"):
                    check(ru[key].get(flag, False) == en[key].get(flag, False),
                          f"Different {flag} in NPC translations {key}")
    check(isinstance(tables["consumables.json"], list), "Expected a list in consumables.json")
    seen = set()
    for row in tables["consumables.json"]:
        check(isinstance(row, dict) and row.keys() == {"skill", "name", "cooldown_ms", "icon"}
              and number(row["skill"]) and row["skill"] not in seen and number(row["cooldown_ms"])
              and label(row["name"]) and label(row["icon"]), "Invalid or duplicate consumable")
        seen.add(row["skill"])


def names(tables, kind, folder):
    """Resolve extra names and Russian placeholder translations as in the catalog."""
    ru, en = (tables[f"i18n/{folder}/{lang}.json"].copy() for lang in ("ru", "en"))
    supplement = tables["supplement.json"]
    extra = supplement[f"extra_{kind}s"]
    for row in extra:
        for key in map(str, row["ids"]):
            en.setdefault(key, row["en"])
    for row in extra + supplement[f"{kind}_translations"]:
        for key in map(str, row["ids"]):
            if en.get(key) == row["en"] and ru.get(key) in (None, row["en"]):
                ru[key] = row["ru"]
    return ru, en


def validate_picker(tables):
    picker = tables["picker.json"]
    groups = tables["effectGroups.json"]
    check(isinstance(picker, dict) and picker.keys() == set(PICKER), "Invalid picker.json")
    check(isinstance(groups, dict), "Invalid effectGroups.json")
    for name, ids in groups.items():
        check(label(name) and isinstance(ids, list) and 2 <= len(ids) <= 64,
              f"Invalid group {name}")
    for ids in (*picker.values(), *groups.values()):
        check_ids(ids)
    for kind, table, codes in (
        ("skill", "skills", picker["skills"] + picker["passives"]),
        ("effect", "abnormals", picker["effects"] + [i for ids in groups.values() for i in ids]),
    ):
        check(len(codes) == len(set(codes)), f"Overlapping choices for {kind}")
        for labels in names(tables, kind, table):
            for code in codes:
                check(label(labels.get(str(code))), f"Missing picker label for {kind} {code}")
            if kind == "effect":
                for name, ids in groups.items():
                    check(len({labels[str(i)] for i in ids}) == 1, f"Different labels in {name}")
    for code in picker["skills"] + picker["passives"]:
        if 10_000_000 <= code < 100_000_000:
            step = 100 if code // 10_000 % 100 == 0 else 10_000
            check(code % step == 0, f"Expected a base cooldown ID in picker.json for {code}")


def build(sources):
    config = parse(sources[CONFIG], CONFIG)
    validate_config(config)
    files = {key: sources[path].decode("utf-8") for key, path in INPUTS.items()}
    tables = {key: parse(text, key) for key, text in files.items() if key.endswith(".json")}
    profile = tomllib.loads(files["profile.toml"])
    check(profile.keys() <= {"name", "opcodes"}, "Unexpected profile fields")
    opcodes = profile.get("opcodes")
    check(isinstance(opcodes, dict) and opcodes
          and len(set(map(str.upper, opcodes))) == len(opcodes)
          and all(re.fullmatch("[0-9a-fA-F]{2} [0-9a-fA-F]{2}", k) and label(v)
                  for k, v in opcodes.items()), "Invalid profile opcodes")
    touched = merge(tables, *changes(sources))
    validate_rows(tables)
    validate_picker(tables)
    for key in touched:
        files[key] = compact(tables[key])
    raw = compact({"schema": 1, **config, "files": files}).encode()
    check(len(raw) <= 64 * 1024 * 1024, "Data JSON exceeds 64 MiB")
    # GzipFile also fixes the OS byte on Python 3.11 and 3.12.
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb", compresslevel=9, mtime=0) as archive:
        archive.write(raw)
    compressed = buffer.getvalue()
    check(len(compressed) <= 16 * 1024 * 1024, "Pack exceeds 16 MiB")
    return compressed


def read_sources(root):
    sources = {}
    root = root.resolve(strict=True)
    for rel in SOURCES:
        path = root / rel
        check(path.resolve(strict=True) == path and path.is_file(), f"Unsafe source {rel}")
        sources[rel] = path.read_bytes()
    return sources


def write_new(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as file:
        file.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help=f"Directory for {ARCHIVE}")
    parser.add_argument("--export", type=Path, help="New or empty directory for standalone sources")
    args = parser.parse_args()
    try:
        sources = read_sources(ROOT)
        packed = build(sources)
        target = args.output / ARCHIVE
        if args.export:
            check(args.export.resolve() not in target.resolve().parents,
                  "Keep output outside the source export")
            check(not args.export.exists() or not any(args.export.iterdir()),
                  "Choose an empty export directory")
        write_new(target, packed)
        if args.export:
            for rel in SOURCES:
                write_new(args.export / rel, sources[rel])
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as error:
        parser.error(str(error))
    print(target)


if __name__ == "__main__":
    main()
