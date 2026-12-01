#!/usr/bin/env python3
"""Reproducible lossless PNG metadata scrub benchmark for litang-baibaoxiang."""
from __future__ import annotations

import json
import platform
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PIL import Image, PngImagePlugin
from app.pngmeta import write_clean_png


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="lt-bench-") as tmp:
        src = Path(tmp) / "sample_1024.png"
        dst = Path(tmp) / "clean_1024.png"
        img = Image.effect_noise((1024, 1024), 48).convert("RGB")
        info = PngImagePlugin.PngInfo()
        info.add_text("parameters", "prompt: " + "masterpiece, " * 60)
        info.add_text("Comment", json.dumps({"seed": 12345, "steps": 28}))
        img.save(src, format="PNG", pnginfo=info)
        size_kb = src.stat().st_size / 1024.0

        write_clean_png(src, dst)  # warmup
        iters = 30
        t0 = time.perf_counter()
        for _ in range(iters):
            write_clean_png(src, dst)
        elapsed_s = time.perf_counter() - t0
        mb_s = ((src.stat().st_size * iters) / (1024 * 1024)) / elapsed_s

    print(json.dumps({
        "runtime": f"Python {platform.python_version()} ({platform.system()}/{platform.machine()})",
        "image_px": "1024x1024 RGB",
        "input_kib": round(size_kb, 1),
        "iterations": iters,
        "avg_ms": round((elapsed_s / iters) * 1000, 2),
        "images_per_sec": round(iters / elapsed_s, 1),
        "throughput_mib_s": round(mb_s, 1),
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
