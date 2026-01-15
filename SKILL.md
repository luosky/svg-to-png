---
name: svg-to-png
description: High-fidelity SVG to PNG conversion using native system tools or headless browser. Supports batch processing, custom dimensions, scaling, and background color settings. Use when you need to rasterize SVGs for preview, compatibility, or asset generation.
---

# SVG to PNG Converter

High-performance, high-fidelity SVG to PNG conversion tool powered by `rsvg-convert` or `Playwright`.

## What This Skill Does

- **High Fidelity Conversion**:
  - **rsvg mode**: Fast, native rendering.
  - **playwright mode**: Pixel-perfect rendering using Chromium (supports advanced CSS, Emoji, JS).
- **Batch Processing**: Convert single files or entire directories of SVGs
- **Flexible Sizing**: Control output size by width, height, or zoom scale
- **High DPI Support**: Generate high-resolution assets (2x, 3x) easily

## When to Use This Skill

✅ **Use for**:
- Converting SVG assets to PNG for mobile/web apps
- Creating preview images of SVG designs
- Rasterizing generated charts or diagrams
- Batch converting icon sets
- **Playwright mode**: When you need Emoji support or complex CSS rendering that `rsvg` fails to handle.

❌ **Do Not Use for**:
- Converting raster images to SVG (vectorization)
- Editing SVG content (use `edit` tool)

## Quick Start

### 1. Basic Conversion (rsvg)

```bash
# Basic conversion (1:1 scale)
python3 .agent/skills/svg-to-png/scripts/convert.py input.svg
```

### 2. High-Fidelity Conversion (Playwright)

Use this if Emojis are missing or layout looks wrong.

```bash
python3 .agent/skills/svg-to-png/scripts/convert.py input.svg --engine playwright
```

### 3. Batch Convert Directory

```bash
# Convert all SVGs in a folder
python3 .agent/skills/svg-to-png/scripts/convert.py ./assets -o ./assets/pngs
```

### 4. High Resolution / Scaling

```bash
# 2x scale (Retina)
python3 .agent/skills/svg-to-png/scripts/convert.py icon.svg --scale 2.0
```

## Parameters

| Argument | Flag | Description | Default |
|----------|------|-------------|---------|
| `input` | N/A | Input SVG file or directory path | Required |
| `output` | `-o` | Output directory | Same as input |
| `engine` | `-e` | Conversion engine: `rsvg` or `playwright` | `rsvg` |
| `scale` | `-s` | Zoom factor (float) | `1.0` |
| `width` | `-w` | Target width in pixels | Auto |
| `height` | `-hg` | Target height in pixels | Auto |
| `dpi` | `-d` | Output DPI (rsvg only) | 90 |
| `bg` | `-b` | Background color (e.g., "white", "#ff0000") | Transparent |

## Implementation Details

### Engines

1. **rsvg (Default)**
   - **Pros**: Extremely fast, no heavy dependencies.
   - **Cons**: Limited support for Emoji fonts (especially on macOS) and some advanced CSS.
   - **Requirement**: `librsvg`

2. **playwright**
   - **Pros**: 100% accurate rendering (uses Chrome), full Emoji support.
   - **Cons**: Slower, requires installing browsers.
   - **Requirement**: `playwright` python package

### Dependencies

- **System**: `librsvg` (for rsvg mode)
- **Python**: `playwright` (for playwright mode)

```bash
pip install playwright
playwright install chromium
```
