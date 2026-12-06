from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"src"/"content"; OUT.mkdir(parents=True,exist_ok=True)
S=(144,128); im=Image.new("RGBA",S,(0,0,0,0)); ma=Image.new("RGBA",S,(0,0,0,0)); d=ImageDraw.Draw(im); m=ImageDraw.Draw(ma)
ink=(55,34,28,255); rd=(91,35,29,255); rm=(133,48,37,255); rl=(173,68,48,255); rh=(205,91,57,255)
wd=(91,53,34,255); w=(155,91,48,255); wl=(190,126,68,255); wh=(218,158,91,255)
sd=(83,76,65,255); st=(126,116,95,255); sl=(164,151,121,255); gd=(48,77,83,255); g=(88,139,145,255); gh=(145,190,184,255)
# One continuous 9-tile facade; no mirrored or repeated shed sections.
d.rectangle((10,57,133,116),fill=wd,outline=ink,width=2); m.rectangle((12,59,131,114),fill=(255,0,0,255)); d.rectangle((14,61,129,112),fill=w)
for y in (68,81,94,107): d.line((15,y,128,y),fill=wl); d.line((15,y+2,128,y+2),fill=wd)
for x in (19,47,97,125):
 d.rectangle((x,60,x+4,112),fill=wd); d.line((x+1,62,x+1,109),fill=wh); m.rectangle((x,60,x+4,112),fill=(0,0,255,255))
# Single broad gable and uninterrupted roof plane.
roof=[(4,63),(14,43),(31,27),(52,14),(69,5),(75,3),(81,5),(102,14),(123,27),(140,43),(144,62),(136,75),(8,75)]
d.polygon(roof,fill=rd,outline=ink); m.polygon(roof,fill=(0,255,0,255))
d.polygon([(9,61),(19,44),(35,30),(55,18),(72,8),(89,18),(109,30),(125,44),(135,61),(131,69),(13,69)],fill=rm)
for row,y in enumerate((19,29,39,49,59)):
 left=18-row*2; right=126+row*2; d.line((left,y,right,y),fill=rd,width=2)
 for x in range(left+(0 if row%2==0 else 6),right,13):
  d.line((x,y-7,x,y+1),fill=rl if (x//13)%3 else rh,width=2); d.point((x+2,y-3),fill=rh)
d.line((72,7,72,13),fill=rh,width=2); d.line((13,62,131,62),fill=rl,width=2)
d.line((8,70,136,70),fill=ink,width=3); d.line((11,67,133,67),fill=rh,width=2)
d.rectangle((8,70,136,76),fill=wd,outline=ink); d.line((10,71,134,71),fill=wh,width=2); m.rectangle((8,70,136,76),fill=(0,0,255,255))
# Symmetrical windows.
for x in (29,101):
 d.rectangle((x-2,76,x+14,99),fill=ink); d.rectangle((x,78,x+12,96),fill=gd); d.rectangle((x+2,80,x+10,94),fill=g)
 d.rectangle((x+2,80,x+4,84),fill=gh); d.line((x+6,78,x+6,96),fill=wh,width=2); d.line((x,87,x+12,87),fill=wh,width=2)
 d.rectangle((x-3,75,x+15,78),fill=wh); d.rectangle((x-3,97,x+15,100),fill=wd)
 m.rectangle((x-3,75,x+15,78),fill=(0,0,255,255)); m.rectangle((x-3,97,x+15,100),fill=(0,0,255,255))
 m.rectangle((x-2,76,x,99),fill=(0,0,255,255)); m.rectangle((x+13,76,x+14,99),fill=(0,0,255,255))
# Center entrance and transom.
d.rectangle((61,75,83,119),fill=ink); d.rectangle((64,78,80,118),fill=wd); d.rectangle((66,80,78,116),fill=w)
d.rectangle((68,82,76,91),fill=gd); d.rectangle((69,83,75,90),fill=g); d.point((70,84),fill=gh)
d.line((72,92,72,114),fill=wd); d.rectangle((75,99,77,102),fill=(226,190,95,255))
d.rectangle((62,75,82,79),fill=wh); d.rectangle((62,115,82,119),fill=wd); m.rectangle((61,75,83,119),fill=(0,0,255,255))
d.rectangle((64,54,80,64),fill=ink,outline=wh); d.rectangle((66,56,78,62),fill=(205,157,83,255))
d.line((68,58,76,58),fill=wd); d.line((68,60,74,60),fill=wd)
# Stone base is intentionally outside paint groups.
d.rectangle((11,113,133,123),fill=sd,outline=ink)
for x in range(13,132,12): d.rectangle((x,115,x+9,121),fill=st); d.line((x+1,116,x+7,116),fill=sl)
for x in (9,129): d.rectangle((x,108,x+6,122),fill=sd,outline=ink); d.point((x+2,111),fill=sl)
d.line((16,125,128,125),fill=(55,42,35,180))
im.save(OUT/"ShedExpanded.png"); ma.save(OUT/"ShedExpanded_PaintMask.png")
print("Generated continuous 144x128 exterior and matching paint mask.")
