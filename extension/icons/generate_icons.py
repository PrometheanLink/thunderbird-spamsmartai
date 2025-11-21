#!/usr/bin/env python3
"""
Generate placeholder icons for the extension
Creates simple PNG icons with PIL/Pillow
"""

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("❌ Pillow not installed. Install with: pip install Pillow")
    print("For now, using SVG versions instead.")
    exit(1)

import os

# Icon sizes
SIZES = [16, 32, 48, 128]

# Colors
BG_COLOR = (102, 126, 234)  # Purple/blue gradient start
ICON_COLOR = (255, 255, 255)  # White
ACCENT_COLOR = (118, 75, 162)  # Purple gradient end

def create_icon(size):
    """Create a simple AI brain + envelope icon"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Gradient background circle
    for i in range(size // 2):
        alpha = int(255 * (1 - i / (size / 2)))
        color = tuple([int(BG_COLOR[j] + (ACCENT_COLOR[j] - BG_COLOR[j]) * (i / (size / 2))) for j in range(3)] + [alpha])
        draw.ellipse([i, i, size-i, size-i], fill=color)

    # Main circle
    padding = size // 8
    draw.ellipse([padding, padding, size-padding, size-padding], fill=BG_COLOR)

    # Simple "AI" brain representation (circles)
    if size >= 32:
        center = size // 2
        radius = size // 6

        # Three circles forming a brain-like pattern
        draw.ellipse([center - radius, center - radius//2, center + radius, center + radius*3//2],
                    outline=ICON_COLOR, width=max(1, size//16))
        draw.ellipse([center - radius*3//2, center, center + radius//2, center + radius*2],
                    outline=ICON_COLOR, width=max(1, size//16))
        draw.ellipse([center + radius//2, center, center + radius*3//2, center + radius*2],
                    outline=ICON_COLOR, width=max(1, size//16))
    else:
        # For small sizes, just a simple circle
        center = size // 2
        radius = size // 3
        draw.ellipse([center - radius, center - radius, center + radius, center + radius],
                    outline=ICON_COLOR, width=1)

    # Sparkle/AI indicator
    if size >= 32:
        sparkle_size = size // 10
        x, y = size - padding - sparkle_size, padding
        draw.line([x, y, x + sparkle_size, y + sparkle_size], fill=ICON_COLOR, width=max(1, size//32))
        draw.line([x + sparkle_size, y, x, y + sparkle_size], fill=ICON_COLOR, width=max(1, size//32))

    return img

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))

    for size in SIZES:
        icon = create_icon(size)
        filename = f"icon-{size}.png"
        filepath = os.path.join(script_dir, filename)
        icon.save(filepath, 'PNG')
        print(f"✅ Created {filename}")

    print("\n✅ All icons generated successfully!")

if __name__ == "__main__":
    main()
