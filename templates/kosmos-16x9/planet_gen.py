import bpy, math, sys
from mathutils import Vector

import json, os
CFG=json.loads(os.environ.get('CFG','{}'))
OUT = sys.argv[-1] if sys.argv[-1].endswith('.png') else '/home/claude/space3d/planet.png'
def C(k,d): return CFG.get(k,d)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
import os
sc.cycles.samples = int(os.environ.get('SPP','96'))
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = C('w',1920), C('h',1080)
sc.render.resolution_percentage = int(os.environ.get('PCT','100'))
sc.render.film_transparent = C('transparent',False)
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'Medium High Contrast'
sc.view_settings.exposure = 0.0

def node(nt, t, loc=(0, 0), **kw):
    n = nt.nodes.new(t); n.location = loc
    for k, v in kw.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n

# ---------- world: deep space + stars + faint nebula ----------
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
out = node(nt, 'ShaderNodeOutputWorld', (900, 0))
tc = node(nt, 'ShaderNodeTexCoord', (-900, 0))
vor = node(nt, 'ShaderNodeTexVoronoi', (-650, 150)); vor.inputs['Scale'].default_value = 520
ramp = node(nt, 'ShaderNodeValToRGB', (-420, 150))
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (6, 6, 6, 1)
ramp.color_ramp.elements[1].position = 0.035; ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
nz = node(nt, 'ShaderNodeTexNoise', (-650, -150)); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 8
nramp = node(nt, 'ShaderNodeValToRGB', (-420, -150))
nramp.color_ramp.elements[0].position = 0.45; nramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1)
nramp.color_ramp.elements[1].position = 0.75; nramp.color_ramp.elements[1].color = (0.018, 0.01, 0.045, 1)
add = node(nt, 'ShaderNodeMix', (-150, 0)); add.data_type = 'RGBA'; add.blend_type = 'ADD'; add.inputs['Factor'].default_value = 1.0
bg = node(nt, 'ShaderNodeBackground', (150, 0)); bg.inputs['Strength'].default_value = 0.5
L = nt.links
L.new(tc.outputs['Generated'], vor.inputs['Vector']); L.new(vor.outputs['Distance'], ramp.inputs['Fac'])
L.new(tc.outputs['Generated'], nz.inputs['Vector']); L.new(nz.outputs['Fac'], nramp.inputs['Fac'])
L.new(nramp.outputs['Color'], add.inputs[6]); L.new(ramp.outputs['Color'], add.inputs[7])
L.new(add.outputs[2], bg.inputs['Color']); L.new(bg.outputs[0], out.inputs['Surface'])

# ---------- planet: cobalt-blue hot Jupiter with storm bands ----------
bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=1.0, location=(0, 0, 0))
pl = bpy.context.object; bpy.ops.object.shade_smooth()
pl.rotation_euler = (math.radians(18), math.radians(-12), math.radians(25))
m = bpy.data.materials.new('Planet'); m.use_nodes = True; pt = m.node_tree; pt.nodes.clear()
po = node(pt, 'ShaderNodeOutputMaterial', (1100, 0))
bsdf = node(pt, 'ShaderNodeBsdfPrincipled', (800, 0)); bsdf.inputs['Roughness'].default_value = 0.45
ptc = node(pt, 'ShaderNodeTexCoord', (-1100, 0))
sep = node(pt, 'ShaderNodeSeparateXYZ', (-880, 120))
warp = node(pt, 'ShaderNodeTexNoise', (-880, -150)); warp.inputs['Scale'].default_value = 3.0; warp.inputs['Detail'].default_value = 12; warp.inputs['Roughness'].default_value = 0.65
mul = node(pt, 'ShaderNodeMath', (-660, -150)); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = C('warp',0.16)
addz = node(pt, 'ShaderNodeMath', (-460, 60)); addz.operation = 'ADD'
wave = node(pt, 'ShaderNodeTexWave', (-260, 60)); wave.wave_type = 'BANDS'; wave.bands_direction = 'Z'
wave.inputs['Scale'].default_value = C('wscale',3.0); wave.inputs['Distortion'].default_value = C('wdist',3.2); wave.inputs['Detail'].default_value = 14; wave.inputs['Detail Scale'].default_value = 3.2; wave.inputs['Detail Roughness'].default_value = 0.62
comb = node(pt, 'ShaderNodeCombineXYZ', (-460, 260))
cr = node(pt, 'ShaderNodeValToRGB', (0, 60))
cols = [tuple([c[0],tuple(c[1])]) for c in C('cols',[(0.0, (0.002, 0.01, 0.12, 1)), (0.28, (0.005, 0.05, 0.45, 1)), (0.5, (0.01, 0.22, 0.95, 1)), (0.66, (0.05, 0.55, 1.0, 1)), (0.8, (0.6, 0.88, 1.0, 1)), (1.0, (0.95, 0.99, 1.0, 1))])]
cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = cols[0]
cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = cols[-1]
for p, c in cols[1:-1]:
    e = cr.color_ramp.elements.new(p); e.color = c
