# aset 32x32 dari proyek lama
import numpy as np
rng=np.random.default_rng(11)
# ---------------- tekstur 32x32 ----------------
S=32; yy,xx=np.mgrid[0:S,0:S]
def arr(c): return np.array(c,float)
def pick(cols,p=None): return arr(cols)[rng.choice(len(cols),(S,S),p=p)]
def clumps(cols):
    a=sum(np.kron(rng.random((S//k,S//k)),np.ones((k,k)))*w for k,w in ((4,.4),(2,.35),(1,.25)))
    return arr(cols)[np.digitize(a,np.quantile(a,np.linspace(0,1,len(cols)+1)[1:-1]))]
def voro(n,lo,hi,gap,tint):
    pts=rng.random((n,2))*S
    dx=(xx[...,None]-pts[:,0]+S/2)%S-S/2; dy=(yy[...,None]-pts[:,1]+S/2)%S-S/2
    d=np.hypot(dx,dy); o=np.argsort(d,-1); s=np.sort(d,-1)
    v=rng.integers(lo,hi,n)[o[...,0]]+rng.integers(-9,10,(S,S))
    v=v-np.take_along_axis(dx+dy,o[...,:1],-1)[...,0]*3
    v[s[...,1]-s[...,0]<1.3]=gap
    return np.clip(v[...,None]+arr(tint),0,255)
G=[(70,122,46),(86,142,52),(102,162,60),(118,178,68),(134,192,76),(156,206,88)]
gtop=clumps(G); gtop[rng.random((S,S))<.05]=(178,220,104)
dirt=clumps([(88,60,42),(108,75,50),(128,90,62),(146,106,72),(162,122,84)]); dirt[rng.random((S,S))<.035]=(150,140,130)
gside=dirt.copy(); h=8
for x in range(S):
    if x%2==0: h=int(np.clip(h+rng.integers(-3,4),5,13))
    gside[:h,x]=gtop[:h,x]; gside[h:h+2,x]*=.65
def planks(c):
    t=arr(c[1:4])[rng.choice(3,(S,S),p=[.2,.6,.2])]
    for r in range(4):
        y=r*8
        for _ in range(9):
            x,w,dy=rng.integers(0,28),rng.integers(4,14),rng.integers(2,7); t[y+dy,x:x+w]=c[1]
        t[y]=np.minimum(t[y]*1.14,255); t[y+7]=c[0]; s=[6,22,14,28][r]; t[y:y+7,s]=c[0]
        t[y+3,(s+3)%S]=t[y+3,(s-3)%S]=c[0]
    return t
plank=planks([(96,68,36),(150,112,60),(172,132,72),(192,152,88)])
dplank=planks([(36,22,18),(70,42,30),(88,52,36),(104,64,42)])
roof=planks([(108,54,30),(170,92,46),(196,112,54),(218,134,64)])
def bark_():
    col=rng.integers(0,4,S); t=np.tile(col,(S,1))
    t=np.clip(t+(rng.random((S,S))<.22)*rng.integers(-1,2,(S,S)),0,3)
    t=arr([(56,40,24),(78,57,33),(100,75,44),(120,92,55)])[t]; t[:, col==0]*=.85; return t
bark=bark_()
ring=np.maximum(abs(xx-15.5),abs(yy-15.5)).astype(int)
ltop=arr([(188,150,92),(152,115,64)])[(ring//3)%2]; ltop[ring>=13]=(78,57,33)
def leaves(c,hole=.13):
    t=clumps(c); a=np.full((S,S),255.)
    m=np.kron(rng.random((16,16)),np.ones((2,2)))<hole; t[m]=arr(c[0])*.5; a[m]=0
    return np.dstack([t,a])
leafp=leaves([(92,28,128),(128,40,166),(164,56,200),(198,86,226),(226,128,240)])
leafk=leaves([(140,22,100),(184,34,126),(222,56,150),(244,96,178),(255,146,208)])
leafg=leaves([(48,78,30),(68,104,38),(92,132,46),(118,158,56),(146,182,70)])
cob=voro(20,104,158,66,(0,0,6))
brick=pick([(112,104,132),(124,116,144),(136,128,156)])
for r in range(4):
    brick[r*8+7]=(62,56,82); brick[r*8:r*8+8,(r%2*8+3)%S]=brick[r*8:r*8+8,(r%2*8+19)%S]=(62,56,82); brick[r*8]*=1.15
snow=clumps([(196,178,226),(214,196,238),(232,218,248),(246,238,255)])
path=clumps([(132,110,82),(150,124,88),(168,140,94),(184,156,106),(196,172,124)])
hay=arr([(196,146,38),(224,178,54),(244,206,82),(255,222,110)])[np.tile(rng.integers(0,4,(1,S)),(S,1))]
hay[rng.random((S,S))<.1]=(180,128,30); hay[6:9]=hay[23:26]=(150,58,36)
win=np.zeros((S,S,3))+(255,196,92); win[4:28,4:28]=(255,222,132); win[6:14,6:14]=win[18:26,18:26]=(255,242,184)
win[:3]=win[-3:]=(92,62,34); win[:,:3]=win[:,-3:]=(92,62,34); win[15:17]=(118,82,44); win[:,15:17]=(118,82,44)
def blank(): return np.zeros((S,S,4))
def rect(t,y0,y1,x0,x1,c): t[y0:y1,x0:x1]=(*c,255)
def tulip(c):
    t=blank(); rect(t,14,32,15,17,(62,128,48))
    for i in range(8): rect(t,30-i*2,32-i,13-i,15-i,(86,160,58)); rect(t,31-i*2,33-i,17+i,19+i,(74,144,52))
    rect(t,7,15,10,22,c); rect(t,4,8,10,13,c); rect(t,3,8,15,17,c); rect(t,4,8,19,22,c); rect(t,9,15,12,14,tuple(min(255,v+40) for v in c))
    return t
def blades(cols,lo,hi,n=15,tip=None):
    t=blank()
    for i in range(n):
        x=int(rng.integers(1,30)); h=int(rng.integers(lo,hi)); c=cols[i%len(cols)]
        rect(t,32-h,32,x,x+2,c)
        if tip: rect(t,32-h-5,32-h+2,x-1,x+3,tip[i%len(tip)])
    return t

def edge(t,k=.84):
    t=t.copy(); t[0,:,:3]*=1.12; t[:,0,:3]*=1.07; t[-1,:,:3]*=k; t[:,-1,:3]*=k+.05; return t
plank,dplank,roof,cob,brick,hay,bark,ltop=[edge(v) for v in (plank,dplank,roof,cob,brick,hay,bark,ltop)]
leafp,leafk,leafg=[edge(v,.9) for v in (leafp,leafk,leafg)]
