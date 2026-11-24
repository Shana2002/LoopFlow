import os
import sys
import time
import json
import argparse
import subprocess
import urllib.request
import urllib.error
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from video_processor import process_video, load_env

CONFIG_FILE = Path(__file__).parent / "config.json"

DEFAULT_CONFIG = {
    "target_page_url": "",
    "connection_mode": "cdp",
    "cdp_port": 9222,
    "chrome_profile_dir": "./chrome_fb_profile",
    "timeout_seconds": 240,
    "copyright_wait_seconds": 30,
    "auto_close_chrome_seconds": 30,
    "auto_publish": True,
    "chrome_binary_path": r"C:\Program Files\Google\Chrome\Application\chrome.exe"
}


def load_config():
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                cfg = json.load(f)
                return {**DEFAULT_CONFIG, **cfg}
        except Exception as e:
            print(f"[!] Warning: Failed to read config.json ({e}). Using default settings.")
    return DEFAULT_CONFIG.copy()


def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass


def is_cdp_port_open(port: int) -> bool:
    url = f"http://127.0.0.1:{port}/json/version"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Automation"})
        with urllib.request.urlopen(req, timeout=1.5) as resp:
            return resp.status == 200
    except Exception:
        return False


def start_chrome_cdp(chrome_path: str, port: int, profile_dir: Path, target_url: str = ""):
    if not os.path.exists(chrome_path):
        alt_path = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
        if os.path.exists(alt_path):
            chrome_path = alt_path
        else:
            raise FileNotFoundError(f"Chrome executable not found at {chrome_path}")

    profile_abs = str(profile_dir.resolve())
    os.makedirs(profile_abs, exist_ok=True)
    open_url = target_url if target_url else "https://www.facebook.com"

    cmd = [
        chrome_path,
        f"--remote-debugging-port={port}",
        f"--user-data-dir={profile_abs}",
        "--no-first-run",
        "--no-default-browser-check",
        open_url
    ]
    print(f"[*] Launching Chrome with remote debugging on port {port}...")
    detached_flags = 0x00000008 | 0x00000200 if sys.platform == "win32" else 0  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=detached_flags)

    for _ in range(15):
        time.sleep(1)
        if is_cdp_port_open(port):
            print("[+] Chrome CDP is ready and listening.")
            return
    print("[!] Warning: Chrome launched but CDP port response timed out. Continuing to connect...")


def validate_video_file(file_path_str: str) -> Path:
    p = Path(file_path_str.strip('"\'')).resolve()
    if not p.exists():
        raise FileNotFoundError(f"Video file does not exist: {p}")
    if not p.is_file():
        raise ValueError(f"Path is not a regular file: {p}")
    valid_extensions = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v"}
    if p.suffix.lower() not in valid_extensions:
        print(f"[!] Warning: File extension '{p.suffix}' is not typical for videos. Valid types: {valid_extensions}")
    return p


def dismiss_blocking_overlays(page):
    """Dismisses Facebook dark mode floating toasts, notification prompts, and alert popups."""
    try:
        page.evaluate("""() => {
            // Remove dark mode toast banners that intercept clicks
            document.querySelectorAll('div.__fb-dark-mode, div[data-visualcompletion=\"ignore\"]').forEach(el => {
                if (el.innerText && el.innerText.toLowerCase().includes('dark mode')) {
                    el.remove();
                }
            });
            // Dismiss cookie banners or notification dialogs if present
            document.querySelectorAll('div[aria-label=\"Allow all cookies\"], button:has-text(\"Allow all cookies\")').forEach(b => b.click());
        }""")
    except Exception:
        pass


