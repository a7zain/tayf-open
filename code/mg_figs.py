"""Case Study 03 figures and tables. Author: Ahmed Zainaddin (Tayf)."""
import numpy as np, json, csv, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
Y=list(range(2019,2027)); r=np.load('mg_result.npz'); zone=r['zone']; H,W=zone.shape
B=[49.99,26.47,50.12,26.70]
lon=lambda c: B[0]+(c+.5)/W*(B[2]-B[0]); lat=lambda rr: B[3]-(rr+.5)/H*(B[3]-B[1])
AREAS={'Ras Tanura south shore':(0,350,400,W),'Safwa coast':(350,820,0,400),'Tarut Island north shore':(1050,1300,450,1000),
       'Tarut Island east shore':(1300,1800,880,1120)}
def area_of(rr,cc):
    for k,(a,b,c,d) in AREAS.items():
        if a<=rr<b and c<=cc<d: return k
    return 'Other Tarut Bay shores'
names=list(AREAS)+['Other Tarut Bay shores']
amap=np.empty(zone.shape,dtype=object)
rows=[]
for y in Y:
    v=r[f'veg{y}']; d=r[f'dense{y}']
    for k in names:
        if k in AREAS: a,b,c,e=AREAS[k]; m=np.zeros_like(zone); m[a:b,c:e]=True
        else:
            m=np.ones_like(zone)
            for a,b,c,e in AREAS.values(): m[a:b,c:e]=False
        rows.append(dict(year=y,area=k,vegetated_km2=round((v&m).sum()/1e4,3),dense_km2=round((d&m).sum()/1e4,3)))
    rows.append(dict(year=y,area='All Tarut Bay',vegetated_km2=round(v.sum()/1e4,3),dense_km2=round(d.sum()/1e4,3)))
with open('cs03_yearly.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
tot={x['year']:x for x in rows if x['area']=='All Tarut Bay'}
# series
fig,ax=plt.subplots(figsize=(8,4))
ax.plot(Y,[tot[y]['vegetated_km2'] for y in Y],'-o',color='#2a9d8f',label='Green shore vegetation (NDVI > 0.3)')
ax.plot(Y,[tot[y]['dense_km2'] for y in Y],'-o',color='#1d4e3f',label='Dense canopy (NDVI > 0.45)')
for y in (Y[0],Y[-1]):
    for k,c in (('vegetated_km2','#2a9d8f'),('dense_km2','#1d4e3f')): ax.annotate(f"{tot[y][k]:.1f}",(y,tot[y][k]),textcoords='offset points',xytext=(0,8),ha='center',color=c,fontsize=9)
ax.set_ylabel('km²'); ax.set_ylim(0,6.5); ax.set_xticks(Y); ax.legend(frameon=False,loc='upper left')
ax.set_title('Tarut Bay shore vegetation, Oct–Dec each year (Sentinel-2)',loc='left',fontsize=11)
plt.tight_layout(); plt.savefig('fig/cs03_series.png',dpi=160)
# change map, northern bay
early=(r['dense2019'].astype(int)+r['dense2020'])>=1; late=(r['dense2025'].astype(int)+r['dense2026'])>=1
z=np.load('mg_2026.npz'); rgb=np.clip(np.dstack([z['r'],z['g'],np.nanmedian(np.load('mg_2026.npz')['g'])*np.ones_like(z['g'])])*0,0,1)
nat=np.clip(np.dstack([z['n'],z['r'],z['g']])*3,0,1); gray=nat.mean(2)
base=np.dstack([gray]*3)*0.55+0.35
lab=np.zeros(zone.shape+(4,)); lab[early&late]=[0.11,0.45,0.30,1]; lab[late&~early]=[0.16,0.80,0.70,1]; lab[early&~late]=[0.85,0.25,0.25,1]
R0,R1=0,1850
fig,ax=plt.subplots(figsize=(7.2,10.2)); ax.imshow(base[R0:R1]); ax.imshow(lab[R0:R1])
ext=dict(ha='left',fontsize=9,color='#222',bbox=dict(fc='white',ec='none',alpha=.8,pad=2))
ax.text(900,330,'Ras Tanura\nsouth shore',**ext); ax.text(60,700,'Safwa\ncoast',**ext); ax.text(430,1010,'Tarut Island\nnorth shore',**ext); ax.text(1000,1250,'Tarut Island\neast shore',**ext)
ax.text(560,1500,'TARUT\nISLAND',ha='center',fontsize=10,color='#555'); ax.text(700,700,'Tarut Bay',fontsize=10,color='#555',style='italic')
import matplotlib.patches as mp
ax.legend(handles=[mp.Patch(color=(0.11,0.45,0.30),label='Dense canopy in 2019–20 and 2025–26'),mp.Patch(color=(0.16,0.80,0.70),label='New dense canopy by 2025–26'),mp.Patch(color=(0.85,0.25,0.25),label='Dense in 2019–20, gone by 2025–26')],loc='lower left',frameon=True,fontsize=8)
km=100; ax.plot([1150,1150+2*km],[1800,1800],color='k',lw=3); ax.text(1250,1780,'2 km',ha='center',fontsize=8)
ax.set_xticks([0,W*0.5,W-1]); ax.set_xticklabels([f"{lon(0):.2f}°E",f"{lon(W*.5):.2f}°E",f"{lon(W-1):.2f}°E"],fontsize=7)
ax.set_yticks([0,900,1800]); ax.set_yticklabels([f"{lat(0):.2f}°N",f"{lat(900):.2f}°N",f"{lat(1800):.2f}°N"],fontsize=7)
plt.tight_layout(); plt.savefig('fig/cs03_map.png',dpi=150)
# close-up: Tarut north-east shore 2019 vs 2026
a,b,c,d=1080,1300,700,1080
fig,ax=plt.subplots(1,2,figsize=(10,3.4))
for x,y in zip(ax,(2019,2026)):
    zz=np.load(f'mg_{y}.npz'); x.imshow(np.clip(np.dstack([zz['n'],zz['r'],zz['g']])[a:b,c:d]*3,0,1)); x.set_title(f'Oct–Dec {y} (false colour: vegetation is red)',fontsize=9,loc='left'); x.set_xticks([]); x.set_yticks([])
plt.tight_layout(); plt.savefig('fig/cs03_closeup.png',dpi=150)
# change stats and gain patches
from scipy import ndimage
gain=late&~early; loss=early&~late
lab2,n=ndimage.label(gain,np.ones((3,3))); s=ndimage.sum(gain,lab2,range(1,n+1)); com=ndimage.center_of_mass(gain,lab2,range(1,n+1))
big=sorted([(s[i]/100,com[i]) for i in range(n)],key=lambda t:-t[0])[:8]
out=dict(totals={y:tot[y] for y in Y},gain_km2=round(gain.sum()/1e4,3),loss_km2=round(loss.sum()/1e4,3),stable_km2=round((early&late).sum()/1e4,3),
 by_area={k:{y:[x for x in rows if x['year']==y and x['area']==k][0] for y in (2019,2026)} for k in names},
 largest_gains=[dict(ha=round(h,1),lat=round(lat(p[0]),4),lon=round(lon(p[1]),4),area=area_of(int(p[0]),int(p[1]))) for h,p in big])
json.dump(out,open('cs03_summary.json','w'),indent=1,default=str); print(json.dumps(out,indent=1,default=str))
