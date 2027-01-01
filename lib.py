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
# ---------------- partikel ----------------
CF=coll('fx')
def clear_fx():
    for o in list(CF.objects):
        me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
QB=np.array([(-1,-1),(1,-1),(1,1),(-1,1)],float)
def bill(P,size,mat):
    if len(P)==0: return
    r=np.array(C['right']); u=np.array(C['up']); off=QB[:,0:1]*r+QB[:,1:2]*u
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

def hd(a,k=8):
    h,w=a.shape[:2]; r=np.random.default_rng(5); up=lambda m: np.repeat(np.repeat(m,k,0),k,1)
    cell=np.ones((k,k)); cell[0]=1.17; cell[:,0]=1.1; cell[1,1:-1]=1.07; cell[-2,1:-1]=.93; cell[:,-1]=.86; cell[-1]=.8
    out=up(a); out[...,:3]=np.clip(out[...,:3]*(up(r.uniform(.93,1.07,(h,w)))*r.uniform(.96,1.04,(h*k,w*k))*np.tile(cell,(h,w)))[...,None],0,255)
    return out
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
PX=.095; LEG=12*PX
def hd(a,k=8):   # versi lebih halus: tepi piksel tipis supaya skin bersih
    h,w=a.shape[:2]; r=np.random.default_rng(5); up=lambda m: np.repeat(np.repeat(m,k,0),k,1)
    cell=np.ones((k,k)); cell[0]=1.07; cell[:,0]=1.04; cell[:,-1]=.95; cell[-1]=.92
    out=up(a); out[...,:3]=np.clip(out[...,:3]*(up(r.uniform(.96,1.04,(h,w)))*np.tile(cell,(h,w)))[...,None],0,255)
    return out

# ================= tekstur =================
def noise(c,n=10): return np.clip(arr(c)+rng.integers(-n,n+1,(S,S,1)),0,255)
def grime(t,k=.16,count=9):   # noda kotak-kotak halus, bukan bulatan
    m=np.kron(rng.random((8,8)),np.ones((4,4))); m2=np.kron(rng.random((16,16)),np.ones((2,2)))
    return t*(1-k*(np.clip(m-.55,0,1)+.5*np.clip(m2-.7,0,1)))[...,None]
def concrete(c): 
    t=grime(noise(c,8)); t[0]*=.8; t[:,0]*=.82; return t
def plaster(c):
    t=grime(noise(c,5),.11,5)
    for _ in range(3):
        x=rng.integers(0,31); y=rng.integers(0,20); t[y:y+rng.integers(4,12),x]*=.9
    return t
def mosaic(a,b,c):
    t=noise(a,5); u=np.abs((xx%16)-7.5); v=np.abs((yy%16)-7.5)
    t[(u+v<8)&(u+v>5)]=b; t[(u+v<3)]=c; t[(u>6.6)&(v>6.6)]=b; t[::16]*=.7; t[:,::16]*=.7; return t
def planks(c):
    t=noise(c,6)
    for r in range(4): t[r*8]*=.62; t[r*8:r*8+8,(r*11+3)%32]*=.7
    for _ in range(40):
        x,y=rng.integers(0,26),rng.integers(0,32); t[y,x:x+rng.integers(3,8)]*=.86
    return t
def asphalt():
    t=noise((46,46,56),12); t[rng.random((S,S))<.04]=(92,92,104); return grime(t,.3,8)
def window(kind):
    frame=arr((70,74,84)) if kind!='teal' else arr((44,110,104))
    lit=dict(warm=(255,196,104),cool=(170,222,255),pink=(255,140,190),teal=(150,246,224),dark=(24,32,52),curtain=(255,160,90))[kind]
    t=noise(lit,8)
    if kind=='dark': t[4:14,4:12]=(52,70,104); t[rng.random((S,S))<.02]=(120,140,180)
    else:
        t[16:]*=.82
        if kind=='curtain': t[:, 4:12]*=.62; t[:, 22:28]*=.68
        else: t[18:28,int(rng.integers(5,18)):int(rng.integers(20,28))]*=.55
    t[:3]=t[-3:]=frame; t[:,:3]=t[:,-3:]=frame; t[:,15:17]=frame; t[13:15]=frame
    return t
def shopfront(c):
    t=noise((255,214,150),10); t[:5]=c; t[5:7]=(60,40,40)
    for x in range(2,30,7):
        for y in (12,20): t[y:y+5,x:x+5]=rng.integers(60,240,3)
    t[:,::16]=(70,54,54); t[27:]=(92,70,66); return t
