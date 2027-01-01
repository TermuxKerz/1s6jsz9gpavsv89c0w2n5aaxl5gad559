"""Video voxel kota neon - 1:1, 120 fps, motion blur. Lirik dibaca dari lirik-wordsync.txt.
python anim.py --out frames [--res 1080 --samples 16] [--start 0 --end 5908 | --frames 0,600]"""
import bpy, math, os, time, argparse, tempfile, itertools
import numpy as np
from mathutils import Vector, Matrix, Euler
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE=os.path.dirname(os.path.abspath(__file__))
ap=argparse.ArgumentParser()
ap.add_argument('--out',default='frames'); ap.add_argument('--res',type=int,default=1080); ap.add_argument('--samples',type=int,default=16)
ap.add_argument('--start',type=int,default=0); ap.add_argument('--end',type=int,default=-1); ap.add_argument('--frames',default='')
ap.add_argument('--fps',type=int,default=120); ap.add_argument('--lyrics',default=''); ap.add_argument('--offset',type=float,default=49.25)
ap.add_argument('--dry',action='store_true')
ARG=ap.parse_args()
FPS=ARG.fps; DUR=49.233; NF=int(round(DUR*FPS))
os.makedirs(ARG.out,exist_ok=True); TMP=tempfile.mkdtemp(); rng=np.random.default_rng(12)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
MY_SKIN=os.path.join(HERE,'skin.png'); FD=os.path.join(HERE,'fonts')
GIRL_SKIN=os.path.join(HERE,'skins','elaina.png')
NPC_SKINS=[os.path.join(HERE,'skins',n+'.png') for n in ('efe','kai','sunny','noor','steve','alex')]
S=32; yy,xx=np.mgrid[0:S,0:S]
exec(open(os.path.join(HERE,'lib.py'),encoding='utf-8').read())
_uid=itertools.count(); _tm=texmat
def texmat(name,a,emit=0.0,haze=True):
    m=_tm(f'{name}_{next(_uid)}',a,emit,haze)
    if emit>0: m.cycles.emission_sampling='NONE'    # pencahayaan pakai lampu, render jauh lebih cepat
    if emit<=.2 and not name.startswith(('skin','arm','sg')): surface_fx(m)
    return m
C={}
def surface_fx(m):
    N,L=m.node_tree.nodes,m.node_tree.links; b=N.get('Principled BSDF'); t=next(n for n in N if n.type=='TEX_IMAGE')
    g=N.new('ShaderNodeNewGeometry')
    def noise_(sc_):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=2; L.new(g.outputs['Position'],n.inputs['Vector']); return n.outputs['Fac']
    def mr(src,lo,hi):
        n=N.new('ShaderNodeMapRange'); L.new(src,n.inputs['Value'])
        for k,v in (('From Min',.32),('From Max',.68),('To Min',lo),('To Max',hi)): n.inputs[k].default_value=v
        return n.outputs['Result']
    fine=noise_(5.5)
    sc_=N.new('ShaderNodeVectorMath'); sc_.operation='SCALE'; L.new(t.outputs['Color'],sc_.inputs[0]); L.new(mr(noise_(.75),.8,1.17),sc_.inputs['Scale']); L.new(sc_.outputs[0],b.inputs['Base Color'])
    r0=b.inputs['Roughness'].default_value; L.new(mr(noise_(1.9),max(.02,r0*.45),min(1,r0*1.45)),b.inputs['Roughness'])
    bw=N.new('ShaderNodeRGBToBW'); L.new(t.outputs['Color'],bw.inputs[0])
    ad=N.new('ShaderNodeMath'); ad.inputs[1].default_value=0; L.new(bw.outputs[0],ad.inputs[0]); L.new(fine,ad.inputs[1])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.32; bp.inputs['Distance'].default_value=.07; L.new(ad.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])

# 4: instance scattering (mesh dipakai berulang)
_base={}
def _proto(kind,col):
    k=(kind,col)
    if k not in _base:
        hold=bpy.data.collections.new('proto'); vs=[]
        boxes=dict(tuft=[((-.09,0,.12),(.035,.035,.24)),((0,.04,.17),(.035,.035,.34)),((.08,-.03,.1),(.035,.035,.2)),((.03,.08,.08),(.035,.035,.16))],
                   pebble=[((0,0,.04),(.14,.1,.08))],litter=[((0,0,.012),(.22,.16,.012))],petal=[((0,0,0),(.07,.07,.018))])[kind]
        for ctr,sz in boxes:
            for d,cs in F: vs+=[tuple(ctr[i]+(p[i]-.5)*sz[i] for i in range(3)) for p in cs]
        o=mesh('p',vs,None,C_(col,.08),hold); _base[k]=o.data; bpy.data.objects.remove(o)
    return _base[k]
