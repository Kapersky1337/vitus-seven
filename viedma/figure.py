"""Build tracks.svg offline from the Viedma profile and projected ATL03 locations."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

import numpy as np
from pyproj import Transformer

here = Path(__file__).resolve().parent
with (here / "pairs.csv").open() as stream:
    pairs = list(csv.DictReader(stream))
with np.load(here.parent / "worldtest/tiles/RGI60-17.05076.npz") as tile:
    epsg, x0, y0, _ = map(int, tile["cfg"])
    bed = tile["w"].astype(float) - tile["t"]
project = Transformer.from_crs(4326, epsg, always_xy=True)
profile = [p for p in pairs if p["day"] == "2022-05-20" and p["beam"] == "gt1l"
           and p["id"] in [f"R{r}C353" for r in range(497, 501)]]
profile.sort(key=lambda p: p["id"])
laser = np.array([float(p["laser_m"]) for p in profile])
model = np.array([float(p["bed_m"]) for p in profile])
np.testing.assert_allclose(model, bed[28:32, 34], atol=.0001)
if profile[0]["n"] != "198":
    raise ValueError("Check the inventory count against the updated profile")

ink, teal, red = "#123850", "#00796f", "#a9371b"
paper, slate, rule, blush = "#fcfbf7", "#506775", "#cfd9d9", "#f6d9c9"
title = f"The mapped bed drops {model[0]-model[1]:.0f} m. The laser rises {laser[1]-laser[0]:.2f} m."
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 610" role="img" aria-labelledby="title desc">',
       f'<title id="title">Viedma, Argentina. {title}</title>',
       '<desc id="desc">In column 353, from row 497 to 498, the bed falls from 414.28 to 241.87 metres. '
       'The May 2022 laser medians are 267.10 and 267.12 metres. The May 2026 beams pass farther west. '
       'This is an exploratory comparison. In row 497, 113 of 198 photons lie outside the historic glacier outline.</desc>',
       '<rect width="1120" height="610" rx="12" fill="#fcfbf7"/>',
       '<g font-family="Arial,Helvetica,sans-serif">']


def label(x, y, text, size=16, color=ink, weight=400, anchor="start"):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
               f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(text))}</text>')


def path(points, color, width=1, dash="none"):
    d = " L".join(f"{x:.2f},{y:.2f}" for x, y in points)
    svg.append(f'<path d="M{d}" fill="none" stroke="{color}" stroke-width="{width}" '
               f'stroke-linejoin="round" stroke-dasharray="{dash}"/>')


def box(x, y, w, h, fill, stroke="none", width=1):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" '
               f'stroke="{stroke}" stroke-width="{width}"/>')


label(48, 42, "VIEDMA GLACIER   /   ARGENTINA", 16, teal, 700)
label(1072, 42, "ZEEL PATEL", 16, slate, 600, "end")
label(48, 89, title, 36, ink, 700)
label(48, 131, "20 May 2022   ·   gt1l   ·   Column 353", 20, ink, 700)
label(48, 159, "Height above the WGS84 ellipsoid (m)", 17, slate)
label(724, 131, "Laser tracks on the 100 m grid", 20, ink, 700)
path([(724, 154), (751, 154)], teal, 4)
label(759, 159, "2022", 16, teal, 600)
path([(818, 154), (846, 154)], ink, 3.5, "7 4")
label(854, 159, "2026", 16, ink, 600)
label(1072, 159, "North ↑", 16, slate, 500, "end")

# Native grid rows double as the profile's horizontal axis.
left, step = 98, 137
right = left + 4 * step
height = lambda h: 459 - (h - 100) * .74
for h in (100, 200, 300, 400):
    y = height(h)
    if h == 200:
        path([(left, y), (left + step * 2, y)], rule)
        path([(left + step * 3, y), (right, y)], rule)
    else:
        path([(left, y), (right, y)], rule)
    label(left - 15, y + 6, h, 16, slate, 400, "end")
for i in range(4):
    x = left + i * step
    path([(x, 201), (x, 459)], rule, 1, "3 5")
    label(x + step / 2, 487, f"R{497 + i}", 16, slate, 600, "middle")
for values, color in [(model, red), (laser, teal)]:
    points = [(left + (i + side) * step, height(v))
              for i, v in enumerate(values) for side in (0, 1)]
    path(points, color, 4)
    for i, v in enumerate(values):
        x, y = left + (i + .5) * step, height(v)
        if color == red or i < 2:
            offset = 21 if color == red and i in (1, 2) else -12
            label(x, y + offset, f"{v:.2f}", 17, color, 700, "middle")
label(right - 4, height(laser[-1]) - 12, "ICESat-2 median", 17, teal, 700, "end")
label(right - 4, height(model[-1]) - 38, "IceBoost bed", 17, red, 700, "end")
label(48, 520, f"At R497, the mapped bed sits {model[0] - laser[0]:.2f} m above the laser median.", 16, slate)
path([(679, 115), (679, 519)], rule)

# Grid cells are shaded only when a displayed beam has a gap above 50 m.
gx, gy, cell = 773, 196, 74
for j in range(4):
    label(gx + (j + .5) * cell, gy - 10, f"C{351+j}", 16, ink, 600, "middle")
    label(gx - 12, gy + (j + .5) * cell + 5, f"R{497+j}", 16, ink, 600, "end")
    for i in range(4):
        hits = [p for p in pairs if p["id"] == f"R{497+i}C{351+j}" and float(p["gap_m"]) > 50]
        box(gx + j * cell, gy + i * cell, cell, cell, blush if hits else paper, "#9fb0b6")
for name in ("2026-05-23-gt3l", "2026-05-23-gt3r", "2022-05-20-gt1l"):
    with np.load(here / f"{name}.npz") as data:
        lat, lon, h = data["photons"].T
    xx, yy = project.transform(lon, lat)
    x = (xx - x0) / 100 + 319 - 351
    y = (y0 - yy) / 100 + 469 - 497
    indices = np.flatnonzero((x >= 0) & (x < 4) & (y >= 0) & (y < 4))
    indices = indices[np.argsort(y[indices])]
    # Retain endpoints and every tenth photon for a compact track line.
    keep = np.r_[indices[::10], indices[-1]]
    points = [(gx + cell * x[k], gy + cell * y[k]) for k in keep]
    if name.startswith("2022"):
        path(points, teal, 4)
    else:
        path(points, ink, 3.5, "7 4")
box(724, 506, 16, 16, blush, red)
label(751, 520, "Bed >50 m above a laser median", 16, ink)
path([(48, 539), (1072, 539)], rule)
label(48, 565, "This exploratory test flags gaps over 50 m without Alaska’s photon count or spread filters.", 17, ink, 600)
# Independent inventory overlay. The historic polygon is not encoded in the bed tile.
label(48, 590, "In R497C353, 113 of the 198 photons from 2022 fell outside the historic glacier outline.", 17, slate)
svg.append("</g></svg>")
(here / "tracks.svg").write_text("\n".join(svg) + "\n", encoding="utf-8")
