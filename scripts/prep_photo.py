"""Prepare a portrait locally; transparent or plain white backgrounds work best.

Optional: pip install 'rembg[cpu]' opencv-python-headless
Use --remove-bg for background removal, --clahe for stronger local contrast.
"""
import argparse
from pathlib import Path
from PIL import Image, ImageOps
from common import ROOT


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("photo", type=Path)
    parser.add_argument("--remove-bg", action="store_true")
    parser.add_argument("--model", default="u2netp", help="rembg model; u2netp is small, u2net is more detailed")
    parser.add_argument("--clahe", action="store_true")
    parser.add_argument("--output", type=Path, default=ROOT / "source-prepped.png")
    args = parser.parse_args()
    image = ImageOps.exif_transpose(Image.open(args.photo)).convert("RGBA")
    image.thumbnail((1800, 1800))
    if args.remove_bg:
        try:
            from rembg import remove, new_session
        except ImportError:
            parser.error("Install background-removal tools: pip install 'rembg[cpu]'")
        image = remove(image, session=new_session(args.model))
    alpha = image.getchannel("A")
    gray = ImageOps.autocontrast(image.convert("L"), cutoff=.5)
    if args.clahe:
        try:
            import cv2
            import numpy as np
        except ImportError:
            parser.error("Install contrast tools: pip install opencv-python-headless")
        gray = Image.fromarray(cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(np.array(gray)))
    # Composite after contrast enhancement so transparency always becomes blank.
    white = Image.new("L", image.size, 255)
    white.paste(gray, mask=alpha)
    white.save(args.output)
    print(args.output)


if __name__ == "__main__":
    main()
