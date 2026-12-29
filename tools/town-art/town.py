"""Night City town art for Rhythm Cat, modelled and rendered in Blender from code (original art).

Run (Blender 4.x; no GPU or denoiser needed, renders with Cycles on the CPU):
    blender -b -P tools/town-art/town.py -- [--only NAME ...] [--samples N] [--preview]

Writes into /town (served by the game and cached by sw.js):
    town/ground.webp   top-down streets, plaza and lawn for the whole town, 1 px per world unit,
                       with lamp light and shadows baked in
    town/sky.webp      night sky, moon and far skyline behind the top row (world y 0..560)
    town/b-<id>.webp   one sprite per building, seen from the front and a little above
    town/tree.webp, town/lamp.webp, town/fount.webp   props
    town/town.json     size of each sprite and where its anchor, icon badge, door and windows are,
                       in sprite pixels, so the game can place it and animate on top of it

World units match the game: x right, y down, the town is 2450 x 1460. In Blender, 1 unit = 100 world
units and Blender Y = -world y. Buildings face -Y (toward the player). Sprites use an orthographic camera
looking 30 degrees down; the ground uses a straight-down camera, so it lines up 1:1 with the game's map.
Keep BLD, TREES, LAMPS and FOUNT below in step with index.html.
"""
import bpy, bmesh, math, json, os, sys, random
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(name, default=None):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default
ONLY = [a for i, a in enumerate(ARGS) if i > 0 and ARGS[i - 1] == '--only']
PREVIEW = '--preview' in ARGS
SAMPLES = int(arg('--samples', '24' if PREVIEW else '160'))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', '..', 'town'))
os.makedirs(OUT, exist_ok=True)
SPR = 2.0                  # sprite pixels per world unit (matches the game at DPR 2, zoom 1)
TILT = math.radians(30)    # sprite camera looks this far below the horizon

BLD = [
 dict(id='boutique', x=150, y=330, w=250, h=210, col='#ff79b8', roof='#c2185b'),
 dict(id='hats', x=470, y=330, w=240, h=210, col='#9a7bff', roof='#5a2fd6'),
 dict(id='concert', x=860, y=220, w=480, h=320, col='#6a2ab8', roof='#ff4fa3'),
 dict(id='salon', x=1490, y=330, w=250, h=210, col='#47cfe6', roof='#1f8aa8'),
 dict(id='gearshop', x=1810, y=330, w=240, h=210, col='#ffb347', roof='#c86a0a'),
 dict(id='house', x=150, y=930, w=250, h=220, col='#ffd0e6', roof='#ff4fa3'),
 dict(id='petshop', x=470, y=930, w=240, h=220, col='#8fe3b0', roof='#2fa86a'),
 dict(id='townhall', x=900, y=930, w=400, h=220, col='#ece4ff', roof='#6b4fbf'),
 dict(id='sparkle', x=1490, y=930, w=250, h=220, col='#ffe27a', roof='#d4a000'),
 dict(id='radio', x=1810, y=930, w=240, h=220, col='#5566e6', roof='#2a3696')]
TREES = [[60,800],[330,800],[740,815],[1460,815],[1780,800],[2120,820],[2230,870],[60,1400],[420,1405],[820,1410],[1380,1405],[1760,1400],[2160,1405],[90,250],[440,255],[760,250],[1440,250],[1770,255],[2120,250]]
LAMPS = [[300,748],[700,748],[1480,748],[1900,748],[300,1365],[760,1365],[1440,1365],[1900,1365]]
FOUNT = dict(x=1100, y=830, r=88)
TW, TH, RIGHT = 2450, 1460, 2300

def W(x, y, z=0.0):  # world units -> Blender
    return Vector((x / 100, -y / 100, z))

# ---------------- scene ----------------
def reset(outline=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = False          # many Linux builds lack OpenImageDenoise; more samples instead
    sc.cycles.sample_clamp_indirect = 2.0    # no fireflies
    sc.cycles.max_bounces = 4; sc.cycles.filter_width = 1.2
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    world = bpy.data.worlds.new('night'); sc.world = world; world.use_nodes = True
    bg = world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.42, 0.36, 0.70, 1); bg.inputs[1].default_value = 0.55
    sc.render.use_freestyle = outline          # soft ink outline, like the hand-drawn cat
    if outline:
        sc.render.line_thickness_mode = 'ABSOLUTE'; sc.render.line_thickness = 2.2
        fs = sc.view_layers[0].freestyle_settings
        ls = fs.linesets[0] if fs.linesets else fs.linesets.new('ink')
        ls.select_by_visibility = True; ls.select_silhouette = True; ls.select_border = True; ls.select_crease = False
        if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new('ink')
        ls.linestyle.color = (0.13, 0.04, 0.22); ls.linestyle.alpha = 0.9
    MATS.clear(); MARKS.clear()
    return sc

def lights():
    sc = bpy.context.scene
    def sun(name, energy, col, rot, angle=10, shadow=True):
        d = bpy.data.lights.new(name, 'SUN'); d.energy = energy; d.color = col; d.angle = math.radians(angle)
        try: d.use_shadow = shadow
        except Exception: pass
        o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]
    sun('key', 3.4, (1.0, 0.95, 0.92), (52, 0, -28), 12)            # from the front-left, above
    sun('fill', 1.3, (0.80, 0.74, 1.0), (75, 0, 40), 30, False)      # soft lavender from the front-right
    sun('rim', 1.6, (1.0, 0.55, 0.85), (-55, 0, 15), 20, False)      # pink rim from behind, lights roof tops

