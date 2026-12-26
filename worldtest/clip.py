"""Small-window Earth Search COG reader. SCL and B11 are native 20 m bands."""

import io
import zlib
from threading import local

import numpy as np
import requests
import tifffile
from pyproj import Transformer
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

pool = local()


def chunk(url, start, n):
    if n > 262144:
        return b"".join(
            chunk(url, start + offset, min(n - offset, 262144)) for offset in range(0, n, 262144)
        )
    if not hasattr(pool, "session"):
        pool.session = requests.Session()
        pool.session.mount(
            "https://",
            HTTPAdapter(
                max_retries=Retry(
                    total=2, backoff_factor=0.6, status_forcelist=(429, 500, 502, 503)
                )
            ),
        )
    r = pool.session.get(url, headers={"Range": f"bytes={start}-{start + n - 1}"}, timeout=18)
    if r.status_code != 206 or len(r.content) != n:
        raise ValueError("Expected byte range")
    return r.content


def clip(url, dst_epsg, origin_x, origin_y, cells):
    """Sample the source pixel containing each 20 m subcell center in model grid."""
    with tifffile.TiffFile(io.BytesIO(chunk(url, 0, 65536))) as f:
        p = f.pages[0]
        tags = p.geotiff_tags
        src_epsg = int(tags["ProjectedCSTypeGeoKey"])
        x, y = tags["ModelTiepoint"][3:5]
        r = tags["ModelPixelScale"][0]
        assert r == 20
        coord = Transformer.from_crs(dst_epsg, src_epsg, always_xy=True)
        q = np.arange(5 * cells) * 20 + 10
        a, b = np.meshgrid(origin_x + q, origin_y - q)
        ee, nn = coord.transform(a, b)
        xx = np.floor((ee - x) / r).astype(int)
        yy = np.floor((y - nn) / r).astype(int)
        ts = p.tilewidth
        assert ts == p.tilelength and p.compression in (8, 32946) and p.predictor in (1, 2)
        assert p.dtype in [np.dtype("uint8"), np.dtype("uint16")] and f.byteorder == "<"
        out = np.zeros(xx.shape, dtype=p.dtype)
        for row in range(max(0, yy.min() // ts), min(p.imagelength - 1, yy.max()) // ts + 1):
            for col in range(max(0, xx.min() // ts), min(p.imagewidth - 1, xx.max()) // ts + 1):
                i = row * ((p.imagewidth + ts - 1) // ts) + col
                if not p.databytecounts[i]:
                    continue
                raw = zlib.decompress(chunk(url, p.dataoffsets[i], p.databytecounts[i]))
                piece = np.frombuffer(raw, dtype=p.dtype).reshape(ts, ts)
                if p.predictor == 2:
                    piece = np.cumsum(piece, axis=1, dtype=p.dtype)
                m = (xx // ts == col) & (yy // ts == row)
                out[m] = piece[yy[m] % ts, xx[m] % ts]
        return out
