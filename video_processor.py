import os
import sys
import re
import json
import time
import argparse
import subprocess
from pathlib import Path

ENV_FILE = Path(__file__).parent / ".env"


def load_env(env_path: Path = ENV_FILE) -> dict:
    """Reads .env key-value pairs without requiring third-party libraries."""
    env_vars = {}
    if env_path.exists():
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    key, val = line.split("=", 1)
                    key = key.strip()
                    val = val.strip().strip('"\'')
                    env_vars[key] = val
    return env_vars


def get_video_metadata(video_path: Path) -> dict:
    """Uses ffprobe to extract video width, height, duration, fps, and audio information."""
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "stream=index,codec_type,width,height,r_frame_rate,duration",
        "-show_entries", "format=duration",
        "-of", "json",
        str(video_path)
    ]
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        data = json.loads(res.stdout)
    except Exception as e:
        raise RuntimeError(f"Failed to inspect video with ffprobe: {e}")

    video_stream = None
    has_audio = False

    for s in data.get("streams", []):
        if s.get("codec_type") == "video" and not video_stream:
            video_stream = s
        elif s.get("codec_type") == "audio":
            has_audio = True

    if not video_stream:
        raise ValueError("No video stream found in the input file.")

    width = int(video_stream.get("width", 0))
    height = int(video_stream.get("height", 0))

    # Duration calculation
    duration = 0.0
    if "duration" in video_stream and video_stream["duration"]:
        try:
            duration = float(video_stream["duration"])
        except ValueError:
            pass
    if duration == 0.0 and "format" in data and "duration" in data["format"]:
        try:
            duration = float(data["format"]["duration"])
        except ValueError:
            pass

    return {
        "width": width,
        "height": height,
        "is_vertical": height > width,
        "duration": duration,
        "has_audio": has_audio
    }


def parse_time_seconds(time_str: str) -> float:
    try:
        parts = time_str.split(":")
        if len(parts) == 3:
            return float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
    except Exception:
        pass
    return 0.0