def stripes(a,b):
    t=noise(a,6); t[:,(np.arange(S)//4)%2==1]=b; return t
def solid(c,n=6): return noise(c,n)

def M_(name,tex,emit=0.0,haze=True,rough=None,spec=None,metal=None):
    m=texmat(name,tex,emit,haze); b=m.node_tree.nodes.get('Principled BSDF')
    if rough is not None: b.inputs['Roughness'].default_value=rough
    if spec is not None: b.inputs['Specular IOR Level'].default_value=spec
    if metal is not None: b.inputs['Metallic'].default_value=metal
    return m
_cache={}
def C_(c,emit=0.0,rough=None,metal=None):
    k=(tuple(c),emit,rough,metal)
    if k not in _cache: _cache[k]=M_(f'c{len(_cache)}',np.zeros((8,8,3))+arr(c)+rng.integers(-4,5,(8,8,1)),emit,True,rough,None,metal)
    return _cache[k]

CJK=next(p for p in (os.path.join(HERE,'fonts','cjk.ttc'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc','/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc') if os.path.exists(p))
def cjk(px):
    for i in (4,3,0):
        try: return ImageFont.truetype(CJK,px,index=i)
        except OSError: pass
def signtex(text,fg,bg=(26,10,30),vertical=True,px=18,border=None):
    f=cjk(px); n=len(text); pad=5
    W,H=(px+pad*2,px*n+pad*2) if vertical else (px*n+pad*2,px+pad*2)
    im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im); d.fontmode='1'
    for i,ch in enumerate(text):
        x,y=(pad,pad+i*px) if vertical else (pad+i*px,pad)
        d.text((x+px/2,y+px/2),ch,font=f,fill=fg,anchor='mm')
    bc=border or fg
    d.rectangle((1,1,W-2,H-2),outline=bc); d.rectangle((3,3,W-4,H-4),outline=tuple(int(v*.45) for v in bc))
    return np.array(im.resize((W*6,H*6),Image.NEAREST),float),W,H
_sn=[0]
def sign_mat(text,fg,vertical=True,emit=2.4,bg=(26,10,30),border=None):
    t,W,H=signtex(text,fg,bg,vertical,18,border); _sn[0]+=1
    return M_(f'sg{_sn[0]}',t,emit,True),W,H

# ================= geometri bantu =================
def qd(b,m,v,uv=((0,0),(1,0),(1,1),(0,1))): b.quad(m,[tuple(p) for p in v],list(uv))
def wall_x(b,m,x,y0,y1,z0,z1,face,rep=True,k=1.0):
    u,v=((y1-y0)*k,(z1-z0)*k) if rep else (1,1)
    vs=[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)] if face>0 else [(x,y1,z0),(x,y0,z0),(x,y0,z1),(x,y1,z1)]
    qd(b,m,vs,((0,0),(u,0),(u,v),(0,v)))
def wall_y(b,m,y,x0,x1,z0,z1,rep=True,k=1.0):
    u,v=((x1-x0)*k,(z1-z0)*k) if rep else (1,1)
    qd(b,m,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],((0,0),(u,0),(u,v),(0,v)))
def floor(b,m,x0,x1,y0,y1,z,s=1.0):
    qd(b,m,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],((0,0),((x1-x0)*s,0),((x1-x0)*s,(y1-y0)*s),(0,(y1-y0)*s)))
def bx(b,m,x,y,z,w,d,h): b.box(m,(x-w/2,y-d/2,z),(x+w/2,y+d/2,z+h))
def obj_box(c,m,pos,size,rot=(0,0,0),parent=None):
    vs=[];uv=[]
    for dr,cs in F:
        vs+=[tuple((q[i]-.5)*size[i] for i in range(3)) for q in cs]; uv+=[(0,0),(1,0),(1,1),(0,1)]
    o=mesh('b',vs,uv,m,c); o.location=pos; o.rotation_euler=rot; o.parent=parent; return o
def text3d(c,body,pos,size,mat,font=os.path.join(HERE,'fonts','dejavu_b.ttf'),extrude=.12,rot=(math.pi/2,0,0),sx=1.0):
    cu=bpy.data.curves.new('t','FONT'); cu.body=body; cu.font=bpy.data.fonts.load(font); cu.size=size
    cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=extrude; cu.bevel_depth=.012
    o=bpy.data.objects.new('t',cu); c.objects.link(o); o.location=pos; o.rotation_euler=rot; o.scale.x=sx; cu.materials.append(mat); return o
def emis(col,st,alpha=1.0): return emat(f'e{rng.integers(1e9)}',col,st,alpha)
def area(c,col,en,size,pos,tgt):
    l=bpy.data.lights.new('a','AREA'); l.energy=en; l.color=col; l.size=size; o=bpy.data.objects.new('a',l); c.objects.link(o)
    o.location=pos; o.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); return o
