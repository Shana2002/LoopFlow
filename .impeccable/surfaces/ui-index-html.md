---
version: 1
slug: "ui-index-html"
primary_target: "ui/index.html"
related_targets: []
---

# Surface Brief — LoopFlow Studio Dashboard (`ui/index.html`)

- **Scope:** Primary studio dashboard (`/` and `/index.html`) served by `app.py`
- **Visitor Mode:** Operate
- **Audience & Job:** Solo creator / Facebook Page operator running LoopFlow locally on Windows to generate AI Reels or process local clips, apply 1080p60 logo/text watermarks via FFmpeg, and auto-publish via Chrome CDP (port 9222).
- **Primary Actions:** Switch between AI Video Generator (Google Flow / Muse AI) and Local Video upload; preview 9:16 video with live logo/text watermark overlay; configure caption, hashtags, target Facebook Page, and render/publish (`generate_only`, `generate_and_upload`, `export_and_upload`, `export_only`); inspect live execution logs, watermark/delay specs, and exported 1080p60 videos.
- **Constraints:** Zero backend changes (`app.py`, `ai_generator.py`, `video_processor.py`, `fb_uploader.py`, `config.json`, `.env` untouched). Single-file `ui/index.html` with no Node/build step. Preserve all existing API endpoints, presets, quick inspiration prompts, hashtag pills, and `Athal Hub` defaults.

## Direction contract

- **THESIS:** A tactile archival reel index and proofing desk in warm daylight card stock that treats every daily Reel as an inspectable physical record across three explicit pipeline stages—refusing the generic dark-navy glowing SaaS dashboard.
- **OWN-WORLD:** Warm uncoated paper ground (`#F4EFE6`), muted archival rail (`#EAE3D5`), crisp bone work surface (`#FFFDF9`), espresso-carbon ink (`#1C1917`), Athal-amber primary accent (`#D97706`), semantic stamp greens/reds/blues (`#15803D`, `#DC2626`, `#1D4ED8`), `Barlow` UI typography with `JetBrains Mono` tabular telemetry, 1px hairline borders (`#C9BFA9`), and zero glass blur.
- **STORY:** The operator opens localhost:5000, confirms Chrome CDP port 9222 status and current pipeline stage at a glance, enters a prompt or drops a clip, verifies the live 9:16 watermark proof overlay directly on the monitor plate, triggers 1080p60 render and Facebook upload, and tracks progress, terminal logs, and saved exports without modal interruptions or `alert()` popups.
- **FIRST VIEWPORT:** A 56px studio header with LoopFlow mark, Chrome CDP status badge, Launch Chrome, and Exports actions; a 52px 3-stage pipeline rail (`1 Source`, `2 Render 1080p60`, `3 Publish FB`) with live progress bar and stamped status tokens; and a 2-column workspace pairing the source/caption editor + bordered dark 9:16 proof plate (showing live logo & text watermark placement) on the left with a tabbed right-hand inspector (`Specs`, `Logs`, `Exports`).
- **FORM:** Archival Reel Index, candidate 4 of 7 (`seed:44994027c8797e80`), raised with bordered media plates (lexicon), explicit stamped stage tokens (ticket wallet), and single-hue amber focus hierarchy (star atlas).
- **Signature Interaction & Motion Grammar:** Interactive 9:16 Watermark Proof Monitor updates logo size, padding, opacity, and text watermark placement live in CSS as sliders move, plus 1-click export-to-preview loading; transitions stay crisp at 150–200ms exponential ease-out (`cubic-bezier(0.16, 1, 0.3, 1)`) conveying state swaps and toast arrivals without decorative motion.
- **FINISH:** unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