# storm spots
spot = node(pt, 'ShaderNodeTexVoronoi', (-260, -260)); spot.inputs['Scale'].default_value = 4.0
sramp = node(pt, 'ShaderNodeValToRGB', (0, -260))
sramp.color_ramp.elements[0].position = 0.0; sramp.color_ramp.elements[0].color = (6, 6, 6, 1)
sramp.color_ramp.elements[1].position = C('spots',0.12); sramp.color_ramp.elements[1].color = (0, 0, 0, 1)
smix = node(pt, 'ShaderNodeMix', (400, 0)); smix.data_type = 'RGBA'; smix.blend_type = 'SCREEN'
smix.inputs[7].default_value = (0.5, 0.75, 1.0, 1)
smul = node(pt, 'ShaderNodeMath', (250, -260)); smul.operation = 'MULTIPLY'; smul.inputs[1].default_value = 0.35
bump = node(pt, 'ShaderNodeBump', (500, -300)); bump.inputs['Strength'].default_value = C('bump',0.35)
pl_ = pt.links
pl_.new(ptc.outputs['Object'], sep.inputs[0]); pl_.new(ptc.outputs['Object'], warp.inputs['Vector'])
pl_.new(warp.outputs['Fac'], mul.inputs[0]); pl_.new(sep.outputs['Z'], addz.inputs[0]); pl_.new(mul.outputs[0], addz.inputs[1])
pl_.new(sep.outputs['X'], comb.inputs['X']); pl_.new(sep.outputs['Y'], comb.inputs['Y']); pl_.new(addz.outputs[0], comb.inputs['Z'])
pl_.new(comb.outputs[0], wave.inputs['Vector'])
w2 = node(pt, 'ShaderNodeTexWave', (-260, 300)); w2.wave_type = 'BANDS'; w2.bands_direction = 'Z'
w2.inputs['Scale'].default_value = C('w2scale',11.0); w2.inputs['Distortion'].default_value = 2.2; w2.inputs['Detail'].default_value = 8; w2.inputs['Detail Scale'].default_value = 1.5
pl_.new(comb.outputs[0], w2.inputs['Vector'])
mA = node(pt, 'ShaderNodeMath', (-80, 200)); mA.operation = 'MULTIPLY'; mA.inputs[1].default_value = 0.72
mB = node(pt, 'ShaderNodeMath', (-80, 350)); mB.operation = 'MULTIPLY'; mB.inputs[1].default_value = 0.28
mS = node(pt, 'ShaderNodeMath', (60, 260)); mS.operation = 'ADD'
pl_.new(wave.outputs['Fac'], mA.inputs[0]); pl_.new(w2.outputs['Fac'], mB.inputs[0]); pl_.new(mA.outputs[0], mS.inputs[0]); pl_.new(mB.outputs[0], mS.inputs[1])
pl_.new(mS.outputs[0], cr.inputs['Fac'])
pl_.new(ptc.outputs['Object'], spot.inputs['Vector']); pl_.new(spot.outputs['Distance'], sramp.inputs['Fac'])
pl_.new(sramp.outputs['Color'], smul.inputs[0]); pl_.new(smul.outputs[0], smix.inputs['Factor'])
pl_.new(cr.outputs['Color'], smix.inputs[6]); pl_.new(smix.outputs[2], bsdf.inputs['Base Color'])
pl_.new(wave.outputs['Fac'], bump.inputs['Height']); pl_.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
lw2 = node(pt, 'ShaderNodeLayerWeight', (300, 300)); lw2.inputs['Blend'].default_value = 0.5
pw2 = node(pt, 'ShaderNodeMath', (450, 300)); pw2.operation = 'POWER'; pw2.inputs[1].default_value = 3.0
geo2 = node(pt, 'ShaderNodeNewGeometry', (300, 500)); dt2 = node(pt, 'ShaderNodeVectorMath', (450, 500)); dt2.operation = 'DOT_PRODUCT'
DT2 = dt2
mr2 = node(pt, 'ShaderNodeMapRange', (600, 500)); mr2.inputs['From Min'].default_value = -0.25; mr2.inputs['From Max'].default_value = 0.7
mm3 = node(pt, 'ShaderNodeMath', (750, 400)); mm3.operation = 'MULTIPLY'
em2 = node(pt, 'ShaderNodeEmission', (900, 300)); em2.inputs['Color'].default_value = tuple(C('rim',(0.2, 0.6, 1.0, 1)))
ems = node(pt, 'ShaderNodeMath', (850, 450)); ems.operation = 'MULTIPLY'; ems.inputs[1].default_value = C('rimS',2.6)
addsh = node(pt, 'ShaderNodeAddShader', (1000, 0))
pl_.new(lw2.outputs['Facing'], pw2.inputs[0]); pl_.new(geo2.outputs['Normal'], dt2.inputs[0]); pl_.new(dt2.outputs['Value'], mr2.inputs['Value'])
pl_.new(pw2.outputs[0], mm3.inputs[0]); pl_.new(mr2.outputs[0], mm3.inputs[1]); pl_.new(mm3.outputs[0], ems.inputs[0]); pl_.new(ems.outputs[0], em2.inputs['Strength'])
pl_.new(bsdf.outputs[0], addsh.inputs[0]); pl_.new(em2.outputs[0], addsh.inputs[1]); pl_.new(addsh.outputs[0], po.inputs['Surface'])
pl.data.materials.append(m)