def point(c,col,en,pos,r=.1):
    l=bpy.data.lights.new('p','POINT'); l.energy=en; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new('p',l); c.objects.link(o); o.location=pos; return o
def sun(c,col,en,rot,ang=.03):
    l=bpy.data.lights.new('s','SUN'); l.energy=en; l.color=col; l.angle=ang; o=bpy.data.objects.new('s',l); c.objects.link(o)
    o.rotation_euler=[math.radians(a) for a in rot]; return o
def world(stops):
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; N=wd.node_tree.nodes; L=wd.node_tree.links
    tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sx.inputs[0])
    rp=N.new('ShaderNodeValToRGB'); L.new(sx.outputs['Z'],rp.inputs[0]); el=rp.color_ramp.elements
    el[0].position=stops[0][0]; el[0].color=(*stops[0][1],1); el[1].position=stops[-1][0]; el[1].color=(*stops[-1][1],1)
    for p,col in stops[1:-1]: q=el.new(p); q.color=(*col,1)
    L.new(rp.outputs[0],N['Background'].inputs[0])
def camera(pos,tgt,lens,focus=None,fstop=1.4):
    cam=bpy.data.cameras.new('c'); cam.lens=lens; cam.sensor_width=36; cam.clip_end=3000
    o=bpy.data.objects.new('c',cam); sc.collection.objects.link(o); o.location=pos
    o.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); sc.camera=o
    if focus: cam.dof.use_dof=True; cam.dof.focus_distance=(Vector(focus)-Vector(pos)).length; cam.dof.aperture_fstop=fstop

# ================= skin original =================
def make_skin(sp,seed):
    a=np.zeros((64,64,4)); r=np.random.default_rng(seed)
    def fill(x,y,w,h,c,n=6):
        if w>0 and h>0: a[y:y+h,x:x+w,:3]=np.clip(arr(c)+r.integers(-n,n+1,(h,w,1)),0,255); a[y:y+h,x:x+w,3]=255
    def net(u,v,w,h,d): return dict(top=(u+d,v,w,d),bot=(u+d+w,v,w,d),R=(u,v+d,d,h),F=(u+d,v+d,w,h),L=(u+d+w,v+d,d,h),B=(u+2*d+w,v+d,w,h))
    def box(n,c):
        for f in n.values(): fill(*f,c)
    def rows(n,y0,h,c,faces=('R','F','L','B')):
        for k in faces:
            x,y,w,_=n[k]; fill(x,y+y0,w,h,c)
    skin,hair,long_=sp['skin'],sp['hair'],sp.get('long',False)
    hd_=net(0,0,8,8,8); box(hd_,skin)
    fill(*hd_['top'],hair,12); x,y,_,_=hd_['B']; fill(x,y,8,8 if long_ else 6,hair,12)
    for k in ('R','L'):
        x,y,_,_=hd_[k]; fill(x,y,8,3,hair,12); fill(x if k=='R' else x+4,y+3,4,5 if long_ else 1,hair,12)
    fill(8,8,8,2,hair,12); fill(8,10,1,2 if not long_ else 6,hair,12); fill(15,10,1,2 if not long_ else 6,hair,12); fill(9,10,2,1,hair,12)
    for ex,wx in ((10,9),(13,14)):
        fill(wx,12,1,1,(250,250,250),2); fill(ex,12,1,1,sp.get('eye',(70,46,36)),2)
        fill(min(ex,wx),11,2,1,tuple(int(v*.7) for v in hair),3)
    fill(11,14,2,1,sp.get('lip',(176,92,86)),3)
    if sp.get('blush'): fill(9,13,1,1,(240,150,140),2); fill(14,13,1,1,(240,150,140),2)
    if sp.get('glasses'):
        for gx in (9,10,13,14): fill(gx,11,1,1,(30,30,40),1); fill(gx,13,1,1,(30,30,40),1)
        fill(8,12,1,1,(30,30,40),1); fill(11,12,2,1,(30,30,40),1); fill(15,12,1,1,(30,30,40),1)
    if sp.get('mustache'): fill(10,13,4,1,hair,6)
    if long_:
        hat=net(32,0,8,8,8); fill(*hat['top'],hair,14); fill(*hat['B'],hair,14)
        for k in ('R','L'):
            x,y,_,_=hat[k]; fill(x,y,8,4,hair,14); fill(x if k=='R' else x+3,y+4,5,4,hair,14)
        x,y,_,_=hat['F']; fill(x,y,8,1,hair,14); fill(x,y+1,3,1,hair,14)
        if sp.get('ribbon'):
            x,y,_,_=hat['R']; fill(x+3,y+2,3,2,sp['ribbon']); fill(x+4,y+4,1,3,sp['ribbon'])
    top,pants,shoe=sp['top'],sp['pants'],sp['shoe']
    body=net(16,16,8,12,4); box(body,top)
    x,y,_,_=body['F']; col=sp.get('collar',(236,232,224)); fill(x+2,y,4,1,col); fill(x+3,y+1,2,2,col)
    if sp.get('tie'): fill(x+3,y+1,2,7,sp['tie'])
    if sp.get('buttons'):
        for i in (4,6,8): fill(x+4,y+i,1,1,sp['buttons'],2)
    rows(body,10,2,sp.get('belt',pants))
    for u,v in ((40,16),(32,48)):
        arm=net(u,v,4,12,4); box(arm,top); rows(arm,sp.get('sleeve',9),12-sp.get('sleeve',9),skin); fill(*arm['bot'],skin)
        rows(arm,sp.get('sleeve',9)-1,1,sp.get('cuff',tuple(int(k*.78) for k in top)))
    for u,v in ((0,16),(16,48)):
        leg=net(u,v,4,12,4); box(leg,pants); rows(leg,10,2,shoe); fill(*leg['bot'],tuple(int(k*.6) for k in shoe))
    if sp.get('skirt'):
        for u,v in ((0,32),(0,48)):
            n=net(u,v,4,12,4); rows(n,0,5,sp['skirt'])
            for k in ('R','F','L','B'):
                x,y,w,_=n[k]; fill(x+1,y+1,1,4,tuple(int(c*.8) for c in sp['skirt']),2)
    if long_:
        j=net(16,32,8,12,4); x,y,_,_=j['B']; fill(x,y,8,5,hair,14); fill(x+1,y+5,6,1,hair,14)
    p=f'{TMP}/src{seed}.png'; Image.fromarray(a.astype(np.uint8),'RGBA').save(p); return p

