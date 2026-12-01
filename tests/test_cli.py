"""Headless CLI tests for app.cli (inspect & batch lossless PNG metadata scrub)."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, PngImagePlugin

from app.cli import inspect_png_chunks, main


def _make_meta_png(path: Path) -> None:
    img = Image.new("RGB", (64, 64), (120, 180, 240))
    info = PngImagePlugin.PngInfo()
    info.add_text("parameters", "1girl, secret prompt, seed: 42")
    info.add_text("Software", "NovelAI")
    img.save(path, format="PNG", pnginfo=info)


def test_cli_inspect_and_scrub_single_file(tmp_path: Path, capsys) -> None:
    src = tmp_path / "dirty.png"
    dst = tmp_path / "clean.png"
    _make_meta_png(src)

    assert main(["inspect", str(src)]) == 0
    before = json.loads(capsys.readouterr().out)
    assert before["has_metadata"] is True
    assert "tEXt" in before["metadata_chunks"]

    assert main(["scrub", str(src), "-o", str(dst)]) == 0
    res = json.loads(capsys.readouterr().out)
    assert res["cleaned"] == 1

    after = inspect_png_chunks(dst)
    assert after["has_metadata"] is False
    # Pixels preserved identically
    assert list(Image.open(src).getdata()) == list(Image.open(dst).getdata())


def test_cli_scrub_directory_batch(tmp_path: Path, capsys) -> None:
    in_dir = tmp_path / "in"
    out_dir = tmp_path / "out"
    (in_dir / "sub").mkdir(parents=True)
    _make_meta_png(in_dir / "a.png")
    _make_meta_png(in_dir / "sub" / "b.png")

    assert main(["scrub", str(in_dir), "-o", str(out_dir)]) == 0
    res = json.loads(capsys.readouterr().out)
    assert res["cleaned"] == 2
    assert inspect_png_chunks(out_dir / "a.png")["has_metadata"] is False
    assert inspect_png_chunks(out_dir / "sub" / "b.png")["has_metadata"] is False


def test_cli_missing_input_exits_2(tmp_path: Path) -> None:
    assert main(["inspect", str(tmp_path / "nope.png")]) == 2
    assert main(["scrub", str(tmp_path / "nope.png")]) == 2
