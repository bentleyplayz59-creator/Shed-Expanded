from pathlib import Path
import shutil
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "reference repo" / "reference-assets"
SOURCE = SOURCE_DIR / "Maps_Shed2.tmx"
OUT = ROOT / "src" / "content" / "Maps"
TIERS = (
    ("BentleyPlayz_ExpandedShed.tmx", 23, 20, 21, 15),
    ("BentleyPlayz_ExpandedShedPlus.tmx", 27, 23, 25, 18),
)
TILE_SHEETS = {
    "townInterior.png": ".._.._.._.._.._.._.._.._Maps_townInterior.png",
    "walls_and_floors.png": ".._.._.._.._.._.._.._.._Maps_walls_and_floors.png",
}

def expand_map(filename, target_width, target_height, interior_width, interior_height):
    tree = ET.parse(SOURCE)
    root = tree.getroot()
    source_width, source_height = int(root.attrib["width"]), int(root.attrib["height"])
    if (source_width, source_height) != (19, 17):
        raise ValueError(f"Expected vanilla Big Shed map 19x17, got {source_width}x{source_height}")
    right_growth, vertical_growth = target_width - source_width, target_height - source_height
    if right_growth < 0 or vertical_growth < 0:
        raise ValueError("Target map can't be smaller than the vanilla source map.")
    root.set("width", str(target_width))
    root.set("height", str(target_height))
    warp = root.find("./properties/property[@name='Warp']")
    if warp is None:
        raise ValueError("Vanilla Big Shed map has no Warp property.")
    # Keep existing coordinates fixed so furniture and machines survive upgrades.
    # New floor space is appended to the right and below the original interior.
    warp.set("value", f"9 {target_height} Farm 21 22")
    layers = root.findall("layer")
    if len(layers) != 3:
        raise ValueError(f"Expected 3 vanilla tile layers, got {len(layers)}.")
    for layer in layers:
        data = layer.find("data")
        if data is None:
            raise ValueError(f"Layer {layer.attrib.get('name')} has no tile data.")
        tiles = [int(tile.attrib.get("gid", "0")) for tile in data.findall("tile")]
        if len(tiles) != source_width * source_height:
            raise ValueError(f"Layer {layer.attrib.get('name')} has an invalid tile count.")
        rows = [tiles[y * source_width:(y + 1) * source_width] for y in range(source_height)]
        def expand_row(row):
            # Preserve the vanilla Front layer's two-tile bottom-right corner.
            # Insert new straight-edge tiles before both corner tiles, rather
            # than leaving the first corner inside the expanded section.
            if row[-1] != 0 and row[-2] != 0 and row[-3] != row[-2]:
                return row[:-2] + [row[-3]] * right_growth + row[-2:]
            return row[:-1] + [row[-2]] * right_growth + [row[-1]]

        widened = [expand_row(row) for row in rows]
        insert_at = source_height - 2
        floor_row = widened[insert_at - 1][:]
        widened[insert_at:insert_at] = [floor_row[:] for _ in range(vertical_growth)]
        data.clear()
        for gid in (value for row in widened for value in row):
            ET.SubElement(data, "tile", {"gid": str(gid)})
        layer.set("width", str(target_width))
        layer.set("height", str(target_height))
    # Give each map self-contained, package-local tilesheet references.
    # SMAPI resolves these relative to the TMX file; parent-relative vanilla
    # paths become encoded asset names and fail for mod-owned maps.
    for image in root.findall(".//tileset/image"):
        source_name = image.attrib.get("source", "").replace("\\", "/").rsplit("/", 1)[-1]
        if "townInterior" in source_name:
            image.set("source", "townInterior.png")
        elif "walls_and_floors" in source_name:
            image.set("source", "walls_and_floors.png")
        else:
            raise ValueError(f"{filename}: unexpected tilesheet source {image.attrib.get('source')!r}")
    OUT.mkdir(parents=True, exist_ok=True)
    tree.write(OUT / filename, encoding="utf-8", xml_declaration=True)
    if target_width - 2 != interior_width or target_height - 5 != interior_height:
        raise AssertionError(f"{filename}: map doesn't yield the advertised usable interior.")
    print(f"Generated {filename}: {interior_width}x{interior_height} ({interior_width * interior_height} tiles).")

def main():
    if not SOURCE.is_file():
        raise FileNotFoundError(f"Required vanilla Big Shed map is missing: {SOURCE}")
    OUT.mkdir(parents=True, exist_ok=True)
    for packaged_name, source_name in TILE_SHEETS.items():
        source = SOURCE_DIR / source_name
        if not source.is_file():
            raise FileNotFoundError(f"Required vanilla tilesheet is missing: {source}")
        shutil.copy2(source, OUT / packaged_name)
    for filename, width, height, interior_width, interior_height in TIERS:
        expand_map(filename, width, height, interior_width, interior_height)

if __name__ == "__main__":
    main()
