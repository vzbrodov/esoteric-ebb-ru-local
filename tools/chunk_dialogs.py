"""Split Dialogs.csv into scene-grouped JSON chunks with EN+CH+context and merge validated translations."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

from common import (
    DEFAULT_GAME_LOC,
    RU_DIR,
    read_csv,
    validate_translation_pair,
    write_csv,
)


def scene_prefix(key: str) -> str:
    """Return the first two underscore tokens as a scene identifier."""
    parts = key.split("_")
    return "_".join(parts[:2]) if len(parts) >= 2 else key


def cmd_split(args: argparse.Namespace) -> int:
    off_rows = read_csv(args.game_loc / "Official" / "Dialogs.csv")
    ru_rows = read_csv(args.ru_dir / "Dialogs.csv")

    en_col = off_rows[0].index("EN")
    ch_col = off_rows[0].index("CH") if "CH" in off_rows[0] else None
    area_col = ru_rows[0].index("Area")
    spk_col = ru_rows[0].index("Speaker")
    type_col = ru_rows[0].index("Type")

    wanted = [a.strip() for a in args.areas.split(",") if a.strip()]
    wanted_set = set(wanted)

    by_area: dict[str, list[dict[str, str]]] = defaultdict(list)
    for idx in range(1, len(ru_rows)):
        r_ru = ru_rows[idx]
        r_off = off_rows[idx]
        area = r_ru[area_col].strip()
        if wanted_set and area not in wanted_set:
            continue
        en_text = r_off[en_col] if len(r_off) > en_col else ""
        if not en_text.strip():
            continue
        if not args.include_done and r_ru[-1].strip():
            continue
        ch_text = r_off[ch_col] if (ch_col is not None and len(r_off) > ch_col) else ""
        by_area[area].append(
            {
                "key": r_ru[0],
                "speaker": r_ru[spk_col],
                "type": r_ru[type_col],
                "en": en_text,
                "ch": ch_text,
            }
        )

    out_root: Path = args.out_dir
    out_root.mkdir(parents=True, exist_ok=True)
    manifest: list[dict[str, object]] = []

    ordered_areas = wanted if wanted else sorted(by_area.keys())
    for area in ordered_areas:
        rows = by_area.get(area, [])
        if not rows:
            continue

        groups: list[list[dict[str, str]]] = []
        current_pfx = None
        for item in rows:
            pfx = scene_prefix(item["key"])
            if pfx != current_pfx:
                groups.append([item])
                current_pfx = pfx
            else:
                groups[-1].append(item)

        chunks: list[list[dict[str, str]]] = []
        buf: list[dict[str, str]] = []
        for grp in groups:
            if len(grp) > args.max_rows:
                if buf:
                    chunks.append(buf)
                    buf = []
                for start in range(0, len(grp), args.max_rows):
                    chunks.append(grp[start : start + args.max_rows])
            elif buf and len(buf) + len(grp) > args.max_rows:
                chunks.append(buf)
                buf = list(grp)
            else:
                buf.extend(grp)
        if buf:
            chunks.append(buf)

        area_dir = out_root / area
        area_dir.mkdir(parents=True, exist_ok=True)
        prev_chunk: list[dict[str, str]] = []
        for i, chunk in enumerate(chunks, start=1):
            chunk_name = f"{area}_{i:03d}"
            in_file = area_dir / f"{chunk_name}.json"
            first_pfx = scene_prefix(chunk[0]["key"])
            same_scene_tail = [it for it in prev_chunk if scene_prefix(it["key"]) == first_pfx]
            context_prev = same_scene_tail[-8:] if same_scene_tail else prev_chunk[-4:]
            payload = {
                "area": area,
                "chunk": chunk_name,
                "context_prev": context_prev,
                "items": chunk,
            }
            in_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            manifest.append(
                {
                    "area": area,
                    "chunk": chunk_name,
                    "count": len(chunk),
                    "in_path": str(in_file),
                }
            )
            prev_chunk = chunk
        print(f"{area}: {len(rows)} rows -> {len(chunks)} chunks")

    manifest_path = out_root / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Total chunks: {len(manifest)} -> {manifest_path}")
    return 0


def cmd_check_file(args: argparse.Namespace) -> int:
    off_rows = read_csv(args.game_loc / "Official" / "Dialogs.csv")
    en_col = off_rows[0].index("EN")
    key_to_en = {r[0]: (r[en_col] if len(r) > en_col else "") for r in off_rows[1:] if r[0]}

    raw_in = json.loads(args.in_file.read_text(encoding="utf-8-sig"))
    in_items = raw_in["items"] if isinstance(raw_in, dict) and "items" in raw_in else raw_in
    expected_keys = [item["key"] for item in in_items]

    raw = json.loads(args.ru_file.read_text(encoding="utf-8-sig"))
    if isinstance(raw, dict):
        ru_map = {str(k): str(v) for k, v in raw.items()}
    elif isinstance(raw, list):
        ru_map = {str(x["key"]): str(x["ru"]) for x in raw}
    else:
        print("FAIL: JSON root must be object or list")
        return 1

    errors: list[str] = []
    missing = [k for k in expected_keys if not ru_map.get(k, "").strip()]
    if missing:
        errors.append(f"Missing or empty translations for {len(missing)} keys: {missing[:5]}")
    extra = [k for k in ru_map if k not in set(expected_keys)]
    if extra:
        errors.append(f"Unexpected keys ({len(extra)}): {extra[:5]}")

    for k in expected_keys:
        ru = ru_map.get(k, "")
        if ru.strip():
            errors.extend(validate_translation_pair(k, key_to_en.get(k, ""), ru))

    if errors:
        print(f"FAILED ({len(errors)} errors):")
        for e in errors[:20]:
            print(" -", e)
        return 1
    print(f"OK: {len(expected_keys)}/{len(expected_keys)} valid in {args.ru_file.name}")
    return 0


def cmd_apply(args: argparse.Namespace) -> int:
    off_rows = read_csv(args.game_loc / "Official" / "Dialogs.csv")
    ru_path = args.ru_dir / "Dialogs.csv"
    ru_rows = read_csv(ru_path)
    en_col = off_rows[0].index("EN")

    key_to_idx = {ru_rows[i][0]: i for i in range(1, len(ru_rows)) if ru_rows[i][0]}

    files = sorted(args.in_dir.rglob("*_ru.json"))
    if not files:
        print(f"No *_ru.json files found in {args.in_dir}")
        return 1

    all_errors: list[str] = []
    applied = 0
    for f in files:
        raw = json.loads(f.read_text(encoding="utf-8-sig"))
        if isinstance(raw, dict):
            pairs = [(str(k), str(v)) for k, v in raw.items()]
        elif isinstance(raw, list):
            pairs = [(str(x["key"]), str(x["ru"])) for x in raw]
        else:
            all_errors.append(f"{f}: unsupported JSON root")
            continue

        for k, ru in pairs:
            if k not in key_to_idx:
                all_errors.append(f"{f}: unknown key {k}")
                continue
            if not ru.strip():
                continue
            idx = key_to_idx[k]
            en = off_rows[idx][en_col] if len(off_rows[idx]) > en_col else ""
            errs = validate_translation_pair(k, en, ru)
            if errs:
                all_errors.extend(f"{f.name}: {e}" for e in errs)
            else:
                ru_rows[idx][-1] = ru
                applied += 1

    if all_errors:
        print(f"VALIDATION ERRORS ({len(all_errors)}):")
        for e in all_errors[:40]:
            print(" -", e)
        if not args.force:
            return 1

    write_csv(ru_path, ru_rows)
    print(f"Applied {applied} dialog translations from {len(files)} files -> {ru_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Chunked workflow tools for Dialogs.csv")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_split = sub.add_parser("split")
    p_split.add_argument("--areas", default="", help="Comma-separated Area codes (empty = all)")
    p_split.add_argument("--max-rows", type=int, default=100)
    p_split.add_argument("--include-done", action="store_true")
    p_split.add_argument("--out-dir", type=Path, default=Path("work/dialogs_in"))
    p_split.add_argument("--game-loc", type=Path, default=DEFAULT_GAME_LOC)
    p_split.add_argument("--ru-dir", type=Path, default=RU_DIR)

    p_check = sub.add_parser("check")
    p_check.add_argument("--in-file", type=Path, required=True)
    p_check.add_argument("--ru-file", type=Path, required=True)
    p_check.add_argument("--game-loc", type=Path, default=DEFAULT_GAME_LOC)

    p_apply = sub.add_parser("apply")
    p_apply.add_argument("--in-dir", type=Path, default=Path("work/dialogs_out"))
    p_apply.add_argument("--force", action="store_true")
    p_apply.add_argument("--game-loc", type=Path, default=DEFAULT_GAME_LOC)
    p_apply.add_argument("--ru-dir", type=Path, default=RU_DIR)

    args = parser.parse_args()
    if args.cmd == "split":
        return cmd_split(args)
    if args.cmd == "check":
        return cmd_check_file(args)
    if args.cmd == "apply":
        return cmd_apply(args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
