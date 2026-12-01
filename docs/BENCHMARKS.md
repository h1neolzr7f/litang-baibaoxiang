# Reproducible Benchmarks (`litang-baibaoxiang`)

Run locally without GUI or GPU:

```bash
python3 tools/bench_core.py   # or: make bench
```

## Lossless PNG Metadata Scrubber (`app.pngmeta.write_clean_png`)

- **Runtime**: `Python 3.13.16 (Linux/x86_64)`
- **Input**: `1024×1024 RGB` synthetic noise PNG (`2,510.5 KiB`) with embedded `tEXt` prompt & JSON chunks
- **Measured Result (30 iterations)**: **4.77 ms/image** · **209.4 images/s** · **513.5 MiB/s** (zero IDAT pixel re-encoding)
