# Facebook Page Video Uploader (Browser Automation)

An automated tool that uploads videos to your Facebook Page directly through your Google Chrome browser — **no Meta API, Graph API, or app review required**.

---

## 🌟 Features

- **Auto 1080p 60FPS Video Processing**:
  - Automatically exports vertical/horizontal videos to crisp **1080p at 60 FPS**.
  - Adds transparent **watermark logo in the bottom-right corner**.
  - Optional customizable **text watermark**.
  - All watermark and export settings managed easily via `.env`.
- **Standalone or Upload Mode**: Can export only (`--export-only`) or automatically upload the exported video directly to Facebook.
- **No Meta API Needed**: Automates your real Google Chrome browser just like a human user.
- **Bypasses Bot Detection & 2FA**:
  - Connects to an existing Chrome browser session using Chrome DevTools Protocol (`CDP`).
  - Uses your existing Facebook login session so you don't need to enter passwords or solve 2FA challenges every time.
- **Drag & Drop Support**: Drag any video file directly onto `run_uploader.bat` to start uploading immediately.
- **Flexible Targets**:
  - Standard Facebook Page profile (`https://www.facebook.com/<YourPageName>`)
  - Meta Business Suite Composer (`https://business.facebook.com/latest/composer`)
  - Personal feed / Page feed (`https://www.facebook.com`)
- **Smart Progress Monitoring**: Tracks video upload and processing, waiting until Facebook has completed the upload before clicking "Post".
- **Draft / Review Mode**: `--draft` flag allows you to upload the video and enter captions while letting you inspect and click "Post" manually.

---

## 🚀 Quick Start Guide

### Step 1: Install Dependencies
Open PowerShell or Command Prompt in this folder and install dependencies:
```bash
pip install -r requirements.txt
```

### Step 2: Launch Chrome with Remote Debugging
Before running the uploader, run:
```bash
start_chrome_debug.bat
```
- **Option 1 (Recommended)**: Launches Chrome on port 9222 with a dedicated automation profile. If this is your first time, log into Facebook once in this browser window. Your login stays saved permanently.
- **Option 2**: Re-launches your existing default Chrome with remote debugging enabled.

> **Tip**: If you run `run_uploader.bat` without starting Chrome first, the tool will offer to launch Chrome automatically for you!

### Step 3: Run Automation

You have 4 easy ways to run the upload:

#### Method A: Modern Web UI Dashboard (Recommended)
Double-click **`run_ui.bat`** or run:
```bash
python app.py
```
This opens the modern interactive dashboard at `http://localhost:5000` with:
- Drag-and-drop video drop zone & native Windows file picker
- Live in-browser video preview player
- Visual Watermark & Logo controls (live sync to `.env`)
- 1-click **Render 1080p60 & Upload to Facebook** or **Render Only**
- Real-time animated progress bar & streaming terminal logs
- Gallery of exported videos with quick playback

#### Method B: Drag & Drop (Fast CLI)
Simply **drag and drop** your video file (.mp4, .mov, etc.) directly onto **`run_uploader.bat`**.

#### Method C: Interactive Menu
Double-click **`run_uploader.bat`** or run:
```bash
python fb_uploader.py
```
It will guide you with prompts:
1. Video file path
2. Caption / description
3. Facebook Page URL (optional)

#### Method D: Command-Line / Terminal
Run with direct arguments:
```bash
python fb_uploader.py --video "C:\Videos\demo.mp4" --caption "Check out our latest update! #viral" --page "https://www.facebook.com/myawesomepage"
```

---

## ⚙️ Command-Line Arguments

