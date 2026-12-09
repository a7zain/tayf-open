import os, ssl, fsspec, rasterio
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds
_ca='/root/.ccr/ca-bundle.crt'
ctx=ssl.create_default_context(cafile=_ca) if os.path.exists(_ca) else ssl.create_default_context()
fs=fsspec.filesystem('https', client_kwargs={'trust_env':True}, ssl=ctx, skip_instance_cache=True)
def read(href,bbox,out_shape=None):
    src=rasterio.open(href, opener=fs.open)
    b=transform_bounds('EPSG:4326',src.crs,*bbox); w=from_bounds(*b,src.transform)
    kw=dict(window=w,boundless=True,fill_value=0)
    if out_shape: kw['out_shape']=out_shape
    arr=src.read(**kw)
    try: src.close()
    except Exception: pass
    return arr
