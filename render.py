"""Video voxel 1:1, 30 fps.  python render.py --out frames [--res 1080 --samples 48 --frames 0,30,60]"""
import bpy, math, os, time, argparse, tempfile
import numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageFilter

HERE=os.path.dirname(os.path.abspath(__file__))
ap=argparse.ArgumentParser(); ap.add_argument('--out',default='frames'); ap.add_argument('--res',type=int,default=1080)
ap.add_argument('--samples',type=int,default=48); ap.add_argument('--frames',default=''); ap.add_argument('--dry',action='store_true')
ARG=ap.parse_args(); os.makedirs(ARG.out,exist_ok=True); TMP=tempfile.mkdtemp()
FPS,NF=30,692
rng=np.random.default_rng(11)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene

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
HAZE=[]
def load(name,a):
    a=np.clip(a,0,255).astype(np.uint8)
    if a.shape[2]==3: a=np.dstack([a,np.full(a.shape[:2],255,np.uint8)])
    p=f'{TMP}/{name}.png'; Image.fromarray(a,'RGBA').save(p); return bpy.data.images.load(p)
def newmat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); return m,m.node_tree.nodes,m.node_tree.links
def finish(N,L,shader,alpha=None,const=1.0):
    tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=const
    if alpha: L.new(alpha,mx.inputs[0])
    L.new(tr.outputs[0],mx.inputs[1]); L.new(shader,mx.inputs[2])
    out=N.new('ShaderNodeOutputMaterial'); L.new(mx.outputs[0],out.inputs[0]); return mx
def texmat(name,a,emit=0.0,haze=True):
    m,N,L=newmat(name)
    t=N.new('ShaderNodeTexImage'); t.image=load(name,a); t.interpolation='Closest'
    b=N.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=.85; b.inputs['Specular IOR Level'].default_value=.2
    L.new(t.outputs['Color'],b.inputs['Base Color']); L.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    last=b.outputs[0]
    if haze:
        cd=N.new('ShaderNodeCameraData'); mr=N.new('ShaderNodeMapRange'); L.new(cd.outputs['View Distance'],mr.inputs['Value'])
        e=N.new('ShaderNodeEmission'); mx=N.new('ShaderNodeMixShader')
        L.new(mr.outputs['Result'],mx.inputs[0]); L.new(last,mx.inputs[1]); L.new(e.outputs[0],mx.inputs[2]); last=mx.outputs[0]; HAZE.append((mr,e))
    finish(N,L,last,t.outputs['Alpha']); return m
def set_haze(col,a,b,mx):
    for mr,e in HAZE:
        for k,v in (('From Min',a),('From Max',b),('To Min',0),('To Max',mx)): mr.inputs[k].default_value=v
        e.inputs[0].default_value=(*col,1)
def emat(name,col,st=1.0,alpha=1.0):
    m,N,L=newmat(name); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=st
    finish(N,L,e.outputs[0],const=alpha); return m

M={k:texmat(k,v) for k,v in dict(gtop=gtop,gside=gside,dirt=dirt,plank=plank,dplank=dplank,roof=roof,droof=dplank*1.35,bark=bark,ltop=ltop,
   leafp=leafp,leafk=leafk,leafg=leafg,cob=cob,brick=brick,snow=snow,path=path,hay=hay).items()}
M['win']=texmat('win',win,3.0,False)
SP={'tp':tulip((240,96,190)),'tw':tulip((244,238,255)),'tr':tulip((226,52,74)),
    'grass':blades([(78,138,56),(108,170,66),(132,190,78)],8,22),
    'lav':blades([(74,126,70),(96,146,80)],6,17,11,[(150,82,208),(186,112,236),(214,150,246)]),
    'wheat':blades([(170,128,44),(198,156,56)],18,27,17,[(226,184,70),(244,208,96)])}
SPM={k:texmat('sp_'+k,v,.1) for k,v in SP.items()}

# ---------------- geometri ----------------
F=[((-1,0,0),[(0,1,0),(0,0,0),(0,0,1),(0,1,1)]),((1,0,0),[(1,0,0),(1,1,0),(1,1,1),(1,0,1)]),
   ((0,1,0),[(1,1,0),(0,1,0),(0,1,1),(1,1,1)]),((0,-1,0),[(0,0,0),(1,0,0),(1,0,1),(0,0,1)]),
   ((0,0,1),[(0,0,1),(1,0,1),(1,1,1),(0,1,1)]),((0,0,-1),[(0,1,0),(1,1,0),(1,0,0),(0,0,0)])]
def coll(name):
    c=bpy.data.collections.new(name); sc.collection.children.link(c); return c
def mesh(name,verts,uvs,mat,c):
    n=len(verts)//4; me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],[(4*i,4*i+1,4*i+2,4*i+3) for i in range(n)])
    if uvs is not None: me.uv_layers.new().uv.foreach_set('vector',np.array(uvs,np.float32).ravel())
    me.materials.append(mat); o=bpy.data.objects.new(name,me); c.objects.link(o); return o
class Builder:
    def __init__(s,c): s.c=c; s.buf={}
    def quad(s,m,vs,uv):
        b=s.buf.setdefault(m.name,(m,[],[])); b[1].extend(vs); b[2].extend(uv)
    def box(s,m,lo,hi,faces=range(6)):
        for i in faces:
            d,cs=F[i]
            vs=[tuple(lo[k]+c[k]*(hi[k]-lo[k]) for k in range(3)) for c in cs]
            w=hi[1]-lo[1] if d[0] else hi[0]-lo[0]; h=hi[1]-lo[1] if d[2] else hi[2]-lo[2]
            s.quad(m,vs,[(0,0),(w,0),(w,h),(0,h)])
    def cross(s,m,x,y,z,w,h):
        a=w*.36
        for p,q in (((-a,-a),(a,a)),((-a,a),(a,-a))):
            s.quad(m,[(x+p[0],y+p[1],z),(x+q[0],y+q[1],z),(x+q[0],y+q[1],z+h),(x+p[0],y+p[1],z+h)],[(0,0),(1,0),(1,1),(0,1)])
    def done(s):
        return [mesh(m.name,v,u,m,s.c) for m,v,u in s.buf.values()]
CUT={'leafp','leafk','leafg','stairL','stairR','dstairL','dstairR'}
def voxels(b,V):
    for (x,y,z),k in V.items():
        if 'stair' in k:
            m=M['droof' if k[0]=='d' else 'roof']
            b.box(m,(x,y,z),(x+1,y+1,z+.5))
            x0=x+.5 if k.endswith('L') else x
            b.box(m,(x0,y,z+.5),(x0+.5,y+1,z+1),range(5))
            continue
        for i,(d,cs) in enumerate(F):
            nb=V.get((x+d[0],y+d[1],z+d[2]))
            if nb and (nb not in CUT or k==nb): continue
            n=k
            if k=='grass': n='gtop' if i==4 else 'dirt' if i==5 else 'gside'
            if k=='bark' and i>3: n='ltop'
            b.quad(M[n],[(x+a,y+c,z+e) for a,c,e in cs],[(0,0),(1,0),(1,1),(0,1)])
