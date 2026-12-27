"""Build the data packet once from the authors' public archives."""
from pathlib import Path
import requests,gzip,hashlib,json
import rasterio
import numpy as np
HERE=Path(__file__).resolve().parent
sources={
    'latest.csv':'https://zenodo.org/api/records/24973993/files/01_GPR_measurement_data.csv/content',
    **{f'RGI60-17.{key}.tif':f'https://amzn-s3-iceboost.s3.eu-south-1.amazonaws.com/RGI62/rgi17/RGI60-17.{key}.tif' for key in ('00172','00312','05076')}
}
def main():
    report={}
    for name,url in sources.items():
        p=Path(name)
        if not p.exists():
            r=requests.get(url,timeout=180)
            r.raise_for_status()
            p.write_bytes(r.content)
        raw=p.read_bytes()
        report[name]=dict(url=url,sha256=hashlib.sha256(raw).hexdigest())
        if name=='latest.csv':
            assert hashlib.md5(raw).hexdigest()=='2d90bc8ec937b38967b07690fc97b3e6'
            (HERE/'survey.csv.gz').write_bytes(gzip.compress(raw,compresslevel=6,mtime=0))
            continue
        with rasterio.open(p) as f:
            tags=f.tags()
            assert tags['method']=='ICEBOOST v2.0 model'
            assert f.descriptions==('thickness', 'thickness_err', 'jensen_gap', 'h_wgs84', 'n_geoid')
            assert f.crs.to_epsg()==32718 and f.res==(100,100)
            report[name].update({k:tags[k] for k in ['id','name','method','production_date']})
            np.savez_compressed(HERE/(p.stem+'.npz'),corner=[f.bounds.left,f.bounds.top],bands=f.read([1,2,4]),lat=json.loads(tags['ground_truth_lats']),lon=json.loads(tags['ground_truth_lons']))
    (HERE/'sources.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
