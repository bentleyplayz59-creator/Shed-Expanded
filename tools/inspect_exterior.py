from pathlib import Path
from PIL import Image
import hashlib

ROOT = Path(__file__).resolve().parents[1]
IMAGE = ROOT / "src/content/ShedExpanded.png"
MASK = ROOT / "src/content/ShedExpanded_PaintMask.png"
GROUPS = {"walls": (255, 0, 0), "roof": (0, 255, 0), "trim": (0, 0, 255)}

def main():
    if not IMAGE.is_file() or not MASK.is_file():
        raise AssertionError("Exterior or paint mask is missing.")
    im = Image.open(IMAGE).convert("RGBA")
    ma = Image.open(MASK).convert("RGBA")
    if im.size != (160, 128) or ma.size != im.size:
        raise AssertionError(f"Expected matching 160x128 images; got {im.size} and {ma.size}.")
    ip, mp = list(im.getdata()), list(ma.getdata())
    visible = sum(p[3] > 0 for p in ip)
    bounds = im.getchannel("A").getbbox()
    # Preserve the vanilla Big Shed's transparent canvas padding after scaling.
    # Validate that the artwork remains substantial without requiring it to touch
    # the canvas edges; the original sprite intentionally has transparent margins.
    if visible < 5000 or not bounds or bounds[0] > 12 or bounds[1] > 5 or bounds[2] < 145 or bounds[3] < 124:
        raise AssertionError(f"Unexpected exterior coverage/bounds: {visible}, {bounds}.")
    counts = {name: sum(p[3] > 0 and p[:3] == color for p in mp) for name, color in GROUPS.items()}
    if any(value < 40 for value in counts.values()):
        raise AssertionError(f"Missing/undersized paint group: {counts}.")
    allowed = set(GROUPS.values())
    for index, (base, paint) in enumerate(zip(ip, mp)):
        if paint[3] and (base[3] == 0 or paint[:3] not in allowed):
            raise AssertionError(f"Invalid mask pixel {index}: {paint}.")
    print(f"Exterior {im.size}; visible={visible}; bounds={bounds}; SHA256={hashlib.sha256(IMAGE.read_bytes()).hexdigest()}")
    print(f"Paint-mask pixel counts: {counts}")
    print("PASS: exterior and all three paint channels validated.")

if __name__ == "__main__":
    main()