def scatter(c,kind,col,n,x0,x1,y0,y1,z,seed,parent=None,lo=.6,hi=1.5):
    r=np.random.default_rng(seed); me=_proto(kind,col)
    for i in range(n):
        o=bpy.data.objects.new('inst',me); c.objects.link(o); o.location=(r.uniform(x0,x1),r.uniform(y0,y1),z)
        o.rotation_euler=(0,0,r.uniform(0,6.3)); o.scale=(r.uniform(lo,hi),)*3; o.parent=parent

# 8: uap volumetrik
STEAM=[]
def steam(c,pos,w,h,dens=2.2,col=(.9,.92,.95)):
    m,N,L=newmat('steam'); tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'],mp.inputs[0])
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3.2; nz.inputs['Detail'].default_value=2; L.new(mp.outputs[0],nz.inputs['Vector'])
    ln=N.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; L.new(tc.outputs['Object'],ln.inputs[0])
    def mr(src,a,b_,c_,d):
        n=N.new('ShaderNodeMapRange'); n.clamp=True; L.new(src,n.inputs['Value'])
        for k,v in (('From Min',a),('From Max',b_),('To Min',c_),('To Max',d)): n.inputs[k].default_value=v
        return n.outputs['Result']
    mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(mr(nz.outputs['Fac'],.47,.66,0,dens),mu.inputs[0]); L.new(mr(ln.outputs['Value'],.15,.5,1,0),mu.inputs[1])
    pv=N.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value=(*col,1); L.new(mu.outputs[0],pv.inputs['Density'])
    pv.inputs['Emission Color'].default_value=(*col,1); L.new(mr(mu.outputs[0],0,dens,0,.12),pv.inputs['Emission Strength'])
    L.new(pv.outputs[0],N.new('ShaderNodeOutputMaterial').inputs['Volume'])
    vs=[tuple(p[i]-.5 for i in range(3)) for d,cs in F for p in cs]
    o=mesh('steam',vs,None,m,c); o.location=(pos[0],pos[1],pos[2]+h/2); o.scale=(w,w,h); STEAM.append(mp)
def practical(c,x,y,z,col,en=90):   # 7: lampu yang kelihatan + cahayanya
    bx_=obj_=None; b=Builder(c); bx(b,C_((40,42,48),0,.4,.7),x,y,z,.12,.12,3.1); bx(b,C_((40,42,48),0,.4,.7),x,y,z+3.1,.5,.5,.12)
    bx(b,emis(col,7),x,y,z+2.86,.3,.3,.24); b.done(); point(c,col,en,(x,y,z+2.7),.25)

# ================= lirik =================
def load_lyrics():
    p=ARG.lyrics or next((q for q in (os.path.join(HERE,n) for n in ('lirik-wordsync.txt','lirik.txt')) if os.path.exists(q)),None)
    if not p: print('PERINGATAN: file lirik tidak ada, video dibuat TANPA lirik'); return []
    out=[]
    for l in open(p,encoding='utf-8-sig'):
        l=l.strip()
        if not (l.startswith('<') and l.endswith('>')): continue
        for seg in l[1:-1].split('|'):
            q=seg.rsplit(':',2)
            try: w,a=q[0].strip(),float(q[1])-ARG.offset
            except (ValueError,IndexError): continue
            if w and -.4<=a<DUR: out.append((a,w))
    print('kata lirik dalam klip:',len(out)); return sorted(out)
LYR=load_lyrics()
def slot(a,b): return [(t,w) for t,w in LYR if a<=t<b]

