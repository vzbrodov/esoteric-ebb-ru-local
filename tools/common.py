"""Shared utilities for the Esoteric Ebb Russian localization toolchain."""

from __future__ import annotations

import collections
import csv
import os
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RU_DIR = REPO_ROOT / "localization" / "Russian"
DEFAULT_GAME_LOC = Path(
    os.environ.get(
        "ESOTERIC_EBB_LOC",
        r"C:\HOME\steamapps\common\Esoteric Ebb\Esoteric Ebb_Data\StreamingAssets\Localization",
    )
)
LANG_CODE = "RU"

CSV_FILES = (
    "Dialogs.csv",
    "EntityInfo.csv",
    "Feats.csv",
    "Glossary.csv",
    "ItemTexts.csv",
    "MiscTexts.csv",
    "NPCInfo.csv",
    "Popups.csv",
    "QuestPoints.csv",
    "SheetInfo.csv",
    "SpellTexts.csv",
    "UIElements.csv",
)

CONTROL_KEYS = frozenset(
    {
        "LanguageDropdown",
        "FallbackLanguage",
        "Glossary_GlobalMatchRule",
    }
)

TAG_RE = re.compile(r"<[^>]+>")
PLACEHOLDER_RE = re.compile(r"\{[^{}]+\}")
RU_EXTRA_SIZE_OPEN_RE = re.compile(r"^<size=\d+(?:\.\d+)?%?>$", re.IGNORECASE)


def read_csv(path: Path) -> list[list[str]]:
    """Read a CSV file preserving exact cell values and row order."""
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


def write_csv(path: Path, rows: list[list[str]]) -> None:
    """Write a CSV file in UTF-8 (no BOM) with CRLF line endings."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\r\n", quoting=csv.QUOTE_MINIMAL)
        writer.writerows(rows)


def is_control_key(key: str) -> bool:
    """Return True for engine control rows that are not ordinary EN->RU text."""
    return key in CONTROL_KEYS or key.startswith("Glossary_AdditionalMatchRule_")


def strip_markup(text: str) -> str:
    """Return visible text length proxy without XML/TMP tags."""
    return TAG_RE.sub("", text)


def extract_tokens(text: str) -> tuple[collections.Counter[str], collections.Counter[str]]:
    """Return multisets of XML/TMP tags and brace placeholders in text."""
    return (
        collections.Counter(TAG_RE.findall(text)),
        collections.Counter(PLACEHOLDER_RE.findall(text)),
    )


def validate_translation_pair(key: str, en: str, ru: str) -> list[str]:
    """Validate placeholders and markup tags between English source and Russian text."""
    if not ru or is_control_key(key):
        return []

    errors: list[str] = []
    if not en.strip():
        errors.append(f"{key}: translated non-empty RU for empty EN source")
        return errors

    en_tags, en_ph = extract_tokens(en)
    ru_tags, ru_ph = extract_tokens(ru)

    if en_ph != ru_ph:
        errors.append(f"{key}: placeholder mismatch EN={dict(en_ph)} RU={dict(ru_ph)}")

    if en_tags != ru_tags:
        # Allow Russian UI strings to wrap text in balanced <size=XX%>...</size> tags
        # so long Russian words fit fixed-width TextMeshPro boxes without overflowing.
        extra = ru_tags - en_tags
        missing = en_tags - ru_tags
        extra_open = sum(cnt for tag, cnt in extra.items() if RU_EXTRA_SIZE_OPEN_RE.match(tag))
        extra_close = extra.get("</size>", 0)
        non_size_extra = {
            tag: cnt
            for tag, cnt in extra.items()
            if not RU_EXTRA_SIZE_OPEN_RE.match(tag) and tag != "</size>"
        }
        if missing or non_size_extra or extra_open != extra_close:
            errors.append(f"{key}: tag mismatch EN={dict(en_tags)} RU={dict(ru_tags)}")
    return errors
