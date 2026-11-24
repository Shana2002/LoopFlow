import os
import sys
import re
import time
import json
import urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright, Page, TimeoutError as PlaywrightTimeoutError

from fb_uploader import is_cdp_port_open, start_chrome_cdp, load_config, save_config

BASE_DIR = Path(__file__).parent.resolve()
UPLOADS_DIR = BASE_DIR / "uploads"
EXPORTS_DIR = BASE_DIR / "exports"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)


class GoogleFlowGenerator:
    """
    Automates video generation on Google Flow (flow.google.com)
    via Playwright connecting to an authenticated Google Chrome session.
    """

    def __init__(self, port: int = 9222):
        self.port = port
        self.url = "https://flow.google.com"

    def ensure_chrome_connected(self):
        cfg = load_config()
        if not is_cdp_port_open(self.port):
            chrome_path = cfg.get("chrome_binary_path", r"C:\Program Files\Google\Chrome\Application\chrome.exe")
            profile_dir = Path(cfg.get("chrome_profile_dir", "./chrome_fb_profile"))
            print(f"[*] Chrome port {self.port} not open. Launching Chrome...")
            start_chrome_cdp(chrome_path, self.port, profile_dir, self.url)

    def is_logged_in(self, page: Page) -> bool:
        """Checks if current page is inside Google Flow workspace and not at sign-in."""
        current_url = page.url.lower()
        if "accounts.google.com" in current_url:
            return False
        # If still on landing/about page with 'Create with Google Flow' button
        create_btn = page.locator("button:has-text('Create with Google Flow'), a:has-text('Create with Google Flow')")
        if create_btn.count() > 0 and create_btn.first.is_visible():
            return False
        return True

    def wait_for_login(self, page: Page, timeout_sec: int = 120, progress_callback=None):
        """Waits for user to complete Google authentication if prompted."""
        print("[*] Checking Google Flow authentication...", flush=True)
        if progress_callback:
            progress_callback(5, "Checking Google Flow login state...")

        page.goto(self.url, wait_until="domcontentloaded", timeout=45000)
        time.sleep(3)

        # If on landing page, click Create / Try
        create_btn = page.locator("button:has-text('Create with Google Flow'), a:has-text('Create with Google Flow')").first
        if create_btn.count() > 0 and create_btn.is_visible():
            print("[*] Clicking 'Create with Google Flow' to enter workspace...")
            create_btn.click()
            time.sleep(4)

        start_time = time.time()
        while time.time() - start_time < timeout_sec:
            if self.is_logged_in(page):
                print("[+] Google Flow session authenticated!", flush=True)
                if progress_callback:
                    progress_callback(15, "Google Flow logged in successfully!")
                return True

            remaining = int(timeout_sec - (time.time() - start_time))
            msg = f"Please log in to your Google Account in Chrome ({remaining}s remaining)..."
            print(f"[*] {msg}", end="\r", flush=True)
            if progress_callback:
                progress_callback(10, msg)
            time.sleep(2)

        raise TimeoutError("Timed out waiting for Google login. Please sign in to Google in Chrome and retry.")

    def ensure_project(self, page: Page, progress_callback=None) -> str:
        """
        Navigates to the saved project ID, or creates a new project and saves its ID in config.json.
        """
        cfg = load_config()
        saved_id = cfg.get("flow_project_id", "").strip()

        # 1. If we have a saved project ID, navigate directly to it
        if saved_id:
            target_url = f"https://flow.google.com/project/{saved_id}"
            if not page.url.startswith(target_url):
                print(f"[*] Navigating to saved Google Flow project: {saved_id}...", flush=True)
                if progress_callback:
                    progress_callback(12, f"Opening saved project ({saved_id[:8]}...)...")
                try:
                    page.goto(target_url, wait_until="domcontentloaded", timeout=45000)
                    time.sleep(3)
                except Exception as e:
                    print(f"[!] Navigation note: {e}")

            # Verify project loaded
            if page.locator("button[aria-label='Settings trigger'], [aria-label='What do you want to create?']").count() > 0:
                print(f"[+] Loaded saved Google Flow project ID: {saved_id}", flush=True)
                return saved_id
            else:
                print(f"[!] Saved project {saved_id} not reachable. Looking for active or new project...", flush=True)

        # 2. Check if current open page is already on a valid project
        m = re.search(r"/project/([a-f0-9-]+)", page.url)
        if m:
            active_id = m.group(1)
            cfg["flow_project_id"] = active_id
            cfg["flow_project_url"] = page.url
            save_config(cfg)
            print(f"[+] Detected active project ID: {active_id}. Saved to config.json", flush=True)
            return active_id

        # 3. Create a brand new project if not saved
        print("[*] Creating a new Google Flow project...", flush=True)
        if progress_callback:
            progress_callback(14, "Creating a new Google Flow project...")

        page.goto("https://flow.google.com/", wait_until="domcontentloaded", timeout=45000)
        time.sleep(3)

        new_btn = page.locator("button:has-text('New project'), a:has-text('New project'), [aria-label*='New project' i]").first
        if new_btn.is_visible():
            new_btn.click()
            time.sleep(4)

        for _ in range(15):
            m = re.search(r"/project/([a-f0-9-]+)", page.url)
            if m:
                new_id = m.group(1)
                cfg["flow_project_id"] = new_id
                cfg["flow_project_url"] = page.url
                save_config(cfg)
                print(f"[+] Created and saved new Google Flow project ID: {new_id}", flush=True)
                return new_id
            time.sleep(1)

        return ""

    def configure_flow_settings(self, page: Page, progress_callback=None):
        """
        Configures Google Flow with:
        - Mode: Video
        - Sub-type: Ingredients
        - Aspect Ratio: 9:16
        - Model: Omni 1.2 Flash
        - Resolution: 720p
        - Length: 10 seconds (slider value = 7)
        - Outputs: 1 output (x1)
        """
        print("[*] Configuring Google Flow settings...", flush=True)
        if progress_callback:
            progress_callback(20, "Configuring Google Flow (Omni 1.2, 9:16, 720p, 10s, x1)...")

        settings_btn = page.locator("button[aria-label='Settings trigger']").first
        if not settings_btn.is_visible():
            time.sleep(1)

        settings_btn.click()
        time.sleep(1)

        # 1. Mode: Video
        video_btn = page.locator("button:has-text('videocam Video'), button:has-text('Video')").first
        if video_btn.is_visible():
            video_btn.click()
            time.sleep(0.5)

        # 2. Sub-type: Ingredients
        ingredients_btn = page.locator("flow-toggles[aria-label='Video type'] button:has-text('Ingredients'), button:has-text('chrome_extension Ingredients'), button:has-text('Ingredients')").first
        if ingredients_btn.is_visible():
            ingredients_btn.click()
            time.sleep(0.4)

        # 3. Aspect Ratio: 9:16
        aspect_btn = page.locator("button:has-text('crop_9_16 9:16'), button:has-text('9:16')").first
        if aspect_btn.is_visible():
            aspect_btn.click()
            time.sleep(0.4)

        # 4. Model: Omni 1.2 Flash
        model_btn = page.locator("button[aria-label='Select model family']").first
        if model_btn.is_visible():
            current_model = model_btn.inner_text().strip()
            if "omni 1.2" not in current_model.lower():
                model_btn.click()
                time.sleep(0.8)
                omni_opt = page.locator("button:has-text('Omni 1.2 Flash'), [role='option']:has-text('Omni 1.2 Flash'), [role='menuitem']:has-text('Omni 1.2 Flash')").first
                if omni_opt.is_visible():
                    omni_opt.click()
                    time.sleep(0.5)

        # 5. Resolution: 720p
        res_btn = page.locator("flow-toggles[aria-label='Video resolution'] button:has-text('720p'), button:has-text('720p')").first
        if res_btn.is_visible():
            res_btn.click()
            time.sleep(0.4)

        # 6. Length: 10 seconds (slider value 7)
        length_input = page.locator("input[aria-label='Length'], [role='slider'][aria-label='Length']").first
        if length_input.is_visible():
            try:
                length_input.evaluate("el => { el.value = 7; el.dispatchEvent(new Event('input', {bubbles: true})); el.dispatchEvent(new Event('change', {bubbles: true})); }")
                time.sleep(0.3)
            except Exception:
                pass

        # 7. Outputs: 1 output (x1)
        x1_btn = page.locator("button:has-text('x1')").first
        if x1_btn.is_visible():
            x1_btn.click()
            time.sleep(0.4)

        # Close settings popup
        page.keyboard.press("Escape")
        time.sleep(0.5)
        print("[+] Google Flow settings applied: Video · Omni 1.2 Flash · 9:16 · Ingredients · 720p · 10s · x1", flush=True)

    def generate(self, prompt: str, aspect_ratio: str = "9:16", timeout_sec: int = 360, progress_callback=None) -> Path:
        """
        Executes prompt submission on Google Flow and downloads the generated video.
        """
        self.ensure_chrome_connected()

        with sync_playwright() as p:
            print(f"[*] Connecting to Chrome CDP at http://localhost:{self.port}...", flush=True)
            browser = p.chromium.connect_over_cdp(f"http://localhost:{self.port}")
            context = browser.contexts[0] if browser.contexts else browser.new_context()

            # Find active Google Flow tab
            flow_page = None
            for pg in context.pages:
                if "flow.google.com" in pg.url:
                    flow_page = pg
                    break

            if not flow_page:
                flow_page = context.new_page()

            # Ensure authenticated
            self.wait_for_login(flow_page, timeout_sec=120, progress_callback=progress_callback)
            flow_page.bring_to_front()
            time.sleep(1)

            # Ensure project is loaded or created and saved
            project_id = self.ensure_project(flow_page, progress_callback=progress_callback)
            time.sleep(2)

            print(f"\n[*] Active Google Flow URL: {flow_page.url} (Project: {project_id})", flush=True)

            # 1. Configure settings as requested: Video, Omni 1.2 Flash, 9:16, Ingredients, 720p, 10s, x1
            self.configure_flow_settings(flow_page, progress_callback=progress_callback)

            # Count existing cards before generation
            existing_cards_count = flow_page.locator("button[flowhotbarbutton][aria-label='More options']").count()

            # 2. Enter Prompt into [aria-label='What do you want to create?']
            if progress_callback:
                progress_callback(32, f"Entering prompt: {prompt[:45]}...")

            prompt_div = flow_page.locator("[aria-label='What do you want to create?'], div[contenteditable='true']").first
            if not prompt_div.is_visible():
                time.sleep(1)

            prompt_div.click()
            time.sleep(0.4)
            prompt_div.fill(prompt)
            time.sleep(0.8)

            # 3. Click 'Start generation'
            print("[*] Submitting prompt (Clicking 'Start generation')...", flush=True)
            if progress_callback:
                progress_callback(38, "Submitting prompt to Google Omni 1.2 Flash...")

            start_btn = flow_page.locator("button[aria-label='Start generation'], button[type='submit']").first
            if start_btn.is_visible():
                start_btn.click()
            else:
                prompt_div.press("Enter")

            time.sleep(4)

            # 4. Monitor Generation Progress
            print("[*] Waiting for Omni 1.2 Flash video generation to complete...", flush=True)
            start_gen_time = time.time()
            output_video_path = None
            had_progress_text = False

            while time.time() - start_gen_time < timeout_sec:
                elapsed = int(time.time() - start_gen_time)

                # Check if progress percentage is visible
                progress_text = ""
                try:
                    pct_el = flow_page.locator("text=/%/").first
                    if pct_el.count() > 0 and pct_el.is_visible():
                        progress_text = pct_el.inner_text().strip()
                        had_progress_text = True
                except Exception:
                    pass

                pct_display = f" [{progress_text}]" if progress_text else ""
                print(f"[*] Generating video... ({elapsed}s elapsed){pct_display}  ", end="\r", flush=True)

                if progress_callback:
                    sim_pct = min(92, 38 + int(elapsed * 0.6))
                    progress_callback(sim_pct, f"Google Omni 1.2 generating video... {elapsed}s{pct_display}")

                # Check if still actively generating (active percentage text or active spinner)
                # Note: DO NOT use [class*='progress'] which matches video scrubber timeline on completed cards
                has_active_pct = flow_page.locator("text=/%/").count() > 0 and bool(progress_text)
                has_active_spinner = flow_page.locator("mat-spinner, flow-spinner, [aria-label*='generating' i]").count() > 0
                is_actively_generating = has_active_pct or has_active_spinner

                # Check if new completed card appeared or completed rendering
                current_cards = flow_page.locator("button[flowhotbarbutton][aria-label='More options']").all()
                has_new_card = len(current_cards) > existing_cards_count

                has_completed = (
                    not is_actively_generating
                    and len(current_cards) > 0
                    and (
                        (has_new_card and elapsed > 15)
                        or (had_progress_text and elapsed > 25)
                        or (elapsed > 60 and (has_new_card or had_progress_text))
                    )
                )

                if has_completed:
                    time.sleep(2)
                    print("\n[+] Video generated! Preparing download from Google Flow...", flush=True)
                    if progress_callback:
                        progress_callback(94, "Video rendered! Downloading MP4...")

                    # Close any open popups or menus
                    flow_page.keyboard.press("Escape")
                    time.sleep(0.3)

                    # Click More options on the latest generated card (first one)
                    latest_more_btn = current_cards[0]
                    latest_more_btn.click(force=True)
                    time.sleep(0.8)

                    download_item = flow_page.locator("[role='menuitem']:has-text('Download'), .mat-mdc-menu-item:has-text('Download')").first
                    if download_item.is_visible():
                        # Open submenu (hover and click)
                        download_item.hover()
                        time.sleep(0.3)
                        download_item.click()
                        time.sleep(0.8)

                        # Locate 720p Original size option in submenu
                        target_opt = flow_page.locator("[role='menuitem']:has-text('720p'), [role='menuitem']:has-text('Original size')").first
                        try:
                            target_opt.wait_for(state="visible", timeout=6000)
                        except Exception:
                            # Retry clicking download item if submenu didn't open immediately
                            download_item.click()
                            time.sleep(0.6)

                        if not target_opt.is_visible():
                            target_opt = flow_page.locator("[role='menuitem']:has-text('720p'), [role='menuitem']:has-text('Original size'), [role='menuitem']:has-text('1080p')").first

                        timestamp = time.strftime("%Y%m%d_%H%M%S")
                        save_path = UPLOADS_DIR / f"google_flow_omni_{timestamp}.mp4"

                        try:
                            with flow_page.expect_download(timeout=40000) as download_info:
                                target_opt.click()
                            download = download_info.value
                            download.save_as(str(save_path))

                            if save_path.exists() and save_path.stat().st_size > 1000:
                                print(f"[+] Google Flow video downloaded: {save_path.resolve()} ({save_path.stat().st_size} bytes)", flush=True)
                                output_video_path = save_path
                                break
                            else:
                                print(f"[!] Downloaded file empty or missing: {save_path}")
                        except Exception as dl_err:
                            print(f"[!] Download intercept error: {dl_err}")

                time.sleep(4)

            if not output_video_path:
                flow_page.screenshot(path="assets/flow_generation_state.png")
                raise TimeoutError(f"Video generation timed out after {timeout_sec}s. Screenshot saved to assets/flow_generation_state.png")

            if progress_callback:
                progress_callback(100, f"Generated: {output_video_path.name}")

            return output_video_path


