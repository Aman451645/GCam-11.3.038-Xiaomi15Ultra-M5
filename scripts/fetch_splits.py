#!/usr/bin/env python3
"""
Download and SHA-256 verify all 79 original Pixel Camera 11.3.038.1034874806.21
stock APKs from the GitHub Release `stock-v11.3.038` into ./splits/ (or --out-dir).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REPO = "Aman451645/GCam-11.3.038-Xiaomi15Ultra-M5"
DEFAULT_TAG = "stock-v11.3.038"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(4 * 1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def download_via_gh(repo: str, tag: str, name: str, out_dir: Path) -> None:
    subprocess.run(
        ["gh", "release", "download", tag, "-R", repo, "-p", name, "-D", str(out_dir), "--clobber"],
        check=True,
    )


def download_via_http(repo: str, tag: str, name: str, dst: Path) -> None:
    url = f"https://github.com/{repo}/releases/download/{tag}/{name}"
    with urllib.request.urlopen(url) as resp, open(dst, "wb") as out:
        shutil.copyfileobj(resp, out)


def main() -> None:
    parser = argparse.ArgumentParser(description="Restore and verify all 79 stock GCam 11.3.038 APKs")
    parser.add_argument("--repo", default=DEFAULT_REPO)
    parser.add_argument("--tag", default=DEFAULT_TAG)
    parser.add_argument("--out-dir", type=Path, default=REPO_ROOT / "splits")
    args = parser.parse_args()

    manifest_path = REPO_ROOT / "analysis" / "stock_bundle_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    apk_entries = [e for e in manifest["files"] if e["path"].endswith(".apk")]

    args.out_dir.mkdir(parents=True, exist_ok=True)
    use_gh = shutil.which("gh") is not None

    for idx, entry in enumerate(apk_entries, 1):
        name = entry["path"]
        dst = args.out_dir / name
        if dst.is_file() and sha256_file(dst) == entry["sha256"]:
            print(f"[{idx}/{len(apk_entries)}] [SKIP] {name} (SHA-256 verified)")
            continue
        print(f"[{idx}/{len(apk_entries)}] [GET ] {name} ({entry['size'] / (1024*1024):.1f} MB)...")
        if use_gh:
            download_via_gh(args.repo, args.tag, name, args.out_dir)
        else:
            download_via_http(args.repo, args.tag, name, dst)
        actual = sha256_file(dst)
        if actual != entry["sha256"]:
            raise RuntimeError(f"SHA-256 mismatch for {name}: got {actual}, expected {entry['sha256']}")

    print(f"\nSUCCESS! Verified all {len(apk_entries)} stock APKs in {args.out_dir}")


if __name__ == "__main__":
    main()
