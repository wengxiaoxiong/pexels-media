---
name: pexels-media
description: Use this skill when the user wants to search, inspect, or download stock photos and videos from Pexels by providing a Pexels API key. Triggers include requests like "find Pexels images", "search stock videos", "get B-roll", "download a photo from Pexels", or "use my Pexels API key to fetch media assets".
---

# Pexels Media

Use this skill to fetch stock photos and videos from the Pexels API with a user-provided API key.

## When to use

- The user wants royalty-free stock photos from Pexels
- The user wants stock video / B-roll from Pexels
- The user already has a `PEXELS_API_KEY` or wants to paste one inline
- The task benefits from structured JSON output with asset metadata and source URLs

## Authentication

The Pexels API uses the `Authorization` header with the API key value.

Preferred setup:

```bash
export PEXELS_API_KEY="your_api_key_here"
```

If the user provides a key inline and asks to use it directly, pass `--api-key`.

## Main workflow

1. Confirm whether the user wants photos or videos.
2. Ask for or use their `PEXELS_API_KEY`.
3. Run the bundled script in JSON mode.
4. Return the best matches with:
   - `id`
   - creator name
   - dimensions / duration
   - preview URLs
   - original / downloadable source links
5. If the user wants files saved locally, use the returned URLs and either:
   - the script's `download-url` command, or
   - a normal downloader such as `curl -L`

## Commands

### Search photos

```bash
PEXELS_API_KEY="your_api_key_here" \
python3 /Users/xiaoxiongweng/.agents/skills/pexels-media/scripts/pexels_media.py \
  search-photos \
  --query "modern office desk" \
  --per-page 5
```

Useful flags:
- `--orientation landscape|portrait|square`
- `--size large|medium|small`
- `--color blue`
- `--locale en-US`
- `--page 2`
- `--raw` for the raw Pexels payload

### Search curated photos

```bash
PEXELS_API_KEY="your_api_key_here" \
python3 /Users/xiaoxiongweng/.agents/skills/pexels-media/scripts/pexels_media.py \
  curated-photos \
  --per-page 10
```

### Search videos

```bash
PEXELS_API_KEY="your_api_key_here" \
python3 /Users/xiaoxiongweng/.agents/skills/pexels-media/scripts/pexels_media.py \
  search-videos \
  --query "city timelapse" \
  --per-page 5 \
  --min-duration 5 \
  --max-duration 30
```

Useful flags:
- `--orientation landscape|portrait|square`
- `--size large|medium|small`
- `--locale en-US`
- `--page 2`
- `--raw` for the raw Pexels payload

### Search popular videos

```bash
PEXELS_API_KEY="your_api_key_here" \
python3 /Users/xiaoxiongweng/.agents/skills/pexels-media/scripts/pexels_media.py \
  popular-videos \
  --per-page 10
```

### Get a single photo or video

```bash
PEXELS_API_KEY="your_api_key_here" \
python3 /Users/xiaoxiongweng/.agents/skills/pexels-media/scripts/pexels_media.py get-photo --id 2014422

PEXELS_API_KEY="your_api_key_here" \
python3 /Users/xiaoxiongweng/.agents/skills/pexels-media/scripts/pexels_media.py get-video --id 857195
```

### Download a returned asset URL

```bash
python3 /Users/xiaoxiongweng/.agents/skills/pexels-media/scripts/pexels_media.py \
  download-url \
  --url "https://images.pexels.com/photos/2014422/pexels-photo-2014422.jpeg" \
  --out ./downloads/desk.jpg
```

## Output handling

Default output is a normalized JSON shape that is easier to skim than the raw API response.

For photos, prefer:
- `src.original` for the highest-resolution source
- `src.large2x` or `src.large` for previews

For videos, prefer:
- `video_files` entries with the closest desired quality
- `video_pictures[0].picture` as a quick preview image

## Notes

- If the user asks for exact API fields or edge-case parameters, read [references/api.md](references/api.md).
- If `PEXELS_API_KEY` is missing, fail fast and ask the user to provide one.
- Keep responses focused on the best few assets unless the user explicitly wants a larger dump.
