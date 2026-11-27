"""Apply a translated JSON batch to localization/Russian/<File>.csv with validation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from common import (
    DEFAULT_GAME_LOC,
    RU_DIR,
    read_csv,
    validate_translation_pair,
    write_csv,
)


def load_translations(path: Path) -> dict[str, str]:
    """Load key->ru mapping from either a JSON object or list of {key, ru} records."""
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(data, dict):
        return {str(k): str(v) for k, v in data.items()}
    if isinstance(data, list):
        mapping: dict[str, str] = {}
        for item in data:
            if not isinstance(item, dict) or "key" not in item or "ru" not in item:
                raise ValueError(f"Invalid record in {path}: {item!r}")
            mapping[str(item["key"])] = str(item["ru"])
        return mapping
    raise ValueError(f"Unsupported JSON root type in {path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Apply translated JSON batch to RU CSV.")
    parser.add_argument("--file", required=True, help="CSV filename, e.g. UIElements.csv")
    parser.add_argument("--in", dest="input_path", type=Path, required=True)
    parser.add_argument("--force", action="store_true", help="Write even if tag/placeholder warnings occur")
    parser.add_argument("--game-loc", type=Path, default=DEFAULT_GAME_LOC)
    parser.add_argument("--ru-dir", type=Path, default=RU_DIR)
    args = parser.parse_args()

    translations = load_translations(args.input_path)
    off_rows = read_csv(args.game_loc / "Official" / args.file)
    ru_path = args.ru_dir / args.file
    ru_rows = read_csv(ru_path)
    en_col = off_rows[0].index("EN")

    key_to_idx: dict[str, int] = {}
    for idx in range(1, len(ru_rows)):
        key = ru_rows[idx][0]
        if key:
            key_to_idx[key] = idx

    unknown = [k for k in translations if k not in key_to_idx]
    if unknown:
        raise SystemExit(f"Unknown keys in {args.input_path}: {unknown[:10]} (total {len(unknown)})")

    errors: list[str] = []
    updated = 0
    for key, ru_text in translations.items():
        if not ru_text:
            continue
        idx = key_to_idx[key]
        en_text = off_rows[idx][en_col] if len(off_rows[idx]) > en_col else ""
        errors.extend(validate_translation_pair(key, en_text, ru_text))
        ru_rows[idx][-1] = ru_text
        updated += 1

    if errors and not args.force:
        print(f"VALIDATION FAILED ({len(errors)} errors), aborting write:")
        for err in errors[:30]:
            print(" -", err)
        return 1

    write_csv(ru_path, ru_rows)
    print(f"Applied {updated} translations -> {ru_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
