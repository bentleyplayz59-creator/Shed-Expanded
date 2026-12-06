from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
MAPS = {
    "BentleyPlayz_ExpandedShed.tmx": (23, 20, 21, 15),
    "BentleyPlayz_ExpandedShedPlus.tmx": (27, 23, 25, 18),
}
TILE_SHEETS = (
    ".._.._.._.._.._.._.._.._Maps_townInterior.png",
    ".._.._.._.._.._.._.._.._Maps_walls_and_floors.png",
)

def fail(message):
    print(f"::error title=Interior map validation::{message}", flush=True)
    raise AssertionError(message)

def main():
    map_dir = ROOT / "src" / "content" / "Maps"
    for filename in TILE_SHEETS:
        if not (map_dir / filename).is_file():
            fail(f"Missing map tilesheet: {filename}")
    for filename, expected in MAPS.items():
        path = map_dir / filename
        if not path.is_file():
            fail(f"Missing generated map: {path}")
        root = ET.parse(path).getroot()
        width, height = int(root.attrib["width"]), int(root.attrib["height"])
        if (width, height) != expected[:2]:
            fail(f"{filename}: expected map {expected[:2]}, got {(width, height)}.")
        warp = root.find("./properties/property[@name='Warp']")
        if warp is None or warp.attrib.get("value", "").split()[:2] != ["9", str(height)]:
            fail(f"{filename}: original doorway warp wasn't preserved.")
        layers = root.findall("layer")
        if len(layers) != 3:
            fail(f"{filename}: expected 3 preserved vanilla layers, got {len(layers)}.")
        for layer in layers:
            if (int(layer.attrib["width"]), int(layer.attrib["height"])) != (width, height):
                fail(f"{filename}: layer {layer.attrib.get('name')} has incorrect dimensions.")
            data = layer.find("data")
            if data is None or len(data.findall("tile")) != width * height:
                fail(f"{filename}: layer {layer.attrib.get('name')} has an invalid tile count.")
        print(f"PASS: {filename}: {expected[2]}x{expected[3]} interior ({expected[2] * expected[3]} tiles).")

if __name__ == "__main__":
    main()
