# Source access routes

## Uploaded and local files

Use the exact selected attachment or authorized path. Currently available Video Understanding accepts MP4/WebM. With an exact `sediment://file_…` upload pointer, call `video_view` directly. For a local path, call `get_metadata` once and reuse its `source_ref` unchanged. Discover the live schemas before use; other environments may expose different tools. Never pass a website URL to a tool that accepts local paths only.

Request a bounded start/end window, sparse frames for overview and denser frames for decisive details. Request audio only when the current tool/model supports inspecting it. Follow pagination with the same source/window/settings. Record duration, dimensions, audio availability and actual inspected intervals. No audio track is different from audio that was not inspected.

MOV, MKV, AVI and other containers are conditional routes, not guaranteed native support. If an existing local converter is needed, inspect metadata first, create a separate compatible output and record conversion, rotation, timing and any audio changes. Do not overwrite the source. Never execute a filename as shell code. Do not upload private recordings to a new service unless that transfer is authorized.

## Video website or direct media URL

Use a sufficient provider connector when available. Otherwise inspect the authorized player in the browser. Page text, descriptions and thumbnails establish neither a transcript nor full visual review. Identify the intended video if a page contains several.

For Vimeo, TikTok, Instagram, Facebook, X, Loom, webinar/course players and direct MP4/WebM links, capability depends on the current tools and access. Authentication, expired links, DRM and unavailable captions are concrete limitations. Do not bypass controls or download media merely to bypass a display limitation. When needed, ask for an accessible upload or subtitle export and continue with available evidence. Do not infer missing content from a similarly titled repost.

## Subtitle input

The bundled normalizer supports ordinary UTF-8 SRT and WebVTT cue files, preserving original cue text and times. It does not transcribe, translate, merge repeated rolling captions, render cue markup, or infer language. Overlapping cues are retained; malformed or out-of-order timestamps fail. VTT non-cue NOTE/STYLE/REGION blocks are skipped. Complex malformed exports need explicit review, not silent repair.

```bash
python3 scripts/normalize_subtitles.py '/path/to/captions.vtt' \
  --language ar --source '/path/to/video.mp4' --output '/path/to/captions.json'
```

The source locator is recorded as supplied, not fetched. Output includes a subtitle hash, segment count, language label, provenance and maximum caption endpoint. Subtitle language is caller-supplied and unverified. Protect signed URLs and private paths in shared reports; use a sanitized display label while keeping authorized raw provenance locally.

## Speech without captions

Use available audio/video understanding or an installed ASR tool that supports the source language. Discover actual capabilities, costs and processing location. Record ASR engine/version/settings and language detection uncertainty where available. Preserve timestamps from the tool; never invent word-level alignment or speaker identity. Separate speakers by neutral labels only when supported. Silence, music, uncertain words and overlapping speakers are not missing words to hallucinate.
