def chars(sl):
    s=''; ts=[]
    for t,w in sl:
        for ch in w: s+=ch; ts.append(t)
    return s,ts
def vox(c,s,color,h,emit=1.3,**kw): return Vox(c,s,color,h,emit,**kw) if s else None
def lamp_night(): return dict(sky=[(.09,.035,.14),(.06,.035,.13),(.02,.02,.09),(.006,.008,.03)])
BLACK=[(.002,.002,.004)]*4
SIT=dict(lR=(-1.52,.05,0),lL=(-1.52,-.05,0),kR=(1.5,0,0),kL=(1.5,0,0))
def sit(pos,rz,**kw):
    def f(t):
        d=dict(SIT); d.update(aR=(-.5,.1,0),aL=(-.5,-.1,0),eR=(-.6,0,0),eL=(-.6,0,0),torso=(-.07,0,0)); d.update(kw)
        p=posed(t,pos,rz,**d); p['bob']=math.sin(t*2.3)*.006; return p
    return f
def body_points(c,J,n,seed=5):
    bpy.context.view_layer.update()
    pts=np.array([o.matrix_world@v.co for o in meshes_of(c,J) for v in o.data.vertices])
    r=np.random.default_rng(seed); return pts[r.integers(0,len(pts),n)]+r.normal(0,.03,(n,3))
def skin_mats(path=None):
    a=np.array(Image.open(path or MY_SKIN).convert('RGBA')).reshape(-1,4); a=a[a[:,3]>200][:,:3]//32
    u,n=np.unique(a,axis=0,return_counts=True); top=u[np.argsort(-n)[:4]]*32+16
    return [C_(tuple(int(v) for v in k),.45) for k in top]

# ============ lantai kotak + judul merah ============
def b_floor(st,c):
    b=Builder(c); wt=M_('ftw',noise((226,226,230),4),0,False,.14,.6); bk=M_('ftb',noise((15,13,18),3),0,False,.12,.6); s=1.7
    for i in range(-7,8):
        for j in range(-7,8): floor(b,wt if (i+j)%2==0 else bk,i*s,(i+1)*s,j*s,(j+1)*s,0)
    b.done()
    scatter(c,'pebble',(170,30,34),140,-7,7,-6,6,0,41); scatter(c,'pebble',(228,228,232),140,-7,7,-6,6,0,42)
    area(c,(1,.96,.92),520,3,(-3,-2,7),(0,0,0)); area(c,(1,.4,.35),80,1,(3,-3,2),(0,0,1)); point(c,(1,.04,.02),90,(0,-1.2,.8))
    sl=slot(0,1.7); objs=[word(c,w.upper(),(.62,.003,.006),2.5,'anton.ttf',1.25) for _,w in sl]; xs,_=line_x(objs,.55)
    st['cam']=campath([(0,(-4.8,-3.2,4.6),(-2.8,0,.9),32,-.14),(.8,(-3.2,-5.4,4.2),(-1.5,0,.9),32,-.06),(1.4,(-.3,-10.4,4.4),(0,0,1.1),32,0),
                       (1.64,(.4,-9.8,4.0),(.4,0,1.1),32,.02),(1.82,(4.2,-4,1.5),(5.6,.8,1.6),32,.3)])
    def upd(st,t):
        for (tw,_),o,x in zip(sl,objs,xs): o.show(t,tw-.14,2.2,(x,0,.08),anim='drop')
        return dict(sky=BLACK)
    st['update']=upd

