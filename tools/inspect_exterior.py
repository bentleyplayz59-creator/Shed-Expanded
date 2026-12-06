from pathlib import Path
from PIL import Image
import hashlib

ROOT = Path(__file__).resolve().parents[1]
IMAGE = ROOT / "src/content/ShedExpanded.png"
MASK = ROOT / "src/content/ShedExpanded_PaintMask.png"
GROUPS = {"walls": (255, 0, 0), "roof": (0, 255, 0), "trim": (0, 0, 255)}

def fail(message):
    print(f"::error title=Exterior validation::{message}", flush=True)
    raise AssertionError(message)

def main():
    if not IMAGE.is_file() or not MASK.is_file():
        fail("Exterior or paint mask is missing.")
    im = Image.open(IMAGE).convert("RGBA")
    ma = Image.open(MASK).convert("RGBA")
    if im.size != (160, 128) or ma.size != im.size:
        fail(f"Expected matching 160x128 images; got {im.size} and {ma.size}.")
    ip, mp = list(im.getdata()), list(ma.getdata())
    visible = sum(p[3] > 0 for p in ip)
    bounds = im.getchannel("A").getbbox()
    if visible < 5000 or not bounds or bounds[2] - bounds[0] < 100 or bounds[3] - bounds[1] < 100:
        fail(f"Unexpected exterior coverage/bounds: visible={visible}, bounds={bounds}.")
    counts = {name: sum(p == (*color, 255) for p in mp) for name, color in GROUPS.items()}
    if any(value < 40 for value in counts.values()):
        fail(f"Missing or non-opaque paint group; exact RGBA marker counts: {counts}.")
    allowed = set(GROUPS.values())
    for index, (base, paint) in enumerate(zip(ip, mp)):
        if paint[:3] in allowed and paint[3] != 255:
            fail(f"Paint marker is not fully opaque at pixel {index}: {paint}.")
        if paint[3] and base[3] == 0:
            fail(f"Paint mask extends outside the exterior at pixel {index}: base={base}, mask={paint}.")
        # Vanilla masks retain original pixel colors where no tint is applied.
        # Only changed mask colors may be one of the three exact paint markers.
        if paint[3] and paint[:3] != base[:3] and paint[:3] not in allowed:
            fail(f"Invalid paint marker at pixel {index}: base={base}, mask={paint}.")
    print(f"Exterior {im.size}; visible={visible}; bounds={bounds}; SHA256={hashlib.sha256(IMAGE.read_bytes()).hexdigest()}")
    print(f"Exact opaque paint-mask pixel counts: {counts}")
    print("PASS: exterior coverage, mask bounds, exact opaque paint channels, and unchanged vanilla pixels validated.")

if __name__ == "__main__":
    main()
