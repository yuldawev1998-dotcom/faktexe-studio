if SHOT=='model':
    world_space(0.02)
    s=build_ship(); s.rotation_euler=(0,0,math.radians(-150))
    sun((math.radians(55),0,math.radians(-30)),4.5)
    area('fill',(-60,-60,30),(0,0,25),30,80000,(0.5,0.7,1.0))
    bpy.ops.mesh.primitive_plane_add(size=600); bpy.context.object.data.materials.append(mat('fl',(0.1,0.1,0.11),0,0.5))
    camera((55,-95,22),(0,0,26),50)
    save(OUT+'/model.jpg','JPEG')
if SHOT=='orbit':
    world_space(0.0)
    s=build_ship(); s.location=(0,0,0); s.rotation_euler=(math.radians(85),0,math.radians(10))
    sun((math.radians(70),0,math.radians(-60)),7.0)
    earth(rotz=float(os.environ.get('EROT','2.2')),night=False)
    area('earthshine',(0,0,-120),(0,0,0),200,3.0e6,(0.45,0.65,1.0))
    camera((-40,-125,18),(14,0,-38),32,None,None,(1,5e7))
    save(OUT+'/orbit.jpg','JPEG')
if SHOT=='engines':
    world_space(0.0)
    s=build_ship(engines_on=True,engine_out=int(os.environ.get('EOUT','4')))
    area('k',(20,-25,-12),(0,0,-2),20,60000,(1,0.95,0.9)); area('r',(-25,20,-6),(0,0,-2),20,40000,(0.3,0.5,1))
    camera((0.01,-3,-26),(0,0,-1),24,2.8,22)
    save(OUT+'/engines.jpg','JPEG')
