import bpy, bmesh, math, os, random
from mathutils import Vector, Euler, Matrix
SHOT=os.environ.get('SHOT','test'); SPP=int(os.environ.get('SPP','32')); PCT=int(os.environ.get('PCT','100'))
OUT=os.environ.get('OUT','/home/claude/starship/b3d/out'); F0=int(os.environ.get('F0','1')); F1=int(os.environ.get('F1','1'))
SRC='/home/claude/starship/src/'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'
sc.cycles.samples=SPP; sc.cycles.use_denoising=True
sc.cycles.max_bounces=6; sc.cycles.glossy_bounces=3; sc.cycles.diffuse_bounces=2; sc.cycles.transmission_bounces=2
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=PCT
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'
sc.render.fps=24; D=bpy.data
os.makedirs(OUT,exist_ok=True)

def nodes_mat(name):
    m=D.materials.new(name); m.use_nodes=True; nt=m.node_tree; return m,nt,nt.nodes['Principled BSDF']
def mat(name,base,metal=0.0,rough=0.35,coat=0.0,emit=None,estr=0.0,alpha=1.0):
    m,nt,b=nodes_mat(name)
    b.inputs['Base Color'].default_value=(*base,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=estr
    if alpha<1: b.inputs['Alpha'].default_value=alpha
    return m
def steel():
    m,nt,b=nodes_mat('steel'); N=nt.nodes; L=nt.links
    b.inputs['Base Color'].default_value=(0.78,0.79,0.8,1); b.inputs['Metallic'].default_value=1.0
    noise=N.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=0.6; noise.inputs['Detail'].default_value=6
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,0.15)
    L.new(tc.outputs['Object'],mp.inputs['Vector']); L.new(mp.outputs['Vector'],noise.inputs['Vector'])
    ramp=N.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=0.35; ramp.color_ramp.elements[0].color=(0.16,0.16,0.16,1); ramp.color_ramp.elements[1].position=0.7; ramp.color_ramp.elements[1].color=(0.34,0.34,0.34,1)
    L.new(noise.outputs['Fac'],ramp.inputs['Fac']); L.new(ramp.outputs['Color'],b.inputs['Roughness'])
    # weld rings (horizontal bands)
    wave=N.new('ShaderNodeTexWave'); wave.wave_type='BANDS'; wave.bands_direction='Z'; wave.inputs['Scale'].default_value=0.0
    bump=N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=0.08
    sep=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sep.inputs['Vector'])
    mth=N.new('ShaderNodeMath'); mth.operation='PINGPONG'; mth.inputs[1].default_value=0.9; L.new(sep.outputs['Z'],mth.inputs[0])
    lt=N.new('ShaderNodeMath'); lt.operation='LESS_THAN'; lt.inputs[1].default_value=0.03; L.new(mth.outputs[0],lt.inputs[0])
    L.new(lt.outputs[0],bump.inputs['Height']); L.new(bump.outputs['Normal'],b.inputs['Normal'])
    return m
