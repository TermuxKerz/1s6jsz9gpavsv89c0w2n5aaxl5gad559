# detail tambahan: fasad, taksi, rambu, gagang telepon
bpy.context.view_layer.update()
frame_=tex('frame',lambda x,y:(196,186,170) if x%10<8 else (120,110,104),7)
# -- fasad 3D di setiap jendela gedung
wins=[o for o in list(S.collection.objects) if o.data and hasattr(o.data,'materials') and len(o.data.materials) and o.data.materials[0]==win and o.parent is None]
for o in wins:
    p=o.matrix_world.translation.copy();d=o.dimensions
    if min(d.x,d.z)<.25 or max(d.x,d.z)>1.3 or p.x<150 or (750<p.x<850):continue
    f_=p+V(0,-d.y/2-.02,0);w,h=d.x,d.z
    for dx,dz,sx,sz in ((0,h*.46,w,.05),(0,-h*.46,w*1.12,.07),(-w*.46,0,.05,h),(w*.46,0,.05,h),(0,0,.03,h),(0,0,w,.03)):cube(f_+V(dx,0,dz),(sx,.07 if dz!=-h*.46 else .16,sz),frame_)
    r=random.random()
    if r<.16:
        cube(f_+V(0,-.14,-h*.66),(w*.8,.28,h*.34),silver,bev=.02)
        for k in range(4):cube(f_+V(0,-.29,-h*.75+k*h*.07),(w*.6,.02,.015),tyre)
    elif r<.3:
        m_=random.choice([red,blue,leafg,hay])
        for k in range(5):cube(f_+V(-w*.45+k*w*.225,-.16,h*.55),(w*.2,.36,.05),m_ if k%2 else white)
    elif r<.4:
        cube(f_+V(0,-.18,-h*.55),(w*1.1,.36,.07),concrete)
        for k in range(5):cube(f_+V(-w*.5+k*w*.25,-.34,-h*.35),(.03,.03,h*.4),metal)
        for k in range(8):cube(f_+V(random.uniform(-w*.4,w*.4),-.2,-h*.45+random.random()*.1),(.09,.09,.09),random.choice([leafg,leafk,leafp]))
# -- tulisan neon dibesarkan
for o in list(S.collection.objects):
    if o.type=='FONT' and o.data.materials and o.data.materials[0].name.startswith('n') and o.data.materials[0].name[1:].isdigit():
        o.scale*=1.35;o.location.y-=.03;o.data.extrude*=2
# -- detail taksi
for r_ in (taxiD,taxiG):
    for s_ in (-1,1):
        cube((s_*1.3,0,.32),(.14,1.22,.14),silver,r_,bev=.04);cube((s_*1.265,0,.34),(.04,.34,.11),cream,r_)
        label('HK 2026',(s_*1.39,0,.33),.08,ink,font=mc,parent=r_,rot=(math.pi/2,0,s_*math.pi/2))
        cube((.72,s_*.68,.86),(.12,.18,.14),taxi,r_,bev=.04);cube((0,s_*.585,.48),(2.3,.015,.035),silver,r_)
        for x in (-.5,.12,.68):cube((x,s_*.58,.47),(.018,.02,.36),tyre,r_)
        for x in (-.2,.45):cube((x,s_*.59,.6),(.14,.035,.045),silver,r_,bev=.012)
        for x in (-.8,.8):
            for k in range(9):
                a_=math.pi*k/8;cube((x+math.cos(a_)*.3,s_*.585,.25+math.sin(a_)*.3),(.11,.05,.08),taxi,r_,bev=.02)
    for k in range(6):cube((1.262,-.25+k*.1,.53),(.02,.045,.16),silver,r_)
    cube((-.35,.3,1.5),(.02,.02,.4),tyre,r_)
    l=bpy.data.lights.new('h','AREA');l.energy=25;l.color=(1,.85,.6);l.size=.5;o=obj('h',l,r_);o.location=(1.45,0,.5);o.rotation_euler=(math.pi/2,0,-math.pi/2)
# -- rambu terowongan: bingkai, panah, baut
for g_ in signs:
    for y,z,sy,sz in ((0,.44,.98,.035),(0,-.44,.98,.035),(.49,0,.035,.9),(-.49,0,.035,.9)):cube((-.07,y,z),(.03,sy,sz),white,g_)
    cube((-.08,0,-.33),(.03,.07,.16),white,g_)
    for k in (-1,1):
        o=cube((-.08,k*.05,-.38),(.03,.14,.05),white,g_);o.rotation_euler.x=k*.75
    for y in (-.4,.4):
        for z in (-.36,.36):cube((-.08,y,z),(.04,.05,.05),silver,g_,bev=.015)
    g_.scale=(.82,.82,.82)
# -- gagang telepon pindah ke tangan
bpy.context.view_layer.update()
for o in list(S.collection.objects):
    p=o.matrix_world.translation
    if o.data and hasattr(o.data,'materials') and len(o.data.materials) and o.data.materials[0]==taxi and abs(p.x-(B_.x-.18))<.15 and 2.1<p.y<2.3:appear(o,0,17.2)
hs=empty(caller['eR'],(0,-.02,-6*P))
for z,s_ in ((0,(.1,.13,.62)),(.3,(.2,.18,.16)),(-.3,(.2,.18,.16))):appear(cube((0,-.14,z*.8),s_,taxi,hs,bev=.04),17.2,25)
