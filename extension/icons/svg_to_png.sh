#!/bin/bash
# Convert SVG to PNG at different sizes
# Requires: imagemagick (convert) or inkscape

if command -v convert &> /dev/null; then
    echo "Using ImageMagick..."
    convert -background none icon.svg -resize 16x16 icon-16.png
    convert -background none icon.svg -resize 32x32 icon-32.png
    convert -background none icon.svg -resize 48x48 icon-48.png
    convert -background none icon.svg -resize 128x128 icon-128.png
    echo "✅ Icons generated with ImageMagick"
elif command -v inkscape &> /dev/null; then
    echo "Using Inkscape..."
    inkscape icon.svg -w 16 -h 16 -o icon-16.png
    inkscape icon.svg -w 32 -h 32 -o icon-32.png
    inkscape icon.svg -w 48 -h 48 -o icon-48.png
    inkscape icon.svg -w 128 -h 128 -o icon-128.png
    echo "✅ Icons generated with Inkscape"
else
    echo "❌ Neither ImageMagick nor Inkscape found"
    echo "Install with: sudo apt install imagemagick"
    echo "Or: sudo apt install inkscape"
    echo ""
    echo "Alternatively, use the Python script:"
    echo "  pip install Pillow"
    echo "  python3 generate_icons.py"
    exit 1
fi