# ============ ruang hampa: lengan bertulisan, pelukan, kata melayang ============
def b_void(st,c):
    b=Builder(c); floor(b,M_('vfl',np.zeros((8,8,3))+arr((7,6,12)),0,False,.05,.5),-30,30,-15,30,0); b.done()
    M=character(c,MY_SKIN,(-.45,0,0),1.02); aw=AW; G=character(c,GIRL_SKIN,(.62,.34,0),-1.15)
    pose(M,EMB_M(2.4)); bpy.context.view_layer.update()
    eR=M['eR']; mw=eR.matrix_world.copy(); hw=aw/2*PX
    ctr=mw@Vector((-hw-.014,0,-3*PX)); nrm=(mw.to_3x3()@Vector((-1,0,0))).normalized()
    quads=[]; sl=slot(1.7,3.4)[:6]; rows=max(1,(len(sl)+1)//2)
    for i,(tw,w) in enumerate(sl):
        alone=(i==len(sl)-1 and len(sl)%2==1)
        tex=pixtex(w,(190,16,22),96,64,(48 if alone else 25+46*(i%2),int(64*(i//2+.5)/rows)),25)
        x=-hw-.012-i*.0004
        quads.append((tw,quad_on(c,eR,[(x,2*PX,0),(x,2*PX,-6*PX),(x,-2*PX,-6*PX),(x,-2*PX,0)],texmat('arm',tex,.9,False))))
    xp=-hw-.009; quad_on(c,eR,[(xp,2*PX,0),(xp,2*PX,-6*PX),(xp,-2*PX,-6*PX),(xp,-2*PX,0)],C_((238,214,190),.06))
    head=' '.join(w.upper() for _,w in slot(0,1.7))
    if head:
        y=-2*PX-.013; tex=pixtex(head,(230,36,40),96,64,(48,32),19)
        quad_on(c,eR,[(-hw,y,0),(-hw,y,-6*PX),(hw,y,-6*PX),(hw,y,0)],texmat('armtop',tex,2.2,False))
    LAY=[((1.8,-.5,3.0),.62,'flip'),((-.1,.7,4.05),1.05,'drop'),((1.35,-.9,.5),.85,'rise'),((-.15,-1.25,1.05),1.15,'pop'),((-1.85,-.6,2.25),.7,'pop')]
    floating=[]
    for i,(tw,w) in enumerate(slot(3.4,5.9)):
        pos,size,an=LAY[i%5]; o=word(c,w,(.8,.8,.88),size); m=word(c,w,(.22,.22,.3),size) if i%5==1 else None
        floating.append((tw,o,m,pos,size,an))
    big=[(tw,word(c,w,(.72,.003,.008),2.5,'serif_bi.ttf',1.25)) for tw,w in slot(5.9,8.0)]
    r=np.random.default_rng(8); dust=r.uniform((-9,-4,0),(9,13,8),(800,3)); burst=r.normal(0,1,(1100,3))
    th=np.linspace(0,12*math.pi,650); rad=np.exp(np.cos(th))-2*np.cos(4*th)+np.sin(th/12)**5; bx_,by_=rad*np.sin(th),rad*np.cos(th)
    area(c,(1,.86,.76),190,2,(-2.6,-3.4,4.6),(0,0,1.8)); area(c,(.3,.5,1),200,1.5,(2.8,2.6,3.6),(0,0,2)); area(c,(1,.12,.18),70,1,(0,2.8,1),(0,0,1.5))
    scatter(c,'petal',(190,40,70),220,-6,6,-3,7,.02,43); scatter(c,'petal',(200,200,220),160,-7,7,-2,9,.02,44)
    st['fstop']=.6
    st['cam']=campath([(1.78,ctr+nrm*2.7+Vector((-1.5,0,1.1)),ctr+Vector((-.6,0,.3)),50,.35),(2.08,ctr+nrm*2.05+Vector((0,0,.16)),ctr,52,.02),
        (3.0,ctr+nrm*2.3+Vector((.1,0,.2)),ctr+Vector((-.05,0,.02)),50,-.03),(3.65,(.2,-7.4,2.6),(.1,0,2.15),40,0),(5.0,(-1.3,-7.0,2.5),(0,0,2.15),40,-.035),
        (6.1,(-.2,-7.6,2.3),(0,0,2.1),37,.02),(7.3,(1.1,-6.4,2.2),(0,0,2.0),40,.035),(7.66,(.35,-2.6,2.25),(0,.4,2.15),48,0)])
    def upd(st,t):
        animate(M,EMB_M,t); animate(G,EMB_G,t)
        for tw,q in quads: q.hide_render=t<tw-.05
        for tw,o,m,pos,size,an in floating:
            drift=(0,0,.07*math.sin(t*2+pos[0]))
            o.show(t,tw-.08,6.15,Vector(pos)+Vector(drift),anim=an,fade=.3)
            if m: m.show(t,tw,6.15,(pos[0],pos[1],pos[2]-.16),rot=(-math.pi/2,0,0),anim='pop',alpha=.5,fade=.3)
        for tw,o in big: o.show(t,tw-.1,7.9,(.2,1.9,.7),anim='pop',stag=.09)
        bill(dust+np.array((0,0,1))*((t*.25)%1),.011,E['white'])
        u=t-(big[0][0] if big else 6.05)
        if 0<=u<1.3:
            P=np.array((.1,-.1,2.2))+burst*(.25+2.6*(1-math.exp(-2.2*u))); keep=int(1100*max(0,1-u/1.3))
            bill(P[:keep],.02,E['white'])
        if t>5.9:
            fl=abs(math.cos(t*9)); a=min(1,(t-5.9)*2); base=np.array((2.3,1.2,3.5+(t-5.9)*.35))
            P=base+np.c_[bx_*fl*.28,np.abs(bx_)*(1-fl)*.2,by_*.28]
            bill(P[:int(len(P)*a)],.017,E['white'])
        return dict(sky=[(.003,.003,.01),(.002,.003,.012),(.001,.002,.008),(0,0,.003)])
    st['update']=upd

# ============ kamar ============
def b_room(st,c):
    b=Builder(c); room_geo(c,b)
    b2=Builder(c); wl=M_('front',plaster((112,104,98)),0,False); fr=M_('frm',planks((122,82,50)),0,False,.5); Y=-4.2
    for x0,x1,z0,z1 in ((-5.4,-2.2,0,5.4),(2.2,5.4,0,5.4),(-2.2,2.2,0,1.0),(-2.2,2.2,4.6,5.4)): b2.box(wl,(x0,Y-.3,z0),(x1,Y,z1))
    for x in (-2.2,2.2): bx(b2,fr,x,Y-.12,1.0,.22,.5,3.6)
    for z in (1.0,4.45): bx(b2,fr,0,Y-.12,z,4.6,.5,.16)
    b2.done()
    steam(c,(-3.25,7.9,1.55),1.1,2.2,3.0); scatter(c,'litter',(236,226,200),14,-4.5,4.5,-1,8,.02,45)
    area(c,(.88,.95,1),150,2.4,(0,4.8,4.9),(0,4.8,0)); area(c,(1,.72,.45),110,1.6,(-3.4,-1,3.8),(-.5,3.2,1.8)); area(c,(1,.18,.55),150,1.4,(-1.6,10,3.4),(-.8,3,2))
    area(c,(.15,.7,1),90,1.2,(1.4,10,2.6),(1.2,4,1.5)); point(c,(.4,.65,1),45,(-3.8,7.4,1.8)); area(c,(1,.86,.7),40,1.2,(2.8,.4,3),(-.8,3.1,2.4))
    M=character(c,MY_SKIN,(-.45,3.2,0),1.02); G=character(c,GIRL_SKIN,(.62,3.54,0),-1.15)
    pink=[(tw,word(c,w,(1,.1,.4),.62,'kalam.ttf',1.6)) for tw,w in slot(8.5,9.4)]; xs,_=line_x([o for _,o in pink],.2)
    morn=[(tw,word(c,w,(1,.62,.2),1.0,'kalam.ttf',1.5)) for tw,w in slot(9.4,10.0)]; ms,_=line_x([o for _,o in morn],.3)
    st['cam']=campath([(7.62,(.4,-1.0,2.9),(0,4,2.2),30,.02),(8.4,(.3,-2.9,3.1),(-.1,4,2.4),30,0),(9.2,(.1,-3.5,3.0),(0,4,2.6),29,0),(9.62,(0,-6.2,3.0),(0,4,2.6),30,0),(9.93,(0,-11,3.2),(0,4,2.7),30,0)])
    fm=shifted(EMB_M,(0,3.2,0)); fg=shifted(EMB_G,(0,3.2,0))
    def upd(st,t):
        animate(M,fm,t); animate(G,fg,t)
        for (tw,o),x in zip(pink,xs): o.show(t,tw-.06,10.2,(x,8.5,4.6),anim='rise')
        for (tw,o),x in zip(morn,ms): o.show(t,tw-.12,10.2,(x,-3.95,3.75),anim='drop',stag=.05,fade=0)
        return dict(sky=[(.012,.014,.04)]*2+[(.006,.008,.03)]*2)
    st['update']=upd

# ============ gedung - atap - telepon - pelabuhan senja ============
def b_tower(st,c):
    b=Builder(c); H=11.4
    wall=M_('fac',plaster((148,140,126)),0,True); band=M_('band',concrete((122,118,112)),0,True); trim=C_((72,66,62))
    for x0,x1,z0,z1 in ((-7,-2.2,0,H),(2.2,7,0,H),(-2.2,2.2,0,1.2),(-2.2,2.2,3.4,5.2),(-2.2,2.2,8.4,H),(-2.2,-1.5,1.2,3.4),(1.5,2.2,1.2,3.4)): wall_y(b,wall,0,x0,x1,z0,z1)
    wall_x(b,wall,-7,0,14,0,H,-1); wall_x(b,wall,7,0,14,0,H,1)
    for x0,x1,z0,z1 in ((-2.2,2.2,5.2,8.4),(-1.5,1.5,1.2,3.4)):
        for x in (x0,x1): b.box(trim,(x-.1,-.2,z0),(x+.1,.02,z1))
        for z in (z0,z1): b.box(trim,(x0-.2,-.28,z-.1),(x1+.2,.02,z+.08))
    wall_y(b,M_('low',window('warm'),1.1,False),.06,-1.5,1.5,1.2,3.4,False)
    iw=M_('inw',plaster((205,180,140)),.05,False); fl=M_('inf',planks((142,94,56)),0,False)
    floor(b,fl,-2.6,2.6,.05,3.6,5.2); wall_y(b,iw,3.6,-2.6,2.6,5.2,8.4); wall_x(b,iw,-2.6,.02,3.6,5.2,8.4,1); wall_x(b,iw,2.6,.02,3.6,5.2,8.4,-1); floor(b,iw,-2.6,2.6,.02,3.6,8.4)
    bx(b,emis((1,.9,.7),4),0,1.8,8.22,1.5,.22,.1); bx(b,C_((170,60,50)),-1.9,3.0,5.2,1.1,.9,.6); bx(b,C_((70,110,130)),1.9,3.2,5.2,.8,.7,1.5)
    ac=M_('tac',stripes((178,182,188),(122,126,134)),0,True,.5); pipe=C_((76,78,86))
    for x in (-5.5,-3.9,3.9,5.5):
        for i,z in enumerate((1.3,4.0,6.5,9.0)):
            wm=M_('fw',window(['warm','cool','dark','dark','curtain'][rng.integers(5)]),.7,True)
            wall_y(b,wm,-.04,x-.6,x+.6,z,z+1.4,False); bx(b,trim,x,-.1,z-.12,1.4,.2,.12)
            if (i+int(abs(x)))%2: bx(b,ac,x+.2,-.34,z-.62,.75,.6,.45)
    for x in (-6.7,6.7,-2.9): bx(b,pipe,x,-.14,0,.18,.18,H)
    roof=M_('rf',concrete((160,152,144)),0,True,.6); floor(b,roof,-9,9,.0,14,H)
    b.box(band,(-7.25,-.3,H-.18),(7.25,.05,H+.06))
    for x0,x1 in ((-9,-8.7),(8.7,9)): b.box(band,(x0,0,H-.01),(x1,14,H+.4))
    b.box(band,(-9,13.7,H-.01),(9,14,H+.14))
    b.box(C_((84,80,78)),(-3.9,-.12,9.35),(3.9,-.02,10.85))
    wac=M_('wac',stripes((204,208,212),(150,154,162)),0,True,.4); tank=M_('tank',plaster((120,142,156)),0,True,.4)
    for x,y in ((-6,8),(-5,3),(6.3,6)):
        bx(b,wac,x,y,H+.15,1.4,.9,.95); bx(b,trim,x,y,H,1.5,1,.15)
    for x,y in ((7,10),(-7.5,11.5)):
        for k in range(6): bx(b,tank,x,y,H+.9+k*.4,2,1.4,.38); bx(b,tank,x,y,H+.9+k*.4,1.4,2,.375)
        bx(b,trim,x,y,H,1.2,1.2,.9)
    # boks telepon
    x0=.8; frame=C_((216,222,230),0,.3,.6); blue=C_((34,68,150),0,.35)
    for x in (-.55,2.15):
        for y in (10.05,12.15): bx(b,frame,x,y,H,.12,.12,4.2)
    bx(b,frame,x0,11.1,H+4.2,2.95,2.35,.2); bx(b,blue,x0,10.02,H+4.4,2.95,.14,.46)
    sg,Wp,Hp=sign_mat('電話 TELEPHONE',(20,40,110),False,1.0,(232,236,242),(232,236,242))
    wall_y(b,sg,9.94,x0-1.3,x0+1.3,H+4.42,H+4.84,False)
    glass=emat('glass',(.55,.7,.85),.6,.07)
    wall_y(b,glass,12.14,-.5,2.1,H+.6,H+4.2,False); wall_x(b,glass,-.55,10.1,12.1,H+.6,H+4.2,1,False); wall_x(b,glass,2.15,10.1,12.1,H+.6,H+4.2,-1,False)
    bx(b,blue,x0,12.15,H,2.7,.1,.6)
    for z in (H+.6,H+2.3): bx(b,frame,x0,12.17,z,2.7,.06,.07)
    silver=M_('phs',solid((186,190,198),3),.04,True,.3,.6,.6); dk=C_((30,30,36))
    bx(b,silver,.85,12.0,H+1.15,1.24,.16,2.4); bx(b,emis((.22,.42,.12),1.0),.85,11.91,14.33,.84,.03,.44)
    for i in range(4):
        for j in range(3):
            bx(b,C_((228,230,234),.1),.62+j*.22,11.9,13.72-i*.22,.16,.05,.15)
            nm,Wp,Hp=sign_mat('123456789*0#'[i*3+j],(25,25,35),False,.35,(228,230,234),(228,230,234))
            wall_y(b,nm,11.872,.62+j*.22-.055,.62+j*.22+.055,13.72-i*.22-.055,13.72-i*.22+.055,False)
    bx(b,dk,1.3,11.9,13.9,.14,.05,.34); bx(b,C_((40,90,190),.15),1.3,11.9,13.45,.18,.05,.14); bx(b,dk,.85,11.9,12.72,.4,.05,.2)
    bx(b,C_((242,190,40),.1),1.22,11.9,12.65,.36,.04,.28)
    bx(b,C_((238,236,228),.28),.85,11.95,14.9,1.36,.06,.6)
    for z in (13.0,13.25,13.5): bx(b,dk,.36,11.93,z-.5,.05,.05,.2)
    # pelabuhan
    wins={k:M_('rw_'+k,window(k),e) for k,e in (('warm',.5),('cool',.35),('dark',.03))}
    walls=[M_(f'rw{i}',plaster(col),0,True) for i,col in enumerate([(182,194,212),(150,168,196),(206,202,204),(122,148,184),(214,194,182)])]
    def tower(x,y,w,d,z0,h,m,lit,step=2.4):
        b.box(m,(x-w/2,y-d/2,z0),(x+w/2,y+d/2,z0+h))
        if lit:
            for f in range(int(h/step)):
                for k in range(int(w/1.3)):
                    u=x-w/2+.25+k*1.3; kd=['dark','cool','warm','dark','dark'][rng.integers(5)]
                    wall_y(b,wins[kd],y-d/2-.03,u,u+.85,z0+.4+f*step,z0+1.45+f*step,False)
        bx(b,m,x,y,z0+h,w*.5,d*.5,float(rng.uniform(.4,2)))
    for row,(y0,hmin,hmax,step) in enumerate(((96,8,22,2.4),(112,12,34,3.0))):
        x=-95.0
        while x<85:
            w=float(rng.uniform(3,6)); h=float(rng.uniform(hmin,hmax))
            if row==1 and abs(x-22)<4: h=52
            tower(x+w/2,y0+float(rng.uniform(-3,3)),w-.3,4,0,h,walls[rng.integers(5)],row==0,step); x+=w
    for i in range(12):
        x=-40+i*6.6+float(rng.uniform(-1,1)); tower(x,float(rng.uniform(16,22)),3.6,3,0,float(rng.uniform(3,8)),walls[i%5],True,1.7)
    hill=[M_(f'hill{i}',grime(noise(col,9)),0,True) for i,col in enumerate([(70,116,92),(84,132,100),(62,100,88)])]
    for x in range(-160,161,5):
        h=int(16+8*math.sin(x*.045)+5*math.sin(x*.12+2)+rng.random()*3)
        for k in range(2): bx(b,hill[(x//5+k)%3],x,140+k*8,0,5.1,8,max(4,h+k*5))
    wood=M_('wood',planks((126,82,48)),0,True,.6); sail=M_('sail',stripes((206,50,40),(182,40,34)),.12,True,.7); mast=C_((64,42,30)); white=C_((236,238,244),.05,.4)
    def junk(x,y,s):
        for k,(w,d,h) in enumerate(((5.2,2,.5),(6.4,2.4,.55),(7,2.6,.3))): bx(b,wood,x,y,k*.5*s,w*s,d*s,h*s)
        for mx_,hh,ww in ((-1.6,5.6,2.6),(.7,7.4,3.2),(2.6,4.4,1.8)):
            bx(b,mast,x+mx_*s,y,1.2*s,.14*s,.14*s,(hh+.6)*s)
            for k in range(int(hh/.55)):
                wdt=ww*(1-.45*(k*.55/hh)**2)*s; zz=2*s+k*.55*s
                qd(b,sail,[(x+mx_*s-wdt*.35,y-.1,zz),(x+mx_*s+wdt*.65,y-.1,zz+.12*s),(x+mx_*s+wdt*.65,y-.1,zz+.62*s),(x+mx_*s-wdt*.35,y-.1,zz+.5*s)])
    junk(10,50,1.2); junk(-24,66,1.4); junk(30,74,1.0)
    for x,y,l in ((-9,40,7),(-2,62,5),(18,56,4),(-40,80,8)):
        bx(b,white,x,y,0,l,2,1); bx(b,white,x-.6,y,1,l*.45,1.5,.8)
    b.done()
    mt,N,L=newmat('water'); bs=N.new('ShaderNodeBsdfPrincipled'); bs.inputs['Base Color'].default_value=(.4,.68,.76,1); bs.inputs['Roughness'].default_value=.04; bs.inputs['Transmission Weight'].default_value=1.0; bs.inputs['IOR'].default_value=1.333
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.55,1.4,1); L.new(tc.outputs['Object'],mp.inputs[0])
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.55; L.new(mp.outputs[0],nz.inputs['Vector'])
    bm=N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=.55; bm.inputs['Distance'].default_value=.6; L.new(nz.outputs['Fac'],bm.inputs['Height']); L.new(bm.outputs[0],bs.inputs['Normal'])
    L.new(bs.outputs[0],N.new('ShaderNodeOutputMaterial').inputs[0])
    mesh('sea',[(-500,14.5,0),(500,14.5,0),(500,500,0),(-500,500,0)],None,mt,c)
    bed=Builder(c); floor(bed,M_('seabed',grime(noise((24,66,70),18),.5),0,False,.9),-200,200,14.5,300,-2.6,.15); bed.done()
    scatter(c,'pebble',(70,110,100),260,-30,30,15,60,-2.55,50,lo=5,hi=14)
    cl=emis((.93,.95,1),.92,.96); cl2=emis((.74,.8,.95),.9,.9); cb=Builder(c)
    for cx,cz,n in ((-130,70,20),(0,86,24),(110,60,18),(-50,44,9),(60,40,9),(-180,36,12),(160,90,14),(-20,30,6),(30,58,8)):
        for k in range(n):
            x=cx+float(rng.normal(0,13)); z=cz+float(rng.normal(0,2.6))
            bx(cb,cl if z>cz-1 else cl2,x,300+float(rng.uniform(-6,6)),z,float(rng.integers(3,8))*2,4,float(rng.integers(1,3))*1.6)
    cb.done()
    # papan neon di depan gedung
    for i,(txt,col,x,y,z) in enumerate([('茶餐廳',(80,240,255),-5.4,-2.5,5.6),('麵家',(255,190,60),5.1,-3.6,3.6),('大押',(255,70,120),-4.6,-6,2.4),('酒樓',(255,90,60),5.7,-1.6,7.4),('藥房',(120,255,140),-6.2,-4,8.2),('冰室',(190,120,255),4.4,-8,6.2)]):
        g=Builder(c); m,Wp,Hp=sign_mat(txt,col,True,2.2); w=1.35; h=w*Hp/Wp
        wall_y(g,m,y,x-w/2,x+w/2,z,z+h,False); bx(g,dk,x,y+.15,z,w+.1,.2,h+.05); bx(g,pipe,(x+math.copysign(7,x))/2,y+.15,z+h-.2,7-abs(x),.08,.08); g.done()
        if i<4: point(c,tuple(v/255 for v in col),70,(x,y-.6,z+h/2),.4)
    for x,y in ((-8.2,2.5),(8.2,9),(-8.2,12.8)): practical(c,x,y,H,(1,.62,.25),70)
    steam(c,(-4.4,6.5,H),1.8,3.6,2.4); bx_g=Builder(c); bx(bx_g,C_((90,92,98),0,.35,.7),-4.4,6.5,H,.8,.8,.55); bx_g.done()
    scatter(c,'tuft',(84,128,62),150,-8.6,-6.2,.2,13.6,H,46); scatter(c,'tuft',(96,140,66),110,3.4,8.6,.3,13.6,H,47); scatter(c,'pebble',(130,122,112),260,-8.5,8.5,.2,13.6,H,48)
    scatter(c,'litter',(210,204,190),18,-6,6,2,13,H+.004,49)
    # pencahayaan
    sunl=sun(c,(1,.83,.62),3.4,(52,0,-48)); fill=sun(c,(.55,.66,1),.8,(62,0,120))
    point(c,(1,.8,.55),110,(0,1.2,7.8),.4); area(c,(1,.96,.9),25,1,(.8,10.5,15.4),(.8,12,14)); area(c,(1,.8,.6),90,1.5,(-2,-5,9),(0,0,6))
    # tokoh
    Ms=character(c,MY_SKIN,(-.7,.75,5.2),.35); Gs=character(c,GIRL_SKIN,(1.1,2.1,5.2),math.pi-.5)
    Mp=character(c,MY_SKIN,(-.2,11.0,H),math.pi); aw=AW; mp_mesh=meshes_of(c,Mp)
    hs=Builder(c); red=C_((196,24,28),.06,.3)
    bx(hs,red,.33,11.84,13.3,.2,.16,1.1); bx(hs,red,.33,11.78,13.25,.3,.24,.3); bx(hs,red,.33,11.78,14.22,.3,.24,.3)
    handset=bpy.data.objects.new('hs',None); c.objects.link(handset)
    for o in hs.done(): o.parent=handset
    # teks lirik
    E_=[(tw,vox(c,w.upper(),(.75,.75,.8),.82,1.1)) for tw,w in slot(10.0,11.1)]; ex,_=line_x([o for _,o in E_],.3)
    s2,t2=chars(slot(11.1,12.5)); strg=vox(c,s2.upper(),(.9,.9,.86),1.35,1.25)
    mlow=[(tw,word(c,w,(1,.5,.12),.85,'kalam.ttf',1.4)) for tw,w in slot(9.4,10.0)]
    handle=vox(c,'@ymzzzoff',(.86,.84,.8),1.35,1.1)
    F_=slot(14.4,15.3); morph=vox(c,F_[0][1],(.015,.09,.75),1.7,1.6) if F_ else None
    reds=[(tw,word(c,w,(.75,.008,.012),.92,'serif_bi.ttf',1.3)) for tw,w in F_[1:]]; rx,_=line_x([o for _,o in reds],.25,.8)
    poster=[(tw,word(c,w,(.42,.0,.008),.42,'kalam.ttf',1.0)) for tw,w in slot(15.3,16.4)]
    lcd=[(tw,vox(c,w,(.003,.016,.002),.19,1.0)) for tw,w in slot(16.4,17.6)]
    cards=[]
    for i,(tw,w) in enumerate(slot(17.8,19.1)[:4]):
        z=14.45-i*.55; col=[(196,36,40),(238,192,36),(226,124,36),(60,130,90)][i]; g=Builder(c); bx(g,C_(col,.25),-.17,11.97,z,.62,.03,.46); ob=g.done()
        cards.append((tw,ob,word(c,w,(.9,.9,.85) if i!=1 else (.02,.01,0),.22,'dejavu_b.ttf',1.0),z))
    hk=[(tw,vox(c,w.upper(),(.9,.004,.004),2.3,1.7)) for tw,w in slot(19.1,20.6)]; hx,_=line_x([o for _,o in hk],.9,-3.9)
    s5,t5=chars(slot(20.6,23.4)); monsoon=vox(c,s5,(.93,.9,.84),2.7,1.5)
    st['focus']=lambda t: (0,.6,6.4) if t<11.0 else (0,0,9.6) if t<12.6 else (.2,4.6,12.3) if t<14.9 else (.85,11.9,14.1) if t<19.4 else (-3.9,27.4,13) if t<20.7 else (-3.7,37,12.4)
    st['fstop']=.8
    st['cam']=campath([(9.9,(0,-6.4,6.4),(0,1,6.5),30,0),(10.35,(0,-10.6,6.0),(0,0,6.1),30,0),(11.0,(.25,-13.6,6.6),(0,0,6.6),30,.012),(11.6,(0,-15,8.6),(0,0,8.8),30,0),
        (12.4,(0,-15.6,11.2),(0,0,10.6),30,0),(13.15,(0,-11,16.6),(0,4,12),30,0),(14.2,(-.3,-5.8,16.2),(.3,7,12.4),30,0),(15.1,(.6,1.4,15.6),(.8,11,14.0),30,0),
        (15.75,(0,7.0,14.9),(.8,11.9,14.0),36,0),(16.4,(-.35,9.7,14.72),(.75,11.95,13.85),38,0),(17.6,(-.33,9.82,14.68),(.72,11.95,13.85),38,-.01),(18.65,(-.3,9.9,14.66),(.68,11.95,13.88),38,0),
        (19.15,(-1.5,9.0,15.2),(-3.5,20,13.2),32,0),(19.75,(-2.9,11.8,15.4),(-7,60,9),28,0),(20.8,(-3.4,17,15.2),(-4.5,80,8),28,0),(22.4,(-3,23,16),(-3,90,8),28,0),(23.05,(-2.5,28,13.5),(-2,48,-10),28,.06)])
    hook=Vector((.33,11.86,13.9)); ear=Vector((-.85,10.45,14.05))
    mp_arm=[o for o in mp_mesh if o.parent in (Mp['aR'],Mp['eR'])]
    def reach(t):
        p=idle(t,(-.2,11.0,H),math.pi); k=ease(t,17.25,17.65)
        tgt=hook.lerp(ear,ease(t,17.72,18.15))
        sh=Vector((-.2+(4+aw/2)*PX,11.0,H+22*PX)); d=Matrix.Rotation(-math.pi,3,'Z')@(tgt-sh)
        e=Vector((0,0,-1)).rotation_difference(d.normalized()).to_euler()
        p['aR']=tuple(a+(b_-a)*k for a,b_ in zip(p['aR'],(e.x,e.y,e.z))); p['eR']=tuple(v*(1-k) for v in p['eR'])
        p['head']=(.05,0,.25*ease(t,17.8,18.3)); return p
    d1=lambda t: posed(t,(-.7,.75,5.2),.35,head=(.16,0,.3*math.sin(t*.9))); d2=lambda t: posed(t+2,(1.1,2.1,5.2),math.pi-.5,head=(.2,.1,0))
    def upd(st,t):
        k=ease(t,19.4,20.7)
        animate(Ms,d1,t); animate(Gs,d2,t); animate(Mp,reach,t)
        for o in mp_mesh: o.hide_render=o not in mp_arm or not 17.2<t<18.7
        for o in handset.children: o.hide_render=t>=18.7
        pk=ease(t,17.72,18.15); keyloc(handset,lambda q:(ear-hook)*ease(q,17.72,18.15),t)
        sunl.data.color=mix3((1,.83,.62),(1,.38,.12),k); sunl.data.energy=3.4-1.2*k
        for m in wins.values():
            p_=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
            p_.default_value=(.5 if 'warm' in m.name else .35 if 'cool' in m.name else .03)*(1+4*k)
        cl.node_tree.nodes['Emission'].inputs[0].default_value=(*mix3((.93,.95,1),(.09,.035,.04),k),1)
        cl2.node_tree.nodes['Emission'].inputs[0].default_value=(*mix3((.74,.8,.95),(.5,.13,.05),k),1)
        for (tw,o),x in zip(E_,ex): o.show(t,tw-.1,13.5,(x,-.1,4.3),anim='pop')
        if strg: strg.show(t,[v-.05 for v in t2],13.6,(0,-.22,10.1),anim='drop')
        for tw,o in mlow: o.show(t,9.9,11.9,(0,-.08,2.0),fade=.4)
        F0t=F_[0][0] if F_ else 14.6
        handle.show(t,12.2,F0t+.12,(.2,4.6,H+.85),anim='pop',out='burst',odur=.5,stag=.02)
        if morph: morph.show(t,F0t+.05,15.5,(.2,4.6,H+1.0),anim='assemble',out='burst',odur=.35,stag=0)
        for (tw,o),x in zip(reds,rx): o.show(t,tw-.06,16.0,(x,9.8,16.02),scale=.8,anim="drop")
        for tw,o in poster: o.show(t,tw-.05,19.5,(.85,11.9,15.06),anim='pop',fade=0)
        for i,(tw,o) in enumerate(lcd):
            if o: o.show(t,tw-.03,19.5,(.85,11.87,14.65-i*.2),anim='type',fade=0)
        for tw,obs,o,z in cards:
            for q in obs: q.hide_render=t<tw-.04
            o.show(t,tw,19.6,(-.17,11.94,z+.14),anim='pop',fade=0)
        for (tw,o),x in zip(hk,hx): o.show(t,tw-.08,21.0,(x,27.4,13.0),anim='assemble',fade=.35)
        if monsoon: monsoon.show(t,[v-.06 for v in t5],23.6,(-3.7,37,12.3+.15*math.sin(t*1.6)),anim='flip')
        day=[(.72,.8,.94),(.52,.68,.94),(.18,.38,.8),(.05,.15,.55)]; eve=[(1.0,.33,.06),(.8,.2,.08),(.2,.075,.11),(.03,.022,.07)]
        return dict(sky=[mix3(a,b_,k) for a,b_ in zip(day,eve)],haze=(mix3((.46,.6,.86),(.45,.14,.07),k),70,330,.55))
    st['update']=upd

# ============ taksi utama (bisa dilihat dalamnya) ============
def hero_taxi(b,c):
    red=M_('htred',solid((206,30,34),4),.035,True,.2,.6); silver=M_('htsil',solid((196,200,208),4),.02,True,.2,.6,.75)
    black=C_((18,18,22),0,.6); hub=C_((168,170,180),0,.3,.8)
    bx(b,red,0,0,.45,2.8,5.6,1.0)
    qd(b,red,[(-1.4,-2.8,1.45),(1.4,-2.8,1.45),(1.4,-1.78,1.95),(-1.4,-1.78,1.95)])   # kap mesin miring
    qd(b,red,[(-1.4,2.8,1.45),(1.4,2.8,1.45),(1.4,1.66,1.95),(-1.4,1.66,1.95)])       # bagasi miring
    for x in (-1.42,1.42):
        bx(b,black,x,0,1.42,.06,3.5,.12)                                              # garis pintu
        for y in (-.15,1.6): bx(b,black,x,y,1.18,.06,.5,.07)                          # gagang pintu
        for y in (-1.85,1.85): bx(b,black,x,y,.92,.08,1.25,.28)                       # lengkung roda
    for x in (-1.35,1.35):
        for y in (-1.75,-.15,1.6): bx(b,red,x,y,1.45,.14,.24,1.9)
    bx(b,silver,0,-.07,3.35,2.86,3.6,.18)
    gl=emat('htg',(.16,.26,.4),.35,.5)
    for x in (-1.39,1.39): wall_x(b,gl,x,-1.72,1.57,1.45,3.35,1,False)
    qd(b,gl,[(-1.3,-1.52,3.35),(1.3,-1.52,3.35),(1.3,-1.95,1.95),(-1.3,-1.95,1.95)])   # kaca depan miring
    qd(b,gl,[(1.3,1.48,3.35),(-1.3,1.48,3.35),(-1.3,1.88,1.95),(1.3,1.88,1.95)])       # kaca belakang miring
    for x in (-1.42,1.42):
        bx(b,red,x,-.07,3.26,.1,3.62,.24)                                              # rel atap
        bx(b,black,x,-.15,1.45,.07,.2,1.9)                                             # pilar B
        qd(b,red,[(x,-1.52,3.35),(x,-1.95,1.95),(x,-1.68,1.95),(x,-1.3,3.35)])         # pilar A miring
        qd(b,red,[(x,1.88,1.95),(x,1.48,3.35),(x,1.28,3.35),(x,1.62,1.95)])           # pilar C miring
    # interior sama persis detailnya dengan adegan dalam (b_cab): jok abu, dashboard, meter, setir
    seat=M_('htseat',noise((118,116,122),6),0,False,.8); trim=M_('httrim',noise((60,57,62),4),0,False,.55)
    bx(b,trim,0,0,1.02,2.62,3.3,.16)                                    # lantai kabin
    bx(b,seat,0,1.45,1.18,2.5,.18,1.0); bx(b,seat,0,1.02,1.01,2.5,.68,.19)   # bangku belakang
    for x in (-.66,.66): bx(b,seat,x,1.45,2.23,.62,.16,.34)             # headrest belakang
    for x in (-.66,.66):                                                # kursi depan sopir + sebelahnya
        bx(b,seat,x,-.55,1.01,1.05,.68,.19); bx(b,seat,x,-.14,1.15,1.05,.18,1.05); bx(b,seat,x,-.14,2.25,.6,.16,.34)
    bx(b,trim,0,-.55,1.18,.34,1.15,.3)                                  # konsol tengah
    bx(b,trim,0,-1.62,1.45,2.62,.42,.62); bx(b,trim,0,-1.62,2.07,2.62,.5,.1)  # dashboard
    bx(b,black,.66,-1.38,1.78,.78,.1,.52); wall_y(b,emis((.012,.03,.085),1),-1.32,.32,1.0,1.85,2.25,False)  # meter/screen sisi sopir kanan, kayak dalam
    bx(b,emis((.05,.45,1),2.5),.5,-1.3,1.93,.4,.02,.035)
    stk,Wp,Hp=sign_mat('請扣安全帶',(40,30,0),False,.5,(236,176,30),(236,176,30)); wall_y(b,stk,-1.31,.98,.34,1.45,1.45+Hp/Wp,False)
    for s_ in (-1,1): bx(b,trim,s_*1.3,0,1.45,.08,3.3,.5)               # panel pintu dalam
    bx(b,black,0,-1.72,3.02,.72,.08,.3)                                 # spion tengah
    bx(b,emis((1,.85,.6),3),0,.1,3.3,.5,.5,.05)                        # lampu kabin
    for x in (-1.20,1.20):
        for y in (-1.85,1.85): bx(b,black,x,y,.1,.36,1.1,.9); bx(b,black,x,y,.0,.36,.75,1.08); bx(b,hub,x*1.15,y,.36,.06,.4,.36)
    for y,m in ((-2.86,'f'),(2.86,'r')):
        bx(b,black,0,y,.42,2.9,.16,.3); bx(b,silver,0,y,.78,1.0,.06,.36)
        for x in (-1.0,1.0): bx(b,emis((1,.9,.66),8) if m=='f' else emis((1,.03,.02),5),x,y,.86,.55,.07,.25)
    side,Wp,Hp=sign_mat('的士TAXI',(255,255,255),False,.6,(196,28,32),(196,28,32))
    for s_ in (-1,1):
        for y0 in (-1.35,.35): wall_x(b,side,s_*1.408,y0,y0+1.2,.7,.7+1.2*Hp/Wp,s_,False)
    top,Wp,Hp=sign_mat('的士',(255,252,240),False,2.2,(150,20,30),(255,240,220))
    bx(b,C_((230,230,230),.3),0,-.4,3.52,1.0,.5,.38); wall_y(b,top,-.66,.44,-.44,3.54,3.88,False)
    point(c,(1,.82,.6),30,(0,.1,3.15))

def steering(c,tx,x):
    def mk(b,c):
        dk=C_((24,24,28),0,.5)
        bx(b,dk,x,-1.22,2.22,.86,.07,.09); bx(b,dk,x,-1.22,1.62,.86,.07,.09)
        for s_ in (-1,1): bx(b,dk,x+s_*.4,-1.22,1.66,.09,.07,.6)
        bx(b,dk,x,-1.22,1.92,.86,.07,.09); bx(b,dk,x,-1.38,1.86,.14,.34,.14)
    g=group(c,mk); g.parent=tx; return g
def driver(c,tx,x):
    D=character(c,NPC_SKINS[4%len(NPC_SKINS)],(x,-.55,1.20-LEG),0); D['root'].parent=tx; steering(c,tx,x)
    return sit((x,-.55,1.20-LEG),0,head=(.05,0,0),aR=(-1.42,.16,0),aL=(-1.42,-.16,0),eR=(-.18,0,0),eL=(-.18,0,0)),D

# ============ jalan malam: dari udara lalu ke jendela taksi ============
def b_street(st,c):
    b=Builder(c); street_geo(c,b); b.done()
    sun(c,(.45,.52,1),.6,(38,0,25))
    for y,col in ((2,(1,.8,.65)),(9,(1,.35,.6)),(20,(.2,.8,1)),(34,(1,.6,.25)),(52,(.7,.35,1))): area(c,col,600,5,(0,y,9.5),(0,y,0))
    area(c,(.1,.75,1),110,1.4,(-8.6,11,3.6),(-3.7,9,2)); area(c,(1,.2,.55),90,1.4,(-8.4,6,2.6),(-3.7,9,2))
    for y in (4,15,27,40): practical(c,-7.35,y,.28,(1,.72,.38),150); practical(c,7.35,y+5,.28,(.6,.85,1),150)
    cart=Builder(c); bx(cart,C_((170,40,36),0,.3),-7.9,12.4,.6,1.3,1.0,.9); bx(cart,C_((190,192,198),0,.25,.8),-7.9,12.4,1.5,.8,.8,.45)
    for dy in (-.4,.4): bx(cart,C_((20,20,24)),-7.9,12.4+dy,.28,1.0,.18,.36)
    cart.done(); steam(c,(-7.9,12.4,1.95),1.8,3.4,3.2); point(c,(1,.6,.3),60,(-7.4,12.0,2.4))
    scatter(c,'litter',(206,196,170),70,-10.8,-7.2,-4,45,.29,51); scatter(c,'litter',(180,70,60),40,7.2,10.8,-4,45,.29,52); scatter(c,'pebble',(96,92,100),220,-10.8,-7.2,-4,45,.28,53)
    tx=group(c,hero_taxi)
    M=character(c,MY_SKIN,(-.66,1.16,1.20-LEG),0); M['root'].parent=tx; G=character(c,GIRL_SKIN,(.66,1.16,1.20-LEG),0); G['root'].parent=tx; fd,D=driver(c,tx,.66)
    b1=group(c,lambda b,c: bus(b,c,0,0,-1)); b2=group(c,lambda b,c: bus(b,c,0,0,1,(176,40,44)))
    peds=[]
    for i in range(12):
        side=-1 if i%2 else 1; x=side*float(rng.uniform(7.8,10.6)); y=float(rng.uniform(2,40)); sp=(1 if i%3 else -1)*float(rng.uniform(.9,1.5))
        peds.append((character(c,NPC_SKINS[i%len(NPC_SKINS)],(x,y,.28),0,'walk',i),x,y,sp,i))
    s5,t5=chars(slot(23.5,26.0)); board=vox(c,s5,(1,.2,.42),1.7,1.8)
    if board:
        g=Builder(c); bx(g,C_((26,12,30)),0,24.25,8.1,10.4,.2,2.4); wall_y(g,emis((.8,.32,.13),.55),24.13,-5.0,5.0,8.3,10.3,False); wall_y(g,emis((.95,.55,.2),.5),24.12,-5.0,5.0,8.3,9.1,False);
        for i in range(10): bx(g,C_((24,16,34)),-4.5+i,24.08,8.3,.92,.05,.55+((i*37)%10)/7)   # siluet skyline di billboard senja bx(g,emis((.1,.7,1),3),0,24.1,8.02,10.6,.06,.08); bx(g,emis((.1,.7,1),3),0,24.1,10.52,10.6,.06,.08); bx(g,C_((70,74,82)),0,24.3,9.2,24,.1,.1); g.done()
    oh=vox(c,'Oh',(.92,.92,.9),.62,1.5); yeah=vox(c,'yeah',(.92,.92,.9),.62,1.5); m1=vox(c,'Oh',(.3,.06,.06),.5,1); m2=vox(c,'yeah',(.3,.06,.06),.5,1)
    _tyk=[(23,46),(23.8,31),(24.6,18),(25.2,11.5),(25.6,9.6),(25.9,9.05),(26.2,9.0)]
    def ty(t):
        if t<=_tyk[0][0]: return _tyk[0][1]+(_tyk[1][1]-_tyk[0][1])/(_tyk[1][0]-_tyk[0][0])*(t-_tyk[0][0])
        for (a,ya),(b,yb) in zip(_tyk,_tyk[1:]):
            if t<=b:
                u=(t-a)/(b-a); return ya+(yb-ya)*(u*u*(3-2*u))
        return _tyk[-1][1]
    st['cam']=campath([(23.0,(-2.2,-4.5,15.5),(-.5,24,1),28,.04),(23.9,(-3.2,-2.5,12),(-1,22,1),28,0),(25.0,(-5.0,.2,7.5),(-3,14,1.8),30,-.03),(25.75,(-7.8,5.8,4.2),(-3.7,9.6,1.9),34,0),
        (26.15,(-9.2,8.4,3.1),(-3.7,9.1,2.05),37,0),(27.2,(-8.3,9.25,2.7),(-3.7,9.2,2.15),37,.03),(27.9,(-7.4,9.2,3.0),(-4.4,9.9,2.3),34,0),(28.45,(-6.9,9.15,3.05),(-4.4,9.9,2.32),31,0),(28.65,(-6.7,9.1,3.05),(-4.4,9.9,2.32),30,0)])
    rm=emis((.62,.74,1),.85,.42); R0=np.random.default_rng(3).uniform((-11,-8,0),(11,40,18),(1100,3))
    seat=sit((-.66,1.16,1.20-LEG),0,head=(.02,0,-.55),aR=(-.22,.04,0),aL=(-.22,-.04,0),eR=(-1.15,0,0),eL=(-1.15,0,0))
    seatg=sit((.66,1.16,1.20-LEG),0,head=(.02,0,.55),aR=(-.22,.04,0),aL=(-.22,-.04,0),eR=(-1.15,0,0),eL=(-1.15,0,0))
    st['focus']=lambda t: (-2.5,14,2) if t<25.4 else (-4.9,ty(t),2.3); st['fstop']=.7
    def upd(st,t):
        keyloc(tx,lambda q: Vector((-3.7,ty(q),0)),t); animate(M,seat,t); animate(G,seatg,t); animate(D,fd,t)
        keyloc(b1,lambda q: Vector((2.4,62-(q-23)*9,0)),t); keyloc(b2,lambda q: Vector((5.3,4+(q-23)*7,0)),t)
        for J,x,y,sp,i in peds:
            p=idle(t+i,(x,-6+((y+6+sp*(t-23))%52),.28),0 if sp<0 else math.pi); walk(p,(t-23)*abs(sp)*3.4+i*1.7,.8); pose(J,p)
        v=[]
        for x,y,z in R0:
            z=(z-t*19)%18; v+=[(x,y,z),(x+.007,y,z),(x+.07,y,z+.48),(x+.063,y,z+.48)]
        mesh('rain',v,None,rm,CF)
        if board: board.show(t,[a-.08 for a in t5],27.0,(0,24.05,9.25),anim='flip')
        y=ty(t); rot=(math.pi/2,0,-math.pi/2); mr=(-math.pi/2,0,-math.pi/2)
        oh.show(t,25.95,28.7,(-5.17,y-.9,2.82),rot=rot,anim='type',fade=0); yeah.show(t,26.75,28.7,(-5.17,y-.9,2.12),rot=rot,anim='type',fade=0)
        m1.show(t,25.95,28.7,(-5.18,y-.9,.95),rot=mr,anim='type',alpha=.5,fade=0); m2.show(t,26.75,28.7,(-5.18,y-.9,1.38),rot=mr,anim='type',alpha=.25,fade=0)
        high=ease(t,23,25.4)
        return dict(haze=((.13,.06,.24),34-20*high,180-75*high,.72),**lamp_night())
    st['update']=upd

# ============ dalam taksi ============
def b_cab(st,c):
    b=Builder(c)
    trim=M_('ctrim',noise((60,57,62),4),0,False,.55); flm=M_('cfl',noise((38,36,40),5),0,False,.5); headl=M_('chead',noise((150,140,122),4),0,False,.8)
    seat=M_('cseat',noise((118,116,122),6),0,False,.8); red=M_('cred',solid((190,30,30),3),0,False,.3,.5); dk=C_((24,24,28))
    floor(b,flm,-2.3,2.3,-2.8,3.4,.2); floor(b,headl,-2.3,2.3,-2.8,3.4,3.18)
    wall_x(b,trim,2.3,-2.8,3.4,.2,3.18,-1); wall_y(b,trim,-2.8,-2.3,2.3,.2,3.18)
    for y0,y1,z0,z1 in ((-2.8,-1.7,.2,3.18),(2.0,3.4,.2,3.18),(-1.7,2.0,.2,1.5),(-1.7,2.0,3.15,3.18)): b.box(trim,(-2.46,y0,z0),(-2.3,y1,z1))
    b.box(red,(-2.31,-1.7,1.28),(-2.27,2.0,1.46)); b.box(dk,(-2.32,.35,1.5),(-2.26,.47,3.15))
    for y in (-2.0,-.6,.8,2.2): bx(b,trim,0,y,3.08,4.6,.1,.1)
    bx(b,emis((1,.85,.6),3),0,-.2,3.1,.55,.55,.06)   # lampu kabin kayak eksterior
    bx(b,emis((.08,.16,.32),.8),2.28,.1,1.65,.05,2.9,1.35)   # jendela kanan gelap
    for yy in (-1.35,.1,1.55): bx(b,dk,2.26,yy,1.6,.06,.12,1.45)
    bx(b,dk,2.26,.1,2.28,.06,3.0,.1); bx(b,trim,-2.24,.1,1.5,.12,1.7,.14)   # armrest pintu kiri
    bx(b,seat,-.6,-1.34,.2,3.1,.68,.57); bx(b,seat,-.6,-1.85,.2,3.1,.35,1.75)
    for hx in (-1.32,.35): bx(b,seat,hx,-1.85,1.98,.62,.3,.34)   # headrest bangku belakang
    bx(b,trim,.9,2.3,.2,1.9,.24,1.75); bx(b,seat,-.9,1.28,.2,1.35,.68,.57); bx(b,seat,-.9,.78,.2,1.35,.32,1.5); bx(b,seat,-.9,.78,1.78,.7,.28,.42)
    bx(b,seat,.9,1.28,.2,1.35,.68,.57); bx(b,seat,.9,.78,.2,1.35,.32,1.5); bx(b,seat,.9,.78,1.78,.7,.28,.42)
    bx(b,dk,.9,2.02,2.16,.86,.07,.09); bx(b,dk,.9,2.02,1.54,.86,.07,.09)
    for s_ in (-1,1): bx(b,dk,.9+s_*.4,2.02,1.58,.09,.07,.62)
    bx(b,dk,.9,2.02,1.84,.86,.07,.09); bx(b,dk,.9,2.18,1.8,.14,.3,.14)
    bx(b,dk,.55,2.24,1.72,1.5,.12,.8); wall_y(b,emis((.012,.03,.085),1),2.17,-.12,1.22,1.8,2.45,False)
    bx(b,emis((.05,.45,1),2.5),.3,2.15,1.98,.62,.02,.035); bx(b,C_((90,92,100)),.83,2.15,1.98,.34,.02,.02)
    stk,Wp,Hp=sign_mat('請扣安全帶',(40,30,0),False,.5,(236,176,30),(236,176,30)); wall_y(b,stk,2.17,.05,1.05,1.3,1.3+Hp/Wp,False)
    bx(b,C_((206,208,212),.1),.55,2.14,.75,.9,.06,.32)
    wall_y(b,M_('cfront',asphalt(),0,False),3.4,-2.3,2.3,.2,3.18)
    for x,z,col in ((-1.5,2.6,(1,.05,.02)),(-.2,2.5,(1,.7,.2)),(1.6,2.7,(.2,.8,1))): bx(b,emis(col,4),x,3.36,z,.22,.02,.1)
    b.done()
    # KEBALIKAN example: POV cowok (Yamzz), cewek (Elaina) di sebelah yang diraih lalu hancur
    G=character(c,GIRL_SKIN,(-1.32,-1.47,.77-LEG),math.pi); mm=meshes_of(c,G)
    M=character(c,MY_SKIN,(.35,-1.47,.77-LEG),math.pi)
    D=character(c,NPC_SKINS[4%len(NPC_SKINS)],(.9,1.13,.77-LEG),math.pi)
    fg=sit((-1.32,-1.47,.77-LEG),math.pi,head=(.06,0,-.55),aR=(-.55,.35,0),aL=(-.5,-.1,0),eR=(-.7,0,0),eL=(-.6,0,0))
    def fm(t):
        r=min(1,max(0,(t-34.7)/.85)); r=r*r*(3-2*r)  # tangan Yamzz meraih, menyentuh Elaina ~35.55
        base=sit((.35,-1.47,.77-LEG),math.pi,head=(.05,0,-.5*r),aL=(-.5,-.1,0),eL=(-.6,0,0))(t)
        sh=Vector((.35-(4+AW/2)*PX,-1.47,.77-LEG+22*PX)); tgt=Vector((-1.02,-1.32,2.02))
        d=Matrix.Rotation(-math.pi,3,'Z')@(tgt-sh)
        e=Vector((0,0,-1)).rotation_difference(d.normalized()).to_euler()
        base['aR']=tuple(a+(b_-a)*r for a,b_ in zip(base['aR'],(e.x,e.y,e.z))); base['eR']=tuple(v*(1-r) for v in base['eR'])
        return base
    fd=sit((.9,1.13,.77-LEG),math.pi,head=(.05,0,0),aR=(-1.42,.16,0),aL=(-1.42,-.16,0),eR=(-.18,0,0),eL=(-.18,0,0))
    hb=Builder(c); bx(hb,C_((18,16,22),.1),-.55,0,0,1.1,.34,.34); bx(hb,C_((190,30,40),.1),-.95,0,0,.3,.36,.36); bx(hb,C_((40,220,230),.15),-1.28,0,0,.36,.3,.3)
    povhand=bpy.data.objects.new('povhand',None); c.objects.link(povhand)
    for o in hb.done(): o.parent=povhand
    pose(G,fg(35.8)); P0=body_points(c,G,1100); cen=P0.mean(0); mats=skin_mats(GIRL_SKIN); nz=np.random.default_rng(9).normal(0,1,(1100,3))
    # luar jendela: deretan toko yang bergerak
    def shops(g,c):
        pave=M_('cpave',concrete((110,106,116)),0,False,.35); road=M_('croad',asphalt(),0,False,.15,.6)
        floor(g,pave,-7.6,-3.4,-36,48,.4); floor(g,road,-3.4,-2.5,-36,48,.15)
        words=['凍肉海鮮','藥房','茶餐廳','金行','麵家','冰室']
        sh=[M_(f'cshop{i}',shopfront(col),1.35,False) for i,col in enumerate([(196,40,40),(36,132,96),(44,84,170),(214,140,30)])]
        sg=[sign_mat(w,col,False,1.8) for w,col in zip(words[:2],[(255,90,90),(100,255,180)])]
        wl=M_('cwall',plaster((90,84,96)),0,False)
        for y in range(-36,48,6):
            i=(y//6)%2; wall_x(g,sh[i],-7.6,y+.2,y+5.8,.4,3.3,1,False); wall_x(g,wl,-7.65,y,y+6,3.3,7,1)
            m,Wp,Hp=sg[i]; wall_x(g,m,-7.52,y+1.2,y+4.8,3.35,3.35+3.6*Hp/Wp,1,False)
            bx(g,C_((150,154,164),0,.3,.8),-3.5,y+3,.4,.09,.09,1.5); bx(g,C_((150,154,164),0,.3,.8),-3.5,y+3,1.85,.09,5.9,.08)
    strip=group(c,shops)
    cpeds=[]
    for i in range(16):
        cpeds.append((character(c,NPC_SKINS[(i+20)%len(NPC_SKINS)],(-6.9-(i%2)*.55,-26+i*4.3,.4),0,'walk',i*1.7),-6.9-(i%2)*.55,-26+i*4.3,1 if i%2 else -1,i))
    def park(g,c):
        grass=M_('cpk',grime(noise((50,96,62),12)),0,False,.8); water=C_((10,26,60),.05,.05)
        floor(g,grass,-9,-2.5,-36,48,.5); floor(g,water,-60,-9,-36,48,.3)
        for y in range(-36,48,8):
            bx(g,C_((70,46,30)),-7,y,.5,.35,.35,1.6); bx(g,C_((70,130,66),.08),-7,y,1.9,1.9,1.9,1.1); bx(g,C_((90,150,70),.08),-7,y,2.9,1.2,1.2,.7)
            for k in range(3): bx(g,emis([(1,.6,.2),(.3,.7,1),(1,.2,.4)][k],5),-40-k*5,y+k*2.3,1.6+k*.5,.5,.5,.35)
            for dx,dy in ((-8.2,1.5),(-5.6,3.5),(-3.4,5.5),(-6.8,6.5)): bx(g,C_((80,140,70),.08),dx,y+dy,.5,.4,.4,.5)
    pk=group(c,park);     scatter(c,'litter',(205,196,170),50,-7.4,-3.6,-30,42,.41,55,parent=strip)
    st['focus']=lambda t: (.55,2.15,2.3) if t<30.0 else (-2.3,.12,2.34) if t<33.2 else (-1.32,-1.45,2.36); st['fstop']=.75; st['hand']=.008
    area(c,(1,.78,.52),340,3,(-4.2,.5,5.2),(-7.6,.5,1.4)); area(c,(.75,.85,1),60,2,(-3.2,.5,3.4),(0,0,2)); area(c,(1,.8,.6),45,1.2,(.4,-1.6,3.0),(.4,0,1)); point(c,(.2,.5,1),14,(.9,1.8,2.2)); point(c,(1,.75,.5),25,(.2,-.2,2.9))
    s6,t6=chars(slot(27.6,29.6)); screen=vox(c,s6,(.85,.9,1),.18,1.4)
    sk,tk=chars(slot(29.6,33.0)); glass=vox(c,sk,(.9,.9,.86),.34,1.25)
    sl_,tl=chars(slot(34.5,37.0)); vert=vox(c,sl_,(.94,.9,.86),.36,1.6,vertical=True)
    st['cam']=campath([(28.6,(-.35,-2.25,2.7),(.35,2.1,2.15),26,0),(29.7,(-.25,-2.0,2.7),(.4,2.1,2.18),27,0),(30.45,(.35,-.25,2.64),(-2.3,.25,2.3),24,.015),(32.6,(.3,.55,2.64),(-2.3,.8,2.24),25,0),
        (33.4,(.45,-.55,2.66),(-1.5,-.9,2.3),27,0),(34.25,(.35,-.62,2.62),(-1.32,-1.4,2.34),31,-.02),(35.6,(.3,-.55,2.6),(-1.32,-1.42,2.36),34,0),(36.6,(.25,-.5,2.58),(-1.35,-1.42,2.32),32,.02),
        (37.05,(-1.1,.55,2.6),(-3.6,.4,2.25),28,0),(37.45,(-3.1,.35,2.45),(-9,.2,2.1),28,.1)])
    def upd(st,t):
        animate(G,fg,t); animate(M,fm,t); animate(D,fd,t)
        for o in meshes_of(c,M): o.hide_render=True  # POV Yamzz: badan sendiri nggak nutupin kamera
        hr=min(1,max(0,(t-34.6)/.95)); hr=hr*hr*(3-2*hr)
        povhand.location=Vector((.75,-.55,1.62)).lerp(Vector((.28,-.72,1.95)),hr); povhand.rotation_euler=(0,-.12*hr,.18*hr)
        for o in povhand.children: o.hide_render=not 34.6<t<36.95
        keyloc(strip,lambda q: Vector((0,-(((q-28.6)*6.5)%12),0)),t); keyloc(pk,lambda q: Vector((0,-(((q-28.6)*6.5)%8),0)),t)
        hide_tree(strip,c,False); hide_tree(pk,c,True)  # jangan swap adegan di balik kaca: toko+pejalan kaki jalan terus smooth
        for J,x,y0,dr,i in cpeds:
            rel=6.5-dr*1.25; yy=-34+((y0+34-(t-28.6)*rel)%84)
            pp=idle(t+i,(x,yy,.4),0 if dr<0 else math.pi); walk(pp,(t-28.6)*1.25*3.4+i*1.7,.85); pose(J,pp)
        if screen: screen.show(t,[a-.05 for a in t6],33.4,(.55,2.13,2.32),anim='type',fade=0)
        if glass: glass.show(t,[a-.08 for a in tk],33.1,(-2.25,.45,2.48),rot=(math.pi/2,0,math.pi/2),anim='assemble',alpha=.9,fade=.3)
        if vert:
            p=(-2.05,-.45,2.42); vert.show(t,[a-.08 for a in tl],36.75,p,rot=face(p),anim='drop',fade=.2)
        u=(t-35.55)/1.15; gone=0<u<1  # disentuh -> hancur perlahan jadi balok
        for o in mm: o.hide_render=gone and u>.32
        if gone:
            k=u**.7; ang=k*1.2
            P=cen+(P0-cen)*(1+k*.9)+nz*(k*.35); d=P-cen
            P=cen+np.c_[d[:,0]*math.cos(ang)-d[:,1]*math.sin(ang),d[:,0]*math.sin(ang)+d[:,1]*math.cos(ang),d[:,2]]
            P=P[:max(1,int(len(P)*min(1,.25+u)))]; 
            for i,m in enumerate(mats): cubes(P[i::4],.08*(1+.5*k),m,(np.arange(len(P[i::4]))*.7+t*4*k))
        return dict(sky=[(.03,.02,.06),(.02,.02,.07),(.01,.012,.05),(.004,.006,.02)] if t<33 else [(.05,.04,.16),(.03,.035,.14),(.012,.018,.09),(.004,.006,.03)])
    st['update']=upd

# ============ terowongan ============
def b_tunnel(st,c):
    def seg(g,c):
        road=M_('troad',asphalt(),0,True,.28,.5); wm=M_('twall',concrete((196,184,156)),0,True,.5); ceil=M_('tceil',concrete((36,38,42)),0,True,.8)
        red=C_((186,32,30),.06); white=C_((220,220,222),.08,.3); dk=C_((60,62,66)); lampm=emis((1,.92,.7),5)
        for k in range(-6,22):
            y0=k*8; y1=y0+8
            floor(g,road,-7,7,y0,y1,0)
            for x in (-.22,.08): floor(g,white,x,x+.14,y0,y1,.012)
            for x in (-6.2,6.05): floor(g,white,x,x+.15,y0,y1,.012)
            floor(g,white,3.4,3.55,y0+1,y0+5,.012)
            for s_ in (-1,1):
                wall_x(g,wm,s_*7,y0,y1,0,3.6,-s_); wall_x(g,red,s_*6.97,y0,y1,1.55,1.85,-s_); wall_x(g,dk,s_*6.98,y0,y1,0,.55,-s_)
                qd(g,wm,[(s_*7,y0,3.6),(s_*7,y1,3.6),(s_*3.8,y1,6.6),(s_*3.8,y0,6.6)])
                bx(g,dk,s_*5.5,y0+4,4.95,.3,8,.3)
            floor(g,ceil,-3.8,3.8,y0,y1,6.6); bx(g,white,-6.85,y0+3,.7,.2,.9,1.1)
            for x in (-2.4,2.4): bx(g,lampm,x,y0+4,6.5,.28,2.6,.07)
    road=group(c,seg)
    scatter(c,'pebble',(110,104,94),420,-6.9,-6.3,-30,130,.01,56,parent=road); scatter(c,'pebble',(110,104,94),420,6.3,6.9,-30,130,.01,57,parent=road)
    st['focus']=lambda t: (1.7,0,2.4) if t<42.4 else (.9,5,3.2); st['fstop']=.65
    for y in (-10,4,18,32,48,68,92): area(c,(1,.88,.66),430,4,(0,y,6.3),(0,y,0))
    tx=group(c,hero_taxi); tx.location=(1.7,0,0); tx.rotation_euler=(0,0,math.pi)
    M=character(c,MY_SKIN,(.66,1.16,1.20-LEG),0); M['root'].parent=tx; G=character(c,GIRL_SKIN,(-.66,1.16,1.20-LEG),0); G['root'].parent=tx; fd,D=driver(c,tx,-.66)
    other=group(c,lambda b,c: taxi(b,c,0,0,1)); other2=group(c,lambda b,c: taxi(b,c,0,0,1))
    s8,t8=chars(slot(37.8,40.6))
    va=vox(c,s8[:2],(.94,.92,.86),.7,1.5); vb=vox(c,s8[2:6],(.94,.92,.86),.74,1.5); vc=vox(c,s8[6:],(.94,.92,.86),.62,1.5)
    s5,t5=chars(slot(41.4,43.6))
    signs=[]; green=M_('tsign',solid((30,128,82),3),.35,True,.4)
    for i,(x,z) in enumerate(((-2.7,5.2),(1.9,5.2),(-3.9,3.7),(-.2,3.7))):
        def mk(g,c): bx(g,green,0,0,-.75,1.5,.12,1.5); bx(g,C_((230,232,230),.3),0,-.065,-.75,1.56,.02,.05); bx(g,C_((230,232,230),.3),0,-.065,.72,1.56,.02,.05); bx(g,C_((60,62,66)),0,0,.75,.08,.08,.9)
        signs.append((group(c,mk),x,z,vox(c,s5[i:i+1],(.95,.97,.95),1.05,1.4)))
    empty_=vox(c,s5[4:],(.002,.002,.002),2.0,1.0)
    rr=np.random.default_rng(6); n=520
    side=rr.integers(0,4,n); yy_=rr.uniform(-6,44,n); P0=np.c_[np.where(side==0,-7,np.where(side==1,7,rr.uniform(-6,6,n))),yy_,np.where(side<2,rr.uniform(0,4.5,n),np.where(side==2,6.6,0))]
    out=P0-np.array((0,0,2.8)); out[:,1]=0; out/=np.linalg.norm(out,axis=1)[:,None]; spd=rr.uniform(1.5,6,(n,1))
    chunk=[M_('ck1',concrete((196,184,156)),0,False),C_((186,32,30),.05),M_('ck2',asphalt(),0,False)]
    st['cam']=campath([(37.4,(-3.6,1.4,2.5),(1.7,-.1,1.9),28,.1),(38.4,(-5.9,.3,2.9),(1.5,.4,2.3),28,0),(39.15,(-5.6,-4.8,3.5),(1.3,.9,2.4),29,-.035),(40.05,(.1,-9,4.0),(1.2,2,2.8),30,0),
        (40.9,(1.4,-9.8,4.4),(.8,8,3.6),30,0),(42.2,(1.35,-9.9,4.6),(.6,9,3.8),30,0),(43.5,(1.0,-8,4.2),(.3,8,3.6),32,.05)])
    st['shake']=lambda t: .06*ease(t,42.35,42.5)*(1-ease(t,43.0,43.4))
    seat=sit((.66,1.16,1.20-LEG),0,head=(.05,0,.4),aR=(-.22,.04,0),aL=(-.22,-.04,0),eR=(-1.15,0,0),eL=(-1.15,0,0))
    seatg=sit((-.66,1.16,1.20-LEG),0,head=(.05,0,-.4),aR=(-.22,.04,0),aL=(-.22,-.04,0),eR=(-1.15,0,0),eL=(-1.15,0,0))
    def upd(st,t):
        br=ease(t,42.38,42.75)
        keyloc(road,lambda q: Vector((0,-((q*17)%8),0)),t); hide_tree(road,c,t>=42.45)
        animate(M,seat,t); animate(G,seatg,t); animate(D,fd,t)
        keyloc(other,lambda q: Vector((-3.6,16+(q-37.4)*3,0)),t); keyloc(other2,lambda q: Vector((2.4,34+(q-37.4)*2,0)),t)
        for o_,ts,p,al in ((va,t8[:2],(.1,3.0,3.5),1),(vb,t8[2:6],(.2,-.1,4.35),1)):
            if o_: o_.show(t,[a-.08 for a in ts],40.35,p,rot=face(p),anim='assemble',out='burst',odur=.3)
        if vc: vc.show(t,[a-.06 for a in t8[6:]],42.45,(1.7,-2.98,2.35),anim='drop',fade=0)
        for i,(g,x,z,v) in enumerate(signs):
            pos=lambda q: Vector((x,7.5+(42.0-q)*7.5+(i//2)*1.5,z))
            keyloc(g,pos,t); hide_tree(g,c,t>=42.5)
            if v and i<len(t5): p=pos(t); v.show(t,t5[i]-.35,42.5,(p.x,p.y-.1,p.z),anim='pop',fade=0)
        if empty_ and len(t5)>4:
            empty_.show(t,t5[4]-.1,43.42,(.9,5,3.2),anim='pop',out='burst',odur=.4)
        u=t-42.38
        if u>0:
            P=P0+out*(spd*(u*1.4+u*u*2.6)); P[:,1]-=u*6
            for i,m in enumerate(chunk): cubes(P[i::3],1.15*max(.15,1-u*.55),m,(np.arange(len(P[i::3]))*1.3+u*3*(1+i)))
        return dict(sky=[mix3((.003,.003,.005),(1.0,.97,.94),br)]*4,haze=((.16,.12,.08),30,140,.6*(1-br)))
    st['update']=upd

# ============ ruang putih ============
def b_white(st,c):
    b=Builder(c); floor(b,M_('wfl',np.zeros((8,8,3))+222,0,False,.85,.15),-60,60,-40,60,0); b.done()
    sun(c,(1,.96,.92),1.35,(44,0,-34),.5)
    M=character(c,MY_SKIN,(0,0,.21-LEG),.34); aw=AW; mm=meshes_of(c,M)
    def fm(t):
        d=dict(lR=(-1.55,.2,0),lL=(-1.55,-.17,0),kR=(.02,0,0),kL=(.05,0,0),aR=(-.82,0,.16),eR=(-2.32,0,0),aL=(.62,-.2,0),eL=(-.08,0,0))
        br=math.sin(t*2.1)
        p=posed(0,(0,0,.21-LEG),.34,**d); p['bob']=0; p['sway']=0; p['torso']=(-.1+.012*br,0,-.06); p['head']=(.2+.02*math.sin(t*1.3),.1,-.46+.025*math.sin(t*.9)); return p
    pose(M,fm(46)); bpy.context.view_layer.update()
    eR=M['eR']; mw=eR.matrix_world.copy(); m3=mw.to_3x3()
    nrm=(m3@Vector((0,1,0))).normalized(); ctr=mw@Vector((0,2.3*PX+.018,-3*PX))
    obj_box(c,C_((238,224,204),.14),(0,0,-3*PX),((aw+.45)*PX,4.5*PX,5.7*PX),parent=eR)
    Rm=Matrix((m3@Vector((1,0,0)),m3@Vector((0,0,-1)),m3@Vector((0,1,0)))).transposed(); eul=tuple(Rm.to_euler())
    s5,t5=chars(slot(45.0,49.3)); n=max(1,len(s5))
    vt=vox(c,s5,(.5,.008,.012),min(.105,.52/(n*1.1)),1.0,vertical=True)
    add=[(tw,vox(c,w,(.75,.015,.01),.95,1.15)) for tw,w in slot(43.6,45.0)]; ax_,_=line_x([o for _,o in add],.15,2.35)
    P0=body_points(c,M,1300); cen=P0.mean(0); mats=skin_mats(); rr=np.random.default_rng(11); away=rr.normal(0,1,(1300,3))
    st['cam']=campath([(43.45,(.3,-13,4.8),(.6,0,1.5),42,0),(44.6,(.25,-10.6,3.8),(.55,0,1.5),42,0),(45.25,Vector((.1,-7,3.0)),ctr+Vector((.3,0,-.15)),45,0),
        (46.4,ctr+nrm*1.9+Vector((0,0,.06)),ctr,50,0),(47.4,ctr+nrm*1.55,ctr,50,0),(49.3,ctr+nrm*1.42,ctr,50,0)])
    st['hand']=.006; st['fstop']=.45
    scatter(c,'petal',(232,120,90),90,-5,6,-2,7,.02,58); scatter(c,'pebble',(210,200,192),60,-6,7,-3,8,0,59)
    def upd(st,t):
        animate(M,fm,t)
        u=(t-43.5)/.75
        for o in mm: o.hide_render=u<.92
        if 0<u<1:
            k=(1-u)**2; P=cen+(P0-cen)*(1+k*1.2)+away*(k*1.5)
            for i,m in enumerate(mats): cubes(P[i::4],.075*min(1,u*4),m,np.arange(len(P[i::4]))*.9+k*9)
        for (tw,o),x in zip(add,ax_):
            if o: o.show(t,tw-.1,49.3,(x,-.3,.62),anim='assemble',fade=0)
        if vt: vt.show(t,[a-.06 for a in t5],49.3,ctr+nrm*.012,rot=eul,anim='pop',fade=0)
        return dict(sky=[(.9,.88,.86),(.93,.92,.9),(.95,.94,.93),(.96,.96,.96)])
    st['update']=upd

BUILD=dict(floor=b_floor,void=b_void,room=b_room,tower=b_tower,street=b_street,cab=b_cab,tunnel=b_tunnel,white=b_white)