# camera first (needed for light dir)
bpy.ops.object.camera_add(location=(4.4, -4.6, 0.9)); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 50
d = Vector((0.0, 0.0, 0.0)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
STAR = cam.matrix_world @ Vector((-11.5, 5.2, -30.0))
LD = (cam.matrix_world.to_3x3() @ Vector(tuple(C('ld',(-0.85, 0.38, -0.42))))).normalized()
# ---------- atmosphere shell: fresnel rim glow ----------
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=1.045, location=(0, 0, 0))
at = bpy.context.object; bpy.ops.object.shade_smooth()
am = bpy.data.materials.new('Atmo'); am.use_nodes = True; an = am.node_tree; an.nodes.clear()
ao = node(an, 'ShaderNodeOutputMaterial', (700, 0))
lw = node(an, 'ShaderNodeLayerWeight', (-400, 0)); lw.inputs['Blend'].default_value = 0.35
pw = node(an, 'ShaderNodeMath', (-200, 0)); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.4
em = node(an, 'ShaderNodeEmission', (100, 100)); em.inputs['Color'].default_value = (0.25, 0.6, 1.0, 1); em.inputs['Strength'].default_value = 6.0
tr = node(an, 'ShaderNodeBsdfTransparent', (100, -100))
mx = node(an, 'ShaderNodeMixShader', (400, 0))
# light-side only: dot(normal, light dir)
geo = node(an, 'ShaderNodeNewGeometry', (-700, -250))
dot = node(an, 'ShaderNodeVectorMath', (-450, -250)); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = LD
mr = node(an, 'ShaderNodeMapRange', (-250, -250)); mr.inputs['From Min'].default_value = -0.35; mr.inputs['From Max'].default_value = 0.6
mm = node(an, 'ShaderNodeMath', (0, -250)); mm.operation = 'MULTIPLY'
a_ = an.links
a_.new(lw.outputs['Facing'], pw.inputs[0]); a_.new(geo.outputs['Normal'], dot.inputs[0]); a_.new(dot.outputs['Value'], mr.inputs['Value'])
a_.new(pw.outputs[0], mm.inputs[0]); a_.new(mr.outputs[0], mm.inputs[1]); a_.new(mm.outputs[0], mx.inputs[0])
a_.new(tr.outputs[0], mx.inputs[1]); a_.new(em.outputs[0], mx.inputs[2]); a_.new(mx.outputs[0], ao.inputs['Surface'])
am.blend_method = 'BLEND' if hasattr(am, 'blend_method') else None
at.data.materials.append(am); at.hide_render=True

# ---------- host star behind-left ----------
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.9, location=tuple(STAR))
st = bpy.context.object
sm = bpy.data.materials.new('Star'); sm.use_nodes = True; sn = sm.node_tree; sn.nodes.clear()
so = node(sn, 'ShaderNodeOutputMaterial', (300, 0)); se = node(sn, 'ShaderNodeEmission', (0, 0))
se.inputs['Color'].default_value = (1.0, 0.72, 0.42, 1); se.inputs['Strength'].default_value = 60
sn.links.new(se.outputs[0], so.inputs['Surface']); st.data.materials.append(sm)
st.hide_render = not C('star',True); st.visible_diffuse = False; st.visible_glossy = False; st.visible_transmission = False; st.visible_volume_scatter = False; st.visible_shadow = False

