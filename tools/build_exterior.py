from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reference" / "decoded assets"
OUT = ROOT / "src" / "content"
OUT.mkdir(parents=True, exist_ok=True)

# The vanilla Big Shed texture is 112x128 (7x8 tiles). Keep its
# proportions when widening it to the custom building footprints.
TIERS = {
    "ShedExpanded": (144, 165),       # 9 tiles wide; proportional height
    "ShedExpandedPlus": (160, 183),   # 10 tiles wide; proportional height
}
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
        if image.size != (128, 128):
            raise ValueError(f"{source_name} must be 128x128, got {image.size}")
        # XNB metadata marks only the left 112x128 pixels as used. Remove
        # the unused transparent padding before proportional scaling.
        image = image.crop((0, 0, 112, 128))
        # Both axes use the same scale (within one rounding pixel), avoiding
        # the visibly compressed roof/building produced by square resizing.
        expected_height = round(target_size[0] * image.height / image.width)
        if target_size[1] != expected_height:
            raise ValueError(f"{output_name}: target {target_size} distorts source aspect; expected height {expected_height}")
        extended = image.resize(target_size, Image.Resampling.NEAREST)
        if output_name.endswith("_PaintMask.png"):
            extended = normalize_paint_mask(extended)
        extended.save(OUT / output_name, optimize=True)
        print(f"Generated {output_name}: {image.size} -> {extended.size}")

for tier, size in TIERS.items():
    generate_tier("Big Shed.png", f"{tier}.png", size)
    generate_tier("Big Shed_PaintMask.png", f"{tier}_PaintMask.png", size)

print("Generated both proportion-correct exterior tiers and matching paint masks.")