# ================= teks 3D =================
def is_cjk(s): return any(ord(ch)>0x2E7F for ch in s)
def back(u): return 1+2.4*(u-1)**3+1.4*(u-1)**2
def txt_mat(color,emit=1.1):
    m,N,L=newmat('tx'); lw=N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=.45
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(lw.outputs['Facing'],mx.inputs[0])
    mx.inputs[6].default_value=(*color,1); mx.inputs[7].default_value=(color[0]*.32,color[1]*.26,color[2]*.4,1)
    e=N.new('ShaderNodeEmission'); L.new(mx.outputs[2],e.inputs[0]); e.inputs[1].default_value=emit
    am=finish(N,L,e.outputs[0]); m.cycles.emission_sampling='NONE'; return m,am.inputs[0]
def trs(pos,rot,scale): return Matrix.LocRotScale(Vector(pos),Euler(rot),Vector((scale,)*3))

class Txt:      # huruf halus (font vektor), dianimasikan per huruf
    def __init__(s,c,text,font,color,size=1.0,emit=1.1,depth=.12):
        path=os.path.join(FD,font); f=ImageFont.truetype(path,200)
        pref=[f.getlength(text[:i])/200*size for i in range(len(text)+1)]
        s.w=pref[-1]; s.size=size; s.L=[]; bf=bpy.data.fonts.load(path,check_existing=True)
        for i,ch in enumerate(text):
            if ch.isspace(): continue
            cu=bpy.data.curves.new('t','FONT'); cu.body=ch; cu.font=bf; cu.size=size; cu.align_x='CENTER'; cu.align_y='BOTTOM_BASELINE'
            cu.extrude=depth*size*.5; cu.bevel_depth=.008*size
            o=bpy.data.objects.new('t',cu); c.objects.link(o); m,al=txt_mat(color,emit); cu.materials.append(m); o.hide_render=True
            s.L.append((o,(pref[i]+pref[i+1])/2-s.w/2,al))
    def show(s,t,t0,t1,pos,rot=(math.pi/2,0,0),scale=1.0,anim='pop',stag=.045,fade=.18,alpha=1.0):
        M=trs(pos,rot,scale)
        for i,(o,cx,al) in enumerate(s.L):
            u=(t-t0-i*stag)/.24
            if not (t0<=t<t1) or u<=0: o.hide_render=True; continue
            o.hide_render=False; u=min(1,u); e=1-(1-u)**3; dy=0; rx=0; sz=1; a=alpha*min(1,u*3)
            if anim=='pop': sz=back(u)
            elif anim=='drop': dy=(1-back(u))*1.5*s.size
            elif anim=='flip': rx=(1-e)*1.7; sz=.35+.65*e
            elif anim=='rise': dy=-(1-e)*.8*s.size
            if fade and t>t1-fade: a*=max(0,(t1-t)/fade); dy+=(1-max(0,(t1-t)/fade))*.2*s.size
            o.matrix_world=M@Matrix.Translation((cx,dy,0))@Matrix.Rotation(rx,4,'X')@Matrix.Scale(max(sz,1e-3),4)
            al.default_value=float(a)

