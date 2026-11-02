#!/usr/bin/env python3
"""
Generate UI-optimized thumbnails for Shutter Sublimity gallery.
Specifications:
  - Max bounding box: 300x300 (or custom max_size) maintaining exact aspect ratio.
  - Correct EXIF orientation handling (prevents rotated mobile/camera clicks).
  - High quality resampling (LANCZOS).
  - Does NOT overwrite existing thumbnails by default (pass --overwrite or -f to force).
  - Supports --dry-run and individual folder targeting.
  - Automatically handles JPEG (.jpg, .jpeg) and PNG (.png).
"""

import os
import sys
import argparse
from pathlib import Path
from PIL import Image, ImageOps

DEFAULT_MAX_SIZE = (300, 300)
SUPPORTED_EXTS = {".jpg", ".jpeg", ".png", ".webp"}

def get_thumbnail_path(img_path: Path) -> Path:
    """
    Computes thumbnail destination matching website JavaScript expectations:
    e.g., images/birds/sample.jpg -> images/birds/thmb/sample.thumbnail.jpg
    """
    thmb_dir = img_path.parent / "thmb"
    tb_name = f"{img_path.stem}.thumbnail{img_path.suffix}"
    return thmb_dir / tb_name

def create_thumbnail(src_path: Path, dst_path: Path, max_size=DEFAULT_MAX_SIZE, overwrite=False) -> bool:
    """
    Generates a thumbnail if it doesn't already exist (or if overwrite is True).
    Returns True if a thumbnail was generated, False if skipped.
    """
    if dst_path.exists() and not overwrite:
        return False

    # Ensure destination thmb directory exists
    dst_path.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(src_path) as img:
        # Correct orientation from camera/phone EXIF metadata
        img = ImageOps.exif_transpose(img)

        # Scale down proportionally to fit within max_size bounding box
        img.thumbnail(max_size, Image.Resampling.LANCZOS)

        # Save preserving format with web optimization
        ext = src_path.suffix.lower()
        if ext in {".jpg", ".jpeg"}:
            # Convert RGBA or CMYK to RGB if necessary for JPEG
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            img.save(dst_path, "JPEG", quality=85, optimize=True)
        elif ext == ".png":
            img.save(dst_path, "PNG", optimize=True)
        else:
            img.save(dst_path)

    return True

def process_directory(base_dir: Path, max_size=DEFAULT_MAX_SIZE, overwrite=False, dry_run=False):
    """
    Scans base_dir for images (excluding tb/, thmb/, and resized/ subdirectories)
    and creates new thumbnails.
    """
    stats = {"scanned": 0, "created": 0, "skipped": 0, "failed": 0}

    for root, dirs, files in os.walk(base_dir):
        # Exclude thumbnail folders and other non-source subdirectories
        for skip_dir in ("tb", "thmb", "resized"):
            if skip_dir in dirs:
                dirs.remove(skip_dir)

        root_path = Path(root)

        # Only skip root level if targeting the top 'images' parent directory to avoid standalone icons like cc.png
        if base_dir.name.lower() == "images" and root_path.resolve() == base_dir.resolve():
            continue

        for file in sorted(files):
            file_path = root_path / file
            if file_path.suffix.lower() not in SUPPORTED_EXTS:
                continue

            # Skip if file is already a thumbnail by name
            if ".thumbnail" in file_path.name:
                continue

            stats["scanned"] += 1
            dst_path = get_thumbnail_path(file_path)

            if dst_path.exists() and not overwrite:
                stats["skipped"] += 1
                continue

            if dry_run:
                print(f"[DRY RUN] Would create: {dst_path} from {file_path}")
                stats["created"] += 1
                continue

            try:
                created = create_thumbnail(file_path, dst_path, max_size=max_size, overwrite=overwrite)
                if created:
                    print(f"[OK] Generated: {dst_path.relative_to(base_dir.parent if base_dir.parent.exists() else base_dir)}")
                    stats["created"] += 1
                else:
                    stats["skipped"] += 1
            except Exception as e:
                print(f"[ERROR] Failed {file_path}: {e}", file=sys.stderr)
                stats["failed"] += 1

    return stats

def main():
    parser = argparse.ArgumentParser(description="Create UI-compliant thumbnails for gallery images.")
    parser.add_argument("--dir", default="images", help="Target root directory (default: 'images')")
    parser.add_argument("--max-width", type=int, default=300, help="Max thumbnail width in pixels (default: 300)")
    parser.add_argument("--max-height", type=int, default=300, help="Max thumbnail height in pixels (default: 300)")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing thumbnails (default: False)")
    parser.add_argument("--dry-run", action="store_true", help="Preview thumbnails without writing to disk")

    args = parser.parse_args()
    base_dir = Path(args.dir)

    if not base_dir.exists():
        print(f"Error: directory '{base_dir}' does not exist.", file=sys.stderr)
        sys.exit(1)

    max_size = (args.max_width, args.max_height)
    print(f"Scanning '{base_dir.resolve()}' (bounding box: {max_size[0]}x{max_size[1]}, overwrite: {args.overwrite})...")

    stats = process_directory(base_dir, max_size=max_size, overwrite=args.overwrite, dry_run=args.dry_run)

    print("\nSummary:")
    print(f"  Scanned images:    {stats['scanned']}")
    print(f"  Thumbnails created: {stats['created']}")
    print(f"  Skipped (existed): {stats['skipped']}")
    if stats["failed"]:
        print(f"  Failed:            {stats['failed']}")

if __name__ == "__main__":
    main()
