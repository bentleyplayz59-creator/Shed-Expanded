from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "preview"

def checker(size):
    bg = Image.new("RGBA", size, (224, 224, 224, 255))
    draw = ImageDraw.Draw(bg)
    for y in range(0, size[1], 8):
        for x in range(0, size[0], 8):
            if (x // 8 + y // 8) % 2:
                draw.rectangle((x, y, x + 7, y + 7), fill=(190, 190, 190, 255))
    return bg

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for tier in ("ShedExpanded", "ShedExpandedPlus"):
        for label in ("exterior", "paintmask"):
            path = ROOT / f"src/content/{tier}{'_PaintMask' if label == 'paintmask' else ''}.png"
            if not path.is_file():
                raise FileNotFoundError(path)
            image = Image.open(path).convert("RGBA")
            bg = checker(image.size)
            bg.alpha_composite(image)
            bg.convert("RGB").save(OUT / f"{tier}_{label}_1x.png")
            bg.resize((image.width * 5, image.height * 5), Image.Resampling.NEAREST).convert("RGB").save(OUT / f"{tier}_{label}_5x.png")
    print("Generated both exterior tiers and paint-mask previews at 1x and 5x.")

if __name__ == "__main__":
    main()
