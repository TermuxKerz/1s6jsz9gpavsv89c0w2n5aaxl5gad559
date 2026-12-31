# adegan 8-49 dtk (dipanggil full.py)
LRC=[(w,float(a)) for w,a,z in (re.findall(r'[<|]([^<|>:\n]+):([\d.]+):([\d.]+)',open(H+'/lirik.lrc',encoding='utf8').read()) if os.path.exists(H+'/lirik.lrc') else [])]
def L(a,z,ph,sep=' '):
    t=[w for w,s in LRC if a<=s<z];return sep.join(t) if t else ph
cjk=next((FT(p) for p in ('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc') if os.path.exists(p)),mc)
_C={}
def cube(p,s,m,parent=None,bev=0):
    k=(tuple(round(v,3) for v in s),m.name,bev)
    if k not in _C:
        o=box((0,0,0),s,m,bev=bev);_C[k]=o.data;bpy.data.objects.remove(o)
    o=obj('c',_C[k],parent);o.location=p
    if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=1
    return o
def E_(n,c,e=2.0):return bpy.data.materials.get(n) or mat(n,c,emit=e)
def fit(o,w):
    bpy.context.view_layer.update();o.scale.x=min(o.scale.x,w/max(o.dimensions.x,.01)*o.scale.x)
def label(body,p,size,m,w=None,font=None,parent=None,rot=(math.pi/2,0,0),t0=None,t1=99):
    o=text(body,p,size,m,font or cjk,parent,rot=rot)
    if w:fit(o,w)
    if t0 is not None:appear(o,t0,t1)
    return o
