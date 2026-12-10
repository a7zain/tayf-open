import os, ssl, rasterio
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds
# Inside a proxied sandbox (CA bundle present), read through fsspec with that CA.
# Elsewhere (e.g. GitHub Actions), let GDAL read the HTTPS COGs directly: the fsspec
# opener there fails intermittently ("opener_registery" LookupError, I/O errors).
_ca = '/root/.ccr/ca-bundle.crt'
if os.path.exists(_ca):
    import fsspec
    ctx = ssl.create_default_context(cafile=_ca)
    fs = fsspec.filesystem('https', client_kwargs={'trust_env': True}, ssl=ctx, skip_instance_cache=True)
    _open = lambda h: rasterio.open(h, opener=fs.open)
else:
    fs = None
    _open = lambda h: rasterio.open(h)
_ENV = dict(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_MAX_RETRY='4', GDAL_HTTP_RETRY_DELAY='2', CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif')

def read(href, bbox, out_shape=None):
    with rasterio.Env(**_ENV):
        src = _open(href)
        b = transform_bounds('EPSG:4326', src.crs, *bbox); w = from_bounds(*b, src.transform)
        kw = dict(window=w, boundless=True, fill_value=0)
        if out_shape: kw['out_shape'] = out_shape
        arr = src.read(**kw)
        try: src.close()
        except Exception: pass
    return arr