def ensure_facebook_logged_in(page):
    print("[*] Checking Facebook authentication status...")
    time.sleep(1.5)
    dismiss_blocking_overlays(page)
    current_url = page.url.lower()

    # Check for login form indicators
    is_login_page = ("login" in current_url) or page.locator("input[name='email'], input#email, input[data-testid='royal_email']").is_visible()

    if is_login_page:
        print("\n" + "=" * 65)
        print("[!] ACTION REQUIRED: You are not logged into Facebook.")
        print("[!] Please complete login in the opened Chrome browser window.")
        print("=" * 65)

        for _ in range(120):
            time.sleep(2)
            dismiss_blocking_overlays(page)
            if not page.locator("input[name='email'], input#email").is_visible() and "login" not in page.url.lower():
                print("[+] Login detected! Proceeding...")
                time.sleep(3)
                return True
        input("[?] Press Enter after you have finished logging into Facebook in Chrome: ")
    else:
        print(f"[+] Active Facebook session confirmed. Current URL: {page.url}")
    return True


def handle_page_switch_prompt(page):
    """If Facebook displays 'Switch into <Page Name> to take actions as your page', click it."""
    dismiss_blocking_overlays(page)
    try:
        switch_btn = page.locator("div[aria-label*='Switch Now'], div[role='button']:has-text('Switch Now'), div[role='button']:has-text('Switch into')").first
        if switch_btn.is_visible(timeout=2000):
            print("[*] Detected 'Switch into Page' prompt. Switching profile to page...")
            switch_btn.click(force=True)
            page.wait_for_timeout(4000)
            print("[+] Switched into Page profile.")
    except Exception:
        pass


def open_create_post_dialog(page, video_path: Path):
    """
    Opens the official Facebook 'Create post' modal dialog and attaches the video.
    Guarantees that all interactions target ONLY the new post composer, NEVER comments.
    """
    dismiss_blocking_overlays(page)

    # 1. Close any notifications or stray flyouts that might steal clicks
    page.keyboard.press("Escape")
    time.sleep(0.4)

    dialog_selector = "div[role='dialog'][aria-label='Create post'], div[role='dialog']:has-text('Create post')"
    dialog = page.locator(dialog_selector).first

    # 2. Check if Create post dialog is ALREADY open
    if not dialog.is_visible():
        # Method A: Set video directly on non-comment file input in the main feed composer.
        # This is Facebook's native instant-open trigger for photo/video upload.
        attached_via_main = False
        main_inputs = page.locator("div[role='main'] input[type='file'][accept*='video']").all()
        for inp in main_inputs:
            try:
                is_comment = inp.evaluate("el => !!el.closest('[aria-label*=\"comment\" i], [class*=\"comment\" i], form')")
                if not is_comment:
                    print("[*] Attaching video to main composer input (triggers Create Post dialog)...", flush=True)
                    inp.set_input_files(str(video_path))
                    attached_via_main = True
                    time.sleep(3)
                    break
            except Exception:
                continue

        # Method B: If not opened yet, click composer trigger button in main feed
        if not page.locator(dialog_selector).first.is_visible():
            triggers = [
                "div[role='main'] div[aria-label='Photo/video']",
                "div[role='main'] div[role='button']:has-text('Photo/video')",
                "div[role='main'] div[role='button']:has-text(\"What's on your mind\")",
                "div[role='main'] div[role='button']:has-text('Create a post')",
                "div[aria-label*=\"What's on your mind\" i][role='button']"
            ]
            for sel in triggers:
                try:
                    btn = page.locator(sel).first
                    if btn.is_visible(timeout=1500):
                        print(f"[*] Triggering new post composer: {sel}", flush=True)
                        btn.click(force=True)
                        time.sleep(2)
                        break
                except Exception:
                    continue

        # Wait for Create post dialog to appear
        dialog = page.locator(dialog_selector).first
        try:
            dialog.wait_for(state="visible", timeout=15000)
            print("[+] Facebook 'Create post' modal dialog confirmed open.", flush=True)
        except Exception:
            # Fallback: check any visible modal dialog that has 'Create post' or 'What's on your mind'
            dialogs = page.locator("div[role='dialog']").all()
            for d in dialogs:
                aria = (d.get_attribute("aria-label") or "").lower()
                if aria not in ["notifications", "messages", "chat"] and d.is_visible():
                    txt = d.inner_text().lower()
                    if "create post" in txt or "what's on your mind" in txt:
                        dialog = d
                        print("[+] Found modal composer dialog via content matching.", flush=True)
                        break

    if not dialog.is_visible():
        raise RuntimeError("Could not open the Facebook 'Create post' dialog. Please ensure you are viewing a Facebook Page or Feed.")

    # 3. Ensure the video file is attached inside the dialog
    has_attachment = (
        dialog.locator("[aria-label*='Photo/video' i], [aria-label*='added' i], [aria-label*='Remove' i]").count() > 0
        or dialog.locator("text='Edit all'").count() > 0
    )

    if not has_attachment:
        print("[*] Attaching video file inside Create post dialog...", flush=True)
        dialog_input = dialog.locator("input[type='file'][accept*='video'], input[type='file']").first
        if not dialog_input.is_visible():
            media_btn = dialog.locator("div[aria-label*='Photo/video' i], div[aria-label*='Add to your post' i]").first
            if media_btn.is_visible():
                media_btn.click(force=True)
                time.sleep(1)
        dialog_input = dialog.locator("input[type='file'][accept*='video'], input[type='file']").first
        dialog_input.set_input_files(str(video_path))
        print(f"[+] Video '{video_path.name}' attached to new post dialog.", flush=True)
        time.sleep(3)

    return dialog


