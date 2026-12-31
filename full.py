"""Bagian 1 (0-8 dtk), 120 fps. Teks dibaca dari lirik.lrc (format <kata:mulai:selesai>).
python scene.py --stills 1.2,3.0 --res 720 --samples 24   |   python scene.py --frames 0-959"""
import bpy,math,os,re,random,argparse
from mathutils import Vector
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__))
ap=argparse.ArgumentParser();ap.add_argument('--res',type=int,default=1080);ap.add_argument('--samples',type=int,default=48)
ap.add_argument('--part',type=int,default=0);ap.add_argument('--parts',type=int,default=1);ap.add_argument('--step',type=int,default=1);ap.add_argument('--stills',default='');ap.add_argument('--frames',default='');ap.add_argument('--out',default=H+'/out');A=ap.parse_args()
FPS=120;NF=5908;OFF=49.5;random.seed(7);os.makedirs(A.out,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene

# ---- teks dari file
W=[]
if os.path.exists(H+'/lirik.lrc'):
    for w,a,b in re.findall(r'[<|]([^<|>:\n]+):([\d.]+):([\d.]+)',open(H+'/lirik.lrc',encoding='utf8').read()):
        if float(a)>=OFF+.3: W.append((w,float(a)-OFF))
DEF=[.5,.9,1.15,2.0,2.45,2.9,3.3,3.75,4.2,4.6,5.0,5.4,5.8]
def word(i): return W[i][0] if i<len(W) else 'TEKS%d'%(i+1)
def at(i): return W[i][1] if i<len(W) else DEF[i]
FT=lambda p: bpy.data.fonts.load(p)
D='/usr/share/fonts/truetype/dejavu/'
mc=FT(H+'/Minecraft.ttf')
serif=FT(D+'DejaVuSerif-Bold.ttf') if os.path.exists(D+'DejaVuSerif-Bold.ttf') else mc
cond=FT(D+'DejaVuSansCondensed-Bold.ttf') if os.path.exists(D+'DejaVuSansCondensed-Bold.ttf') else mc

# ---- material
def mat(name,col=None,img=None,emit=0.0,rough=.75,alpha=1.0):
    m=bpy.data.materials.new(name);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links
    b=N['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Alpha'].default_value=alpha
    if img:
        t=N.new('ShaderNodeTexImage');t.image=img;t.interpolation='Closest'
        L.new(t.outputs[0],b.inputs['Base Color']);L.new(t.outputs[0],b.inputs['Emission Color'])
    else:
        b.inputs['Base Color'].default_value=(*col,1);b.inputs['Emission Color'].default_value=(*col,1)
    b.inputs['Emission Strength'].default_value=emit;return m
def tex(name,cols,var=10):
    im=Image.new('RGB',(32,32))
    for y in range(32):
        for x in range(32):
            c=cols(x,y);d=random.randint(-var,var);im.putpixel((x,y),tuple(max(0,min(255,v+d)) for v in c))
    p=f'{A.out}/{name}.png';im.save(p);return mat(name,img=bpy.data.images.load(p),emit=.02)
import numpy as np, textures as T32
def old(name,arr_,emit=.03):
    q=np.clip(arr_,0,255).astype(np.uint8);p=f'{A.out}/{name}.png';Image.fromarray(q[...,:4] if q.shape[2]==4 else q).save(p)
    m=mat(name,img=bpy.data.images.load(p),emit=emit)
    if q.shape[2]==4:
        N=m.node_tree.nodes;t=[n for n in N if n.type=='TEX_IMAGE'][0];m.node_tree.links.new(t.outputs['Alpha'],N['Principled BSDF'].inputs['Alpha'])
    return m
wood=old('wood',T32.plank);dwood=old('dwood',T32.dplank);roof=old('roof',T32.roof);cob=old('cob',T32.cob);brick=old('brick',T32.brick)
snow=old('snow',T32.snow);hay=old('hay',T32.hay);win=old('win',T32.win,2.6);leafg=old('leafg',T32.leafg);leafk=old('leafk',T32.leafk);leafp=old('leafp',T32.leafp)
wall=tex('wall',lambda x,y:(150,112,96) if y>5 else (96,66,58),4);steel=old('steel',T32.cob*[.95,1,1.12])
tile=tex('tile',lambda x,y:(166,74,56) if abs(x-15.5)+abs(y-15.5)<9 else ((48,92,84) if (x%31==0 or y%31==0 or (abs(x-15.5)>10 and abs(y-15.5)>10)) else (214,198,168)),9)
white=tex('white',lambda x,y:(224,222,218) if 1<x<30 and 1<y<30 else (176,172,182),6)
red=tex('red',lambda x,y:(178,38,44) if (x//4+y//4)%2 else (132,24,36),7);blue=tex('blue',lambda x,y:(64,160,184) if y%8>1 else (44,116,150),7)

def obj(name,me,parent=None):
    o=bpy.data.objects.new(name,me);S.collection.objects.link(o);o.parent=parent;return o
FACES=[((-1,0,0),[(0,1,0),(0,0,0),(0,0,1),(0,1,1)]),((1,0,0),[(1,0,0),(1,1,0),(1,1,1),(1,0,1)]),((0,1,0),[(1,1,0),(0,1,0),(0,1,1),(1,1,1)]),
 ((0,-1,0),[(0,0,0),(1,0,0),(1,0,1),(0,0,1)]),((0,0,1),[(0,0,1),(1,0,1),(1,1,1),(0,1,1)]),((0,0,-1),[(0,1,0),(1,1,0),(1,0,0),(0,0,0)])]
def mesh(vs,uvs,m,parent=None):
    me=bpy.data.meshes.new('m');me.from_pydata(vs,[],[tuple(range(i,i+4)) for i in range(0,len(vs),4)])
    u=me.uv_layers.new().data
    for i,v in enumerate(uvs):u[i].uv=v
    me.materials.append(m);return obj('m',me,parent)
def box(c,s,m,parent=None,rep=1.0,bev=.012):
    vs=[];uv=[]
    for d,cs in FACES:
        ax=[i for i in range(3) if not d[i]]
        vs+=[tuple(c[i]+(p[i]-.5)*s[i] for i in range(3)) for p in cs]
        uv+=[(p[ax[0]]*max(1,s[ax[0]]/rep),p[ax[1]]*max(1,s[ax[1]]/rep)) for p in cs]
    o=mesh(vs,uv,m,parent)
    if bev: b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=1
    return o
def empty(parent=None,loc=(0,0,0)):
    o=obj('e',None,parent);o.location=loc;return o

# ---- karakter: skin asli + layer luar jadi voxel 3D
P=.0625
def rig(path,name,x,facing):
    img=Image.open(path).convert('RGBA');px=img.load();m=mat(name,img=bpy.data.images.load(path),emit=.06)
    slim=px[54,20][3]==0;aw=3 if slim else 4
    side=mat(name+'_side',img=bpy.data.images.load(path),emit=.02)
    nt_=side.node_tree;bs=nt_.nodes['Principled BSDF'];tx=[n for n in nt_.nodes if n.type=='TEX_IMAGE'][0]
    hs=nt_.nodes.new('ShaderNodeHueSaturation');hs.inputs['Value'].default_value=.45;hs.inputs['Saturation'].default_value=1.2
    nt_.links.new(tx.outputs[0],hs.inputs['Color']);nt_.links.new(hs.outputs[0],bs.inputs['Base Color']);nt_.links.new(hs.outputs[0],bs.inputs['Emission Color'])
    def part(jt,u,v,w,h,d,off,grow=0,vox=False,rows=None):
        r0,r1=rows or (0,h);h=r1-r0
        R={0:(u,v+d,d,h),1:(u+d+w,v+d,d,h),2:(u+2*d+w,v+d,w,h),3:(u+d,v+d,w,h),4:(u+d,v,w,d),5:(u+d+w,v,w,d)}
        size=(w,d,h);vs=[];uv=[]
        for f,(n,cs) in enumerate(FACES):
            x0,y0,fw,fh=R[f]
            if f<4:y0+=r0
            q=lambda a,b,c,e:[(a/64,1-e/64),(c/64,1-e/64),(c/64,1-b/64),(a/64,1-b/64)]
            if not vox:
                vs+=[tuple((off[i]+(p[i]-.5)*(size[i]+grow))*P for i in range(3)) for p in cs];uv+=q(x0,y0,x0+fw,y0+fh);continue
            o=Vector(cs[0]);es=Vector(cs[1])-o;et=Vector(cs[3])-o
            for i in range(fw):
                for j in range(fh):
                    if px[x0+i,y0+j][3]<128:continue
                    base=[o+es*((i+a)/fw)+et*(1-(j+1-b)/fh) for a,b in ((0,0),(1,0),(1,1),(0,1))]
                    base=[Vector([off[k]+(p[k]-.5)*size[k] for k in range(3)]) for p in base]
                    top=[p+Vector(n)*.75 for p in base];c=[((x0+i+.5)/64,1-(y0+j+.5)/64)]*4
                    vs+=[tuple(p*P) for p in top];uv+=c
                    for k in range(4):
                        l=(k+1)%4;vs+=[tuple(p*P) for p in (base[k],base[l],top[l],top[k])];uv+=c
        if vs:
            o_=mesh(vs,uv,m,jt)
            if vox:
                o_.data.materials.append(side)
                for i_,pl in enumerate(o_.data.polygons):pl.material_index=0 if i_%5==0 else 1
    J={'root':empty(loc=(x,0,0))};J['root'].rotation_euler.z=facing
    J['torso']=empty(J['root'],(0,0,12*P));part(J['torso'],16,16,8,12,4,(0,0,6));part(J['torso'],16,32,8,12,4,(0,0,6),vox=True)
    J['head']=empty(J['torso'],(0,0,12*P));part(J['head'],0,0,8,8,8,(0,0,4));part(J['head'],32,0,8,8,8,(0,0,4),vox=True)
    for s,n,au,ov,lu,lo in ((-1,'R',(40,16),(40,32),(0,16),(0,32)),(1,'L',(32,48),(48,48),(16,48),(0,48))):
        a=J['a'+n]=empty(J['torso'],(s*(4+aw/2)*P,0,10*P));e_=J['e'+n]=empty(a,(0,0,-4*P))
        l=J['l'+n]=empty(J['root'],(s*2*P,0,12*P));k_=J['k'+n]=empty(l,(0,0,-6*P))
        for up,low,uv_,ov_,w_,z0,z1,cut in ((a,e_,au,ov,aw,-1,1,6),(l,k_,lu,lo,4,-3,3,6)):
            hi_off=(0,0,-1) if w_==aw and up is a else (0,0,-3)
            lo_off=(0,0,-3)
            for jt,off,rows,g in ((up,hi_off,(0,6),0),(low,lo_off,(6,12),-.03)):
                part(jt,*uv_,w_,12,4,off,g,rows=rows);part(jt,*ov_,w_,12,4,off,0,True,rows)
    return J
IDLE=[]
def hug(dx):
    # depan karakter = -Y; cowo menghadap +X, cewe menghadap -X
    c=rig(H+'/cowo.png','cowo',dx-.26,math.pi/2);g=rig(H+'/elaina.png','cewe',dx+.3,-math.pi/2)
    c["root"].location.y=-.07;g["root"].location.y=.07;c["root"].rotation_euler.z-=.38;g["root"].rotation_euler.z+=.32
    for J,up in ((c,1.5),(g,1.75)):
        for n,s in (('R',-1),('L',1)):J['a'+n].rotation_euler=(-up,0,-s*.22)
        J['head'].rotation_euler=(.06,-.1 if J is c else .14,-.62 if J is c else .6)
    g['root'].scale=(.95,.95,.95);g['root'].location.y=-.02;g['root'].location.z=.06;IDLE.extend([c,g]);return c,g

def text(body,loc,size,m,font,parent=None,rot=(math.pi/2,0,0),sx=1.0,sy=1.0,ext=.04):
    cu=bpy.data.curves.new('t','FONT');cu.body=body;cu.font=font;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=ext*size
    cu.materials.append(m);o=obj('t',cu,parent);o.location=loc;o.rotation_euler=rot;o.scale=(sx,sy,1)
    if m.name in GRAD:
        for i_,mm_ in enumerate(GRAD[m.name],1):
            c2=cu.copy();c2.materials[0]=mm_;l=obj('tl',c2,o);l.location=(.018*size*i_,-.022*size*i_,-.07*size*i_)
    return o
SHOW=[]
def appear(o,t0,t1=99):SHOW.append((o,t0,t1))
mred=mat('mred',(.5,.008,.012),emit=1.1,rough=.3);mwhite=mat('mwhite',(.8,.8,.82),emit=.75)
mref=mat('mref',(.5,.5,.55),emit=.12,alpha=.3);mredref=mat('mredref',(.4,0,.01),emit=.25,alpha=.35);mglow=mat('mglow',(1,.09,.04),emit=4)

def gradmat(m,lo,hi):
    N=m.node_tree.nodes;L=m.node_tree.links;b_=N['Principled BSDF'];tc=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ')
    rp=N.new('ShaderNodeValToRGB');L.new(tc.outputs['Generated'],sp.inputs[0]);L.new(sp.outputs['Y'],rp.inputs[0])
    e=rp.color_ramp.elements;e[0].position=.2;e[0].color=(*lo,1);e[1].position=.8;e[1].color=(*hi,1)
    b_.inputs['Base Color'].default_value=(0,0,0,1);L.new(rp.outputs[0],b_.inputs['Emission Color'])
gradmat(mred,(.22,0,.03),(1,.07,.02));gradmat(mwhite,(.3,.32,.75),(1,.93,.85))
GRAD={'mred':[mat('r2',(.16,0,.01),emit=1),mat('r3',(.05,0,.02),emit=1)],'mwhite':[mat('w2',(.14,.12,.35),emit=1),mat('w3',(.04,.02,.12),emit=1)]}
# ---- set 1: papan blok kulit + judul (kamera dari atas)
T=Vector((-60,0,0))
skins=[mat('s%d'%i,c,emit=e) for i,(c,e) in enumerate([((.82,.72,.64),.55),((.55,.28,.19),.12),((.33,.15,.1),.08),((.9,.86,.8),.8),((.05,.03,.025),0)])]
for i in range(-4,5):
    for j in range(-4,5):
        k_=random.choice([0,0,1,1,2,3,4]);h_=random.uniform(-.05,.05)
        box(T+Vector((i,j,h_)),(.985,.985,.3),skins[k_],bev=.02)
        for _ in range(13):
            box(T+Vector((i+(random.randrange(8)-3.5)/8,j+(random.randrange(8)-3.5)/8,h_+.155)),(.12,.12,random.uniform(.012,.06)),skins[min(4,k_+(random.random()<.4))] if k_<3 else skins[k_],bev=.006)
ttl=' '.join(word(i) for i in range(3)).upper()
o=text(ttl,T+Vector((0,0,.3)),.62,mred,cond,rot=(0,0,0),sy=2.3,ext=.08)
bpy.context.view_layer.update();o.scale.x=min(1,2.75/max(o.dimensions.x,.01))

# ---- set 2: void
cB,gB=hug(0)
# lengan cowo: tekstur pixel 32x32 dari warna skin + lapisan lengan baju 3D
for o in list(cB['aR'].children_recursive):bpy.data.objects.remove(o)
pad=empty(loc=(.12,-.56,1.17))
def shade(base_,v=9):
    return lambda x,y:tuple(int(c*(1.08 if y<4 else .8 if y>27 else 1.03-.003*y)) for c in base_)
hand=tex('hand',shade((238,188,160)),3)
_sk=Image.open(H+'/cowo.png').convert('RGB')
cloth=tex('cloth',lambda x,y:_sk.getpixel((44+x//8,20+y*12//32)),4)
def limb(p,q,w,d,m,par=None):
    p,q=Vector(p),Vector(q);v=q-p;e_=empty(par,(p+q)/2)
    e_.rotation_mode='QUATERNION';e_.rotation_quaternion=v.to_track_quat('X','Z')
    box((0,0,0),(v.length,d,w),m,e_,bev=.02);return e_
sh=Vector((-.4,-.42,1.36));el=Vector((-.44,-.6,1.2))
limb(sh+(sh-el)*.25,el+(el-sh)*.2,.27,.25,cloth)
box((-.5,-.03,.015),(.24,.25,.32),cloth,pad,bev=.03)
box((.02,0,0),(.82,.21,.3),hand,pad,bev=.02)
box((-.36,0,0),(.07,.235,.325),cloth,pad,bev=.012)
for i_ in range(4):box((.49,0,.11-i_*.073),(.13,.19,.064),hand,pad,bev=.016)
box((.39,-.02,.175),(.11,.17,.07),hand,pad,bev=.016)
for k,(ids,z,mm) in enumerate((((3,4),.09,mat('ink',(.015,.008,.006))),((5,6),-.1,mglow))):
    o=text(' '.join(word(i) for i in ids),(.05,-.112,z*.72),.1,mm,mc,pad,ext=.02);appear(o,at(ids[0]))
    bpy.context.view_layer.update();o.scale.x=min(1,.7/max(o.dimensions.x,.01))
for i,(x,z,sz) in {7:(.92,1.62,.26),8:(.55,2.38,.5),9:(1.05,.32,.46),10:(-.3,.82,.54),11:(-1.2,1.5,.3)}.items():
    y=-.75 if i==10 else .15
    appear(text(word(i),(x,y,z),sz,mwhite,serif),at(i),5.95)
    if i==8:appear(text(word(i),(x,y,z-sz*.82),sz,mref,serif,sy=-.8),at(i),5.95)
big=word(12)
for z,m,sy in ((2.28,mred,1.1),(-.45,mredref,-.7)):
    o=text(big,(0,.75,z),1.15,m,serif,sy=sy,ext=.1);appear(o,at(12))
    bpy.context.view_layer.update();o.scale.x=min(1,3.4/max(o.dimensions.x,.01))
ws=mat('star',(.8,.85,1),emit=2.5)
base=bpy.data.meshes.new('st');box((0,0,0),(1,1,1),ws,bev=0);base=S.collection.objects[-1]
def dot(p,s,m=None,parent=None):
    me=base.data if m is None else base.data.copy()
    if m:me.materials[0]=m
    o=obj('d',me,parent);o.location=p;o.scale=(s,s,s);return o
base.location=(0,0,-500)
for _ in range(700):
    dot((random.uniform(-14,14),random.uniform(5,16),random.uniform(-1,11)),random.choice([.012,.018,.03]))
# percikan merah dari tulisan + burung partikel
spark=empty();rm=base.data.copy();rm.materials[0]=mglow
for _ in range(110):
    o=obj('sp',rm,spark);r=random.random();o.location=(.55+r*.9,-.5+random.uniform(-.2,.2),1.18+random.gauss(0,.08+r*.22));s=.04*(1-r*.7);o.scale=(s,s,s)
    appear(o,at(5),4.3)
bird=empty(loc=(1.35,.6,2.45))
poly=[(-.75,.42),(-.3,.16),(-.05,.1),(.1,.36),(.14,.07),(.42,-.04),(.12,-.07),(.3,-.46),(.0,-.14),(-.14,-.07),(-.75,.42)]
for (x0,z0),(x1,z1) in zip(poly,poly[1:]):
    n=int(math.hypot(x1-x0,z1-z0)/.035)+1
    for i in range(n):
        o=dot((x0+(x1-x0)*i/n+random.gauss(0,.008),random.uniform(-.02,.02),z0+(z1-z0)*i/n+random.gauss(0,.008)),.02,parent=bird);appear(o,5.7)

# ---- set 3: kamar apartemen
R=Vector((60,0,0))
def b(x,y,z,sx,sy,sz,m,rep=1.0):return box(R+Vector((x,y,z)),(sx,sy,sz),m,rep=rep)
for i in range(-5,6):
    for j in range(-6,6):b(i*.8,j*.8,-.1,.8,.8,.2,tile,.8)
for sx in (-3.4,3.4):b(sx,0,1.6,.2,9,3.6,wall)
b(0,0,3.45,7,9,.2,wall)
for x,z,sx,sz in ((0,.35,6.8,.7),(0,3.2,6.8,.4),(-3.0,1.8,.8,2.4),(3.0,1.8,.8,2.4)):b(x,3.6,z,sx,.2,sz,wall)
for x in (-2.6,-.9,.9,2.6):b(x,3.55,1.85,.09,.09,2.35,dwood)
b(0,3.55,2.3,5.2,.08,.06,dwood);b(0,3.5,.72,5.3,.2,.08,wood)
sea=mat('sea',(.02,.07,.13),emit=.35,rough=.08)
b(0,15,-1.3,44,22,.2,sea)
for k,(c,z) in enumerate([((1,.36,.14),.2),((1,.45,.25),1.1),((.78,.34,.42),2.0),((.42,.24,.55),2.9),((.18,.15,.45),3.8),((.07,.08,.28),4.9)]):
    b(0,26,z,44,.2,1.1 if k<5 else 1.3,mat('sky%d'%k,c,emit=.85))
b(3.2,25.6,2.0,.9,.1,.9,mat('sun',(1,.85,.5),emit=4))
for x,z,w in ((-5,3.4,2.6),(1,3.9,3.2),(6,3.0,2.2),(-1.5,2.7,1.4)):
    for i in range(int(w*6)):b(x+random.uniform(-w/2,w/2),25.4,z+random.gauss(0,.09),.34,.1,.16,mat('cl%d'%i,(1,.62,.55),emit=.8))
for i in range(60):b(random.uniform(-5,8),random.uniform(9,23),-1.18,random.uniform(.2,.9),.07,.01,mat('gl%d'%i,(1,.55,.25),emit=1.6))
def tower(x,y,w,h,m,cell=.34):
    for i in range(w):
        for k in range(h):
            z=-1.2+k*cell
            b(x+i*cell,y,z,cell,cell,cell,win if (0<i<w-1 and k%2 and random.random()<.55) else m,cell)
    b(x+(w-1)*cell/2,y,-1.2+h*cell-.1,w*cell+.16,cell+.16,.1,dwood)
for x,y,w,h in ((-2.9,5.6,4,8),(-1.45,7.2,3,9),(1.15,6.4,3,8),(2.05,5.2,3,10),(-4.6,9,5,13),(3.4,9.5,5,14),(-.7,12,3,7),(.6,14,2,11),(-2.6,16,4,12),(2.4,17,4,9),(-7,14,6,16),(5.5,15,6,13)):
    tower(x,y,w,h,random.choice([brick,cob,wood,snow,brick]))
    if y<8:
        for k in range(2):b(x+.1+k*.7,y-.25,random.uniform(.5,1.7),.22,.05,.62,mat('sg%d_%d'%(int(x*9),k),random.choice([(1,.08,.4),(.05,.85,1),(1,.5,.05),(.3,1,.35)]),emit=2.6))
for i in range(30):b(-9+i*.62,22,-1.0+random.random()*.5,.5,.3,random.uniform(.5,1.9),mat('far%d'%i,(.07,.05,.16),emit=.9))
for x,y in ((.3,10),(-1.7,11.5)):
    b(x,y,-1.0,1.0,.3,.25,dwood);b(x,y,-.3,.05,.05,1.2,dwood)
    for k in range(5):b(x+.24-k*.02,y,-.6+k*.22,.5-k*.07,.04,.2,red)
for k,c in enumerate([(1,.1,.35),(.1,.8,1),(1,.6,.1)]):b(-1.4+k*1.4,4.6,2.2,.28,.06,.8,mat('neon',c,emit=4))
b(-2.85,1.2,1.0,.8,.9,2.0,white);b(-2.43,.9,1.35,.05,.06,.5,steel)
b(-2.8,2.6,.55,.9,1.4,1.1,dwood);b(-2.8,2.6,1.13,1.0,1.5,.07,wood)
for i in range(6):b(-2.8+random.uniform(-.2,.2),2.1+i*.2,1.3,.14,.14,random.uniform(.18,.4),random.choice([red,blue,white,steel]))
for x in (1.9,3.1):
    for y in (1.0,3.0):b(x,y,1.2,.1,.1,2.4,wood)
for z in (.5,1.65):
    b(2.5,2,z,1.3,2.1,.14,wood);b(2.5,2,z+.16,1.2,2.0,.18,red if z<1 else blue);b(2.5,2.75,z+.32,.9,.45,.14,white)
b(0,1.0,.02,1.0,3.0,.03,red)
b(-.9,3.0,.75,1.3,.6,.08,red)
for x in (-1.45,-.35):b(x,3.0,.37,.08,.5,.74,dwood)
b(-1.0,3.0,1.0,.5,.3,.4,steel);b(-.55,2.95,.9,.1,.1,.22,white)
for z in (1.9,2.5):
    b(-3.1,-.4,z,.35,1.6,.06,wood)
    for i in range(9):b(-3.1,-1.1+i*.17,z+.19,.22,.11,random.uniform(.2,.34),random.choice([red,blue,wood,white]))
b(0,.6,3.3,1.5,.22,.08,mat('tube',(.95,.97,1),emit=8))
def em(n,c,e):return mat(n,c,emit=e)
lr=em('lant',(1,.08,.03),2.2);gold=em('gold',(1,.55,.1),1.2);leaf=leafg;pink=em('pk',(1,.15,.5),3);cy_=em('cy',(.05,.8,1),3)
for x in (-2.1,2.1):
    b(x,2.6,3.0,.03,.03,.6,dwood);b(x,2.6,2.6,.34,.34,.3,lr);b(x,2.6,2.79,.2,.2,.06,gold);b(x,2.6,2.4,.2,.2,.06,gold);b(x,2.6,2.25,.05,.05,.24,gold)
for x,z,c in ((-2.75,2.4,pink),(2.75,2.55,cy_)):
    b(x,3.47,z,.55,.04,.9,dwood)
    for i in range(14):b(x+random.randrange(-2,3)*.09,3.44,z+random.randrange(-4,5)*.085,.09,.02,.085,c)
for x,y in ((-2.2,3.2),(1.35,3.2),(2.9,-.4)):
    b(x,y,.18,.34,.34,.36,red)
    for i in range(34):b(x+random.gauss(0,.14),y+random.gauss(0,.14),.55+abs(random.gauss(0,.2)),.11,.11,.11,leaf)
for i in range(60):b(random.uniform(-3,3),random.uniform(-2.5,3),.02,.09,.07,.02,random.choice([white,blue,wood,red]))
b(0,3.3,2.85,4.6,.04,.02,steel)
for i in range(11):b(-2+i*.4,3.3,2.66,.24,.03,.34,random.choice([blue,white,red]))
b(2.4,-1.2,.35,.7,.7,.7,wood);b(2.4,-1.2,.82,.4,.3,.24,steel);b(2.4,-1.36,.82,.3,.02,.17,cy_)
cC,gC=hug(60)

exec(open(H+'/parts2.py',encoding='utf8').read())
exec(open(H+'/fx.py',encoding='utf8').read())
exec(open(H+'/fx2.py',encoding='utf8').read())
# ---- lampu & render
def lamp(p,col,e,size,tgt):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.color=col;l.size=size;o=obj('l',l);o.location=p
    o.rotation_euler=(Vector(tgt)-Vector(p)).to_track_quat('-Z','Y').to_euler()
lamp((-61,-2,4),(1,.93,.85),170,3,(-60,0,0))
lamp((-1.8,-2.6,2.6),(1,.86,.74),55,1.5,(0,0,1.2));lamp((-1.6,1.3,2.8),(1,.25,.2),60,.8,(-.2,0,1.3));lamp((2.2,.6,2.2),(.4,.55,1),35,1,(0,0,1.2))
lamp((60,-.5,3.2),(1,.82,.62),90,2,(60,.5,0));lamp((57.8,-3,2.4),(.9,.6,.7),45,2,(60,0,1));lamp((60,3.2,2.4),(.45,.55,1),50,2.5,(60,0,1))
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True
bg=wd.node_tree.nodes['Background'];bg.inputs[0].default_value=(0,0,0,1)

cam=bpy.data.cameras.new('c');C=obj('c',cam);S.camera=C;cam.dof.use_dof=True
def E(u):return u*u*(3-2*u)
# tiap shot: (mulai, [(t, posisi, target, lensa, fstop)])
SHOTS=[
 (0,[(0,(-60,-.25,5.6),(-60,0,0),48,1.4),(1.95,(-60,.05,4.6),(-60,0,0),50,1.4)]),
 (1.95,[(1.95,(.55,-2.0,1.45),(.15,-.4,1.22),60,.9),(2.7,(-.25,-2.5,1.5),(.1,-.3,1.25),52,1.2),
        (3.8,(-.2,-5.2,1.6),(.05,0,1.35),48,2),(5.7,(.25,-5.6,1.65),(0,0,1.38),48,2),(7.7,(0,-5.9,1.6),(.1,0,1.45),46,2.2)]),
 (7.7,[(7.7,(60.1,-4.6,1.85),(60,0,1.4),32,2.8),(8.0,(60,-5.3,1.95),(60,.3,1.45),30,2.8)])]+SHOTS2
def camstate(t):
    k=[s for s in SHOTS if t>=s[0]-1e-6][-1][1]
    for a,c in zip(k,k[1:]):
        if t<=c[0]:break
    u=E(min(1,max(0,(t-a[0])/(c[0]-a[0]))))
    mix=lambda i:Vector(a[i]).lerp(Vector(c[i]),u)
    return mix(1),mix(2),a[3]+(c[3]-a[3])*u,a[4]+(c[4]-a[4])*u
CUTS=[round(s[0]*FPS) for s in SHOTS[1:]]
def apply(t,f=None):
    p,q,lens,fs=camstate(t);C.location=p;C.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler()
    cam.lens=lens;cam.dof.focus_distance=(q-p).length;cam.dof.aperture_fstop=fs*(.45 if t>=8 and t<29 else .8)
    bird.location=(1.35+.12*math.sin(t*2),.6,2.45+.1*math.sin(t*3));spark.location=(.08*(t%1),0,.05*math.sin(t*4))
    anim(t,f);acts(t,f)
    if f is not None:
        for d,path in ((C,'location'),(C,'rotation_euler'),(cam,'lens'),(bird,'location'),(spark,'location')):d.keyframe_insert(path,frame=f)
def vis(t):
    world(t)
    for o,a,bb in SHOW:
        for q in [o,*o.children_recursive]:q.hide_render=not(a<=t<bb)
r=S.render;r.engine='CYCLES';cy=S.cycles;cy.samples=A.samples;cy.use_denoising=True;cy.max_bounces=5
r.resolution_x=r.resolution_y=A.res;r.fps=FPS;S.view_settings.view_transform='Standard'
r.image_settings.file_format='JPEG';r.image_settings.quality=95;r.use_motion_blur=True;r.motion_blur_shutter=.5
try:cy.motion_blur_position='START'
except AttributeError:r.motion_blur_position='START'
r.use_persistent_data=True
# glow
S.use_nodes=True;nt=S.node_tree;nt.nodes.clear()
rl=nt.nodes.new('CompositorNodeRLayers');gl=nt.nodes.new('CompositorNodeGlare');gl.glare_type='FOG_GLOW';gl.threshold=.85;gl.size=7;gl.mix=-.5
co=nt.nodes.new('CompositorNodeComposite');nt.links.new(rl.outputs['Image'],gl.inputs[0]);nt.links.new(gl.outputs[0],co.inputs[0])
if A.stills:todo=[(round(float(v)*FPS),f'{A.out}/t{v}.jpg') for v in A.stills.split(',')]
else:
    todo=[(f,f'{A.out}/f{f:05d}.jpg') for f in (range(A.part,NF,A.parts))if f%A.step==0]
from PIL import ImageChops
def bloom(path,thr=185):
    from PIL import ImageFilter
    im=Image.open(path).convert('RGB');n=im.width;a=np.array(im,float)
    br=Image.fromarray((np.clip(a-thr,0,255)*(255/(255-thr))).astype(np.uint8)).resize((n//4,n//4))
    g=sum(np.array(br.filter(ImageFilter.GaussianBlur(r_*n/3600)).resize((n,n),Image.BILINEAR),float)*w for r_,w in ((6,.34),(20,.3),(60,.3)))
    a=255-(255-a)*(255-g.clip(0,255))/255
    lum=a@np.array((.3,.59,.11));a=lum[...,None]+(a-lum[...,None])*1.14
    yy,xx=np.mgrid[0:n,0:n]/n-.5;a*=(1-.22*np.clip((xx**2+yy**2)*2-.12,0,1))[...,None]
    Image.fromarray(a.clip(0,255).astype(np.uint8)).save(path,quality=95)
def teal(path):
    im=Image.open(path).convert('RGB');a=np.array(im,float)/255;l=(a@np.array((.3,.59,.11)))[...,None]
    a+=(1-l)**2*np.array((-.035,.02,.045))+l**2*np.array((.05,.012,-.045));a=np.clip(a,0,1)
    a=a*.82+.18*a*a*(3-2*a);Image.fromarray((a*255).astype(np.uint8)).save(path,quality=95)
def grade(path,t):
    im=Image.open(path).convert('RGB');n=im.width
    if t>=20:
        top,bot=((90,80,70),(130,100,70)) if t>=29 else ((40,40,110),(190,90,30))
    else:top,bot=((60,30,120),(150,45,30)) if 1.95<=t<7.7 else (((40,60,130),(150,70,25)))
    g=Image.new('RGB',(1,2));g.putpixel((0,0),top);g.putpixel((0,1),bot);g=g.resize((n,n),Image.BILINEAR)
    k=.12 if t<1.95 else .2
    Image.blend(im,ImageChops.screen(ImageChops.soft_light(im,g),ImageChops.multiply(g,Image.new('RGB',(n,n),(110,110,110)))),k*1.6).save(path,quality=95)
for f,path in todo:
    apply(f/FPS,f);apply((f if f+1 in CUTS else f+1)/FPS,f+1);S.frame_set(f);vis(f/FPS);r.filepath=path;bpy.ops.render.render(write_still=True);grade(path,f/FPS);bloom(path,205 if f/FPS<1.95 else (175 if f/FPS<8 else 215));teal(path);print('OK',path,flush=True)
