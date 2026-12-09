import numpy as np
from scipy import ndimage
def sea_of(wf):
    water=wf>=0.5
    lab,n=ndimage.label(water); sizes=ndimage.sum(water,lab,range(1,n+1))
    return np.isin(lab,1+np.where(sizes>=20000)[0])   # every water body of 2 km2 or more (the bay and its lagoons)
def mask(z, sea=None):
    """Mangrove = vegetation that is green in >=60% of the season's scenes (NDVI>0.3; tide-exposed algae fail this),
    lies within 1 km of the open sea, and belongs to a patch that reaches the shore (within 300 m of the sea).
    Patches under 0.1 ha are dropped."""
    nd=z['ndvi_med']; allnd=np.nan_to_num(z['ndvi_all'].astype('f4'))
    if sea is None: sea=sea_of(z['water_freq'])
    green=(nd>0.3)&((allnd>0.3).mean(0)>=0.6)&~sea
    green&=ndimage.binary_dilation(sea,iterations=100)
    green=ndimage.binary_opening(green,np.ones((2,2)))
    shore=ndimage.binary_dilation(sea,iterations=30)   # within 300 m of the sea
    lab,n=ndimage.label(green,np.ones((3,3)))
    touch=np.unique(lab[shore&green]); touch=touch[touch>0]
    s=ndimage.sum(green,lab,range(1,n+1))
    keep=np.isin(lab,[t for t in touch if s[t-1]>=10])
    keep[2200:,1100:]=False   # Dammam corniche: irrigated landscaping on reclaimed land, not shore vegetation
    return keep
