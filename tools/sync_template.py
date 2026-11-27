"""Initialize or update localization/Russian CSVs from the game's Template folder."""

from __future__ import annotations

import argparse
from pathlib import Path

from common import (
    CSV_FILES,
    DEFAULT_GAME_LOC,
    LANG_CODE,
    RU_DIR,
    read_csv,
    write_csv,
)


def sync_file(filename: str, template_dir: Path, ru_dir: Path) -> tuple[int, int]:
    """Sync one CSV file from Template while preserving existing RU translations."""
    tmpl_rows = read_csv(template_dir / filename)
    if not tmpl_rows:
        raise ValueError(f"Empty template CSV: {filename}")

    existing_by_key: dict[str, str] = {}
    ru_path = ru_dir / filename
    if ru_path.exists():
        old_rows = read_csv(ru_path)
        for row in old_rows[1:]:
            if row and row[0] and len(row) == len(old_rows[0]) and row[-1] != "":
                existing_by_key[row[0]] = row[-1]

    out_rows: list[list[str]] = []
    header = list(tmpl_rows[0])
    header[-1] = LANG_CODE
    out_rows.append(header)

    preserved = 0
    for row in tmpl_rows[1:]:
        new_row = list(row)
        key = new_row[0] if new_row else ""
        if key and key in existing_by_key:
            new_row[-1] = existing_by_key[key]
            preserved += 1
        elif filename == "MiscTexts.csv" and key == "LanguageDropdown":
            new_row[-1] = "Русский"
        elif filename == "MiscTexts.csv" and key == "FallbackLanguage":
            new_row[-1] = "EN"
        elif filename == "Glossary.csv" and key == "Glossary_GlobalMatchRule":
            new_row[-1] = "-wordBoundary:0:2"
        out_rows.append(new_row)

    write_csv(ru_path, out_rows)
    return len(out_rows) - 1, preserved


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync Russian CSVs from game Template.")
    parser.add_argument("--game-loc", type=Path, default=DEFAULT_GAME_LOC)
    parser.add_argument("--ru-dir", type=Path, default=RU_DIR)
    args = parser.parse_args()

    template_dir = args.game_loc / "Template"
    if not template_dir.is_dir():
        raise SystemExit(f"Template folder not found: {template_dir}")

    for filename in CSV_FILES:
        total, preserved = sync_file(filename, template_dir, args.ru_dir)
        print(f"Synced {filename:16s} rows={total:6d} preserved={preserved:6d}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