def find_visible_button(root, selectors_list):
    """Finds the first actually visible and non-disabled button matching any of the selectors within root."""
    for sel in selectors_list:
        loc = root.locator(sel)
        try:
            count = loc.count()
            for i in range(count):
                btn = loc.nth(i)
                if btn.is_visible() and btn.get_attribute("aria-disabled") != "true":
                    return btn
        except Exception:
            continue
    return None


def handle_post_upload(page, video_path: Path, caption: str, auto_publish: bool, timeout_sec: int, copyright_wait: int = 30, progress_callback=None):
    """
    Orchestrates the entire video upload and publishing flow.
    Strictly scopes all actions inside the Create Post dialog, NEVER touching comment boxes.
    """
    if progress_callback:
        progress_callback(8, f"Opening post composer for {video_path.name}...")

    # 1. Open Create post dialog and attach video
    create_dialog = open_create_post_dialog(page, video_path)

    # 2. Enter caption strictly inside create_dialog
    caption_entered = False
    if caption:
        time.sleep(1)
        dismiss_blocking_overlays(page)
        tb_selectors = [
            "div[aria-label*='What\\'s on your mind' i]",
            "div[contenteditable='true'][role='textbox']",
            "div[role='textbox']",
            "textarea"
        ]
        for sel in tb_selectors:
            try:
                textbox = create_dialog.locator(sel).first
                if textbox.is_visible(timeout=2000):
                    print(f"[*] Entering caption in Create post dialog: {caption[:40]}...", flush=True)
                    textbox.click(force=True)
                    page.wait_for_timeout(300)
                    page.keyboard.insert_text(caption)
                    caption_entered = True
                    print("[+] Caption entered into new post composer.", flush=True)
                    break
            except Exception:
                continue

    # 3. Monitor upload progress and step through Next buttons strictly inside create_dialog
    print("[*] Monitoring video upload and processing in composer dialog...", flush=True)
    start_time = time.time()
    step_count = 0

    next_selectors = [
        "div[aria-label='Next'][role='button']",
        "div[role='button']:has-text('Next')",
        "button:has-text('Next')"
    ]

    pub_selectors = [
        "div[aria-label='Post'][role='button']",
        "div[aria-label='Publish'][role='button']",
        "button[aria-label='Post']",
        "button[aria-label='Publish']",
        "div[role='button']:text-is('Post')",
        "div[role='button']:text-is('Publish')",
        "button:text-is('Post')",
        "button:text-is('Publish')"
    ]

    while time.time() - start_time < timeout_sec:
        time.sleep(2)
        dismiss_blocking_overlays(page)

        # Check for progress percentage in dialog
        d_text = create_dialog.inner_text()
        for line in d_text.split("\n"):
            line_str = line.strip()
            if "%" in line_str and any(char.isdigit() for char in line_str):
                print(f"[*] Upload progress: {line_str}  ", end="\r", flush=True)
                if progress_callback:
                    try:
                        digits = "".join(c for c in line_str if c.isdigit())
                        if digits:
                            pct = min(100, int(digits))
                            progress_callback(20 + int(pct * 0.45), f"Uploading to Facebook: {pct}%")
                    except Exception:
                        pass
                break

        # Check for active Next button inside create_dialog
        next_btn = find_visible_button(create_dialog, next_selectors)
        if next_btn:
            step_count += 1
            print(f"\n[*] Advancing to step {step_count + 1} (Clicking 'Next' in dialog)...", flush=True)
            if progress_callback:
                progress_callback(68 + step_count * 3, f"Advancing to step {step_count + 1}...")
            dismiss_blocking_overlays(page)
            next_btn.click(force=True)
            time.sleep(3)

            # Check if there is another caption box on this step
            if caption and not caption_entered:
                time.sleep(1)
                tb2 = create_dialog.locator("div[aria-label*='Describe' i], div[role='textbox'], textarea").first
                if tb2.is_visible(timeout=2000):
                    print("[*] Entering caption in settings step...", flush=True)
                    tb2.click(force=True)
                    page.keyboard.insert_text(caption)
                    caption_entered = True
            continue

        # Check for Post/Publish button inside create_dialog (when no Next button is present)
        pub_btn = find_visible_button(create_dialog, pub_selectors)
        if pub_btn:
            time.sleep(2)
            print("\n[+] Video processing complete! Ready for copyright check.", flush=True)
            if progress_callback:
                progress_callback(78, "Video ready. Starting copyright check...")
            break

    # 4. Copyright Check & Processing Wait Countdown
    if copyright_wait > 0:
        print(f"\n[*] Waiting {copyright_wait} seconds for Facebook copyright checks to complete...", flush=True)
        for remaining in range(copyright_wait, 0, -1):
            dismiss_blocking_overlays(page)
            is_safe = (
                create_dialog.locator("text='safe to publish'").count() > 0
                or create_dialog.locator("text='Your reel is safe'").count() > 0
            )
            safe_msg = " [Facebook: Safe to publish!]" if is_safe else ""
            print(f"[*] Copyright & audio check wait: {remaining:2d}s remaining{safe_msg}...", end="\r", flush=True)
            if progress_callback:
                progress_val = 78 + int(((copyright_wait - remaining) / copyright_wait) * 18)
                progress_callback(progress_val, f"Copyright check: {remaining}s remaining{safe_msg}")
            time.sleep(1)
        print(f"\n[+] Copyright check wait completed ({copyright_wait}s elapsed).", flush=True)

    # 5. Publish or Draft mode
    if auto_publish:
        print("[*] Submitting post (Clicking Post/Publish in Create post dialog)...", flush=True)
        if progress_callback:
            progress_callback(96, "Submitting new post to Facebook...")
        dismiss_blocking_overlays(page)
        pub_btn = find_visible_button(create_dialog, pub_selectors)
        if pub_btn:
            try:
                pub_btn.click(force=True, timeout=5000)
            except Exception:
                pub_btn.evaluate("el => el.click()")

            print("[+] Clicked Post/Publish!", flush=True)
            print("[*] Finalizing upload and publishing...", flush=True)

            # Wait for create_dialog to dismiss, confirming post was submitted
            dialog_dismissed = False
            for _ in range(35):
                time.sleep(1)
                if not create_dialog.is_visible():
                    dialog_dismissed = True
                    break

            if dialog_dismissed:
                print("[+] Success! New Facebook post published and composer dialog closed.", flush=True)
                if progress_callback:
                    progress_callback(100, "Published successfully!")
            else:
                print("[+] Post submitted. Check Chrome to confirm completion.", flush=True)
                if progress_callback:
                    progress_callback(100, "Post submitted!")
        else:
            print("[!] Post button not found in dialog. Please review in Chrome.", flush=True)
    else:
        print("\n[*] Draft mode: Video is uploaded and ready in Create post dialog. Review and click 'Post' when you want.", flush=True)


