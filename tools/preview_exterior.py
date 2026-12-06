from pathlib import Path
from PIL import Image, ImageDraw
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src/content/ShedExpanded.png"
MASK = ROOT / "src/content/ShedExpanded_PaintMask.png"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "preview"
if not OUT.is_absolute():
    OUT = ROOT / OUT

def checker(size):
    bg = Image.new("RGBA", size, (224, 224, 224, 255))
    draw = ImageDraw.Draw(bg)
    for y in range(0, size[1], 8):
        for x in range(0, size[0], 8):
            if (x // 8 + y // 8) % 2:
                draw.rectangle((x, y, x + 7, y + 7), fill=(190, 190, 190, 255))
    return bg

def main():
    for path in (SRC, MASK):
        if not path.is_file():
            raise FileNotFoundError(path)
    image = Image.open(SRC).convert("RGBA")
    mask = Image.open(MASK).convert("RGBA")
    if image.size != (160, 128) or mask.size != image.size:
        raise ValueError("Exterior and paint mask must both be 160x128.")
    OUT.mkdir(parents=True, exist_ok=True)
    for label, source in (("exterior", image), ("paintmask", mask)):
        bg = checker(source.size)
        bg.alpha_composite(source)
        bg.convert("RGB").save(OUT / f"ShedExpanded_{label}_1x.png")
        bg.resize((800, 640), Image.Resampling.NEAREST).convert("RGB").save(OUT / f"ShedExpanded_{label}_5x.png")
    print("Generated exterior and paint-mask previews at 1x and 5x.")

if __name__ == "__main__":
    main()
