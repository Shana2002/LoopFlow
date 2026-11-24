# LoopFlow 🚀
### Autonomous AI Video Generation, 1080p60 Enhancement & Social Auto-Publishing Engine

LoopFlow is an all-in-one automation platform that generates AI videos, processes and upscales them to high-framerate 1080p 60FPS with branded watermarks, and publishes them directly to your Facebook Page — **100% autonomously, with zero Meta Graph APIs or paid API keys required**.

---

## 🌟 Key Features

### 1. 🤖 AI Video Generation
- **Google Flow (`flow.google.com`)**:
  - Automatically selects **Omni 1.2 Flash**, **9:16 Vertical (Reels)**, **Ingredients** subtype, **720p**, **10-second duration**, and **1 output** (30 credits).
  - Handles the download submenu automatically (`720p Original size`).
  - **Persistent Project Management**: Automatically navigates to saved project IDs, or creates a new project on first run and auto-saves the UUID into `config.json`.
- **Meta Muse AI (`muse.ai`)**:
  - Connects to Meta's personal AI agent generation portal for high-quality alternative video outputs.

### 2. 🎬 FFmpeg 1080p 60FPS Video Processing
- Upscales any vertical or horizontal video to crisp **1080p at 60 FPS** (CRF 18 quality).
- Automatically converts any aspect ratio to standard **9:16 Vertical (1080x1920)** for Facebook Reels.
- Overlays transparent **logo watermarks** in the bottom-right corner with configurable padding and opacity.
- Optional customizable **text watermarks** (e.g. your page name).
- Live settings sync between the Web UI and `.env`.

### 3. 🌐 Facebook Page Auto-Publishing via Chrome CDP
- Connects directly to your real Google Chrome browser using the **Chrome DevTools Protocol (CDP)** on port 9222.
- **Zero API Keys & Zero Tokens**: Uses your existing authenticated browser cookies and login session. Bypasses 2FA challenges and Meta app review walls completely.
- **Comment-Proof Posting**: Strictly scopes automation to the modal `Create post` composer dialog, preventing media from ever posting into comments.
- **Auto-Switching**: Automatically handles Facebook's *"Switch into Page"* prompt.
- **Copyright & Processing Checks**: Waits for Facebook's automated audio and copyright validation before clicking Post.
- **Auto-Close**: Automatically closes Chrome after a configurable delay (default: 30 seconds) once publishing succeeds.

### 4. 💻 Modern Interactive Web Dashboard
- Beautiful dark-mode UI running on `http://localhost:5000`.
- 1-Click **"Generate with Google Flow"** or **"1-Click Generate & Post to FB"**.
- Drag & Drop zone for local source videos.
- Embedded video preview player.
- Live real-time streaming terminal logs and animated progress bars.
- Gallery of recent 1080p60 exported videos with instant playback.

---

## 🏗️ Architecture & Workflow

```
+-----------------------------------------------------------------------------------+
|                               LoopFlow Web Dashboard                              |
|                              (http://localhost:5000)                              |
+-----------------------------------------------------------------------------------+
         |                                                 |
  [AI Generation Mode]                            [Local Video Mode]
         |                                                 |
         v                                                 |
+----------------------------------+                       |
|        Google Flow / Muse        |                       |
|  - Omni 1.2 Flash · 9:16 · 720p  |                       |
|  - Auto-captures & downloads MP4 |                       |
+----------------------------------+                       |
         |                                                 |
         +------------------------>+<----------------------+
                                   |
                                   v
                   +-------------------------------+
                   |     FFmpeg Video Processor    |
                   |  - 1080p Vertical Upscaling   |
                   |  - 60 FPS Conversion (CRF 18) |
                   |  - Bottom-Right Logo Overlay  |
                   |  - Optional Text Watermark    |
                   +-------------------------------+
                                   |
                                   v
                   +-------------------------------+
                   |   Facebook Chrome Automation  |
                   |        (CDP Port 9222)        |
                   |  - Opens Create Post Dialog   |
                   |  - Injects 1080p60 Video      |
                   |  - Types Caption / Description|
                   |  - Waits for Copyright Check  |
                   |  - Clicks Publish             |
                   |  - Auto-closes Chrome         |
                   +-------------------------------+
                                   |
                                   v
                   +-------------------------------+
                   |  Published to Facebook Reel!  |
                   +-------------------------------+
```

