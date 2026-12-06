from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reference" / "decoded assets"
OUT = ROOT / "src" / "content"
OUT.mkdir(parents=True, exist_ok=True)
TARGET_SIZE = (160, 128)
SOURCE_SIZE = (128, 128)
PAINT_MARKERS = {(255, 0, 0), (0, 255, 0), (0, 0, 255)}

def normalize_paint_mask(image: Image.Image) -> Image.Image:
    """Make game-recognized paint markers exact opaque RGBA colors."""
    mask = image.convert("RGBA")
    pixels = list(mask.getdata())
    normalized = [
        (*pixel[:3], 255) if pixel[:3] in PAINT_MARKERS else pixel
        for pixel in pixels
    ]
    mask.putdata(normalized)
    return mask

def extend_vanilla_sprite(source_name: str, output_name: str) -> None:
    source_path = SOURCE / source_name
    if not source_path.is_file():
        raise FileNotFoundError(f"Required vanilla reference asset is missing: {source_path}")
    with Image.open(source_path) as source:
        image = source.convert("RGBA")
        if image.size != SOURCE_SIZE:
            raise ValueError(f"{source_name} must be {SOURCE_SIZE}, got {image.size}")
        # Keep the exterior and its paint mask on the same nearest-neighbour transform.
        extended = image.resize(TARGET_SIZE, Image.Resampling.NEAREST)
        if output_name.endswith("_PaintMask.png"):
            extended = normalize_paint_mask(extended)
        extended.save(OUT / output_name, optimize=True)
        print(f"Extended vanilla {source_name}: {image.size} -> {extended.size}")

extend_vanilla_sprite("Big Shed.png", "ShedExpanded.png")
extend_vanilla_sprite("Big Shed_PaintMask.png", "ShedExpanded_PaintMask.png")
print("Generated matching 9-tile vanilla Big Shed exterior and normalized paint mask.")