def V(x,y=0,z=0):return Vector((x,y,z))
ink=E_('ink2',(.02,.015,.015),0);cream=E_('cream',(.85,.76,.56),.35);txw=E_('txw',(1,.96,.9),1.6);txr=E_('txr',(.8,.02,.03),1.3)
neon=[E_('n%d'%i,c,1.5) for i,c in enumerate([(1,.06,.35),(.05,.8,1),(1,.5,.03),(.25,1,.35),(.75,.15,1)])]
asphalt=tex('asphalt',lambda x,y:(46,46,54),9);paving=tex('paving',lambda x,y:(96,90,92) if x%16==0 or y%16==0 else (150,142,138),8)
concrete=tex('concrete',lambda x,y:(146,130,108),12);taxi=mat('taxi',(.55,.012,.012),emit=.08,rough=.3);silver=mat('silver',(.45,.47,.5),emit=.05,rough=.3)
glass=mat('glass',(.03,.05,.08),rough=.05,alpha=.28);tyre=mat('tyre',(.012,.012,.014))
def light(p,tgt,col,e,size):lamp(p,col,e,size,tgt)
def lamp(p,col,e,size,tgt):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.color=col;l.size=size;o=obj('l',l);o.location=p
    o.rotation_euler=(Vector(tgt)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def person(skin,p,face,arms=0.0,sc=1.0,parent=None):
    J=rig(H+'/'+skin+'.png',skin,0,face);J['root'].location=p;J['root'].parent=parent;J['root'].scale=(sc,sc,sc)
    for n in 'RL':J['a'+n].rotation_euler.x=-arms
    return J
def sit(J):
    for n,s in (('R',-1),('L',1)):J['l'+n].rotation_euler=(-1.5,0,s*.12);J['a'+n].rotation_euler=(-.8,0,-s*.15)
    J['head'].rotation_euler=(.4,0,0);J['torso'].rotation_euler.x=.12
def sky(o,y,cols,w=90,h=4.5,z0=-3):
    m=mat('skyg%d'%int(o.x),(0,0,0));N=m.node_tree.nodes;Lk=m.node_tree.links;bs=N['Principled BSDF']
    g=N.new('ShaderNodeNewGeometry');sp=N.new('ShaderNodeSeparateXYZ');Lk.new(g.outputs['Position'],sp.inputs[0])
    mr=N.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=o.z+z0;mr.inputs['From Max'].default_value=o.z+z0+h*len(cols)
    Lk.new(sp.outputs['Z'],mr.inputs['Value']);rp=N.new('ShaderNodeValToRGB');Lk.new(mr.outputs[0],rp.inputs[0]);E2=rp.color_ramp.elements
    for k,c in enumerate(cols):
        t_=k/(len(cols)-1)
        e=E2[0] if k==0 else (E2[-1] if k==len(cols)-1 else E2.new(t_))
        e.position=t_;e.color=(*c,1)
    Lk.new(rp.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.9
    cube(o+V(0,y,z0+h*len(cols)/2),(w,.2,h*len(cols)),m)
def cloud(c,s,top=(1,.97,.95),low=(.62,.7,.9)):
    mt=E_('cltop%.2f%.2f'%(top[1],top[2]),top,.85);mm=E_('clmid%.2f%.2f'%(top[1],top[2]),tuple((a_+b_)/2 for a_,b_ in zip(top,low)),.8);ml=E_('cllow%.2f%.2f'%(low[0],low[2]),low,.75)
    for dx,rx,rz in ((-2.2,1.6,.9),(0,2.3,1.7),(2.1,1.7,1.1),(3.6,1.0,.6)):
        for i in range(-6,7):
            for k in range(0,7):
                x,z=i*.42,k*.42
                if (x/rx)**2+(z/rz)**2<=1:
                    cube(c+V((dx+x)*s,random.uniform(-.12,.12)*s,z*s),(.44*s,.5*s,.44*s),ml if k==0 else (mm if k==1 else mt),bev=.07*s)
def tower2(o,x,y,z0,w,h,m,cell=.5):
    for i in range(w):
        for k in range(h):
            lit=0<i<w-1 and k%2 and random.random()<.5
            cube(o+V(x+i*cell,y,z0+k*cell),(cell,cell,cell),win if lit else m)
    cube(o+V(x+(w-1)*cell/2,y,z0+h*cell-.15),(w*cell+.2,cell+.2,.14),dwood)
def signbox(p,w,h,i,body='',parent=None):
    cube(p,(w,.1,h),ink,parent)
    for dx,dz,sx,sz in ((0,h/2,w,.06),(0,-h/2,w,.06),(w/2,0,.06,h),(-w/2,0,.06,h)):cube(Vector(p)+V(dx,-.06,dz),(sx,.05,sz),neon[i%5],parent)
    if body:
        vert=h>w;label('\n'.join(body) if vert else body,Vector(p)+V(0,-.09,0),min(w,h)*.6,neon[(i+1)%5],w=w*.85,parent=parent)

# ===== A: fasad gedung, 8-12.6 =====
A_=V(200)
for x,z,w,h in ((-4.6,3,4.8,12),(4.6,3,4.8,12),(0,-1.6,4.4,2.4),(0,4.0,4.4,1.6),(0,8.2,4.4,2.6)):cube(A_+V(x,0,z),(w,.5,h),concrete)
cube(A_+V(0,3.2,1.4),(5,.2,8),wall);cube(A_+V(0,1.6,-.45),(4.4,3.2,.1),tile);cube(A_+V(0,1.6,3.1),(4.4,3.2,.1),wall)
for z in (-.4,3.2,4.8,6.9):
    for x in (-2.2,2.2):cube(A_+V(x,-.3,z+1.5),(.14,.14,3.0 if z<4 else 2.1),leafg if z>4 else wood)
    cube(A_+V(0,-.3,z),(4.6,.16,.14),wood)
cube(A_+V(0,1.6,4.9),(4.4,3.2,.1),tile);cube(A_+V(0,2.9,5.9),(4.4,.2,2),steel);cube(A_+V(0,1.5,6.7),(1.2,.2,.08),E_('tube2',(.95,.97,1),6))
person('cowo',A_+V(-.65,1.0,4.95),-math.pi/2);person('elaina',A_+V(.65,1.0,4.95),math.pi/2,sc=.95)
person('cowo',A_+V(-.28,1.2,-.4),1.3,1.4);person('elaina',A_+V(.28,1.2,-.4),-1.3,1.5,.95)
for x in (-1.7,1.6):cube(A_+V(x,2.4,.1),(.8,.8,1.0),dwood);cube(A_+V(x,2.4,.75),(.3,.3,.3),leafg)
label(L(58.0,59.5,'TEKS-A').split()[-1],A_+V(0,-.45,2.5),.75,E_('gold2',(1,.6,.15),1.8),w=3.6,font=mc,t0=8.4)
label(L(59.5,62.9,'TEKS-B TEKS-C TEKS-D').rsplit(' ',1)[0].upper(),A_+V(0,-.45,4.0),.55,ink,w=4.2,t0=9.8)
cube(A_+V(0,-.35,8.0),(4.6,.2,1.3),steel);label(L(60.3,63,'TEKS-E').split()[-1].upper(),A_+V(0,-.5,8.0),1.05,txw,w=4.2,t0=10.8)
for i,(x,y,z,w,h) in enumerate(((-3.0,-1.0,1.2,.9,3.0),(3.0,-1.1,1.0,.9,2.8),(-3.9,-.6,5.0,1.1,2.4),(3.8,-.7,5.2,1.0,2.6),(-2.7,-.4,7.4,.7,1.4))):
    signbox(A_+V(x,y,z),w,h,i,['大押','藥房','酒家','麵','茶'][i])
for x in (-4.8,-3.4,3.4,4.8):
    for z in (-.2,2.6,7.6):cube(A_+V(x,-.3,z),(.9,.1,1.1),win if random.random()<.5 else blue);cube(A_+V(x,-.5,z-.75),(1.0,.45,.35),silver,bev=.03)
for i in range(8):cube(A_+V(2.5+i*.24,-.7,3.5-.02*i),(.2,.04,.5),random.choice([blue,red,white]))
light(A_+V(-3,-7,9),A_+V(0,0,3),(1,.82,.66),900,4);light(A_+V(4,-5,0),A_+V(0,0,2),(.55,.5,1),350,3)
light(A_+V(0,.6,2.8),A_+V(0,2,0),(1,.8,.6),60,1);light(A_+V(0,.4,6.8),A_+V(0,2,5),(.9,.95,1),50,1)

# ===== B/C: rooftop + telepon, 12.6-20.6 =====
B_=V(400)
for i in range(-8,9):
    for j in range(-4,7):cube(B_+V(i,j,-.15),(1,1,.3),paving)
for i in range(-8,9):cube(B_+V(i,6.8,.3),(.98,.35,.6),brick,bev=.02)
cube(B_+V(0,30,-1.5),(90,44,.2),mat('sea2',(.05,.13,.2),emit=.4,rough=.08))
day=[(.62,.74,.9),(.52,.7,.95),(.36,.58,.92),(.25,.46,.85),(.18,.36,.75),(.14,.28,.66),(.1,.22,.56)]
sky(B_,55,day,z0=-1,h=3.6)
for i in range(70):
    x=-34+i;tower2(B_,x+random.random(),random.uniform(34,46),-1.4,random.randint(2,3),random.randint(4,14 if i%9 else 24),random.choice([steel,snow,cob]),.55)
for x,z,s_ in ((-22,13,1.5),(-9,18,1.0),(3,12.5,1.3),(15,17,1.6),(27,11,1.0),(-30,21,1.2),(8,23,.8)):cloud(B_+V(x,50+random.random()*3,z),s_)
cube(B_+V(-14,52,14),(1.4,.1,1.4),E_('sunB',(1,.95,.75),5))
for x,y in ((7,17),(-10,22)):
    cube(B_+V(x,y,-1.0),(3.4,1,.7),dwood,bev=.05);cube(B_+V(x,y,.9),(.12,.12,3.6),wood)
    for k in range(9):cube(B_+V(x+.95-k*.06,y,-.3+k*.32),(1.9-k*.18,.08,.3),red)
for k,(x,y) in enumerate(((-5,2),(5.5,3),(-6,6.2),(3.5,6.2))):
    cube(B_+V(x,y,.45),(.9,.8,.9),silver,bev=.05);cube(B_+V(x,y-.42,.45),(.6,.05,.6),tyre)
for z_,y_ in ((1.9,.2),(1.7,4.4)):
    for x in (-4.6,4.6):cube(B_+V(x,y_,z_/2),(.07,.07,z_),hay)
    cube(B_+V(0,y_,z_),(9.2,.025,.025),steel)
    for i in range(16):
        if abs(i-7.5)>2:cube(B_+V(-4.4+i*.58,y_,z_-.36),(.45,.06,random.uniform(.45,.7)),random.choice([blue,red,white,roof,leafp]),bev=.02)
for x in (-6.5,6.6):signbox(B_+V(x,6.4,2.2),.8,2.4,int(x)%5,'銀行' if x<0 else '冰室')
label(L(63.7,65.0,'TEKS-F TEKS-G'),B_+V(0,4.6,1.0),1.0,txw,w=7,font=mc,t0=13.0,t1=14.6)
label(L(63.7,65.9,'TEKS-F TEKS-G').replace(' ','\n'),B_+V(0,2.5,3.6),1.0,txr,w=4,font=mc,t0=14.6)
# bilik telepon
for x in (-1.35,1.35):
    for y in (1.4,2.9):cube(B_+V(x,y,1.55),(.12,.12,3.1),blue,bev=.02)
cube(B_+V(0,2.15,3.2),(3,1.7,.25),blue,bev=.04);cube(B_+V(0,2.9,.45),(2.6,.08,.08),silver)
cube(B_+V(.25,2.5,1.45),(1.25,.4,1.9),white,bev=.04);cube(B_+V(.25,2.29,2.6),(1.25,.08,.55),cream)
label(L(65.8,66.3,'TEKS-H'),B_+V(.25,2.22,2.6),.36,txr,w=1.15,font=mc,t0=16.4)
cube(B_+V(.35,2.27,2.0),(.55,.05,.34),E_('lcd',(.4,.7,.2),.8));label(L(66.3,67.2,'TEKS-I\nTEKS-J',sep='\n'),B_+V(.35,2.23,2.0),.15,ink,w=.5,font=mc,t0=16.5)
for r_ in range(4):
    for c_ in range(3):
        p=B_+V(.19+c_*.16,2.27,1.66-r_*.16);cube(p,(.13,.07,.12),white,bev=.015);label('123456789*0#'[r_*3+c_],p+V(0,-.05,0),.09,ink,font=mc)
cube(B_+V(-.18,2.22,1.62),(.17,.13,.8),taxi,bev=.03)
for z in (1.98,1.26):cube(B_+V(-.18,2.18,z),(.24,.18,.2),taxi,bev=.04)
for i in range(12):cube(B_+V(-.18+.09*math.sin(i*1.3),2.24,1.14-i*.06),(.06,.05,.06),silver)
for x,y,z,m_,tx in ((-.9,2.9,2.0,red,L(67.0,67.4,'TEKS-K')),(-.85,2.9,1.55,hay,L(67.4,68.3,'TEKS-L')),(.95,2.3,.95,hay,'通渠'),(-.9,2.9,1.15,cream,'補習')):
    cube(B_+V(x,y,z),(.62,.04,.34),m_);label(tx,B_+V(x,y-.04,z),.2,txw if m_==red else ink,w=.56,t0=17.6 if 'TEKS' in tx else None)
arm=empty(loc=B_+V(-1.5,-.6,.9));cube((0,0,0),(.24,1.7,.24),cloth,arm,bev=.02);cube((0,.98,0),(.23,.26,.23),hand,arm,bev=.02)
arm.rotation_euler=(.12,0,-.55);appear(arm,16.4,20)
light(B_+V(-8,-6,11),B_,(1,.93,.82),2600,5);light(B_+V(7,1,4),B_,(.6,.72,1),500,4)

# ===== D/E: kota + jalan + taksi, 20.6-29 =====
D_=V(600)
cube(D_+V(0,10,-.15),(60,44,.3),asphalt)
for y,wd_ in ((-3.8,2.8),(6.35,1.9)):
    cube(D_+V(0,y,.05),(60,wd_,.1),paving)
    cube(D_+V(0,-2.3 if y<0 else 5.3,.01),(60,.08,.02),hay)
for i in range(-20,21):
    for y in (0,3):cube(D_+V(i*1.5,y,.01),(.8,.09,.02),white)
for x in range(-16,17,3):
    if abs(x)>3:tower2(D_,x,random.uniform(8,10),.25,6,random.randint(11,20),random.choice([brick,cob,wood,wall]))
    cube(D_+V(x+1.2,7.4,1.0),(2.6,.2,.45),neon[x%5]);label(['茶餐廳','百貨公司','大酒樓','鐘錶行','麵家'][x%5],D_+V(x+1.2,7.27,1.0),.34,ink,w=2.3)
for x in range(-12,13,2):tower2(D_,x,random.uniform(-9,-7.5),0,3,random.randint(3,6),random.choice([brick,dwood,cob]))
for i in range(22):
    x=-15+i*1.4
    if abs(x)<4.5:continue
    signbox(D_+V(x,random.choice([6.3,7.0]),random.uniform(2.6,7)),random.choice([.55,1.7]),random.choice([.6,1.8]),i,['押','藥','酒家','大茶樓'][i%4])
duskc=[(1,.42,.14),(.95,.36,.2),(.62,.26,.3),(.3,.18,.34),(.13,.12,.3),(.06,.07,.22),(.03,.04,.15)]
sky(D_,32,duskc,z0=0,h=4)
# papan raksasa
for k,c in enumerate(duskc[:4]):cube(D_+V(0,7.9,3.0+k*.85),(6.4,.15,.86),E_('bb%d'%k,c,.3))
cube(D_+V(0,7.75,3.3),(6.4,.1,.9),E_('sil',(.035,.025,.05),.4))
for x,z,w,h in ((0,6.15,6.8,.25),(0,2.5,6.8,.25),(-3.3,4.3,.25,3.9),(3.3,4.3,.25,3.9)):cube(D_+V(x,7.6,z),(w,.3,h),dwood)
label(L(68.4,70.1,'TEKS-M TEKS-N').upper(),D_+V(0,7.6,4.2),1.3,txr,w=5.6,t0=20.0,t1=21.0)
label(L(70.1,73.3,'TEKS-O',sep=''),D_+V(0,7.6,4.2),1.5,txw,w=5.8,t0=21.0)
def rider(skin,x,y,parent):
    J=person(skin,(x,y,.125),math.pi/2,sc=.5,parent=parent)
    for n in 'RL':
        for q in [J['l'+n],*J['l'+n].children_recursive]:q.hide_render=True;q.hide_viewport=True
        J['a'+n].rotation_euler.x=-.5
    return J
def car(o,body,roofm,length=2.3,parent=None):
    r_=empty(parent,o)
    cube((0,0,.45),(length,1.15,.42),body,r_,bev=.08)
    for x in (-.62,.12,.72):
        for y in (-.53,.53):cube((x,y,.9),(.08,.07,.52),body,r_)
    cube((.05,0,1.2),(1.45,1.15,.12),roofm,r_,bev=.05)
    for y in (-.55,.55):cube((.05,y,.9),(1.34,.03,.5),glass,r_)
    for x in (-length*.32,length*.32):
        for y in (-.56,.56):cube((x,y,.25),(.46,.2,.46),tyre,r_,bev=.14);cube((x,y*1.22,.25),(.2,.03,.2),silver,r_,bev=.05)
    for y in (-.35,.35):cube((length/2,y,.48),(.05,.24,.14),E_('head',(1,.9,.7),4),r_);cube((-length/2,y,.48),(.05,.22,.14),E_('tail',(1,.04,.02),3),r_)
    return r_
def cab(o,parent=None):
    r_=car(o,taxi,silver,2.5,parent);cube((.05,0,1.34),(.5,.22,.16),cream,r_,bev=.03)
    for x in (-.28,.5):label('的士\nTAXI',(x,-.6,.48),.15,txw,parent=r_)
    return r_
taxiD=cab(D_+V(-9,0,0))
rider('cowo',.3,-.1,taxiD);rider('elaina',-.33,.1,taxiD)
label(L(73.3,74.1,'TEKS',sep=''),(-.2,-.64,1.0),.34,txw,parent=taxiD,font=mc,t0=26.0,t1=27.0)
label(L(73.3,75.9,'TEKS',sep=''),(-.2,-.64,.98),.28,txw,parent=taxiD,font=mc,t0=27.0,t1=29.0)
traffic=[]
for i,(x,y,m_) in enumerate(((-6,3,cream),(2,3,blue),(9,0,white),(-14,3,leafg),(14,0,cream))):
    c_=car(D_+V(x,y,0),m_,silver,3.4 if i%2==0 else 2.3)
    if i%2==0:
        cube((0,0,1.6),(3.0,1.12,.8),m_,c_,bev=.08)
        for k in range(6):cube((-1.25+k*.5,-.58,1.65),(.34,.03,.36),win,c_)
    traffic.append((c_,D_.x+x,-1.4 if y else 1.0))
light(D_+V(-8,-9,12),D_,(1,.6,.36),2600,6);light(D_+V(8,2,7),D_+V(0,3,0),(.55,.35,1),900,4);light(D_+V(0,4,6),D_+V(0,8,1),(1,.4,.5),500,5)

# ===== F: dalam taksi, 29-37 =====
F_=V(800)
cube(F_+V(0,0,.2),(5,4,.2),tyre);cube(F_+V(0,0,2.5),(5,4,.2),cream)
for x in (-2.2,-.1,2.2):cube(F_+V(x,1.55,1.25),(.3,.2,2.5),cream,bev=.04)
for x,w in ((-1.15,1.8),(1.05,2.0)):cube(F_+V(x,1.55,.35),(w,.16,.9),silver);cube(F_+V(x,1.55,2.3),(w,.16,.3),silver)
cube(F_+V(-1.15,1.6,1.45),(1.8,.02,1.4),glass)
cube(F_+V(1.05,.75,.6),(1.5,.45,1.2),silver,bev=.06);cube(F_+V(1.05,.6,1.55),(.95,.14,.62),tyre,bev=.03);cube(F_+V(1.05,.52,1.55),(.84,.03,.5),E_('scr',(.02,.07,.16),.8))
label(L(76.9,79.0,'TEKS-P',sep=''),F_+V(1.05,.49,1.55),.12,txw,w=.78,t0=28.9)
cube(F_+V(1.05,.5,.85),(.6,.03,.28),hay);label('請扣安全帶\nBUCKLE UP',F_+V(1.05,.47,.85),.09,ink)
leather=tex('leather',lambda x,y:(92,30,34) if x%8==0 else (128,42,46),6)
for x in (-1.1,-.12):
    cube(F_+V(x,.98,.46),(.94,.66,.32),leather,bev=.08);cube(F_+V(x,1.33,1.0),(.94,.18,.95),leather,bev=.08)
    cube(F_+V(x,.66,.5),(.9,.04,.05),silver,bev=.01)
for x,skin,face,k_ in ((-1.1,'cowo',.22,.9),(-.12,'elaina',-.22,.87)):
    J=person(skin,F_+V(x,.86,.05),face,sc=k_);sit(J)
    for n in 'RL':J['k'+n].rotation_euler.x=1.45
    J['torso'].rotation_euler.x=0;J['head'].rotation_euler=(.1,0,-face*1.2);IDLE.append(J)
crowd=empty(loc=F_)
for i in range(24):
    p=V(-12+i*1.1,4.8,1.2);cube(p,(1.05,.2,2.6),random.choice([brick,cob,dwood]),crowd);cube(p+V(0,-.14,.95),(.9,.1,.34),neon[i%5],crowd)
    cube(p+V(0,-.14,.2),(.7,.08,.8),win,crowd)
for i,(a,z,tx) in enumerate(((79.0,80.1,'TEKS-Q'),(80.1,81.1,'TEKS-R'),(81.1,83.5,'TEKS-S'))):
    label(L(a,z,tx,sep=''),F_+V(-1.15,1.45,1.55),.62,txw,w=1.6,t0=a-49.5,t1=z-49.5)
for k,ch in enumerate(L(83.8,85.5,'TEKS',sep='')[:5]):label(ch,F_+V(-.15,-.35,2.0-k*.25),.22,txw,t0=34.4+k*.15,t1=37)
light(F_+V(0,-1.6,2.2),F_+V(0,.5,1),(1,.68,.45),45,1);light(F_+V(-2,2.6,2.2),F_+V(0,0,1),(.4,.55,1),140,1.5)
light(F_+V(0,3,3.4),F_+V(0,4,0),(1,.55,.4),250,3)

# ===== G: terowongan, 37-43.3 =====
G_=V(1000);tun=[]
for i in range(-4,40):
    x=i*2
    for y,z,sy,sz,m_ in ((4,1.6,.3,3.2,wall),(-4,1.6,.3,3.2,wall),(3.83,.9,.05,.18,red),(-3.83,.9,.05,.18,red),(0,-.15,8,.3,asphalt),(0,4.4,5,.2,tyre),(3.2,3.75,1.9,.2,concrete),(-3.2,3.75,1.9,.2,concrete),(.09,.01,.08,.02,white),(-.09,.01,.08,.02,white)):
        tun.append(cube(G_+V(x,y,z),(1.98,sy,sz),m_))
    if i%3==0:
        for y in (-2.4,2.4):tun.append(cube(G_+V(x,y,3.9),(.9,.25,.08),E_('tl',(1,.85,.6),5)))
        light(G_+V(x,0,3.7),G_+V(x,0,0),(1,.82,.62),55,1.2)
taxiG=cab(G_+V(0,-1.3,0))
rider('cowo',.3,-.1,taxiG);rider('elaina',-.33,.1,taxiG)
for a,z,tx,t0,t1 in ((87.4,88.5,'TEKS-T',38,39),(88.5,89.1,'TEKS-U',39,40),(89.1,90.6,'TEKS-V',40,41)):
    label(L(a,z,tx,sep=''),(-.5,0,1.75),.48,txw,w=2.2,parent=taxiG,rot=(math.pi/2,0,-math.pi/2),t0=t0,t1=t1)
green=mat('road_sign',(.01,.22,.08),emit=.8);signs=[]
for k,(a,z,x,y) in enumerate(((90.9,91.1,9,.0),(91.1,91.25,11,1.3),(91.25,91.45,15,-1.6),(91.45,91.7,19,-.2),(91.7,92.5,23,.4))):
    g_=empty(loc=G_+V(x,y,2.9));cube((0,0,0),(.12,1.05,.95),green,g_,bev=.02);cube((0,0,.75),(.05,.05,.6),steel,g_)
    label(L(a,z,'字%d'%(k+1),sep=''),(-.08,0,0),.65,txw,parent=g_,rot=(math.pi/2,0,-math.pi/2));signs.append(g_)

# ===== H: ruang putih + ending, 43.3-49.2 =====
H_=V(1200);debris=[]
for i in range(130):
    ang=random.random()*6.283;rad=random.uniform(2.2,6);m_=random.choice([concrete,asphalt,wall,tyre,silver])
    o=cube(H_+V(random.uniform(0,14),math.cos(ang)*rad,1.8+math.sin(ang)*rad),(random.uniform(.2,.9),random.uniform(.2,.9),random.uniform(.08,.3)),m_)
    o.rotation_euler=(random.random()*3,random.random()*3,random.random()*3);debris.append((o,o.location.copy()))
for i in range(-3,9):cube(H_+V(i*1.3,0,-.15),(1.2,3,.3),asphalt)
cab(H_+V(2,0,0))
floor=mat('wfloor',(.72,.7,.68),emit=.18)
I_=V(1400);cube(I_+V(0,0,-.2),(60,60,.2),floor)
sit(person('cowo',I_+V(0,0,-.68),.45,sc=1.15))
for k,ch in enumerate(L(93.2,94.4,'TEKS',sep='')[:4]):
    label(ch,I_+V(1.05+k*.34,-.2+k*.1,.32),.52,txr,rot=(math.pi/2,0,.25),t0=43.8+k*.2)
J_=V(1600);cube(J_+V(0,0,-.95),(60,60,.2),floor)
cube(J_+V(0,0,1.0),(1.0,.5,3.0),hand,bev=.04);cube(J_+V(0,0,2.85),(1.06,.56,.7),cloth,bev=.04)
for x,y in ((.75,.35),(1.3,.55)):
    cube(J_+V(x,y,-.55),(.46,1.3,.46),cloth,bev=.04);cube(J_+V(x,y-.7,-.55),(.5,.22,.5),tyre,bev=.04)
for k,ch in enumerate(L(94.4,98,'TEKST',sep='')[:5]):label(ch,J_+V(0,-.29,1.95-k*.44),.36,txr,w=.7,t0=45.2+k*.35)
for o_,e_ in ((H_,500),(I_,220),(J_,90)):
    light(o_+V(-4,-6,8),o_,(1,.95,.9),e_,5);light(o_+V(5,-2,4),o_,(.85,.88,1),e_*.35,4)

def anim(t,f):
    moving=[(taxiD,'location'),(taxiG,'location'),(crowd,'location'),(arm,'location')]
    taxiD.location.x=D_.x-9+9*E(min(1,max(0,(t-24.5)/2)))+1.4*max(0,t-27)
    for c_,x0,v in traffic:c_.location.x=x0+v*(t-21)*1.2;moving.append((c_,'location'))
    taxiG.location=G_+V((t-37)*3.2,-1.3+1.3*E(min(1,max(0,(t-38)/2.5))),0)
    crowd.location.x=F_.x-((t-29)*1.7)%5.5
    arm.location=(B_+V(-1.5,-.6,.9)).lerp(B_+V(-.72,1.45,1.5),E(min(1,max(0,(t-16.6)/.8))))
    if 43.0<t<45:
        k=E(min(1,(t-43.0)/1.6))
        for o,p in debris:
            c_=o.location=H_+(p-H_)*(1+k*.9)
            if f is not None:o.keyframe_insert('location',frame=f)
    if f is not None:
        for d,path in moving:d.keyframe_insert(path,frame=f)
def K(o,*rows):return [(t,tuple(o+Vector(p)),tuple(o+Vector(q)),l,fs) for t,p,q,l,fs in rows]
def follow(t0,rows):return K(G_+V((t0-37)*3.2),*rows)
SHOTS2=[
 (8.0,K(A_,(8.0,(0,-3.6,1.6),(0,1,1.3),32,3),(9.4,(0,-6,2),(0,0,1.8),32,3),(10.6,(.3,-10,3.6),(0,0,3.6),35,4),(12.6,(0,-14,6),(0,0,5.6),38,5))),
 (12.6,K(B_,(12.6,(-1.5,-9,3.2),(0,5,2.2),30,5),(14.4,(.5,-7.5,3.0),(0,5,2.1),32,5),(16.0,(.1,-3.8,2.4),(0,2.5,2.3),38,3))),
 (16.0,K(B_,(16.0,(-.25,-.5,2.05),(.15,2.4,1.9),40,1.8),(18.4,(.3,-.9,1.95),(-.1,2.5,1.75),38,1.8),(19.6,(.2,-1.6,2.1),(-1.0,3,1.9),36,1.4),(20.0,(-.9,.6,2.3),(-3,8,2.2),34,1.4))),
 (20.0,K(D_,(20.0,(0,-.5,4.2),(0,8,4.2),38,3),(22.4,(0,-4,4.6),(0,8,3.8),32,4),(24.2,(-9,-6,8),(1,5,2),28,5),(25.6,(-7,-5,7),(-3,1,0),34,4))),
 (25.6,K(D_,(25.6,(-3.4,-4.6,1.3),(-3.4,0,.8),48,2),(27.0,(-1.6,-3.6,1.5),(-1.2,0,.85),48,2),(27.9,(.9,-1.8,1.6),(2.6,.2,1),32,2),(29.0,(2.6,-1.3,1.7),(4.8,.2,1),28,2))),
 (29.0,K(F_,(29.0,(.6,-2.1,1.55),(.75,1,1.3),30,2.5),(30.0,(.2,-2.0,1.6),(-.2,1.4,1.4),28,2.5),(33.4,(-.2,-1.7,1.55),(-1.0,1.6,1.4),30,2),(34.6,(.55,-1.75,1.75),(-.6,0,1.45),34,2),(36.0,(.3,-1.55,1.7),(-.65,0,1.5),38,1.6),(37.0,(-.6,-.9,1.65),(-.9,.3,1.55),45,1.2))),
 (37.0,follow(37,[(37.0,(.3,-3.9,1.4),(.2,-1.3,1),40,2.5)])+K(G_,(39.0,(3.6,-3.2,2.1),(6.6,-.8,1),34,3),(40.5,(5.4,0,2.3),(14,0,1.5),32,4),(42.2,(10,0,2.4),(18,0,1.8),30,4),(43.3,(14,0,2.6),(24,0,2),28,4))),
 (43.3,K(H_,(43.3,(-4.5,0,3.0),(3,0,1.2),28,4),(44.0,(-6,0,3.6),(3,0,1.2),28,4))),
 (44.0,K(I_,(44.0,(.9,-7.5,1.7),(.6,0,.45),55,2),(45.2,(-.4,-6.2,1.4),(.4,0,.5),55,2))),
 (45.2,K(J_,(45.2,(.5,-8,1.6),(.2,0,1.0),60,2),(46.4,(0,-5.4,1.2),(0,0,1.15),60,2),(49.23,(0,-4.9,1.15),(0,0,1.15),60,2)))]
def world(t):
    c=(0,0,0)
    if 43.0<=t:c=(.72,.7,.68)
    elif 8<=t<20:c=(.12,.14,.22)
    elif 20<=t<29:c=(.05,.035,.08)
    k=1-E(min(1,max(0,(t-48)/1.0)))
    bg.inputs[0].default_value=(*[v*k for v in c],1);S.view_settings.exposure=-8*(1-k)