MATS = {}
def hexc(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c) + (a,)
def mat(col, emit=0.0, rough=0.55, metal=0.0, spec=None):
    key = (col, emit, rough, metal, spec)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(f'm{len(MATS)}'); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = hexc(col); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if emit: p.inputs['Emission Color'].default_value = hexc(col); p.inputs['Emission Strength'].default_value = emit
    if spec is not None:
        for nm in ('Specular IOR Level', 'Specular'):
            if nm in p.inputs: p.inputs[nm].default_value = spec; break
    MATS[key] = m; return m

COLL = None
MARKS = []     # (kind, Blender point, w, h) for windows and doors, exported so the game can animate them
def put(obj, m=None, bevel=0.0, smooth=False):
    if COLL:
        for c in obj.users_collection: c.objects.unlink(obj)
        COLL.objects.link(obj)
    if m: obj.data.materials.clear(); obj.data.materials.append(m)
    sc = obj.scale.copy()
    if obj.type == 'MESH' and (sc - Vector((1, 1, 1))).length > 1e-9:
        obj.data.transform(Matrix.Diagonal((sc.x, sc.y, sc.z, 1.0))); obj.scale = (1, 1, 1); obj.data.update()
    if bevel:
        b = obj.modifiers.new('bv', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    if smooth or bevel:
        for pl in obj.data.polygons: pl.use_smooth = True
        try: obj.data.use_auto_smooth = True; obj.data.auto_smooth_angle = math.radians(35)
        except Exception: pass
    return obj
def box(sx, sy, sz, loc, m, bevel=0.03, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = (sx, sy, sz)
    return put(o, m, bevel)
def cyl(r, d, loc, m, rot=(0, 0, 0), verts=32, bevel=0.0, r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=verts)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=d, location=loc, rotation=rot, vertices=verts)
    return put(bpy.context.object, m, bevel, smooth=verts > 12)
def disc(r, loc, m, d=.06): return cyl(r, d, loc, m, rot=(math.pi / 2, 0, 0), verts=40)   # faces the viewer
def ball(r, loc, m, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12); o = bpy.context.object; o.scale = scale
    return put(o, m, smooth=True)
def torus(R, r, loc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=40, minor_segments=12)
    return put(bpy.context.object, m, smooth=True)
def prism(pts, depth, loc, m, bevel=0.02):
    """Extrude an outline drawn in (x, z) by depth along +Y (back); its front face sits at loc.y."""
    me = bpy.data.meshes.new('p'); bm = bmesh.new()
    vs = [bm.verts.new((x, 0, y)) for x, y in pts]; f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); ext = [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=ext, vec=(0, depth, 0)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(o); o.location = loc
    return put(o, m, bevel)
def star_pts(R, r, n=5, rot=math.pi / 2):
    return [((R if i % 2 == 0 else r) * math.cos(rot + i * math.pi / n), (R if i % 2 == 0 else r) * math.sin(rot + i * math.pi / n)) for i in range(2 * n)]
def heart_pts(s):
    out = []
    for i in range(48):
        t = i / 48 * 2 * math.pi
        out.append((16 * math.sin(t) ** 3 * s / 17, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * s / 17))
    return out
def empty(name, loc):
    o = bpy.data.objects.new(name, None); (COLL or bpy.context.scene.collection).objects.link(o); o.location = loc; return o

# ---------------- building parts ----------------
WIN, INK = '#ffd98a', '#2a1240'
def window(cx, z, w, h, front=0.0, round_top=False, frame=INK, glow=2.6, cross=True):
    box(w + .1, .1, h + .1, (cx, front - .01, z), mat(frame, rough=.5), .02)
    if round_top: disc(w / 2 + .05, (cx, front - .01, z + h / 2), mat(frame), .1)
    box(w, .06, h, (cx, front - .05, z), mat(WIN, emit=glow), .01)
    if round_top: disc(w / 2, (cx, front - .05, z + h / 2), mat(WIN, emit=glow))
    if cross:
        box(.04, .07, h, (cx, front - .07, z), mat(frame), 0); box(w, .07, .04, (cx, front - .07, z + h * .08), mat(frame), 0)
    MARKS.append(('win', Vector((cx, front - .08, z)), w, h))
def door(cx, w, h, front=0.0, frame=INK, step='#3a2a5a'):
    box(w + .14, .1, h, (cx, front - .02, h / 2), mat(frame), .02); disc(w / 2 + .07, (cx, front - .02, h), mat(frame), .1)
    box(w, .06, h, (cx, front - .06, h / 2), mat('#ffb877', emit=2.8), .01); disc(w / 2, (cx, front - .06, h), mat('#ffc98a', emit=2.8))
    box(w + .44, .36, .07, (cx, front - .16, .035), mat(step), .02)
    MARKS.append(('door', Vector((cx, front - .1, (h + w / 2) / 2)), w, h + w / 2))
def badge(cx, z, front=0.0, r=.3, ring='#ffffff', face='#22093d'):
    disc(r + .055, (cx, front - .04, z), mat(ring, rough=.35), .08); disc(r, (cx, front - .09, z), mat(face, rough=.5), .04)
    return empty('badge', (cx, front - .12, z))
def mini_awning(cx, z, w, c1, c2, front=0.0, n=5, depth=.34):
    sw = w / n
    for i in range(n):
        c = c1 if i % 2 else c2
        box(sw, depth, .04, (cx - w / 2 + sw * (i + .5), front - depth / 2, z), mat(c, rough=.45), .01, rot=(math.radians(-24), 0, 0))
        cyl(sw / 2, .04, (cx - w / 2 + sw * (i + .5), front - depth + .02, z - .13), mat(c, rough=.45), rot=(math.pi / 2, 0, 0), verts=20)
def body(w, d, h, col, front=0.0):
    box(w, d, h, (0, front + d / 2, h / 2), mat(col), .05)
    box(w + .06, d + .06, .12, (0, front + d / 2, .06), mat(shade(col, .78)), .02)   # plinth
def shade(col, k):
    h = col.lstrip('#'); c = [min(255, int(int(h[i:i + 2], 16) * k)) for i in (0, 2, 4)]
    return '#%02x%02x%02x' % tuple(c)
def gable(w, d, base, rise, col, over=.16):
    prism([(-w / 2 - over, 0), (w / 2 + over, 0), (0, rise)], d + 2 * over, (0, -over, base), mat(col, rough=.5), bevel=.03)
def flower_box(cx, z, w, front=0.0):
    box(w, .16, .12, (cx, front - .1, z), mat('#8a5a3a'), .02)
    for k in range(5): ball(.06, (cx - w / 2 + .08 + k * (w - .16) / 4, front - .12, z + .1), mat(['#ff4fa3', '#ffd23f', '#ffffff', '#a66bff', '#ff86c0'][k], rough=.4))

H0 = 1.8   # facade height of the small shops (door ~1.0, icon badge at ~1.36)
def b_boutique(b, w):
    d = 1.0; body(w, d, H0, b['col']); gable(w, d, H0, .72, b['roof'])
    box(w + .3, .2, .12, (0, -.05, H0 + .02), mat('#ffffff'), .03)
    for x in (-w / 2 + .44, w / 2 - .44):
        window(x, .66, .54, .62); mini_awning(x, 1.12, .7, '#ffffff', b['roof'])
    for x in (-w / 2 + .44, w / 2 - .44):   # a dress on a stand in each window
        cyl(.02, .3, (x, -.12, .5), mat('#8a5a3a')); cyl(.15, .26, (x, -.12, .66), mat('#ff4fa3', rough=.4), r2=.07)
    door(0, .56, .74)
    disc(.2, (0, -.18, H0 + .3), mat('#ffffff', rough=.35), .06)          # bow on the gable
    prism([(-.22, -.12), (-.22, .12), (0, 0)], .05, (0, -.22, H0 + .3), mat('#ff4fa3', rough=.4)); prism([(.22, -.12), (.22, .12), (0, 0)], .05, (0, -.22, H0 + .3), mat('#ff4fa3', rough=.4))
    return badge(0, 1.36)
def b_hats(b, w):
    d = 1.0; body(w, d, H0 - .1, b['col'])
    cyl(w * .6, .1, (0, d / 2, H0 - .05), mat(b['roof']), verts=48)                  # the roof is a giant wizard hat
    cyl(w * .4, .2, (0, d / 2, H0 + .1), mat('#ffd23f', emit=.3), r2=w * .38, verts=48)
    cyl(w * .38, 1.0, (0, d / 2, H0 + .7), mat(b['roof']), r2=.12, verts=48)
    cyl(.12, .5, (.2, d / 2 - .05, H0 + 1.35), mat(b['roof']), r2=.03, rot=(0, math.radians(50), 0), verts=24)
    ball(.08, (.42, d / 2 - .05, H0 + 1.48), mat('#ffd23f', emit=3))
    for (x, z) in ((-.35, H0 + .55), (.28, H0 + .8)): prism(star_pts(.1, .045), .04, (x, d / 2 - w * .3, z), mat('#ffd23f', emit=2.5))
    for x in (-w / 2 + .42, w / 2 - .42): window(x, .7, .44, .54, round_top=True)
    door(0, .56, .74); return badge(0, H0 + .3, front=d / 2 - w * .38 - .02, r=.27)
def b_concert(b, w):
    d, h = 1.4, 2.3; body(w, d, h, b['col'])
    box(w + .24, d + .24, .18, (0, d / 2, h + .09), mat('#3a1170'), .04)
    for x in (-2.15, -1.45, 1.45, 2.15): cyl(.1, h - .2, (x, -.16, (h - .2) / 2), mat('#f6eeff', rough=.35), verts=20)
    box(w - .3, d - .3, .06, (0, d / 2, h + .2), mat('#4a1a86'), .03)
    for z in (.85, 1.65):
        for x in (1.18, 1.8): window(x, z, .28, .46, round_top=True, cross=False); window(-x, z, .28, .46, round_top=True, cross=False)
    box(2.0, .44, .5, (0, -.26, 1.42), mat('#2a0b55'), .04)                          # marquee with bulbs
    for i in range(15):
        x = -.92 + i * 1.84 / 14
        for z in (1.21, 1.63): ball(.035, (x, -.5, z), mat('#ffd23f' if (i + (z > 1.4)) % 2 else '#fff6d8', emit=7)); MARKS.append(('bulb', Vector((x, -.54, z)), .07, .07))
    box(1.6, .06, .26, (0, -.49, 1.42), mat('#fff3e0', emit=.9), .02)
    door(0, .9, .82)
    box(2.4, .8, .1, (0, -.42, .05), mat('#7a68b0'), .03)
    box(2.3, .3, .5, (0, d * .5, h + .42), mat(b['roof'], emit=.5), .07)              # roof sign with a big star
    prism(star_pts(.55, .24), .2, (0, d * .5 - .25, h + .78), mat('#ffd23f', emit=1.3), bevel=.03)
    for x in (-.85, .85): prism(star_pts(.16, .07), .06, (x, d * .5 - .2, h + .42), mat('#ffffff', emit=2.5))
    return empty('badge', (0, -.53, 1.42))
def b_salon(b, w):
    d = 1.0; body(w, d, H0, b['col'])
    box(w + .26, d + .26, .2, (0, d / 2, H0 + .1), mat('#ffffff', rough=.3), .08)      # roof like icing
    cols = ['#ff4fa3', '#ffd23f', '#a66bff', '#5ee07a', '#ff7a3d', '#ff4fa3', '#ffd23f']
    for i in range(7): ball(.09, (-w / 2 - .02 + i * (w + .04) / 6, -.14, H0 - .02 - (i % 2) * .08), mat('#ffffff', rough=.3), scale=(1, .7, 1.6))
    ball(.36, (0, d / 2 - .1, H0 + .3), mat('#f4e0b0', rough=.5), scale=(1.5, .9, .3))  # paint palette
    for i, c in enumerate(cols[:5]): ball(.07, (-.34 + i * .17, d / 2 - .25, H0 + .4), mat(c, rough=.3))
    for x in (-w / 2 + .42, w / 2 - .42):
        disc(.27, (x, -.02, .72), mat(INK), .1); disc(.22, (x, -.06, .72), mat(WIN, emit=2.6)); MARKS.append(('win', Vector((x, -.08, .72)), .44, .44))
    cyl(.035, .9, (w / 2 + .1, -.12, .55), mat('#8a5a3a'), rot=(0, math.radians(-14), 0), verts=12)   # big brush
    cyl(.08, .26, (w / 2 + .21, -.12, 1.08), mat('#ff4fa3', rough=.4), rot=(0, math.radians(-14), 0), r2=.03)
    door(0, .56, .74); return badge(0, 1.34)
def wand(cx, z, front, s=1.0):
    cyl(.035 * s, .9 * s, (cx, front, z), mat('#f6eeff'), rot=(0, math.radians(-20), 0), verts=12)
    prism(star_pts(.2 * s, .09 * s), .08, (cx + .17 * s, front - .04, z + .44 * s), mat('#ffd23f', emit=2))
def b_gearshop(b, w):
    d = 1.0; body(w, d, H0, b['col'])
    for i in range(3):                                                                  # saw-tooth workshop roof
        x0 = -w / 2 + i * w / 3
        prism([(0, 0), (w / 3, 0), (w / 3, .5)], d, (x0, 0, H0), mat(b['roof']), bevel=.02)
        box(.05, d - .12, .4, (x0 + w / 3 - .045, d / 2, H0 + .25), mat(WIN, emit=2), 0)
    wand(w / 2 - .25, .95, -.12)
    for (x, z) in ((-w / 2 + .3, 1.32), (w / 2 - .55, 1.42)): prism(star_pts(.07, .03), .03, (x, -.04, z), mat('#ffffff', emit=2.5))
    window(-w / 2 + .44, .66, .5, .6); mini_awning(-w / 2 + .44, 1.12, .66, '#ffffff', b['roof'])
    door(0, .56, .74); return badge(0, 1.34)
def b_house(b, w):
    d = 1.0; body(w, d, H0 - .1, b['col']); gable(w, d, H0 - .1, .95, b['roof'])
    box(.26, .26, .7, (w / 2 - .5, d / 2 + .1, H0 + .5), mat('#c2185b'), .03)
    prism(heart_pts(.24), .06, (0, -.2, H0 + .25), mat('#ff4fa3', emit=1.6), bevel=.01)
    for x in (-w / 2 + .44, w / 2 - .44): window(x, .74, .46, .5, round_top=True); flower_box(x, .42, .6)
    door(0, .56, .74, frame='#c2185b'); return empty('badge', (0, -.27, H0 + .25))
def b_petshop(b, w):
    d = 1.0; body(w, d, 1.3, b['col']); gable(w, d, 1.3, 1.15, b['roof'], over=.22)       # a big dog-house
    disc(.48, (0, -.02, .5), mat('#1f4a3a'), .1); box(.96, .1, .5, (0, -.02, .25), mat('#1f4a3a'), 0)
    box(.66, .06, .5, (0, -.07, .25), mat('#ffb877', emit=2.8), .01); disc(.33, (0, -.07, .5), mat('#ffc98a', emit=2.8))
    box(1.0, .4, .07, (0, -.18, .035), mat('#3a2a5a'), .02); MARKS.append(('door', Vector((0, -.1, .42)), .66, .83))
    for x in (-.2, .2): ball(.09, (x, -.3, 2.08), mat('#ffffff', rough=.4))             # bone on the gable
    box(.4, .09, .1, (0, -.3, 2.08), mat('#ffffff', rough=.4), .04)
    for x, z in ((-w / 2 + .32, .45), (-w / 2 + .5, .8), (w / 2 - .36, .62)):            # paw prints
        ball(.08, (x, -.02, z), mat('#2fa86a'), scale=(1, .3, .85))
        for k in range(3): ball(.032, (x - .065 + k * .065, -.02, z + .11), mat('#2fa86a'), scale=(1, .3, 1))
    return badge(0, 1.64, front=-.22, r=.28)
def b_townhall(b, w):
    d, h = 1.2, 1.78; body(w, d, h, b['col'])
    box(w + .2, d + .2, .14, (0, d / 2, h + .07), mat('#ffffff', rough=.4), .03)
    prism([(-w / 2 - .1, 0), (w / 2 + .1, 0), (0, .45)], .3, (0, -.28, h + .14), mat(b['roof']), bevel=.02)
    for i in range(6):
        x = -w / 2 + .3 + i * (w - .6) / 5
        if abs(x) < .6: continue
        cyl(.09, h - .08, (x, -.14, (h - .08) / 2), mat('#ffffff', rough=.35), verts=20)
    box(.76, .76, .9, (0, d / 2 + .1, h + .55), mat(b['col']), .04)                      # clock tower
    prism([(-.48, 0), (.48, 0), (0, .4)], .86, (0, d / 2 - .33, h + 1.0), mat(b['roof']), bevel=.02)
    disc(.25, (0, d / 2 - .32, h + .7), mat('#ffd23f', emit=1.4), .06)
    box(.035, .03, .17, (0, d / 2 - .37, h + .77), mat(INK), 0); box(.13, .03, .035, (.06, d / 2 - .37, h + .7), mat(INK), 0)
    cyl(.02, .36, (0, d / 2 - .1, h + 1.54), mat('#cfd8e8'), verts=8); box(.26, .02, .16, (.14, d / 2 - .1, h + 1.64), mat('#ff4fa3', emit=.6), .01)
    for x in (-w / 2 + .72, w / 2 - .72): window(x, .74, .4, .54)
    door(0, .76, .6); box(2.0, .7, .08, (0, -.36, .04), mat('#d8ccf0'), .02)
    return badge(0, 1.36, front=-.02)
def b_sparkle(b, w):
    d = 1.0; body(w, d, H0, b['col'])
    box(w + .2, d + .2, .14, (0, d / 2, H0 + .07), mat(b['roof']), .03)
    cyl(.2, .16, (0, d / 2, H0 + .22), mat(shade(b['roof'], .8)), verts=24)                  # a giant gem on the roof
    cyl(.02, .62, (0, d / 2, H0 + .55), mat('#ff4fa3', emit=.5, rough=.15), r2=.42, verts=8)
    cyl(.42, .2, (0, d / 2, H0 + .96), mat('#ff86c0', emit=.6, rough=.15), r2=.24, verts=8)
    prism(star_pts(.12, .04, 4), .03, (.3, d / 2 - .45, H0 + 1.05), mat('#ffffff', emit=3))
    for i, (x, z, s) in enumerate([(-.95, 1.46, .1), (.98, 1.3, .08), (-.6, .25, .07), (.8, .3, .09), (.75, H0 + .55, .09), (-.75, H0 + .45, .1)]):
        prism(star_pts(s, s * .42), .04, (x, -.08 if z < H0 else d / 2, z), mat(['#ffffff', '#ff4fa3', '#5566e6'][i % 3], emit=2.5))
    for x in (-w / 2 + .44, w / 2 - .44): window(x, .66, .54, .62); mini_awning(x, 1.12, .7, '#ffffff', b['roof'])
    door(0, .56, .74); return badge(0, 1.36)
def b_radio(b, w):
    d = 1.0; body(w, d, H0, b['col'])
    box(w + .2, d + .2, .14, (0, d / 2, H0 + .07), mat(b['roof']), .03)
    ax = w / 2 - .45
    for k in range(3):                                                                  # lattice antenna
        t0, t1 = k / 3, (k + 1) / 3
        for sx in (-1, 1):
            box(.035, .035, .5, (ax + sx * .16 * (1 - (t0 + t1) / 2), d / 2, H0 + .14 + (k + .5) * .48), mat('#e6ecf6', metal=.4, rough=.35), 0, rot=(0, sx * math.radians(9), 0))
        box(.32 * (1 - t0), .035, .035, (ax, d / 2, H0 + .14 + k * .48), mat('#e6ecf6', metal=.4), 0)
    ball(.09, (ax, d / 2, H0 + 1.62), mat('#ff3d5a', emit=6)); MARKS.append(('blink', Vector((ax, d / 2 - .1, H0 + 1.62)), .2, .2))
    for r in (.2, .32): torus(r, .014, (ax, d / 2, H0 + 1.62), mat('#ff86c0', emit=2.5), rot=(math.pi / 2, 0, 0))
    disc(.3, (-w / 2 + .46, -.02, .72), mat(INK), .1); disc(.2, (-w / 2 + .46, -.07, .72), mat('#3fe0ff', emit=1.3)); disc(.07, (-w / 2 + .46, -.1, .72), mat(INK))
    window(w / 2 - .44, .7, .44, .56)
    door(0, .56, .74); return badge(0, 1.34)
BUILDERS = dict(boutique=b_boutique, hats=b_hats, concert=b_concert, salon=b_salon, gearshop=b_gearshop, house=b_house, petshop=b_petshop, townhall=b_townhall, sparkle=b_sparkle, radio=b_radio)

def p_tree():
    cyl(.07, .5, (0, 0, .25), mat('#6a4632'), verts=12)
    for (x, y, z, r, c) in [(0, 0, .72, .36, '#1f7a5e'), (-.2, -.06, .86, .25, '#2a9a70'), (.18, -.08, .98, .24, '#3ab884'), (0, .04, 1.1, .21, '#2a9a70')]:
        ball(r, (x, y, z), mat(c, rough=.7), scale=(1, 1, .92))
    for (x, z) in [(-.27, .8), (.25, .88), (0, 1.27), (-.12, 1.02), (.3, 1.08)]: ball(.045, (x, -.3, z), mat('#ff86c0', emit=.8))
def p_lamp():
    cyl(.03, 1.15, (0, 0, .575), mat('#3a2f5a', metal=.3, rough=.4), verts=12); cyl(.08, .06, (0, 0, .03), mat('#3a2f5a'))
    ball(.1, (0, 0, 1.22), mat('#fff3c4', emit=9)); cyl(.12, .05, (0, 0, 1.34), mat('#3a2f5a'), r2=.03)
def p_fount():
    cyl(.95, .28, (0, 0, .14), mat('#b8a8e8', rough=.4), verts=64, bevel=.04); torus(.95, .07, (0, 0, .28), mat('#ddd2ff', rough=.3))
    cyl(.88, .04, (0, 0, .26), mat('#3fd0ff', emit=.8, rough=.05), verts=64)
    cyl(.12, .7, (0, 0, .62), mat('#ddd2ff'), verts=20); cyl(.42, .1, (0, 0, .97), mat('#ddd2ff'), verts=40, r2=.32)
    cyl(.34, .03, (0, 0, 1.02), mat('#3fd0ff', emit=1.0), verts=40)
PROPS = dict(tree=p_tree, lamp=p_lamp, fount=p_fount)

# ---------------- rendering ----------------
UP = Vector((0, math.sin(TILT), math.cos(TILT)))      # screen-up direction of the tilted camera
VIEW = Vector((0, math.cos(TILT), -math.sin(TILT)))   # direction the camera looks
def cam_tilted():
    cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('cam', cd); bpy.context.scene.collection.objects.link(cam)
    cam.rotation_euler = (math.pi / 2 - TILT, 0, 0); bpy.context.scene.camera = cam; return cam
def sprite_bounds(objs):
    xs, ys = [], []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.type != 'MESH': continue
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        for v in me.vertices:
            p = o.matrix_world @ v.co; xs.append(p.x); ys.append(p.dot(UP))
        ev.to_mesh_clear()
    return min(xs), max(xs), min(ys), max(ys)
def render_sprite(name, objs, anchor, badge=None, pad=.1):
    x0, x1, y0, y1 = sprite_bounds(objs); x0 -= pad; x1 += pad; y0 -= pad; y1 += pad
    ppu = SPR * 100; wpx = int(math.ceil((x1 - x0) * ppu)); hpx = int(math.ceil((y1 - y0) * ppu))
    sc = bpy.context.scene; cam = sc.camera
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = wpx, hpx, 100
    cam.data.ortho_scale = max(wpx, hpx) / ppu
    cam.location = Vector(((x0 + x1) / 2, 0, 0)) + UP * ((y0 + y1) / 2) - VIEW * 60; cam.data.clip_end = 200
    def px(p): p = Vector(p); return [round((p.x - x0) * ppu, 1), round((y1 - p.dot(UP)) * ppu, 1)]
    meta = dict(file=f'{name}.webp', w=wpx, h=hpx, scale=SPR, anchor=px(anchor))
    if badge is not None: meta['badge'] = px(badge)
    if MARKS:
        org = Vector(anchor)
        meta['marks'] = [[k] + px(org + p) + [round(w * ppu, 1), round(h * math.cos(TILT) * ppu, 1)] for (k, p, w, h) in MARKS]
    path = os.path.join(OUT, name + '.png'); sc.render.filepath = path
    bpy.ops.render.render(write_still=True); to_webp(path); return meta
def to_webp(path, q=86):
    try:
        from PIL import Image
        Image.open(path).save(path[:-4] + '.webp', 'WEBP', quality=q, method=6); os.remove(path)
    except Exception as e:
        print('webp conversion skipped (keeping PNG):', e)

def in_coll(name, fn, at):
    global COLL
    COLL = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(COLL)
    res = fn()
    for o in COLL.objects:
        if o.parent is None: o.location += at
    objs = list(COLL.objects); COLL = None
    return objs, res

def render_ground():
    """Top-down town floor: moonlight from high above, warm pools under the lamps and in front of each door,
    and a cyan glow round the fountain. No world light, so no grain. Trees and buildings get their soft
    shadows from the game, drawn under each sprite."""
    sc = reset(outline=False)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.0
    def sun(energy, col, rot, angle):
        d = bpy.data.lights.new('sun', 'SUN'); d.energy = energy; d.color = col; d.angle = math.radians(angle)
        o = bpy.data.objects.new('sun', d); sc.collection.objects.link(o); o.rotation_euler = [math.radians(v) for v in rot]
    sun(2.2, (0.86, 0.82, 1.0), (16, 0, -25), 6)
    def point(loc, power, col, r=.1):
        d = bpy.data.lights.new('pt', 'POINT'); d.energy = power; d.color = hexc(col)[:3]; d.shadow_soft_size = r
        o = bpy.data.objects.new('pt', d); sc.collection.objects.link(o); o.location = loc
    for b in BLD:                                   # find each door without keeping the building
        global COLL
        COLL = bpy.data.collections.new('tmp'); sc.collection.children.link(COLL); BUILDERS[b['id']](b, b['w'] / 100)
        doors = [p for (k, p, w, h) in MARKS if k == 'door']; MARKS.clear()
        for o in list(COLL.objects): bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(COLL); COLL = None
        for p in doors: point(W(b['x'] + b['w'] / 2, b['y'] + b['h']) + Vector((p.x, -.45, .55)), 80, '#ffb877', .2)
    for (x, y) in LAMPS: point(W(x, y, 1.15), 170, '#ffe3a0', .08)
    point(W(FOUNT['x'], FOUNT['y'], .7), 30, '#7fe7ff', .3)
    floor()
    cd = bpy.data.cameras.new('top'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('top', cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = W(TW / 2, TH / 2, 40); cam.data.ortho_scale = TW / 100; cam.data.clip_end = 100
    sc.render.resolution_x, sc.render.resolution_y = TW, TH
    path = os.path.join(OUT, 'ground.png'); sc.render.filepath = path; bpy.ops.render.render(write_still=True); to_webp(path, 86)
    return dict(file='ground.webp', w=TW, h=TH, scale=1)

class Batch:
    """Many small boxes and balls merged into one mesh per material (thousands of separate objects are slow)."""
    def __init__(self): self.bms = {}
    def bm(self, m):
        if m.name not in self.bms: self.bms[m.name] = (bmesh.new(), m)
        return self.bms[m.name][0]
    def box(self, x0, y0, x1, y1, z, th, m):
        bmesh.ops.create_cube(self.bm(m), size=1, matrix=Matrix.Translation(W((x0 + x1) / 2, (y0 + y1) / 2, z - th / 2)) @ Matrix.Diagonal(((x1 - x0) / 100, (y1 - y0) / 100, th, 1)))
    def ball(self, r, loc, m, scale=(1, 1, 1)):
        bmesh.ops.create_uvsphere(self.bm(m), u_segments=12, v_segments=6, radius=r, matrix=Matrix.Translation(loc) @ Matrix.Diagonal((*scale, 1)))
    def done(self):
        for name, (bm, m) in self.bms.items():
            me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
            for pl in me.polygons: pl.use_smooth = True
            o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)

def floor():
    B = Batch()
    def slab(x0, y0, x1, y1, col, z=0.0, rough=.8, th=.02, emit=0.0):
        B.box(x0, y0, x1, y1, z, th, mat(col, rough=1.0, emit=emit, spec=0.0))
    slab(-100, 520, TW + 100, TH + 100, '#1e1438', z=0)                                  # base (everything below the skyline)
    slab(0, 742, RIGHT + 40, 1150, '#2f6152', z=.001)                                    # lawn between the streets
    for (y0, y1) in ((540, 742), (1150, 1376)):
        slab(-100, y0, RIGHT + 40, y1, '#b9a8de', z=.002, rough=.6)                      # sidewalks
        slab(-100, y0 + 16, RIGHT + 40, y1 - 16, '#2b2350', z=.004, rough=.85)            # road
        slab(-100, y0 + 16, RIGHT + 40, y0 + 22, '#8e7cc0', z=.005); slab(-100, y1 - 22, RIGHT + 40, y1 - 16, '#8e7cc0', z=.005)   # curbs
        for x in range(20, RIGHT, 90): slab(x, (y0 + y1) / 2 - 3, x + 46, (y0 + y1) / 2 + 3, '#ffd23f', z=.006, rough=.5, emit=.15)
        for x in range(-100, RIGHT + 40, 48):                                             # sidewalk seams
            slab(x, y0, x + 2, y0 + 16, '#9d8cc6', z=.003); slab(x, y1 - 16, x + 2, y1, '#9d8cc6', z=.003)
    for cx in (620, 1100, 1640):                                                          # crosswalks
        for i in range(7):
            for (y0, y1) in ((566, 716), (1176, 1350)): slab(cx - 84 + i * 26, y0, cx - 70 + i * 26, y1, '#efe6ff', z=.007, rough=.5)
    bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=.02, location=W(1100, 830, .002), vertices=128); o = bpy.context.object; o.scale = (2.45, 1.36, 1); put(o, mat('#b9a8de', rough=1.0, spec=0.0))
    bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=.02, location=W(1100, 830, .004), vertices=128); o = bpy.context.object; o.scale = (2.3, 1.24, 1); put(o, mat('#d6c8f6', rough=1.0, spec=0.0))
    for k in range(3):                                                                    # tile rings on the plaza
        bpy.ops.mesh.primitive_torus_add(major_radius=1.25 + k * .32, minor_radius=.012, location=W(1100, 830, .006)); o = bpy.context.object; o.scale = (1.6, .9, .1); put(o, mat('#b9a8de', rough=1.0, spec=0.0))
    slab(1070, 742, 1130, 1150, '#d6c8f6', z=.003, rough=.6)
    rnd = random.Random(3)
    for (x, y) in ((420, 790), (760, 1080), (1460, 1080), (1880, 790), (250, 1080), (2000, 1090)):   # flower beds
        bpy.ops.mesh.primitive_cylinder_add(radius=.5, depth=.05, location=W(x, y, .02), vertices=40); o = bpy.context.object; o.scale = (1.3, .6, 1); put(o, mat('#3a2a20', rough=1.0, spec=0.0))
        for k in range(9): B.ball(.045, W(x - 50 + rnd.uniform(0, 100), y - 18 + rnd.uniform(0, 36), .06), mat(rnd.choice(['#ff4fa3', '#ffd23f', '#ffffff', '#a66bff']), emit=.4))
    for k in range(160):                                                                  # grass tufts
        x, y = rnd.uniform(20, RIGHT), rnd.uniform(760, 1140)
        if abs(x - 1100) < 270 and abs(y - 830) < 150: continue
        B.ball(.05, W(x, y, .01), mat(rnd.choice(['#3a7262', '#44806c', '#28503f'])), scale=(1.4, 1, .25))
    slab(RIGHT + 40, 556, TW + 100, 740, '#4a2a6a', z=.003)                               # path to the Candy Lane gate
    B.done()

