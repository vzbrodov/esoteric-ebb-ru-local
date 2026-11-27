"""Build a standalone Windows GUI installer (.exe) embedding localization/Russian/*.csv."""

from __future__ import annotations

import argparse
import subprocess
import sys
import zipfile
from pathlib import Path

from common import CSV_FILES, REPO_ROOT, RU_DIR

CSC_CANDIDATES = (
    Path(r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"),
    Path(r"C:\Windows\Microsoft.NET\Framework\v4.0.30319\csc.exe"),
)


def find_csc() -> Path:
    for candidate in CSC_CANDIDATES:
        if candidate.exists():
            return candidate
    raise FileNotFoundError("Could not locate .NET Framework csc.exe compiler.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build EsotericEbb_RU_Setup.exe")
    parser.add_argument(
        "--out",
        type=Path,
        default=REPO_ROOT / "dist" / "EsotericEbb_RU_Setup.exe",
        help="Output installer executable path",
    )
    args = parser.parse_args()

    missing = [name for name in CSV_FILES if not (RU_DIR / name).exists()]
    if missing:
        raise SystemExit(f"Missing Russian CSV files: {missing}")

    build_dir = REPO_ROOT / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)

    zip_path = build_dir / "ru_localization.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name in CSV_FILES:
            zf.write(RU_DIR / name, arcname=name)

    csc = find_csc()
    source_cs = REPO_ROOT / "installer" / "SetupForm.cs"
    cmd = [
        str(csc),
        "/nologo",
        "/utf8output",
        "/codepage:65001",
        "/target:winexe",
        "/optimize+",
        f"/out:{args.out}",
        f"/resource:{zip_path},ru_localization.zip",
        "/reference:System.dll",
        "/reference:System.Drawing.dll",
        "/reference:System.Windows.Forms.dll",
        "/reference:System.IO.Compression.dll",
        "/reference:System.IO.Compression.FileSystem.dll",
        str(source_cs),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.stdout:
        print(res.stdout.strip())
    if res.stderr:
        print(res.stderr.strip(), file=sys.stderr)
    if res.returncode != 0:
        return res.returncode

    size_mb = args.out.stat().st_size / (1024 * 1024)
    print(f"Built installer: {args.out} ({size_mb:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
