import os
import sys
import time
import json
import urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright, Page, TimeoutError as PlaywrightTimeoutError

from fb_uploader import is_cdp_port_open, start_chrome_cdp, load_config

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

    def generate(self, prompt: str, aspect_ratio: str = "9:16", timeout_sec: int = 360, progress_callback=None) -> Path:
        """
        Executes prompt submission and downloads the generated video.
        """
        self.ensure_chrome_connected()

        with sync_playwright() as p:
            print(f"[*] Connecting to Chrome CDP at http://localhost:{self.port}...", flush=True)
            browser = p.chromium.connect_over_cdp(f"http://localhost:{self.port}")
            context = browser.contexts[0] if browser.contexts else browser.new_context()

            # Find or open Google Flow tab
            flow_page = None
            for pg in context.pages:
                if "flow.google.com" in pg.url or "accounts.google.com" in pg.url:
                    flow_page = pg
                    break

            if not flow_page:
                flow_page = context.new_page()

            # Ensure authenticated
            self.wait_for_login(flow_page, timeout_sec=120, progress_callback=progress_callback)

            print(f"\n[*] Active Google Flow URL: {flow_page.url}", flush=True)
            time.sleep(3)

            # 1. Look for prompt input box
            if progress_callback:
                progress_callback(20, "Locating Google Flow prompt input...")

            prompt_selectors = [
                "textarea[placeholder*='prompt' i]",
                "textarea[placeholder*='describe' i]",
                "textarea[placeholder*='idea' i]",
                "div[contenteditable='true']",
                "[aria-label*='prompt' i]",
                "textarea",
                "input[placeholder*='prompt' i]"
            ]

            prompt_input = None
            for sel in prompt_selectors:
                loc = flow_page.locator(sel)
                if loc.count() > 0:
                    for i in range(loc.count()):
                        el = loc.nth(i)
                        if el.is_visible():
                            prompt_input = el
                            break
                if prompt_input:
                    break

            if not prompt_input:
                # May need to click "New Project" or "Create Video" first
                new_project_btn = flow_page.locator("button:has-text('New project'), button:has-text('Create'), a:has-text('New project'), [aria-label*='New project' i]").first
                if new_project_btn.count() > 0 and new_project_btn.is_visible():
                    print("[*] Clicking 'New Project'...")
                    new_project_btn.click()
                    time.sleep(3)
                    # Retry finding prompt input
                    for sel in prompt_selectors:
                        loc = flow_page.locator(sel).first
                        if loc.count() > 0 and loc.is_visible():
                            prompt_input = loc
                            break

            if not prompt_input:
                flow_page.screenshot(path="assets/flow_workspace_debug.png")
                raise RuntimeError("Could not locate the prompt input box in Google Flow workspace. Screenshot saved to assets/flow_workspace_debug.png")

            # 2. Enter Prompt
            print(f"[*] Entering prompt: {prompt[:60]}...", flush=True)
            if progress_callback:
                progress_callback(30, f"Entering prompt: {prompt[:45]}...")

            prompt_input.click()
            time.sleep(0.5)
            prompt_input.fill(prompt)
            time.sleep(1)

            # 3. Configure Aspect Ratio (e.g. 9:16 for vertical reels)
            try:
                aspect_btn = flow_page.locator(f"button:has-text('{aspect_ratio}'), [aria-label*='{aspect_ratio}'], button:has-text('Portrait'), button:has-text('Vertical')").first
                if aspect_btn.count() > 0 and aspect_btn.is_visible():
                    print(f"[*] Setting aspect ratio: {aspect_ratio}...", flush=True)
                    aspect_btn.click()
                    time.sleep(1)
            except Exception:
                pass

            # 4. Click Generate
            print("[*] Submitting prompt (Clicking 'Generate')...", flush=True)
            if progress_callback:
                progress_callback(40, "Submitting prompt to Google Veo/Flow...")

            generate_selectors = [
                "button:has-text('Generate')",
                "button[aria-label*='Generate' i]",
                "button:has-text('Create')",
                "button[type='submit']"
            ]

            gen_btn = None
            for sel in generate_selectors:
                loc = flow_page.locator(sel).first
                if loc.count() > 0 and loc.is_visible():
                    gen_btn = loc
                    break

            if gen_btn:
                gen_btn.click()
            else:
                prompt_input.press("Enter")

            time.sleep(3)

            # 5. Monitor Generation Progress
            print("[*] Waiting for video generation to complete...", flush=True)
            start_gen_time = time.time()
            output_video_path = None

            while time.time() - start_gen_time < timeout_sec:
                elapsed = int(time.time() - start_gen_time)

                # Look for progress indicators or percentage
                progress_text = ""
                try:
                    pct_el = flow_page.locator("text=/%/").first
                    if pct_el.count() > 0 and pct_el.is_visible():
                        progress_text = pct_el.inner_text().strip()
                except Exception:
                    pass

                pct_display = f" [{progress_text}]" if progress_text else ""
                print(f"[*] Generating video... ({elapsed}s elapsed){pct_display}  ", end="\r", flush=True)

                if progress_callback:
                    sim_pct = min(92, 40 + int(elapsed * 0.7))
                    progress_callback(sim_pct, f"Google Flow generating video... {elapsed}s{pct_display}")

                # Check if video is finished
                # Look for download button, video element with blob/src, or ready status
                download_btn = flow_page.locator("button[aria-label*='Download' i], a[download], button:has-text('Download')").first
                video_el = flow_page.locator("video").first

                if download_btn.count() > 0 and download_btn.is_visible():
                    print("\n[+] Video generation complete! Triggering download...", flush=True)
                    if progress_callback:
                        progress_callback(95, "Video rendered! Downloading MP4...")

                    timestamp = time.strftime("%Y%m%d_%H%M%S")
                    save_path = UPLOADS_DIR / f"google_flow_{timestamp}.mp4"

                    try:
                        with flow_page.expect_download(timeout=30000) as download_info:
                            download_btn.click()
                        download = download_info.value
                        download.save_as(str(save_path))
                        print(f"[+] Video downloaded to: {save_path.resolve()}", flush=True)
                        output_video_path = save_path
                        break
                    except Exception as dl_err:
                        print(f"[!] Standard download intercept failed ({dl_err}), checking video src...")

                if video_el.count() > 0 and video_el.is_visible():
                    src = video_el.get_attribute("src") or ""
                    if src.startswith("http") or src.startswith("blob:"):
                        # If video is playing and finished
                        pass

                time.sleep(3)

            if not output_video_path:
                # Capture debug screenshot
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
