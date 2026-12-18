import bpy, bmesh, math, os, sys, json, shapefile
from mathutils import Vector
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
SPEC = os.environ['SPEC']; SCR = '/tmp/claude-0/-home-user-uzon/ebeb70db-ae98-5165-9f58-6266d2a6aafe/scratchpad'
ns = {}
for f in ('mk2_run2.py', 'mk2_run3.py'):
    src = open(f'{SCR}/{f}').read(); src = '\n'.join(l for l in src.split('\n') if not l.startswith('build('))
    exec(src.replace("from mk2 import build", "build=None").replace("sys.path.insert(0, '.')", ""), ns)
sp = ns[SPEC]; main = sp['main']
STARTS = json.loads(os.environ['STARTS']); TOTAL = float(os.environ['TOTAL']); FPS = 24
FR = int(TOTAL * FPS) + 1
RX, RY = int(os.environ.get('RX', 720)), int(os.environ.get('RY', 1280))
SAMPLES = int(os.environ.get('SAMPLES', 6))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = RX, RY; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = FR
sc.render.image_settings.file_format = 'PNG'; sc.render.use_persistent_data = True
cx, cy = sp['center']; COS0 = math.cos(math.radians(cy))
def xy(lon, lat): return ((lon - cx) * COS0, lat - cy)
lo0, lo1, la0, la1 = sp['ct']
# ---- satellite ground
bm = Image.open('/tmp/sat/bmng.jpg'); BW, BH = bm.size
G0, G1, H0, H1 = lo0 - 16, lo1 + 16, la0 - 10, min(la1 + 22, 80)
box = (int((G0 + 180) / 360 * BW), int((90 - H1) / 180 * BH), int((G1 + 180) / 360 * BW), int((90 - H0) / 180 * BH))
tex = bm.crop(box); k_ = 4096 / tex.size[0]
if k_ < 1: tex = tex.resize((4096, int(tex.size[1] * k_)))
tex.save(f'/tmp/b3d/sat_{SPEC}.png'); del bm
X0, X1 = xy(G0, 0)[0], xy(G1, 0)[0]; Y0, Y1 = H0 - cy, H1 - cy; GW, GH = X1 - X0, Y1 - Y0
def flagcol(iso):
    im = Image.open(f'/tmp/b3d/flags/{iso}.png').convert('RGB').resize((6, 4)); px = list(im.getdata())
    # most saturated mean
    best = max(px, key=lambda p: max(p) - min(p) if (max(p) - min(p)) > 30 else -1)
    return tuple((c / 255) ** 2.2 for c in best)
def bbmap(nt, geo, bb):
    mp = nt.nodes.new('ShaderNodeMapping'); w_, h_ = bb[1] - bb[0], bb[3] - bb[2]
    mp.inputs['Location'].default_value = (-bb[0] / w_, -bb[2] / h_, 0); mp.inputs['Scale'].default_value = (1 / w_, 1 / h_, 1)
    nt.links.new(geo.outputs['Position'], mp.inputs['Vector']); return mp
