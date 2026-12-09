"""Case Study 03: Tarut Bay mangroves, Sentinel-2 L2A, yearly Oct-Dec composites 2019-2026.
Author: Ahmed Zainaddin (Tayf). Per date, tiles 39RUK and 39RVK are merged on the same UTM 39N grid."""
import sys, json, numpy as np, pystac_client, collections
from rio_range import read
from concurrent.futures import ThreadPoolExecutor
B=[49.99,26.47,50.12,26.70]
cat=pystac_client.Client.open("https://earth-search.aws.element84.com/v1")
def dates(y):
    its=list(cat.search(collections=["sentinel-2-l2a"],bbox=B,datetime=f"{y}-10-01/{y}-12-31",query={"eo:cloud_cover":{"lt":10}}).items())
    by=collections.defaultdict(dict)
    for i in its:
        t=i.properties['s2:mgrs_tile'] if 's2:mgrs_tile' in i.properties else i.id.split('_')[1]
        d=i.datetime.date().isoformat()
        if t[-3:] in ('RUK','UK') or 'RUK' in i.id: by[d]['UK']=i
        elif 'RVK' in i.id: by[d]['VK']=i
    full=[(d,v) for d,v in by.items() if len(v)==2]
    full.sort(key=lambda x: max(x[1]['UK'].properties['eo:cloud_cover'],x[1]['VK'].properties['eo:cloud_cover']))
    return full
def get(item,shape=None):
    out={}
    for k,a in (('g','green'),('r','red'),('n','nir')):
        raw=read(item.assets[a].href,B,out_shape=shape)[0].astype('f4')
        arr=np.where(raw>0,raw*1e-4,np.nan)   # Earth Search has already removed the 2022+ BOA offset (earthsearch:boa_offset_applied); open water reads 0.01-0.03
        shape=shape or arr.shape; out[k]=arr
    return out,shape
def one(d,pair,shape):
    a,_=get(pair['UK'],shape); b,_=get(pair['VK'],shape)
    m={k:np.where(np.isfinite(a[k]),a[k],b[k]) for k in a}
    return d,m
if __name__=="__main__":
    y=int(sys.argv[1]); N=int(sys.argv[2]) if len(sys.argv)>2 else 5
    full=dates(y)[:N]; print(y,[d for d,_ in full],flush=True)
    _,shape=get(full[0][1]['UK'])
    with ThreadPoolExecutor(6) as ex: res=list(ex.map(lambda x: one(x[0],x[1],shape),full))
    G=np.stack([m['g'] for _,m in res]);R=np.stack([m['r'] for _,m in res]);Nn=np.stack([m['n'] for _,m in res])
    S=Nn+R; nd=np.where(S>0.02,(Nn-R)/np.where(S>0.02,S,1),np.nan)
    ndwi=(G-Nn)/(G+Nn+1e-6)
    np.savez_compressed(f'mg_{y}.npz',ndvi_med=np.nanmedian(nd,0).astype('f4'),ndvi_all=nd.astype('f2'),
        water_freq=np.nanmean(np.where(np.isfinite(ndwi),ndwi>0,np.nan),0).astype('f4'),g=np.nanmedian(G,0).astype('f4'),r=np.nanmedian(R,0).astype('f4'),n=np.nanmedian(Nn,0).astype('f4'),dates=np.array([d for d,_ in res]))
    print('done',y,shape,flush=True)
