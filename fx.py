# 10 efek + animasi karakter (dipanggil full.py)
# -- 1,3,5: noise prosedural, bump, variasi roughness di semua material bertekstur
def surface(m):
    N=m.node_tree.nodes;Lk=m.node_tree.links;bs=N.get('Principled BSDF')
    if not bs or bs.inputs['Alpha'].default_value<1:return
    tx=next((n for n in N if n.type=='TEX_IMAGE'),None)
    if not tx or m.name.startswith(('cowo','cewe','npc','elaina')):
        if tx: bs.inputs['Roughness'].default_value=.62
        return
    geo=N.new('ShaderNodeNewGeometry')
    def noise(sc):
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=3;Lk.new(geo.outputs['Position'],n.inputs['Vector']);return n.outputs['Fac']
    def rng_(src,a,z,lo=.3,hi=.7):
        r_=N.new('ShaderNodeMapRange')
        for k,v in (('From Min',lo),('From Max',hi),('To Min',a),('To Max',z)):r_.inputs[k].default_value=v
        Lk.new(src,r_.inputs['Value']);return r_.outputs[0]
    col=bs.inputs['Base Color'].links[0].from_socket
    hs=N.new('ShaderNodeHueSaturation');Lk.new(col,hs.inputs['Color']);Lk.new(rng_(noise(.9),.72,1.22),hs.inputs['Value']);Lk.new(hs.outputs[0],bs.inputs['Base Color'])
    Lk.new(rng_(noise(2.3),.28,.92),bs.inputs['Roughness'])
    bw=N.new('ShaderNodeRGBToBW');Lk.new(tx.outputs[0],bw.inputs[0])
    bp=N.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.035;bp.inputs['Strength'].default_value=.8;Lk.new(bw.outputs[0],bp.inputs['Height']);Lk.new(bp.outputs[0],bs.inputs['Normal'])

# -- 6: air dengan riak + pantulan
for n_ in ('sea','sea2'):
    m=bpy.data.materials.get(n_)
    if m:
        N=m.node_tree.nodes;Lk=m.node_tree.links;bs=N['Principled BSDF']
        bs.inputs['Transmission Weight'].default_value=.6;bs.inputs['IOR'].default_value=1.33;bs.inputs['Roughness'].default_value=.04
        g_=N.new('ShaderNodeNewGeometry');nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=1.4;Lk.new(g_.outputs['Position'],nz.inputs['Vector'])
        bp=N.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.4;Lk.new(nz.outputs['Fac'],bp.inputs['Height']);Lk.new(bp.outputs[0],bs.inputs['Normal'])