---

## 📋 Prerequisites

Before installing LoopFlow, ensure your system has:

1. **Operating System**: Windows 10/11 (or macOS / Linux).
2. **Python 3.10+**: Download from [python.org](https://www.python.org/downloads/) (make sure to check *"Add Python to PATH"* during installation).
3. **Google Chrome**: Download from [google.com/chrome](https://www.google.com/chrome/).
4. **FFmpeg**: Required for 1080p 60fps video processing and watermarking.
   - **Windows via Winget (Fastest)**:
     ```powershell
     winget install Gyan.FFmpeg
     ```
   - **Windows Manual**: Download from [gyan.dev/ffmpeg/builds](https://www.gyan.dev/ffmpeg/builds/), extract, and add the `bin/` folder to your system `PATH`.
   - **Verification**: Run `ffmpeg -version` in PowerShell or Command Prompt to confirm.

---

## 🚀 Step-by-Step Installation Guide

### Step 1: Clone the Repository
Open your terminal or PowerShell and clone the project:
```bash
git clone https://github.com/your-username/LoopFlow.git
cd LoopFlow
```

### Step 2: Create a Python Virtual Environment (Recommended)
```bash
python -m venv venv
```
Activate the environment:
- **Windows (Command Prompt)**:
  ```cmd
  venv\Scripts\activate.bat
  ```
- **Windows (PowerShell)**:
  ```powershell
  venv\Scripts\Activate.ps1
  ```
- **macOS / Linux**:
  ```bash
  source venv/bin/activate
  ```

### Step 3: Install Required Dependencies
Install the required Python packages:
```bash
pip install -r requirements.txt
```
Install Playwright browser binaries:
```bash
playwright install chromium
```

---

## ⚙️ Configuration

### 1. Environment Variables (`.env`)
Create or edit `.env` in the root folder to customize your logo, watermarks, and delays:

```env
# Enable/Disable video rendering
ENABLE_VIDEO_PROCESSING=true

# Video Export Specifications
EXPORT_FPS=60
EXPORT_CRF=18
EXPORT_PRESET=fast
EXPORTS_DIR=./exports

# Logo Watermark Settings (Bottom-Right Corner)
LOGO_PATH=./assets/logo.png
LOGO_WIDTH=160
LOGO_PADDING_X=35
LOGO_PADDING_Y=45
LOGO_OPACITY=0.90

# Optional Text Watermark Settings
WATERMARK_TEXT=Athal Hub
WATERMARK_POSITION=center
WATERMARK_FONT_SIZE=42
WATERMARK_FONT_COLOR=white@0.85
WATERMARK_BOX=true
WATERMARK_BOX_COLOR=black@0.4

# Automation Delay Settings
COPYRIGHT_WAIT_SECONDS=30
AUTO_CLOSE_CHROME_SECONDS=30
```

### 2. Browser & Facebook Config (`config.json`)
Configure your target Facebook Page URL and Chrome path in `config.json`:

```json
{
  "target_page_url": "https://www.facebook.com/profile.php?id=61596665110405",
  "connection_mode": "cdp",
  "cdp_port": 9222,
  "chrome_profile_dir": "./chrome_fb_profile",
  "timeout_seconds": 240,
  "copyright_wait_seconds": 30,
  "auto_close_chrome_seconds": 30,
  "auto_publish": true,
  "chrome_binary_path": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  "flow_project_id": "50e2cd14-8014-43fa-bb63-9df5a5b1a87a",
  "flow_project_url": "https://flow.google.com/project/50e2cd14-8014-43fa-bb63-9df5a5b1a87a"
}
```

---

## 🔑 One-Time First-Time Browser Login

LoopFlow uses your real Google Chrome session via port 9222 so you never have to deal with 2FA or password prompts again.

1. Double-click **`start_chrome_debug.bat`** (or launch via the Web UI button **"Launch Chrome"**).
2. Choose **Option 1** to start Chrome with the dedicated profile.
3. In this Chrome window:
   - Log into **Facebook** (`facebook.com`) and switch to your target Facebook Page.
   - Log into **Google Flow** (`flow.google.com`) with your Google account.
4. **Done!** Your sessions and cookies remain securely saved inside `./chrome_fb_profile`. You will not need to log in again.

---

## 🎯 How to Run LoopFlow

### Option A: Modern Web Dashboard (Recommended)
Double-click **`run_ui.bat`** or run:
```bash
python app.py
```
Open your browser to:
```
http://localhost:5000
```
- **AI Mode**: Choose Google Flow or Muse, type your video prompt, and hit **"1-Click Generate & Post to FB"**.
- **Local Video Mode**: Drag and drop any video, customize watermarks with live sliders, and hit **"1080p60 Export & Post"**.

### Option B: Drag & Drop CLI
Simply **drag and drop** any video file (.mp4, .mov, .mkv) onto **`run_uploader.bat`**.

### Option C: Command-Line Interface (CLI)
Run directly with terminal arguments:
```bash
python fb_uploader.py --video "C:\path\to\video.mp4" --caption "My awesome reel #viral" --page "https://www.facebook.com/profile.php?id=61596665110405"
```

### Option D: Video Enhancement Only (No Upload)
To upscale and add watermarks to a local video without uploading to Facebook:
```bash
python video_processor.py --input "C:\path\to\input.mp4"
```
Or via CLI:
```bash
python fb_uploader.py --video "C:\path\to\video.mp4" --export-only
```

---

## 🛠️ CLI Options Reference

| Argument | Flag | Description | Default |
|---|---|---|---|
| `--video` | `-v` | Path to video file (`.mp4`, `.mov`, `.mkv`, etc.) | Interactive prompt |
| `--caption` | `-c` | Text description/caption for the Facebook post | `""` |
| `--page` | `-p` | Target Facebook Page URL | From `config.json` |
| `--mode` | `-m` | Browser mode (`cdp` or `profile`) | `cdp` |
| `--port` | | Chrome CDP debugging port | `9222` |
| `--draft` | | Upload video and fill caption without clicking Publish | `False` |
| `--copyright-wait`| `-w` | Seconds to wait for Facebook copyright/audio check | `30` |
| `--no-process` | | Skip 1080p60 FFmpeg processing and watermark | `False` |
| `--export-only` | | Only export 1080p60 video; do not upload to Facebook | `False` |
| `--close-delay` | | Seconds to wait before closing Chrome after posting | `30` |
| `--keep-open` | | Keep Chrome open after upload completes (no auto-close) | `False` |
| `--timeout` | | Maximum seconds to wait for upload completion | `240` |

---

## ❓ Frequently Asked Questions & Troubleshooting

#### 1. Why does Chrome need port 9222?
LoopFlow uses Chrome DevTools Protocol (`CDP`) to interact with your real authenticated browser. This means Facebook and Google treat the automation as a genuine human user — completely avoiding bot bans, CAPTCHAs, or Meta Graph API restrictions.

#### 2. What if Chrome isn't open when I run a job?
The app will automatically detect if port 9222 is closed and launch Google Chrome for you in the background with the debugging flags enabled.

#### 3. Where are the exported videos saved?
All 1080p 60fps processed videos are stored in `./exports/`. You can quickly access them by clicking the **"Exports"** folder button in the top navigation bar of the Web Dashboard.

#### 4. How do I change the watermark logo?
Replace `./assets/logo.png` with your own transparent PNG image, or update `LOGO_PATH` in `.env` (or via the **Visual Branding & Logo** slider in the Web Dashboard).

---

## 📄 License
This project is for personal and creator automation. Distributed under the MIT License.
