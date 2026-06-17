#!/usr/bin/env python3
"""
TTS 生成 + Whisper 时间轴 + SRT 输出。
供 finance-video-builder skill 使用。

用法:
  python tts_and_timing.py --text narration_clean.txt --out-dir audio/
"""
import argparse
import asyncio
import hashlib
import json
import os
import re
import subprocess
import sys

import edge_tts

# Fixed TTS config per ObsidianKB rules
TTS_VOICE = "zh-CN-YunxiNeural"
TTS_RATE = "+5%"
TTS_VOLUME = "+0%"


def gen_tts(text: str, out_path: str) -> None:
    """Generate TTS audio from narration text."""
    async def _gen():
        communicate = edge_tts.Communicate(text, voice=TTS_VOICE, rate=TTS_RATE, volume=TTS_VOLUME)
        await communicate.save(out_path)
    asyncio.run(_gen())


def get_duration(audio_path: str) -> float:
    """Get audio duration via ffprobe."""
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", audio_path],
        check=True, capture_output=True, text=True,
    )
    return float(result.stdout.strip())


def run_whisper(audio_path: str, out_dir: str) -> dict:
    """Run Whisper small model for timing."""
    import whisper
    print("Loading whisper model 'small'...")
    model = whisper.load_model("small")
    print("Transcribing...")
    result = model.transcribe(audio_path, language="Chinese", word_timestamps=True)

    # Save raw Whisper output
    whisper_json = os.path.join(out_dir, "whisper.json")
    with open(whisper_json, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"Saved: {whisper_json}")

    return result


def srt_time(seconds: float) -> str:
    """Convert seconds to SRT timestamp."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def segments_to_srt(segments: list[dict], out_path: str) -> None:
    """Convert Whisper segments to SRT format."""
    lines = []
    for i, seg in enumerate(segments, 1):
        start = seg["start"]
        end = seg["end"]
        text = seg["text"].strip()
        # Remove leading/trailing spaces and normalize
        text = text.replace(" ", "")
        lines.append(str(i))
        lines.append(f"{srt_time(start)} --> {srt_time(end)}")
        lines.append(text)
        lines.append("")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Saved {len(segments)} SRT entries: {out_path}")


def sha256(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description="TTS generation + Whisper timing")
    parser.add_argument("--text", required=True, help="Path to narration_clean.txt")
    parser.add_argument("--out-dir", required=True, help="Output audio/ directory")
    parser.add_argument("--skip-tts", action="store_true", help="Skip TTS, only run Whisper")
    parser.add_argument("--skip-whisper", action="store_true", help="Skip Whisper, only run TTS")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    audio_path = os.path.join(args.out_dir, "narration.mp3")
    srt_path = os.path.join(args.out_dir, "edge_word_boundaries.srt")

    # Read narration text
    with open(args.text, "r", encoding="utf-8") as f:
        text = f.read()

    if not args.skip_tts:
        print(f"🎙️ Generating TTS: {TTS_VOICE} @ {TTS_RATE}")
        gen_tts(text, audio_path)
        print(f"✅ Saved: {audio_path}")

        duration = get_duration(audio_path)
        print(f"⏱️ Duration: {duration:.3f}s")
        if duration > 32:
            print("⚠️  WARNING: Duration > 32s, may exceed limit. Shorten narration.")
        elif duration > 28:
            print("⚠️  Duration > 28s, near upper bound for low-retention phase.")
        else:
            print("✅ Duration within target 15-28s range.")

    if not args.skip_whisper:
        result = run_whisper(audio_path, args.out_dir)
        segments_to_srt(result.get("segments", []), srt_path)

    # Output summary
    print("\n📋 Summary:")
    print(f"   Audio: {audio_path}")
    if os.path.exists(audio_path):
        print(f"   Audio SHA256: {sha256(audio_path)}")
    if os.path.exists(srt_path):
        print(f"   SRT entries: {len(json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', audio_path], check=True, capture_output=True, text=True).stdout))}")

if __name__ == "__main__":
    main()
