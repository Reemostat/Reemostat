"""Convert a prepped portrait to real ASCII text with a one-shot row wipe."""
import argparse
from pathlib import Path
from PIL import Image, ImageOps
from common import ROOT, FG, GREEN, MUTED, frame, text, static, save_svg, config

RAMP = " .`:-=+*cs#%@"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("photo", type=Path, nargs="?", default=ROOT / "source-prepped.png")
    parser.add_argument("--placeholder", action="store_true", help="Explicit RM monogram until a portrait is provided")
    args = parser.parse_args()
    cols, rows = 88, 55
    if args.placeholder:
        # Clearly a monogram; never presented as a portrait of the user.
        from PIL import ImageDraw, ImageFont
        im = Image.new("L", (440, 330), 255)
        draw = ImageDraw.Draw(im)
        try:
            font = ImageFont.truetype("DejaVuSansMono-Bold.ttf", 180)
        except OSError:
            font = ImageFont.load_default(size=140)
        draw.text((220, 165), "RM", fill=35, font=font, anchor="mm")
    else:
        if not args.photo.exists():
            parser.error("Photo missing. Run prep_photo.py first or use --placeholder.")
        im = ImageOps.exif_transpose(Image.open(args.photo)).convert("L")
    # Match pixel-canvas aspect to the physical character grid to avoid stretching faces.
    cell_w, line_h, x0, y0 = 3.6, 5.55, 26.6, 76
    canvas_w, canvas_h = round(cols * cell_w / (rows * line_h) * 330), 330
    im = ImageOps.contain(im, (canvas_w, canvas_h), Image.Resampling.LANCZOS)
    canvas = Image.new("L", (canvas_w, canvas_h), 255)
    canvas.paste(im, ((canvas_w-im.width)//2, (canvas_h-im.height)//2))
    grid = canvas.resize((cols, rows), Image.Resampling.LANCZOS)
    lines = ["".join(RAMP[min(len(RAMP)-1, round((255-grid.getpixel((x,y)))/255*(len(RAMP)-1)))] for x in range(cols)) for y in range(rows)]
    title = "identity.txt" if args.placeholder else "portrait.txt"
    desc = "RM monogram placeholder. Add a photo to generate Rishit's ASCII portrait." if args.placeholder else "Monochrome ASCII portrait of " + config()["name"]
    parts = frame(370, 420, title, desc)
    for i, line in enumerate(lines):
        y = y0 + i * line_h
        if not static():
            begin = .12 + i * .043
            parts.append(f'<defs><clipPath id="row-{i}"><rect x="{x0}" y="{y-6}" width="0" height="7"><animate attributeName="width" from="0" to="{cols*cell_w}" dur=".15s" begin="{begin:.3f}s" fill="freeze"/></rect></clipPath></defs>')
            parts.append(f'<g clip-path="url(#row-{i})">')
        parts.append(text(x0, round(y, 2), line, 6, FG, f'xml:space="preserve" textLength="{cols*cell_w}" lengthAdjust="spacingAndGlyphs"'))
        if not static():
            parts.append('</g>')
            parts.append(f'<rect x="{x0}" y="{y-5.2}" width="3.6" height="5.5" fill="{GREEN}" opacity="0"><animate attributeName="opacity" values="0;1;0" keyTimes="0;0.01;1" dur=".15s" begin="{begin:.3f}s" fill="freeze"/><animate attributeName="x" from="{x0}" to="{x0+cols*cell_w}" dur=".15s" begin="{begin:.3f}s" fill="freeze"/></rect>')
    parts += [text(24, 397, "[ awaiting your portrait ]" if args.placeholder else "[ portrait rendered as text ]", 10, MUTED)]
    save_svg(ROOT / "rishit-ascii.svg", parts)


if __name__ == "__main__":
    main()
