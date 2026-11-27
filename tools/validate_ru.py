"""Validate localization/Russian CSV integrity, tags, placeholders, and progress."""

from __future__ import annotations

import argparse
from pathlib import Path

from common import (
    CSV_FILES,
    DEFAULT_GAME_LOC,
    LANG_CODE,
    RU_DIR,
    is_control_key,
    read_csv,
    validate_translation_pair,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Russian localization CSVs.")
    parser.add_argument("--game-loc", type=Path, default=DEFAULT_GAME_LOC)
    parser.add_argument("--ru-dir", type=Path, default=RU_DIR)
    parser.add_argument("--max-errors", type=int, default=50)
    args = parser.parse_args()

    official_dir = args.game_loc / "Official"
    template_dir = args.game_loc / "Template"

    errors: list[str] = []
    total_translatable_rows = 0
    total_done_rows = 0
    total_en_words = 0
    total_done_words = 0

    print(f"{'File':16s} {'Rows':>7s} {'Done':>7s} {'Row%':>6s} {'Words':>8s} {'DoneW':>8s} {'Word%':>6s}")
    print("-" * 66)

    for filename in CSV_FILES:
        ru_path = args.ru_dir / filename
        off_path = official_dir / filename
        tmpl_path = template_dir / filename

        if not ru_path.exists():
            errors.append(f"Missing file: {ru_path}")
            continue

        ru_rows = read_csv(ru_path)
        off_rows = read_csv(off_path)
        tmpl_rows = read_csv(tmpl_path)

        if len(ru_rows) != len(tmpl_rows):
            errors.append(f"{filename}: row count mismatch RU={len(ru_rows)} Template={len(tmpl_rows)}")
            continue

        if ru_rows[0][:-1] != tmpl_rows[0][:-1] or ru_rows[0][-1] != LANG_CODE:
            errors.append(f"{filename}: invalid header {ru_rows[0]} (expected last col {LANG_CODE})")

        en_col = off_rows[0].index("EN")
        file_rows = 0
        file_done_rows = 0
        file_words = 0
        file_done_words = 0

        for idx in range(1, len(ru_rows)):
            r_ru = ru_rows[idx]
            r_tmpl = tmpl_rows[idx]
            r_off = off_rows[idx]

            if len(r_ru) != len(ru_rows[0]):
                errors.append(f"{filename}:{idx+1}: column count {len(r_ru)} != {len(ru_rows[0])}")
                continue
            if r_ru[:-1] != r_tmpl[:-1]:
                errors.append(f"{filename}:{idx+1}: metadata/key mismatch RU={r_ru[:-1]} Template={r_tmpl[:-1]}")
                continue

            key = r_ru[0]
            en_text = r_off[en_col] if len(r_off) > en_col else ""
            ru_text = r_ru[-1]

            if not is_control_key(key) and en_text.strip():
                w = len(en_text.split())
                file_rows += 1
                file_words += w
                if ru_text.strip():
                    file_done_rows += 1
                    file_done_words += w

            errors.extend(validate_translation_pair(key, en_text, ru_text))

        total_translatable_rows += file_rows
        total_done_rows += file_done_rows
        total_en_words += file_words
        total_done_words += file_done_words

        row_pct = (100.0 * file_done_rows / file_rows) if file_rows else 100.0
        word_pct = (100.0 * file_done_words / file_words) if file_words else 100.0
        print(
            f"{filename:16s} {file_rows:7d} {file_done_rows:7d} {row_pct:5.1f}% "
            f"{file_words:8d} {file_done_words:8d} {word_pct:5.1f}%"
        )

    print("-" * 66)
    tot_rpct = (100.0 * total_done_rows / total_translatable_rows) if total_translatable_rows else 0.0
    tot_wpct = (100.0 * total_done_words / total_en_words) if total_en_words else 0.0
    print(
        f"{'TOTAL':16s} {total_translatable_rows:7d} {total_done_rows:7d} {tot_rpct:5.1f}% "
        f"{total_en_words:8d} {total_done_words:8d} {tot_wpct:5.1f}%"
    )

    if errors:
        print(f"\nERRORS FOUND: {len(errors)}")
        for err in errors[: args.max_errors]:
            print(" -", err)
        return 1

    print("\nValidation OK: 0 structural/tag/placeholder errors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
