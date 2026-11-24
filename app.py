import os
import sys
import json
import time
import urllib.parse
import threading
import subprocess
import webbrowser
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

# Import local automation modules
from video_processor import process_video, load_env
from fb_uploader import (
    load_config,
    save_config,
    is_cdp_port_open,
    start_chrome_cdp,
    validate_video_file,
    ensure_facebook_logged_in,
    handle_page_switch_prompt,
    handle_post_upload
)
from ai_generator import generate_video_with_ai
from playwright.sync_api import sync_playwright

PORT = 5000
BASE_DIR = Path(__file__).parent.resolve()
UI_DIR = BASE_DIR / "ui"
EXPORTS_DIR = BASE_DIR / "exports"
UPLOADS_DIR = BASE_DIR / "uploads"
ASSETS_DIR = BASE_DIR / "assets"
CONFIG_FILE = BASE_DIR / "config.json"
ENV_FILE = BASE_DIR / ".env"

EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
UI_DIR.mkdir(parents=True, exist_ok=True)

# Global Job State
job_lock = threading.Lock()
job_state = {
    "is_running": False,
    "stage": "idle",       # "idle", "ai_generating", "encoding", "uploading", "countdown", "success", "error"
    "progress": 0,
    "message": "Ready",
    "logs": [],
    "exported_video": None,
    "generated_video": None,
    "error": None
}


def add_log(msg: str, level: str = "info"):
    timestamp = time.strftime("%H:%M:%S")
    with job_lock:
        job_state["logs"].append({"time": timestamp, "msg": msg, "level": level})
        if len(job_state["logs"]) > 250:
            job_state["logs"].pop(0)


def update_job_progress(percent: float, message: str, stage: str = None):
    with job_lock:
        job_state["progress"] = round(percent, 1)
        job_state["message"] = message
        if stage:
            job_state["stage"] = stage
    add_log(message, level="info")


