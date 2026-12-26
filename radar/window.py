"""Create a two-band crop of the released 100 m grid. No reprojection of its pixels."""
from pathlib import Path
from math import floor,ceil
import rasterio as rio
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds, Window
import numpy as np
from partial import archive

files=['bed_elevation.tif','bed_elevation_2sig.tif']
output=Path(__file__).resolve().parent/'bed-window.tif'
for f in files:
    if not Path(f).exists():
        Path(f).write_bytes(archive().read('raster/'+f))
with rio.open(files[0]) as src, rio.open(files[1]) as sig:
    assert src.crs==sig.crs and src.transform==sig.transform
    box=transform_bounds(32607,src.crs,367500,6671400,374700,6677400)
    tmp=from_bounds(*box,src.transform)
    win=Window(floor(tmp.col_off)-3,floor(tmp.row_off)-3,ceil(tmp.width)+7,ceil(tmp.height)+7)
    arr=np.stack([src.read(1,window=win),sig.read(1,window=win)])
    with rio.open(output,'w',driver='GTiff',height=win.height,width=win.width,count=2,dtype=arr.dtype,
                  transform=src.window_transform(win),crs=src.crs,nodata=np.nan,compress='deflate') as dst:
        dst.write(arr)
        dst.update_tags(attribution='Tober et al. 2026. https://doi.org/10.25422/azu.data.22223923 CC BY 4.0. Cropped at native grid.')
        dst.set_band_description(1,'GP bed elevation, WGS84 ellipsoidal metres')
        dst.set_band_description(2,'GP 2-sigma, metres')
with rio.open(output) as dst:
    assert np.array_equal(arr,dst.read(),equal_nan=True)