def top_mat(name, own=None, ownbb=None, f_own=0.0, f_main=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.8
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    mp = bbmap(nt, geo, (X0, X1, Y0, Y1))
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(f'/tmp/b3d/sat_{SPEC}.png'); im.extension = 'EXTEND'; nt.links.new(mp.outputs['Vector'], im.inputs['Vector'])
    cur = im.outputs['Color']; mixes = {}
    for key, iso, bb, f in (('own', own, ownbb, f_own), ('main', main, UBW, f_main)):
        if iso is None: continue
        mpf = bbmap(nt, geo, bb); fi = nt.nodes.new('ShaderNodeTexImage'); fi.image = bpy.data.images.load(f'/tmp/b3d/flags/{iso}.png'); fi.extension = 'EXTEND'
        nt.links.new(mpf.outputs['Vector'], fi.inputs['Vector'])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = f; nt.links.new(cur, mx.inputs[6]); nt.links.new(fi.outputs['Color'], mx.inputs[7]); cur = mx.outputs[2]; mixes[key] = mx
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Normal'], sep.inputs['Vector'])
    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; nt.links.new(sep.outputs['Z'], gt.inputs[0]); gt.inputs[1].default_value = 0.6
    sm = nt.nodes.new('ShaderNodeMix'); sm.data_type = 'RGBA'; sm.inputs[6].default_value = (0.03, 0.03, 0.04, 1)
    nt.links.new(gt.outputs[0], sm.inputs[0]); nt.links.new(cur, sm.inputs[7])
    nt.links.new(sm.outputs[2], bsdf.inputs['Base Color']); nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m, mixes
ub = sp['ub']; UBW = (xy(ub[0], 0)[0], xy(ub[1], 0)[0], ub[2] - cy, ub[3] - cy)
# ground
bpy.ops.mesh.primitive_plane_add(size=1, location=((X0 + X1) / 2, (Y0 + Y1) / 2, 0)); g = bpy.context.object; g.scale = (GW, GH, 1)
gm, _ = top_mat('ground'); g.data.materials.append(gm)
# countries
rd = shapefile.Reader('/tmp/ne_data/wheel/geopandas/datasets/naturalearth_lowres/naturalearth_lowres.shp')
main = sp['main']; vict = sp['order']; allp = sp['players']
cols = {i: flagcol(i) for i in allp}
terr = {}
def extrude(name, pts, h):
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    b = bmesh.new(); vs = [b.verts.new((x, y, 0)) for x, y in pts]
    try: f = b.faces.new(vs)
    except Exception: b.free(); bpy.data.objects.remove(ob); return None
    r = bmesh.ops.extrude_face_region(b, geom=[f]); vv = [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(b, vec=(0, 0, h), verts=vv); bmesh.ops.recalc_face_normals(b, faces=list(b.faces)); b.to_mesh(me); b.free(); return ob
for sr in rd.shapeRecords():
    rec = sr.record.as_dict(); iso = rec.get('ISO_A3') or rec.get('iso_a3'); nm = rec.get('NAME') or rec.get('name')
    if nm == 'Kosovo': iso = 'SRB'
    if nm == 'France': iso = 'FRA'
    if iso not in allp: continue
    shp = sr.shape; parts = list(shp.parts) + [len(shp.points)]
    mat = None; polys = []
    for i in range(len(parts) - 1):
        pts = [xy(*p) for p in shp.points[parts[i]:parts[i + 1]]][:-1]
        if len(pts) < 3: continue
        if not any(lo0 <= p[0] / COS0 + cx <= lo1 and la0 <= p[1] + cy <= la1 for p in pts): continue
        if iso == 'FRA' and not any(-6 < p[0] / COS0 + cx < 10 and 41 < p[1] + cy < 52 for p in pts): continue
        polys.append((i, pts))
    if not polys: continue
    xs = [p[0] for _, pp in polys for p in pp]; ys = [p[1] for _, pp in polys for p in pp]
    if iso in terr: continue
    bb = (min(xs), max(xs), min(ys), max(ys))
    mat, mxs = top_mat(iso, own=None if iso == main else iso, ownbb=bb, f_own=0.6, f_main=0.85 if iso == main else 0.0); terr[iso] = (mat, mxs, [])
    for i, pts in polys:
        ob = extrude(f'{iso}_{i}', pts, 0.02)
        if not ob: continue
        ob.data.materials.append(mat); terr[iso][2].append(ob)
        # white border line
        cu = bpy.data.curves.new(f'b{iso}{i}', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.012 * (1 + (lo1 - lo0) / 20); sp_ = cu.splines.new('POLY'); sp_.points.add(len(pts) - 1)
        for k_, (px, py) in enumerate(pts): sp_.points[k_].co = (px, py, 0.03, 1)
        sp_.use_cyclic_u = True; co = bpy.data.objects.new(f'bl{iso}{i}', cu); bpy.context.collection.objects.link(co)
        lm = bpy.data.materials.new('line'); lm.use_nodes = True; e = lm.node_tree.nodes['Principled BSDF']; e.inputs['Base Color'].default_value = (1, 1, 1, 1); e.inputs['Emission Color'].default_value = (1, 1, 1, 1); e.inputs['Emission Strength'].default_value = 1.5
        co.data.materials.append(lm); terr[iso][2].append(co)
print('territories', {k: len(v[2]) for k, v in terr.items()})
# ---- balls
def make_ball(iso, name):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, 1), segments=48, ring_count=24); b = bpy.context.object; b.name = name; bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); bs.inputs['Roughness'].default_value = 0.35
    tc = nt.nodes.new('ShaderNodeTexCoord'); sepx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sepx.inputs[0])
    cmb = nt.nodes.new('ShaderNodeCombineXYZ'); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = 0.36; mu.inputs[2].default_value = 0.34
    mv = nt.nodes.new('ShaderNodeMath'); mv.operation = 'MULTIPLY_ADD'; mv.inputs[1].default_value = 0.5; mv.inputs[2].default_value = 0.5
    nt.links.new(sepx.outputs['X'], mu.inputs[0]); nt.links.new(sepx.outputs['Z'], mv.inputs[0]); nt.links.new(mu.outputs[0], cmb.inputs['X']); nt.links.new(mv.outputs[0], cmb.inputs['Y'])
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(f'/tmp/b3d/flags/{iso}.png'); im.extension = 'EXTEND'
    nt.links.new(cmb.outputs[0], im.inputs[0]); nt.links.new(im.outputs[0], bs.inputs['Base Color']); nt.links.new(bs.outputs[0], out.inputs[0]); b.data.materials.append(m); b.rotation_euler = (math.radians(26) - math.pi / 2, 0, 0)
    def part(r, loc, col):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12); p = bpy.context.object; bpy.ops.object.shade_smooth(); p.parent = b
        mm = bpy.data.materials.new('p'); mm.use_nodes = True; mm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*col, 1); mm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.2; p.data.materials.append(mm)
    for sx in (-1, 1):
        part(0.26, (sx * 0.31, -0.84, 0.12), (1, 1, 1)); part(0.12, (sx * 0.31, -1.03, 0.12), (0, 0, 0))
    return b
