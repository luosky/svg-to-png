#!/usr/bin/env python3
"""
Unit tests for SVG to PNG converter
"""

import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock

import pytest

# Add the scripts directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "skills" / "scripts"))

from convert import (
    check_dependencies,
    convert_with_rsvg,
    convert_with_playwright,
    PLAYWRIGHT_AVAILABLE,
)


# Sample SVG content for testing
SIMPLE_SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg width="100" height="100" xmlns="http://www.w3.org/2000/svg">
  <rect width="100" height="100" fill="blue"/>
</svg>
"""

SVG_WITH_VIEWBOX = """<?xml version="1.0" encoding="UTF-8"?>
<svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
  <circle cx="100" cy="100" r="80" fill="red"/>
</svg>
"""

SVG_WITH_EMOJI = """<?xml version="1.0" encoding="UTF-8"?>
<svg width="100" height="100" xmlns="http://www.w3.org/2000/svg">
  <text x="10" y="50" font-size="40">🎉</text>
</svg>
"""


@pytest.fixture
def temp_svg_file():
    """Create a temporary SVG file for testing."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.svg', delete=False) as f:
        f.write(SIMPLE_SVG)
        f.flush()
        yield Path(f.name)
    Path(f.name).unlink(missing_ok=True)


@pytest.fixture
def temp_output_dir():
    """Create a temporary directory for output files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


class TestCheckDependencies:
    """Tests for dependency checking."""

    def test_rsvg_available(self):
        """Test that rsvg check passes when rsvg-convert is installed."""
        with mock.patch('shutil.which', return_value='/usr/bin/rsvg-convert'):
            # Should not raise
            check_dependencies('rsvg')

    def test_rsvg_not_available(self):
        """Test that rsvg check exits when rsvg-convert is missing."""
        with mock.patch('shutil.which', return_value=None):
            with pytest.raises(SystemExit):
                check_dependencies('rsvg')

    def test_playwright_available(self):
        """Test playwright check when available."""
        with mock.patch('convert.PLAYWRIGHT_AVAILABLE', True):
            # Should not raise
            check_dependencies('playwright')

    def test_playwright_not_available(self):
        """Test playwright check when not installed."""
        with mock.patch('convert.PLAYWRIGHT_AVAILABLE', False):
            with pytest.raises(SystemExit):
                check_dependencies('playwright')


class TestConvertWithRsvg:
    """Tests for rsvg conversion."""

    @pytest.mark.skipif(
        subprocess.run(['which', 'rsvg-convert'], capture_output=True).returncode != 0,
        reason="rsvg-convert not installed"
    )
    def test_basic_conversion(self, temp_svg_file, temp_output_dir):
        """Test basic SVG to PNG conversion with rsvg."""
        output_path = temp_output_dir / "output.png"
        result = convert_with_rsvg(temp_svg_file, output_path)

        assert result is True
        assert output_path.exists()
        assert output_path.stat().st_size > 0

    @pytest.mark.skipif(
        subprocess.run(['which', 'rsvg-convert'], capture_output=True).returncode != 0,
        reason="rsvg-convert not installed"
    )
    def test_scaled_conversion(self, temp_svg_file, temp_output_dir):
        """Test 2x scaled conversion with rsvg."""
        output_path = temp_output_dir / "output_2x.png"
        result = convert_with_rsvg(temp_svg_file, output_path, scale=2.0)

        assert result is True
        assert output_path.exists()

    @pytest.mark.skipif(
        subprocess.run(['which', 'rsvg-convert'], capture_output=True).returncode != 0,
        reason="rsvg-convert not installed"
    )
    def test_with_background_color(self, temp_svg_file, temp_output_dir):
        """Test conversion with background color."""
        output_path = temp_output_dir / "output_bg.png"
        result = convert_with_rsvg(temp_svg_file, output_path, bg_color="white")

        assert result is True
        assert output_path.exists()

    @pytest.mark.skipif(
        subprocess.run(['which', 'rsvg-convert'], capture_output=True).returncode != 0,
        reason="rsvg-convert not installed"
    )
    def test_fixed_width(self, temp_svg_file, temp_output_dir):
        """Test conversion with fixed width."""
        output_path = temp_output_dir / "output_w.png"
        result = convert_with_rsvg(temp_svg_file, output_path, width=200)

        assert result is True
        assert output_path.exists()


class TestConvertWithPlaywright:
    """Tests for Playwright conversion."""

    @pytest.mark.skipif(not PLAYWRIGHT_AVAILABLE, reason="Playwright not installed")
    def test_basic_conversion(self, temp_svg_file, temp_output_dir):
        """Test basic SVG to PNG conversion with Playwright."""
        output_path = temp_output_dir / "output.png"
        result = convert_with_playwright(temp_svg_file, output_path)

        assert result is True
        assert output_path.exists()
        assert output_path.stat().st_size > 0

    @pytest.mark.skipif(not PLAYWRIGHT_AVAILABLE, reason="Playwright not installed")
    def test_scaled_conversion(self, temp_svg_file, temp_output_dir):
        """Test 2x scaled conversion with Playwright."""
        output_path = temp_output_dir / "output_2x.png"
        result = convert_with_playwright(temp_svg_file, output_path, scale=2.0)

        assert result is True
        assert output_path.exists()

    @pytest.mark.skipif(not PLAYWRIGHT_AVAILABLE, reason="Playwright not installed")
    def test_with_background_color(self, temp_svg_file, temp_output_dir):
        """Test conversion with background color."""
        output_path = temp_output_dir / "output_bg.png"
        result = convert_with_playwright(temp_svg_file, output_path, bg_color="white")

        assert result is True
        assert output_path.exists()

    @pytest.mark.skipif(not PLAYWRIGHT_AVAILABLE, reason="Playwright not installed")
    def test_emoji_support(self, temp_output_dir):
        """Test that Playwright can handle emoji in SVG."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.svg', delete=False) as f:
            f.write(SVG_WITH_EMOJI)
            f.flush()
            svg_path = Path(f.name)

        try:
            output_path = temp_output_dir / "emoji.png"
            result = convert_with_playwright(svg_path, output_path)

            assert result is True
            assert output_path.exists()
        finally:
            svg_path.unlink(missing_ok=True)


class TestCLI:
    """Tests for CLI interface."""

    def test_help_output(self):
        """Test that --help works."""
        result = subprocess.run(
            [sys.executable, str(Path(__file__).parent.parent / "skills" / "scripts" / "convert.py"), "--help"],
            capture_output=True,
            text=True
        )
        assert result.returncode == 0
        assert "SVG" in result.stdout or "svg" in result.stdout

    def test_missing_input(self):
        """Test that missing input file causes error."""
        result = subprocess.run(
            [sys.executable, str(Path(__file__).parent.parent / "skills" / "scripts" / "convert.py"), "nonexistent.svg"],
            capture_output=True,
            text=True
        )
        assert result.returncode != 0


class TestViewBoxHandling:
    """Tests for SVG viewBox parsing."""

    @pytest.mark.skipif(
        subprocess.run(['which', 'rsvg-convert'], capture_output=True).returncode != 0,
        reason="rsvg-convert not installed"
    )
    def test_viewbox_svg(self, temp_output_dir):
        """Test conversion of SVG with viewBox attribute."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.svg', delete=False) as f:
            f.write(SVG_WITH_VIEWBOX)
            f.flush()
            svg_path = Path(f.name)

        try:
            output_path = temp_output_dir / "viewbox.png"
            result = convert_with_rsvg(svg_path, output_path)

            assert result is True
            assert output_path.exists()
        finally:
            svg_path.unlink(missing_ok=True)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
