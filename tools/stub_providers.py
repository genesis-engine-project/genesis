#!/usr/bin/env python3
"""Тестовые заглушки генераторов для produce_episode. Не для выпуска."""
import subprocess
import sys
import wave

kind, out = sys.argv[1], sys.argv[2]
if kind == "image":
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=1344x768",
                    "-frames:v", "1", out], check=True)
else:
    import numpy as np

    t = np.arange(48000) / 24000
    x = 0.11 * np.sin(2 * np.pi * 300 * t)
    x[100:130] = 0.9
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(24000)
        w.writeframes((x * 32767).astype("<i2").tobytes())
