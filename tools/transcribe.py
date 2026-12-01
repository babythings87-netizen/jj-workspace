"""把影片或錄音轉成逐字稿（中文、英文都可以）。

用法：python3 tools/transcribe.py <影片或音檔路徑> [輸出.txt]
"""
import os
import subprocess
import sys

import numpy as np

os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
from faster_whisper import WhisperModel


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(src)[0] + ".txt"
    # 用系統的 ffmpeg 解出 16kHz 單聲道音訊
    raw = subprocess.run(
        ["ffmpeg", "-nostdin", "-loglevel", "error", "-i", src, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
        check=True, capture_output=True,
    ).stdout
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, info = model.transcribe(audio, vad_filter=True, initial_prompt="以下是普通話或國語的句子，使用繁體中文。")
    lines = []
    for seg in segments:
        m, s = divmod(int(seg.start), 60)
        lines.append(f"[{m:02d}:{s:02d}] {seg.text.strip()}")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"語言：{info.language}，共 {len(lines)} 段，存到 {out}")


if __name__ == "__main__":
    main()
