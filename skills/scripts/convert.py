#!/usr/bin/env python3
"""
SVG to PNG Converter using rsvg-convert or Playwright

This script wraps the librsvg command-line tool 'rsvg-convert' or
uses Playwright (headless browser) to provide easy batch processing of SVG files.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

# Try to import playwright
try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    sync_playwright = None
    PLAYWRIGHT_AVAILABLE = False

def check_dependencies(engine):
    if engine == 'rsvg':
        if not shutil.which("rsvg-convert"):
            print("❌ Error: 'rsvg-convert' not found.")
            print("Please install it using your package manager:")
            print("  MacOS: brew install librsvg")
            print("  Ubuntu/Debian: apt-get install librsvg2-bin")
            sys.exit(1)
    elif engine == 'playwright':
        if not PLAYWRIGHT_AVAILABLE:
            print("❌ Error: 'playwright' python package not found.")
            print("Please install it:")
            print("  pip install playwright")
            print("  playwright install chromium")
            sys.exit(1)

def convert_with_rsvg(svg_path, output_path, scale=1.0, width=None, height=None, dpi=None, bg_color=None):
    cmd = ["rsvg-convert"]

    cmd.extend(["-o", str(output_path)])

    if width:
        cmd.extend(["-w", str(width)])
    if height:
        cmd.extend(["-h", str(height)])

    if not width and not height and scale != 1.0:
        cmd.extend(["-z", str(scale)])

    if dpi:
        cmd.extend(["-d", str(dpi), "-p", str(dpi)])

    if bg_color:
        cmd.extend(["-b", bg_color])

    cmd.append(str(svg_path))

    try:
        subprocess.run(cmd, check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to convert {svg_path.name}: {e.stderr.decode().strip()}")
        return False

def convert_with_playwright(svg_path, output_path, scale=1.0, width=None, height=None, bg_color=None):
    if not sync_playwright:
        print("❌ Error: Playwright not initialized.")
        return False

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()

            svg_content = svg_path.read_text(encoding='utf-8')

            # We wrap the SVG in a simple HTML to ensure full control over background and layout
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ margin: 0; padding: 0; overflow: hidden; background: {bg_color or 'transparent'}; }}
                    svg {{ display: block; }}
                </style>
            </head>
            <body>
                {svg_content}
            </body>
            </html>
            """

            page.set_content(html_content)

            # Get SVG dimensions using JS logic to handle viewBox vs width/height attributes
            dimensions = page.evaluate(r"""() => {
                const svg = document.querySelector('svg');
                if (!svg) return { width: 800, height: 600 };

                // Try to get explicit width/height
                let width = parseFloat(svg.getAttribute('width'));
                let height = parseFloat(svg.getAttribute('height'));

                // Fallback to viewBox
                if (!width || !height) {
                    const viewBox = svg.getAttribute('viewBox');
                    if (viewBox) {
                        const parts = viewBox.split(/\s+|,/);
                        if (parts.length === 4) {
                            width = parseFloat(parts[2]);
                            height = parseFloat(parts[3]);
                        }
                    }
                }

                // Fallback to bounding client rect
                if (!width || !height) {
                    const rect = svg.getBoundingClientRect();
                    width = rect.width;
                    height = rect.height;
                }

                return { width: width || 800, height: height || 600 };
            }""")

            svg_width = dimensions['width']
            svg_height = dimensions['height']

            # Calculate viewport size based on width/height/scale requests
            final_width = svg_width
            final_height = svg_height

            if width and height:
                final_width = width
                final_height = height
            elif width:
                final_width = width
                final_height = (width / svg_width) * svg_height
            elif height:
                final_height = height
                final_width = (height / svg_height) * svg_width
            else:
                final_width = svg_width * scale
                final_height = svg_height * scale

            page.set_viewport_size({"width": int(final_width), "height": int(final_height)})

            # Scale the body content if needed (simulating zoom via CSS)
            if final_width != svg_width:
                 zoom_factor = final_width / svg_width
                 page.eval_on_selector("body", f"el => el.style.zoom = '{zoom_factor}'")

            page.screenshot(path=str(output_path), omit_background=(bg_color is None))

            browser.close()
            return True

    except Exception as e:
        print(f"❌ Playwright Error: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Convert SVG files to PNG using rsvg-convert or Playwright")
    parser.add_argument("input", help="Input SVG file or directory containing SVGs")
    parser.add_argument("--output", "-o", help="Output directory (default: same as input)", default=None)
    parser.add_argument("--engine", "-e", choices=['rsvg', 'playwright'], default='rsvg', help="Conversion engine (default: rsvg)")
    parser.add_argument("--scale", "-s", type=float, default=1.0, help="Zoom factor (default: 1.0)")
    parser.add_argument("--width", "-w", type=int, help="Target width (aspect ratio preserved)")
    parser.add_argument("--height", "-hg", type=int, help="Target height (aspect ratio preserved)")
    parser.add_argument("--dpi", "-d", type=int, help="Output DPI (default: 90, rsvg only)")
    parser.add_argument("--bg", "-b", help="Background color (default: transparent)")

    args = parser.parse_args()

    check_dependencies(args.engine)

    input_path = Path(args.input)

    if args.output:
        output_dir = Path(args.output)
    else:
        output_dir = input_path.parent if input_path.is_file() else input_path

    files_to_process = []
    if input_path.is_file():
        if input_path.suffix.lower() == '.svg':
            files_to_process.append(input_path)
        else:
            print(f"❌ Error: {input_path} is not an SVG file")
            sys.exit(1)
    elif input_path.is_dir():
        files_to_process = list(input_path.glob("*.svg"))
        if not files_to_process:
            print(f"⚠️ No SVG files found in {input_path}")
            sys.exit(0)
    else:
        print(f"❌ Error: Input path does not exist: {input_path}")
        sys.exit(1)

    print(f"🔄 Processing {len(files_to_process)} file(s) using [{args.engine}]...")

    success_count = 0
    for svg_file in files_to_process:
        output_filename = svg_file.stem + ".png"
        output_path = output_dir / output_filename

        success = False
        if args.engine == 'rsvg':
            success = convert_with_rsvg(svg_file, output_path, args.scale, args.width, args.height, args.dpi, args.bg)
        elif args.engine == 'playwright':
            success = convert_with_playwright(svg_file, output_path, args.scale, args.width, args.height, args.bg)

        if success:
            print(f"✅ Converted: {svg_file.name} -> {output_filename}")
            success_count += 1

    print(f"\n🎉 Done! {success_count}/{len(files_to_process)} converted.")

if __name__ == "__main__":
    main()
