from pathlib import Path
from PIL import Image
import hashlib

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reference" / "decoded assets" / "Big Shed.png"
OUTPUT = ROOT / "src" / "content" / "ShedExpanded.png"
CHARS = " .:-=+*#%@"

def annotation(title, body):
    body = str(body).replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    print(f"::notice title={title}::{body}")

def error(message):
    message = str(message).replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    print(f"::error title=Shed exterior inspection::{message}")
    raise AssertionError(message)

def main():
    if not SOURCE.is_file(): error(f"Missing source image: {SOURCE}")
    if not OUTPUT.is_file(): error(f"Missing generated image: {OUTPUT}")
    source = Image.open(SOURCE).convert("RGBA")
    image = Image.open(OUTPUT).convert("RGBA")
    if source.width < 112 or source.height < 128: error(f"Reference source too small: {source.size}")
    if image.size != (144, 128): error(f"Expected 144x128, got {image.size}")
    bounds = image.getchannel("A").getbbox()
    if bounds is None: error("Generated image is fully transparent")
    pixels = list(image.getdata())
    visible = sum(p[3] > 0 for p in pixels)
    if visible < 1000: error(f"Only {visible} visible pixels; expected at least 1000")
    vanilla = source.crop((0, 0, 112, 128))
    vanilla_extended = Image.new("RGBA", (144, 128), (0, 0, 0, 0))
    vanilla_extended.paste(vanilla, (16, 0))
    if image.tobytes() == vanilla_extended.tobytes():
        error("Generated image contains only the vanilla facade; expansion strips are missing")
    annotation("Exterior dimensions", f"{image.width}x{image.height}; expected 144x128")
    annotation("Exterior alpha bounds", f"{bounds}; {visible} visible pixels")
    annotation("Exterior palette", f"{len(set(pixels))} distinct RGBA colors")
    annotation("Exterior SHA-256", hashlib.sha256(OUTPUT.read_bytes()).hexdigest())
    thumb = image.resize((36, 32), Image.Resampling.NEAREST).convert("RGB")
    palette = sorted(set(thumb.getdata()))
    if not palette: error("Could not produce annotation palette")
    mapping = {color: CHARS[min(9, i * 9 // max(1, len(palette) - 1))] for i, color in enumerate(palette)}
    legend = " ".join(f"{mapping[c]}={c[0]:02X}{c[1]:02X}{c[2]:02X}" for c in palette)
    rows = ["".join(mapping[thumb.getpixel((x, y))] for x in range(36)) for y in range(32)]
    annotations = {"SHED_EXPANDED_LEGEND": legend, "SHED_EXPANDED_ROWS": "\n".join(rows)}
    if set(annotations) != {"SHED_EXPANDED_LEGEND", "SHED_EXPANDED_ROWS"}: error("Required annotation labels missing")
    if len(rows) != 32 or any(len(row) != 36 for row in rows): error("ASCII annotation grid must be 36x32")
    for title, body in annotations.items(): annotation(title, body)
    print("PASS: exterior checks and annotation checks completed.")

if __name__ == "__main__":
    main()