mb = make_ball(main, 'MAIN'); vb = {i: make_ball(i, 'V_' + i) for i in vict}
# crown
crowns = []
for k in range(5):
    a = k / 5 * 2 * math.pi - math.pi / 2
    bpy.ops.mesh.primitive_cone_add(radius1=0.16, depth=0.5, location=(0.55 * math.cos(a), 0, 1.15 + 0.2 * (1 if k % 2 == 0 else 0.6) + 0.55 * 0 + 0.55 * math.sin(a) * 0), vertices=12)
cr = []  # simple crown: gold ring of cones on top
bpy.ops.object.select_all(action='DESELECT')
for k in range(5):
    a = (k - 2) * 0.42
    bpy.ops.mesh.primitive_cone_add(radius1=0.14, depth=0.45, location=(math.sin(a) * 0.62, 0, 1.0 + math.cos(a) * 0.62 + 0.15), vertices=10); c = bpy.context.object
    c.rotation_euler = (0, a, 0); c.parent = mb
    cm = bpy.data.materials.new('gold'); cm.use_nodes = True; cm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (1, 0.7, 0.1, 1); cm.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0.8; cm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.25; c.data.materials.append(cm)
    cr.append(c)
# remove stray cones created by first loop
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name.startswith('Cone') and o.parent is None: bpy.data.objects.remove(o)
# ---- light, world, camera
bpy.ops.object.light_add(type='SUN'); s = bpy.context.object; s.data.energy = 3.5; s.data.angle = 0.08; s.rotation_euler = (math.radians(48), 0, math.radians(-30))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bgn = w.node_tree.nodes['Background']; bgn.inputs['Color'].default_value = (0.05, 0.07, 0.12, 1); bgn.inputs['Strength'].default_value = 0.9
sc.view_settings.view_transform = 'Standard'
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36; cam.data.lens = 35; cam.data.clip_end = 2000; cam.data.clip_start = 0.05
tg = bpy.data.objects.new('tg', None); bpy.context.collection.objects.link(tg)
tc_ = cam.constraints.new('TRACK_TO'); tc_.target = tg; tc_.track_axis = 'TRACK_NEGATIVE_Z'; tc_.up_axis = 'UP_Y'
TILT = math.radians(26)
def Wd(z): return (600.0 / z) * COS0
def fr(t): return 1 + t * FPS
ends = STARTS[1:] + [TOTAL]
for b_, seq in sp['cam'].items():
    for (t, lon, lat, zoom) in seq:
        tt = STARTS[b_] + t if t is not None else ends[b_]
        x, y = xy(lon, lat); d = Wd(zoom) / 1.04
        tg.location = (x, y, 0); tg.keyframe_insert('location', frame=fr(tt))
        cam.location = (x, y - d * math.sin(TILT) * 1.0, d * math.cos(TILT)); cam.keyframe_insert('location', frame=fr(tt))
        # ball radius tied to view width
        for bb, mult in [(mb, 0.085)] + [(v, 0.062) for v in vb.values()]:
            r = Wd(zoom) * mult * (sp['size'].get([k for k, v in vb.items() if v == bb][0], 1.0) ** 0.35 if bb is not mb else 1.0)
            bb.scale = (r, r, r); bb.keyframe_insert('scale', frame=fr(tt))
