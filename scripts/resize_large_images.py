#!/usr/bin/env python3
"""
Resize oversized gallery images in-place while keeping the exact same filenames
(so image-*.js references and existing thumbnails stay valid).

Usage:
    python scripts/resize_large_images.py --dry-run
    python scripts/resize_large_images.py --max-size 1920 --min-mb 5
"""

import argparse
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SUPPORTED_EXTS = {".png", ".jpg", ".jpeg"}


def resize_file(path: Path, max_size: int) -> tuple[int, int]:
    before = path.stat().st_size
    with Image.open(path) as img:
        img = ImageOps.exif_transpose(img)
        img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        ext = path.suffix.lower()
        if ext == ".png":
            img.save(path, "PNG", optimize=True)
        else:
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            img.save(path, "JPEG", quality=85, optimize=True)
    after = path.stat().st_size
    return before, after


def main():
    parser = argparse.ArgumentParser(description="Resize large gallery images in-place.")
    parser.add_argument("--dir", default=str(ROOT / "images"), help="Target directory (default: images/)")
    parser.add_argument("--max-size", type=int, default=1920, help="Max width/height in pixels (default: 1920)")
    parser.add_argument("--min-mb", type=float, default=5.0, help="Only resize files larger than this in MB (default: 5)")
    parser.add_argument("--dry-run", action="store_true", help="Preview files without modifying them")
    args = parser.parse_args()

    base = Path(args.dir)
    min_bytes = int(args.min_mb * 1024 * 1024)
    total_before = 0
    total_after = 0
    count = 0

    for p in sorted(base.rglob("*")):
        if not p.is_file():
            continue
        if any(part in ("tb", "thmb", "resized") for part in p.parts):
            continue
        if p.suffix.lower() not in SUPPORTED_EXTS:
            continue
        size = p.stat().st_size
        if size < min_bytes:
            continue

        count += 1
        if args.dry_run:
            print(f"[DRY RUN] {p.relative_to(ROOT)} ({size / 1048576:.1f} MB)")
            continue

        before, after = resize_file(p, args.max_size)
        total_before += before
        total_after += after
        print(f"[OK] {p.relative_to(ROOT)}: {before / 1048576:.1f} MB -> {after / 1048576:.1f} MB")

    if args.dry_run:
        print(f"\nFound {count} file(s) over {args.min_mb} MB.")
    else:
        saved = (total_before - total_after) / 1048576
        print(f"\nResized {count} file(s): {total_before / 1048576:.1f} MB -> {total_after / 1048576:.1f} MB (saved {saved:.1f} MB)")


if __name__ == "__main__":
    main()
