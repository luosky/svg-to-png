# SVG to PNG - Development Guide

## Project Structure

```
svg-to-png/
├── .claude-plugin/         # Claude Code plugin config
│   ├── marketplace.json    # Marketplace publishing config
│   └── plugin.json         # Plugin metadata
├── skills/                 # Skill core
│   ├── SKILL.md            # AI invocation guide (frontmatter + usage)
│   └── scripts/
│       └── convert.py      # Conversion script (223 lines)
├── tests/                  # Test suite
│   └── test_convert.py     # Unit tests
├── AGENTS.md               # This file
├── README.md               # User documentation
└── requirements.txt        # Python dependencies
```

## Core Components

### `convert.py` Main Functions

| Function | Purpose |
|----------|---------|
| `check_dependencies(engine)` | Validate rsvg/playwright availability |
| `convert_with_rsvg(...)` | Call `rsvg-convert` CLI tool |
| `convert_with_playwright(...)` | Render via Headless Chromium |
| `main()` | CLI entry, argument parsing & batch processing |

### Engine Comparison

| Feature | rsvg (default) | playwright |
|---------|----------------|------------|
| Speed | ⚡ Very fast | 🐢 Slower |
| Emoji | ❌ Issues on macOS | ✅ Full support |
| Complex CSS | ⚠️ Partial | ✅ Full support |
| Dependency | `librsvg` | `playwright` + Chromium |

## Quick Reference

```bash
# Basic conversion
python3 skills/scripts/convert.py input.svg

# Playwright engine (fixes Emoji/font issues)
python3 skills/scripts/convert.py input.svg --engine playwright

# Batch + 2x scale
python3 skills/scripts/convert.py ./svgs -o ./pngs --scale 2.0
```

## Development Notes

1. **After modifying script**: Update parameter docs in `skills/SKILL.md`
2. **Adding features**: Sync docs in both `README.md` and `SKILL.md`
3. **Path references**: Use `skills/scripts/convert.py` as relative path
4. **Running tests**: `pytest tests/`
