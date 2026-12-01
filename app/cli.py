"""Headless CLI for litang-baibaoxiang (lossless PNG metadata inspection & scrubbing)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .pngmeta import PNG_MAGIC, is_png, write_clean_png

_META_CHUNKS = {b"tEXt", b"zTXt", b"iTXt", b"eXIf", b"tIME"}


def inspect_png_chunks(path: Path) -> dict:
    """Return chunk summary & metadata presence without decoding pixel IDAT."""
    p = Path(path)
    if not is_png(p):
        raise ValueError(f"not a PNG file: {p}")
    chunks: list[dict] = []
    meta_chunks: list[str] = []
    with p.open("rb") as fh:
        fh.read(8)
        while True:
            hdr = fh.read(8)
            if len(hdr) < 8:
                break
            length = int.from_bytes(hdr[:4], "big")
            ctype = hdr[4:8]
            fh.seek(length + 4, 1)
            name = ctype.decode("ascii", "replace")
            chunks.append({"type": name, "bytes": length})
            if ctype in _META_CHUNKS:
                meta_chunks.append(name)
            if ctype == b"IEND":
                break
    return {
        "path": str(p),
        "size_bytes": p.stat().st_size,
        "chunk_count": len(chunks),
        "metadata_chunks": meta_chunks,
        "has_metadata": bool(meta_chunks),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="python -m app.cli",
        description="理塘百宝箱无头 CLI：无损 PNG 元数据检测与批量清理（不解码像素）",
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_ins = sub.add_parser("inspect", help="检查 PNG 是否包含 tEXt/zTXt/iTXt/eXIf/tIME 块")
    p_ins.add_argument("files", nargs="+", type=Path)

    p_scrub = sub.add_parser("scrub", help="无损清理单个 PNG 或目录内所有 PNG 元数据")
    p_scrub.add_argument("src", type=Path, help="源 PNG 文件或目录")
    p_scrub.add_argument("-o", "--out", type=Path, default=None, help="输出文件或目录（省略则原地安全替换）")
    p_scrub.add_argument("--note", default="", help="可选写入单个简短 iTXt 备注")

    args = ap.parse_args(argv)

    if args.cmd == "inspect":
        out = []
        for f in args.files:
            if not f.is_file():
                print(f"error: file not found: {f}", file=sys.stderr)
                return 2
            try:
                out.append(inspect_png_chunks(f))
            except ValueError as exc:
                print(f"error: {exc}", file=sys.stderr)
                return 2
        print(json.dumps(out if len(out) > 1 else out[0], indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "scrub":
        src: Path = args.src
        if not src.exists():
            print(f"error: path not found: {src}", file=sys.stderr)
            return 2
        if src.is_file():
            dst = args.out or src
            write_clean_png(src, dst, note=args.note)
            print(json.dumps({"cleaned": 1, "dest": str(dst)}, ensure_ascii=False))
            return 0
        pngs = sorted(p for p in src.rglob("*.png") if p.is_file() and is_png(p))
        for p in pngs:
            rel = p.relative_to(src)
            dst = (args.out / rel) if args.out else p
            write_clean_png(p, dst, note=args.note)
        print(json.dumps({"cleaned": len(pngs), "root": str(args.out or src)}, ensure_ascii=False))
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