def background_job_worker(video_path_str: str, caption: str, page_url: str, action: str, close_delay: int):
    """
    Background worker thread executing video export and/or Facebook upload.
    """
    global job_state

    with job_lock:
        job_state["is_running"] = True
        job_state["stage"] = "starting"
        job_state["progress"] = 0
        job_state["message"] = "Initializing job..."
        job_state["logs"].clear()
        job_state["error"] = None
        job_state["exported_video"] = None

    add_log(f"Starting job: {action}", "info")
    add_log(f"Input video: {video_path_str}", "info")

    try:
        input_video_path = validate_video_file(video_path_str)
        final_video_path = input_video_path

        env = load_env()
        config = load_config()

        # Step 1: Video Processing & 1080p 60FPS Export
        should_process = action in ["export_and_upload", "export_only"]
        if should_process:
            with job_lock:
                job_state["stage"] = "encoding"
            add_log("Starting 1080p 60FPS video rendering with watermarks...", "info")

            def encoding_callback(pct, msg):
                scaled_pct = pct * 0.45 if action == "export_and_upload" else pct
                update_job_progress(scaled_pct, msg, stage="encoding")

            exported = process_video(str(input_video_path), progress_callback=encoding_callback)
            final_video_path = exported

            with job_lock:
                job_state["exported_video"] = f"/exports/{exported.name}"

            add_log(f"Export completed: {exported.name}", "success")

            if action == "export_only":
                with job_lock:
                    job_state["progress"] = 100
                    job_state["stage"] = "success"
                    job_state["message"] = "Video export completed successfully!"
                    job_state["is_running"] = False
                add_log("Export-only workflow finished!", "success")
                return

        # Step 2: Facebook Upload Workflow
        if action in ["export_and_upload", "upload_only"]:
            with job_lock:
                job_state["stage"] = "uploading"
            update_job_progress(45 if should_process else 10, "Connecting to Chrome browser...", stage="uploading")

            port = config.get("cdp_port", 9222)
            profile_dir = Path(config.get("chrome_profile_dir", "./chrome_fb_profile"))
            chrome_path = config.get("chrome_binary_path", r"C:\Program Files\Google\Chrome\Application\chrome.exe")
            target_url = page_url.strip() if page_url else config.get("target_page_url", "")

            # Ensure Chrome is running
            if not is_cdp_port_open(port):
                add_log(f"Chrome port {port} not open. Launching Chrome...", "info")
                start_chrome_cdp(chrome_path, port, profile_dir, target_url)

            with sync_playwright() as p:
                add_log(f"Connecting to Chrome via CDP (http://localhost:{port})...", "info")
                browser = p.chromium.connect_over_cdp(f"http://localhost:{port}")
                context = browser.contexts[0] if browser.contexts else browser.new_context()
                page = context.pages[0] if context.pages else context.new_page()

                # Navigate if needed or if on a sub-tab (e.g. sk=reels_tab)
                if target_url:
                    clean_current = page.url.split("&sk=")[0].split("?sk=")[0]
                    clean_target = target_url.split("&sk=")[0].split("?sk=")[0]
                    if "&sk=" in page.url or clean_current.rstrip("/") != clean_target.rstrip("/"):
                        add_log(f"Navigating to {target_url}...", "info")
                        page.goto(target_url, wait_until="domcontentloaded", timeout=45000)
                    else:
                        add_log(f"Using active page: {page.url}", "info")

                ensure_facebook_logged_in(page)
                handle_page_switch_prompt(page)

                def fb_progress_callback(pct, msg):
                    base_offset = 45 if should_process else 10
                    scaled_pct = base_offset + (pct * (55 / 100) if should_process else pct * 0.9)
                    stage = "countdown" if "copyright" in msg.lower() else "uploading"
                    update_job_progress(scaled_pct, msg, stage=stage)

                copyright_wait = int(env.get("COPYRIGHT_WAIT_SECONDS", config.get("copyright_wait_seconds", 30)))
                timeout_sec = int(config.get("timeout_seconds", 240))

                add_log(f"Starting upload for {final_video_path.name}...", "info")
                handle_post_upload(
                    page,
                    final_video_path,
                    caption,
                    auto_publish=True,
                    timeout_sec=timeout_sec,
                    copyright_wait=copyright_wait,
                    progress_callback=fb_progress_callback
                )

                add_log("Facebook post submitted and published successfully!", "success")

                # Auto-close Chrome if requested
                if close_delay > 0:
                    with job_lock:
                        job_state["stage"] = "closing"
                    add_log(f"Post published! Closing Chrome in {close_delay} seconds...", "info")
                    for remaining in range(close_delay, 0, -1):
                        with job_lock:
                            job_state["message"] = f"Closing Chrome in {remaining}s..."
                        time.sleep(1)

                    add_log("Closing Chrome browser...", "info")
                    try:
                        for p_tab in context.pages:
                            try:
                                p_tab.close()
                            except Exception:
                                pass
                        browser.close()
                        add_log("Chrome closed cleanly.", "info")
                    except Exception as e:
                        add_log(f"Note closing Chrome: {e}", "info")

        with job_lock:
            job_state["progress"] = 100
            job_state["stage"] = "success"
            job_state["message"] = "Automation finished successfully!"
            job_state["is_running"] = False

        add_log("Workflow completed with 100% success!", "success")

    except Exception as err:
        import traceback
        tb = traceback.format_exc()
        add_log(f"Error: {err}", "error")
        with job_lock:
            job_state["is_running"] = False
            job_state["stage"] = "error"
            job_state["error"] = str(err)
            job_state["message"] = f"Failed: {err}"
        print(f"[ERROR in Job] {err}\n{tb}")


def ai_background_worker(prompt: str, provider: str, aspect_ratio: str, caption: str, page_url: str, action: str, close_delay: int):
    """
    Executes AI video generation (Google Flow or Muse), then optionally
    encodes with 1080p60 watermarks and uploads to Facebook.
    """
    global job_state

    with job_lock:
        job_state["is_running"] = True
        job_state["stage"] = "ai_generating"
        job_state["progress"] = 0
        job_state["message"] = f"Generating video with {provider}..."
        job_state["logs"].clear()
        job_state["error"] = None
        job_state["exported_video"] = None
        job_state["generated_video"] = None

    add_log(f"Starting AI video generation with provider: {provider}", "info")
    add_log(f"Prompt: {prompt}", "info")

    try:
        def ai_progress(pct, msg):
            scale = 0.4 if action == "generate_and_upload" else 1.0
            update_job_progress(pct * scale, msg, stage="ai_generating")

        # Step 1: AI Video Generation
        generated_video_path = generate_video_with_ai(
            prompt=prompt,
            provider=provider,
            aspect_ratio=aspect_ratio,
            progress_callback=ai_progress
        )

        with job_lock:
            job_state["generated_video"] = str(generated_video_path.resolve())

        add_log(f"AI video generated successfully: {generated_video_path.name}", "success")

        if action == "generate_only":
            with job_lock:
                job_state["progress"] = 100
                job_state["stage"] = "success"
                job_state["message"] = f"AI Video ready: {generated_video_path.name}"
                job_state["is_running"] = False
            add_log("Generation completed! Video ready for preview or export.", "success")
            return

        # Step 2: Auto-upload to Facebook with 1080p60 watermark
        background_job_worker(
            video_path_str=str(generated_video_path.resolve()),
            caption=caption if caption else prompt[:140],
            page_url=page_url,
            action="export_and_upload",
            close_delay=close_delay
        )

    except Exception as err:
        import traceback
        tb = traceback.format_exc()
        add_log(f"AI Generation Error: {err}", "error")
        with job_lock:
            job_state["is_running"] = False
            job_state["stage"] = "error"
            job_state["error"] = str(err)
            job_state["message"] = f"Failed: {err}"
        print(f"[ERROR in AI Job] {err}\n{tb}")


class AppRequestHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        # Enable CORS and disable caching for API
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        url_parts = urllib.parse.urlparse(self.path)
        path = url_parts.path

        # 1. API: Status
        if path == "/api/status":
            cfg = load_config()
            env = load_env()
            status_data = {
                "chrome_connected": is_cdp_port_open(cfg.get("cdp_port", 9222)),
                "target_page_url": cfg.get("target_page_url", ""),
                "active_job": job_state,
                "env_settings": env
            }
            self.send_json(status_data)
            return

        # 2. API: Config
        elif path == "/api/config":
            cfg = load_config()
            env = load_env()
            self.send_json({"config": cfg, "env": env})
            return

        # 3. API: Logs
        elif path == "/api/logs":
            with job_lock:
                self.send_json(job_state)
            return

        # 4. API: Browse Files using Native Windows Dialog
        elif path == "/api/browse-file":
            query = urllib.parse.parse_qs(url_parts.query)
            mode = query.get("type", ["video"])[0]

            def show_dialog():
                try:
                    import tkinter as tk
                    from tkinter import filedialog
                    root = tk.Tk()
                    root.withdraw()
                    root.attributes('-topmost', True)
                    if mode == "logo":
                        ft = [("Image files", "*.png;*.jpg;*.jpeg;*.webp"), ("All files", "*.*")]
                        title = "Select Logo Image"
                    else:
                        ft = [("Video files", "*.mp4;*.mov;*.avi;*.mkv;*.webm;*.m4v"), ("All files", "*.*")]
                        title = "Select Video File"
                    selected = filedialog.askopenfilename(title=title, filetypes=ft)
                    root.destroy()
                    return selected
                except Exception:
                    return ""

            # Run in worker thread
            result = show_dialog()
            self.send_json({"file_path": result})
            return

        # 5. API: Exports list
        elif path == "/api/exports":
            files = []
            if EXPORTS_DIR.exists():
                for f in sorted(EXPORTS_DIR.glob("*.mp4"), key=os.path.getmtime, reverse=True):
                    files.append({
                        "name": f.name,
                        "size_mb": round(f.stat().st_size / (1024 * 1024), 2),
                        "modified": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(f.stat().st_mtime)),
                        "url": f"/exports/{urllib.parse.quote(f.name)}"
                    })
            self.send_json({"exports": files})
            return

        # 5b. API: Video Preview for local video path
        elif path == "/api/preview":
            query = urllib.parse.parse_qs(url_parts.query)
            local_path_str = query.get("path", [""])[0]
            if local_path_str:
                p = Path(local_path_str)
                if p.exists() and p.is_file() and p.suffix.lower() in [".mp4", ".mov", ".webm", ".m4v"]:
                    self.serve_file(p, "video/mp4")
                    return
            self.send_error(404, "Preview video not found")
            return

        # 6. Static files: /exports/<filename>
        elif path.startswith("/exports/"):
            filename = urllib.parse.unquote(path[len("/exports/"):])
            filepath = EXPORTS_DIR / filename
            if filepath.exists() and filepath.is_file():
                self.serve_file(filepath, "video/mp4")
                return
            else:
                self.send_error(404, "Exported file not found")
                return

        # 7. Static files: /assets/<filename>
        elif path.startswith("/assets/"):
            filename = urllib.parse.unquote(path[len("/assets/"):])
            filepath = ASSETS_DIR / filename
            if filepath.exists() and filepath.is_file():
                ext = filepath.suffix.lower()
                ctype = "image/png" if ext == ".png" else "image/jpeg"
                self.serve_file(filepath, ctype)
                return
            else:
                self.send_error(404, "Asset not found")
                return

        # 8. Main App UI
        elif path in ["/", "/index.html"]:
            index_path = UI_DIR / "index.html"
            if index_path.exists():
                self.serve_file(index_path, "text/html; charset=utf-8")
                return
            else:
                self.send_error(404, "UI index.html not found")
                return

        super().do_GET()

    def do_POST(self):
        url_parts = urllib.parse.urlparse(self.path)
        path = url_parts.path

        # Direct Video Binary Upload (Drag and Drop support)
        if path == "/api/upload-video":
            query = urllib.parse.parse_qs(url_parts.query)
            filename = query.get("filename", ["uploaded_video.mp4"])[0]
            # Sanitize filename
            safe_name = "".join(c for c in filename if c.isalnum() or c in "._- ")
            if not safe_name.lower().endswith((".mp4", ".mov", ".avi", ".mkv", ".webm")):
                safe_name += ".mp4"
            target_path = UPLOADS_DIR / safe_name
            try:
                content_length = int(self.headers.get("Content-Length", 0))
                bytes_read = 0
                with open(target_path, "wb") as f:
                    while bytes_read < content_length:
                        chunk_size = min(65536, content_length - bytes_read)
                        chunk = self.rfile.read(chunk_size)
                        if not chunk:
                            break
                        f.write(chunk)
                        bytes_read += len(chunk)
                size_mb = round(target_path.stat().st_size / (1024 * 1024), 2)
                self.send_json({
                    "success": True,
                    "file_path": str(target_path.resolve()),
                    "filename": target_path.name,
                    "size_mb": size_mb
                })
                return
            except Exception as e:
                self.send_json({"error": f"Upload failed: {e}"}, status=500)
                return

        # Open Explorer Folder
        elif path == "/api/open-folder":
            body = self.get_json_body()
            target_type = body.get("folder", "exports")
            folder_to_open = EXPORTS_DIR if target_type == "exports" else (ASSETS_DIR if target_type == "assets" else BASE_DIR)
            try:
                if sys.platform == "win32":
                    os.startfile(str(folder_to_open.resolve()))
                else:
                    subprocess.Popen(["xdg-open", str(folder_to_open.resolve())])
                self.send_json({"success": True})
            except Exception as e:
                self.send_json({"error": str(e)}, status=500)
            return

        body = self.get_json_body()

        # 1. Start Job
        if path == "/api/start-job":
            with job_lock:
                if job_state["is_running"]:
                    self.send_json({"error": "A job is already running"}, status=400)
                    return

            video_path = body.get("video_path", "").strip()
            caption = body.get("caption", "").strip()
            page_url = body.get("page_url", "").strip()
            action = body.get("action", "export_and_upload")
            close_delay = int(body.get("close_delay", 30))

            if not video_path:
                self.send_json({"error": "No video file provided"}, status=400)
                return

            # Update target page in config if provided
            if page_url:
                cfg = load_config()
                if cfg.get("target_page_url") != page_url:
                    cfg["target_page_url"] = page_url
                    save_config(cfg)

            # Start thread
            t = threading.Thread(
                target=background_job_worker,
                args=(video_path, caption, page_url, action, close_delay),
                daemon=True
            )
            t.start()

            self.send_json({"success": True, "message": "Job started successfully"})
            return

        # 2. Update Config & .env
        elif path == "/api/config":
            new_env = body.get("env", {})
            new_cfg = body.get("config", {})

            # Update .env
            current_env = load_env()
            current_env.update(new_env)
            with open(ENV_FILE, "w", encoding="utf-8") as f:
                for k, v in current_env.items():
                    f.write(f"{k}={v}\n")

            # Update config.json
            current_cfg = load_config()
            current_cfg.update(new_cfg)
            save_config(current_cfg)

            self.send_json({"success": True, "message": "Settings saved successfully"})
            return

        # 3. Launch Chrome with port 9222
        elif path == "/api/launch-chrome":
            cfg = load_config()
            port = cfg.get("cdp_port", 9222)
            profile_dir = Path(cfg.get("chrome_profile_dir", "./chrome_fb_profile"))
            chrome_path = cfg.get("chrome_binary_path", r"C:\Program Files\Google\Chrome\Application\chrome.exe")
            target_url = cfg.get("target_page_url", "https://www.facebook.com")

            t = threading.Thread(
                target=start_chrome_cdp,
                args=(chrome_path, port, profile_dir, target_url),
                daemon=True
            )
            t.start()
            self.send_json({"success": True, "message": "Launching Chrome..."})
            return

        # 4. AI Video Generation (Google Flow / Muse)
        elif path == "/api/ai/generate":
            with job_lock:
                if job_state["is_running"]:
                    self.send_json({"error": "A job is already running"}, status=400)
                    return

            prompt = body.get("prompt", "").strip()
            provider = body.get("provider", "google_flow").strip()
            aspect_ratio = body.get("aspect_ratio", "9:16").strip()
            caption = body.get("caption", "").strip()
            page_url = body.get("page_url", "").strip()
            action = body.get("action", "generate_only")
            close_delay = int(body.get("close_delay", 30))

            if not prompt:
                self.send_json({"error": "Prompt cannot be empty"}, status=400)
                return

            flow_project_id = body.get("flow_project_id")
            cfg = load_config()
            cfg_changed = False
            if flow_project_id is not None and cfg.get("flow_project_id") != flow_project_id.strip():
                cfg["flow_project_id"] = flow_project_id.strip()
                cfg_changed = True

            if page_url and cfg.get("target_page_url") != page_url:
                cfg["target_page_url"] = page_url
                cfg_changed = True

            if cfg_changed:
                save_config(cfg)

            t = threading.Thread(
                target=ai_background_worker,
                args=(prompt, provider, aspect_ratio, caption, page_url, action, close_delay),
                daemon=True
            )
            t.start()
            self.send_json({"success": True, "message": f"AI Video generation with {provider} started"})
            return

        self.send_error(404, "Endpoint not found")

    def get_json_body(self):
        try:
            content_length = int(self.headers.get("Content-Length", 0))
            if content_length > 0:
                raw_data = self.rfile.read(content_length).decode("utf-8")
                return json.loads(raw_data)
        except Exception:
            pass
        return {}

    def send_json(self, data, status=200):
        body = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def serve_file(self, filepath: Path, content_type: str):
        try:
            file_size = filepath.stat().st_size
            range_header = self.headers.get("Range")

            if range_header and range_header.startswith("bytes="):
                try:
                    ranges = range_header[6:].split("-")
                    start = int(ranges[0]) if ranges[0] else 0
                    end = int(ranges[1]) if ranges[1] else file_size - 1
                    if end >= file_size:
                        end = file_size - 1
                    length = end - start + 1

                    self.send_response(206)
                    self.send_header("Content-Type", content_type)
                    self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
                    self.send_header("Content-Length", str(length))
                    self.send_header("Accept-Ranges", "bytes")
                    self.end_headers()

                    with open(filepath, "rb") as f:
                        f.seek(start)
                        remaining = length
                        while remaining > 0:
                            chunk = f.read(min(remaining, 65536))
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                            remaining -= len(chunk)
                    return
                except Exception:
                    pass

            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(file_size))
            self.send_header("Accept-Ranges", "bytes")
            self.end_headers()

            with open(filepath, "rb") as f:
                while chunk := f.read(65536):
                    try:
                        self.wfile.write(chunk)
                    except (BrokenPipeError, ConnectionResetError):
                        break
        except Exception as e:
            self.send_error(500, f"Error reading file: {e}")


def run_server():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), AppRequestHandler)
    print("\n" + "=" * 65)
    print("           LoopFlow - Autonomous AI Video & Social Studio      ")
    print(f"               Web Dashboard: http://localhost:{PORT}          ")
    print("=" * 65)

    def launch_browser():
        time.sleep(1.2)
        url = f"http://localhost:{PORT}"
        # Try to launch Chrome in app-window mode
        chrome_exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        if os.path.exists(chrome_exe):
            try:
                subprocess.Popen([chrome_exe, f"--app={url}"])
                return
            except Exception:
                pass
        webbrowser.open(url)

    threading.Thread(target=launch_browser, daemon=True).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Stopping UI Studio server...")
        server.shutdown()


if __name__ == "__main__":
    run_server()