# key light from star, cool fill
bpy.ops.object.light_add(type='SUN', location=(0, 0, 0)); sun = bpy.context.object
sun.data.energy = C('sunE',2.9); sun.data.color = (1.0, 0.96, 0.92); sun.data.angle = math.radians(1.2)
sun.rotation_euler = LD.to_track_quat('Z', 'Y').to_euler()
bpy.ops.object.light_add(type='SUN', location=(0, 0, 0)); fill = bpy.context.object
fill.data.energy = 0.012; fill.data.color = (0.4, 0.55, 1.0)
fill.rotation_euler = Vector((-0.6, -0.7, -0.2)).to_track_quat('Z', 'Y').to_euler()

# moon in foreground for scale/depth
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=0.13, location=tuple(cam.matrix_world @ Vector((1.35, -0.55, -3.4)))); moon = bpy.context.object; bpy.ops.object.shade_smooth()
mm2 = bpy.data.materials.new('Moon'); mm2.use_nodes = True; mn = mm2.node_tree
mb = mn.nodes['Principled BSDF']; mb.inputs['Base Color'].default_value = (0.25, 0.23, 0.22, 1); mb.inputs['Roughness'].default_value = 0.9
mnz = mn.nodes.new('ShaderNodeTexNoise'); mnz.inputs['Scale'].default_value = 18; mbp = mn.nodes.new('ShaderNodeBump'); mbp.inputs['Strength'].default_value = 0.6
mn.links.new(mnz.outputs['Fac'], mbp.inputs['Height']); mn.links.new(mbp.outputs['Normal'], mb.inputs['Normal'])
moon.data.materials.append(mm2); moon.hide_render = True

cam.data.dof.use_dof = True; cam.data.dof.focus_object = pl; cam.data.dof.aperture_fstop = 2.0
cam.data.shift_x = C('shiftx',-0.16)
cam.data.lens = C('lens',50)
# compositor: glare bloom + slight lens distortion
sc.use_nodes = True
ct = sc.node_tree if hasattr(sc, 'node_tree') and sc.node_tree else None
if ct is None:
    ct = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ct
for n in list(ct.nodes): ct.nodes.remove(n)
rl = ct.nodes.new('CompositorNodeRLayers')
gl = ct.nodes.new('CompositorNodeGlare')
for k, v in [('glare_type', 'FOG_GLOW'), ('quality', 'HIGH')]:
    try: setattr(gl, k, v)
    except Exception: pass
for name, v in [('Threshold', 0.8), ('Size', 0.8), ('Strength', 0.6), ('Type', 'Fog Glow')]:
    if name in gl.inputs:
        try: gl.inputs[name].default_value = v
        except Exception: pass
try:
    co = ct.nodes.new('CompositorNodeComposite')
    ct.links.new(rl.outputs['Image'], gl.inputs['Image']); ct.links.new(gl.outputs['Image'], co.inputs['Image'])
except Exception:
    go = ct.nodes.new('NodeGroupOutput'); ct.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    ct.links.new(rl.outputs['Image'], gl.inputs['Image']); ct.links.new(gl.outputs['Image'], go.inputs[0])

DT2.inputs[1].default_value = LD
print('LD',LD,'SUNROT',sun.rotation_euler, 'sunZ', (sun.matrix_world.to_3x3()@Vector((0,0,1))))
print('camdir', (Vector((0,0,0))-cam.location).normalized())
# dayside self-emission (lava / hot)
if C('hot',0)>0:
    hg=node(pt,'ShaderNodeEmission',(1100,-300)); hg.inputs['Color'].default_value=tuple(C('hotcol',(1,0.25,0.05,1)))
    hm=node(pt,'ShaderNodeMath',(950,-300)); hm.operation='MULTIPLY'; hm.inputs[1].default_value=C('hot',0)
    hr=node(pt,'ShaderNodeMapRange',(800,-300)); hr.inputs['From Min'].default_value=-0.1; hr.inputs['From Max'].default_value=0.5
    hm2=node(pt,'ShaderNodeMath',(880,-420)); hm2.operation='MULTIPLY'
    pl_.new(DT2.outputs['Value'],hr.inputs['Value']); pl_.new(hr.outputs[0],hm2.inputs[0]); pl_.new(wave.outputs['Fac'],hm2.inputs[1])
    pl_.new(hm2.outputs[0],hm.inputs[0]); pl_.new(hm.outputs[0],hg.inputs['Strength'])
    a2=node(pt,'ShaderNodeAddShader',(1250,0)); old=[l for l in pt.links if l.to_node==po]; 
    src=old[0].from_socket; pt.links.remove(old[0]); pt.links.new(src,a2.inputs[0]); pt.links.new(hg.outputs[0],a2.inputs[1]); pt.links.new(a2.outputs[0],po.inputs['Surface'])
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('DONE', OUT)