def process_video(input_path_str: str, output_path_str: str = None, progress_callback=None) -> Path:
    """
    Exports input video to 1080p 60 FPS with logo and watermark overlays based on .env configuration.
    """
    env = load_env()

    input_file = Path(input_path_str.strip('"\'')).resolve()
    if not input_file.exists():
        raise FileNotFoundError(f"Input video file not found: {input_file}")

    # Output setup
    exports_dir = Path(env.get("EXPORTS_DIR", "./exports")).resolve()
    exports_dir.mkdir(parents=True, exist_ok=True)

    if output_path_str:
        output_file = Path(output_path_str.strip('"\'')).resolve()
    else:
        output_file = exports_dir / f"{input_file.stem}_1080p60.mp4"

    print("\n" + "=" * 65)
    print("           Video Processing & 1080p 60FPS Exporter            ")
    print("=" * 65)
    print(f"[*] Input video:  {input_file.name}")

    meta = get_video_metadata(input_file)
    print(f"[*] Input specs:  {meta['width']}x{meta['height']} ({'Vertical 9:16' if meta['is_vertical'] else 'Horizontal 16:9'}), Duration: {meta['duration']:.1f}s")

    # Target Resolution:
    # Vertical (Reels / Shorts): 1080 x 1920
    # Horizontal (Feed / Standard): 1920 x 1080
    if meta["is_vertical"]:
        target_w, target_h = 1080, 1920
    else:
        target_w, target_h = 1920, 1080

    target_fps = int(env.get("EXPORT_FPS", 60))
    crf = env.get("EXPORT_CRF", "18")
    preset = env.get("EXPORT_PRESET", "fast")

    print(f"[*] Target specs: {target_w}x{target_h} @ {target_fps} FPS (CRF {crf}, Preset {preset})")

    # Build Filter Graph
    filter_chains = []
    current_v = "[base]"

    # Base scale & pad filter
    filter_chains.append(
        f"[0:v]scale={target_w}:{target_h}:force_original_aspect_ratio=decrease,"
        f"pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={target_fps}{current_v}"
    )

    # 1. Logo Watermark (Bottom-Right)
    logo_path_str = env.get("LOGO_PATH", "./assets/logo.png").strip()
    logo_file = Path(logo_path_str).resolve()
    has_logo = False
    cmd_inputs = ["-i", str(input_file)]

    if logo_file.exists() and logo_file.is_file():
        has_logo = True
        cmd_inputs.extend(["-i", str(logo_file)])
        logo_width = int(env.get("LOGO_WIDTH", 160))
        pad_x = int(env.get("LOGO_PADDING_X", 35))
        pad_y = int(env.get("LOGO_PADDING_Y", 45))
        opacity = float(env.get("LOGO_OPACITY", 0.90))

        # Scale logo and adjust opacity
        filter_chains.append(f"[1:v]scale={logo_width}:-1,format=rgba,colorchannelmixer=aa={opacity}[logo]")
        # Overlay on bottom right
        filter_chains.append(f"{current_v}[logo]overlay=x=W-w-{pad_x}:y=H-h-{pad_y}[vlogo]")
        current_v = "[vlogo]"
        print(f"[+] Logo overlay enabled: {logo_file.name} ({logo_width}px, bottom-right)")
    else:
        print(f"[!] Note: Logo file not found at '{logo_path_str}'. Skipping logo overlay.")

    # 2. Text Watermark
    watermark_text = env.get("WATERMARK_TEXT", "").strip()
    if watermark_text:
        pos = env.get("WATERMARK_POSITION", "top_right").lower()
        font_size = int(env.get("WATERMARK_FONT_SIZE", 28))
        font_color = env.get("WATERMARK_FONT_COLOR", "white@0.85")
        use_box = env.get("WATERMARK_BOX", "true").lower() == "true"
        box_color = env.get("WATERMARK_BOX_COLOR", "black@0.4")

        # Position calculations
        if pos == "top_left":
            coord = "x=35:y=35"
        elif pos == "bottom_left":
            coord = "x=35:y=h-th-45"
        elif pos == "center":
            coord = "x=(w-tw)/2:y=(h-th)/2"
        else: # top_right default
            coord = "x=w-tw-35:y=35"

        box_params = f":box=1:boxcolor={box_color}:boxborderw=6" if use_box else ""
        escaped_text = watermark_text.replace("'", "\\'").replace(":", "\\:")
        drawtext_filter = f"drawtext=text='{escaped_text}':{coord}:fontsize={font_size}:fontcolor={font_color}{box_params}"

        filter_chains.append(f"{current_v}{drawtext_filter}[vtext]")
        current_v = "[vtext]"
        print(f"[+] Text watermark enabled: '{watermark_text}' ({pos})")

    filter_complex_str = ";".join(filter_chains)

    # Build final FFmpeg command
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        *cmd_inputs,
        "-filter_complex", filter_complex_str,
        "-map", current_v,
        "-map", "0:a?",
        "-c:v", "libx264",
        "-preset", preset,
        "-crf", str(crf),
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        str(output_file)
    ]

    print("\n[*] Starting FFmpeg encoding...")
    start_time = time.time()

    process = subprocess.Popen(
        ffmpeg_cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        universal_newlines=True,
        encoding="utf-8",
        errors="replace"
    )

    time_regex = re.compile(r"time=(\d+:\d+:\d+\.\d+)")
    total_duration = meta["duration"]

    for line in process.stderr:
        match = time_regex.search(line)
        if match:
            current_time = parse_time_seconds(match.group(1))
            if total_duration > 0:
                percent = min(100.0, (current_time / total_duration) * 100)
                print(f"[*] Encoding progress: {percent:5.1f}% [{match.group(1)} / {total_duration:.1f}s]  ", end="\r", flush=True)
                if progress_callback:
                    try:
                        progress_callback(percent, f"Encoding 1080p60: {percent:.1f}%")
                    except Exception:
                        pass
            else:
                print(f"[*] Encoding progress: {match.group(1)}  ", end="\r", flush=True)
                if progress_callback:
                    try:
                        progress_callback(50.0, f"Encoding: {match.group(1)}")
                    except Exception:
                        pass

    process.wait()

    if process.returncode != 0:
        raise RuntimeError(f"FFmpeg encoding failed with exit code {process.returncode}")

    elapsed = time.time() - start_time
    output_size_mb = round(output_file.stat().st_size / (1024 * 1024), 2)
    print(f"\n[+] Export completed successfully in {elapsed:.1f}s!")
    print(f"[+] Output file: {output_file} ({output_size_mb} MB)")
    print("=" * 65 + "\n")

    return output_file


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export video to 1080p 60FPS with watermark/logo")
    parser.add_argument("-i", "--input", required=True, help="Input video path")
    parser.add_argument("-o", "--output", help="Optional output video path")
    args = parser.parse_args()

    try:
        process_video(args.input, args.output)
    except Exception as err:
        print(f"\n[ERROR] {err}")
        sys.exit(1)
