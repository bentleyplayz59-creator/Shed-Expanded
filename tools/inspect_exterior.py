from pathlib import Path
from PIL import Image
import hashlib
ROOT=Path(__file__).resolve().parents[1]; IMAGE=ROOT/"src/content/ShedExpanded.png"; MASK=ROOT/"src/content/ShedExpanded_PaintMask.png"
GROUPS={"walls":(255,0,0),"roof":(0,255,0),"trim":(0,0,255)}
def main():
 if not IMAGE.is_file() or not MASK.is_file(): raise AssertionError("Exterior or paint mask is missing.")
 im=Image.open(IMAGE).convert("RGBA"); ma=Image.open(MASK).convert("RGBA")
 if im.size!=(144,128) or ma.size!=im.size: raise AssertionError(f"Expected matching 144x128 images; got {im.size} and {ma.size}.")
 ip=list(im.getdata()); mp=list(ma.getdata()); visible=sum(p[3]>0 for p in ip); bounds=im.getchannel("A").getbbox()
 if visible<5000 or not bounds or bounds[0]>5 or bounds[1]>5 or bounds[2]<140 or bounds[3]<124: raise AssertionError(f"Unexpected exterior coverage/bounds: {visible}, {bounds}.")
 counts={n:sum(p[3]>0 and p[:3]==c for p in mp) for n,c in GROUPS.items()}
 if any(v<40 for v in counts.values()): raise AssertionError(f"Missing/undersized paint group: {counts}.")
 for i,(base,paint) in enumerate(zip(ip,mp)):
  if paint[3] and (base[3]==0 or paint[:3] not in GROUPS.values()): raise AssertionError(f"Invalid mask pixel {i}: {paint}.")
 print(f"Exterior {im.size}; visible={visible}; bounds={bounds}; SHA256={hashlib.sha256(IMAGE.read_bytes()).hexdigest()}")
 print(f"Paint-mask pixel counts: {counts}")
 print("PASS: exterior and all three paint channels validated.")
if __name__=="__main__": main()
