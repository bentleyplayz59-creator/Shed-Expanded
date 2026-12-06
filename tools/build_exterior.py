from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reference" / "decoded assets"
OUT = ROOT / "src" / "content"
OUT.mkdir(parents=True, exist_ok=True)
SOURCE_SIZE = (128, 128)
TIERS = {"ShedExpanded": (160, 128), "ShedExpandedPlus": (176, 144)}
PAINT_MARKERS = {(255, 0, 0), (0, 255, 0), (0, 0, 255)}

def normalize_paint_mask(image):
    mask = image.convert("RGBA")
    pixels = list(mask.getdata())
    mask.putdata([(*pixel[:3], 255) if pixel[:3] in PAINT_MARKERS else pixel for pixel in pixels])
    return mask

def generate_tier(source_name, output_name, target_size):
    source_path = SOURCE / source_name
    if not source_path.is_file():
        raise FileNotFoundError(f"Required vanilla reference asset is missing: {source_path}")
    with Image.open(source_path) as source:
        image = source.convert("RGBA")
        if image.size != SOURCE_SIZE:
            raise ValueError(f"{source_name} must be {SOURCE_SIZE}, got {image.size}")
        extended = image.resize(target_size, Image.Resampling.NEAREST)
        if output_name.endswith("_PaintMask.png"):
            extended = normalize_paint_mask(extended)
        extended.save(OUT / output_name, optimize=True)
        print(f"Generated {output_name}: {image.size} -> {extended.size}")

for tier, size in TIERS.items():
    generate_tier("Big Shed.png", f"{tier}.png", size)
    generate_tier("Big Shed_PaintMask.png", f"{tier}_PaintMask.png", size)

print("Generated both Big Shed exterior tiers and matching paint masks.")