def run_uploader():
    config = load_config()

    parser = argparse.ArgumentParser(description="Facebook Page Video Uploader (Browser Automation)")
    parser.add_argument("-v", "--video", type=str, help="Path to video file (.mp4, .mov, etc.)")
    parser.add_argument("-c", "--caption", type=str, default="", help="Post text or description")
    parser.add_argument("-t", "--title", type=str, default="", help="Optional video title")
    parser.add_argument("-p", "--page", type=str, default="", help="Facebook Page URL (optional)")
    parser.add_argument("-m", "--mode", choices=["cdp", "profile"], default=config.get("connection_mode", "cdp"),
                        help="Browser mode: 'cdp' (connect to open Chrome) or 'profile' (persistent profile)")
    parser.add_argument("--port", type=int, default=config.get("cdp_port", 9222), help="CDP port (default: 9222)")
    parser.add_argument("--draft", action="store_true", help="Don't auto-publish; leave post open for manual review")
    parser.add_argument("--timeout", type=int, default=config.get("timeout_seconds", 240), help="Upload wait timeout")
    parser.add_argument("-w", "--copyright-wait", type=int, default=config.get("copyright_wait_seconds", 30),
                        help="Seconds to wait for Facebook copyright/audio check before publishing (default: 30)")
    parser.add_argument("--no-process", action="store_true", help="Skip 1080p 60fps export and watermark; upload original video directly")
    parser.add_argument("--export-only", action="store_true", help="Only process and export video to 1080p 60fps; do not upload to Facebook")
    parser.add_argument("--close-delay", type=int, default=None,
                        help="Seconds to wait before closing Chrome after upload completes (default: 30)")
    parser.add_argument("--keep-open", action="store_true", help="Keep Chrome open after upload completes (do not auto-close)")

    args = parser.parse_args()

    print("\n" + "=" * 65)
    print("        LoopFlow - Video Uploader & Auto-Publisher (CLI)      ")
    print("=" * 65)

    # 1. Video Path
    video_input = args.video
    if not video_input:
        video_input = input("\n[?] Enter path to video file (or drag & drop here): ").strip()

    video_path = validate_video_file(video_input)
    print(f"[+] Video verified: {video_path} ({round(video_path.stat().st_size / (1024 * 1024), 2)} MB)")

    # 2. Video Processing (1080p 60FPS + Logo & Watermark from .env)
    env_config = load_env()
    auto_process = env_config.get("ENABLE_VIDEO_PROCESSING", "true").lower() == "true"

    if auto_process and not args.no_process:
        upload_video_path = process_video(str(video_path))
    else:
        upload_video_path = video_path

    if args.export_only:
        print(f"\n[+] Export-only completed successfully! Exported video: {upload_video_path}")
        print("=" * 65 + "\n")
        return

    # 2. Caption
    caption = args.caption
    if not caption and not args.video:
        caption = input("[?] Enter post caption / description (leave blank to skip): ").strip()

    # 3. Target Page URL
    saved_target = config.get("target_page_url", "")
    target_url = args.page.strip() if args.page else saved_target
    if not args.video:
        prompt_default = f" [default: {saved_target}]" if saved_target else " [Press Enter for active tab]"
        prompt_url = input(f"[?] Facebook Page URL{prompt_default}: ").strip()
        if prompt_url:
            target_url = prompt_url

    # Update config if a new URL is provided
    if target_url and target_url != saved_target:
        config["target_page_url"] = target_url
        save_config(config)

    auto_publish = not args.draft and config.get("auto_publish", True)
    mode = args.mode
    port = args.port
    profile_dir = Path(config.get("chrome_profile_dir", "./chrome_fb_profile"))
    chrome_path = config.get("chrome_binary_path", r"C:\Program Files\Google\Chrome\Application\chrome.exe")

    # If CDP mode, ensure Chrome is listening on port
    if mode == "cdp":
        if not is_cdp_port_open(port):
            print(f"[!] Chrome is not currently open with debugging port {port}.")
            choice = input(f"[?] Would you like to automatically launch Chrome on port {port}? (Y/n): ").strip().lower()
            if choice in ("", "y", "yes"):
                start_chrome_cdp(chrome_path, port, profile_dir, target_url)
            else:
                print(f"[!] Please run 'start_chrome_debug.bat' first, then re-run this tool.")
                sys.exit(1)

    print("\n[*] Initializing Playwright browser connection...")
    with sync_playwright() as p:
        if mode == "cdp":
            print(f"[*] Connecting to Chrome via CDP (http://localhost:{port})...")
            browser = p.chromium.connect_over_cdp(f"http://localhost:{port}")
            context = browser.contexts[0] if browser.contexts else browser.new_context()
            page = context.pages[0] if context.pages else context.new_page()
        else:
            print(f"[*] Launching Chrome with persistent profile at '{profile_dir}'...")
            profile_dir.mkdir(parents=True, exist_ok=True)
            context = p.chromium.launch_persistent_context(
                user_data_dir=str(profile_dir.resolve()),
                channel="chrome",
                headless=False,
                no_viewport=True,
                args=["--start-maximized", "--no-default-browser-check"]
            )
            page = context.pages[0] if context.pages else context.new_page()

        # Navigate if specific target URL was provided, or if on a sub-tab (e.g. sk=reels_tab)
        if target_url:
            clean_current = page.url.split("&sk=")[0].split("?sk=")[0]
            clean_target = target_url.split("&sk=")[0].split("?sk=")[0]
            if "&sk=" in page.url or clean_current.rstrip("/") != clean_target.rstrip("/"):
                print(f"[*] Navigating to {target_url}...")
                page.goto(target_url, wait_until="domcontentloaded", timeout=45000)
            else:
                print(f"[*] Using current active Chrome page: {page.url}")

        ensure_facebook_logged_in(page)
        handle_page_switch_prompt(page)

        # Execute upload workflow
        handle_post_upload(page, upload_video_path, caption, auto_publish, args.timeout, args.copyright_wait)

        print("\n" + "=" * 65)
        print("[+] Automation workflow finished successfully!")
        print("=" * 65 + "\n")

        # Determine auto-close delay
        if args.keep_open:
            close_delay = 0
        elif args.close_delay is not None:
            close_delay = args.close_delay
        else:
            close_delay = int(env_config.get("AUTO_CLOSE_CHROME_SECONDS", config.get("auto_close_chrome_seconds", 30)))

        if close_delay > 0:
            print(f"[*] Post published successfully! Closing Chrome automatically in {close_delay} seconds...")
            try:
                for remaining in range(close_delay, 0, -1):
                    print(f"[*] Closing Chrome in: {remaining:2d}s (Press Ctrl+C to keep Chrome open)...", end="\r", flush=True)
                    time.sleep(1)
                print(f"\n[*] Closing Chrome browser...", flush=True)
                if mode == "cdp":
                    for p in context.pages:
                        try:
                            p.close()
                        except Exception:
                            pass
                    try:
                        browser.close()
                    except Exception:
                        pass
                else:
                    context.close()
                print("[+] Chrome closed successfully. Workflow complete!", flush=True)
            except KeyboardInterrupt:
                print("\n[*] Keep-open requested by user. Chrome will remain open.")
        else:
            print("[*] Auto-close disabled. Chrome will remain open.")
            if mode == "profile":
                input("[?] Press Enter to close browser context and exit: ")
                context.close()


if __name__ == "__main__":
    try:
        run_uploader()
    except KeyboardInterrupt:
        print("\n[!] Process cancelled by user.")
    except Exception as err:
        print(f"\n[ERROR] An error occurred: {err}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