| Flag | Short | Description | Default |
|---|---|---|---|
| `--video` | `-v` | Absolute path to video file (.mp4, .mov, .mkv, .avi, etc.) | Interactive prompt |
| `--caption` | `-c` | Text / description for the post | Interactive prompt |
| `--title` | `-t` | Optional video title (used in Meta Business Suite) | `""` |
| `--page` | `-p` | Target Facebook Page URL | From `config.json` |
| `--mode` | `-m` | Browser mode: `cdp` (attach to Chrome) or `profile` (isolated profile) | `cdp` |
| `--port` | | Chrome CDP debugging port | `9222` |
| `--draft` | | Prepares the upload and caption without clicking "Post" | `False` |
| `--copyright-wait` | `-w` | Seconds to wait for Facebook copyright/audio check before publishing | `30` |
| `--no-process` | | Skip 1080p 60fps export and watermark; upload original video directly | `False` |
| `--export-only` | | Only export video to 1080p 60fps with watermark/logo (do not upload) | `False` |
| `--close-delay` | | Seconds to wait before automatically closing Chrome after posting | `30` |
| `--keep-open` | | Keep Chrome open after upload completes (disable auto-close) | `False` |
| `--timeout` | | Maximum seconds to wait for video upload completion | `240` |

---

## 🎨 Watermark & Export Configuration (`.env`)

You can customize video resolution, framerate, and watermark overlays in `.env`:

```env
# Enable/Disable automatic video processing before Facebook upload
ENABLE_VIDEO_PROCESSING=true

# Export specs
EXPORT_FPS=60
EXPORT_CRF=18
EXPORT_PRESET=fast
EXPORTS_DIR=./exports

# LOGO WATERMARK SETTINGS (Bottom-Right Corner)
LOGO_PATH=./assets/logo.png
LOGO_WIDTH=160
LOGO_PADDING_X=35
LOGO_PADDING_Y=45
LOGO_OPACITY=0.90

# TEXT WATERMARK SETTINGS (Optional)
WATERMARK_TEXT=Athal Hub
WATERMARK_POSITION=top_right
WATERMARK_FONT_SIZE=28
WATERMARK_FONT_COLOR=white@0.85
WATERMARK_BOX=true
WATERMARK_BOX_COLOR=black@0.4

# BROWSER SETTINGS
# Automatically close Chrome 30 seconds after posting (set 0 to keep open)
AUTO_CLOSE_CHROME_SECONDS=30
```

### Standalone Video Exporting:
If you want to process and export a video with the logo without uploading to Facebook:
```bash
python video_processor.py --input "C:\path\to\video.mp4"
```
Or with `fb_uploader.py`:
```bash
python fb_uploader.py --video "C:\path\to\video.mp4" --export-only
```

---

## 📁 Configuration (`config.json`)

You can edit `config.json` to customize your defaults:

```json
{
  "target_page_url": "https://www.facebook.com/profile.php?id=61594808139600",
  "connection_mode": "cdp",
  "cdp_port": 9222,
  "chrome_profile_dir": "./chrome_fb_profile",
  "timeout_seconds": 240,
  "copyright_wait_seconds": 30,
  "auto_publish": true,
  "chrome_binary_path": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
}
```

---

## 💡 How It Works Behind the Scenes

```
+-------------------+       CDP (Port 9222)       +-----------------------+
|  fb_uploader.py   |  ======================>    | Real Google Chrome    |
|  (Playwright)     |                             | (User Profile / Auth) |
+-------------------+                             +-----------------------+
         |                                                    |
         | 1. Navigates to Page / Composer                    |
         | 2. Switches into Page profile (if needed)          |
         | 3. Injects video via native file input             |
         | 4. Types caption using Lexical editor events       |
         | 5. Waits for upload progress to reach 100%         |
         | 6. Clicks "Post" button                            |
         v                                                    v
+-------------------------------------------------------------------------+
|                  Facebook Page Post Published!                          |
+-------------------------------------------------------------------------+
```

---

## ❓ Troubleshooting

1. **"Chrome is not currently open with debugging port 9222"**:
   - Double-click `start_chrome_debug.bat` and pick Option 1, or let `fb_uploader.py` auto-launch it when prompted.
2. **"Facebook asks to log in"**:
   - Complete the login once in the opened Chrome window. Since cookies and profile are stored in `chrome_fb_profile`, you won't need to log in again.
3. **"Page shows 'Switch into <Page Name>' banner"**:
   - The tool will automatically detect and click "Switch Now". Alternatively, switch to your Page profile in Facebook before running.
4. **"Large video upload timing out"**:
   - For videos larger than 100MB, increase the timeout using `--timeout 600` (10 minutes) or set `"timeout_seconds": 600` in `config.json`.
