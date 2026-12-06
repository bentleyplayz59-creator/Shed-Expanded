from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reference" / "decoded assets"
OUT = ROOT / "src" / "content"
OUT.mkdir(parents=True, exist_ok=True)

TARGET_SIZE = (144, 128)

def extend_vanilla_sprite(source_name: str, output_name: str) -> None:
    source_path = SOURCE / source_name
    if not source_path.is_file():
        raise FileNotFoundError(f"Required vanilla reference asset is missing: {source_path}")

    with Image.open(source_path) as source:
        image = source.convert("RGBA")
        if image.size != (112, 128):
            raise ValueError(f"{source_name} must be the decoded vanilla Big Shed size (112x128), got {image.size}")

        # Preserve the vanilla pixel art and vertical proportions, extending it
        # horizontally to the custom building's 9-tile width.
        extended = image.resize(TARGET_SIZE, Image.Resampling.NEAREST)
        extended.save(OUT / output_name, optimize=True)
        print(f"Extended vanilla {source_name}: {image.size} -> {extended.size}")

extend_vanilla_sprite("Big Shed.png", "ShedExpanded.png")
extend_vanilla_sprite("Big Shed_PaintMask.png", "ShedExpanded_PaintMask.png")
print("Generated the expanded vanilla Big Shed texture and its matching original paint mask.")