def tiles(glow=0.0):
    m,nt,b=nodes_mat('tiles%.1f'%glow); N=nt.nodes; L=nt.links
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(2.6,2.6,2.6)
    L.new(tc.outputs['Object'],mp.inputs['Vector'])
    vor=N.new('ShaderNodeTexVoronoi'); vor.feature='DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value=1.0
    L.new(mp.outputs['Vector'],vor.inputs['Vector'])
    vc=N.new('ShaderNodeTexVoronoi'); vc.inputs['Scale'].default_value=1.0; L.new(mp.outputs['Vector'],vc.inputs['Vector'])
    gap=N.new('ShaderNodeMath'); gap.operation='LESS_THAN'; gap.inputs[1].default_value=0.02; L.new(vor.outputs['Distance'],gap.inputs[0])
    col=N.new('ShaderNodeMix'); col.data_type='RGBA'; col.inputs['A'].default_value=(0.018,0.018,0.02,1); col.inputs['B'].default_value=(0.12,0.12,0.12,1)
    L.new(gap.outputs[0],col.inputs['Factor'])
    hue=N.new('ShaderNodeMix'); hue.data_type='RGBA'; hue.inputs['A'].default_value=(0.012,0.012,0.014,1); hue.inputs['B'].default_value=(0.04,0.04,0.045,1)
    L.new(vc.outputs['Distance'],hue.inputs['Factor'])
    fin=N.new('ShaderNodeMix'); fin.data_type='RGBA'; L.new(gap.outputs[0],fin.inputs['Factor']); L.new(hue.outputs['Result'],fin.inputs['A']); fin.inputs['B'].default_value=(0.05,0.05,0.05,1)
    L.new(fin.outputs['Result'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=0.75
    bump=N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=0.35; L.new(gap.outputs[0],bump.inputs['Height']); L.new(bump.outputs['Normal'],b.inputs['Normal'])
    if glow>0:
        hn=N.new('ShaderNodeTexNoise'); hn.inputs['Scale'].default_value=0.08; hn.inputs['Detail'].default_value=6; L.new(tc.outputs['Object'],hn.inputs['Vector'])
        hr=N.new('ShaderNodeValToRGB'); hr.color_ramp.elements[0].position=0.3; hr.color_ramp.elements[0].color=(0.25,0.03,0.0,1); hr.color_ramp.elements[1].position=0.75; hr.color_ramp.elements[1].color=(1.0,0.42,0.08,1)
        L.new(hn.outputs['Fac'],hr.inputs['Fac'])
        gm=N.new('ShaderNodeMix'); gm.data_type='RGBA'; L.new(gap.outputs[0],gm.inputs['Factor']); L.new(hr.outputs['Color'],gm.inputs['A']); gm.inputs['B'].default_value=(1.0,0.75,0.3,1)
        L.new(gm.outputs['Result'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=glow
    return m

def lathe(name,profile,seg=96,mats=None,shield=None):
    """profile list of (r,z). shield: (mat_index) for faces facing +X within +-100deg"""
    bm=bmesh.new(); rings=[]
    for r,z in profile:
        ring=[]
        for i in range(seg):
            a=2*math.pi*i/seg; ring.append(bm.verts.new((r*math.cos(a),r*math.sin(a),z)))
        rings.append(ring)
    for j in range(len(rings)-1):
        for i in range(seg):
            f=bm.faces.new((rings[j][i],rings[j][(i+1)%seg],rings[j+1][(i+1)%seg],rings[j+1][i]))
            if shield is not None:
                a=2*math.pi*(i+0.5)/seg
                f.material_index=1 if math.cos(a)>-0.17 else 0
    me=D.meshes.new(name); bm.to_mesh(me); bm.free()
    o=D.objects.new(name,me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=True
    if mats:
        for m in mats: me.materials.append(m)
    return o

def flap(name,parent,z0,z1,w,thick,side,rot,mS,mT,taper=0.6):
    bm=bmesh.new()
    pts=[(0,0),(w,0),(w*taper,z1-z0),(0,z1-z0)]
    vs=[]
    for dy in (-thick/2,thick/2):
        vs.append([bm.verts.new((x,dy,z)) for x,z in pts])
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[1])
    for i in range(4): bm.faces.new((vs[0][i],vs[0][(i+1)%4],vs[1][(i+1)%4],vs[1][i]))
    me=D.meshes.new(name); bm.to_mesh(me); bm.free(); o=D.objects.new(name,me); bpy.context.collection.objects.link(o)
    me.materials.append(mS); me.materials.append(mT)
    for p in me.polygons:
        if p.normal.y>0.5: p.material_index=1
    b=o.modifiers.new('b','BEVEL'); b.width=0.12; b.segments=3
    o.parent=parent
    hinge=D.objects.new(name+'H',None); bpy.context.collection.objects.link(hinge); hinge.parent=parent
    a=side; hinge.location=(4.45*math.cos(a),4.45*math.sin(a),z0); hinge.rotation_euler=(0,0,a)
    o.parent=hinge; o.rotation_euler=(0,0,-math.pi/2); o.location=(0,0,0)
    hinge.rotation_euler=(0,rot,a)
    return hinge

def engine_bell(name,parent,loc,r_exit,length,mBell,mIn,glowmat=None,off=False):
    prof=[]
    n=16
    for i in range(n+1):
        t=i/n; r=0.35*r_exit+ (r_exit-0.35*r_exit)*(t**1.6); prof.append((r,-t*length))
    o=lathe(name,prof,48,[mBell]); o.parent=parent; o.location=loc
    s=o.modifiers.new('s','SOLIDIFY'); s.thickness=0.06
    inner=lathe(name+'in',[(r*0.97,z) for r,z in prof],48,[mIn]); inner.parent=parent; inner.location=loc
    inner.data.flip_normals() if hasattr(inner.data,'flip_normals') else None
    if glowmat and not off:
        bpy.ops.mesh.primitive_circle_add(radius=r_exit*0.96,vertices=48,fill_type='NGON'); c=bpy.context.object; c.parent=parent; c.location=(loc[0],loc[1],loc[2]-length+0.05)
        c.data.materials.append(glowmat)
    return o

def build_ship(name='ship',heat=0.0,engines_on=False,engine_out=None):
    mS=steel(); mT=tiles(heat)
    root=D.objects.new(name,None); bpy.context.collection.objects.link(root)
    R=4.5
    prof=[(R*0.86,0.0),(R,0.6)]+[(R,z) for z in (2,6,10,14,18,22,26,30,34,38,40)]
    nose_len=12.0
    for i in range(1,25):
        t=i/24; z=40+t*nose_len
        r=R*(max(0,1-t**1.7))**0.62
        prof.append((max(r,0.05),z))
    prof.append((0.0,40+nose_len+0.15))
    body=lathe(name+'body',prof,128,[mS,mT],shield=True); body.parent=root
    # flaps: forward (near nose) and aft; tiles on windward side (+X)
    for s in (1,-1):
        flap(name+'ff%d'%s,root,38.5,46.5,3.4,0.5,s*math.pi/2*0.98,0.0,mS,mT,0.45)
        flap(name+'af%d'%s,root,1.5,12.5,4.6,0.6,s*math.pi/2*0.98,0.0,mS,mT,0.55)
    # engines
    mBell=mat('bell',(0.5,0.47,0.45),1.0,0.42); mIn=mat('bellin',(0.08,0.05,0.04),0.6,0.5)
    mGlow=mat('flame',(0,0,0),0,1,0,(0.7,0.8,1.0),60) if engines_on else None
    eng=D.objects.new(name+'eng',None); bpy.context.collection.objects.link(eng); eng.parent=root
    k=0
    for i in range(3):
        a=2*math.pi*i/3; engine_bell(name+'sl%d'%i,eng,(1.0*math.cos(a),1.0*math.sin(a),0.2),0.65,2.2,mBell,mIn,mGlow,off=(engine_out==k)); k+=1
    for i in range(3):
        a=2*math.pi*i/3+math.pi/3; engine_bell(name+'rv%d'%i,eng,(3.0*math.cos(a),3.0*math.sin(a),0.4),1.2,3.2,mBell,mIn,mGlow,off=(engine_out==k)); k+=1
    return root

def build_booster(name='boost'):
    mS=steel(); root=D.objects.new(name,None); bpy.context.collection.objects.link(root)
    R=4.5; body=lathe(name+'body',[(R*0.9,0),(R,0.8),(R,30),(R,60),(R,71)],128,[mS]); body.parent=root
    mR=mat('ring',(0.25,0.25,0.27),1,0.4)
    ring=lathe(name+'hs',[(R,71),(R*1.0,74.5)],128,[mR]); ring.parent=root
    mG=mat('grid',(0.15,0.15,0.16),0.9,0.45)
    for i in range(3):
        a=2*math.pi*i/3; bpy.ops.mesh.primitive_cube_add(size=1); g=bpy.context.object; g.parent=root
        g.scale=(0.4,3.2,4.0); g.location=((R+0.3)*math.cos(a),(R+0.3)*math.sin(a),67); g.rotation_euler=(0,0,a); g.data.materials.append(mG)
        w=g.modifiers.new('w','WIREFRAME'); w.thickness=0.08
        bpy.ops.object.modifier_add(type='SUBSURF') if False else None
    return root

def world_space(st=0.0):
    w=D.worlds.new('W'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs['Color'].default_value=(0,0,0,1); bg.inputs['Strength'].default_value=st
def sun(rot,strength=4.0,color=(1,0.97,0.92),angle=0.01):
    l=D.lights.new('sun','SUN'); l.energy=strength; l.color=color; l.angle=angle
    o=D.objects.new('sun',l); bpy.context.collection.objects.link(o); o.rotation_euler=rot; return o
def area(name,loc,target,size,power,color=(1,1,1)):
    l=D.lights.new(name,'AREA'); l.size=size; l.energy=power; l.color=color
    o=D.objects.new(name,l); bpy.context.collection.objects.link(o); o.location=loc
    d=Vector(target)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); return o
def camera(loc,target,lens=40,fstop=None,focus=None,clip=(0.5,1e8)):
    c=D.cameras.new('cam'); c.lens=lens; c.sensor_width=36; c.clip_start,c.clip_end=clip
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or (Vector(target)-Vector(loc)).length
    o=D.objects.new('cam',c); bpy.context.collection.objects.link(o); o.location=loc
    d=Vector(target)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); sc.camera=o; return o
def earth(radius=6371000.0,loc=(0,0,-6371000.0-270000.0),rotz=0.0,night=False):
    m,nt,b=nodes_mat('earth'); N=nt.nodes; L=nt.links
    tex=N.new('ShaderNodeTexImage'); tex.image=D.images.load(SRC+'earth.jpg'); L.new(tex.outputs['Color'],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=0.6; b.inputs['Specular IOR Level'].default_value=0.3
    if night and os.path.exists(SRC+'night.jpg'):
        nx=N.new('ShaderNodeTexImage'); nx.image=D.images.load(SRC+'night.jpg'); L.new(nx.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=0.6
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius,segments=256,ring_count=128,location=loc); e=bpy.context.object; bpy.ops.object.shade_smooth(); e.data.materials.append(m)
    e.rotation_euler=(0,0,rotz)
    # atmosphere shell
    am,ant,ab=nodes_mat('atmo'); AN=ant.nodes; AL=ant.links
    out=AN['Material Output']; AN.remove(ab)
    lw=AN.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=0.25
    em=AN.new('ShaderNodeEmission'); em.inputs['Color'].default_value=(0.25,0.55,1.0,1); em.inputs['Strength'].default_value=3.0
    tr=AN.new('ShaderNodeBsdfTransparent'); mix=AN.new('ShaderNodeMixShader')
    pw=AN.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=4.0; AL.new(lw.outputs['Facing'],pw.inputs[0])
    AL.new(pw.outputs[0],mix.inputs['Fac']); AL.new(tr.outputs[0],mix.inputs[1]); AL.new(em.outputs[0],mix.inputs[2]); AL.new(mix.outputs[0],out.inputs['Surface'])
    am.blend_method='BLEND' if hasattr(am,'blend_method') else None
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius*1.005,segments=256,ring_count=128,location=loc); a=bpy.context.object; bpy.ops.object.shade_smooth(); a.data.materials.append(am)
    # clouds
    cm,cnt,cb=nodes_mat('clouds'); CN=cnt.nodes; CL=cnt.links; cout=CN['Material Output']; CN.remove(cb)
    tcn=CN.new('ShaderNodeTexCoord'); n1=CN.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=260.0; n1.inputs['Detail'].default_value=15; n1.inputs['Roughness'].default_value=0.68; n1.inputs['Distortion'].default_value=0.6
    CL.new(tcn.outputs['Generated'],n1.inputs['Vector'])
    cr=CN.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=0.5; cr.color_ramp.elements[0].color=(0,0,0,1); cr.color_ramp.elements[1].position=0.72; cr.color_ramp.elements[1].color=(1,1,1,1)
    CL.new(n1.outputs['Fac'],cr.inputs['Fac'])
    dif=CN.new('ShaderNodeBsdfDiffuse'); dif.inputs['Color'].default_value=(1,1,1,1); trc=CN.new('ShaderNodeBsdfTransparent'); mc=CN.new('ShaderNodeMixShader')
    CL.new(cr.outputs['Color'],mc.inputs['Fac']); CL.new(trc.outputs[0],mc.inputs[1]); CL.new(dif.outputs[0],mc.inputs[2]); CL.new(mc.outputs[0],cout.inputs['Surface'])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius*1.0015,segments=256,ring_count=128,location=loc); c=bpy.context.object; bpy.ops.object.shade_smooth(); c.data.materials.append(cm)
    return e
def save(path,fmt='PNG',alpha=False):
    sc.render.film_transparent=alpha
    sc.render.filepath=path; sc.render.image_settings.file_format=fmt
    if fmt=='PNG': sc.render.image_settings.color_mode='RGBA' if alpha else 'RGB'
    if fmt=='JPEG': sc.render.image_settings.quality=93
    bpy.ops.render.render(write_still=True)

exec(open('/home/claude/starship/b3d/shots.py').read())
