if SHOT=='test':
    ring(); bokeh()
    A=build_g1('A',(-0.5,0,0),0.0)
    B=build_g1('B',(0.5,0,0),math.pi,white=(0.08,0.085,0.095),dark=(0.012,0.012,0.014),glove=(0.03,0.15,0.75))
    pose(A,P_['punchR']); pose(B,P_['hit'])
    arena_lights(); camera((-1.1,-3.2,1.2),(0,0,0.9),40,2.4)
    save(OUT+'/test.jpg')
elif SHOT=='poses':
    names=os.environ.get('NAMES','stand,guard,punchR,kickR,hit,down,kneel,run').split(',')
    for i,n in enumerate(names):
        J=build_g1('P%d'%i,(i*1.0,0,0),float(os.environ.get('YAW','-1.5708')))
        pose(J,P_[n])
    area('k',(3,-6,6),(3.5,0,0.6),6,3000); area('f',(3.5,-6,1),(3.5,0,0.6),6,800)
    sc.render.resolution_x=2400; sc.render.resolution_y=600
    bpy.ops.mesh.primitive_plane_add(size=40); setmat(bpy.context.object,mat('fl',(0.3,0.3,0.3),0,0.6))
    camera((3.5,-9,0.8),(3.5,0,0.6),35,None)
    save(OUT+'/poses.jpg')
if SHOT in ('fight','fightkey'):
    world((0.003,0.004,0.008)); ring(); bokeh(90,5,9,1.2,7)
    for i in range(7):
        bpy.ops.mesh.primitive_plane_add(size=1); pl=bpy.context.object; pl.location=(-6+i*2,9,5.5); pl.rotation_euler=(1.3,0,0); pl.scale=(1.2,0.5,1); setmat(pl,mat('st%d'%i,(0,0,0),0,1,0,(1,.92,.8),35))
    A=build_g1('A',(-0.45,0,0),0.0)
    B=build_g1('B',(0.45,0,0),math.pi,white=(0.07,0.075,0.085),dark=(0.012,0.012,0.014),glove=(0.03,0.15,0.75))
    G,PR,KI,HI,DN,KN=P_['guard'],P_['punchR'],P_['kickR'],P_['hit'],P_['down'],P_['kneel']
    def bob(p,k): q=dict(p); q['z']=q.get('z',0)+0.012*math.sin(k); return q
    keysA=[(1,G),(8,bob(G,1)),(12,PR),(18,PR),(26,G),(33,G),(39,KI),(45,KI),(54,G),(70,bob(G,2)),(90,G),(114,bob(G,3))]
    keysB=[(1,G),(11,G),(15,HI),(24,G),(38,G),(43,HI),(48,lerpP(HI,DN,.35)),(60,DN),(76,DN),(88,KN),(102,G),(114,bob(G,1))]
    for f,p in keysA: pose(A,p,f)
    for f,p in keysB: pose(B,p,f)
    spot('key',(-1.2,-3.2,5.2),(0,0,0.9),3200,(1,.94,.88),0.7,0.6,0.5)
    spot('rimL',(-3.4,3.0,3.4),(0,0,1.0),4200,(.2,.6,1),0.55,0.5)
    spot('rimR',(3.4,2.6,3.6),(0,0,1.0),4200,(1,.25,.35),0.55,0.5)
    area('top',(0,0,4.8),(0,0,0),2.2,350)
    cam=camera((-0.5,-2.0,0.95),(0.05,0,0.8),28,1.6,2.0)
    for f,l,t in ((1,(-0.55,-2.05,0.9),(0.0,0,0.78)),(114,(0.45,-1.9,1.05),(0.2,0,0.72))):
        cam.location=l; d=Vector(t)-Vector(l); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
        cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f)
    sc.render.fps=24; sc.frame_start=F0; sc.frame_end=F1
    sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=0.5
    if SHOT=='fightkey':
        for f in [int(x) for x in os.environ.get('FR','14 42 62 95').split()]:
            sc.frame_set(f); save(OUT+'/fk_%03d.jpg'%f)
    else:
        sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=93
        sc.render.filepath=OUT+'/fight/f_'; bpy.ops.render.render(animation=True)
def arena_bg():
    world((0.003,0.004,0.008)); ring(); bokeh(90,5,9,1.2,7)
    for i in range(7):
        bpy.ops.mesh.primitive_plane_add(size=1); pl=bpy.context.object; pl.location=(-6+i*2,9,5.5); pl.rotation_euler=(1.3,0,0); pl.scale=(1.2,0.5,1); setmat(pl,mat('st%d'%i,(0,0,0),0,1,0,(1,.92,.8),35))
