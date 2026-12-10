import bpy, math, os, json, random
import xml.etree.ElementTree as ET
from mathutils import Vector, Euler, Matrix
SHOT=os.environ.get('SHOT','test'); SPP=int(os.environ.get('SPP','48')); PCT=int(os.environ.get('PCT','100'))
OUT=os.environ.get('OUT','/home/claude/robot/b3d/out'); F0=int(os.environ.get('F0','1')); F1=int(os.environ.get('F1','1'))
DESC='/home/claude/robot/b3d/ur/robots/g1_description/'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'
sc.cycles.samples=SPP; sc.cycles.use_denoising=True
sc.cycles.max_bounces=6; sc.cycles.glossy_bounces=3; sc.cycles.transmission_bounces=1; sc.cycles.volume_bounces=0; sc.cycles.diffuse_bounces=3
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=PCT
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'
sc.render.fps=30; D=bpy.data

def mat(name,base,metal=0.0,rough=0.35,coat=0.0,emit=None,estr=0.0):
    m=D.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*base,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=0.06
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=estr
    return m
def setmat(o,m): o.data.materials.clear(); o.data.materials.append(m)

MESH={}
def load_mesh(fn):
    if fn in MESH: return MESH[fn]
    bpy.ops.wm.stl_import(filepath=DESC+fn)
    o=bpy.context.object; me=o.data; me.name=fn
    for p in me.polygons: p.use_smooth=True
    try: me.set_sharp_from_angle(angle=math.radians(35))
    except Exception: pass
    D.objects.remove(o); MESH[fn]=me; return me

URDF=ET.parse(DESC+'g1_29dof_rev_1_0.urdf').getroot()
LINKS={l.get('name'):l for l in URDF.findall('link')}
JOINTS=URDF.findall('joint')
def fl(s): return [float(x) for x in s.split()]

def build_g1(P,loc=(0,0,0),yaw=0.0,white=(0.82,0.84,0.86),dark=(0.03,0.032,0.036),glove=(0.7,0.02,0.04),gloves=True,scale=1.0):
    mW=mat(P+'w',white,0.0,0.28,0.7); mD=mat(P+'d',dark,0.35,0.42,0.2); mG=mat(P+'g',glove,0.0,0.3,0.6); mT=mat(P+'t',(0.9,0.9,0.9),0,0.45,0.2)
    mE=mat(P+'e',(0,0,0),0,0.3,0,(0.15,0.8,1.0),25)
    root=D.objects.new(P+'root',None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler=(0,0,yaw); root.scale=(scale,)*3
    base=D.objects.new(P+'base',None); bpy.context.collection.objects.link(base); base.parent=root; base.location=(0,0,0.793)
    node={'pelvis':base}; J={}
    def add_visual(lname,parent):
        if lname=='logo_link': return
        l=LINKS[lname]
        for v in l.findall('visual'):
            g=v.find('geometry/mesh')
            if g is None: continue
            me=load_mesh(g.get('filename'))
            o=D.objects.new(P+lname,me); bpy.context.collection.objects.link(o); o.parent=parent
            mn=v.find('material').get('name') if v.find('material') is not None else 'white'
            o.data.materials.clear() if False else None
            o.material_slots  # noop
            o.active_material=None
            o.data=me
            mod_m = mD if mn=='dark' else mW
            if len(me.materials)==0: me.materials.append(None)
            o.material_slots[0].link='OBJECT'; o.material_slots[0].material=mod_m
    add_visual('pelvis',base)
    pending=list(JOINTS)
    while pending:
        rest=[]
        for j in pending:
            par=j.find('parent').get('link'); ch=j.find('child').get('link')
            if par not in node: rest.append(j); continue
            o=j.find('origin'); xyz=fl(o.get('xyz')) if o is not None else [0,0,0]; rpy=fl(o.get('rpy','0 0 0')) if o is not None else [0,0,0]
            fr=D.objects.new(P+'F_'+j.get('name'),None); bpy.context.collection.objects.link(fr); fr.parent=node[par]
            fr.location=xyz; fr.rotation_mode='XYZ'; fr.rotation_euler=Euler(rpy,'XYZ')
            jt=D.objects.new(P+'J_'+j.get('name'),None); bpy.context.collection.objects.link(jt); jt.parent=fr; jt.rotation_mode='XYZ'
            ax=j.find('axis'); J[j.get('name')]=(jt,fl(ax.get('xyz')) if ax is not None else [0,0,0])
            node[ch]=jt; add_visual(ch,jt)
        if len(rest)==len(pending): break
        pending=rest
    if gloves:
        for s in ('left','right'):
            h=node[s+'_rubber_hand']
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=48,ring_count=24); g=bpy.context.object; g.name=P+s+'glove'; g.parent=h
            g.location=(0.055,0,0); g.scale=(0.085,0.068,0.072); setmat(g,mG); bpy.ops.object.shade_smooth()
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=32,ring_count=16); t=bpy.context.object; t.parent=h
            t.location=(0.04,0,(0.045 if s=='left' else -0.045)*0+0.0); t.location=(0.035,(0.045 if s=='left' else -0.045),-0.02); t.scale=(0.05,0.03,0.035); setmat(t,mG); bpy.ops.object.shade_smooth()
            bpy.ops.mesh.primitive_cylinder_add(radius=1,depth=1,vertices=40); c=bpy.context.object; c.parent=h; c.rotation_euler=(0,math.pi/2,0)
            c.location=(-0.03,0,0); c.scale=(0.05,0.05,0.05); setmat(c,mT); bpy.ops.object.shade_smooth()
    J['_root']=root; J['_base']=base; J['_node']=node
    return J