class Vox:      # huruf dari kubus piksel (gaya Minecraft); bisa dirakit / pecah
    def __init__(s,c,text,color,height=1.0,emit=1.3,vertical=False,font='vt323.ttf'):
        cj=is_cjk(text); px=16 if cj else 18
        f=ImageFont.truetype(CJK,px,index=3) if cj else ImageFont.truetype(os.path.join(FD,font),px)
        cell=height/px; s.cell=cell; s.ch=[]; n=len(text); adv=[max(1,f.getlength(ch)) for ch in text]
        if vertical: offs=[(0,((n-1)/2-i)*px*1.1*cell) for i in range(n)]; s.w=max(adv)*cell
        else:
            s.w=sum(adv)*cell; x=-s.w/2; offs=[]
            for a in adv: offs.append((x+a*cell/2,0)); x+=a*cell
        for i,ch in enumerate(text):
            if ch.isspace(): continue
            W,H=int(adv[i])+10,int(px*1.8)
            img=Image.new('L',(W,H),0); d=ImageDraw.Draw(img); d.fontmode='1'; d.text((W/2,H/2),ch,font=f,fill=255,anchor='mm')
            ys,xs=np.nonzero(np.array(img)>127)
            if not len(xs): continue
            P=np.c_[(xs+.5-W/2)*cell,(H/2-ys-.5)*cell,np.zeros(len(xs))]
            m,al=txt_mat(color,emit)
            o=mesh('v',s._co(P,1.0).tolist(),None,m,c); o.hide_render=True
            r=np.random.default_rng(100+i+7*n)
            s.ch.append(dict(o=o,off=offs[i],al=al,P=P,rand=r.normal(0,1,(len(P),3)),dl=r.random(len(P)),i=i,moved=False))
    def _co(s,P,scv):
        cube=CUBE*np.array((s.cell*.95,s.cell*.95,s.cell*1.7))
        return (cube[None]*np.broadcast_to(scv,(len(P),))[:,None,None]+P[:,None,:]).reshape(-1,3)
    def show(s,t,t0,t1,pos,rot=(math.pi/2,0,0),scale=1.0,anim='pop',fade=.15,alpha=1.0,out=None,odur=.4,stag=.05):
        M=trs(pos,rot,scale)
        for d in s.ch:
            ti=t0[min(d['i'],len(t0)-1)] if isinstance(t0,list) else t0+d['i']*stag
            dur=.45 if anim=='assemble' else .22
            if anim=='assemble': ti-=.22
            o=d['o']; u=(t-ti)/dur
            if u<=0 or t>=t1: o.hide_render=True; continue
            o.hide_render=False; u=min(1,u); e=1-(1-u)**3; dy=0; sz=1; rx=0; a=alpha*min(1,u*3)
            if anim=='pop': sz=back(u)
            elif anim=='drop': dy=(1-back(u))*s.cell*24
            elif anim=='flip': rx=(1-e)*1.7
            P=d['P']; scv=1.0; moved=False
            if anim=='assemble' and u<1:
                k=(1-np.clip(u*1.5-d['dl']*.5,0,1))**3; P=P+d['rand']*(k*s.cell*13)[:,None]; moved=True
            if out=='burst' and t>t1-odur:
                v=(t-(t1-odur))/odur; P=P+d['rand']*(v*v*s.cell*20)+np.array((0,v*s.cell*8,0)); scv=max(0,1-v*v); moved=True
            elif fade and t>t1-fade: a*=max(0,(t1-t)/fade)
            if moved or d['moved']:
                o.data.vertices.foreach_set('co',s._co(P,scv).astype(np.float32).ravel()); o.data.update(); d['moved']=moved
            x,y=d['off']; o.matrix_world=M@Matrix.Translation((x,y+dy,0))@Matrix.Rotation(rx,4,'X')@Matrix.Scale(max(sz,1e-3),4)
            d['al'].default_value=float(a)

def word(c,text,color,size,font='serif_bi.ttf',emit=1.1):
    return Vox(c,text,color,size*.95,emit) if is_cjk(text) else Txt(c,text,font,color,size,emit)
def line_x(objs,gap,center=0.0):   # posisi x tiap kata supaya sebaris dan terpusat
    total=sum(o.w for o in objs)+gap*max(0,len(objs)-1); x=center-total/2; out=[]
    for o in objs: out.append(x+o.w/2); x+=o.w+gap
    return out,total
def face(pos):
    d=C['pos']-Vector(pos); return (math.pi/2,0,math.atan2(d.x,-d.y))

# ================= kamera, karakter =================
cam=bpy.data.cameras.new('c'); cam.sensor_width=36; cam.clip_end=4000
CAM=bpy.data.objects.new('c',cam); sc.collection.objects.link(CAM); sc.camera=CAM
F0,KS=10,(-3,0,3)
def campath(keys):      # kurva halus (Hermite monoton), seperti kurva animasi Blender
    ts=np.array([k[0] for k in keys]); Y=np.array([[*k[1],*k[2],k[3],k[4]] for k in keys],float)
    h=np.diff(ts)[:,None]; d=np.diff(Y,axis=0)/h; m=np.zeros_like(Y); m[0]=d[0]; m[-1]=d[-1]*.5
    for i in range(1,len(ts)-1):
        w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]
        with np.errstate(divide='ignore',invalid='ignore'): hm=(w1+w2)/(w1/d[i-1]+w2/d[i])
        m[i]=np.where(d[i-1]*d[i]>0,hm,0)
    def f(t):
        if t<=ts[0]: y=Y[0]+m[0]*(t-ts[0])
        elif t>=ts[-1]: y=Y[-1]+m[-1]*(t-ts[-1])
        else:
            i=int(np.searchsorted(ts,t,side='right')-1); H=ts[i+1]-ts[i]; u=(t-ts[i])/H; u2,u3=u*u,u*u*u
            y=(2*u3-3*u2+1)*Y[i]+(u3-2*u2+u)*H*m[i]+(-2*u3+3*u2)*Y[i+1]+(u3-u2)*H*m[i+1]
        return Vector(y[0:3]),Vector(y[3:6]),float(y[6]),float(y[7])
    return f
