# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Solo creator / Facebook Page operator running LoopFlow locally on Windows to produce and publish short-form vertical videos (Facebook Reels) for their own Facebook Page(s).

## Product Purpose

LoopFlow enables a solo operator to generate AI videos (via Google Flow or Meta Muse AI) or load local video files, upscale and brand them to 1080p 60FPS vertical format with logo and text watermarks via FFmpeg, and auto-publish them directly to a Facebook Page. Success is a fast, reliable daily single-video generation, 1080p60 branding, and publishing workflow with clear status visibility.

## Positioning

100% autonomous, local-first video creation and Facebook Page publishing with zero Meta Graph APIs, OAuth tokens, or paid generation API keys—using the operator's real authenticated Google Chrome browser via Chrome DevTools Protocol (CDP) alongside local FFmpeg rendering.

## Operating Context

- Local Windows desktop environment running a Python HTTP dashboard (`app.py` at `http://localhost:5000`), FFmpeg, Playwright, and Google Chrome with a persistent profile (`./chrome_fb_profile`) on CDP port 9222.
- Entry points: Web Dashboard (`run_ui.bat` / `python app.py`), drag-and-drop batch launcher (`run_uploader.bat`), and CLI tools (`fb_uploader.py`, `video_processor.py`, `ai_generator.py`).
- Core daily workflow:
  1. Generate a 9:16 video via Google Flow (`flow.google.com`, Omni 1.2 Flash, 720p, 10s, persistent project UUID) or Meta Muse AI (`muse.ai`), or select/drop a local video file.
  2. Render 1080p 60FPS vertical MP4 (CRF 18) with bottom-right logo overlay and optional text watermark synced with `.env`.
  3. Connect to Chrome over CDP, switch into the target Facebook Page if prompted, upload inside the `Create post` modal, enter caption/tags, wait for copyright verification, publish, and auto-close Chrome after a configurable countdown.

## Capabilities and Constraints

- **Confirmed capabilities:** AI video generation (`google_flow`, `muse`), FFmpeg 1080p60 vertical rendering and watermarking, live `.env` and `config.json` settings sync, Chrome CDP launch and status monitoring, Facebook Page auto-publishing with copyright wait and auto-close timer, live progress bar and streaming logs, embedded preview player, and recent exports gallery.
- **Observed technical stack & boundaries:** Python standard-library `ThreadingHTTPServer` (`app.py`) serving a single-file web UI (`ui/index.html` using Tailwind CSS CDN, Lucide icons CDN, and vanilla JS), Playwright (`>=1.40.0`), FFmpeg, and local Google Chrome.
- **Open / unconfirmed decisions:**
  - Whether keeping zero Node/build-step (`app.py` + static `ui/index.html`) and Windows/Chrome CDP assumptions is a strict long-term constraint.
  - Whether the repository's current `Athal Hub` text watermark, `assets/logo.png`, and `config.json` target Page ID are permanent operator brand defaults or sample defaults that may be generalized.

## Brand Commitments

- **Product name:** LoopFlow.
- **Existing assets:** Watermark logo at `assets/logo.png`.
- **Unconfirmed defaults in repository:** `Athal Hub` watermark text (`.env.example`, `ui/index.html`) and Facebook Page `61596665110405` (`config.json`, `ui/index.html`) — preserve unless the operator explicitly asks to change or generalize them.

## Evidence on Hand

- Application source and documentation: `README.md`, `app.py`, `ai_generator.py`, `video_processor.py`, `fb_uploader.py`, `ui/index.html`, `config.json`, `.env.example`, `requirements.txt`, and Windows `.bat` launchers.
- Brand asset: `assets/logo.png`.
- Local sample media: source clips in `uploads/` and rendered 1080p60 outputs in `exports/`.
- **Absences:** No automated test suite, external analytics, testimonials, or public marketing proof exist in the repository; future work must not fabricate user quotes, performance metrics, or deployment claims.

## Product Principles

- **Zero-API local autonomy:** Depend on the operator's real authenticated Chrome session (CDP) and local FFmpeg rather than paid APIs or Meta app review gates.
- **Clear daily single-video flow:** Prioritize speed, legibility, and live stage/log feedback across the generate → render → publish pipeline.
- **Guarded publishing:** Scope Facebook DOM automation strictly to the post modal, enforce copyright verification delays, and keep destructive or publish actions explicit.
- **Transparent local configuration:** Keep watermark, delay, and page settings inspectable and persisted cleanly in `.env` and `config.json`.
