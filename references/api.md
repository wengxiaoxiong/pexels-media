# Pexels API Quick Reference

Base URL: `https://api.pexels.com`

Authentication:

- Send the API key in the `Authorization` header.

Common endpoints used by this skill:

- `GET /v1/search`
  - Search photos
  - Common query params: `query`, `page`, `per_page`, `orientation`, `size`, `color`, `locale`
- `GET /v1/curated`
  - Curated photos
  - Common query params: `page`, `per_page`
- `GET /v1/photos/{id}`
  - Fetch one photo by ID
- `GET /videos/search`
  - Search videos
  - Common query params: `query`, `page`, `per_page`, `orientation`, `size`, `locale`, `min_duration`, `max_duration`
- `GET /videos/popular`
  - Popular videos
  - Common query params: `page`, `per_page`, `min_duration`, `max_duration`
- `GET /videos/videos/{id}`
  - Fetch one video by ID

Important response fields:

Photo:
- `id`
- `width`, `height`
- `url`
- `photographer`, `photographer_url`
- `avg_color`
- `alt`
- `src.original`, `src.large2x`, `src.large`, `src.medium`, `src.small`, `src.tiny`

Video:
- `id`
- `width`, `height`
- `duration`
- `url`
- `image`
- `user.name`, `user.url`
- `video_files[]`
  - `id`, `quality`, `file_type`, `width`, `height`, `fps`, `link`
- `video_pictures[]`
  - `nr`, `picture`

The bundled script normalizes these payloads into a smaller JSON structure unless `--raw` is used.
