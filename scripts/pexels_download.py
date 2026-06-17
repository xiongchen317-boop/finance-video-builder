#!/usr/bin/env python3
"""
Pexels 视频批量搜索下载工具。
供 finance-video-builder skill 使用。

用法:
  python pexels_download.py --key <API_KEY> --out-dir <raw_dir> --count 5 [--dedup <素材使用记录.json>]

工作流程:
  1. 用 5 组预设英文关键词搜索 Pexels
  2. 筛选 landscape + HD (1920x1080) 候选项
  3. 用 PowerShell Invoke-WebRequest 下载（Windows CDN 兼容）
  4. 输出 SHA256 和使用统计
  5. 若指定 --dedup，下载前先检查素材使用记录，自动跳过已用 SHA256

去重规则:
  素材使用记录.json 在 C:\\Users\\Admin\\WorkBuddy\\视频项目\\ 下统一管理。
  每期视频完成后追加当期素材 SHA256。下一期下载时自动排重。
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys

import requests

DEFAULT_QUERIES = [
    ("shot_01", "data center server room technology"),
    ("shot_02", "circuit board electronic chip"),
    ("shot_03", "power grid electricity transmission"),
    ("shot_04", "network fiber optic server cable"),
    ("shot_05", "CPU processor digital technology"),
]

MATERIAL_USAGE_RECORD = r"C:\Users\Admin\WorkBuddy\视频项目\素材使用记录.json"


def search_pexels(api_key: str, query: str, per_page: int = 3) -> list[dict]:
    """Search Pexels API and return HD video candidates."""
    resp = requests.get(
        "https://api.pexels.com/videos/search",
        headers={"Authorization": api_key},
        params={
            "query": query,
            "per_page": per_page,
            "orientation": "landscape",
            "size": "large",
        },
        timeout=30,
    )
    data = resp.json()
    candidates = []
    for v in data.get("videos", []):
        for f in v.get("video_files", []):
            q = f.get("quality", "")
            w = f.get("width", 0)
            if q in ("hd", "full_hd") and w >= 1920:
                candidates.append({
                    "id": v["id"],
                    "pexels_url": v["url"],
                    "download_url": f["link"],
                    "width": w,
                    "height": f.get("height", 0),
                    "fps": f.get("fps", 0),
                })
                break  # 每个视频只取第一个 HD 文件
    return candidates


def download_pexels(download_url: str, out_path: str) -> bool:
    """Download using PowerShell Invoke-WebRequest (required for Pexels CDN on Windows)."""
    try:
        subprocess.run(
            [
                "powershell",
                "-Command",
                f'Invoke-WebRequest -Uri "{download_url}" -OutFile "{os.path.abspath(out_path)}" -UseBasicParsing',
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=180,
        )
        return os.path.exists(out_path) and os.path.getsize(out_path) > 4096
    except subprocess.CalledProcessError:
        return False


def sha256_file(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_used_hashes(record_path: str) -> set[str]:
    """Load all previously used SHA256 hashes from 素材使用记录.json."""
    if not os.path.exists(record_path):
        return set()
    with open(record_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    used = set()
    for project in data.get("materials", []):
        for rec in project.get("records", []):
            sha = rec.get("sha256", "").lower()
            if sha:
                used.add(sha)
    return used


def main():
    parser = argparse.ArgumentParser(description="Pexels video search and download")
    parser.add_argument("--key", required=True, help="Pexels API key")
    parser.add_argument("--out-dir", required=True, help="Output raw/ directory")
    parser.add_argument("--count", type=int, default=5, help="Number of videos to download")
    parser.add_argument("--queries", nargs="*", help="Custom search queries (shot_name:query format)")
    parser.add_argument("--dedup", type=str, default=None, help="Path to 素材使用记录.json for SHA256 dedup")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)

    # Load dedup hashes if specified
    dedup_hashes = set()
    if args.dedup:
        dedup_path = args.dedup
    else:
        dedup_path = MATERIAL_USAGE_RECORD
    if os.path.exists(dedup_path):
        dedup_hashes = load_used_hashes(dedup_path)
        print(f"🔐 Loaded {len(dedup_hashes)} previously used SHA256 hashes for dedup")

    # Parse queries
    if args.queries:
        queries = []
        for q in args.queries:
            parts = q.split(":", 1)
            if len(parts) == 2:
                queries.append((parts[0], parts[1]))
    else:
        queries = DEFAULT_QUERIES[: args.count]

    results = []

    for shot_name, query in queries:
        print(f"\n🔍 Searching: {query}")
        candidates = search_pexels(args.key, query)

        if not candidates:
            print(f"   ❌ No HD results for: {query}")
            continue

        # Filter out candidates whose known SHA256 is already used.
        # Pexels API doesn't return SHA, so download first, then check.
        best = None
        fallback_index = 0
        while fallback_index < len(candidates):
            candidate = candidates[fallback_index]
            out_path = os.path.join(args.out_dir, f"{shot_name}.mp4")
            if download_pexels(candidate["download_url"], out_path):
                sha = sha256_file(out_path)
                if sha in dedup_hashes:
                    visual = candidate.get("pexels_url", "?")
                    print(f"   ⏭️  SKIP: SHA256 {sha[:16]}... already used in prior project (Pexels ID={candidate['id']})")
                    os.remove(out_path)  # 删除已下载但重复的文件
                    fallback_index += 1
                    continue
                best = candidate
                best["sha256"] = sha
                break
            else:
                fallback_index += 1

        if not best:
            print(f"   ❌ No usable (non-duplicate) candidate found for: {query}")
            continue

        size_mb = os.path.getsize(out_path) / 1_048_576
        print(f"   ✅ Found: ID={best['id']} {best['width']}x{best['height']} SHA256={best['sha256']}")
        print(f"   📥 Downloaded: {size_mb:.1f} MB")
        dedup_hashes.add(best["sha256"])
        results.append({
            "shot": shot_name,
            "file": f"raw/{shot_name}.mp4",
            "pexels_id": best["id"],
            "pexels_url": best["pexels_url"],
            "sha256": best["sha256"],
            "width": best["width"],
            "height": best["height"],
        })

    print(f"\n{'='*40}")
    print(f"📊 Summary: {len(results)}/{args.count} downloaded")
    for r in results:
        print(f"   {r['shot']}: raw/{r['shot']}.mp4  SHA256={r['sha256']}")

    if not results:
        print("❌ No videos downloaded. Check API key and network.")
        sys.exit(1)


if __name__ == "__main__":
    main()