def hand(t,a): return Vector((math.sin(t*2.1)+.3*math.sin(t*5.3),0,.7*math.sin(t*2.9+1)))*a
def set_camera(st,t):
    prev=None; kick=st.get('shake',lambda t:0.0)
    def state(tk):
        pos,tgt,lens,roll=st['cam'](tk); a=kick(tk)
        pos=pos+hand(tk,st.get('hand',.018))+Vector((math.sin(tk*47)+math.sin(tk*71),0,math.sin(tk*59)))*a
        return pos,(tgt-pos).normalized().to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(roll,3,'Z'),lens
    for k in KS:
        pos,R,_=state(t+k/FPS); e=R.to_euler('XYZ',prev) if prev else R.to_euler('XYZ'); prev=e
        CAM.location=pos; CAM.rotation_euler=e; CAM.keyframe_insert('location',frame=F0+k); CAM.keyframe_insert('rotation_euler',frame=F0+k)
    pos,R,lens=state(t); cam.lens=lens
    tgt=st['cam'](t)[1]; fp=Vector(st['focus'](t)) if 'focus' in st else tgt
    cam.dof.use_dof=True; cam.dof.focus_distance=max(.6,(fp-pos).length); cam.dof.aperture_fstop=st.get('fstop',.55)
    C.update(pos=pos,R=R,right=R.col[0].copy(),up=R.col[1].copy(),fwd=-R.col[2],th=18/lens)
def animate(J,fn,t):
    for k in KS:
        pose(J,fn(t+k/FPS))
        for o in J.values(): o.keyframe_insert('location',frame=F0+k); o.keyframe_insert('rotation_euler',frame=F0+k)
def keyloc(o,fn,t):
    for k in KS: o.location=fn(t+k/FPS); o.keyframe_insert('location',frame=F0+k)
def posed(t,pos,rz,**kw):
    p=idle(t,pos,rz); p.update(kw); return p
def meshes_of(c,J):
    root=J['root']
    def under(o):
        while o:
            if o==root: return True
            o=o.parent
        return False
    return [o for o in c.objects if o.type=='MESH' and under(o)]
def group(c,fn):
    before=set(c.objects); b=Builder(c); fn(b,c); b.done()
    root=bpy.data.objects.new('g',None); c.objects.link(root)
    for o in set(c.objects)-before-{root}:
        if o.parent is None: o.parent=root
    return root
def hide_tree(root,c,flag):
    for o in c.objects:
        p=o
        while p:
            if p==root: o.hide_render=flag; break
            p=p.parent
def quad_on(c,parent,verts,mat,name='q'):
    o=mesh(name,verts,[(0,0),(1,0),(1,1),(0,1)],mat,c); o.parent=parent; return o
def pixtex(text,color,W,H,xy,size=20):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); d.fontmode='1'
    f=ImageFont.truetype(CJK,size-4,index=3) if is_cjk(text) else ImageFont.truetype(os.path.join(FD,'vt323.ttf'),size)
    d.text((xy[0]+1,xy[1]+1),text,font=f,fill=(70,0,10,255),anchor='mm'); d.text(xy,text,font=f,fill=(*color,255),anchor='mm')
    return np.array(im,float)

EMB_M=lambda t: posed(t,(-.6,0,0),1.06,head=(.1+.02*math.sin(t*1.3),.14,-.28+.03*math.sin(t*.9)),aR=(-1.15,0,.3),eR=(-.3,0,0),aL=(-1.15,0,-.34),eL=(-.5,0,0),torso=(.04+.012*math.sin(t*2.2),0,0))
EMB_G=lambda t: posed(t+1.3,(.78,.42,0),-1.18,head=(.14,-.14,.3+.04*math.sin(t*.8)),aR=(-1.82,0,.2),eR=(-.42,0,0),aL=(-1.82,0,-.2),eL=(-.42,0,0),torso=(.03,0,0))
def shifted(fn,off):
    def f(t):
        p=fn(t); p['pos']=p['pos']+Vector(off); return p
    return f