if SHOT=='reentry':
    world_space(0.0)
    s=build_ship(heat=float(os.environ.get('HEAT','25'))); s.rotation_euler=(math.radians(-18),math.radians(78),0); s.location=(-26,0,0)
    sun((math.radians(60),0,math.radians(30)),3.0)
    earth(rotz=1.3,loc=(0,0,-6371000-80000))
    area('glowfill',(0,-10,-16),(0,0,0),40,1.5e5,(1.0,0.4,0.12))
    pm,pnt,pb=nodes_mat('plasma'); PN=pnt.nodes; PL=pnt.links; out=PN['Material Output']; PN.remove(pb)
    lw=PN.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=0.35
    em=PN.new('ShaderNodeEmission'); em.inputs['Color'].default_value=(1.0,0.38,0.12,1); em.inputs['Strength'].default_value=9
    tr=PN.new('ShaderNodeBsdfTransparent'); mx=PN.new('ShaderNodeMixShader')
    tcp=PN.new('ShaderNodeTexCoord'); noi=PN.new('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value=3.0; noi.inputs['Detail'].default_value=10; noi.inputs['Distortion'].default_value=1.5
    PL.new(tcp.outputs['Object'],noi.inputs['Vector'])
    inv=PN.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1.0; PL.new(lw.outputs['Facing'],inv.inputs[1])
    mul=PN.new('ShaderNodeMath'); mul.operation='MULTIPLY'; PL.new(inv.outputs[0],mul.inputs[0]); PL.new(noi.outputs['Fac'],mul.inputs[1])
    pw=PN.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=1.6; PL.new(mul.outputs[0],pw.inputs[0])
    PL.new(pw.outputs[0],mx.inputs['Fac']); PL.new(tr.outputs[0],mx.inputs[1]); PL.new(em.outputs[0],mx.inputs[2]); PL.new(mx.outputs[0],out.inputs['Surface'])
    camera((26,-64,-20),(-1,0,-1),30,None,None,(1,5e7))
    save(OUT+'/reentry.jpg','JPEG')

if SHOT in ('splash','splashkey'):
    # dawn twilight sky
    w=D.worlds.new('W'); sc.world=w; w.use_nodes=True; wn=w.node_tree.nodes; wl=w.node_tree.links
    sky=wn.new('ShaderNodeTexSky'); 
    try: sky.sky_type='MULTIPLE_SCATTERING'; sky.sun_elevation=math.radians(-1.5); sky.sun_rotation=math.radians(60); sky.air_density=1.0; sky.dust_density=3.0
    except Exception as e: print('sky',e)
    wl.new(sky.outputs['Color'],wn['Background'].inputs['Color']); wn['Background'].inputs['Strength'].default_value=1.0
    bpy.ops.mesh.primitive_plane_add(size=400); oc=bpy.context.object; oc.location=(-1200,-1200,0)
    om=oc.modifiers.new('ocean','OCEAN'); om.geometry_mode='GENERATE'; om.repeat_x=12; om.repeat_y=12; om.resolution=12; om.spatial_size=200; om.wave_scale=1.4; om.choppiness=1.2; om.time=1.0
    wm,wnt,wb=nodes_mat('water'); wb.inputs['Base Color'].default_value=(0.005,0.02,0.03,1); wb.inputs['Roughness'].default_value=0.08; wb.inputs['IOR'].default_value=1.33
    oc.data.materials.append(wm); bpy.ops.object.shade_smooth()
    s=build_ship(engines_on=True)
    flame=[o for o in D.objects if o.name.startswith('Circle')]
    fm=D.materials.get('flame')
    # flame cones (landing burn)
    cm2,cnt2,cb2=nodes_mat('plume'); CN=cnt2.nodes; CL=cnt2.links; out=CN['Material Output']; CN.remove(cb2)
    lw=CN.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=0.3; em=CN.new('ShaderNodeEmission'); em.inputs['Color'].default_value=(1.0,0.55,0.2,1); em.inputs['Strength'].default_value=25
    tr=CN.new('ShaderNodeBsdfTransparent'); mx=CN.new('ShaderNodeMixShader'); CL.new(lw.outputs['Facing'],mx.inputs['Fac']); CL.new(tr.outputs[0],mx.inputs[1]); CL.new(em.outputs[0],mx.inputs[2]); CL.new(mx.outputs[0],out.inputs['Surface'])
    plumes=[]
    for i in range(3):
        a=2*math.pi*i/3; bpy.ops.mesh.primitive_cone_add(radius1=0.6,radius2=1.6,depth=9,vertices=32); p=bpy.context.object; p.parent=s; p.location=(1.0*math.cos(a),1.0*math.sin(a),-6.5); p.rotation_euler=(math.pi,0,0)
        p.data.materials.append(cm2); plumes.append(p)
    lgt=D.lights.new('burn','POINT'); lgt.energy=3e6; lgt.color=(1,0.5,0.2); lgt.shadow_soft_size=3; lo=D.objects.new('burn',lgt); bpy.context.collection.objects.link(lo); lo.parent=s; lo.location=(0,0,-6)
    # fireball
    fbm,fnt,fb=nodes_mat('fire'); FN=fnt.nodes; FL=fnt.links; fout=FN['Material Output']; FN.remove(fb)
    tcf=FN.new('ShaderNodeTexCoord'); nz=FN.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=0.35; nz.inputs['Detail'].default_value=12; nz.inputs['Distortion'].default_value=2.0; FL.new(tcf.outputs['Object'],nz.inputs['Vector'])
    rp=FN.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=0.4; rp.color_ramp.elements[0].color=(0.05,0.01,0,1); rp.color_ramp.elements[1].position=0.7; rp.color_ramp.elements[1].color=(1,0.45,0.1,1)
    FL.new(nz.outputs['Fac'],rp.inputs['Fac']); fe=FN.new('ShaderNodeEmission'); FL.new(rp.outputs['Color'],fe.inputs['Color']); fe.inputs['Strength'].default_value=30
    lwf=FN.new('ShaderNodeLayerWeight'); lwf.inputs['Blend'].default_value=0.5; trf=FN.new('ShaderNodeBsdfTransparent'); mf=FN.new('ShaderNodeMixShader')
    FL.new(lwf.outputs['Facing'],mf.inputs['Fac']); FL.new(fe.outputs[0],mf.inputs[1]); FL.new(trf.outputs[0],mf.inputs[2]); FL.new(mf.outputs[0],fout.inputs['Surface'])
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1,subdivisions=6); fbo=bpy.context.object; fbo.data.materials.append(fbm); bpy.ops.object.shade_smooth()
    ctex=D.textures.new('cl','CLOUDS'); ctex.noise_scale=0.35; ctex.noise_depth=4
    dm=fbo.modifiers.new('d','DISPLACE'); dm.texture=ctex; dm.strength=0.55; dm.mid_level=0.5
    fl2=D.lights.new('boom','POINT'); fl2.color=(1,0.55,0.25); fl2.shadow_soft_size=8; flo=D.objects.new('boom',fl2); bpy.context.collection.objects.link(flo)
    sc.frame_start=F0; sc.frame_end=F1
    def K(f,loc,rot,plume,boom):
        s.location=loc; s.rotation_euler=rot; s.keyframe_insert('location',frame=f); s.keyframe_insert('rotation_euler',frame=f)
        for p in plumes: p.scale=(1,1,max(plume,0.001)); p.keyframe_insert('scale',frame=f)
        lgt.energy=3e6*plume; lgt.keyframe_insert('energy',frame=f)
        r=max(boom,0.001); fbo.scale=(r*1.2,r*1.2,r); fbo.location=(loc[0]+math.sin(rot[1])*11,0,1+r*0.35); fbo.keyframe_insert('scale',frame=f); fbo.keyframe_insert('location',frame=f)
        fl2.energy=2.5e7*min(boom/14,1)*(1 if boom>0 else 0); fl2.keyframe_insert('energy',frame=f); flo.location=(fbo.location.x,0,8); flo.keyframe_insert('location',frame=f)
    K(1,(0,0,55),(0,0,0),1.0,0); K(28,(0,0,4.5),(0,0,0),1.0,0); K(34,(0,0,2.5),(0,0,0),0.0,0); K(44,(0,0,2.0),(0,math.radians(18),0),0,0)
    K(58,(3,0,1.0),(0,math.radians(70),0),0,0); K(60,(3.5,0,1.0),(0,math.radians(78),0),0,0.5); K(72,(3.8,0,1.0),(0,math.radians(86),0),0,16); K(96,(3.8,0,1.0),(0,math.radians(88),0),0,26)
    for fc in (s.animation_data.action.fcurves if s.animation_data and hasattr(s.animation_data.action,'fcurves') else []):
        pass
    cam=camera((-70,-125,12),(2,0,14),34,None,None,(0.5,1e5))
    for f,l,tg in ((1,(-75,-130,14),(0,0,34)),(40,(-70,-125,9),(2,0,14)),(96,(-64,-118,7),(8,0,10))):
        cam.location=l; d=Vector(tg)-Vector(l); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f)
    sc.render.use_motion_blur=False; sc.frame_step=int(os.environ.get('STEP','1'))
    if SHOT=='splashkey':
        for f in [int(x) for x in os.environ.get('FR','10 32 52 75').split()]:
            om.time=1.0+f/24.0; sc.frame_set(f); save(OUT+'/sk_%03d.jpg'%f,'JPEG')
    else:
        om.time=1.0; om.keyframe_insert('time',frame=1); om.time=1.0+96/24; om.keyframe_insert('time',frame=96)
        sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=92
        sc.render.filepath=OUT+'/splash/s_'; bpy.ops.render.render(animation=True)
