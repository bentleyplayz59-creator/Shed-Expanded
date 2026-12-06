from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
MAPS = {
    "BentleyPlayz_ExpandedShed.tmx": (23, 20, 21, 15),
    "BentleyPlayz_ExpandedShedPlus.tmx": (27, 23, 25, 18),
}
TILE_SHEETS = ("townInterior.png", "walls_and_floors.png")
CORNER_TILES = [2343, 2344]
EDGE_TILE = 2342

def fail(message):
    print(f"::error title=Interior map validation::{message}", flush=True)
    raise AssertionError(message)

def main():
    map_dir = ROOT / "src" / "content" / "Maps"
    for filename in TILE_SHEETS:
        if not (map_dir / filename).is_file():
            fail(f"Missing package-local tilesheet: {filename}")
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
        sources = [image.attrib.get("source", "") for image in root.findall(".//tileset/image")]
        if set(sources) != set(TILE_SHEETS):
            fail(f"{filename}: expected only package-local tilesheets {TILE_SHEETS}, got {sources}")
        if any(Path(source).name != source or ".." in source or source.startswith("/") for source in sources):
            fail(f"{filename}: non-local or parent-relative tilesheet reference: {sources}")
        layers = root.findall("layer")
        if len(layers) != 3:
            fail(f"{filename}: expected 3 preserved vanilla layers, got {len(layers)}.")
        front = next((layer for layer in layers if layer.attrib.get("name") == "Front"), None)
        if front is None:
            fail(f"{filename}: missing Front layer.")
        growth = width - 19
        corner_y = 15 + (height - 17)
        front_tiles = [int(tile.attrib.get("gid", "0")) for tile in front.find("data").findall("tile")]
        front_row = front_tiles[corner_y * width:(corner_y + 1) * width]
        if front_row[-2:] != CORNER_TILES:
            fail(f"{filename}: bottom-right corner cap changed: {front_row[-2:]}")
        if front_row[-growth-2:-2] != [EDGE_TILE] * growth:
            fail(f"{filename}: straight bottom edge before corner is malformed: {front_row[-growth-2:-2]}")
        # Newly inserted floor rows must not contain a copy of the decorative
        # corner cap at the right edge.
        inserted_start = 15
        inserted_end = 15 + (height - 17)
        for y in range(inserted_start, inserted_end):
            row = front_tiles[y * width:(y + 1) * width]
            if row[-2:] == CORNER_TILES:
                fail(f"{filename}: decorative corner was duplicated into inserted row {y}.")
        for layer in layers:
            if (int(layer.attrib["width"]), int(layer.attrib["height"])) != (width, height):
                fail(f"{filename}: layer {layer.attrib.get('name')} has incorrect dimensions.")
            data = layer.find("data")
            if data is None or len(data.findall("tile")) != width * height:
                fail(f"{filename}: layer {layer.attrib.get('name')} has an invalid tile count.")
        print(f"PASS: {filename}: {expected[2]}x{expected[3]} interior; clean corner and edge validated.")

if __name__ == "__main__":
    main()