# ---- ball actions
hz = lambda iso: (*xy(*sp['home'][iso]), 0)
def R(b, t): return b.scale[0]
mb.location = (*hz(main)[:2], mb.scale[0]); mb.keyframe_insert('location', frame=1)
last = hz(main)
for k, iso in enumerate(vict, 1):
    t0 = STARTS[k] + 0.0; t1 = STARTS[k] + 0.95
    a = Vector(last); b_ = Vector(hz(iso)); dist = (b_ - a).length; hh = 0.25 * dist + 0.06 * Wd(sp['cam'][k][0][3])
    rr = mb.scale  # radius at that time approximated later by evaluating fcurve
    sc.frame_set(int(fr(t0))); r0 = mb.scale[0]
    mb.location = (a.x, a.y, r0); mb.keyframe_insert('location', frame=fr(t0))
    mb.location = ((a.x + b_.x) / 2, (a.y + b_.y) / 2, r0 + hh); mb.keyframe_insert('location', frame=fr((t0 + t1) / 2))
    sc.frame_set(int(fr(t1))); r1 = mb.scale[0]
    mb.location = (b_.x, b_.y, r1); mb.keyframe_insert('location', frame=fr(t1))
    mb.location = (b_.x, b_.y, r1); mb.keyframe_insert('location', frame=fr(ends[k]) - 1 if k < 5 else fr(STARTS[6]))
    last = (b_.x, b_.y, 0)
    # victim pops, territory flips
    ob = vb[iso]; vx, vy, _ = hz(iso); sc.frame_set(int(fr(t0)))
    ob.location = (vx, vy, ob.scale[0]); ob.keyframe_insert('location', frame=1); ob.keyframe_insert('location', frame=fr(t1))
    ob.location = (vx, vy, ob.scale[0] * 2.2); ob.keyframe_insert('location', frame=fr(t1) + 5); ob.location = (vx, vy, -50); ob.keyframe_insert('location', frame=fr(t1) + 9)
    mat, mxs, objs = terr[iso]
    mo, mm = mxs['own'], mxs['main']
    for mxn in (mo, mm): mxn.inputs[0].keyframe_insert('default_value', frame=fr(t1) - 1)
    mo.inputs[0].default_value = 0.0; mo.inputs[0].keyframe_insert('default_value', frame=fr(t1) + 8)
    mm.inputs[0].default_value = 0.85; mm.inputs[0].keyframe_insert('default_value', frame=fr(t1) + 8)
    for o in objs:
        if o.type != 'MESH': continue
        o.scale.z = 1; o.keyframe_insert('scale', frame=fr(t1) - 1); o.scale.z = 10; o.keyframe_insert('scale', frame=fr(t1) + 8)