# ================= langit =================
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; _N=wd.node_tree.nodes; _L=wd.node_tree.links
_tc=_N.new('ShaderNodeTexCoord'); _sx=_N.new('ShaderNodeSeparateXYZ'); _L.new(_tc.outputs['Generated'],_sx.inputs[0])
_rp=_N.new('ShaderNodeValToRGB'); _L.new(_sx.outputs['Z'],_rp.inputs[0]); _el=_rp.color_ramp.elements
_el[0].position=0; _el[1].position=1; _el.new(.07); _el.new(.28); _L.new(_rp.outputs[0],_N['Background'].inputs[0])
def sky(cols):
    for i,k in enumerate(cols): _el[i].color=(*[float(v) for v in k],1)
def mix3(a,b,k): return tuple(float(x+(y-x)*k) for x,y in zip(a,b))

exec(open(os.path.join(HERE,'sets.py'),encoding='utf-8').read())

TIMELINE=[(0,'floor'),(1.78,'void'),(7.62,'room'),(9.9,'tower'),(23.0,'street'),(28.6,'cab'),(37.4,'tunnel'),(43.45,'white')]
CUTS=[1.78,7.62,9.9,23.0,25.75,28.6,37.4,43.45]
SETS={}
def use(name):
    if name not in SETS:
        c=coll(name); st={'c':c}; BUILD[name](st,c); SETS[name]=st
    for n,v in SETS.items(): v['c'].hide_render=n!=name
    return SETS[name]
def set_at(t): return [n for a,n in TIMELINE if t>=a][-1]
def fade_at(t): return ease(t,.05,.45)*(1-ease(t,47.7,48.95))

def update(t):
    name=set_at(t); st=use(name); clear_fx(); set_camera(st,t)
    env=st['update'](st,t)
    if name!='white':
        if 'soft' not in st:
            l=bpy.data.lights.new('softbox','AREA'); l.size=3.5; l.color=(1,.86,.68); st['soft']=bpy.data.objects.new('softbox',l); st['c'].objects.link(st['soft'])
        tg=st['cam'](t)[1]; d=min(11,max(3,(tg-C['pos']).length)); o=st['soft']
        o.location=tg-C['right']*d*.75+Vector((0,0,d*.6))-C['fwd']*d*.35
        o.rotation_euler=(tg-o.location).to_track_quat('-Z','Y').to_euler(); o.data.energy=7.5*d*d*(1 if name!='void' else .7)
    for mp in STEAM: mp.inputs['Location'].default_value=(.06*math.sin(t),.04*t%7,-t*.55)
    sky(env['sky']); set_haze(*env.get('haze',((0,0,0),1,2,0)))
    sh=1.2
    for k in CUTS: sh=max(sh,1.2+2.8*max(0,1-abs(t-k)/.35))
    sc.render.motion_blur_shutter=sh
    sc.frame_set(F0); return name

# ================= render + post =================
r=sc.render; r.engine='CYCLES'; cy=sc.cycles
try:
    pr=bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX','CUDA'):
        try: pr.compute_device_type=kind
        except TypeError: continue
        pr.get_devices()
        if any(d.type==kind for d in pr.devices):
            for d in pr.devices: d.use=d.type==kind
            cy.device='GPU'; print('GPU:',kind); break
except Exception as ex: print('GPU tidak aktif:',ex)
cy.samples=ARG.samples; cy.use_denoising=True; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.035
cy.volume_bounces=0; cy.volume_step_rate=.6; cy.max_bounces=5; cy.transmission_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=3; cy.transparent_max_bounces=20; cy.sample_clamp_indirect=6
r.resolution_x=r.resolution_y=ARG.res; r.use_persistent_data=True; r.use_motion_blur=True
sc.view_settings.view_transform='Standard'; r.filepath=f'{TMP}/r.png'

PROFILE=dict(floor=(165,1.15,(4,-2,0),(12,2,-8),.45),void=(168,1.15,(-4,4,14),(12,2,2),.4),room=(184,1.05,(-8,7,12),(18,6,-14),.36),
             tower=(220,.9,(-7,4,14),(15,6,-12),.28),sunset=(175,1.15,(-12,7,14),(20,3,-18),.36),street=(172,1.1,(-8,6,16),(14,3,-10),.36),
             cab=(172,1.1,(-8,8,8),(18,5,-14),.42),tunnel=(170,1.15,(-7,8,5),(16,8,-12),.4),white=(238,.5,(0,0,2),(4,1,0),.08))