# pose helper: angles by short names
SHORT={'lhp':'left_hip_pitch_joint','lhr':'left_hip_roll_joint','lhy':'left_hip_yaw_joint','lk':'left_knee_joint','lap':'left_ankle_pitch_joint','lar':'left_ankle_roll_joint',
 'rhp':'right_hip_pitch_joint','rhr':'right_hip_roll_joint','rhy':'right_hip_yaw_joint','rk':'right_knee_joint','rap':'right_ankle_pitch_joint','rar':'right_ankle_roll_joint',
 'wy':'waist_yaw_joint','wr':'waist_roll_joint','wp':'waist_pitch_joint',
 'lsp':'left_shoulder_pitch_joint','lsr':'left_shoulder_roll_joint','lsy':'left_shoulder_yaw_joint','le':'left_elbow_joint','lwr':'left_wrist_roll_joint','lwp':'left_wrist_pitch_joint',
 'rsp':'right_shoulder_pitch_joint','rsr':'right_shoulder_roll_joint','rsy':'right_shoulder_yaw_joint','re':'right_elbow_joint','rwr':'right_wrist_roll_joint','rwp':'right_wrist_pitch_joint'}
def pose(J,p,fr=None):
    for k,n in SHORT.items():
        jt,ax=J[n]; a=p.get(k,0.0)
        jt.rotation_euler=(ax[0]*a,ax[1]*a,ax[2]*a)
        if fr is not None: jt.keyframe_insert('rotation_euler',frame=fr)
    b=J['_base']; b.location=(p.get('x',0),p.get('y',0),0.793+p.get('z',0)); b.rotation_euler=(p.get('rx',0),p.get('ry',0),p.get('rz',0))
    if fr is not None: b.keyframe_insert('location',frame=fr); b.keyframe_insert('rotation_euler',frame=fr)
def lerpP(a,b,k): return {key:a.get(key,0)+(b.get(key,0)-a.get(key,0))*k for key in set(a)|set(b)}