def house(V,x,y,z,w,d,h,wall='plank',st='stair',top='roof'):
    for i in range(w):
        for j in range(d):
            for k in range(h):
                if i in(0,w-1) or j in(0,d-1):
                    V[(x+i,y+j,z+k)]='bark' if i in(0,w-1) and j in(0,d-1) else ('cob' if k==0 else wall)
    for s in range(w//2+2):
        l,r=x-1+s,x+w-s; zz=z+h-1+s
        if l>r: break
        for j in range(-1,d+1):
            if l<r: V[(l,y+j,zz)]=st+'L'; V[(r,y+j,zz)]=st+'R'
            else: V[(l,y+j,zz)]=top
        for i in range(s,w-s):
            for j in (0,d-1): V.setdefault((x+i,y+j,zz),wall)
    for k in (1,2):
        V[(x+1,y,z+k)]=V[(x+w-2,y,z+k)]='win'
    V[(x,y+d//2,z+1)]=V[(x+w-1,y+d//2,z+1)]='win'
    V[(x+w//2,y,z)]=V[(x+w//2,y,z+1)]='bark'
def tree(V,x,y,z,h,leaf):
    for dz,r in ((-2,2),(-1,3),(0,2),(1,2),(2,1)):
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                if i*i+j*j<=r*r+1 and rng.random()<.92: V[(x+i,y+j,z+h+dz)]=leaf
    for k in range(h): V[(x,y,z+k)]='bark'
def torch(b,c,x,y):
    b.box(M['bark'],(x-.08,y-.08,1),(x+.08,y+.08,2.6)); b.box(M['win'],(x-.13,y-.13,2.6),(x+.13,y+.13,2.9))
    l=bpy.data.lights.new('t','POINT'); l.energy=110; l.color=(1,.56,.18); o=bpy.data.objects.new('t',l); c.objects.link(o); o.location=(x,y-.3,3.0)
def terrain(V,ox,xs,ys,hf,pathf):
    for x in range(*xs):
        for y in range(*ys):
            h=hf(x,y)
            for z in range(max(-1,h-3),h+1):
                V[(ox+x,y,z)]='snow' if h>=8 else ('grass' if z==h else 'dirt')
            if h==0 and pathf(x,y): V[(ox+x,y,0)]='path'
def plants(b,V,ox,n,xr,yr,kinds,p,size=(.55,.95)):
    for _ in range(n):
        x=int(rng.integers(*xr))+ox; y=int(rng.integers(*yr))
        if V.get((x,y,0))!='grass' or (x,y,1) in V or (x,y) in CLEAR: continue
        k=kinds[rng.choice(len(kinds),p=p)]; h=rng.uniform(*size)
        b.cross(SPM[k],x+.5+rng.uniform(-.25,.25),y+.5+rng.uniform(-.25,.25),1,1,h*(1.6 if k=='wheat' else 1))

# ---- set A: desa siang pastel
CLEAR={(x,y) for x in range(-5,1) for y in range(2,9)}
CA=coll('A'); VA={}; bA=Builder(CA)
def hA(x,y):
    if y>48: return max(1,int(3+(y-48)*.26+2.6*math.sin(x*.17)+2*math.sin(x*.41+y*.12)))
    if y>26: return max(0,int(1.2*math.sin(x*.21+1)+1.1*math.sin(y*.17)+(y-26)*.05))
    return int((abs(x)-12)*.3) if abs(x)>12 else 0
terrain(VA,0,(-55,56),(-6,76),hA,lambda x,y:abs(x-int(1.6*math.sin(y*.2))-1)<=1)
def gz(x,y): return hA(x,y)+1
for x,y,w,d,h in [(6,10,5,5,3),(-13,13,5,5,3),(-7,29,5,5,3),(8,30,7,5,3),(-21,29,5,4,3),(15,22,5,4,3),(1,42,5,4,3),(-16,40,6,5,3),(12,44,5,4,3),(-28,22,6,4,3)]:
    house(VA,x,y,gz(x,y),w,d,h)
for x,y,h,k in [(-10,8,5,'leafg'),(13,11,7,'leafp'),(-18,19,7,'leafp'),(17,36,7,'leafk'),(-12,45,6,'leafp'),(22,42,7,'leafp'),(-27,38,8,'leafk'),(-3,47,6,'leafg')]:
    tree(VA,x,y,gz(x,y),h,k)
for p in [(-4,7,1),(-4,7,2),(-3,7,1),(-4,8,1),(-5,9,1),(-5,9,2),(5,9,1)]: VA[p]='hay'
voxels(bA,VA)
plants(bA,VA,0,900,(-14,15),(0,30),['grass','lav','tp','tw','tr'],[.6,.18,.08,.07,.07])
plants(bA,VA,0,140,(-9,-3),(1,12),['wheat'],[1])
for x,y in [(-4.5,9.5),(5,8.5),(-6,20),(5.5,21),(-9,27)]: torch(bA,CA,x,y)
bA.done()

# ---- set B: senja ungu
CB=coll('B'); VB={}; bB=Builder(CB); OX=400
def hB(x,y):
    if y>58: return max(1,int(1+(y-58)*.5+4*math.sin(x*.19)+3*math.sin(x*.47+y*.13)))
    if y>26: return max(0,int(1.2*math.sin(x*.16)+(y-26)*.04))
    return int((abs(x)-16)*.15) if abs(x)>16 else 0
terrain(VB,OX,(-55,56),(-55,92),hB,lambda x,y:abs(x+2)<=0 and y<14)
house(VB,OX+6,10,1,6,5,4,'dplank','dstair','droof')
house(VB,OX-9,19,1,5,4,3)
house(VB,OX+5,-6,1,5,5,4,'plank')
for x,y,h in [(14,30,7),(-16,24,6)]: house(VB,OX+x,y,hB(x,y)+1,5,4,h,'brick')
for x in range(-30,31,5):
    xr=x+int(rng.integers(-2,3)); y=int(rng.integers(28,40)); tree(VB,OX+xr,y,hB(xr,y)+1,int(rng.integers(5,9)),'leafk' if rng.random()<.4 else 'leafp')
for _ in range(210):
    x=int(rng.integers(-48,49)); y=int(rng.integers(-44,58))
    if abs(x)<17 and -12<y<27: continue
    tree(VB,OX+x,y,hB(x,y)+1,int(rng.integers(3,7)),'leafk' if rng.random()<.25 else 'leafp')
voxels(bB,VB)
plants(bB,VB,OX,1500,(-16,17),(-10,27),['grass','lav','tp','tw'],[.42,.48,.05,.05],(.35,.7))
for x,y,k in [(3.4,4.2,'tw'),(4.1,5.0,'tw'),(2.8,3.4,'tp'),(-2.5,4.5,'tp'),(3.9,6.5,'tr'),(-4,6,'tw')]: bB.cross(SPM[k],OX+x,y,1,1.1,1.5)
for x,y in [(-3.2,10),(4.2,10.5),(6.5,8.6),(-8,17)]: torch(bB,CB,OX+x,y)
bB.done()

# ---------------- partikel ----------------
CF=coll('fx')
def clear_fx():
    for o in list(CF.objects):
        me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
Q=np.array([(-1,-1),(1,-1),(1,1),(-1,1)],float)
def bill(P,size,mat):
    if len(P)==0: return
    r=np.array(C['right']); u=np.array(C['up']); off=Q[:,0:1]*r+Q[:,1:2]*u
    v=P[:,None,:]+off[None]*np.broadcast_to(size,(len(P),))[:,None,None]
    mesh('fx',v.reshape(-1,3).tolist(),None,mat,CF)
CUBE=np.array([[c for c in cs] for d,cs in F],float).reshape(24,3)-.5
def cubes(P,size,mat,spin):
    if len(P)==0: return
    ca,sa=np.cos(spin),np.sin(spin); v=CUBE[None]*np.broadcast_to(size,(len(P),))[:,None,None]
    x,y,z=v[...,0],v[...,1],v[...,2]
    x,y=x*ca[:,None]-y*sa[:,None],x*sa[:,None]+y*ca[:,None]
    y,z=y*ca[:,None]-z*sa[:,None],y*sa[:,None]+z*ca[:,None]
    mesh('fx',(np.dstack([x,y,z])+P[:,None,:]).reshape(-1,3).tolist(),None,mat,CF)
E={'white':emat('e_white',(1,.96,1),2.2),'gold':emat('e_gold',(1,.62,.12),4),'orange':emat('e_or',(1,.22,.02),4),
   'red':emat('e_red',(.75,.03,.02),2.4),'pink':emat('e_pink',(1,.12,.45),2.6),'hot':emat('e_hot',(1,.75,.4),6),'rock':emat('e_rock',(.12,.03,.05),1),'c_land':emat('c_land',(.16,.5,.04),1.3),'c_sea':emat('c_sea',(.02,.12,.62),1.3),'c_pink':emat('c_pink',(.8,.06,.3),1.3)}
star_m=emat('star',(1,.97,1),1.0)
ST=rng.normal(size=(2600,3)); ST/=np.linalg.norm(ST,axis=1)[:,None]; STS=rng.choice([.55,.9,1.5],2600,p=[.72,.23,.05])
def unit(n,seed):
    v=np.random.default_rng(seed).normal(size=(n,3)); return v/np.linalg.norm(v,axis=1)[:,None]

# ---------------- karakter (skin HD + sendi siku/lutut) ----------------
raw=np.array(Image.open(os.path.join(HERE,'skin.png')).convert('RGBA'),float)
SH=raw.shape[0]; NEW=SH==64; SLIM=NEW and raw[20,54,3]==0; AW=3 if SLIM else 4; PX=.095; LEG=12*PX
def hd(a,k=8):
    h,w=a.shape[:2]; r=np.random.default_rng(5); up=lambda m: np.repeat(np.repeat(m,k,0),k,1)
    cell=np.ones((k,k)); cell[0]=1.17; cell[:,0]=1.1; cell[1,1:-1]=1.07; cell[-2,1:-1]=.93; cell[:,-1]=.86; cell[-1]=.8
    out=up(a); out[...,:3]=np.clip(out[...,:3]*(up(r.uniform(.93,1.07,(h,w)))*r.uniform(.96,1.04,(h*k,w*k))*np.tile(cell,(h,w)))[...,None],0,255)
    return out
skm=texmat('skin',hd(raw),.13,False)
def empty(c,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new('e',None); c.objects.link(o); o.parent=parent; o.location=loc; return o
def rects(uvo,w,h,d,r0,r1):
    u,v=uvo; n=r1-r0
    return {(-1,0,0):(u,v+d+r0,d,n),(0,-1,0):(u+d,v+d+r0,w,n),(1,0,0):(u+d+w,v+d+r0,d,n),(0,1,0):(u+2*d+w,v+d+r0,w,n),
            (0,0,1):(u+d,v,w,d) if r0==0 else (u+d+w,v,w,d),(0,0,-1):(u+d+w,v,w,d)}
def uvq(x,y,w,h): return [(x/64,1-(y+h)/SH),((x+w)/64,1-(y+h)/SH),((x+w)/64,1-y/SH),(x/64,1-y/SH)]
def part(c,parent,uvo,w,h,d,off,rows=None,mirror=False,grow=0):
    r0,r1=rows or (0,h); size=(w+2*grow,d+2*grow,r1-r0); R=rects(uvo,w,h,d,r0,r1); vs=[];uv=[]
    for dr,cs in F:
        key=(-dr[0],dr[1],dr[2]) if mirror else dr
        q=uvq(*R[key])
        if mirror: q=[q[1],q[0],q[3],q[2]]
        vs+=[tuple((off[i]+(p[i]-.5)*size[i])*PX for i in range(3)) for p in cs]; uv+=q
    mesh('p',vs,uv,skm,c).parent=parent
def layer(c,parent,uvo,w,h,d,off,thick,rows=None,mirror=False):
    # tiap piksel layer luar jadi balok 3D kecil
    r0,r1=rows or (0,h); size=np.array((w,d,r1-r0),float); R=rects(uvo,w,h,d,r0,r1); vs=[];uv=[]
    for dr,cs in F:
        if (dr==(0,0,1) and r0>0) or (dr==(0,0,-1) and r1<h): continue
        x,y,fw,fh=R[(-dr[0],dr[1],dr[2]) if mirror else dr]
        o=np.array(cs[0],float); es=np.array(cs[1],float)-o; et=np.array(cs[3],float)-o; nrm=np.array(dr,float)*thick
        for i in range(fw):
            for j in range(fh):
                if raw[y+j,x+i,3]<128: continue
                a=fw-1-i if mirror else i
                base=[np.array(off)+(o+es*((a+ds)/fw)+et*(1-(j+1-dt)/fh)-.5)*size for ds,dt in ((0,0),(1,0),(1,1),(0,1))]
                top=[p+nrm for p in base]
                mid=[((x+i+.5)/64,1-(y+j+.5)/SH)]*4
                vs+=[tuple(p*PX) for p in top]; uv+=uvq(x+i,y+j,1,1)
                for k in range(4):
                    m=(k+1)%4; vs+=[tuple(p*PX) for p in (base[k],base[m],top[m],top[k])]; uv+=mid
    if vs: mesh('l',vs,uv,skm,c).parent=parent
def rig(c):
    J={'root':empty(c)}
    J['hips']=empty(c,J['root'],(0,0,LEG)); J['torso']=empty(c,J['hips']); J['head']=empty(c,J['torso'],(0,0,LEG))
    part(c,J['head'],(0,0),8,8,8,(0,0,4)); layer(c,J['head'],(32,0),8,8,8,(0,0,4),.55)
    part(c,J['torso'],(16,16),8,12,4,(0,0,6))
    if NEW: layer(c,J['torso'],(16,32),8,12,4,(0,0,6),.35)
    for s_,n in ((-1,'R'),(1,'L')):
        J['a'+n]=empty(c,J['torso'],(s_*(4+AW/2)*PX,0,10*PX)); J['e'+n]=empty(c,J['a'+n],(0,0,-4*PX))
        J['l'+n]=empty(c,J['hips'],(s_*2*PX,0,0)); J['k'+n]=empty(c,J['l'+n],(0,0,-6*PX))
        mir=s_>0 and not NEW
        arm=(40,16) if s_<0 or not NEW else (32,48); leg=(0,16) if s_<0 or not NEW else (16,48)
        for jt,uvo,w,off,rows,g in (('a',arm,AW,(0,0,-1),(0,6),0),('e',arm,AW,(0,0,-3),(6,12),-.03),('l',leg,4,(0,0,-3),(0,6),0),('k',leg,4,(0,0,-3),(6,12),-.03)):
            part(c,J[jt+n],uvo,w,12,4,off,rows,mir,g)
        if NEW:
            oa=(40,32) if s_<0 else (48,48); ol=(0,32) if s_<0 else (0,48)
            for jt,uvo,w,off,rows in (('a',oa,AW,(0,0,-1),(0,6)),('e',oa,AW,(0,0,-3),(6,12)),('l',ol,4,(0,0,-3),(0,6)),('k',ol,4,(0,0,-3),(6,12))):
                layer(c,J[jt+n],uvo,w,12,4,off,.28,rows)
    return J
CHA,CHB=rig(CA),rig(CB)
def lamp(c,col,en,size):
    l=bpy.data.lights.new('k','AREA'); l.energy=en; l.color=col; l.size=size; o=bpy.data.objects.new('k',l); c.objects.link(o); return o
KEY={'A':(lamp(CA,(1,.9,.86),150,2.2),lamp(CA,(.62,.55,1),110,1.2)),'B':(lamp(CB,(1,.8,.9),80,2.2),lamp(CB,(.45,.55,1),110,1.2))}
def light_char(st,p):
    d=C['pos']-p; d.z=0; d.normalize(); side=Vector((-d.y,d.x,0))
    for o,loc in zip(KEY[st],(p+d*2.6+side*1.6+Vector((0,0,4.2)),p-d*1.6-side*1.2+Vector((0,0,3.8)))):
        o.location=loc; o.rotation_euler=(p+Vector((0,0,2))-loc).to_track_quat('-Z','Y').to_euler()

# ---- animasi
def ease(t,a,b):
    u=min(1,max(0,(t-a)/(b-a))); return u*u*(3-2*u)
def idle(t,pos,rz):
    br=math.sin(t*2.3); sw=math.sin(t*1.15)
    return dict(pos=Vector(pos),rz=rz,sway=sw*.03,bob=br*.008,torso=(br*.022,sw*.025,0),
        head=(math.sin(t*1.7)*.035,sw*.035,math.sin(t*.8)*.1),
        aR=(math.sin(t*2.3+.5)*.05,.08+br*.025,0),aL=(math.sin(t*2.3+1)*.05,-.08-br*.025,0),
        eR=(-.17-br*.04,0,0),eL=(-.17-br*.04,0,0),lR=(0,.03,0),lL=(0,-.03,0),kR=(.02,0,0),kL=(.02,0,0))
def blend(p,w,**kw):
    for k,v in kw.items(): p[k]=tuple(a+(b-a)*w for a,b in zip(p[k],v))
def walk(p,ph,amp):
    if amp<=0: return
    A=.55; s_,c_=math.sin(ph),math.cos(ph)
    blend(p,amp,lR=(A*s_,.02,0),lL=(-A*s_,-.02,0),kR=(.06+.95*max(0,-c_),0,0),kL=(.06+.95*max(0,c_),0,0),
          aR=(-A*.85*s_,.09,0),aL=(A*.85*s_,-.09,0),eR=(-.28-.35*max(0,s_),0,0),eL=(-.28-.35*max(0,-s_),0,0),
          torso=(.07,0,.09*s_),head=(-.02*math.cos(2*ph),0,-.06*s_))
    p['bob']+=(math.cos(A*s_)-1)*LEG*amp
def pose(J,p):
    J['root'].location=p['pos']; J['root'].rotation_euler=(0,0,p['rz']); J['hips'].location=(p['sway'],0,LEG+p['bob'])
    for k in ('torso','head','aR','aL','eR','eL','lR','lL','kR','kL'): J[k].rotation_euler=p[k]
def P_(bob=0,sway=0,torso=(0,0,0),head=(0,0,0),aR=(0,.08,0),aL=(0,-.08,0),eR=(-.15,0,0),eL=(-.15,0,0),lR=(0,.04,0),lL=(0,-.04,0),kR=(.03,0,0),kL=(.03,0,0)):
    return dict(bob=(bob,),sway=(sway,),torso=torso,head=head,aR=aR,aL=aL,eR=eR,eL=eL,lR=lR,lL=lL,kR=kR,kL=kL)
def mixp(a,b,w): return {k:tuple(x+(y-x)*w for x,y in zip(a[k],b[k])) for k in a}
ST_=dict(lL=(-.32,-.09,0),lR=(.22,.1,0),kL=(.32,0,0),kR=(.14,0,0))
WU=P_(-.05,-.06,(-.14,0,-.32),(.1,0,.3),(-2.62,0,.2),(-2.5,0,-.55),(-.6,0,0),(-.55,0,0),**ST_)
WU2=P_(-.03,-.09,(-.24,0,-.44),(.08,0,.4),(-2.98,0,.18),(-2.85,0,-.55),(-.7,0,0),(-.65,0,0),**ST_)
HIT=P_(-.13,.06,(.27,0,.14),(.08,0,-.1),(-.85,0,.5),(-.95,0,-.66),(-.2,0,0),(-.35,0,0),lL=(-.42,-.09,0),lR=(.3,.1,0),kL=(.62,0,0),kR=(.22,0,0))
FOL=P_(-.15,.09,(.4,0,.52),(.12,0,-.32),(-.45,0,.66),(-.58,0,-.5),(-.25,0,0),(-.45,0,0),lL=(-.46,-.09,0),lR=(.34,.1,0),kL=(.7,0,0),kR=(.24,0,0))
REL=P_(torso=(.02,0,0),aR=(-.12,.15,0),eR=(-.38,0,0),aL=(.04,-.1,0),eL=(-.16,0,0))
AWE=P_(sway=.03,torso=(-.09,0,-.05),head=(-.02,.07,0),aR=(-.1,.17,0),eR=(-.34,0,0),aL=(-1.45,-.28,-.3),eL=(-1.75,0,0))
HITS=(.42,1.08,1.75)
KEYS=[(0,mixp(REL,WU,.55),'io'),(.22,WU,'out'),(.42,HIT,'in'),(.57,mixp(HIT,WU,.2),'out'),(.88,WU,'io'),(1.08,HIT,'in'),(1.23,mixp(HIT,WU,.2),'out'),
      (1.54,WU2,'io'),(1.75,HIT,'in'),(2.0,FOL,'out'),(2.45,REL,'io'),(3.45,REL,'io'),(3.95,AWE,'back'),(4.6,AWE,'io'),(5.3,REL,'io')]
def E_(u,m):
    if m=='in': return u**2.4
    if m=='out': return 1-(1-u)**3
    if m=='back': return 1+2.2*(u-1)**3+1.2*(u-1)**2
    return u*u*u*(u*(u*6-15)+10)
def sample(t,k):
    if t<=KEYS[0][0]: return KEYS[0][1][k]
    for (a,pa,_),(b,pb,m) in zip(KEYS,KEYS[1:]):
        if t<=b:
            w=E_((t-a)/(b-a),m); return tuple(x+(y-x)*w for x,y in zip(pa[k],pb[k]))
    return KEYS[-1][1][k]
# jeda kecil antar bagian tubuh (overlapping action) biar luwes
LAG=dict(bob=.035,sway=.04,lR=.02,lL=.02,kR=.02,kL=.02,torso=.022,head=-.02,aR=0,aL=-.008,eR=-.006,eL=-.022)
CH=dict(pos=Vector((-.8,6.0,1)),rz=-1.18,turn=-3.55)
def act_a(t):
    p={k:sample(t+v,k) for k,v in LAG.items()}
    p['bob']=p['bob'][0]; p['sway']=p['sway'][0]
    p['pos']=CH['pos'].copy(); p['rz']=CH['rz']+(CH['turn']-CH['rz'])*E_(min(1,max(0,(t-2.45)/.8)),'io')
    br=math.sin(t*2.6); q=ease(t,2.2,2.6)
    p['torso']=(p['torso'][0]+br*.018*q,p['torso'][1],p['torso'][2])
    lead=ease(t,2.2,2.6)-ease(t,2.7,3.25); up=ease(t,2.5,3.05)
    h=p['head']; p['head']=(h[0]-.48*up+.03*br*up,h[1],h[2]-.85*lead)
    walk(p,(t-2.45)*9.5,.42*(ease(t,2.45,2.65)-ease(t,3.0,3.3)))
    return p
def keyed(J,fn,t):
    for fr in (0,1,2):
        pose(J,fn(t+(fr-1)/FPS))
        for o in J.values():
            o.keyframe_insert('location',frame=fr); o.keyframe_insert('rotation_euler',frame=fr)
    sc.frame_set(1)
# ---- kapak (pixel art sendiri, diekstrusi 3D)
paltex=texmat('axe',np.repeat(np.repeat(arr([(92,62,32),(138,98,52),(74,74,90),(196,198,212),(248,250,255)])[None],8,0),8,1),.14,False)
AX={}
for u in range(16): AX[(u,0)]=1 if u%3 else 0; AX[(u,1)]=0
for w_,(a_,b_) in {-2:(11,13),-1:(10,14),0:(10,14),1:(10,14),2:(10,14),3:(9,15),4:(9,15),5:(10,14)}.items():
    for u in range(a_,b_+1): AX[(u,w_)]=4 if w_>=4 else (2 if u in(a_,b_) or w_==-2 else 3)
def voxel_item():
    s_=.098; vs=[]; uv=[]
    for (u,w_),c in AX.items():
        ctr=(0,-(u-3)*s_,-w_*s_); size=(s_*(1.3 if c>1 else 1.1),s_,s_)
        for d,cs in F:
            vs+=[tuple(ctr[i]+(q[i]-.5)*size[i] for i in range(3)) for q in cs]; uv+=[((c+.5)/5,.5)]*4
    o=mesh('kapak',vs,uv,paltex,CA); o.parent=CHA['eR']; o.location=(0,0,-5.2*PX); return o
AXE=voxel_item()
# posisikan karakter supaya mata kapak pas mengenai batang
TX,TY=-3,5
pose(CHA,act_a(HITS[2])); bpy.context.view_layer.update()
tip=AXE.matrix_world@Vector((0,-9*.098,-5*.098))
move=Vector((TX+1.0,TY+.5,tip.z))-tip; move.z=0; CH['pos']+=move
CZ=int(math.floor(tip.z)); HITPT=Vector((TX+1.02,TY+.5,tip.z))
print('posisi karakter',tuple(round(v,2) for v in CH['pos']),'kapak z',round(tip.z,2),'blok',CZ)
VT={}
for dz,(x0,x1,y0,y1) in {5:(-2,1,-1,1),6:(-2,1,-1,2),7:(-1,1,-1,1),8:(-1,0,0,1)}.items():
    for i in range(x0,x1+1):
        for j in range(y0,y1+1):
            if not (i in(x0,x1) and j in(y0,y1) and (i+j+dz)%2): VT[(TX+i,TY+j,dz)]='leafg'
for z in range(1,7):
    if z!=CZ: VT[(TX,TY,z)]='bark'
TREE=bpy.data.objects.new('pohon',None); CA.objects.link(TREE)
bt=Builder(CA); voxels(bt,VT)
for o in bt.done(): o.parent=TREE
bk=Builder(CA); voxels(bk,{(TX,TY,CZ):'bark'}); BLOCK=bk.done()
def crack_tex(n):
    from PIL import ImageDraw
    im=Image.new('RGBA',(32,32),(0,0,0,0)); d=ImageDraw.Draw(im); r=np.random.default_rng(21)
    for i in range(n):
        x,y=16.0,16.0; a=i*2.4+r.random()
        for _ in range(5):
            a+=r.uniform(-.8,.8); nx,ny=x+math.cos(a)*3.6,y+math.sin(a)*3.6; d.line((x,y,nx,ny),fill=(20,10,4,235),width=2); x,y=nx,ny
    return np.array(im,float)
CRK=[]
for n in (3,7,11):
    m=texmat(f'crk{n}',crack_tex(n),0,True); cb=Builder(CA)
    cb.box(m,(TX-.006,TY-.006,CZ-.006),(TX+1.006,TY+1.006,CZ+1.006)); CRK+=cb.done()
def solid(c): return texmat('solid%d_%d_%d'%c,np.zeros((4,4,3))+c,.1)
CHIP=[solid((186,142,88)),solid((96,68,40)),solid((140,104,62))]
def chop_fx(t):
    broken=t>=HITS[2]
    for o in BLOCK: o.hide_render=broken
    for i,o in enumerate(CRK): o.hide_render=broken or not (HITS[i]<=t and (i==2 or t<HITS[i+1]))
    sh=Vector((0,0,0))
    for h_ in HITS:
        u=t-h_
        if u>=0: sh+=Vector((-.9,-.4,0))*(.06*math.exp(-9*u)*math.sin(55*u))
    TREE.location=sh
    g=np.array((0,0,-9.0))
    for k,h_ in enumerate(HITS):
        u=t-h_
        if 0<=u<.75:
            r=np.random.default_rng(50+k); n=26
            v=r.uniform((.4,-2.0,.2),(3.0,1.6,3.4),(n,3)); Pp=np.array(HITPT)+v*u+.5*g*u*u; Pp[:,2]=np.maximum(Pp[:,2],1.04)
            sz=r.uniform(.04,.11,n)*min(1,(.75-u)*4)
            for i in range(3): cubes(Pp[i::3],sz[i::3],CHIP[i],(r.random(n)*6+u*11)[i::3])
        if 0<=u<.09:
            r=np.random.default_rng(60+k); bill(np.array(HITPT)+r.normal(0,.16,(22,3))*(.3+u*12),.035*(1-u/.09),E['hot'])
    u=t-HITS[2]
    if 0<=u<1.2:
        r=np.random.default_rng(70); n=90; st=np.array((TX,TY,CZ))+r.random((n,3))
        v=(st-np.array((TX+.5,TY+.5,CZ+.5)))*r.uniform(1.5,4.5,(n,1))+(0,0,1.2)
        Pp=st+v*u+.5*g*u*u; Pp[:,2]=np.maximum(Pp[:,2],1.05); sz=r.uniform(.07,.17,n)*min(1,(1.2-u)*2.2)
        for i in range(3): cubes(Pp[i::3],sz[i::3],CHIP[i],(r.random(n)*6+min(u,.6)*8)[i::3])
    if u>=0:
        # item balok kecil: loncat keluar, mantul, lalu melayang berputar
        a=min(u,.55)/.55
        pos=Vector((TX+.5,TY+.5,CZ+.4)).lerp(Vector((TX+1.5,TY-.35,1.32)),a); pos.z+=1.1*math.sin(a*math.pi)*(1-a*.4)
        if a>=1: pos.z=1.34+.07*math.sin((u-.55)*4.5)+.18*abs(math.sin((u-.55)*9))*math.exp(-(u-.55)*5)
        R_=Matrix.Rotation(u*3.2,3,'Z'); size=.36
        for i,(d,cs) in enumerate(F):
            vs=[tuple(pos+R_@Vector([(q[j]-.5)*size for j in range(3)])) for q in cs]
            mesh('fx',vs,[(0,0),(1,0),(1,1),(0,1)],M['ltop' if i>3 else 'bark'],CF)

def act_b(t):
    rz=float(kf(t,[(7.3,-1.2),(8.3,-1.0),(9.15,-.8),(9.95,math.pi)]))
    y=float(kf(t,[(9.9,5.9),(11.1,7.5)]))
    p=idle(t,(401,y,1),rz)
    p['pos'].y=y if t>9.9 else float(kf(t,[(9.15,5.2),(9.9,5.9)]))
    p['pos'].y=5.2 if t<=9.15 else p['pos'].y
    look=ease(t,7.7,8.5)-ease(t,9.1,9.6); blend(p,look,head=(-.36,.08,.16),torso=(-.05,0,0))
    h=ease(t,8.0,8.6)-ease(t,9.0,9.55); blend(p,h,aR=(-.55,-.12,0),eR=(-1.55,-.6,0))
    walk(p,t*10,.5*(ease(t,9.15,9.3)-ease(t,9.75,9.95)))
    walk(p,(y-5.9)/2.2*2*math.pi,ease(t,9.9,10.15)-ease(t,10.8,11.15))
    blend(p,ease(t,10.9,11.5),head=(-.3,0,.1),torso=(-.05,0,0))
    w=ease(t,11.25,11.85); o=math.sin((t-11.25)*9.5)
    blend(p,w,aR=(-.18,2.35+.08*o,0),eR=(-.1,.5+.5*o,0),torso=(-.05,-.08,0),head=(-.28,.14,.12),aL=(.08,-.18,0))
    return p

# ---------------- planet ----------------
CP=coll('planet')
NLON,NLAT=192,96; TW,TH_=384,192
lon=(np.arange(TW)+.5)/TW*2*np.pi; lat=((np.arange(TH_)+.5)/TH_-.5)*np.pi
LO,LA=np.meshgrid(lon,lat); P3=np.dstack([np.cos(LA)*np.cos(LO),np.cos(LA)*np.sin(LO),np.sin(LA)])
def fbm(seed,f,oct=5):
    r=np.random.default_rng(seed); s=0; a=1
    for o in range(oct):
        for _ in range(3):
            k=r.normal(size=3); k/=np.linalg.norm(k); j=r.normal(size=3); j/=np.linalg.norm(j)
            s=s+a*np.sin(P3@k*f*1.8**o+r.random()*6+1.6*np.sin(P3@j*f*1.8**o*.8))
        a*=.66
    return s/np.std(s)
gi=np.arange(110)+.5; th_=np.arccos(1-2*gi/110); ph_=gi*2.39996
pts=np.c_[np.sin(th_)*np.cos(ph_),np.sin(th_)*np.sin(ph_),np.cos(th_)]+rng.normal(0,.045,(110,3)); pts/=np.linalg.norm(pts,axis=1)[:,None]
jit=P3+.035*np.dstack([fbm(31,9,3),fbm(32,9,3),fbm(33,9,3)]); jit/=np.linalg.norm(jit,axis=2)[...,None]
dd=np.sort(1-jit@pts.T,axis=2); crack=(np.sqrt(2*dd[...,1])-np.sqrt(2*dd[...,0]))<.022
def planet(name,seed,ocean,lands,cloud,atmo,clouds=.8,lights=.004,sea=.15):
    land=fbm(seed,2.6); hue=fbm(seed+1,4.2); cl=fbm(seed+2,4.5,6); r=np.random.default_rng(seed)
    p=np.zeros((TH_,TW,3))+ocean[0]; p[land<-.6]=ocean[1]; p[land>sea-.15]=ocean[2]
    L_=land>sea; p[L_]=lands[0]
    for i,t in enumerate((-.5,.3,.9)): p[L_&(hue>t)]=lands[i+1]
    p+=r.integers(-16,17,(TH_,TW,1))
    w=(cl>clouds)&(r.random((TH_,TW))<np.clip((cl-clouds)*1.1+.35,0,1)); p[w]=cloud
    city=L_&(r.random((TH_,TW))<lights*18*(fbm(seed+3,6)>1.0)); p[city]=(255,214,90)
    root=empty(CP)
    tex=load('pl_'+name,p); ck=load('ck_'+name,np.repeat((crack*255)[...,None],3,2))
    mt,N,L=newmat(name)
    def tn(im):
        t=N.new('ShaderNodeTexImage'); t.image=im; t.interpolation='Closest'; return t
    def mix(f,a,b):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'
        for i,v in ((0,f),(6,a),(7,b)):
            if isinstance(v,(float,int,tuple)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[2]
    def vm(op,a,b=None):
        n=N.new('ShaderNodeVectorMath'); n.operation=op; L.new(a,n.inputs[0])
        if b is not None: L.new(b,n.inputs[1])
        return n
    def mr(src,a,b,c,d):
        n=N.new('ShaderNodeMapRange'); L.new(src,n.inputs['Value'])
        for k,v in (('From Min',a),('From Max',b),('To Min',c),('To Max',d)): n.inputs[k].default_value=v
        return n.outputs['Result']
    col=tn(tex).outputs['Color']
    geo=N.new('ShaderNodeNewGeometry'); sun=N.new('ShaderNodeCombineXYZ')
    for i,v in enumerate((-.5,-.68,.53)): sun.inputs[i].default_value=v
    dot=vm('DOT_PRODUCT',geo.outputs['Normal']); L.new(sun.outputs[0],dot.inputs[1])
    sc_=vm('SCALE',col); L.new(mr(dot.outputs['Value'],-.35,1,.16,1.08),sc_.inputs['Scale'])
    lw=N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=.5
    c1=mix(mr(lw.outputs['Facing'],.55,1,0,.62),sc_.outputs[0],(*atmo,1))
    cv=N.new('ShaderNodeValue'); cv.outputs[0].default_value=0
    mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; L.new(tn(ck).outputs['Color'],mm.inputs[0]); L.new(cv.outputs[0],mm.inputs[1])
    c2=mix(mm.outputs[0],c1,(2.4,.14,.015,1))
    e=N.new('ShaderNodeEmission'); L.new(c2,e.inputs[0]); finish(N,L,e.outputs[0])
    lv=(land>.15).astype(float)+(land>.9)
    vs=[];uv=[]
    def vert(i,j):
        a=i/NLON*2*math.pi; b=(j/NLAT-.5)*math.pi
        r_=1+.016*lv[min(j*2,TH_-1),(i*2)%TW]
        return (r_*math.cos(b)*math.cos(a),r_*math.cos(b)*math.sin(a),r_*math.sin(b))
    for j in range(NLAT):
        for i in range(NLON):
            for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1)): vs.append(vert(a,b)); uv.append((a/NLON,b/NLAT))
    surf=mesh(name,vs,uv,mt,CP); surf.parent=root
    hm,N,L=newmat(name+'h'); lw=N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=.5
    rp=N.new('ShaderNodeValToRGB'); L.new(lw.outputs['Facing'],rp.inputs[0]); el=rp.color_ramp.elements
    el[0].position=.35; el[0].color=(0,0,0,1); el[1].position=1; el[1].color=(0,0,0,1)
    q=el.new(.65); q.color=(.42,.42,.42,1)
    e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*atmo,1); e.inputs[1].default_value=1.0
    finish(N,L,e.outputs[0],rp.outputs[0])
    halo=mesh(name+'h',[tuple(c*1.075 for c in v) for v in vs],None,hm,CP); halo.parent=root
    return dict(root=root,surf=surf,halo=halo,crack=cv)
PL={'pastel':planet('pastel',4,[(92,146,245),(112,108,232),(84,204,238)],[(70,214,160),(246,108,204),(150,222,80),(250,208,100)],(255,250,255),(.6,.55,1),.75,.012,-.3),
    'earth':planet('earth',8,[(28,72,190),(16,44,140),(40,116,220)],[(70,196,46),(132,230,48),(40,150,52),(206,214,80)],(238,246,255),(.28,.66,1),.7,.011),
    'pink':planet('pink',19,[(52,78,196),(40,44,150),(70,130,220)],[(238,64,170),(255,120,196),(120,216,80),(246,200,70)],(246,224,250),(.45,.55,1),1.05,.011)}

# ---------------- langit, lampu, kamera ----------------
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; N=wd.node_tree.nodes; L=wd.node_tree.links
tc=N.new('ShaderNodeTexCoord'); sx_=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sx_.inputs[0])
ramp=N.new('ShaderNodeValToRGB'); L.new(sx_.outputs['Z'],ramp.inputs[0]); cr=ramp.color_ramp
cr.elements[0].position=0; cr.elements[1].position=.62; cr.elements.new(.24); L.new(ramp.outputs[0],N['Background'].inputs[0])
def sun(col,en,rot):
    l=bpy.data.lights.new('s','SUN'); l.angle=.06; o=bpy.data.objects.new('s',l); sc.collection.objects.link(o); o.rotation_euler=[math.radians(a) for a in rot]; return l
S1,S2=sun(0,0,(50,0,-40)),sun(0,0,(60,0,120))
cam=bpy.data.cameras.new('c'); cam.sensor_width=36; cam.clip_end=6000
CAM=bpy.data.objects.new('c',cam); sc.collection.objects.link(CAM); sc.camera=CAM
C={}
def set_cam(pos,tgt,lens,roll=0,focus=0,fstop=.8):
    pos=Vector(pos); R=(Vector(tgt)-pos).normalized().to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(roll,3,'Z')
    CAM.location=pos; CAM.rotation_euler=R.to_euler(); cam.lens=lens
    cam.dof.use_dof=focus>0
    if focus: cam.dof.focus_distance=focus; cam.dof.aperture_fstop=fstop
    C.update(pos=pos,R=R,right=R.col[0].copy(),up=R.col[1].copy(),fwd=-R.col[2],th=18/lens)
def at(sx,sy,d): return C['pos']+(C['fwd']+C['right']*(sx*C['th'])+C['up']*(sy*C['th']))*d
def kf(t,keys):
    if t<=keys[0][0]: return np.array(keys[0][1],float)
    for (a,va),(b,vb) in zip(keys,keys[1:]):
        if t<=b:
            u=(t-a)/(b-a); u=u*u*(3-2*u); return np.array(va,float)*(1-u)+np.array(vb,float)*u
    return np.array(keys[-1][1],float)

# ---------------- teks 3D ----------------
CT=coll('text')
FONT=bpy.data.fonts.load(os.path.join(HERE,'font.ttf'))
class Word:
    def __init__(s,text,col=(1,.9,.7),edge=(.07,.02,.15),ea=.85):
        def curve(off,ext):
            cu=bpy.data.curves.new(text,'FONT'); cu.body=text; cu.font=FONT; cu.size=1; cu.align_x='CENTER'; cu.align_y='CENTER'
            cu.offset=off; cu.extrude=ext; cu.bevel_depth=.008 if not off else 0
            o=bpy.data.objects.new(text,cu); CT.objects.link(o); return o
        s.o=curve(0,.1); s.b=curve(.038,.01); s.o.hide_render=s.b.hide_render=True
        m,N,L=newmat('tx'); lw=N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=.5
        mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(lw.outputs['Facing'],mx.inputs[0])
        mx.inputs[6].default_value=(col[0]*1.12,col[1]*1.1,col[2]*1.1,1); mx.inputs[7].default_value=(col[0]*.45,col[1]*.3,col[2]*.45,1)
        e=N.new('ShaderNodeEmission'); L.new(mx.outputs[2],e.inputs[0]); s.am=finish(N,L,e.outputs[0])
        s.o.data.materials.append(m)
        m2,N,L=newmat('txe'); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*edge,1); s.ea=ea; s.am2=finish(N,L,e.outputs[0]); s.b.data.materials.append(m2)
        s.pts=None
    def points(s,n=850):
        if s.pts is None:
            me=bpy.data.meshes.new_from_object(s.o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            me.calc_loop_triangles(); V=np.array([v.co for v in me.vertices])
            T=np.array([t.vertices for t in me.loop_triangles if t.normal.z>.9])
            a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)
            i=rng.choice(len(T),n,p=ar/ar.sum()); u=rng.random((n,1)); v=rng.random((n,1)); f=u+v>1; u[f]=1-u[f]; v[f]=1-v[f]
            s.pts=a[i]+(b[i]-a[i])*u+(c[i]-a[i])*v; bpy.data.meshes.remove(me)
        return s.pts
    def show(s,sx,sy,size,d,alpha=1,rot=(0,0,0),scatter=0,seed=1):
        em=size*C['th']*d
        R=C['R']@Matrix.Rotation(rot[0],3,'X')@Matrix.Rotation(rot[1],3,'Y')@Matrix.Rotation(rot[2],3,'Z')
        loc=at(sx,sy,d)
        for o,back in ((s.o,0),(s.b,-.13)):
            o.location=loc+R@Vector((0,0,back*em)); o.rotation_euler=R.to_euler(); o.scale=(em,em,em)
            o.hide_render=alpha<=.01
        s.am.inputs[0].default_value=float(np.clip(alpha,0,1)); s.am2.inputs[0].default_value=float(np.clip(alpha,0,1))*s.ea
        if scatter>0:
            W=np.array(R)@(s.points().T*em)+np.array(loc)[:,None]; W=W.T
            r=np.random.default_rng(seed); n=len(W); k=scatter**1.4
            drift=np.array(C['right'])*r.uniform(.1,1.0,(n,1))+np.array(C['up'])*r.uniform(-.25,.55,(n,1))+np.array(C['fwd'])*r.uniform(-.3,.3,(n,1))
            W=W+drift*k*em*3.2+r.normal(0,.12,(n,3))*k*em
            keep=r.random(n)<min(1,scatter*5)*(1-scatter*.75)
            bill(W[keep],em*.011*(1.3-scatter*.5),E["white"])
W={k:Word(t) for k,t in [('dont',"DON'T"),('they','THEY'),('know','KNOW'),('its',"IT'S"),('itsthe',"IT'S THE"),('end','END'),('of','OF'),('ofthe','OF THE'),('world','WORLD'),('good','GOOD'),('bye','BYE'),('good2','GOOD'),('bye2','BYE')]}
for k,t in [('it','IT'),('ended','ENDED'),('when','WHEN'),('you','YOU'),('said','SAID')]: W[k]=Word(t,(1,.95,.96),(.16,.04,.3))
W['follow']=Word('+ follow @ymzzzoff',(1,1,1),(.75,.1,.42),.95)

# ---------------- timeline ----------------
def planetA_set(t): return kf(t,[(0,(.45,.46,.58)),(3,(.40,.43,.57)),(4.2,(.27,.08,.54)),(5.0,(0,-.26,.50)),(5.7,(0,-.6,.60)),(6.0,(0,-.82,.9)),(6.25,(0,-1.5,2.2))])
def earth_land(t): return kf(t,[(9.2,(0,.40,.60)),(12.6,(0,.45,.66)),(13.4,(0,.46,.76)),(14.25,(.1,.56,.75))])
def sp_earth(t): return kf(t,[(14.25,(.1,.56,.75)),(15.2,(.47,.48,.53)),(17.0,(.42,.42,.55)),(17.4,(.34,.33,.55)),(19.5,(.30,.28,.55)),(21.0,(.13,.11,.54)),(21.5,(.04,.04,.45))])
def sp_pink(t): return kf(t,[(14.25,(-1.35,-1.6,.6)),(15.2,(-.47,-.52,.55)),(17.0,(-.43,-.46,.56)),(17.4,(-.33,-.35,.57)),(19.5,(-.29,-.31,.57)),(21.0,(-.13,-.12,.55)),(21.5,(-.04,-.04,.45))])
def show_planet(name,v,d,t,crack=0):
    p=PL[name]; sx,sy,r=v; p['root'].location=at(sx,sy,d); rad=r*C['th']*d; p['root'].scale=(rad,rad,rad)
    p['root'].rotation_euler=(.42,.18,t*.09+{'pastel':2.0,'earth':.6,'pink':4.1}[name])
    p['crack'].outputs[0].default_value=float(crack); p['surf'].hide_render=p['halo'].hide_render=False
    return p['root'].location.copy(),rad

def words(t):
    for w in W.values(): w.o.hide_render=w.b.hide_render=True
    def put(k,t0,t1,sx,sy,size,d,rot=(0,0,0),dis=None,asm=0,fade=0,pop=True):
        if not t0<=t<t1: return
        a=1.0; sc_=0; k_=min(1,(t-t0)/.16) if pop else 1
        e=1-(1-k_)**3; size=size*(1.28-.28*e); sy=sy-(1-e)*.04; a=min(1,.25+k_)
        rot=(rot[0]+(1-e)*.55,rot[1]+.07*math.sin(t*1.7),rot[2])
        if asm and t<t0+asm: u=(t-t0)/asm; sc_=1-u; a=max(0,(u-.55)/.45)
        if dis and t>dis: sc_=(t-dis)/(t1-dis); a=max(0,1-sc_*3.2)
        if fade and t>t1-fade: a*=(t1-t)/fade
        W[k].show(sx,sy,size,d,a,rot,sc_,len(k)*7+1)
    put('dont',0,.72,.45,.40,.26,4.4,pop=False); put('they',.72,1.65,.46,.40,.27,4.4,fade=.14); put('know',1.68,2.98,.46,.39,.26,4.4)
    pv=planetA_set(t)
    put('its',2.98,3.22,pv[0],pv[1]+.08,.19,4.4); put('itsthe',3.22,4.75,pv[0],pv[1]+.08,.19,4.4,fade=.2,pop=False)
    put('end',3.45,4.75,pv[0],pv[1]-.17,.30,4.4,fade=.2)
    z=pv[2]/.52
    put('of',4.76,5.0,pv[0]-.08,pv[1]-.08*z,.17*z,4.4); put('ofthe',5.0,6.22,pv[0],max(pv[1]-.08*z,-.48),min(.17*z,.22),4.4,pop=False)
    put('world',5.28,6.22,pv[0],max(pv[1]-.30*z,-.74),min(.21*z,.27),4.4,fade=.15)
    put('it',6.48,7.75,0,.70,.23,4 if t<7.2 else 6,dis=7.45); put('ended',6.68,7.75,0,.44,.27,4 if t<7.2 else 6,dis=7.45,asm=.3,pop=False)
    d=6 if t<9.6 else 5
    put('when',7.74,11.0,-.27,.69,.25,d,dis=10.45); put('you',8.24,11.0,.37,.69,.25,d,dis=10.45); put('said',8.74,11.0,0,.43,.31,d,dis=10.45)
    u=float(kf(t,[(14.15,0),(14.75,1)]))
    gx,gy=.02+.45*u,.42+.2*u
    put('good',11.42,14.75,gx,gy,.27*(1-.3*u),3.5,(0,.75*u,-.55*u),asm=.4,fade=.2,pop=False)
    put('bye',13.68,14.75,gx-.03*u,gy-.27*(1-.3*u),.29*(1-.3*u),3.5,(0,.75*u,-.55*u),fade=.2)
    a=sp_earth(t); b=sp_pink(t)
    put('good2',15.2,17.4,a[0],a[1]-.02,.23,20,fade=.2); put('bye2',15.25,17.4,b[0],b[1]-.05,.29,20,fade=.2)
    put('follow',9.3,10.6,-.52,-.90,.075,5,fade=.15)

def update(t):
    clear_fx()
    st='A' if t<6.25 else 'B' if t<14.25 else 'S'
    CA.hide_render=st!='A'; CB.hide_render=st!='B'
    for p in PL.values(): p['surf'].hide_render=p['halo'].hide_render=True
    shake=lambda a: Vector((math.sin(t*37)+.6*math.sin(t*61),math.sin(t*43+1),math.sin(t*53+2)))*a
    hand=Vector((math.sin(t*2.1)*.05+math.sin(t*5.3)*.012,0,math.sin(t*2.7)*.035))
    star_a=0; sky=[(0,0,0)]*3; s1=((1,.76,.52),4.2); s2=((.6,.45,1),1.4)
    day=[(1,.64,.80),(.62,.47,.93),(.17,.21,.72)]; dusk=[(.78,.27,.76),(.27,.13,.74),(.045,.055,.36)]
    black=[(.006,.003,.012),(.003,.003,.008),(.002,.002,.006)]
    if st=='A':
        pos=kf(t,[(0,(-.55,-.9,3.0)),(1.75,(-.45,-.55,2.95)),(3.2,(-.1,-1.2,3.15)),(4.2,(.2,-.6,3.3)),(5.0,(2.8,-.5,3.7)),(6.25,(2.8,.2,4.2))])
        tgt=kf(t,[(0,(-.5,10,5.3)),(1.75,(-.55,10,5.2)),(3.2,(0,10,5.9)),(4.2,(0,10,6.0)),(5.0,(2.8,10,15.5)),(6.25,(2.8,10,17))])
        kick=sum(.035*math.exp(-11*(t-h_)) for h_ in HITS if t>=h_)
        set_cam(Vector(pos)+hand+shake(kick),Vector(tgt),28,float(kf(t,[(0,-.025),(2,.018),(4,-.012),(6,0)])),focus=7.0 if t<4.6 else 0,fstop=1.4)
        sky=[tuple(kf(t,[(5.0,day[i]),(5.45,((.55,.32,.72),(.19,.1,.45),(.04,.035,.2))[i]),(5.85,black[i])])) for i in range(3)]
        star_a=float(kf(t,[(5.3,0),(5.9,1)]))
        set_haze((.74,.52,.9),24,105,.68)
        keyed(CHA,act_a,t); light_char('A',CH['pos']); chop_fx(t)
        show_planet('pastel',planetA_set(t),175,t)
    elif st=='B':
        keys=[(6.25,(400,-44,66)),(6.75,(398,-18,22)),(7.35,(396.4,.0,3.5)),(9.15,(397.4,-.8,3.7)),(9.9,(400,-1.0,3.9)),(12.55,(400.2,-1.8,4.05)),(13.0,(400.6,-8,8.5)),(13.5,(401,-13,15)),(14.25,(401,-14,23))]
        tk=[(6.25,(400,8,0)),(6.75,(400,10,1)),(7.35,(400.5,7,3.25)),(9.15,(400.8,7,3.7)),(9.9,(400,12,5.2)),(12.55,(400,12,5.35)),(13.0,(400.4,18,9)),(13.5,(400,30,17)),(14.25,(400,30,52))]
        lens=float(kf(t,[(6.25,22),(7.35,39),(9.15,40),(9.9,29)]))
        pos=Vector(kf(t,keys)); tgt=Vector(kf(t,tk))
        set_cam(pos+hand,tgt,lens,float(kf(t,[(6.25,.35),(7.3,0),(8.2,.03),(9.2,-.03),(10,0),(14.2,.06)])),focus=7.2 if 7.35<t<9.2 else 0,fstop=1.4)
        sky=[tuple(kf(t,[(13.45,dusk[i]),(13.9,((.28,.07,.4),(.08,.045,.3),(.012,.014,.11))[i]),(14.25,black[i])])) for i in range(3)]
        star_a=float(kf(t,[(9,.25),(13.6,.35),(14.2,1)]))
        s1=((1,.55,.72),2.6); s2=((.38,.35,1),2.1)
        hz=float(kf(t,[(6.25,1),(7.35,0)]))
        set_haze((.4,.22,.8),30+50*hz,135+110*hz,.66)
        keyed(CHB,act_b,t); light_char('B',act_b(t)['pos'])
        if t>=9.15: show_planet('earth',earth_land(t),190,t)
    else:
        sh=float(kf(t,[(17.35,0),(17.45,.35),(18.3,0),(20,0),(21.3,.5),(21.9,0)]))
        set_cam(Vector((0,0,3000))+shake(sh),Vector((0,100,3000)),35,float(kf(t,[(14.25,.06),(16,-.02),(19,.03),(23,-.12)])))
        sky=black; star_a=1
        crack=kf(t,[(17.5,0),(19.4,1),(21,1.3)])
        ea=sp_earth(t); pk=sp_pink(t)
        if t<21.38:
            ca,ra=show_planet('earth',ea,60,t,crack); cb,rb=show_planet('pink',pk,60,t,crack)
        mid=np.array(at(0,0,60-9)); R0=C['th']*60
        ax=np.array(C['right']+C['up']).astype(float); ax/=np.linalg.norm(ax)
        if 17.3<=t<21.7:
            tau=t-17.3; n=4200; v=unit(n,5); v=v-ax*(v@ax)[:,None]*.8; r=np.random.default_rng(6)
            spd=r.random((n,1))**.7; Pp=mid+v*spd*R0*1.05*(1-math.exp(-1.4*tau))+r.normal(0,.25,(n,3))*min(1,tau)
            fade=max(0,1-tau/4.6); size=R0*.0042*r.uniform(.5,2.0,n)*fade
            for i,k in enumerate(('orange','red','gold','hot')): bill(Pp[i::4],size[i::4],E[k])
        if 17.35<=t<19.6:
            u=(t-17.35)/2.25
            for i,(r_,al) in enumerate(((1.0,.8),(.68,.5))):
                sh_=unit(9000,20+i); view=np.array(C['fwd'])
                edge=sh_-view*(sh_@view)[:,None]; edge/=np.linalg.norm(edge,axis=1)[:,None]
                tilt=np.array(C['right'])*.45*(i*2-1)
                rim=edge*(1-.06*np.abs(unit(9000,40+i)[:,0:1]))+edge@tilt[:,None]*view
                keep=int(9000*(1-u)*al)
                bill(mid+rim[:keep]*R0*r_*(1.15*(1-(1-u)**3)+.05),R0*.0028,E['pink'])
        if 19.3<=t<21.9:
            u=(t-19.3)/2.1; N_=5200; n=int(N_*min(1,u*1.2)); r=np.random.default_rng(9); d_=unit(N_,8)
            perp=np.cross(ax,np.array(C['fwd'])); perp/=np.linalg.norm(perp); fw=np.array(C['fwd'])
            rad=r.random((N_,1))**.6; out=max(0,t-21.0)*R0*1.6
            lump=1+.35*np.sin(d_[:,0:1]*7+t*5)*np.sin(d_[:,1:2]*6-t*4)
            Pp=mid+(perp*(d_[:,0:1]*R0*(.1+.5*u))+ax*(d_[:,1:2]*R0*(.07+.32*u))+fw*(d_[:,2:]*R0*.25))*rad*lump-fw*R0*.24*u
            Pp=Pp+d_*out*(r.random((N_,1))+.2)+r.normal(0,.01*R0,(N_,3))*math.sin(t*19)
            size=R0*.021*r.uniform(.35,1.5,N_)*(.55+.6*u)*(1 if t<21.5 else max(0,(21.9-t)/.4))
            core=rad[:,0]<.42; pick_=r.random(N_)
            for k,m in (('hot',core&(pick_<.55)),('gold',core&(pick_>=.55)),('orange',~core&(pick_<.5)),('red',~core&(pick_>=.5)&(pick_<.82)),('rock',~core&(pick_>=.82))):
                m=m.copy(); m[n:]=False; cubes(Pp[m],size[m],E[k],(np.arange(N_)*.7+t*2)[m])
            if t>20.0:
                v_=(t-20.0); d2=unit(700,15); r2=np.random.default_rng(16)
                Pc=mid+d2*R0*(.3+v_*r2.uniform(.25,1.1,(700,1)))
                sz=R0*.02*r2.uniform(.4,1.6,700)*max(0,1-v_/1.7)
                for i,k in enumerate(('c_land','c_sea','c_pink','rock')): cubes(Pp if False else Pc[i::4],sz[i::4],E[k],(np.arange(700)*.9+t*4)[i::4])
        if t>=21.4:
            u=(t-21.4)/1.65
            S_=R0*float(kf(t,[(21.4,.85),(21.75,1.05),(22.3,.6),(22.75,.22),(23.0,.02)]))
            n=9000; r=np.random.default_rng(3); rad=r.random(n)**.75; arm=r.integers(0,2,n)
            ang=arm*math.pi+rad*5.2+r.normal(0,.42,n)+t*4.2
            Pp=np.array(at(0,0,60))+(np.array(C['right'])*(np.cos(ang)*rad)[:,None]+np.array(C['up'])*(np.sin(ang)*rad)[:,None]+np.array(C['fwd'])*r.normal(0,.06,n)[:,None])*S_
            size=S_*.0085*r.uniform(.5,2.2,n)*(1.25-rad)
            for a,inner,outer in ((0,'hot','pink'),(1,'gold','orange')):
                m=(arm==a)&(rad<.45); bill(Pp[m],size[m],E[inner]); m=(arm==a)&(rad>=.45); bill(Pp[m],size[m],E[outer])
            core=unit(700,12)*S_*.09*r.random((700,1))
            bill(np.array(at(0,0,58))+core,S_*.02,E['white'])
    for i,k in enumerate(sky): cr.elements[i].color=(*[float(v) for v in k],1)
    for l,(c,e) in ((S1,s1),(S2,s2)): l.color=c; l.energy=e
    if star_a>.01:
        m=ST@np.array(C['fwd'])>.6
        bill(np.array(C['pos'])+ST[m]*2500,STS[m]*2.1*star_a*(.8+.2*np.sin(t*6+np.arange(m.sum()))),star_m)
    if st!='S' and (t<4.8 or t>=7.3):
        r=np.random.default_rng(2); n=110
        base=np.array((0,8,4) if st=='A' else (400,9,4),float)+r.uniform((-9,-6,-3),(9,10,5),(n,3))
        base[:,2]=1+(base[:,2]-1-t*r.uniform(.15,.5,n))%7; base[:,0]+=np.sin(t*1.5+np.arange(n))*.25
        bill(base[::2],.022,E['white']); bill(base[1::2],.028,E['pink'])
    if 6.25<=t<7.3:
        r=np.random.default_rng(4); n=1400; u=(t-6.25)/1.05
        Pp=np.array(at(0,.3,7))+r.normal(0,1,(n,3))*(1.2,.5,.8)+np.array(C['right'])*(r.random((n,1))-.5)*5+np.array(C['up'])*u*2
        bill(Pp[:int(n*(1-u))],.022,E['white'])
    words(t)

# ---------------- render ----------------
r=sc.render; r.engine='CYCLES'; cy=sc.cycles
try:
    pr=bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX','CUDA'):
        try: pr.compute_device_type=kind
        except TypeError: continue
        pr.get_devices(); gpu=[d for d in pr.devices if d.type==kind]
        if gpu:
            for d in pr.devices: d.use=d.type==kind
            cy.device='GPU'; print('GPU:',kind,[d.name for d in gpu]); break
except Exception as ex: print('GPU tidak aktif:',ex)
if cy.device!='GPU': print('PERINGATAN: render pakai CPU, bakal lambat')
cy.samples=ARG.samples; cy.use_denoising=True; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03
cy.max_bounces=4; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5; cy.transparent_max_bounces=32
r.resolution_x=r.resolution_y=ARG.res; r.use_persistent_data=True; sc.view_settings.view_transform='Standard'
r.filepath=f'{TMP}/r.png'

def post(t,out):
    im=Image.open(f'{TMP}/r.png').convert('RGB'); n=ARG.res
    zb=float(kf(t,[(5.9,0),(6.2,.12),(6.55,.10),(7.3,0),(12.7,0),(13.0,.018),(13.4,0),(17.35,0),(17.5,.07),(18,0),(21.2,0),(21.45,.11),(21.95,0)]))
    if zb>.004:
        acc=np.array(im,float)
        for i in range(1,8):
            c=n*zb*i/7/2; acc+=np.array(im.resize((n,n),Image.BILINEAR,box=(c,c,n-c,n-c)),float)
        im=Image.fromarray((acc/8).astype(np.uint8))
    a=np.array(im,float)
    thr=210 if t<14.25 else (128 if 19.4<t<21.9 else 165)
    br=Image.fromarray((np.clip(a-thr,0,255)*(255/(255-thr))).astype(np.uint8))
    small=br.resize((n//4,n//4),Image.BILINEAR); k=n/900
    g=sum(np.array(small.filter(ImageFilter.GaussianBlur(rad*k/4)).resize((n,n),Image.BILINEAR),float)*w for rad,w in ((6,.34),(20,.3),(60,.3)))
    a=255-(255-a)*(255-(g*(1.35 if 19.4<t<21.9 else 1)).clip(0,255))/255
    if t<14.25:
        a=a*.95+arr((14,6,22))
    lum=a@arr((.3,.59,.11)); a=lum[...,None]+(a-lum[...,None])*1.14
    fl=float(kf(t,[(6.15,0),(6.27,.6),(6.5,0),(17.33,0),(17.45,.62),(17.85,0),(21.22,0),(21.4,.85),(21.75,0)]))
    if fl>0: a=a+(arr((255,238,230))-a)*fl
    yy_,xx_=np.mgrid[0:n,0:n]/n-.5
    if t>22.2:
        u=float(kf(t,[(22.2,0),(22.7,1),(22.9,.9),(23.07,.35)])); d2_=xx_**2+yy_**2
        glow=np.exp(-d2_/.0016)+.45*np.exp(-d2_/.012)+.7*(np.exp(-np.abs(xx_)/.09-np.abs(yy_)/.0035)+np.exp(-np.abs(yy_)/.09-np.abs(xx_)/.0035))
        a=255-(255-a)*(1-np.clip(glow*u,0,1)[...,None]*arr((1,.72,.68)))
    a*=(1-.22*np.clip((xx_**2+yy_**2)*2-.12,0,1))[...,None]
    Image.fromarray(a.clip(0,255).astype(np.uint8)).save(out+'.tmp',format='JPEG',quality=95); os.replace(out+'.tmp',out)

frames=[int(v) for v in ARG.frames.split(',')] if ARG.frames else range(NF)
todo=[f for f in frames if not os.path.exists(f'{ARG.out}/f{f:04d}.jpg')]
print(len(todo),'frame akan dirender'); t0=time.time()
if ARG.dry:
    for f in todo: update(f/FPS); bpy.context.view_layer.update()
    print('dry OK',len(todo)); todo=[]
for i,f in enumerate(todo):
    update(f/FPS); bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True); post(f/FPS,f'{ARG.out}/f{f:04d}.jpg')
    el=time.time()-t0; print(f'>> frame {f} selesai | rata-rata {el/(i+1):.1f} dtk | sisa {el/(i+1)*(len(todo)-i-1)/60:.0f} menit',flush=True)