if SHOT=='globe':
    world_space(0.0)
    R=6371000.0
    earth(radius=R,loc=(0,0,0),rotz=float(os.environ.get('EROT','3.6')))
    l=sun((0,0,0),6.0); l.rotation_euler=Vector((1.0,1.15,-0.25)).to_track_quat('-Z','Y').to_euler()
    for m in D.materials:
        if m.name.startswith('clouds'):
            for n in m.node_tree.nodes:
                if n.type=='TEX_NOISE': n.inputs['Scale'].default_value=7.0
    c=D.cameras.new('cam'); c.type='ORTHO'; c.ortho_scale=2*R/0.62; c.clip_start=1000; c.clip_end=1e9
    o=D.objects.new('cam',c); bpy.context.collection.objects.link(o); o.location=(0,-4*R,0); o.rotation_euler=(math.radians(90),0,0); sc.camera=o
    sc.render.resolution_x=1080; sc.render.resolution_y=1080
    save(OUT+'/globe.png','PNG')
if SHOT=='tilesmacro':
    world_space(0.0)
    w=sc.world.node_tree.nodes['Background']; w.inputs['Color'].default_value=(0.35,0.5,0.75,1); w.inputs['Strength'].default_value=0.35
    random.seed(4)
    Rc=4.5; s=0.155  # hex circumradius (m)
    tm,tnt,tb=nodes_mat('tile'); TN=tnt.nodes; TL=tnt.links
    oi=TN.new('ShaderNodeObjectInfo'); rp=TN.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color=(0.008,0.008,0.009,1); rp.color_ramp.elements[1].color=(0.03,0.028,0.027,1)
    TL.new(oi.outputs['Random'],rp.inputs['Fac']); TL.new(rp.outputs['Color'],tb.inputs['Base Color'])
    nz=TN.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=60; nz.inputs['Detail'].default_value=10
    bm_=TN.new('ShaderNodeBump'); bm_.inputs['Strength'].default_value=0.12; TL.new(nz.outputs['Fac'],bm_.inputs['Height']); TL.new(bm_.outputs['Normal'],tb.inputs['Normal'])
    rr=TN.new('ShaderNodeMapRange'); rr.inputs[3].default_value=0.62; rr.inputs[4].default_value=0.85; TL.new(oi.outputs['Random'],rr.inputs[0]); TL.new(rr.outputs[0],tb.inputs['Roughness'])
    tb.inputs['Coat Weight'].default_value=0.0
    felt=mat('felt',(0.85,0.84,0.8),0,0.9)
    pin=mat('pin',(0.6,0.6,0.62),1.0,0.3)
    # base hull
    bpy.ops.mesh.primitive_cylinder_add(radius=Rc-0.012,depth=12,vertices=512,location=(0,0,0)); hull=bpy.context.object; bpy.ops.object.shade_smooth(); hull.data.materials.append(steel())
    # one hex prism mesh
    bm=bmesh.new(); th=0.045; g=0.007; rr0=s-g/2
    top=[bm.verts.new((rr0*math.cos(i*math.pi/3),rr0*math.sin(i*math.pi/3),th)) for i in range(6)]
    bot=[bm.verts.new((rr0*math.cos(i*math.pi/3),rr0*math.sin(i*math.pi/3),0)) for i in range(6)]
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    for i in range(6): bm.faces.new([bot[i],bot[(i+1)%6],top[(i+1)%6],top[i]])
    bmesh.ops.bevel(bm,geom=[e for e in bm.edges if all(v.co.z>th-1e-6 for v in e.verts)],offset=0.006,segments=3,affect='EDGES')
    me=D.meshes.new('hex'); bm.to_mesh(me); bm.free(); me.materials.append(tm)
    for p in me.polygons: p.use_smooth=False
    dx=s*math.sqrt(3); dz=s*1.5
    for row in range(-12,14):
        for col in range(-6,12):
            ang=(col*dx+(row%2)*dx/2)/Rc; z=row*dz
            if False: # missing tile -> felt + pins
                f=D.objects.new('felt',D.meshes.new('f')); continue
            ob=D.objects.new('t',me); bpy.context.collection.objects.link(ob)
            ob.location=(Rc*math.cos(ang),Rc*math.sin(ang),z)
            ob.rotation_euler=Euler((0,math.radians(90),ang),'XYZ')
            ob.rotation_euler.rotate(Euler((random.uniform(-.006,.006),random.uniform(-.006,.006),0)))
            ob.location+=Vector((math.cos(ang),math.sin(ang),0))*random.uniform(-0.002,0.003)
    sun((math.radians(78),0,math.radians(118)),3.5,(1.0,0.9,0.78),0.02)
    area('sky',(14,8,10),(Rc,0,0),12,2500,(0.55,0.7,1.0))
    camera((Rc+1.15,-1.05,-0.9),(Rc,0.35,0.55),42,2.2,1.6)
    save(OUT+'/tilesmacro.jpg','JPEG')