LEGS_G={'lhp':-0.42,'lk':0.78,'lap':-0.38,'rhp':-0.3,'rk':0.7,'rap':-0.42,'lhr':0.06,'rhr':-0.06,'z':-0.055}
P_={}
P_['stand']={'lsp':0.1,'lsr':0.15,'le':1.2,'rsp':0.1,'rsr':-0.15,'re':1.2,'lhp':-0.1,'lk':0.2,'lap':-0.1,'rhp':-0.1,'rk':0.2,'rap':-0.1,'z':-0.01}
P_['guard']=dict(LEGS_G,**{'lsp':-0.55,'lsr':0.1,'lsy':-0.2,'le':-0.75,'rsp':-0.55,'rsr':-0.1,'rsy':0.2,'re':-0.75,'wp':0.12,'lwp':0.3,'rwp':0.3})
P_['punchR']=dict(LEGS_G,**{'lsp':-0.6,'lsr':0.12,'lsy':-0.2,'le':-0.8,'rsp':-1.42,'rsr':0.08,'rsy':0.1,'re':1.38,'wy':0.35,'wp':0.18,'lhp':-0.55,'lk':0.85,'rhp':-0.1,'rk':0.45,'rap':-0.3})
P_['kickR']={'lsp':-0.8,'lsr':0.35,'le':-0.6,'rsp':0.5,'rsr':-0.4,'re':0.2,'wp':-0.2,'wy':-0.2,'lhp':-0.15,'lk':0.35,'lap':-0.2,'rhp':-1.5,'rk':0.15,'rap':0.3,'rhr':-0.1,'z':-0.03,'ry':-0.08}
P_['hit']=dict(LEGS_G,**{'lsp':-0.2,'lsr':0.5,'le':-0.3,'rsp':-0.1,'rsr':-0.6,'re':-0.2,'wp':-0.3,'wr':0.15,'wy':-0.25,'ry':-0.1,'z':-0.04})
P_['down']={'lsp':-1.0,'lsr':0.9,'le':0.5,'rsp':-0.6,'rsr':-1.1,'re':0.8,'wp':0.1,'lhp':-0.6,'lk':0.9,'rhp':-0.2,'rk':0.3,'ry':-1.45,'z':-0.66,'x':0.05}
P_['sit']={'lsp':0.4,'lsr':0.5,'le':0.6,'rsp':0.3,'rsr':-0.5,'re':0.7,'wp':0.4,'lhp':-1.6,'lk':1.9,'lap':-0.3,'rhp':-1.0,'rk':0.6,'ry':-0.5,'z':-0.5,'x':-0.25}
P_['kneel']={'lsp':-0.4,'lsr':0.3,'le':-0.4,'rsp':-0.3,'rsr':-0.4,'re':0.4,'wp':0.3,'lhp':-1.3,'lk':1.4,'lap':-0.1,'rhp':0.1,'rk':1.9,'rap':0.6,'z':-0.33,'x':-0.1}
P_['run']={'lsp':-0.9,'lsr':0.12,'le':-0.9,'rsp':0.6,'rsr':-0.12,'re':-0.2,'wp':0.25,'wy':0.15,'lhp':-1.1,'lk':0.9,'lap':-0.1,'rhp':0.45,'rk':1.2,'rap':0.4,'z':-0.05,'ry':0.12}

# ---------- environment ----------
def world(col=(0.006,0.008,0.014),st=1.0):
    w=D.worlds.new('W'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs['Color'].default_value=(*col,1); bg.inputs['Strength'].default_value=st
def area(name,loc,target,size,power,color=(1,1,1),spread=None,shape='SQUARE',sy=None):
    l=D.lights.new(name,'AREA'); l.size=size; l.energy=power; l.color=color; l.shape=shape
    if sy: l.size_y=sy
    if spread: l.spread=spread
    o=D.objects.new(name,l); bpy.context.collection.objects.link(o); o.location=loc
    d=Vector(target)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); return o
def spot(name,loc,target,power,color=(1,1,1),angle=0.6,blend=0.4,size=0.25):
    l=D.lights.new(name,'SPOT'); l.energy=power; l.color=color; l.spot_size=angle; l.spot_blend=blend; l.shadow_soft_size=size
    o=D.objects.new(name,l); bpy.context.collection.objects.link(o); o.location=loc
    d=Vector(target)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); return o
