"""Original cup and medal for Lomba Tracker.

Needs bpy 5.3 and archivo-black.ttf, a static Archivo cut (wght 900, wdth 85).
Usage: python scene.py cup|gold|blank out.png width height samples [frame height] [shift]
"""
import bpy, math, sys
from mathutils import Vector
what, out, W, H, S = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
FONT = "archivo-black.ttf"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, color, metal=1.0, rough=0.18, bump=0.0, scale=60):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    if bump:
        t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 6
        u = n.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .01
        m.node_tree.links.new(t.outputs["Fac"], u.inputs["Height"]); m.node_tree.links.new(u.outputs["Normal"], b.inputs["Normal"])
    return m

GOLD = mat("gold", (1.0, .80, .36), rough=.13)
SATIN = mat("satin", (1.0, .80, .36), rough=.27, bump=.07, scale=70)
SILVER = mat("silver", (.86, .87, .89), rough=.16)
SILVERSATIN = mat("silversatin", (.78, .79, .82), rough=.28, bump=.07, scale=70)
STONE = mat("stone", (.012, .010, .011), metal=0, rough=.12)
RED = mat("red", (.36, .006, .010), metal=0, rough=.62, bump=.35, scale=240)
WHITE = mat("white", (.70, .68, .66), metal=0, rough=.65, bump=.35, scale=240)

def mesh(name, verts, faces, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.validate(); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m)
    if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(38))
    return o

def spline(pts, n=10):
    """Catmull-Rom through profile points, a point given twice stays a hard edge."""
    r = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        if a == b: r.append(a); continue
        p, q = pts[max(i - 1, 0)], pts[min(i + 2, len(pts) - 1)]
        for k in range(n):
            t = k / n
            r.append(tuple(.5 * (2*a[j] + (b[j]-p[j])*t + (2*p[j]-5*a[j]+4*b[j]-q[j])*t*t + (3*a[j]-p[j]-3*b[j]+q[j])*t**3) for j in (0, 1)))
    return r + [pts[-1]]

def lathe(name, prof, m, seg=256, flute=None):
    v, f = [], []
    for r, z in prof:
        for i in range(seg):
            a = 2 * math.pi * i / seg; k = 1
            if flute:
                n, z0, z1, d = flute
                if z0 < z < z1: k = 1 + d * math.sin(math.pi * (z - z0) / (z1 - z0)) ** .6 * (abs(math.sin(n * a / 2)) - .35)
            v.append((r * k * math.cos(a), r * k * math.sin(a), z))
    for j in range(len(prof) - 1):
        for i in range(seg):
            f.append((j*seg+i, j*seg+(i+1) % seg, (j+1)*seg+(i+1) % seg, (j+1)*seg+i))
    return mesh(name, v, f, m)

def tube(pts, radii, m, seg=32):
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 1; c.bevel_resolution = 10; c.resolution_u = 24; c.use_fill_caps = True
    s = c.splines.new("NURBS"); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 4
    for p, q, r in zip(s.points, pts, radii): p.co = (*q, 1); p.radius = r
    o = bpy.data.objects.new("t", c); sc.collection.objects.link(o); c.materials.append(m); return o

def text(body, size, depth, bevel, m, loc, rot=(math.pi/2, 0, 0)):
    c = bpy.data.curves.new("x", "FONT"); c.body = body; c.size = size; c.extrude = depth; c.bevel_depth = bevel; c.bevel_resolution = 4
    c.align_x = "CENTER"; c.align_y = "CENTER"; c.font = bpy.data.fonts.load(FONT)
    o = bpy.data.objects.new("x", c); sc.collection.objects.link(o); c.materials.append(m); o.location = loc; o.rotation_euler = rot; return o

