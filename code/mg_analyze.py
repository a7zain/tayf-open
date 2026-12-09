"""Case Study 03 analysis. Author: Ahmed Zainaddin (Tayf).
One fixed sea mask and one fixed study zone for all years, so tide on the scene dates does not move the shoreline.
Sea  = water (NDWI>0) in at least half the scenes of every year, as one of the large water bodies.
Zone = pixels that were shore-connected persistent vegetation in at least one year (mg_mask.mask with the fixed sea).
Per year, vegetated = NDVI>0.3 in >=60% of that year's Oct-Dec scenes, counted inside the zone. Dense = median NDVI>0.45."""
import numpy as np, json
from scipy import ndimage
from mg_mask import mask, sea_of
Y=list(range(2019,2027)); Z={y:np.load(f'mg_{y}.npz') for y in Y}
wf=np.stack([Z[y]['water_freq'] for y in Y]); sea=sea_of(np.nanmedian(wf,0))
zone=np.zeros_like(sea)
for y in Y: zone|=mask(Z[y],sea=sea)
zone=ndimage.binary_closing(zone,np.ones((3,3)))&~sea
veg={};dense={}
for y in Y:
    nd=Z[y]['ndvi_med']; a=np.nan_to_num(Z[y]['ndvi_all'].astype('f4'))
    v=zone&(nd>0.3)&((a>0.3).mean(0)>=0.6); veg[y]=v; dense[y]=v&(nd>0.45)
res={'zone_km2':round(zone.sum()/1e4,3),'years':{y:{'veg_km2':round(veg[y].sum()/1e4,3),'dense_km2':round(dense[y].sum()/1e4,3),'scenes':list(map(str,Z[y]['dates']))} for y in Y}}
print(json.dumps(res,indent=1))
np.savez_compressed('mg_result.npz',zone=zone,sea=sea,**{f'veg{y}':veg[y] for y in Y},**{f'dense{y}':dense[y] for y in Y})
json.dump(res,open('cs03_results.json','w'),indent=1)
