"""Export untranslated (or filtered) rows from a localization CSV to JSON with context."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from common import DEFAULT_GAME_LOC, RU_DIR, is_control_key, read_csv


def main() -> int:
    parser = argparse.ArgumentParser(description="Export translation batch JSON.")
    parser.add_argument("--file", required=True, help="CSV filename, e.g. UIElements.csv or Dialogs.csv")
    parser.add_argument("--area", help="Filter Dialogs.csv by Area column")
    parser.add_argument("--prefix", help="Filter by Key/ID prefix")
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--limit", type=int, default=0, help="0 means all matching rows")
    parser.add_argument("--include-done", action="store_true", help="Include already translated rows")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--game-loc", type=Path, default=DEFAULT_GAME_LOC)
    parser.add_argument("--ru-dir", type=Path, default=RU_DIR)
    args = parser.parse_args()

    off_rows = read_csv(args.game_loc / "Official" / args.file)
    ru_rows = read_csv(args.ru_dir / args.file)
    hdr_off = off_rows[0]
    hdr_ru = ru_rows[0]

    en_col = hdr_off.index("EN")
    area_col = hdr_ru.index("Area") if "Area" in hdr_ru else None
    speaker_col = hdr_ru.index("Speaker") if "Speaker" in hdr_ru else None
    type_col = hdr_ru.index("Type") if "Type" in hdr_ru else None
    gdata_col = hdr_ru.index("GAME_DATA") if "GAME_DATA" in hdr_ru else None

    items = []
    for idx in range(1, len(ru_rows)):
        r_ru = ru_rows[idx]
        r_off = off_rows[idx]
        key = r_ru[0]
        if is_control_key(key):
            continue
        en_text = r_off[en_col] if len(r_off) > en_col else ""
        if not en_text.strip():
            continue
        ru_text = r_ru[-1]
        if not args.include_done and ru_text.strip():
            continue
        if args.area and area_col is not None and r_ru[area_col] != args.area:
            continue
        if args.prefix and not key.startswith(args.prefix):
            continue

        entry: dict[str, object] = {
            "row": idx,
            "key": key,
            "en": en_text,
            "ru": ru_text,
        }
        if area_col is not None and r_ru[area_col]:
            entry["area"] = r_ru[area_col]
        if speaker_col is not None and r_ru[speaker_col]:
            entry["speaker"] = r_ru[speaker_col]
        if type_col is not None and r_ru[type_col]:
            entry["type"] = r_ru[type_col]
        if gdata_col is not None and r_ru[gdata_col]:
            entry["game_data"] = r_ru[gdata_col]
        items.append(entry)

    sliced = items[args.offset :]
    if args.limit > 0:
        sliced = sliced[: args.limit]

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(sliced, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Exported {len(sliced)} rows (of {len(items)} matching) -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
