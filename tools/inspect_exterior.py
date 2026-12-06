from pathlib import Path
from PIL import Image
import hashlib

ROOT = Path(__file__).resolve().parents[1]
TIERS = {"ShedExpanded": (144, 165), "ShedExpandedPlus": (160, 183)}
GROUPS = {"walls": (255, 0, 0), "roof": (0, 255, 0), "trim": (0, 0, 255)}

def fail(message):
    print(f"::error title=Exterior validation::{message}", flush=True)
    raise AssertionError(message)

def main():
    for tier, expected_size in TIERS.items():
        image_path = ROOT / f"src/content/{tier}.png"
        mask_path = ROOT / f"src/content/{tier}_PaintMask.png"
        if not image_path.is_file() or not mask_path.is_file():
            fail(f"{tier}: exterior or paint mask is missing.")
        image = Image.open(image_path).convert("RGBA")
        mask = Image.open(mask_path).convert("RGBA")
        if image.size != expected_size or mask.size != expected_size:
            fail(f"{tier}: expected proportion-correct {expected_size} images; got {image.size} and {mask.size}.")
        ratio = image.width / image.height
        if abs(ratio - (112 / 128)) > 0.003:
            fail(f"{tier}: exterior aspect ratio changed from vanilla: {ratio:.5f}.")
        image_pixels, mask_pixels = list(image.getdata()), list(mask.getdata())
        visible, bounds = sum(pixel[3] > 0 for pixel in image_pixels), image.getchannel("A").getbbox()
        if visible < 5000 or not bounds or bounds[2] - bounds[0] < 100 or bounds[3] - bounds[1] < 100:
            fail(f"{tier}: unexpected exterior coverage/bounds: visible={visible}, bounds={bounds}.")
        counts = {name: sum(pixel == (*color, 255) for pixel in mask_pixels) for name, color in GROUPS.items()}
        if any(value < 40 for value in counts.values()):
            fail(f"{tier}: missing exact opaque paint group: {counts}.")
        allowed = set(GROUPS.values())
        for index, (base, paint) in enumerate(zip(image_pixels, mask_pixels)):
            if paint[:3] in allowed and paint[3] != 255:
                fail(f"{tier}: paint marker isn't fully opaque at pixel {index}: {paint}.")
            if paint[3] and base[3] == 0:
                fail(f"{tier}: paint mask extends outside exterior at pixel {index}.")
            if paint[3] and paint[:3] != base[:3] and paint[:3] not in allowed:
                fail(f"{tier}: invalid paint marker at pixel {index}: {paint}.")
        print(f"PASS: {tier} {image.size}; ratio={ratio:.5f}; visible={visible}; bounds={bounds}; SHA256={hashlib.sha256(image_path.read_bytes()).hexdigest()}; markers={counts}.")

if __name__ == "__main__":
    main()