GIRL=dict(skin=(244,204,174),hair=(34,26,36),long=True,eye=(128,66,44),blush=True,lip=(204,52,78),ribbon=(224,36,48),
          top=(192,34,50),collar=(250,224,168),buttons=(250,208,112),sleeve=6,cuff=(250,208,112),pants=(240,198,168),skirt=(164,24,44),shoe=(46,26,34),belt=(250,208,112))
def npc_spec(i):
    r=np.random.default_rng(100+i); pick_=lambda l: l[r.integers(len(l))]
    sp=dict(skin=pick_([(242,200,170),(224,172,132),(198,142,104),(236,188,150)]),hair=pick_([(34,26,26),(58,40,32),(92,66,46),(150,150,158),(28,28,44)]),
        top=[(232,232,236),(60,92,160),(172,64,64),(96,124,82),(222,164,62),(108,110,122),(150,86,140)][(i*3)%7],
        pants=pick_([(40,48,76),(34,34,40),(146,122,92),(78,78,86)]),shoe=pick_([(30,28,30),(236,234,228),(120,76,48)]),sleeve=int(pick_([5,9,10])))
    if i%3==0: sp.update(long=True,blush=True)
    if i%4==1: sp['glasses']=True
    if i%4==2: sp['tie']=(150,40,48)
    if i%7==3: sp.update(mustache=True,hair=(170,170,176))
    return sp

# ================= karakter =================
_n=[0]
def character(c,path,pos,rz,kind='idle',ph=0.0,tweak=None):
    global raw,SH,NEW,SLIM,AW,skm
    raw=np.array(Image.open(path).convert('RGBA'),float); SH=raw.shape[0]; NEW=SH==64; SLIM=NEW and raw[20,54,3]==0; AW=3 if SLIM else 4
    _n[0]+=1; skm=texmat(f'skin{_n[0]}',hd(raw),.12,False)
    J=rig(c); p=idle(ph,pos,rz)
    if kind=='walk': walk(p,ph,.85)
    if tweak: p.update(tweak)
    pose(J,p); return J
def umbrella(c,x,y,z,col,clear=False,hand=None):
    m=emis(tuple((v/255)**2.2 for v in col),.9,.62) if clear else C_(col,.12,.45)
    rib=C_((40,40,52))
    for i,(s,h) in enumerate(((1.75,0),(1.45,.11),(1.0,.21),(.46,.3))):
        obj_box(c,m,(x,y,z+h),(s,s*.72,.13)); obj_box(c,m,(x,y,z+h),(s*.72,s,.128))
    hx,hy,hz=hand or (x,y,z-1.35)
    obj_box(c,rib,(hx,hy,(hz-.2+z+.45)/2),(.085,.085,z+.45-hz+.2)); obj_box(c,rib,(x,y,z+.55),(.08,.08,.22))
    obj_box(c,rib,((x+hx)/2,(y+hy)/2,z+.3),(abs(x-hx)+.08,.06,.06)); obj_box(c,rib,(x,(y+hy)/2,z+.3),(.06,abs(y-hy)+.08,.06))