# -- terowongan bertekstur
ktile=tex('ktile',lambda x,y:(70,66,60) if x%8==0 or y%8==0 else ((214,200,170) if (x//8+y//8)%5 else (184,172,148)),8)
road=tex('road',lambda x,y:(34,34,40) if (x*7+y*13)%23 else (78,76,78),10)
metal=tex('metal',lambda x,y:(120,126,132) if y%6 else (60,62,70),9)
for o in tun:
    nm=o.data.materials[0].name
    new={'wall':ktile,'asphalt':road,'concrete':ktile}.get(nm)
    if new:o.data=o.data.copy();o.data.materials[0]=new
for i in range(-4,40):
    x=i*2
    for y in (-3.78,3.78):
        for z,h in ((2.55,.09),(2.75,.05),(3.05,.14)):cube(G_+V(x,y,z),(2.0,.12,h),metal if z!=2.75 else tyre)
        cube(G_+V(x,y,.1),(2.0,.45,.2),concrete,bev=.03)
        cube(G_+V(x+.5,y*.88,.04),(.16,.08,.05),E_('cat',(1,.55,.1),3))
        cube(G_+V(x,y*.93,3.45),(.34,.7,.5),ktile,bev=.05)
    if i%3==0:
        for y in (-3.9,3.9):cube(G_+V(x,y,1.9),(.3,.25,3.8),concrete,bev=.05)
        cube(G_+V(x,0,4.22),(.3,7.8,.22),metal,bev=.04)
        for k in range(5):cube(G_+V(x,-1.6+k*.8,4.05),(.1,.1,.2),tyre)
    if i%7==2:
        cube(G_+V(x,3.72,1.1),(.55,.14,.75),taxi,bev=.04);cube(G_+V(x,3.63,1.62),(.45,.03,.22),E_('sos',(.1,1,.45),2.5));label('SOS',G_+V(x,3.6,1.62),.16,ink)

# -- 4: sebaran instance (kerikil, sampah daun)
def scatter(o,xr,yr,z,n,mats,sz):
    for i in range(n):
        s_=random.uniform(*sz)
        c_=cube(o+V(random.uniform(*xr),random.uniform(*yr),z+s_*.15),(sz[1],sz[1],sz[1]*.45),random.choice(mats),bev=0)
        c_.scale=(s_/sz[1],)*3;c_.rotation_euler.z=random.random()*3
scatter(B_,(-8,8),(-4,6),0,420,[concrete,brick,steel,leafg],(.03,.1))
scatter(D_,(-18,18),(-3.8,-2.6),.1,260,[concrete,leafg,hay,steel],(.025,.08))
scatter(D_,(-18,18),(5.6,6.8),.1,260,[concrete,leafg,red,steel],(.025,.08))
scatter(G_+V(30,0,0),(-36,44),(2.6,3.5),0,500,[concrete,steel,tyre],(.02,.07))

# -- 2,7: softbox + lampu praktikal
def point(p,col,e,rad=.15):
    l=bpy.data.lights.new('p','POINT');l.color=col;l.energy=e;l.shadow_soft_size=rad;o=obj('p',l);o.location=p
for o_,e_,c_ in ((A_,260,(1,.72,.45)),(B_,500,(1,.8,.55)),(D_,420,(1,.6,.35)),(F_,45,(1,.7,.45))):lamp(o_+V(-4,-4,3.5),c_,e_,3.5,o_+V(0,0,1))
for x in (-2.1,2.1):point(V(60+x,2.35,2.6),(1,.25,.08),25)
for x,y,z,c_ in ((-3,-1.5,1.2,(1,.1,.4)),(3,-1.6,1,(.1,.8,1)),(-3.9,-1.1,5,(1,.5,.05)),(3.8,-1.2,5.2,(.3,1,.4))):point(A_+V(x,y,z),c_,45,.4)
for i in range(-14,15,4):
    cube(D_+V(i,-2.7,1.6),(.09,.09,3.2),steel);cube(D_+V(i,-2.45,3.2),(.1,.55,.08),steel);cube(D_+V(i,-2.2,3.12),(.24,.24,.14),E_('bulb',(1,.62,.25),6),bev=.04)
    point(D_+V(i,-2.2,2.95),(1,.6,.28),55)
    point(D_+V(i+2,5.7,1.4),random.choice([(1,.1,.4),(.1,.8,1),(1,.55,.1)]),45,.4)
point(B_+V(.35,2.0,2.0),(.45,1,.25),8)
for i in range(0,30,3):point(G_+V(i*2,0,2.0),(1,.7,.4),18,.6)

# -- 8: uap volumetrik
def steam_mat():
    m=bpy.data.materials.new('steam');m.use_nodes=True;N=m.node_tree.nodes;Lk=m.node_tree.links;N.remove(N['Principled BSDF'])
    out=N['Material Output'];vo=N.new('ShaderNodeVolumePrincipled');vo.inputs['Color'].default_value=(.9,.88,.86,1)
    tc=N.new('ShaderNodeTexCoord');ln=N.new('ShaderNodeVectorMath');ln.operation='LENGTH';Lk.new(tc.outputs['Object'],ln.inputs[0])
    fall=N.new('ShaderNodeMapRange');fall.inputs['From Min'].default_value=1;fall.inputs['From Max'].default_value=.25;Lk.new(ln.outputs['Value'],fall.inputs['Value'])
    nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.6;Lk.new(tc.outputs['Object'],nz.inputs['Vector'])
    mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';Lk.new(fall.outputs[0],mu.inputs[0]);Lk.new(nz.outputs['Fac'],mu.inputs[1])
    mu2=N.new('ShaderNodeMath');mu2.operation='MULTIPLY';mu2.inputs[1].default_value=3.2;Lk.new(mu.outputs[0],mu2.inputs[0]);Lk.new(mu2.outputs[0],vo.inputs['Density']);Lk.new(vo.outputs[0],out.inputs['Volume']);return m
stm=steam_mat();PUFF=[]
for bx,by in ((-4.5,-4.5),(2.6,7.0),(7.5,-4.5)):
    base_=D_+V(bx,by,0)
    cube(base_+V(0,0,.45),(1.1,.6,.7),metal,bev=.05);cube(base_+V(-.25,0,.95),(.42,.42,.32),silver,bev=.1);cube(base_+V(.28,0,.9),(.32,.32,.22),dwood,bev=.05)
    for x in (-.55,.55):cube(base_+V(x,0,1.4),(.06,.06,1.3),dwood)
    for k in range(6):cube(base_+V(-.55+k*.22,0,2.1),(.22,.85,.08),red if k%2 else white)
    point(base_+V(0,-.2,1.8),(1,.6,.25),30)
    for k in range(5):
        o=cube((0,0,-99),(2,2,2),stm);PUFF.append((o,base_+V(-.25,0,1.15),k/5))

# -- karakter: pejalan kaki (skin assets), gerak halus
ACT=[]
def walker(i,p,speed,span,y_sway=0,parent=None,sc=None):
    J=person('npc%d'%(1+i%6),p,math.pi/2 if speed>0 else -math.pi/2,sc=sc or random.uniform(.82,.96),parent=parent)
    ACT.append(('walk',J,Vector(p),speed,span,random.random()*6.28))
# satu jalur = satu arah & satu kecepatan, jadi ga saling tembus
for i in range(22):
    lane=i%2;walker(i,D_+V(-14+(i//2)*(30/11)+lane*1.1,(-3.35,5.95)[lane],.1),(.85,-.75)[lane],30,sc=.9)
for i in range(16):
    lane=i%2;walker(i,V(-12+(i//2)*3.25+lane*1.5,(2.65,3.85)[lane],-.05),(.7,-.6)[lane],26,parent=crowd,sc=.9)
for i in range(5):walker(i,B_+V(-6+i*3,5.2,0),.5,15,sc=.9)
# cowo nelpon: berdiri di bilik, tangan megang gagang
for o in [arm,*arm.children_recursive]:
    SHOW[:]=[s_ for s_ in SHOW if s_[0]!=o];bpy.data.objects.remove(o)
arm=empty(loc=B_)
caller=person('cowo',B_+V(-.95,1.15,-.05),math.radians(125),sc=1.0);ACT.append(('call',caller))
for n_ in ('cowo','elaina'):pass
for J in IDLE:ACT.append(('idle',J,J['head'].rotation_euler.copy(),J['aR'].rotation_euler.copy(),J['aL'].rotation_euler.copy(),random.random()*6))

def ss(u):u=min(1,max(0,u));return u*u*u*(u*(u*6-15)+10)
def acts(t,f):
    keys=[]
    def rot(o,x=0,y=0,z=0):o.rotation_euler=(x,y,z);keys.append((o,'rotation_euler'))
    for a in ACT:
        J=a[1]
        if a[0]=='walk':
            _,J,p0,v,span,ph=a;r_=J['root']
            x0=p0.x-(crowd.location.x*0 if r_.parent else 0)
            centre=D_.x if abs(p0.x-D_.x)<40 else (B_.x if abs(p0.x-B_.x)<40 else 0)
            x=centre+((p0.x-centre+v*t+span/2)%span)-span/2
            w=t*abs(v)*5.2+ph;s_=math.sin(w)
            r_.location=(x,p0.y,p0.z+abs(math.cos(w))*.035);keys.append((r_,'location'))
            for n_,k in (('R',1),('L',-1)):
                rot(J['l'+n_],.62*s_*k);rot(J['k'+n_],.75*max(0,math.sin(w-k*math.pi/2))if True else 0)
                rot(J['a'+n_],-.48*math.sin(w-.25)*k,-.05*k);rot(J['e'+n_],-.28-.2*max(0,-math.sin(w-.4)*k))
            rot(J['torso'],.06,0,.07*math.sin(w-.3));rot(J['head'],-.04+.03*math.sin(2*w-.6),0,.18*math.sin(t*.9+ph))
        elif a[0]=='idle':
            _,J,h0,r0,l0,ph=a;br=math.sin(t*1.8+ph)
            rot(J['torso'],.022*br,0,.025*math.sin(t*.7+ph))
            rot(J['head'],h0.x+.05*math.sin(t*1.1+ph),h0.y+.03*math.sin(t*.8),h0.z+.09*math.sin(t*.63+ph))
            rot(J['aR'],r0.x+.03*br,r0.y,r0.z);rot(J['aL'],l0.x+.03*math.sin(t*1.8+ph-.5),l0.y,l0.z)
        else:
            k=ss((t-16.5)/1.0);br=math.sin(t*1.8)
            rot(J['aR'],-1.25*k+.05*br,0,.12*k);rot(J['eR'],-.35-1.25*ss((t-17.3)/.9))
            rot(J['aL'],.05*br,-.07);rot(J['eL'],-.2)
            rot(J['head'],.08-.1*ss((t-17.6)/.8)+.02*br,.14*ss((t-17.8)/.9),-.25*k);rot(J['torso'],.03*br,0,-.1*k)
    for o,base_,ph in PUFF:
        u=(t*.45+ph)%1;s_=(.18+.55*u)*min(1,u*6)*min(1,(1-u)*4)
        o.location=base_+Vector((.45*u*u+.08*math.sin(t*2+ph*9),.1*math.sin(u*5),.1+1.9*u));o.scale=(s_+1e-3,)*3;o.rotation_euler.z=u*2
        keys+=[(o,'location'),(o,'scale'),(o,'rotation_euler')]
    if f is not None:
        for o,p in keys:o.keyframe_insert(p,frame=f)

for m in list(bpy.data.materials):
    if m.use_nodes and m.name!='steam' and not m.name.startswith('sea'):surface(m)