class MuseGenerator:
    """
    Automates video generation on Meta's Muse AI (https://muse.ai)
    via Playwright connecting to Chrome CDP on port 9222.
    """

    def __init__(self, port: int = 9222):
        self.port = port
        self.url = "https://muse.ai"

    def ensure_chrome_connected(self):
        cfg = load_config()
        if not is_cdp_port_open(self.port):
            chrome_path = cfg.get("chrome_binary_path", r"C:\Program Files\Google\Chrome\Application\chrome.exe")
            profile_dir = Path(cfg.get("chrome_profile_dir", "./chrome_fb_profile"))
            print(f"[*] Chrome port {self.port} not open. Launching Chrome...")
            start_chrome_cdp(chrome_path, self.port, profile_dir, self.url)

    def is_logged_in(self, page: Page) -> bool:
        """Checks if current page is inside authenticated Muse portal."""
        # If showing "Log in or create an account" input or button
        login_input = page.locator("input[placeholder*='Mobile number' i], input[placeholder*='email' i]")
        if login_input.count() > 0 and login_input.first.is_visible():
            return False
        login_btn = page.locator("button:has-text('Log in'), a:has-text('Log in')")
        if login_btn.count() > 0 and login_btn.first.is_visible():
            return False
        return True

    def wait_for_login(self, page: Page, timeout_sec: int = 120, progress_callback=None):
        print("[*] Checking Muse.ai authentication...", flush=True)
        if progress_callback:
            progress_callback(5, "Checking Muse.ai authentication...")

        if not page.url.startswith("https://muse.ai"):
            page.goto(self.url, wait_until="domcontentloaded", timeout=45000)
            time.sleep(3)

        start_time = time.time()
        while time.time() - start_time < timeout_sec:
            if self.is_logged_in(page):
                print("[+] Muse.ai session authenticated!", flush=True)
                if progress_callback:
                    progress_callback(15, "Muse.ai logged in successfully!")
                return True

            remaining = int(timeout_sec - (time.time() - start_time))
            msg = f"Please log in to Muse.ai in Chrome ({remaining}s remaining)..."
            print(f"[*] {msg}", end="\r", flush=True)
            if progress_callback:
                progress_callback(10, msg)
            time.sleep(2)

        raise TimeoutError("Timed out waiting for Muse.ai login. Please log in in Chrome and retry.")

    def generate(self, prompt: str, aspect_ratio: str = "9:16", timeout_sec: int = 360, progress_callback=None) -> Path:
        self.ensure_chrome_connected()

        with sync_playwright() as p:
            print(f"[*] Connecting to Chrome CDP at http://localhost:{self.port}...", flush=True)
            browser = p.chromium.connect_over_cdp(f"http://localhost:{self.port}")
            context = browser.contexts[0] if browser.contexts else browser.new_context()

            # Find or open Muse tab
            muse_page = None
            for pg in context.pages:
                if "muse.ai" in pg.url:
                    muse_page = pg
                    break

            if not muse_page:
                muse_page = context.new_page()

            # Ensure authenticated
            self.wait_for_login(muse_page, timeout_sec=120, progress_callback=progress_callback)

            print(f"\n[*] Active Muse.ai URL: {muse_page.url}", flush=True)
            time.sleep(3)

            # 1. Locate prompt input box
            if progress_callback:
                progress_callback(20, "Locating Muse AI prompt input...")

            prompt_selectors = [
                "textarea[placeholder*='prompt' i]",
                "textarea[placeholder*='Ask' i]",
                "textarea[placeholder*='message' i]",
                "textarea[placeholder*='describe' i]",
                "div[contenteditable='true']",
                "textarea",
                "input[placeholder*='Ask' i]"
            ]

            prompt_input = None
            for sel in prompt_selectors:
                loc = muse_page.locator(sel)
                if loc.count() > 0 and loc.first.is_visible():
                    prompt_input = loc.first
                    break

            if not prompt_input:
                create_btn = muse_page.locator("button:has-text('Create'), button:has-text('New'), a:has-text('Create'), [aria-label*='Create' i]").first
                if create_btn.count() > 0 and create_btn.is_visible():
                    print("[*] Clicking 'Create'...")
                    create_btn.click()
                    time.sleep(3)
                    for sel in prompt_selectors:
                        loc = muse_page.locator(sel).first
                        if loc.count() > 0 and loc.is_visible():
                            prompt_input = loc
                            break

            if not prompt_input:
                muse_page.screenshot(path="assets/muse_workspace_debug.png")
                raise RuntimeError("Could not find prompt input in Muse.ai. Screenshot saved to assets/muse_workspace_debug.png")

            # 2. Enter Prompt
            video_prompt = f"Generate a video: {prompt}" if "video" not in prompt.lower() else prompt
            print(f"[*] Entering prompt: {video_prompt[:60]}...", flush=True)
            if progress_callback:
                progress_callback(35, f"Entering prompt: {video_prompt[:45]}...")

            prompt_input.click()
            time.sleep(0.5)
            prompt_input.fill(video_prompt)
            time.sleep(1)

            # 3. Submit
            print("[*] Submitting prompt to Muse AI...", flush=True)
            if progress_callback:
                progress_callback(45, "Submitting prompt to Muse AI...")

            send_btn = muse_page.locator("button[aria-label*='Send' i], button:has-text('Generate'), button:has-text('Send'), button[type='submit']").first
            if send_btn.count() > 0 and send_btn.is_visible():
                send_btn.click()
            else:
                prompt_input.press("Enter")

            time.sleep(4)

            # 4. Monitor Generation Progress
            print("[*] Waiting for Muse AI video generation to complete...", flush=True)
            start_gen_time = time.time()
            output_video_path = None

            while time.time() - start_gen_time < timeout_sec:
                elapsed = int(time.time() - start_gen_time)
                print(f"[*] Generating video... ({elapsed}s elapsed)  ", end="\r", flush=True)
                if progress_callback:
                    sim_pct = min(92, 45 + int(elapsed * 0.7))
                    progress_callback(sim_pct, f"Muse AI generating video... {elapsed}s elapsed")

                download_btn = muse_page.locator("button[aria-label*='Download' i], a[download], button:has-text('Download')").first
                video_el = muse_page.locator("video").first

                if download_btn.count() > 0 and download_btn.is_visible():
                    print("\n[+] Muse video ready! Downloading MP4...", flush=True)
                    if progress_callback:
                        progress_callback(95, "Video rendered! Downloading MP4...")

                    timestamp = time.strftime("%Y%m%d_%H%M%S")
                    save_path = UPLOADS_DIR / f"muse_{timestamp}.mp4"

                    try:
                        with muse_page.expect_download(timeout=30000) as download_info:
                            download_btn.click()
                        download = download_info.value
                        download.save_as(str(save_path))
                        print(f"[+] Muse video downloaded to: {save_path.resolve()}", flush=True)
                        output_video_path = save_path
                        break
                    except Exception as dl_err:
                        print(f"[!] Download intercept note: {dl_err}")

                time.sleep(3)

            if not output_video_path:
                muse_page.screenshot(path="assets/muse_generation_state.png")
                raise TimeoutError(f"Muse video generation timed out after {timeout_sec}s. Screenshot saved to assets/muse_generation_state.png")

            if progress_callback:
                progress_callback(100, f"Generated: {output_video_path.name}")

            return output_video_path


def generate_video_with_ai(prompt: str, provider: str = "google_flow", aspect_ratio: str = "9:16", progress_callback=None) -> Path:
    """
    Unified entry point for AI Video generation.
    Supports 'google_flow' and 'muse'.
    """
    if provider == "google_flow":
        generator = GoogleFlowGenerator()
        return generator.generate(prompt, aspect_ratio=aspect_ratio, progress_callback=progress_callback)
    elif provider == "muse":
        generator = MuseGenerator()
        return generator.generate(prompt, aspect_ratio=aspect_ratio, progress_callback=progress_callback)
    else:
        raise ValueError(f"Unknown AI generator provider: {provider}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        test_prompt = " ".join(sys.argv[1:])
    else:
        test_prompt = "A humorous cinematic video of an office worker drinking coffee, photorealistic, 9:16 vertical"

    print("=================================================================")
    print("           Google Flow AI Video Generator Test                   ")
    print("=================================================================")
    print(f"Prompt: {test_prompt}\n")

    try:
        vid = generate_video_with_ai(test_prompt, provider="google_flow")
        print(f"\n[+] Success! Generated video saved to: {vid}")
    except Exception as e:
        print(f"\n[ERROR] Generation failed: {e}")
