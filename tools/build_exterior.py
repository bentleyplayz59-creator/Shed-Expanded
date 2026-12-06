from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reference" / "decoded assets"
OUT = ROOT / "src" / "content"
OUT.mkdir(parents=True, exist_ok=True)
TARGET_SIZE = (160, 128)
SOURCE_SIZE = (128, 128)

def extend_vanilla_sprite(source_name: str, output_name: str) -> None:
    source_path = SOURCE / source_name
    if not source_path.is_file():
        raise FileNotFoundError(f"Required vanilla reference asset is missing: {source_path}")
    with Image.open(source_path) as source:
        image = source.convert("RGBA")
        if image.size != SOURCE_SIZE:
            raise ValueError(f"{source_name} must be {SOURCE_SIZE}, got {image.size}")
        # Vanilla Big Shed is 7 tiles wide (112 used pixels) on a 128px canvas.
        # The 9-tile version uses 144 artwork pixels plus the original 16px pad.
        # Apply the same nearest-neighbour transform to the matching paint mask.
        extended = image.resize(TARGET_SIZE, Image.Resampling.NEAREST)
        extended.save(OUT / output_name, optimize=True)
        print(f"Extended vanilla {source_name}: {image.size} -> {extended.size}")

extend_vanilla_sprite("Big Shed.png", "ShedExpanded.png")
extend_vanilla_sprite("Big Shed_PaintMask.png", "ShedExpanded_PaintMask.png")
print("Generated matching 9-tile vanilla Big Shed exterior and paint mask.")
