#!/usr/bin/env python3
"""Automated Brand Assets Generator for MCP & Agent Commercialization
Takes an input brand image/mockup and generates:
1. 512x512 Master Logo (logo.png)
2. 64x64 Web Favicon (favicon.png)
3. Multi-resolution ICO (favicon.ico - 16, 32, 48, 64px)

Usage:
    python process_brand_assets.py <input_image_path> <output_dir>
"""

import sys
import os
from PIL import Image

def process_assets(input_path: str, output_dir: str):
    if not os.path.exists(input_path):
        print(f"Error: Input file '{input_path}' not found.", file=sys.stderr)
        sys.exit(1)

    os.makedirs(output_dir, exist_ok=True)
    
    img = Image.open(input_path)
    
    # Square center crop if not already square
    w, h = img.size
    min_dim = min(w, h)
    left = (w - min_dim) // 2
    top = (h - min_dim) // 2
    right = left + min_dim
    bottom = top + min_dim
    cropped = img.crop((left, top, right, bottom))

    # 1. Master Logo (512x512)
    logo_512 = cropped.resize((512, 512), Image.Resampling.LANCZOS)
    logo_path = os.path.join(output_dir, "logo.png")
    logo_512.save(logo_path, format="PNG", optimize=True)
    print(f"Generated master logo: {logo_path}")

    # 2. Favicon PNG (64x64)
    fav_64 = cropped.resize((64, 64), Image.Resampling.LANCZOS)
    fav_png_path = os.path.join(output_dir, "favicon.png")
    fav_64.save(fav_png_path, format="PNG", optimize=True)
    print(f"Generated favicon PNG: {fav_png_path}")

    # 3. Multi-resolution ICO (16, 32, 48, 64)
    ico_path = os.path.join(output_dir, "favicon.ico")
    fav_64.save(ico_path, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    print(f"Generated multi-resolution ICO: {ico_path}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python process_brand_assets.py <input_image_path> <output_dir>")
        sys.exit(1)
    process_assets(sys.argv[1], sys.argv[2])