if SHOT=='hero':
    arena_bg(); A=build_g1('A',(0,0.2,0),-math.pi/2+0.45); pose(A,P_['guard'])
    spot('key',(-1.5,-3,4.5),(0,0,1),2600,(1,.94,.88),0.6,0.6,0.4); spot('rimL',(-2.5,2.5,2.5),(0,0,1.1),3500,(.2,.6,1),0.6,0.5); spot('rimR',(2.6,2.2,2.8),(0,0,1.1),3500,(1,.25,.35),0.6,0.5)
    camera((0.25,-2.3,0.55),(0,0.2,0.95),30,1.8); save(OUT+'/hero.jpg')
if SHOT=='weights':
    world((0.002,0.003,0.006))
    fl_=mat('stage',(0.02,0.022,0.028),0.3,0.18,0.6); bpy.ops.mesh.primitive_plane_add(size=30); setmat(bpy.context.object,fl_)
    for i,(x,s) in enumerate(((-0.6,0.72),(0.02,0.86),(0.68,1.0))):
        J=build_g1('W%d'%i,(x,0,0),-math.pi/2+0.25-0.25*i,glove=(0.7,0.02,0.04) if i<2 else (0.85,0.45,0.02),scale=s); pose(J,P_['guard'])
        spot('s%d'%i,(x,-0.6,4.2),(x,0,0.6),1800*s,(1,.95,.9),0.32,0.5,0.2)
    area('rimL',(-3,2.5,2),(0,0,0.8),2,900,(.2,.6,1)); area('rimR',(3,2.5,2),(0,0,0.8),2,900,(1,.3,.4))
    camera((0.03,-3.0,0.75),(0.05,0,0.62),30,4.0); save(OUT+'/weights.jpg')
if SHOT=='op':
    arena_bg(); A=build_g1('A',(0.2,0.3,0),math.pi+0.5); pose(A,P_['guard'])
    spot('key',(1.5,-2.5,4.5),(0.2,0.3,1),2200,(.8,.9,1),0.6,0.6,0.4); spot('rimL',(-2.5,2.5,2.5),(0.2,0.3,1.1),4500,(.1,.6,1),0.6,0.5); spot('rimR',(2.6,2.2,2.8),(0.2,0.3,1.1),2500,(.2,.9,1),0.6,0.5)
    camera((-0.9,-2.2,0.7),(0.2,0.3,0.9),32,1.8); save(OUT+'/op.jpg')
if SHOT=='run':
    world((0.004,0.005,0.01))
    tr=mat('track',(0.35,0.06,0.04),0,0.8); bpy.ops.mesh.primitive_plane_add(size=1); t=bpy.context.object; t.scale=(60,8,1); setmat(t,tr)
    wl=mat('lane',(0.9,0.9,0.9),0,0.6)
    for k in range(-3,4):
        bpy.ops.mesh.primitive_plane_add(size=1); l=bpy.context.object; l.scale=(60,0.05,1); l.location=(0,k*1.22+0.61,0.002); setmat(l,wl)
    bokeh(120,9,14,0.5,6)
    A=build_g1('A',(0,0,0),0.0,gloves=False); pose(A,P_['run'])
    spot('key',(-2,-3,4),(0,0,0.9),2600,(1,.95,.9),0.6,0.6,0.4); area('rim',(2.5,2.5,2),(0,0,0.9),2,1500,(.3,1,.7))
    camera((1.6,-2.6,0.45),(0.1,0,0.85),30,2.0); save(OUT+'/run.jpg')
if SHOT=='corner':
    arena_bg(); B=build_g1('B',(0.65,0.5,0),-math.pi/2-0.55,glove=(0.03,0.15,0.75)); pose(B,P_['guard'])
    spot('kB',(1.6,-1.6,4.2),(0.65,0.5,0.9),2400,(1,.95,.9),0.5,0.5,0.4); spot('rimB',(2.4,2.8,2.6),(0.65,0.5,1),4200,(.1,.5,1),0.5,0.5); spot('rimB2',(-1.0,3.0,2.8),(0.65,0.5,1),2500,(1,.3,.4),0.5,0.5)
    spot('kE',(-0.8,-0.2,4.6),(-0.75,0.4,0),4500,(1,.85,.7),0.32,0.25,0.15)
    camera((0.0,-2.3,0.65),(0.0,0.5,0.85),24,2.2,2.9); save(OUT+'/corner.jpg')
