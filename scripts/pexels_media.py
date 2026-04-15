#!/usr/bin/env python3
"""Query Pexels photo and video APIs and optionally download assets."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


BASE_URL = "https://api.pexels.com"
DEFAULT_TIMEOUT = 30


def fail(message: str, code: int = 1) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(code)


def build_url(path: str, params: dict[str, Any] | None = None) -> str:
    query = urllib.parse.urlencode(
        {key: value for key, value in (params or {}).items() if value is not None}
    )
    if query:
        return f"{BASE_URL}{path}?{query}"
    return f"{BASE_URL}{path}"


def read_json(url: str, api_key: str) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        headers={
            "Authorization": api_key,
            "Accept": "application/json",
            "User-Agent": "pexels-media-skill/0.1",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=DEFAULT_TIMEOUT) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        fail(f"Pexels API error {exc.code}: {body}")
    except urllib.error.URLError as exc:
        fail(f"Network error while calling Pexels API: {exc.reason}")


def download_file(url: str, output_path: Path) -> dict[str, Any]:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "pexels-media-skill/0.1"},
    )
    try:
        with urllib.request.urlopen(request, timeout=DEFAULT_TIMEOUT) as response:
            data = response.read()
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        fail(f"Download failed with HTTP {exc.code}: {body}")
    except urllib.error.URLError as exc:
        fail(f"Download failed: {exc.reason}")

    output_path.write_bytes(data)
    return {
        "saved_to": str(output_path),
        "bytes": len(data),
        "source_url": url,
    }


def pick_best_video_file(video_files: list[dict[str, Any]]) -> dict[str, Any] | None:
    ranked = sorted(
        video_files,
        key=lambda item: (
            0 if item.get("quality") == "hd" else 1,
            -(item.get("width") or 0),
            -(item.get("height") or 0),
        ),
    )
    return ranked[0] if ranked else None


def normalize_photo(photo: dict[str, Any]) -> dict[str, Any]:
    src = photo.get("src", {})
    return {
        "id": photo.get("id"),
        "type": "photo",
        "width": photo.get("width"),
        "height": photo.get("height"),
        "url": photo.get("url"),
        "alt": photo.get("alt"),
        "avg_color": photo.get("avg_color"),
        "photographer": {
            "name": photo.get("photographer"),
            "url": photo.get("photographer_url"),
        },
        "preview": src.get("large2x") or src.get("large") or src.get("medium"),
        "download": src.get("original"),
        "src": src,
    }


def normalize_video(video: dict[str, Any]) -> dict[str, Any]:
    best_file = pick_best_video_file(video.get("video_files", []))
    preview_images = video.get("video_pictures", [])
    user = video.get("user", {})
    return {
        "id": video.get("id"),
        "type": "video",
        "width": video.get("width"),
        "height": video.get("height"),
        "duration": video.get("duration"),
        "url": video.get("url"),
        "image": video.get("image"),
        "creator": {
            "name": user.get("name"),
            "url": user.get("url"),
        },
        "preview": preview_images[0].get("picture") if preview_images else None,
        "download": best_file.get("link") if best_file else None,
        "best_file": best_file,
        "video_files": video.get("video_files", []),
    }


def normalize_collection(payload: dict[str, Any], item_key: str) -> dict[str, Any]:
    items = payload.get(item_key, [])
    if item_key == "photos":
        normalized_items = [normalize_photo(item) for item in items]
    else:
        normalized_items = [normalize_video(item) for item in items]

    return {
        "page": payload.get("page"),
        "per_page": payload.get("per_page"),
        "total_results": payload.get("total_results"),
        "next_page": payload.get("next_page"),
        "results": normalized_items,
    }


def require_api_key(cli_value: str | None) -> str:
    api_key = cli_value or os.environ.get("PEXELS_API_KEY")
    if not api_key:
        fail("Missing PEXELS_API_KEY. Set the environment variable or pass --api-key.")
    return api_key


def add_common_auth_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--api-key", help="Pexels API key. Defaults to PEXELS_API_KEY.")


def add_common_paging_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--page", type=int, default=1, help="1-based results page.")
    parser.add_argument(
        "--per-page",
        type=int,
        default=10,
        help="Number of results per page.",
    )
    parser.add_argument(
        "--raw",
        action="store_true",
        help="Print the raw Pexels API payload instead of normalized JSON.",
    )


def print_json(payload: Any) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def handle_search_photos(args: argparse.Namespace) -> None:
    api_key = require_api_key(args.api_key)
    payload = read_json(
        build_url(
            "/v1/search",
            {
                "query": args.query,
                "page": args.page,
                "per_page": args.per_page,
                "orientation": args.orientation,
                "size": args.size,
                "color": args.color,
                "locale": args.locale,
            },
        ),
        api_key,
    )
    print_json(payload if args.raw else normalize_collection(payload, "photos"))


def handle_curated_photos(args: argparse.Namespace) -> None:
    api_key = require_api_key(args.api_key)
    payload = read_json(
        build_url("/v1/curated", {"page": args.page, "per_page": args.per_page}),
        api_key,
    )
    print_json(payload if args.raw else normalize_collection(payload, "photos"))


def handle_get_photo(args: argparse.Namespace) -> None:
    api_key = require_api_key(args.api_key)
    payload = read_json(build_url(f"/v1/photos/{args.id}"), api_key)
    print_json(payload if args.raw else normalize_photo(payload))


def handle_search_videos(args: argparse.Namespace) -> None:
    api_key = require_api_key(args.api_key)
    payload = read_json(
        build_url(
            "/videos/search",
            {
                "query": args.query,
                "page": args.page,
                "per_page": args.per_page,
                "orientation": args.orientation,
                "size": args.size,
                "locale": args.locale,
                "min_duration": args.min_duration,
                "max_duration": args.max_duration,
            },
        ),
        api_key,
    )
    print_json(payload if args.raw else normalize_collection(payload, "videos"))


def handle_popular_videos(args: argparse.Namespace) -> None:
    api_key = require_api_key(args.api_key)
    payload = read_json(
        build_url(
            "/videos/popular",
            {
                "page": args.page,
                "per_page": args.per_page,
                "min_duration": args.min_duration,
                "max_duration": args.max_duration,
            },
        ),
        api_key,
    )
    print_json(payload if args.raw else normalize_collection(payload, "videos"))


def handle_get_video(args: argparse.Namespace) -> None:
    api_key = require_api_key(args.api_key)
    payload = read_json(build_url(f"/videos/videos/{args.id}"), api_key)
    print_json(payload if args.raw else normalize_video(payload))


def handle_download_url(args: argparse.Namespace) -> None:
    result = download_file(args.url, Path(args.out).expanduser())
    print_json(result)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Search and retrieve stock media from the Pexels API."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    search_photos = subparsers.add_parser("search-photos", help="Search photo assets.")
    add_common_auth_argument(search_photos)
    add_common_paging_arguments(search_photos)
    search_photos.add_argument("--query", required=True, help="Photo search query.")
    search_photos.add_argument("--orientation", choices=["landscape", "portrait", "square"])
    search_photos.add_argument("--size", choices=["large", "medium", "small"])
    search_photos.add_argument("--color", help="Named color or hex value.")
    search_photos.add_argument("--locale", help="Locale such as en-US or pt-BR.")
    search_photos.set_defaults(func=handle_search_photos)

    curated_photos = subparsers.add_parser(
        "curated-photos",
        help="Fetch curated photos.",
    )
    add_common_auth_argument(curated_photos)
    add_common_paging_arguments(curated_photos)
    curated_photos.set_defaults(func=handle_curated_photos)

    get_photo = subparsers.add_parser("get-photo", help="Fetch a photo by ID.")
    add_common_auth_argument(get_photo)
    get_photo.add_argument("--id", required=True, type=int, help="Photo ID.")
    get_photo.add_argument("--raw", action="store_true", help="Print raw JSON.")
    get_photo.set_defaults(func=handle_get_photo)

    search_videos = subparsers.add_parser("search-videos", help="Search video assets.")
    add_common_auth_argument(search_videos)
    add_common_paging_arguments(search_videos)
    search_videos.add_argument("--query", required=True, help="Video search query.")
    search_videos.add_argument("--orientation", choices=["landscape", "portrait", "square"])
    search_videos.add_argument("--size", choices=["large", "medium", "small"])
    search_videos.add_argument("--locale", help="Locale such as en-US or pt-BR.")
    search_videos.add_argument("--min-duration", type=int, help="Minimum duration in seconds.")
    search_videos.add_argument("--max-duration", type=int, help="Maximum duration in seconds.")
    search_videos.set_defaults(func=handle_search_videos)

    popular_videos = subparsers.add_parser(
        "popular-videos",
        help="Fetch popular videos.",
    )
    add_common_auth_argument(popular_videos)
    add_common_paging_arguments(popular_videos)
    popular_videos.add_argument("--min-duration", type=int, help="Minimum duration in seconds.")
    popular_videos.add_argument("--max-duration", type=int, help="Maximum duration in seconds.")
    popular_videos.set_defaults(func=handle_popular_videos)

    get_video = subparsers.add_parser("get-video", help="Fetch a video by ID.")
    add_common_auth_argument(get_video)
    get_video.add_argument("--id", required=True, type=int, help="Video ID.")
    get_video.add_argument("--raw", action="store_true", help="Print raw JSON.")
    get_video.set_defaults(func=handle_get_video)

    download_url = subparsers.add_parser(
        "download-url",
        help="Download a direct asset URL to a local path.",
    )
    download_url.add_argument("--url", required=True, help="Direct image or video URL.")
    download_url.add_argument("--out", required=True, help="Destination file path.")
    download_url.set_defaults(func=handle_download_url)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