# ================= kendaraan =================
def taxi(b,c,x,y,face=-1,z=0):
    red=M_('taxired',solid((206,30,34),4),.04,True,.22,.6); silver=M_('taxisil',solid((196,200,208),4),.02,True,.2,.6,.75)
    glass=M_('taxiglass',solid((24,32,48),3),0,True,.05,.9); black=C_((18,18,22),0,.6); hub=C_((168,170,180),0,.3,.8)
    bx(b,red,x,y,z+.45,2.3,4.7,.85); bx(b,red,x,y+.25*face*-1,z+1.3,2.16,2.6,.14)
    bx(b,glass,x,y-.25*face,z+1.42,2.06,2.45,.72); bx(b,silver,x,y-.25*face,z+2.14,2.14,2.3,.16)
    for dy in (-1.2,-.02,1.2): bx(b,red,x,y-.25*face+dy*1.0,z+1.42,2.1,.11,.72)
    for sx in (-1.12,1.12):
        for sy in (-1.5,1.5):
            bx(b,black,x+sx,y+sy,z+.08,.34,.92,.72); bx(b,black,x+sx,y+sy,z+.0,.34,.62,.88); bx(b,hub,x+sx*1.16,y+sy,z+.3,.06,.34,.3)
    front=y+face*2.36; back=y-face*2.36
    bx(b,black,x,front,z+.42,2.36,.16,.28); bx(b,black,x,back,z+.42,2.36,.16,.28)
    for sx in (-.78,.78):
        bx(b,emis((1,.9,.66),9),x+sx,front+face*.02,z+.82,.46,.07,.24); bx(b,emis((1,.04,.02),5),x+sx,back-face*.02,z+.86,.4,.07,.22)
    bx(b,silver,x,front,z+.72,.82,.06,.34)
    top,W,H=sign_mat('的士',(255,252,240),False,2.2,(150,20,30),(255,240,220))
    bx(b,C_((230,230,230),.3),x,y-.25*face,z+2.3,.9,.44,.36); wall_y(b,top,y-.25*face+face*.23 if face<0 else y-.25*face+.23,x-.42,x+.42,z+2.32,z+2.66,False)
    side,W,H=sign_mat('的士TAXI',(255,255,255),False,.55,(196,28,32),(196,28,32))
    for s in (-1,1): wall_x(b,side,x+s*1.158,y-.9,y+.9,z+.62,z+1.12,s,False)
    point(c,(1,.86,.6),40,(x,front+face*.6,z+.8))
def bus(b,c,x,y,face=-1,col=(28,128,96)):
    body=M_(f'bus{col[0]}',solid(col,4),.05,True,.3,.5); cream=C_((232,224,196),.05,.4); black=C_((18,18,22))
    bx(b,body,x,y,.55,2.7,8,1.25); bx(b,cream,x,y,1.8,2.72,8.02,.22); bx(b,body,x,y,3.05,2.7,8,.55); bx(b,cream,x,y,4.65,2.72,8.02,.3)
    for z0,h in ((2.02,1.03),(3.6,1.05)):
        for k in range(7):
            m=M_(f'busw{rng.integers(1e9)}',window(['warm','warm','cool','dark'][rng.integers(4)]),1.3)
            for s in (-1,1): wall_x(b,m,x+s*1.33,y-4+k*1.14+.07,y-4+(k+1)*1.14-.07,z0,z0+h,s,False)
            bx(b,body,x,y-4+k*1.14,z0,2.68,.12,h)
        wall_y(b,M_(f'busf{rng.integers(1e9)}',window('warm'),1.0),y+face*4.01 if face<0 else y+4.01,x-1.25,x+1.25,z0,z0+h,False)
    for sx in (-1.3,1.3):
        for sy in (-2.7,2.7): bx(b,black,x+sx,y+sy,.0,.38,1.1,1.0); bx(b,black,x+sx,y+sy,.1,.4,1.3,.8)
    for sx in (-.9,.9): bx(b,emis((1,.9,.66),8),x+sx,y+face*4.02,.85,.42,.08,.26)
    if face<0:
        m,W,H=sign_mat('104 尖沙咀',(255,214,90),False,1.6,(16,16,20),(120,120,130)); wall_y(b,m,y-4.03,x-1.1,x+1.1,3.08,3.08+2.2*H/W,False)

