from pathlib import Path
from PIL import Image, ImageDraw
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src" / "content" / "ShedExpanded.png"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "preview"
if not OUT.is_absolute(): OUT = ROOT / OUT

def main():
    if not SOURCE.is_file(): raise FileNotFoundError(f"Missing generated image: {SOURCE}")
    image = Image.open(SOURCE).convert("RGBA")
    if image.size != (144, 128): raise ValueError(f"Expected 144x128, got {image.size}")
    OUT.mkdir(parents=True, exist_ok=True)
    background = Image.new("RGBA", image.size, (220, 220, 220, 255))
    draw = ImageDraw.Draw(background)
    for y in range(0, 128, 8):
        for x in range(0, 144, 8):
            if (x // 8 + y // 8) % 2: draw.rectangle((x, y, x + 7, y + 7), fill=(180, 180, 180, 255))
    background.alpha_composite(image)
    one = OUT / "ShedExpanded_1x.png"
    five = OUT / "ShedExpanded_preview_5x.png"
    background.convert("RGB").save(one)
    background.resize((720, 640), Image.Resampling.NEAREST).convert("RGB").save(five)
    thumb = image.resize((36, 32), Image.Resampling.NEAREST)
    rows = ["".join("." if thumb.getpixel((x, y))[3] == 0 else "#" for x in range(36)) for y in range(32)]
    report = OUT / "annotations.txt"
    report.write_text("SHED_EXPANDED_ALPHA_MAP\n" + "\n".join(rows) + "\n", encoding="utf-8")
    check = report.read_text(encoding="utf-8")
    if "SHED_EXPANDED_ALPHA_MAP" not in check or len(rows) != 32 or any(len(row) != 36 for row in rows):
        raise ValueError("Preview annotation report failed validation")
    print(f"::notice title=Preview 1x::{one} (144x128)")
    print(f"::notice title=Preview 5x::{five} (720x640)")
    print("::notice title=Preview annotations::Validated 32 rows x 36 columns")
    print(check)
    print("PASS: preview images and annotation report generated.")

if __name__ == "__main__":
    main()
