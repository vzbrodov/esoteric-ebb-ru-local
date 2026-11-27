"""Deploy localization/Russian CSVs into the Steam game's StreamingAssets/Localization folder."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from common import CSV_FILES, DEFAULT_GAME_LOC, RU_DIR


def main() -> int:
    parser = argparse.ArgumentParser(description="Deploy Russian CSVs to game folder.")
    parser.add_argument("--game-loc", type=Path, default=DEFAULT_GAME_LOC)
    parser.add_argument("--ru-dir", type=Path, default=RU_DIR)
    parser.add_argument("--folder-name", default="Russian")
    args = parser.parse_args()

    if "template" in args.folder_name.lower():
        raise SystemExit("Folder name must NOT contain 'Template' per _Localization_Guide.txt")
    if args.folder_name.lower() in {"official", "tools"}:
        raise SystemExit(f"Refusing to overwrite protected folder '{args.folder_name}'")
    if not args.game_loc.is_dir():
        raise SystemExit(f"Game Localization directory not found: {args.game_loc}")

    dest_dir = args.game_loc / args.folder_name
    dest_dir.mkdir(parents=True, exist_ok=True)

    for filename in CSV_FILES:
        src = args.ru_dir / filename
        if not src.exists():
            raise SystemExit(f"Missing source CSV: {src}")
        shutil.copy2(src, dest_dir / filename)

    print(f"Deployed {len(CSV_FILES)} CSV files -> {dest_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