def ring(size=4.8):
    canvas=mat('canvas',(0.025,0.045,0.1),0,0.55); apron=mat('apron',(0.015,0.015,0.02),0,0.5)
    chrome=mat('chrome',(0.85,0.85,0.88),1,0.15); pad=mat('pad',(0.55,0.02,0.04),0,0.35,0.5); padb=mat('padb',(0.02,0.12,0.6),0,0.35,0.5)
    bpy.ops.mesh.primitive_cube_add(size=1); m=bpy.context.object; m.scale=(size,size,1.0); m.location=(0,0,-0.5); setmat(m,canvas)
    bev=m.modifiers.new('b','BEVEL'); bev.width=0.04; bev.segments=3
    h=size/2-0.1
    for i,(x,y) in enumerate(((h,h),(-h,h),(h,-h),(-h,-h))):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.045,depth=1.5,vertices=32); p=bpy.context.object; p.location=(x,y,0.75); setmat(p,chrome); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_cube_add(size=1); q=bpy.context.object; q.scale=(0.17,0.17,1.2); q.location=(x,y,0.65); setmat(q,pad if (x*y>0) else padb)
        b=q.modifiers.new('b','BEVEL'); b.width=0.04; b.segments=4; bpy.ops.object.shade_smooth()
    cols=[(0.85,0.03,0.06),(0.92,0.92,0.92),(0.04,0.2,0.9)]
    for k,hgt in enumerate((0.5,0.88,1.26)):
        rm=mat('rope%d'%k,cols[k],0,0.4,0.6)
        for (x1,y1,x2,y2) in ((h,h,-h,h),(h,-h,-h,-h),(h,h,h,-h),(-h,h,-h,-h)):
            L=math.hypot(x2-x1,y2-y1); bpy.ops.mesh.primitive_cylinder_add(radius=0.024,depth=L,vertices=20)
            r=bpy.context.object; r.location=((x1+x2)/2,(y1+y2)/2,hgt); setmat(r,rm); bpy.ops.object.shade_smooth()
            r.rotation_euler=(math.pi/2,0,0) if x1==x2 else (0,math.pi/2,0)
def bokeh(n=160,seed=3,dist=8,ymin=0.3,ymax=7,cols=((1,.72,.4),(1,.88,.65),(.45,.8,1),(1,.35,.45))):
    random.seed(seed); ms=[mat('bk%d'%i,(0,0,0),0,1,0,c,15) for i,c in enumerate(cols)]
    for i in range(n):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(0.03,0.07),segments=8,ring_count=6)
        o=bpy.context.object; o.scale=(2.2,2.2,2.2); ang=random.uniform(-1.4,1.4); r=dist+random.uniform(0,7)
        o.location=(math.sin(ang)*r,math.cos(ang)*r,random.uniform(ymin,ymax)); setmat(o,random.choice(ms))
def camera(loc,target,lens=40,fstop=2.0,focus=None):
    c=D.cameras.new('cam'); c.lens=lens; c.sensor_width=36
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or (Vector(target)-Vector(loc)).length
    o=D.objects.new('cam',c); bpy.context.collection.objects.link(o); o.location=loc
    d=Vector(target)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); sc.camera=o; return o
def arena_lights(x0=0,k=1.0):
    spot('key',(x0-2.0,-3.6,5.5),(x0,0,0.9),2600*k,(1,.95,.9),0.75,0.6,0.5)
    spot('rimL',(x0-3.4,3.2,3.6),(x0,0,1.0),2600*k,(.25,.65,1),0.6,0.5)
    spot('rimR',(x0+3.4,2.8,3.8),(x0,0,1.0),2600*k,(1,.3,.4),0.6,0.5)
    area('top',(x0,0,5.0),(x0,0,0),2.5,450*k)
def save(path,fmt='JPEG'):
    sc.render.filepath=path; sc.render.image_settings.file_format=fmt
    if fmt=='JPEG': sc.render.image_settings.quality=94
    bpy.ops.render.render(write_still=True)

os.makedirs(OUT,exist_ok=True)
world()
exec(open('/home/claude/robot/b3d/shots.py').read())
