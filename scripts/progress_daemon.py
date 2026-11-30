import os
import sys
import time
import json
import urllib.request
from pathlib import Path

def render_progress_bar(percent: int) -> str:
    total_bars = 12
    filled = min(total_bars, max(0, round((percent / 100.0) * total_bars)))
    return "█" * filled + "░" * (total_bars - filled)

def send_telegram_update(token: str, chat_id: int, message_id: int, percent: int, status_text: str, remaining_sec: int, title: str):
    bar = render_progress_bar(percent)
    est_str = f"~{remaining_sec}s remaining" if remaining_sec > 0 else "Delivering..."
    
    caption = (
        f"⏳ <b>{title}</b>\n\n"
        f"<code>[{bar}]</code> <b>{percent}%</b>\n"
        f"⚡ <b>Status:</b> {status_text}\n"
        f"⏱ <b>Estimated:</b> {est_str}\n\n"
        f"📡 @OneForAllHub"
    )

    js_code = """
import { api } from 'sdk';

export default async function(args) {
    try {
        try {
            await api.editMessageCaption({
                chat_id: args.chat_id,
                message_id: args.message_id,
                parse_mode: 'HTML',
                caption: args.caption
            });
        } catch (_) {
            await api.editMessageText({
                chat_id: args.chat_id,
                message_id: args.message_id,
                parse_mode: 'HTML',
                text: args.caption
            });
        }
        return { ok: true };
    } catch (e) {
        return { ok: false, error: e.message };
    }
}
"""
    payload = {
        "module": "endpoints/update_progress",
        "sources": {"endpoints/update_progress": js_code},
        "args": {
            "chat_id": chat_id,
            "message_id": message_id,
            "caption": caption
        }
    }

    app_id = token.split(":")[0] if ":" in token else "app9005060404"
    try:
        req = urllib.request.Request(
            f"https://cloud.telegram.org/{app_id}/manage/run",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            return True
    except Exception as e:
        err_s = str(e)
        print(f"[ProgressDaemon] Telegram update note: {err_s}", flush=True)
        return "429" not in err_s

def main():
    if len(sys.argv) < 3:
        sys.exit(0)

    chat_id_str = sys.argv[1].strip()
    message_id_str = sys.argv[2].strip()
    raw_url = sys.argv[3].strip() if len(sys.argv) > 3 else ""
    fmt = sys.argv[4].strip() if len(sys.argv) > 4 else "video-720p"
    state_file_path = sys.argv[5].strip() if len(sys.argv) > 5 else "/tmp/dl_state.json"

    if not chat_id_str.lstrip("-").isdigit() or not message_id_str.isdigit():
        sys.exit(0)

    chat_id = int(chat_id_str)
    message_id = int(message_id_str)

    token = os.environ.get("TGCLOUD_TOKEN", "").strip()
    if not token:
        sys.exit(0)

    # Determine platform and title
    url_low = raw_url.lower()
    is_audio = "audio" in fmt
    if "youtube.com" in url_low or "youtu.be" in url_low:
        platform = "YouTube"
        stages = [
            (32, "⚡ 10Gbps Runner allocated | Connecting to Google Edge Network...", 12),
            (46, "🔍 Bypassing YouTube bot detection & cipher restrictions...", 9),
            (62, "📥 Extracting high-bitrate adaptive audio & video streams...", 6),
            (76, "⚡ Downloading 1080p/720p stream chunks via 10Gbps line...", 4),
            (88, "🎬 Lossless FFmpeg muxing & fast-start MP4 web streaming...", 2),
            (94, "📦 Packaging media container & verifying stream integrity...", 1),
            (98, "🚀 Delivering native playable media to your chat...", 0)
        ]
    elif "instagram.com" in url_low:
        platform = "Instagram"
        stages = [
            (32, "⚡ 10Gbps Runner allocated | Establishing Cloudflare WARP proxy tunnel...", 8),
            (48, "🔍 Bypassing Instagram login walls & extracting Reel streams...", 6),
            (68, "⚡ Downloading original high-resolution video stream...", 4),
            (88, "🎬 Lossless container packaging & audio synchronization...", 2),
            (98, "🚀 Delivering native playable Reel to your chat...", 0)
        ]
    elif "twitter.com" in url_low or "x.com" in url_low:
        platform = "Twitter / X"
        stages = [
            (32, "⚡ 10Gbps Runner allocated | Connecting to Twitter / X media CDN...", 8),
            (50, "🔍 Resolving tweet stream manifests & bitrates...", 5),
            (72, "⚡ Downloading crystal-clear HD stream chunks...", 3),
            (90, "🎬 FFmpeg audio synchronization & container packaging...", 2),
            (98, "🚀 Delivering native playable video to your chat...", 0)
        ]
    elif "tiktok.com" in url_low:
        platform = "TikTok"
        stages = [
            (32, "⚡ 10Gbps Runner allocated | Connecting to TikTok CDN API...", 6),
            (55, "🔍 Removing watermark & extracting 1080p HD stream...", 4),
            (78, "⚡ Downloading watermark-free crystal stream...", 2),
            (95, "🚀 Packaging MP4 container for instant delivery...", 0)
        ]
    elif "spotify.com" in url_low or "spotify.link" in url_low or "spoti.fi" in url_low:
        platform = "Spotify"
        is_audio = True
        stages = [
            (32, "🎵 10Gbps Audio Runner allocated | Resolving Spotify track metadata...", 8),
            (55, "🔍 Matching studio-quality audio stream & album artwork...", 5),
            (78, "🎧 Mastering 192kbps MP3 & embedding ID3v2 tags...", 3),
            (95, "🚀 Delivering Spotify MP3 with album cover to chat...", 0)
        ]
    else:
        platform = "Media"
        stages = [
            (32, "⚡ 10Gbps Universal Cloud Runner allocated...", 10),
            (48, "🛡️ Establishing high-speed edge proxy tunnel...", 7),
            (65, f"🔍 Extracting {platform} stream manifests...", 5),
            (82, "⚡ Downloading media stream via 10Gbps engine...", 3),
            (92, "🎬 FFmpeg remuxing & audio synchronization...", 2),
            (98, "🚀 Finalizing playable media for chat delivery...", 0)
        ]

    if is_audio:
        title = f"Downloading {platform} Audio MP3..."
    elif "1080" in fmt:
        title = f"Downloading {platform} Video 1080p (Full HD)..."
    elif "480" in fmt:
        title = f"Downloading {platform} Video 480p (Medium)..."
    elif "360" in fmt:
        title = f"Downloading {platform} Video 360p (Low)..."
    else:
        title = f"Downloading {platform} Video (HD)..."

    state_path = Path(state_file_path)
    start_time = time.time()
    last_sent_percent = 0
    last_send_time = 0.0
    rate_limit_until = 0.0

    def _try_send(pct_val: int, msg_val: str, rem_val: int, force: bool = False) -> bool:
        nonlocal last_sent_percent, last_send_time, rate_limit_until
        now = time.time()
        if not force:
            if now < rate_limit_until:
                return False
            if (pct_val < last_sent_percent + 10) and (now - last_send_time < 5.0):
                return False
        ok = send_telegram_update(token, chat_id, message_id, pct_val, msg_val, rem_val, title)
        last_sent_percent = max(last_sent_percent, pct_val)
        last_send_time = now
        if not ok:
            rate_limit_until = now + 18.0
        return ok

    while time.time() - start_time < 180:  # 3 minute max guard
        updated_from_state = False

        # 1. Inspect state file written by download.py
        if state_path.exists():
            try:
                with open(state_path, "r", encoding="utf-8") as sf:
                    data = json.load(sf)
                status = data.get("status")
                if status == "complete":
                    break
                elif status == "error":
                    break
                elif status == "progress":
                    pct = int(data.get("percent", 50))
                    msg = data.get("text", "Processing media streams...")
                    rem = int(data.get("remaining", 3))
                    if pct > last_sent_percent:
                        _try_send(pct, msg, rem, force=(pct >= 88))
                        updated_from_state = True
            except Exception:
                pass

        # 2. Smooth time-based progression during runner boot / environment setup
        if not updated_from_state:
            elapsed = time.time() - start_time
            if elapsed < 4.0:
                pct = min(28, 20 + int(elapsed * 2))
                msg = f"⚡ 10Gbps Runner allocated | Preparing FFmpeg & tools..."
                rem = max(1, int(16 - elapsed))
            elif elapsed < 8.0:
                pct = min(38, 28 + int((elapsed - 4) * 2.5))
                msg = f"🛡️ Establishing Cloudflare 10Gbps Edge Tunnel..."
                rem = max(1, int(15 - elapsed))
            elif elapsed < 13.0:
                pct = min(48, 38 + int((elapsed - 8) * 2))
                msg = f"🔍 Connecting to {platform} & bypassing rate limits..."
                rem = max(1, int(14 - elapsed))
            elif elapsed < 20.0:
                pct = min(54, 48 + int((elapsed - 13) * 0.9))
                msg = f"📥 Negotiating high-bitrate {platform} streams..."
                rem = max(1, int(18 - elapsed))
            elif elapsed < 35.0:
                pct = min(68, 55 + int((elapsed - 20) * 0.8))
                msg = f"⚡ Streaming media chunks via 10Gbps line..."
                rem = max(2, int(35 - elapsed))
            elif elapsed < 55.0:
                pct = min(82, 69 + int((elapsed - 35) * 0.6))
                msg = f"🎬 Synchronizing streams & muxing container..."
                rem = max(1, int(55 - elapsed))
            else:
                pct = min(88, 83 + int((elapsed - 55) * 0.15))
                msg = f"📦 Packaging media container & preparing delivery..."
                rem = 2

            if pct > last_sent_percent:
                _try_send(pct, msg, rem)

        time.sleep(2.0)

if __name__ == "__main__":
    main()
