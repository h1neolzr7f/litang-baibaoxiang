# System Architecture (`litang-baibaoxiang`)

```mermaid
flowchart LR
    IN["待处理图片目录 / 拖拽队列 (app/collect.py)"] --> PIPE["批处理管线 (app/pipeline.py · app/engine.py)"]
    PIPE --> UP["本地超分 (app/upscale.py · Real-ESRGAN)"]
    PIPE --> MOS["自动识别打码 (app/mosaic.py · anr_mosaic_daemon.py)"]
    PIPE --> META["无损 PNG 元数据清理 (app/pngmeta.py · 零像素重编解码)"]
    META --> OUT["原子输出与 ETA 统计 (app/output.py · app/eta.py)"]
    GUI["Desktop GUI (app/gui.py)"] --> PIPE
    CLI["Headless CLI (python -m app.cli)"] --> META
```

- **无损元数据清理**：`app/pngmeta.py` 直接按 PNG Chunk 帧解析并跳过 `tEXt/zTXt/iTXt/eXIf/tIME`，不解码 `IDAT` 像素数据、零画质损耗，同时提供无头 CLI（`python -m app.cli inspect/scrub`）便于 Linux/批处理脚本集成。
- **性能基准**：见 [BENCHMARKS.md](BENCHMARKS.md)。