ZOOM=[(1.78,.07),(7.62,.08),(9.9,.025),(23.0,.09),(28.6,.07),(37.4,.08),(43.45,.06)]
FLASH=[(7.62,.75,(255,200,225),.22),(23.0,.2,(255,170,110),.2),(36.25,.62,(255,150,70),.35),(43.45,.95,(255,255,255),.35)]
def post(t,name,out):
    im=Image.open(f'{TMP}/r.png').convert('RGB'); n=ARG.res; k=n/900
    zb=sum(a*max(0,1-abs(t-c)/.17) for c,a in ZOOM)
    if zb>.004:
        acc=np.array(im,float)
        for i in range(1,9):
            m=n*zb*i/8/2; acc+=np.array(im.resize((n,n),Image.BILINEAR,box=(m,m,n-m,n-m)),float)
        im=Image.fromarray((acc/9).astype(np.uint8))
    a=np.array(im,float)
    prof='sunset' if name=='tower' and t>19.9 else name
    thr,gain,sh,hi,vig=PROFILE[prof]
    br=Image.fromarray((np.clip(a-thr,0,255)*(255/(255-thr))).astype(np.uint8))
    small=br.resize((n//4,n//4),Image.BILINEAR)
    g=sum(np.array(small.filter(ImageFilter.GaussianBlur(rd*k/4)).resize((n,n),Image.BILINEAR),float)*w for rd,w in ((5,.4),(18,.34),(60,.34)))
    a=255-(255-a)*(255-(g*gain).clip(0,255))/255
    if name in('street','tunnel','void'):
        hl=br.resize((n//12,n),Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.2*k)).resize((n,n),Image.BILINEAR)
        a=255-(255-a)*(255-np.array(hl,float)*arr((.08,.13,.28)))/255
    lum=(a@arr((.3,.59,.11)))[...,None]/255
    a=a+arr(sh)*(1-lum)**2+arr(hi)*lum**2
    a=lum*255+(a-lum*255)*1.12
    s_=np.clip(a/255,0,1); a=255*(s_+(.04 if name=='white' else .18)*s_*(1-s_)*(2*s_-1))
    y_,x_=np.mgrid[0:n,0:n]/n-.5
    a*=(1-vig*np.clip((x_**2+y_**2)*2.1-.1,0,1))[...,None]
    for t0,pk,col,dec in FLASH:
        f=pk*(1-(t-t0)/dec) if t0<=t<t0+dec else pk*(t-t0+.09)/.09 if t0-.09<t<t0 else 0
        if f>0: a=a+(arr(col)-a)*f
    a*=fade_at(t)
    a+=np.random.default_rng(int(t*FPS)).normal(0,1.3,(n,n,1))*min(1,fade_at(t)*3)
    im=Image.fromarray(a.clip(0,255).astype(np.uint8))
    R_,G_,B_=im.split(); d=max(1,round(1.2*k))
    R_=R_.resize((n+2*d,n+2*d),Image.BILINEAR).crop((d,d,n+d,n+d))
    Image.merge('RGB',(R_,G_,B_)).save(out+'.tmp',format='JPEG',quality=95); os.replace(out+'.tmp',out)

if ARG.frames: frames=[int(v) for v in ARG.frames.split(',')]
else: frames=range(ARG.start,NF if ARG.end<0 else min(ARG.end,NF))
todo=[f for f in frames if not os.path.exists(f'{ARG.out}/f{f:05d}.jpg')]
print(len(todo),'frame akan dirender (total video',NF,'frame @',FPS,'fps)',flush=True); t0=time.time()
for i,f in enumerate(todo):
    t=f/FPS; out=f'{ARG.out}/f{f:05d}.jpg'
    if fade_at(t)<=0 and not ARG.dry: Image.new('RGB',(ARG.res,ARG.res)).save(out,quality=95); continue
    name=update(t)
    if ARG.dry: continue
    bpy.ops.render.render(write_still=True); post(t,name,out)
    el=time.time()-t0; print(f'>> frame {f} ({name}) | rata-rata {el/(i+1):.1f} dtk | sisa {el/(i+1)*(len(todo)-i-1)/60:.0f} menit',flush=True)
print('SELESAI',len(todo))
