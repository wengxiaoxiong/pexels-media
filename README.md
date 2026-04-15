# Pexels Media Skill

![head.webp](./head.webp)

[简体中文](./README.zh-CN.md)

`pexels-media` is a Codex skill for searching, inspecting, and downloading stock photos and videos from the Pexels API.

The skill is designed for workflows where a user provides a Pexels API key and wants fast, structured access to media assets without manually browsing the Pexels website.

## Install

Install this skill with:

```bash
npx skills add https://github.com/wengxiaoxiong/pexels-media
```

This repository is meant to be installed as a skill source through the command above.

## Features

- Search stock photos with filters such as query, orientation, size, color, locale, page, and page size
- Fetch curated photo collections
- Get a single photo by ID
- Search stock videos with query, orientation, size, locale, and duration filters
- Fetch popular videos
- Get a single video by ID
- Download returned image or video URLs to a local file
- Return normalized JSON output that is easier for agents and scripts to consume

## Project Structure

- `SKILL.md`: skill instructions and trigger guidance
- `agents/openai.yaml`: skill metadata for the UI
- `references/api.md`: compact Pexels API reference
- `scripts/pexels_media.py`: Python CLI for calling the Pexels API

## Authentication

The Pexels API uses the `Authorization` header with your API key.

You can apply for an API key at: `https://www.pexels.com/api/`

Recommended setup:

```bash
export PEXELS_API_KEY="your_api_key_here"
```

You can also pass a key directly with `--api-key`.

## Usage

### Search photos

```bash
python3 scripts/pexels_media.py search-photos --query "modern office desk" --per-page 5
```

### Search videos

```bash
python3 scripts/pexels_media.py search-videos --query "city timelapse" --per-page 5 --min-duration 5 --max-duration 30
```

### Get a photo by ID

```bash
python3 scripts/pexels_media.py get-photo --id 2014422
```

### Get a video by ID

```bash
python3 scripts/pexels_media.py get-video --id 857195
```

### Download an asset URL

```bash
python3 scripts/pexels_media.py download-url --url "https://images.pexels.com/photos/2014422/pexels-photo-2014422.jpeg" --out ./downloads/desk.jpg
```

## Output

By default, the CLI returns normalized JSON with key fields such as:

- asset ID
- type
- width and height
- duration for videos
- creator information
- preview URL
- direct download URL

Use `--raw` on supported commands to return the original Pexels API payload instead.

## Requirements

- Python 3
- A valid Pexels API key

## Notes

- The CLI uses only the Python standard library.
- The script fails fast when no API key is provided.
- This project follows the Pexels API documentation for the endpoints currently implemented.