def poly(points, depth, bevel, m, loc, rot=(math.pi/2, 0, 0)):
    c = bpy.data.curves.new("p", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = depth; c.bevel_depth = bevel; c.bevel_resolution = 3
    s = c.splines.new("POLY"); s.points.add(len(points) - 1); s.use_cyclic_u = True
    for p, q in zip(s.points, points): p.co = (*q, 0, 1)
    o = bpy.data.objects.new("p", c); sc.collection.objects.link(o); c.materials.append(m); o.location = loc; o.rotation_euler = rot; return o

def leaf(n=14, l=.30, w=.075):
    a = [(w * math.sin(math.pi * i / n) ** .8 * (1 - .25 * i / n), l * i / n) for i in range(n + 1)]
    return a + [(-x, y) for x, y in a[1:-1][::-1]]

if what == "cup":
    base = [(0, 0), (.98, 0), (.98, 0), (.98, .05), (.98, .05), (.93, .09), (.93, .09), (.93, .56), (.93, .56), (.89, .60), (.89, .60), (0, .60)]
    lathe("plinth", base, STONE)
    foot = spline([(.80, .60), (.80, .60), (.80, .66), (.74, .72), (.60, .76), (.40, .84), (.24, 1.0), (.165, 1.22), (.15, 1.42), (.15, 1.42), (.235, 1.45), (.265, 1.52), (.235, 1.59), (.15, 1.62), (.15, 1.62), (.145, 1.74), (.19, 1.90), (.19, 1.90), (.29, 1.93), (.30, 1.97), (.29, 2.01)])
    lathe("foot", foot, GOLD)
    bowl = spline([(.22, 2.00), (.52, 2.06), (.80, 2.24), (.965, 2.52), (1.01, 2.80), (1.01, 2.80), (1.045, 2.82), (1.045, 2.88), (1.01, 2.90), (1.01, 2.90), (1.02, 3.25), (1.07, 3.62), (1.16, 3.95), (1.16, 3.95), (1.215, 3.97), (1.225, 4.01), (1.205, 4.05), (1.15, 4.055), (1.12, 4.02), (1.12, 4.02), (1.04, 3.62), (.98, 3.2), (.95, 2.8), (.7, 2.3), (0, 2.12)])
    lathe("bowl", bowl, GOLD, seg=720, flute=(24, 2.03, 2.81, .055))
    for sgn in (1, -1):
        p = [(1.00, 2.62), (1.18, 2.52), (1.62, 2.66), (1.92, 3.20), (1.90, 3.78), (1.55, 4.10), (1.26, 3.92), (1.30, 3.66), (1.46, 3.70), (1.47, 3.82)]
        tube([(sgn * x, 0, z) for x, z in p], [.105, .085, .080, .088, .092, .080, .066, .054, .048, .062], GOLD)
        b = bpy.data.meshes.new("ball"); o = bpy.data.objects.new("ball", b); sc.collection.objects.link(o)
        import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=.085); bm.to_mesh(b); bm.free(); b.materials.append(GOLD); b.shade_smooth(); o.location = (sgn * 1.47, 0, 3.80)
    # wreath and star on the bowl, laid on its curve
    R = 1.025
    def place(o, x, z, tilt=0):
        a = x / R; o.location = (R * math.sin(a), -R * math.cos(a), z); o.rotation_euler = (math.pi / 2, tilt, a)
    for sgn in (1, -1):
        for i in range(8):
            t = math.radians(-78 + i * 21); r = .37
            x, z = sgn * r * math.cos(t), 3.43 + r * math.sin(t)
            for side in (-.62, .62):
                o = poly(leaf(l=.165, w=.042), .016, .010, GOLD, (0, 0, 0)); place(o, x, z, sgn * (-t) * 1 + sgn * side * 1.0)
    star = []
    for i in range(10):
        r = .20 if i % 2 == 0 else .084; a = math.pi / 2 + i * math.pi / 5; star.append((r * math.cos(a), r * math.sin(a)))
    o = poly(star, .026, .014, GOLD, (0, 0, 0)); place(o, 0, 3.44)
    plate = [(-.40, -.13), (.40, -.13), (.40, .13), (-.40, .13)]
    o = poly(plate, .01, .008, SATIN, (0, 0, 0)); o.location = (0, -.935, .325)
    target, dist, height = Vector((0, 0, 2.06)), 13.5, 2.35
    sc_h = 4.4