def room_geo(c,b):
    fl=M_('mosaic',mosaic((206,196,176),(70,96,110),(166,66,54)),0,False,.22,.5); wl=M_('wallg',plaster((112,158,146)),0,False); wl2=M_('wallc',plaster((206,190,160)),0,False)
    wd=M_('wd',planks((134,88,50)),0,False,.5); dk=C_((60,40,30)); metal=C_((150,152,160),0,.3,.8)
    floor(b,fl,-5.4,5.4,-4,9,0)
    wall_x(b,wl,-5.4,-4,9,0,5.4,1,True,.4); wall_x(b,wl,5.4,-4,9,0,5.4,-1,True,.4); floor(b,wl2,-5.4,5.4,-4,9,5.4,.4)
    # dinding belakang dengan lubang jendela
    X0,X1,Z0,Z1=-2.7,1.5,1.7,4.0
    wall_y(b,wl2,9,-5.4,X0,0,5.4,True,.4); wall_y(b,wl2,9,X1,5.4,0,5.4,True,.4); wall_y(b,wl2,9,X0,X1,0,Z0,True,.4); wall_y(b,wl2,9,X0,X1,Z1,5.4,True,.4)
    for x in (X0,X0+1.4,X0+2.8,X1): bx(b,dk,x,8.94,Z0,.12,.12,Z1-Z0)
    for z in (Z0,3.25,Z1-.1): bx(b,dk,(X0+X1)/2,8.93,z,X1-X0+.12,.14,.1)
    bx(b,wd,(X0+X1)/2,8.75,Z0-.14,X1-X0+.4,.5,.14)
    for i,(txt,col,x,z) in enumerate([('酒店',(255,70,120),-2.0,1.5),('茶樓',(80,240,255),.55,2.1),('大押',(255,180,60),-.7,.9)]):
        m,W,H=sign_mat(txt,col,True,1.5); w=.95; wall_y(b,m,11+i*.4,x-w/2,x+w/2,z,z+w*H/W,False)
    for i in range(60):
        kd=['warm','cool','dark','dark','pink'][rng.integers(5)]; u=-7+(i%12)*1.15; v=(i//12)*1.25-.3
        wall_y(b,M_(f'o{i}',window(kd),.55 if kd!='dark' else .03,False),14,u,u+.75,v,v+.85,False)
    # ranjang susun
    for x in (3.05,5.15):
        for y in (4.4,8.4): bx(b,metal,x,y,0,.14,.14,3.6)
    for z,col in ((.75,(188,46,52)),(2.55,(52,92,150))):
        bx(b,metal,4.1,6.4,z-.18,2.2,4.1,.14); bx(b,C_((228,220,206)),4.1,6.4,z-.04,2.06,3.96,.22); bx(b,M_(f'bl{col[0]}',stripes(col,tuple(int(k*.8) for k in col)),0,False),4.1,5.9,z+.18,2.1,2.9,.1)
        bx(b,C_((240,238,232)),4.1,7.9,z+.18,1.4,.6,.2)
    for z in np.arange(.5,3.0,.42): bx(b,metal,3.05,4.9,z,.06,.75,.06)
    # kulkas, meja, TV, bangku
    fr=C_((222,226,220),0,.25,.2); bx(b,fr,-4.7,6.2,0,1.3,1.2,2.9); bx(b,C_((90,96,104)),-4.02,5.9,1.9,.06,.08,.7); bx(b,C_((90,96,104)),-4.02,5.9,.5,.06,.08,1.0)
    for i,col in enumerate([(236,80,70),(250,200,60),(80,170,220),(120,200,120)]): bx(b,C_(col,.1),-4.03,6.0+(i%2)*.4,2.25+(i//2)*.3,.03,.24,.2)
    bx(b,wd,-3.9,8.1,1.1,2.6,1.3,.14)
    for x in (-5.05,-2.75):
        for y in (7.55,8.65): bx(b,wd,x,y,0,.13,.13,1.1)
    bx(b,C_((150,100,60)),-3.7,8.3,1.24,1.3,.8,.95); bx(b,emis((.45,.7,1),2.6),-3.85,7.88,1.36,.82,.03,.66); bx(b,C_((30,30,34)),-3.22,7.89,1.5,.14,.04,.4)
    for k,col in enumerate([(240,240,232),(214,70,60)]): bx(b,C_(col),-2.95+k*.12,7.7+k*.3,1.24,.24,.24,.3)
    bx(b,C_((206,50,52),0,.4),-2.3,6.7,.62,.7,.7,.12)
    for x in (-2.55,-2.05):
        for y in (6.45,6.95): bx(b,C_((206,50,52),0,.4),x,y,0,.1,.1,.62)
    # hiasan dinding
    for text,col,y,z,w in (('福',(255,214,90),3.6,3.0,1.0),('平安',(255,230,150),1.6,2.2,.62)):
        m,W,H=sign_mat(text,col,True,.35,(176,32,36),(255,200,90)); wall_x(b,m,-5.37,y,y+w,z,z+w*H/W,1,False)
    for k in range(5):
        col=[(236,128,90),(90,160,190),(240,208,120),(150,110,170),(120,170,110)][k]
        bx(b,C_(col,.05),5.34,.2+k*.8,2.6+(k%2)*.45,.04,.62,.8)
    bx(b,C_((196,52,48)),0,3.4,.0,2.6,3.6,.03); bx(b,C_((232,190,90)),0,3.4,.012,2.2,3.2,.028); bx(b,C_((176,40,44)),0,3.4,.02,1.9,2.9,.027)
    for x,y,col in ((1.9,2.2,(52,92,170)),(2.35,2.45,(52,92,170))): bx(b,C_(col),x,y,0,.34,.7,.12)
    # dekorasi dinding belakang
    bx(b,C_((240,236,226),.08),-3.55,8.96,2.3,.8,.05,1.0); bx(b,C_((206,46,46),.1),-3.55,8.93,3.05,.82,.05,.26)
    for k in range(12): bx(b,C_((70,70,80)),-3.8+(k%4)*.17,8.93,2.45+(k//4)*.17,.08,.02,.08)
    m,W,H=sign_mat('福',(255,214,90),True,.5,(176,32,36),(255,200,90)); wall_y(b,m,8.95,-4.75,-4.05,3.55,3.55+.7*H/W,False)
    bx(b,wd,-3.6,8.8,3.55,1.5,.36,.09)
    for k,col in enumerate([(90,160,190),(236,190,80),(206,80,80),(120,170,110),(230,230,232)]): bx(b,C_(col,.04),-4.15+k*.28,8.8,3.64,.19,.2,.24+(k%3)*.1)
    for x,z,w,h,col in ((2.45,2.05,.85,1.2,(236,128,90)),(3.45,2.75,.7,.9,(90,150,200))):
        bx(b,C_((50,36,30)),x,8.96,z-.06,w+.12,.05,h+.12); bx(b,C_(col,.08),x,8.92,z,w,.05,h); bx(b,C_((250,236,200),.1),x,8.9,z+h*.55,w*.6,.03,h*.22)
    bx(b,C_((236,236,232),.25),2.5,8.93,3.9,.56,.07,.56); bx(b,C_((24,24,28)),2.5,8.88,4.16,.04,.02,.2); bx(b,C_((24,24,28)),2.57,8.88,4.16,.16,.02,.04)
    for x in (-3.0,-2.55):
        bx(b,C_((40,30,30)),x,8.1,4.72,.02,.02,.7)
        for dz,w in ((0,.24),(.08,.38),(.22,.38),(.36,.24)): bx(b,C_((226,44,36),1.5),x,8.1,4.22+dz,w,w,.13)
        bx(b,C_((250,200,80),.6),x,8.1,4.12,.1,.1,.12)
    # lampu neon & kipas
    bx(b,C_((220,220,224)),0,5.2,5.22,2.9,.32,.18); bx(b,emis((.9,.97,1),7),0,5.2,5.13,2.7,.2,.1)
    for k in range(4):
        a=k*math.pi/2+.5; obj_box(c,C_((60,118,100),0,.4),(1.9+math.cos(a)*.75,3.6+math.sin(a)*.75,4.75),(1.25,.3,.05),(0,0,a))
    bx(b,metal,1.9,3.6,4.72,.34,.34,.18); bx(b,metal,1.9,3.6,4.9,.07,.07,.5)
    b.done()
def street_geo(c,b):
    road=M_('road',asphalt(),0,True,.07,.75); walk_=M_('walk',concrete((112,108,122)),0,True,.3,.5); white=C_((214,214,220),.05,.25); yellow=C_((236,176,30),.08,.25)
    floor(b,road,-7,7,-8,110,0); floor(b,walk_,-12,-7,-8,110,.28); floor(b,walk_,7,12,-8,110,.28)
    for s in (-7,7):
        wall_x(b,C_((150,60,52)),s,-8,110,0,.28,-1 if s>0 else 1)
        for dx in (.35,.62): floor(b,yellow,s-math.copysign(dx+.12,s),s-math.copysign(dx,s),-8,110,.012)
    for k in range(26): floor(b,white,-.1,.1,8+k*4,10.2+k*4,.012)
    for k in range(10): floor(b,white,-6.3+k*1.34,-5.6+k*1.34,.4,5.4,.013)   # zebra cross
    walls=[M_(f'w{i}',plaster(col),0,True) for i,col in enumerate([(118,150,132),(176,150,128),(150,108,112),(106,120,150),(164,160,152),(132,100,84)])]
    wins={k:M_('win_'+k,window(k),e) for k,e in (('warm',2.2),('cool',1.7),('pink',1.8),('teal',1.6),('curtain',1.7),('dark',.05))}
    ac=M_('ac',stripes((176,180,186),(120,124,132)),0,True,.5); pipe=C_((70,74,82)); rail=C_((52,58,66),0,.4,.6)
    kinds=['warm','cool','pink','teal','curtain','dark']
    for side in (-1,1):
        y=-6.0; i=0 if side<0 else 3
        while y<100:
            wdt=float(rng.integers(5,9)); floors=int(rng.integers(6,11)); xw=side*(12+float(rng.random())*.5); face=-side
            wm=walls[i%6]; i+=1; htop=3.6+floors*1.9
            wall_x(b,wm,xw,y,y+wdt-.15,3.6,htop,face); b.box(wm,(min(xw,xw+side*5),y+.01,0),(max(xw,xw+side*5),y+wdt-.16,3.6-.001),range(2,6))
            wall_y(b,wm,y,min(xw,xw+side*5),max(xw,xw+side*5),3.6,htop)
            shop=M_(f'shop{rng.integers(1e9)}',shopfront([(196,40,40),(36,132,96),(44,84,170),(214,140,30)][rng.integers(4)]),1.5)
            wall_x(b,shop,xw+face*.02,y+.2,y+wdt-.4,.28,3.0,face,False)
            aw=M_(f'aw{rng.integers(1e9)}',stripes(*[((198,44,46),(236,226,206)),((30,120,92),(232,224,196)),((44,80,160),(230,230,236))][rng.integers(3)]),.08)
            a0,a1=xw+face*.02,xw+face*1.25
            qd(b,aw,[(a0,y+.2,3.5),(a0,y+wdt-.4,3.5),(a1,y+wdt-.4,2.95),(a1,y+.2,2.95)],((0,0),(wdt,0),(wdt,1),(0,1)))
            ncol=max(1,int((wdt-.6)//1.6)); gap=(wdt-.15)/ncol
            for f in range(floors):
                z=3.85+f*1.9
                for k in range(ncol):
                    y0=y+k*gap+.22; kind=kinds[rng.choice(6,p=[.3,.12,.08,.07,.11,.32])]
                    wall_x(b,wins[kind],xw+face*.03,y0,y0+gap-.44,z,z+1.3,face,False)
                    b.box(C_((74,70,78)),(min(xw,xw+face*.16),y0-.08,z-.1),(max(xw,xw+face*.16),y0+gap-.36,z-.02))
                    if rng.random()<.34: bx(b,ac,xw+face*.32,y0+.3,z-.55,.6,.66,.45)
                if f%3==1 and rng.random()<.6:
                    bx(b,rail,xw+face*.45,y+wdt/2,z-.16,.9,wdt-1.2,.07)
                    bx(b,rail,xw+face*.88,y+wdt/2,z+.42,.05,wdt-1.2,.06)
                    for k in range(int((wdt-1.2)/.35)): bx(b,rail,xw+face*.88,y+.65+k*.35,z-.12,.04,.04,.56)
            bx(b,pipe,xw+face*.14,y+.06,.3,.16,.16,htop-.3)
            y+=wdt
    # papan neon menggantung
    words=['大押','茶餐廳','麵家','藥房','酒樓','髮型屋','海鮮','糖水','找換','金行','跌打','冰室','燒臘','旅館','書店','波鞋']
    cols=[(255,70,120),(80,240,255),(255,190,60),(120,255,140),(255,90,60),(190,120,255),(255,212,110)]
    k=0
    for side in (-1,1):
        y=4.0 if side<0 else 6.5
        while y<80:
            w=words[k%len(words)]; col=cols[(k*3+(side>0))%7]; k+=1
            m,W,H=sign_mat(w,col); hw=1.25 if y<40 else 1.1; hh=hw*H/W
            if side>0 and 9<y<15: y+=2.5
            cx=side*(12-1.3-hw/2-float(rng.random())*1.6); z=3.9+float(rng.random())*3.2
            wall_y(b,m,y,cx-hw/2,cx+hw/2,z,z+hh,False); bx(b,C_((24,20,30)),cx,y+.14,z,hw,.2,hh)
            bx(b,pipe,(cx+side*12)/2,y+.14,z+hh-.2,abs(side*12-cx),.09,.09)
            if y<30 and k%2: point(c,tuple(v/255 for v in col),120,(cx,y-.7,z+hh/2),.5)
            y+=float(rng.uniform(3.2,5.6))
    for k in range(-4,5):
        h=int(rng.integers(14,30)); wall_y(b,walls[k%6],104,k*5-2.5,k*5+2.4,0,h)
        for f in range(int(h/2)-1):
            for j in range(3): wall_y(b,wins[kinds[rng.choice(6,p=[.3,.15,.05,.05,.1,.35])]],103.9,k*5-2+j*1.5,k*5-1+j*1.5,1+f*2,2.3+f*2,False)