def render_sky():
    """Night sky behind the top row: gradient, stars, a crescent moon and a far skyline (world y 0..560)."""
    sc = reset(outline=False); sc.render.film_transparent = False
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.0
    rnd = random.Random(7); H = 5.6
    me = bpy.data.meshes.new('sky'); bm = bmesh.new()
    for (x, z) in ((-.5, 0), (TW / 100 + .5, 0), (TW / 100 + .5, H + .5), (-.5, H + .5)): bm.verts.new((x, 6, z))
    bm.faces.new(bm.verts); bm.to_mesh(me); o = bpy.data.objects.new('sky', me); sc.collection.objects.link(o)
    m = bpy.data.materials.new('skym'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); ramp = nt.nodes.new('ShaderNodeValToRGB')
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); mp = nt.nodes.new('ShaderNodeMapRange')
    mp.inputs['From Min'].default_value = 0; mp.inputs['From Max'].default_value = H
    ramp.color_ramp.elements[0].color = hexc('#4a1e6e'); ramp.color_ramp.elements[1].color = hexc('#0d0524')
    e = ramp.color_ramp.elements.new(.35); e.color = hexc('#24104a')
    nt.links.new(tc.outputs['Object'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mp.inputs['Value']); nt.links.new(mp.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0]); o.data.materials.append(m)
    for i in range(220):
        r = rnd.choice((.008, .01, .012, .016, .022)); ball(r, (rnd.uniform(0, TW / 100), 5.5, rnd.uniform(1.2, H)), mat('#fff6d8', emit=rnd.uniform(2, 6)))
    R, r, ox, oz = .42, .36, .2, .12                                                      # crescent moon, cut as a flat shape
    pts = [(R * math.cos(a), R * math.sin(a)) for a in (i / 96 * 2 * math.pi for i in range(96))]
    out = [p for p in pts if (p[0] - ox) ** 2 + (p[1] - oz) ** 2 > r * r]
    k0 = max(range(len(pts)), key=lambda i: pts[i] in out and pts[i - 1] not in out); out = pts[k0:] + pts[:k0]; out = [p for p in out if (p[0] - ox) ** 2 + (p[1] - oz) ** 2 > r * r]
    a0, a1 = math.atan2(out[-1][1] - oz, out[-1][0] - ox), math.atan2(out[0][1] - oz, out[0][0] - ox)
    if a1 > a0: a1 -= 2 * math.pi    # walk the inner circle clockwise, through the part inside the moon
    inner = [(ox + r * math.cos(a0 + (a1 - a0) * j / 40), oz + r * math.sin(a0 + (a1 - a0) * j / 40)) for j in range(1, 40)]
    prism(out + inner, .05, (19.6, 5.4, 4.6), mat('#fff1c8', emit=2.4), bevel=0)
    o = disc(1.0, (19.6, 5.9, 4.6), None, .01); hm = bpy.data.materials.new('halo'); hm.use_nodes = True; nt = hm.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = .45
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = hexc('#ffe9b0'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); ad = nt.nodes.new('ShaderNodeAddShader'); out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tc.outputs['Object'], gr.inputs[0]); nt.links.new(gr.outputs[1], pw.inputs[0]); nt.links.new(pw.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], em.inputs[1])
    nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs[0]); o.data.materials.append(hm)   # soft glow, behind the moon
    for layer, (y, col, hmin, hmax, step) in enumerate(((5.2, '#3a1e70', 1.4, 3.0, .5), (5.0, '#26124e', .9, 2.2, .36))):
        x = -.2
        while x < TW / 100 + .3:
            w = rnd.uniform(step * .7, step * 1.4); h = rnd.uniform(hmin, hmax)
            box(w, .1, h, (x + w / 2, y, h / 2), mat(col, emit=1.0), 0)
            if rnd.random() < .25: cyl(.015, .4, (x + w / 2, y, h + .2), mat(col, emit=1.0), verts=6); ball(.02, (x + w / 2, y - .05, h + .4), mat('#ff3d5a', emit=4))
            for k in range(int(h * 4)):
                for j in range(max(1, int(w / .16))):
                    if rnd.random() < .22: box(.045, .02, .06, (x + .08 + j * .16, y - .06, .25 + k * .25), mat(rnd.choice(('#ffd27a', '#ff9ad0', '#a8dcff')), emit=2.2 if layer else 1.4), 0)
            x += w + rnd.uniform(0, .08)
    cd = bpy.data.cameras.new('front'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('front', cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.rotation_euler = (math.pi / 2, 0, 0); cam.location = (TW / 200, -20, H / 2); cam.data.ortho_scale = TW / 100
    sc.render.resolution_x, sc.render.resolution_y = TW, int(H * 100)
    path = os.path.join(OUT, 'sky.png'); sc.render.filepath = path; bpy.ops.render.render(write_still=True); to_webp(path, 82)
    return dict(file='sky.webp', w=TW, h=int(H * 100), scale=1)

def main():
    meta_path = os.path.join(OUT, 'town.json')
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
    want = lambda n: not ONLY or n in ONLY
    for b in BLD:
        if not want(b['id']): continue
        reset(); lights(); cam_tilted()
        objs, bd = in_coll(b['id'], lambda b=b: BUILDERS[b['id']](b, b['w'] / 100), Vector((0, 0, 0)))
        meta['b-' + b['id']] = render_sprite('b-' + b['id'], objs, (0, 0, 0), bd.location)
    for name, fn in PROPS.items():
        if not want(name): continue
        reset(); lights(); cam_tilted()
        objs, _ = in_coll(name, fn, Vector((0, 0, 0)))
        meta[name] = render_sprite(name, objs, (0, 0, 0))
    if want('sky'): meta['sky'] = render_sky()
    if want('ground'): meta['ground'] = render_ground()
    json.dump(meta, open(meta_path, 'w'), indent=1)
    print('wrote', meta_path)

main()
