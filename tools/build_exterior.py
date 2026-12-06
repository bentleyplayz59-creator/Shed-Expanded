from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reference" / "decoded assets" / "Big Shed.png"
OUTPUT = ROOT / "src" / "content" / "ShedExpanded.png"

if not SOURCE.is_file():
    raise FileNotFoundError(f"Missing reference exterior: {SOURCE}")

image = Image.open(SOURCE).convert("RGBA")
base = image.crop((0, 0, 112, 128))
if base.size != (112, 128):
    raise ValueError(f"Unexpected source dimensions: {base.size}")

expanded = Image.new("RGBA", (144, 128), (0, 0, 0, 0))
expanded.paste(base, (16, 0))
left = base.crop((0, 0, 16, 128)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
right = base.crop((96, 0, 112, 128)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
expanded.paste(left, (0, 0))
expanded.paste(right, (128, 0))
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
expanded.save(OUTPUT)
print(f"Generated {OUTPUT} ({expanded.width}x{expanded.height})")
