#!/usr/bin/env python3
"""
Local helper server for editor.html.
Run from the repo root:
    python scripts/editor_server.py
Then open http://127.0.0.1:8765/editor.html in your browser.
"""

import json
import re
import shutil
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import generate_thumbnails as gt  # noqa: E402

GALLERIES = {
    "birds": ROOT / "js" / "image-birds.js",
    "mammals": ROOT / "js" / "image-mammals.js",
    "scapes": ROOT / "js" / "image-scapes.js",
}
ALLOWED_EXTS = {".jpg", ".jpeg", ".png"}


def derive_id(filename: str) -> str:
    stem = Path(filename).stem
    match = re.search(r"\d+", stem)
    if match:
        return f"CS{match.group(0)}"
    return f"CS{stem}"


class EditorHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        if self.path.split("?", 1)[0].endswith((".js", ".html", "/")):
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.send_header("Pragma", "no-cache")
            self.send_header("Expires", "0")
        super().end_headers()

    def _send_json(self, code: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        if self.path == "/api/health":
            self._send_json(200, {"ok": True, "root": str(ROOT)})
            return
        super().do_GET()

    def do_POST(self):
        try:
            data = self._read_json()
        except Exception as e:
            self._send_json(400, {"ok": False, "error": f"Invalid JSON: {e}"})
            return

        if self.path == "/api/scan":
            folder_str = (data.get("folder") or "").strip().strip('"')
            if not folder_str:
                self._send_json(400, {"ok": False, "error": "Folder path is required."})
                return
            folder = Path(folder_str)
            if not folder.exists() or not folder.is_dir():
                self._send_json(404, {"ok": False, "error": f"Folder not found: {folder}"})
                return

            files = []
            for p in sorted(folder.iterdir()):
                if not p.is_file():
                    continue
                if p.suffix.lower() not in ALLOWED_EXTS:
                    continue
                if ".thumbnail" in p.name.lower():
                    continue
                files.append({
                    "id": derive_id(p.name),
                    "filename": p.name,
                })
            self._send_json(200, {"ok": True, "folder": str(folder), "files": files})
            return

        if self.path == "/api/import":
            gallery = data.get("gallery")
            folder_str = (data.get("folder") or "").strip().strip('"')
            filenames = data.get("files") or []

            if gallery not in GALLERIES:
                self._send_json(400, {"ok": False, "error": f"Unknown gallery: {gallery}"})
                return
            src_dir = Path(folder_str)
            if not src_dir.exists() or not src_dir.is_dir():
                self._send_json(404, {"ok": False, "error": f"Source folder not found: {src_dir}"})
                return

            dst_dir = ROOT / "images" / gallery
            dst_dir.mkdir(parents=True, exist_ok=True)

            copied = 0
            thumbs_created = 0
            thumbs_skipped = 0
            errors = []

            for name in filenames:
                src = src_dir / name
                if not src.exists() or not src.is_file():
                    errors.append(f"Missing file: {name}")
                    continue
                dst = dst_dir / name
                try:
                    if src.resolve() != dst.resolve():
                        shutil.copy2(src, dst)
                        copied += 1
                    thumb_dst = gt.get_thumbnail_path(dst)
                    created = gt.create_thumbnail(dst, thumb_dst, max_size=gt.DEFAULT_MAX_SIZE, overwrite=False)
                    if created:
                        thumbs_created += 1
                    else:
                        thumbs_skipped += 1
                except Exception as e:
                    errors.append(f"{name}: {e}")

            self._send_json(200, {
                "ok": len(errors) == 0,
                "copied": copied,
                "thumbs_created": thumbs_created,
                "thumbs_skipped": thumbs_skipped,
                "errors": errors,
                "dest": str(dst_dir),
            })
            return

        if self.path == "/api/save-js":
            gallery = data.get("gallery")
            content = data.get("content")
            if gallery not in GALLERIES or not isinstance(content, str):
                self._send_json(400, {"ok": False, "error": "Invalid gallery or content."})
                return
            target = GALLERIES[gallery]
            target.write_text(content, encoding="utf-8")
            self._send_json(200, {"ok": True, "file": str(target)})
            return

        self._send_json(404, {"ok": False, "error": "Not found"})


def main():
    port = 8765
    server = ThreadingHTTPServer(("127.0.0.1", port), EditorHandler)
    print(f"Editor server running at http://127.0.0.1:{port}/editor.html")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