else:
    M, SM = (GOLD, SATIN) if what == "gold" else (SILVER, SILVERSATIN)
    rim = spline([(0, .10), (.86, .10), (.86, .10), (.88, .13), (.93, .155), (.985, .13), (1.0, .06), (1.0, 0), (1.0, -.06), (.985, -.13), (.93, -.155), (.86, -.13), (.86, -.10), (.86, -.10), (0, -.10)], 8)
    o = lathe("disc", rim, M); o.rotation_euler = (math.pi / 2, 0, 0)
    o = lathe("field", [(0, .108), (.80, .108), (.80, .108), (.80, .09)], SM); o.rotation_euler = (math.pi / 2, 0, 0)
    for i in range(72):
        a = 2 * math.pi * i / 72; b = bpy.data.meshes.new("bead"); o = bpy.data.objects.new("bead", b); sc.collection.objects.link(o)
        import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.020); bm.to_mesh(b); bm.free(); b.materials.append(M); b.shade_smooth(); o.location = (.83 * math.cos(a), -.108, .83 * math.sin(a))
    if what == "gold":
        text("1", 1.02, .035, .018, M, (-.015, -.13, -.015))
        for sgn in (1, -1):
            for i in range(9):
                t = math.radians(-80 + i * 18.5); r = .60
                for side in (-.6, .6):
                    o = poly(leaf(l=.21, w=.046), .014, .009, M, (sgn * r * math.cos(t), -.12, r * math.sin(t))); o.rotation_euler = (math.pi / 2, -sgn * t + sgn * side, 0)
    # loop
    tube([(-.13, 0, .97), (-.20, 0, 1.12), (-.13, 0, 1.27), (.13, 0, 1.27), (.20, 0, 1.12), (.13, 0, .97)], [.045] * 6, M)
    # ribbon: a flat band through a slot ring, two tails going up out of the picture
    tube([(-.42, 0, 1.30), (-.42, 0, 1.30), (.42, 0, 1.30), (.42, 0, 1.30)], [.05] * 4, M)
    def strip(x0, x1, y0, y1, z0, z1, w, m, off=0):
        v, f = [], []; n = 60
        for i in range(n + 1):
            t = i / n; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t + .02 * math.sin(t * 7 + x0 * 9); z = z0 + (z1 - z0) * t
            v += [(x - w / 2 + off, y - .004, z), (x + w / 2 + off, y - .004, z)]
            if i: f.append((2*i-2, 2*i-1, 2*i+1, 2*i))
        return mesh("r", v, f, m)
    top = 7.2
    for x1, y0, y1 in ((-1.05, -.075, -.10), (1.05, .075, .10)):
        strip(0, x1, y0, y1, 1.30, top, .76, WHITE); strip(0, x1, y0 - .012, y1 - .012, 1.30, top, .26, RED)
    target, dist, height = Vector((0, 0, 0)), 13.5, .1
    sc_h = 2.4

cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0, -dist, height) if what == "cup" else (2.6, -dist, .9); co.rotation_euler = (target - co.location).to_track_quat("-Z", "Y").to_euler()
cam.sensor_fit = "VERTICAL"; cam.sensor_height = 24
def frame(world_h): cam.lens = 24 * (co.location - target).length / world_h
if what == "cup": frame(4.45)
else: frame(2.36 if len(sys.argv) < 7 else float(sys.argv[6])); cam.shift_y = 0 if len(sys.argv) < 8 else float(sys.argv[7])

def soft(loc, size, power, color=(1, 1, 1), aim=(0, 0, 2)):
    l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = size; l.energy = power; l.color = color
    o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(aim) - o.location).to_track_quat("-Z", "Y").to_euler(); return o
cz = 2 if what == "cup" else 0
soft((-6, -4.5, cz + 2.2), (1.7, 7), 900, (1, .96, .90), (0, 0, cz))
soft((6.6, -2.5, cz + .8), (1.0, 7), 700, (1, .93, .86), (0, 0, cz))
soft((0, -3, cz + 7), (6, 2.2), 620, (1, .98, .95), (0, 0, cz))
soft((-7.5, -13, cz + 6) if what=="cup" else (-3.2, -13, cz + 7.5), (7, 5), 330 if what=="cup" else 1150, (1, .96, .88), (0, 0, cz))
soft((2.4, -9, cz + 1.2), (.7, 4.5), 150, (1, 1, 1), (0, 0, cz))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; n = w.node_tree.nodes; L = w.node_tree.links
# the red room the metal reflects
tc = n.new("ShaderNodeTexCoord"); sep = n.new("ShaderNodeSeparateXYZ"); rmp = n.new("ShaderNodeValToRGB"); mp = n.new("ShaderNodeMapRange")
L.new(tc.outputs["Generated"], sep.inputs[0]); L.new(sep.outputs["Z"], mp.inputs["Value"]); mp.inputs["From Min"].default_value = -1
L.new(mp.outputs["Result"], rmp.inputs["Fac"]); L.new(rmp.outputs["Color"], n["Background"].inputs["Color"])
e = rmp.color_ramp.elements; e[0].color = (.07, .012, .006, 1); e[1].color = (.70, .50, .28, 1); e.new(.5).color = (.24, .10, .035, 1)
if what == "blank":
    for x, c in zip(e, ((.03, .03, .03, 1), (.10, .10, .10, 1), (.35, .34, .33, 1))): x.color = c
n["Background"].inputs["Strength"].default_value = .9

r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = W, H; r.film_transparent = True
sc.cycles.samples = S; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8; sc.cycles.device = "CPU"
sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.exposure = float(__import__("os").environ.get("EV", "0.1"))
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.filepath = out
bpy.ops.render.render(write_still=True)
