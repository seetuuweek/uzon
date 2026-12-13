"""Procedural Blender build of "The Undead Ghoul Artefact" from a 4-view reference.

Run:  python build_ghoul.py [--samples N] [--out DIR] [--res-scale F]
Requires the `bpy` module (pip install bpy==4.2.0, Python 3.11).
Produces: ghoul.blend, ghoul.glb, view_front/left/back/right.png
"""
import argparse
import math
import os
import random
import sys

import bpy  # noqa: must precede bmesh
import bmesh
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument("--samples", type=int, default=128)
ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
ap.add_argument("--res-scale", type=float, default=1.0)
ap.add_argument("--no-render", action="store_true")
args = ap.parse_args(argv)
os.makedirs(args.out, exist_ok=True)
random.seed(7)

# ---------------------------------------------------------------- reset scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection


def link(obj):
    col.objects.link(obj)
    return obj


def obj_from_bm(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return link(bpy.data.objects.new(name, me))


def apply_mods(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    old = obj.data
    obj.modifiers.clear()
    obj.data = me
    bpy.data.meshes.remove(old)


def add_sphere(bm, center, radii, segs=32, rings=16):
    m = Matrix.Translation(Vector(center)) @ Matrix.Diagonal((*radii, 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0, matrix=m)


def smooth_shade(obj):
    for p in obj.data.polygons:
        p.use_smooth = True


def skin_object(name, nodes, edges, subsurf=2):
    """nodes: list of (pos, radius); edges: list of index pairs. Root = node 0."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([n[0] for n in nodes], edges, [])
    obj = link(bpy.data.objects.new(name, me))
    mod = obj.modifiers.new("skin", "SKIN")
    mod.branch_smoothing = 0.6
    for i, (_, r) in enumerate(nodes):
        sv = me.skin_vertices[0].data[i]
        sv.radius = (r, r) if not isinstance(r, tuple) else r
        sv.use_root = i == 0
    ss = obj.modifiers.new("ss", "SUBSURF")
    ss.levels = ss.render_levels = subsurf
    apply_mods(obj)
    return obj


def remesh(obj, voxel):
    m = obj.modifiers.new("rm", "REMESH")
    m.mode = "VOXEL"
    m.voxel_size = voxel
    m.adaptivity = 0.0
    apply_mods(obj)


def displace(obj, scale, strength, kind="CLOUDS", depth=2, mid=0.5):
    tex = bpy.data.textures.new(obj.name + "_disp", kind)
    tex.noise_scale = scale
    if kind == "CLOUDS":
        tex.noise_depth = depth
    m = obj.modifiers.new("disp", "DISPLACE")
    m.texture = tex
    m.texture_coords = "GLOBAL"
    m.strength = strength
    m.mid_level = mid
    return m


def laplacian(obj, iters=4, factor=0.5):
    m = obj.modifiers.new("sm", "SMOOTH")
    m.iterations = iters
    m.factor = factor
    return m


# ---------------------------------------------------------------- body skeleton
nodes, edges, idx = [], [], {}


def N(name, pos, r):
    idx[name] = len(nodes)
    nodes.append((Vector(pos), r))


def E(a, b):
    edges.append((idx[a], idx[b]))


N("pelvis", (0, 0.01, 0.86), 0.155)
N("belly", (0, -0.05, 1.00), 0.182)
N("chest", (0, 0.015, 1.15), 0.18)
N("upchest", (0, 0.04, 1.26), 0.16)
N("neck1", (0, 0.0, 1.33), 0.075)
N("neck2", (0, -0.05, 1.375), 0.065)
for a, b in [("pelvis", "belly"), ("belly", "chest"), ("chest", "upchest"),
             ("upchest", "neck1"), ("neck1", "neck2")]:
    E(a, b)

for s, sx in (("L", 1), ("R", -1)):
    def P(x, y, z):
        return (sx * x, y, z)
    # leg
    N("hip" + s, P(0.09, 0.01, 0.84), 0.105)
    N("thigh" + s, P(0.13, -0.035, 0.66), 0.092)
    N("knee" + s, P(0.155, -0.09, 0.47), 0.072)
    N("shin" + s, P(0.165, -0.04, 0.28), 0.058)
    N("ankle" + s, P(0.175, 0.0, 0.10), 0.045)
    N("heel" + s, P(0.175, 0.045, 0.045), 0.04)
    N("mid" + s, P(0.18, -0.055, 0.045), 0.042)
    for a, b in [("pelvis", "hip"), ("hip", "thigh"), ("thigh", "knee"), ("knee", "shin"),
                 ("shin", "ankle"), ("ankle", "heel"), ("ankle", "mid")]:
        E(a if a == "pelvis" else a + s, b + s)
    for t in range(5):
        x = 0.148 + t * 0.017
        rb = 0.02 if t == 0 else 0.0155 - t * 0.0008
        ln = 0.065 - t * 0.008
        N(f"toeb{t}{s}", P(x, -0.105, 0.032), rb)
        N(f"toet{t}{s}", P(x + 0.004 * t, -0.105 - ln, 0.02), rb * 0.75)
        E("mid" + s, f"toeb{t}{s}")
        E(f"toeb{t}{s}", f"toet{t}{s}")
    # arm
    N("shoulder" + s, P(0.16, 0.03, 1.285), 0.085)
    N("delt" + s, P(0.235, 0.035, 1.245), 0.082)
    N("bicep" + s, P(0.295, 0.05, 1.12), 0.068)
    N("elbow" + s, P(0.34, 0.06, 1.0), 0.058)
    N("fore" + s, P(0.37, -0.04, 0.89), 0.062)
    N("wrist" + s, P(0.38, -0.13, 0.79), 0.042)
    N("palm" + s, P(0.39, -0.17, 0.73), 0.048)
    for a, b in [("upchest", "shoulder"), ("shoulder", "delt"), ("delt", "bicep"),
                 ("bicep", "elbow"), ("elbow", "fore"), ("fore", "wrist"), ("wrist", "palm")]:
        E(a if a == "upchest" else a + s, b + s)
    for f in range(4):
        base = Vector(P(0.392 + 0.006 * f, -0.21 + 0.027 * f, 0.69))
        j1 = base + Vector((sx * 0.006 * (f - 1.5), -0.035, -0.065))
        j2 = j1 + Vector((-sx * 0.006, -0.032, -0.05))
        tip = j2 + Vector((-sx * 0.008, -0.012, -0.03))
        N(f"fb{f}{s}", base, 0.0165)
        N(f"f1{f}{s}", j1, 0.0135)
        N(f"f2{f}{s}", j2, 0.0095)
        N(f"ft{f}{s}", tip, 0.0045)
        E("palm" + s, f"fb{f}{s}")
        E(f"fb{f}{s}", f"f1{f}{s}")
        E(f"f1{f}{s}", f"f2{f}{s}")
        E(f"f2{f}{s}", f"ft{f}{s}")
    N("th0" + s, P(0.365, -0.21, 0.725), 0.018)
    N("th1" + s, P(0.355, -0.245, 0.695), 0.013)
    N("th2" + s, P(0.35, -0.27, 0.665), 0.005)
    E("palm" + s, "th0" + s)
    E("th0" + s, "th1" + s)
    E("th1" + s, "th2" + s)

body = skin_object("Body", nodes, edges, subsurf=2)

# vertebrae ridge on the back, placed by ray-casting onto the body surface
dg = bpy.context.evaluated_depsgraph_get()
bvh = BVHTree.FromObject(body, dg)
bm = bmesh.new()
bm.from_mesh(body.data)
z = 0.96
while z < 1.27:
    hit = bvh.ray_cast(Vector((0, 0.8, z)), Vector((0, -1, 0)))
    if hit[0] is not None:
        p = hit[0] + Vector((0, -0.003, 0))
        add_sphere(bm, p, (0.024, 0.016, 0.011), 16, 8)
        for sx in (1, -1):  # small rib/muscle ridges either side of spine
            add_sphere(bm, p + Vector((sx * 0.03, -0.006, 0)), (0.016, 0.01, 0.008), 12, 6)
    z += 0.026
bm.to_mesh(body.data)
bm.free()
remesh(body, 0.0042)
laplacian(body, 3, 0.5)
apply_mods(body)
displace(body, 0.035, 0.005)
displace(body, 0.12, 0.009, depth=1)
apply_mods(body)
smooth_shade(body)

# ---------------------------------------------------------------- skull
bm = bmesh.new()
add_sphere(bm, (0, -0.095, 1.585), (0.145, 0.165, 0.152), 48, 24)       # cranium
add_sphere(bm, (0, -0.195, 1.48), (0.088, 0.078, 0.095), 32, 16)        # midface
for sx in (1, -1):
    add_sphere(bm, (sx * 0.074, -0.215, 1.49), (0.046, 0.034, 0.027))   # cheekbones
    add_sphere(bm, (sx * 0.1, -0.15, 1.485), (0.022, 0.06, 0.016))     # zygomatic arch
add_sphere(bm, (0, -0.245, 1.578), (0.125, 0.038, 0.03))                # brow ridge
add_sphere(bm, (0, -0.232, 1.415), (0.072, 0.052, 0.034))               # maxilla
skull = obj_from_bm("Skull", bm)
remesh(skull, 0.004)

cutters = []
bm = bmesh.new()
for sx in (1, -1):
    add_sphere(bm, (sx * 0.048, -0.272, 1.533), (0.04, 0.045, 0.037))   # eye sockets
cutters.append(obj_from_bm("cut_eyes", bm))
bm = bmesh.new()
m = Matrix.Translation((0, -0.275, 1.478)) @ Matrix.Rotation(math.radians(-8), 4, "X")
bmesh.ops.create_cone(bm, cap_ends=True, segments=3, radius1=0.022, radius2=0.002,
                      depth=0.055, matrix=m @ Matrix.Rotation(math.pi, 4, "Z") @
                      Matrix.Diagonal((1, 0.9, 1, 1)) @ Matrix.Rotation(math.pi, 4, "X"))
cutters.append(obj_from_bm("cut_nose", bm))
for c in cutters:
    b = skull.modifiers.new(c.name, "BOOLEAN")
    b.operation = "DIFFERENCE"
    b.object = c
    b.solver = "EXACT"
apply_mods(skull)
for c in cutters:
    bpy.data.objects.remove(c)
remesh(skull, 0.003)
laplacian(skull, 2, 0.5)
displace(skull, 0.03, 0.003)
apply_mods(skull)
smooth_shade(skull)

# mandible (U-shaped, via skin)
jn = [((0, -0.262, 1.352), 0.028)]
je = []
for sx in (1, -1):
    base = len(jn)
    jn += [((sx * 0.055, -0.238, 1.356), 0.024), ((sx * 0.083, -0.165, 1.36), 0.022),
           ((sx * 0.092, -0.135, 1.43), 0.017)]
    je += [(0, base), (base, base + 1), (base + 1, base + 2)]
jaw = skin_object("Jaw", jn, je, subsurf=2)
smooth_shade(jaw)

# teeth
bm = bmesh.new()
for row, zc, rr in (("up", 1.394, 0.078), ("lo", 1.373, 0.072)):
    n = 12
    for i in range(n):
        a = math.radians(-72 + 144 * i / (n - 1))
        x, y = rr * math.sin(a), -0.19 - rr * math.cos(a)
        w = 0.0085 if abs(a) < 0.5 else 0.0095
        add_sphere(bm, (x, y, zc + random.uniform(-0.002, 0.002)),
                   (w, 0.0075, 0.0165 if row == "up" else 0.0135), 12, 8)
teeth = obj_from_bm("Teeth", bm)
smooth_shade(teeth)
for o in (skull, jaw, teeth):
    o.scale = (0.88, 0.88, 0.88)
    o.location = (0, -0.007, 0.1254)


# ---------------------------------------------------------------- clothing
def cloth_from_body(name, keep, offset, thickness=0.006, smooth_iters=6):
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bm.normal_update()
    dead = [f for f in bm.faces if not keep(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * offset(v.co)
    for _ in range(smooth_iters):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5,
                              use_axis_x=True, use_axis_y=True, use_axis_z=True)
    ob = obj_from_bm(name, bm)
    s = ob.modifiers.new("solid", "SOLIDIFY")
    s.thickness = thickness
    s.offset = 1.0
    displace(ob, 0.06, 0.012, depth=2)            # folds
    displace(ob, 0.015, 0.0025, depth=1)          # fabric lumps
    apply_mods(ob)
    smooth_shade(ob)
    return ob


def spikes(theta, freq, phase, amp, power=3):
    return amp * max(0.0, math.sin(theta * freq + phase)) ** power


def shirt_keep(c):
    n = noise.noise(c * 14.0)
    ax = abs(c.x)
    if c.z > 1.33 and math.hypot(c.x, c.y + 0.02) < 0.095:
        return False                                  # neck opening
    if ax > 0.2:                                       # sleeves: ragged, short
        return c.z > 1.08 + 0.06 * noise.noise(c * 9.0) - spikes(c.y * 60, 1, 0, 0.05) and ax < 0.36
    theta = math.atan2(c.x, -c.y)
    base = 1.1 if c.y < 0 else 1.06
    hem = base - spikes(theta, 7, 0.6, 0.12) - spikes(theta, 13, 2.1, 0.06) - 0.025 * n
    if c.z < hem:
        return False
    # torn opening exposing the spine
    if c.y > 0.03 and 0.97 < c.z < 1.24:
        w = 0.055 * (1 - abs(c.z - 1.08) / 0.16) + 0.012 * noise.noise(c * 30)
        if ax < w:
            return False
    if c.y > 0 and noise.noise(c * 7.0 + Vector((3, 1, 2))) > 0.6:  # holes
        return False
    return True


def shirt_off(v):
    drape = 0.03 * min(1, max(0, (1.17 - v.z) / 0.15)) if abs(v.x) < 0.19 else 0.0
    return 0.014 + drape


def pants_keep(c):
    ax = abs(c.x)
    if ax > 0.27:
        return False
    waist = 0.95 + 0.012 * noise.noise(c * 10)
    if c.z > waist:
        return False
    legx = 0.16 if c.x > 0 else -0.16
    theta = math.atan2(c.x - legx, -c.y)
    hem = 0.2 + spikes(theta, 5, 1.3, 0.07) + spikes(theta, 9, 0.2, 0.035) + 0.02 * noise.noise(c * 12)
    if c.z < hem:
        return False
    # worn knee holes
    k = Vector((legx * 0.97, -0.155, 0.47))
    if (c - k).length < 0.03 + 0.012 * noise.noise(c * 25):
        return False
    if noise.noise(c * 9.0 + Vector((7, 2, 5))) > 0.75:
        return False
    return True


def pants_off(v):
    return 0.02 + 0.022 * min(1, max(0, (0.55 - v.z) / 0.3))


shirt = cloth_from_body("Shirt", shirt_keep, shirt_off, 0.005)
pants = cloth_from_body("Pants", pants_keep, pants_off, 0.007)

# ---------------------------------------------------------------- materials


def mat(name, c1, c2, rough, scale, bump=0.3, sheen=0.0, cracks=False, ao_dark=0.12,
        spec=0.5, bump_scale=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    bsdf = n.new("ShaderNodeBsdfPrincipled")
    l.new(bsdf.outputs[0], out.inputs[0])
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 8
    nz.inputs["Roughness"].default_value = 0.6
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (*c2, 1)
    l.new(nz.outputs["Fac"], ramp.inputs[0])
    color = ramp.outputs[0]

    ao = n.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.06
    aor = n.new("ShaderNodeValToRGB")
    aor.color_ramp.elements[0].color = (ao_dark, ao_dark, ao_dark, 1)
    l.new(ao.outputs["AO"], aor.inputs[0])
    mul = n.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    l.new(color, mul.inputs[6])
    l.new(aor.outputs[0], mul.inputs[7])
    color = mul.outputs[2]

    if cracks:
        vor = n.new("ShaderNodeTexVoronoi")
        vor.feature = "DISTANCE_TO_EDGE"
        vor.inputs["Scale"].default_value = 7
        dist = n.new("ShaderNodeTexNoise")
        dist.inputs["Scale"].default_value = 4
        mixv = n.new("ShaderNodeMix")
        mixv.data_type = "VECTOR"
        mixv.inputs[0].default_value = 0.12
        l.new(tc.outputs["Object"], mixv.inputs[4])
        l.new(dist.outputs["Color"], mixv.inputs[5])
        l.new(mixv.outputs[1], vor.inputs["Vector"])
        cr = n.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.0
        cr.color_ramp.elements[0].color = (0.05, 0.04, 0.03, 1)
        cr.color_ramp.elements[1].position = 0.018
        l.new(vor.outputs["Distance"], cr.inputs[0])
        mul2 = n.new("ShaderNodeMix")
        mul2.data_type = "RGBA"
        mul2.blend_type = "MULTIPLY"
        mul2.inputs[0].default_value = 1.0
        l.new(color, mul2.inputs[6])
        l.new(cr.outputs[0], mul2.inputs[7])
        color = mul2.outputs[2]
        bump_src_extra = cr
    else:
        bump_src_extra = None

    l.new(color, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = spec
    if sheen:
        bsdf.inputs["Sheen Weight"].default_value = sheen
        bsdf.inputs["Sheen Roughness"].default_value = 0.6

    bn = n.new("ShaderNodeTexNoise")
    bn.inputs["Scale"].default_value = bump_scale or scale * 8
    bn.inputs["Detail"].default_value = 12
    l.new(tc.outputs["Object"], bn.inputs["Vector"])
    bp = n.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.01
    if bump_src_extra is not None:
        add = n.new("ShaderNodeMath")
        add.operation = "MULTIPLY"
        l.new(bn.outputs["Fac"], add.inputs[0])
        l.new(bump_src_extra.outputs[0], add.inputs[1])
        l.new(add.outputs[0], bp.inputs["Height"])
    else:
        l.new(bn.outputs["Fac"], bp.inputs["Height"])
    l.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


M_SKIN = mat("GhoulSkin", (0.13, 0.13, 0.10), (0.27, 0.26, 0.21), 0.55, 9, 0.35, bump_scale=120)
M_BONE = mat("SkullBone", (0.36, 0.33, 0.25), (0.55, 0.51, 0.40), 0.5, 6, 0.25, cracks=True,
             ao_dark=0.03, bump_scale=90)
M_TEETH = mat("Teeth", (0.45, 0.40, 0.28), (0.62, 0.57, 0.44), 0.35, 30, 0.1, ao_dark=0.1)
M_SHIRT = mat("RaggedShirt", (0.28, 0.06, 0.08), (0.58, 0.2, 0.24), 0.95, 5, 0.25, sheen=0.2,
              bump_scale=260)
M_PANTS = mat("WornPants", (0.07, 0.035, 0.025), (0.24, 0.14, 0.09), 0.62, 4, 0.3, sheen=0.1,
              bump_scale=200)
body.data.materials.append(M_SKIN)
skull.data.materials.append(M_BONE)
jaw.data.materials.append(M_BONE)
teeth.data.materials.append(M_TEETH)
shirt.data.materials.append(M_SHIRT)
pants.data.materials.append(M_PANTS)

# parent all character parts under one empty (turntable pivot)
rig = link(bpy.data.objects.new("Ghoul", None))
for o in (body, skull, jaw, teeth, shirt, pants):
    o.parent = rig

# ---------------------------------------------------------------- set dressing
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0.2, -0.04)) @
                      Matrix.Diagonal((3.2, 1.6, 0.08, 1)))
table = obj_from_bm("Table", bm)
M_WOOD = mat("Wood", (0.05, 0.025, 0.012), (0.2, 0.11, 0.06), 0.75, 3, 0.4, bump_scale=40)
# stretch wood noise along X for grain
wn = M_WOOD.node_tree.nodes
mp = wn.new("ShaderNodeMapping")
mp.inputs["Scale"].default_value = (0.15, 3.0, 1.0)
for nd in wn:
    if nd.type == "TEX_NOISE":
        M_WOOD.node_tree.links.new(mp.outputs[0], nd.inputs["Vector"])
M_WOOD.node_tree.links.new(wn["Texture Coordinate"].outputs["Object"], mp.inputs[0])
table.data.materials.append(M_WOOD)

bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0,
                      matrix=Matrix.Translation((0, 1.6, 1.4)) @ Matrix.Rotation(math.pi / 2, 4, "X")
                      @ Matrix.Diagonal((4, 2.2, 1, 1)))
wall = obj_from_bm("Wall", bm)
wall.data.materials.append(mat("Wall", (0.02, 0.015, 0.012), (0.09, 0.06, 0.045), 0.9, 2, 0.5,
                               ao_dark=1.0))

# embers
M_EMBER = bpy.data.materials.new("Ember")
M_EMBER.use_nodes = True
em = M_EMBER.node_tree.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1.0, 0.35, 0.08, 1)
em.inputs["Strength"].default_value = 40
M_EMBER.node_tree.links.new(em.outputs[0], M_EMBER.node_tree.nodes["Material Output"].inputs[0])
bm = bmesh.new()
for _ in range(70):
    a = random.uniform(0, 2 * math.pi)
    r = random.uniform(0.45, 0.85)
    add_sphere(bm, (r * math.cos(a), 0.15 + abs(r * math.sin(a)) * 0.6, random.uniform(0.3, 1.8)),
               (0.003,) * 3, 6, 4)
embers = obj_from_bm("Embers", bm)
embers.data.materials.append(M_EMBER)

world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.005, 0.006, 1)


def area(name, loc, color, power, size, target=(0, 0, 0.9)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = power
    ld.color = color
    ld.size = size
    lo = link(bpy.data.objects.new(name, ld))
    lo.location = loc
    d = Vector(target) - Vector(loc)
    lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return lo


area("Key", (-1.6, -2.4, 2.8), (1.0, 0.82, 0.65), 380, 1.6)
area("Fill", (2.2, -2.0, 1.4), (0.7, 0.75, 1.0), 70, 2.0)
area("RimPurple", (1.6, 1.4, 2.0), (0.55, 0.4, 1.0), 300, 1.0)
area("RimOrange", (-1.8, 1.2, 1.2), (1.0, 0.5, 0.2), 220, 1.0)
area("Top", (0, -0.3, 3.2), (1.0, 0.9, 0.8), 90, 1.5)

camd = bpy.data.cameras.new("Cam")
camd.lens = 60
cam = link(bpy.data.objects.new("Cam", camd))
cam.location = (0, -3.7, 1.05)
cam.rotation_euler = (Vector((0, 0, 0.86)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

# ---------------------------------------------------------------- render setup
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = args.samples
scene.cycles.use_adaptive_sampling = True
try:
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass
scene.render.resolution_x = int(800 * args.res_scale)
scene.render.resolution_y = int(1000 * args.res_scale)
scene.render.film_transparent = False
try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -1.6
except Exception:
    pass

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(args.out, "ghoul.blend"))

# GLB export of the character only (procedural textures do not survive glTF)
for o in bpy.data.objects:
    o.select_set(o.parent == rig)
try:
    bpy.ops.export_scene.gltf(filepath=os.path.join(args.out, "ghoul.glb"), use_selection=True,
                              export_apply=True)
except Exception as e:
    print("GLB export failed:", e)

if not args.no_render:
    views = [("front", 0), ("left", -90), ("back", 180), ("right", 90)]
    for name, deg in views:
        rig.rotation_euler = (0, 0, math.radians(deg))
        scene.render.filepath = os.path.join(args.out, f"view_{name}.png")
        bpy.ops.render.render(write_still=True)
        print("rendered", name, flush=True)
    rig.rotation_euler = (0, 0, 0)
print("faces:", {o.name: len(o.data.polygons) for o in rig.children})