# ---- name labels (billboard text)
lbl = {}
for iso in vict:
    cu = bpy.data.curves.new('t' + iso, 'FONT'); cu.body = sp['names'][iso]; cu.align_x = 'CENTER'; cu.extrude = 0.02; cu.bevel_depth = 0.01
    o = bpy.data.objects.new('lbl' + iso, cu); bpy.context.collection.objects.link(o)
    cr_ = o.constraints.new('COPY_ROTATION'); cr_.target = cam
    lm = bpy.data.materials.new('lt'); lm.use_nodes = True; e = lm.node_tree.nodes['Principled BSDF']; e.inputs['Base Color'].default_value = (1, 1, 1, 1); e.inputs['Emission Color'].default_value = (1, 1, 1, 1); e.inputs['Emission Strength'].default_value = 2.0
    o.data.materials.append(lm); lbl[iso] = o
for b_, seq in sp['cam'].items():
    for (t, lon, lat, zoom) in seq:
        tt = STARTS[b_] + t if t is not None else ends[b_]
        for iso, o in lbl.items():
            r = Wd(zoom) * 0.062 * sp['size'].get(iso, 1.0) ** 0.35; hx, hy, _ = hz(iso)
            alive = vict.index(iso) + 1 >= b_ and b_ <= vict.index(iso) + 1
            o.scale = (r * 1.25,) * 3 if b_ <= vict.index(iso) + 1 else (0.0001,) * 3
            o.location = (hx, hy - r * 1.9, r * 3.0); o.keyframe_insert('location', frame=fr(tt)); o.keyframe_insert('scale', frame=fr(tt))
# victims already placed at start: ensure location at frame1 handled
for o in terr[main][2]:
    if o.type == 'MESH': o.scale.z = 10
# finale: main goes to center and gets crown
t6 = STARTS[6]; ct_x, ct_y = 0.0, 0.0
sc.frame_set(int(fr(t6) + 20)); rf = mb.scale[0]
mb.location = (*last[:2], rf); mb.keyframe_insert('location', frame=fr(t6))
mb.location = (ct_x, ct_y, rf * 1.4); mb.keyframe_insert('location', frame=fr(t6) + 28)
for c in cr:
    c.scale = (0.001,) * 3; c.keyframe_insert('scale', frame=fr(t6) - 1); c.scale = (1, 1, 1); c.keyframe_insert('scale', frame=fr(t6) + 20)
# squash on landing (z scale)
for fobj in mb.animation_data.action.fcurves if hasattr(mb.animation_data.action, 'fcurves') else []:
    pass
# initial state: territories main tall
# ---- render
fmode = os.environ.get('MODE', 'frames')
if fmode == 'frames':
    for t in [float(x) for x in os.environ['TIMES'].split(',')]:
        sc.frame_set(int(fr(t))); sc.render.filepath = f'/tmp/b3d/out/{SPEC}_{t:05.2f}.png'; bpy.ops.render.render(write_still=True)
else:
    a, b = int(os.environ.get('F0', 1)), int(os.environ.get('F1', FR)); sc.frame_start, sc.frame_end = a, b
    sc.render.filepath = f'/tmp/b3d/out/{SPEC}/'; os.makedirs(sc.render.filepath, exist_ok=True); bpy.ops.render.render(animation=True)
