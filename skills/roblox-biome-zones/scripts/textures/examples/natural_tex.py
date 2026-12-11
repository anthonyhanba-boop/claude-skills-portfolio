# Natural studded terrain tiles: 32x32 studs (1024 px, 32 px/stud), domain-warped multi-scale noise,
# irregular organic patches, scattered pebbles / dark clumps, all snapped to the stud grid.
import sys, os, random, numpy as np
from PIL import Image
OUT=sys.argv[1]
STUD="/Users/richie/.claude/skills/lihfolk-stud-voxel/assets/roblox_square_studs.png"
ov=np.asarray(Image.open(STUD).convert("L").resize((256,256)),float)/255.0
MUL=np.clip(1+(ov/np.median(ov)-1)*1.7,.5,1.3); MUL=np.tile(MUL,(4,4))
NS=32
def pnoise(rng, per):
    g=rng.random((per+1,per+1)); g[-1,:]=g[0,:]; g[:,-1]=g[:,0]
    def f(u,v):
        u=u%per; v=v%per; i=np.floor(u).astype(int); j=np.floor(v).astype(int); fu=u-i; fv=v-j
        fu=fu*fu*(3-2*fu); fv=fv*fv*(3-2*fv)
        a=g[j,i]*(1-fu)+g[j,i+1]*fu; b=g[j+1,i]*(1-fu)+g[j+1,i+1]*fu
        return a*(1-fv)+b*fv
    return f
def field(seed):
    rng=np.random.default_rng(seed)
    n1,n2,n3,wx,wy=pnoise(rng,4),pnoise(rng,8),pnoise(rng,16),pnoise(rng,4),pnoise(rng,4)
    y,x=np.mgrid[0:NS,0:NS].astype(float); u=x/NS; v=y/NS
    dx=(wx(u*4,v*4)-.5)*1.6; dy=(wy(u*4+1.7,v*4+3.1)-.5)*1.6          # domain warp -> organic shapes
    val=.55*n1((u)*4+dx,(v)*4+dy)+.3*n2(u*8+dx*2,v*8+dy*2)+.15*n3(u*16,v*16)
    val=(val-val.min())/(val.max()-val.min()); return val
def tile(name, pal, seed, lip=None, extras=()):
    r=random.Random(seed); v=field(seed); n=len(pal)
    cells=[[None]*NS for _ in range(NS)]
    for y in range(NS):
        for x in range(NS):
            t=v[y,x]+r.uniform(-.09,.09)                                 # per-stud jitter breaks smooth bands
            cells[y][x]=pal[max(0,min(n-1,int(t*n)))]
    for (col,count,size) in extras:                                      # pebbles / clumps, irregular
        for _ in range(count):
            cx,cy=r.randrange(NS),r.randrange(NS)
            for k in range(r.randint(1,size)):
                cells[(cy+r.randint(-1,1))%NS][(cx+r.randint(-1,1))%NS]=col
    if lip:
        g1,g2=lip; h=[3]*NS; cur=3
        for x in range(NS):
            cur=max(2,min(6,cur+r.choice([-1,0,0,1]))); h[x]=cur
        for x in range(NS):
            for y in range(h[x]): cells[y][x]=g1 if r.random()<.55 else g2
            if r.random()<.25: cells[h[x]][x]=g2                          # stray drip
    img=np.zeros((NS*32,NS*32,3))
    for y in range(NS):
        for x in range(NS): img[y*32:(y+1)*32,x*32:(x+1)*32]=np.array(cells[y][x],float)*(1+r.uniform(-.035,.035))
    Image.fromarray(np.clip(img*MUL[...,None],0,255).astype(np.uint8)).save(os.path.join(OUT,name+".png"))
DIRT=[(98,62,34),(116,74,40),(134,86,46),(150,98,54),(166,112,64)]
SST=[(198,166,104),(210,180,116),(220,192,126),(230,204,138),(238,214,150)]
CLAY=[(128,78,44),(160,94,48),(186,108,48),(204,122,54),(218,138,64)]
SAND=[(214,188,122),(224,200,134),(232,210,144),(238,218,154),(244,226,166)]
G=((118,206,48),(92,178,36)); SL=((238,216,150),(222,196,128)); J=((72,160,42),(54,134,32))
PEB=[((120,120,124),10,3),((80,52,30),8,3)]
tile("dirt_nat",DIRT,51,extras=PEB); tile("dirt_natrim",DIRT,52,G,PEB)
tile("sst_nat",SST,53,extras=[((186,150,92),10,4),((246,228,170),8,3)]); tile("sst_natrim",SST,54,SL,[((186,150,92),10,4)])
tile("clay_nat",CLAY,55,extras=[((110,66,40),10,4),((228,160,90),8,3)]); tile("clay_natrim",CLAY,56,J,[((110,66,40),10,4)])
tile("sand_nat",SAND,57,extras=[((206,176,112),14,4),((250,236,180),10,3),((190,150,100),6,2)])
# large blocky shade overlay: 56 studs, 4-stud cells, RGBA (dark & light patches)
rng=random.Random(58); C=14; f=pnoise(np.random.default_rng(58),7)
o=np.zeros((C,C,4),np.uint8)
for y in range(C):
    for x in range(C):
        t=f(x/2,y/2)+rng.uniform(-.12,.12)
        if t<.38: o[y,x]=(30,20,10,int(70*(.38-t)/.38)+18)
        elif t>.62: o[y,x]=(255,250,230,int(50*(t-.62)/.38)+10)
Image.fromarray(o,"RGBA").resize((C*64,C*64),Image.NEAREST).save(os.path.join(OUT,"shade_overlay.png"))
print("ok")