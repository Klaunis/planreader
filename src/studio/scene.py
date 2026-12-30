# Builds the home from scene.json and furniture.glb, then saves a normal .blend file next to them.
# Works in Blender 4.2 and newer. You can also open this file in Blender's Scripting tab and press Run.
import bpy, bmesh, json, math, os, sys
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() and os.path.exists(__file__) else ""
if not os.path.exists(os.path.join(HERE, "scene.json")):
    t = getattr(getattr(bpy.context, "space_data", None), "text", None)
    HERE = os.path.dirname(bpy.path.abspath(t.filepath)) if t else HERE
S = json.load(open(os.path.join(HERE, "scene.json"), encoding="utf-8"))

# ---------- a clean file ----------
for b in (bpy.data.objects, bpy.data.meshes, bpy.data.cameras, bpy.data.lights, bpy.data.materials, bpy.data.curves):
    for x in list(b):
        b.remove(x)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
sc = bpy.context.scene
sc.unit_settings.system = S.get("units", "METRIC")
sc.unit_settings.length_unit = "FEET" if S.get("units") == "IMPERIAL" else "METERS"


def coll(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or sc.collection).children.link(c)
    return c


def lin(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v) + (1.0,)


def shader(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def put(n, names, v):
    for k in names if isinstance(names, tuple) else (names,):
        if k in n.inputs:
            n.inputs[k].default_value = v
            return


MATS = {}


def mat(name, colour="#cccccc", rough=0.6, metal=0.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    p = shader(m)
    put(p, "Base Color", lin(colour))
    put(p, "Roughness", rough)
    put(p, "Metallic", metal)
    m.diffuse_color = lin(colour)
    MATS[name] = m
    return m


def paint(c):
    return mat("Wall paint " + c, c, 0.62)


def glass():
    if "Window glass" in MATS:
        return MATS["Window glass"]
    m = mat("Window glass", "#ffffff", 0.0)
    nt = m.node_tree
    nt.nodes.clear()
    out, mix, tr, gl, lw = [nt.nodes.new("ShaderNode" + k) for k in ("OutputMaterial", "MixShader", "BsdfTransparent", "BsdfGlossy", "Fresnel")]
    gl.inputs["Roughness"].default_value = 0.0
    lw.inputs["IOR"].default_value = 1.35
    for a, b in ((lw.outputs[0], mix.inputs[0]), (tr.outputs[0], mix.inputs[1]), (gl.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])):
        nt.links.new(a, b)
    for n, x in ((lw, -400), (tr, -400), (gl, -400), (mix, -200)):
        n.location.x = x
    tr.location.y, gl.location.y = -150, -300
    return m


# Floors are made from nodes at real size, so they stay sharp however close the camera goes.
def floor_mat(k):
    F = S["floors_info"][k]
    name = "Floor " + F["name"].lower()
    if name in MATS:
        return MATS[name]
    m = mat(name, F["c"], {"marble": 0.12, "tile": 0.2, "oak": 0.38, "walnut": 0.34, "carpet": 0.95, "grass": 0.95, "concrete": 0.45}.get(k, 0.4))
    nt, p = m.node_tree, shader(m)
    N = nt.nodes.new
    uv, mp = N("ShaderNodeTexCoord"), N("ShaderNodeMapping")
    nt.links.new(uv.outputs["UV"], mp.inputs[0])
    base = Vector(lin(F["c"])[:3])
    dark = lambda q: tuple(base * q) + (1,)
    if k in ("oak", "walnut", "tile", "stone", "terra", "check", "marble"):
        b, wood = N("ShaderNodeTexBrick"), k in ("oak", "walnut")
        size = 0.14 if wood else F["size"] / (2 if k == "check" else 1)
        b.offset = 0.37 if wood else 0.0
        b.squash = 1
        put(b, "Scale", 1.0)
        put(b, "Brick Width", 1.4 if wood else size)
        put(b, "Row Height", size)
        put(b, "Mortar Size", 0.0012 if wood else 0.0015 if k == "marble" else 0.002)
        put(b, "Mortar Smooth", 0.1)
        put(b, "Color1", dark(0.82 if wood else 0.97) if k != "check" else dark(1))
        put(b, "Color2", dark(1.12 if wood else 1.0) if k != "check" else (0.03, 0.035, 0.04, 1))
        put(b, "Mortar", dark(0.35 if wood else 0.72))
        nt.links.new(mp.outputs[0], b.inputs["Vector"])
        col = b.outputs["Color"]
        if k == "check":
            c = N("ShaderNodeTexChecker")
            put(c, "Scale", 1 / size)
            put(c, "Color1", dark(1))
            put(c, "Color2", (0.03, 0.035, 0.04, 1))
            nt.links.new(mp.outputs[0], c.inputs["Vector"])
            col = c.outputs["Color"]
        if wood or k in ("marble", "stone", "terra"):
            n, mm, mx = N("ShaderNodeTexNoise"), N("ShaderNodeMapping"), N("ShaderNodeMixRGB")
            mm.inputs["Scale"].default_value = (1.2, 22, 1) if wood else (1, 1, 1)
            put(n, "Scale", 2.2 if wood else 1.6 if k == "marble" else 7)
            put(n, "Detail", 9)
            put(n, "Distortion", 0.6 if wood else 2.6 if k == "marble" else 0.2)
            nt.links.new(uv.outputs["UV"], mm.inputs[0])
            nt.links.new(mm.outputs[0], n.inputs["Vector"])
            r = N("ShaderNodeValToRGB")
            r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = (0.36, 0.7) if k != "marble" else (0.47, 0.53)
            lo = 0.72 if wood else 0.8 if k == "marble" else 0.88
            r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (lo, lo, lo, 1), (1, 1, 1, 1)
            nt.links.new(n.outputs[0], r.inputs[0])
            mx.blend_type = "MULTIPLY"
            mx.inputs[0].default_value = 0.8 if wood else 0.35
            nt.links.new(col, mx.inputs[1])
            nt.links.new(r.outputs[0], mx.inputs[2])
            col = mx.outputs[0]
        nt.links.new(col, p.inputs["Base Color"])
        bump = N("ShaderNodeBump")
        put(bump, "Strength", 0.25)
        put(bump, "Distance", 0.0015)
        bump.invert = True
        nt.links.new(b.outputs[1], bump.inputs["Height"])
        nt.links.new(bump.outputs[0], p.inputs["Normal"])
    else:
        n, bump = N("ShaderNodeTexNoise"), N("ShaderNodeBump")
        put(n, "Scale", 3 if k == "concrete" else 260)
        put(n, "Detail", 6)
        nt.links.new(mp.outputs[0], n.inputs["Vector"])
        put(bump, "Strength", 0.08 if k == "concrete" else 0.5)
        put(bump, "Distance", 0.004)
        nt.links.new(n.outputs[0], bump.inputs["Height"])
        nt.links.new(bump.outputs[0], p.inputs["Normal"])
    for i, n in enumerate(n for n in nt.nodes if n.type not in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL")):
        n.location = (-300 - 190 * (i % 4), 300 - 260 * (i // 4))
    return m


# ---------- building blocks. Plans go x right, y down; Blender goes x right, y up the page ----------
def obj(name, bm, c, mats=(), smooth=False, uv=True):
    if uv:
        lay = bm.loops.layers.uv.verify()
        for f in bm.faces:
            n = f.normal
            a = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops:
                q = l.vert.co
                l[lay].uv = (q.y, q.z) if a == 0 else (q.x, q.z) if a == 1 else (q.x, q.y)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    return o


def box(bm, x0, y0, z0, x1, y1, z1, M=None, mi=0):
    v = [bm.verts.new((M @ Vector(p)) if M else p) for p in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        f = bm.faces.new([v[i] for i in q])
        f.material_index = mi


def frame(w, base):
    # a = along the wall, s = across it, z = up. In Blender's hand the plan's "front" side is minus s.
    return Matrix(((w["u"], w["v"], 0, w["x"]), (-w["v"], w["u"], 0, -w["y"]), (0, 0, 1, base), (0, 0, 0, 1)))


def wall(w, base, c, colour):
    M, C, H, t = frame(w, base), w["cols"], w["h"], w["t"] / 2
    Z = [0.0, H]
    for q in C:
        if "sill" in q:
            Z += [q["sill"], q["head"]]
    Z = sorted(set(round(z, 4) for z in Z if 0 <= z <= H))
    Z = [z for i, z in enumerate(Z) if i == 0 or z - Z[i - 1] > 0.003]
    full = lambda i, j: 0 <= i < len(C) and 0 <= j < len(Z) - 1 and not ("sill" in C[i] and C[i]["sill"] - 1e-3 < (Z[j] + Z[j + 1]) / 2 < C[i]["head"] + 1e-3)
    X = [q["a"] for q in C] + [C[-1]["b"]]
    names, V, bm = [], {}, bmesh.new()

    def mi(k):
        n = colour.get(k, S["outside"])
        if n not in names:
            names.append(n)
        return names.index(n)

    def v(i, j, s):
        if (i, j, s) not in V:
            V[i, j, s] = bm.verts.new(M @ Vector((X[i], s * t, Z[j])))
        return V[i, j, s]

    for i in range(len(C)):
        f, k = mi(C[i]["f"]), mi(C[i]["k"])
        edge = f if C[i]["f"] else k
        for j in range(len(Z) - 1):
            if not full(i, j):
                continue
            Q = [((i, j, -1), (i + 1, j, -1), (i + 1, j + 1, -1), (i, j + 1, -1), f), ((i + 1, j, 1), (i, j, 1), (i, j + 1, 1), (i + 1, j + 1, 1), k)]
            if not full(i - 1, j):
                Q.append(((i, j, 1), (i, j, -1), (i, j + 1, -1), (i, j + 1, 1), edge))
            if not full(i + 1, j):
                Q.append(((i + 1, j, -1), (i + 1, j, 1), (i + 1, j + 1, 1), (i + 1, j + 1, -1), edge))
            if not full(i, j - 1):
                Q.append(((i, j, 1), (i + 1, j, 1), (i + 1, j, -1), (i, j, -1), edge))
            if not full(i, j + 1):
                Q.append(((i, j + 1, -1), (i + 1, j + 1, -1), (i + 1, j + 1, 1), (i, j + 1, 1), edge))
            for q in Q:
                fc = bm.faces.new([v(*p) for p in q[:4]])
                fc.material_index = q[4]
    bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"})
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(w["name"], bm, c, [paint(n) for n in names])


def flat(name, polys, z, c, up=True):
    bm, mats = bmesh.new(), []
    for p, m in polys:
        if m not in mats:
            mats.append(m)
        f = bm.faces.new([bm.verts.new((x, -y, z)) for x, y in p])
        f.material_index = mats.index(m)
        f.normal_update()
        if (f.normal.z > 0) != up:
            f.normal_flip()
    return obj(name, bm, c, mats)


def opening(o, base, cd, cw):
    M, a, b, s, h, t = frame(o, base), o["a"], o["b"], o["sill"], o["head"], o["t"] / 2
    metal, bm = mat("Window frame", "#4a4f52", 0.4), bmesh.new()
    if o["kind"] == "open":
        bm.free()
        return
    if o["kind"] in ("window", "tall", "vent"):
        e, d = 0.045, min(t, 0.035)
        box(bm, a, -d, s, b, d, s + e, M)
        box(bm, a, -d, h - e, b, d, h, M)
        n = max(1, round((b - a) / 0.8))
        for j in range(n + 1):
            x = min(b - e, max(a, a + (b - a) / n * j - e / 2))
            box(bm, x, -d, s + e, x + e, d, h - e, M)
        obj("Window " + o["name"], bm, cw, [metal])
        g = bmesh.new()
        box(g, a + 0.01, -0.003, s + e * 0.5, b - 0.01, 0.003, h - e * 0.5, M)
        q = obj("Glass " + o["name"], g, cw, [glass()])
        q.visible_shadow = False
        return
    if o["kind"] == "slide":
        m, e = (a + b) / 2, 0.045
        for x0, x1, y in ((a, m + 0.04, -0.03), (m - 0.04, b, 0.03)):
            for r in ((x0, 0.01, x0 + e, h - 0.02), (x1 - e, 0.01, x1, h - 0.02), (x0, 0.01, x1, 0.06), (x0, h - 0.07, x1, h - 0.02)):
                box(bm, r[0], y - 0.02, r[1], r[2], y + 0.02, r[3], M)
        obj("Sliding door " + o["name"], bm, cd, [metal])
        g = bmesh.new()
        for x0, x1, y in ((a, m + 0.04, -0.03), (m - 0.04, b, 0.03)):
            box(g, x0 + e, y - 0.003, 0.06, x1 - e, y + 0.003, h - 0.07, M)
        obj("Glass " + o["name"], g, cd, [glass()]).visible_shadow = False
        return
    jam, leaf = mat("Door frame", "#7a4f2f", 0.45), mat("Door " + o["c"], o["c"], 0.42)
    e = t + 0.008
    for r in ((a, 0, a + 0.04, h), (b - 0.04, 0, b, h), (a + 0.04, h - 0.04, b - 0.04, h)):
        box(bm, r[0], -e, r[1], r[2], e, r[3], M)
    obj("Door frame " + o["name"], bm, cd, [jam])
    # The leaf turns on its hinge: change its Z rotation to open or shut it.
    L, two = b - a - 0.08, o["kind"] == "double"
    for hx, d in ([(a + 0.04, 1), (b - 0.04, -1)] if two else [(b - 0.04, -1)] if o["flip"] else [(a + 0.04, 1)]):
        W, k = L / 2 if two else L, bmesh.new()
        lo, hi = (0, W) if d > 0 else (-W, 0)
        box(k, lo + 0.002, -0.019, 0.008, hi - 0.002, 0.019, h - 0.045)
        x = d * (W - 0.06)
        for y in (-1, 1):
            box(k, x - 0.012, min(0.019 * y, 0.055 * y), 0.99, x + 0.012, max(0.019 * y, 0.055 * y), 1.014, None, 1)
            box(k, min(x, x - d * 0.12), min(0.043 * y, 0.057 * y), 0.99, max(x, x - d * 0.12), max(0.043 * y, 0.057 * y), 1.014, None, 1)
        if o.get("bare"):
            cd = bpy.data.collections.get("Doors on the walk") or coll("Doors on the walk", ROOT)
            cd.hide_render = cd.hide_viewport = True
        q = obj("Door " + o["name"], k, cd, [leaf, mat("Metal", "#b4bcbe", 0.28, 1.0)])
        sw = 0 if o["shut"] else math.radians(72) * -o["side"] * d
        q.matrix_world = M @ Matrix.Translation((hx, -o["side"] * t * 0.6, 0)) @ Matrix.Rotation(sw, 4, "Z")
        b2 = q.modifiers.new("Soft edges", "BEVEL")
        b2.width, b2.segments = 0.002, 2


ROOT = coll(S["name"])
LC = coll("Lights", ROOT)
WARM = S.get("kelvin", 3000)


def warm(l):
    if hasattr(l, "use_temperature"):
        l.use_temperature, l.temperature = True, WARM
    else:
        l.color = (1, 0.71, 0.42) if WARM < 3500 else (1, 0.84, 0.7)


FC = []
for F in S["floors"]:
    top = coll(F["name"], ROOT) if len(S["floors"]) > 1 else ROOT
    C = {k: coll(k + (" " + F["name"] if top is not ROOT else ""), top) for k in ("Walls", "Floor", "Ceiling", "Doors", "Windows", "Skirting", "Furniture")}
    FC.append(C)
    y, col = F["y"], {r["k"]: r["paint"] for r in F["rooms"]}
    fl = {r["k"]: r["floor"] for r in F["rooms"]}
    for w in F["walls"]:
        if w["cols"]:
            wall(w, y, C["Walls"], col)
    for r in F["rooms"]:
        flat("Floor " + r["name"], [(r["p"], floor_mat(r["floor"]))], y, C["Floor"])
        flat("Ceiling " + r["name"], [(r["p"], mat("Ceiling", "#fbf9f4", 0.8))], y + F["h"], C["Ceiling"], False)
    th = [(q["p"], floor_mat(fl.get(q["room"], next(iter(fl.values()), "marble")))) for q in F["sills"]]
    if th:
        flat("Door thresholds", th, y - 0.0004, C["Floor"])
    for o in F["ops"]:
        opening(o, y, C["Doors"], C["Windows"])
    if F["skirt"]:
        bm = bmesh.new()
        for p in F["skirt"]:
            lo, hi = [[bm.verts.new((q[0], -q[1], y + z)) for q in p] for z in (0, 0.09)]
            bm.faces.new(lo)
            bm.faces.new(hi)
            for i in range(4):
                bm.faces.new((lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        obj("Skirting", bm, C["Skirting"], [mat("Skirting", "#f5f2ea", 0.4)])
    for i in F["lamps"]:
        l = bpy.data.lights.new(i["name"], {"spot": "SPOT", "point": "POINT", "area": "AREA"}[i["kind"]])
        l.energy = i["w"] * (0.3 if S["sun"]["alt"] > 0.12 else 1)     # lamps are softer by day
        warm(l)
        o = bpy.data.objects.new(i["name"], l)
        o.location = (i["x"], -i["y"], i["z"])
        if i["kind"] == "spot":
            l.spot_size, l.spot_blend, l.shadow_soft_size = math.radians(118), 0.8, 0.04
        elif i["kind"] == "point":
            l.shadow_soft_size = 0.06
        else:
            l.shape, l.size, l.size_y = "RECTANGLE", i["len"], 0.05
            o.rotation_euler = (math.pi, 0, -math.radians(i["r"]))
        LC.objects.link(o)
        o.visible_camera = False
    # a quiet fill under the ceiling of rooms nobody has lit yet, so no picture comes out black. Delete it once you add your own lights.
    lit = {i["name"].split(" ", 2)[-1] for i in F["lamps"]}
    for r in F["rooms"]:
        if r["name"] in lit or r["type"] in ("Balcony", "Parking", "Open shaft"):
            continue
        xs, ys = [q[0] for q in r["p"]], [q[1] for q in r["p"]]
        w, d = max(xs) - min(xs), max(ys) - min(ys)
        l = bpy.data.lights.new("Fill " + r["name"], "AREA")
        l.shape, l.size, l.size_y = "RECTANGLE", w * 0.6, d * 0.6
        l.energy, l.color = w * d * 1.2, (1.0, 0.93, 0.84)
        o = bpy.data.objects.new(l.name, l)
        o.location = ((min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, y + F["h"] - 0.08)
        LC.objects.link(o)
        o.visible_camera = o.visible_glossy = False
    # soft helpers in the windows: they guide daylight in, so pictures clean up faster
    for o in F["ops"]:
        if o["kind"] in ("window", "tall", "vent", "slide") and o["shut"]:
            l = bpy.data.lights.new("Daylight " + o["name"], "AREA")
            l.shape, l.size, l.size_y = "RECTANGLE", o["b"] - o["a"], o["head"] - o["sill"]
            l.cycles.is_portal = True
            M = frame(o, y)
            n = 1 if o.get("inside", 1) > 0 else -1
            q = bpy.data.objects.new(l.name, l)
            q.matrix_world = M @ Matrix.Translation(((o["a"] + o["b"]) / 2, 0, (o["head"] + o["sill"]) / 2)) @ Matrix.Rotation(math.radians(90 * n), 4, "X")
            LC.objects.link(q)

# ---------- furniture ----------
glb = os.path.join(HERE, "furniture.glb")
if os.path.exists(glb):
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    new = [o for o in bpy.data.objects if o not in old]
    bpy.context.view_layer.update()
    for e in [o for o in new if o.get("piece")]:
        kids = [k for k in e.children_recursive if k.type == "MESH"]
        if not kids:
            continue
        name, room, lv = e.name, e.get("room", ""), int(e.get("level", 0))
        me = bpy.data.meshes.new(name)
        me.uv_layers.new(name="UVMap")
        base = bpy.data.objects.new("tmp", me)
        sc.collection.objects.link(base)
        base.matrix_world = e.matrix_world.copy()
        for k in kids:
            k.data = k.data.copy()
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT")
        for k in kids:
            k.select_set(True)
        base.select_set(True)
        bpy.context.view_layer.objects.active = base
        bpy.ops.object.join()
        sc.collection.objects.unlink(base)
        P = FC[min(lv, len(FC) - 1)]["Furniture"]
        c = next((q for q in P.children if q.get("room") == room), None)
        if not c:
            c = coll(room, P)
            c["room"] = room
        c.objects.link(base)
        e.name = "used"
        base.name = me.name = name
        if len(me.materials) > 1 and me.materials[0] is None:      # the empty slot left by joining
            idx, names = [q.material_index for q in me.polygons], [m for m in me.materials][1:]
            me.materials.clear()
            for m in names:
                me.materials.append(m)
            for q, i in zip(me.polygons, idx):
                q.material_index = max(0, i - 1)
        if room == "Curtains":       # one thin sheet of cloth instead of two back to back
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
            bm.verts.index_update()
            strips = {}
            for f in bm.faces:
                strips.setdefault(frozenset((round(v.co.x, 3), round(v.co.y, 3)) for v in f.verts), []).append(f)
            for q, fs in strips.items():
                vs = {v for f in fs for v in f.verts}
                if len(q) != 2 or len(fs) != 4 or len(vs) != 4:
                    continue
                mi, top = fs[0].material_index, sorted(vs, key=lambda v: v.co.z)
                a, b = top[:2]
                c, d = sorted(top[2:], key=lambda v: (v.co.xy - b.co.xy).length)
                bmesh.ops.delete(bm, geom=fs, context="FACES_ONLY")
                n = bm.faces.new((a, b, c, d))
                n.material_index = mi
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
            for a in [a for a in me.attributes if a.name == "custom_normal"]:
                me.attributes.remove(a)
            for q in me.polygons:
                q.use_smooth = len(q.vertices) == 4
    for o in new:
        try:
            if o.type == "EMPTY":
                bpy.data.objects.remove(o)
        except ReferenceError:
            pass
    for m in bpy.data.materials:
        n = m.name
        if not n.startswith(("Wood ", "Fabric ", "Plain ", "Model ", "Glow", "Metal", "Glass")) or n in MATS:
            continue
        p = next((q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"), None)
        if n.startswith("Glow"):
            m.node_tree.nodes.clear()
            em, ou = m.node_tree.nodes.new("ShaderNodeEmission"), m.node_tree.nodes.new("ShaderNodeOutputMaterial")
            em.inputs[0].default_value, em.inputs[1].default_value = (1, 0.85, 0.66, 1), 6
            m.node_tree.links.new(em.outputs[0], ou.inputs[0])
        elif p:
            hard = any(k in n for k in ("robe", "table", "side", "desk", "dresser", "book", "tv"))
            put(p, "Metallic", 1.0 if n.startswith("Metal") or "mirror" in n else 0.0)
            put(p, "Roughness", 0.02 if "mirror" in n else 0.25 if n.startswith("Metal") else 0.42 if n.startswith("Wood") or hard else 0.9 if n.startswith(("Fabric", "Model")) else 0.45)
            if n.startswith("Fabric"):
                put(p, ("Sheen Weight", "Sheen"), 0.3)
            if n.startswith("Glass"):
                put(p, ("Transmission Weight", "Transmission"), 1.0)
                put(p, "Alpha", 1.0)
                put(p, "Roughness", 0.0)

# ---------- daylight ----------
alt, d = S["sun"]["alt"], Vector(S["sun"]["d"])
w = bpy.data.worlds.new("Daylight")
sc.world = w
if w.node_tree is None:
    w.use_nodes = True
nt = w.node_tree
bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
if alt > 0.02:
    sky = nt.nodes.new("ShaderNodeTexSky")
    kinds = [e.identifier for e in sky.bl_rna.properties["sky_type"].enum_items]
    sky.sky_type = next(k for k in ("MULTIPLE_SCATTERING", "NISHITA", "HOSEK_WILKIE") if k in kinds)
    if hasattr(sky, "sun_disc"):
        sky.sun_disc = False
        sky.sun_elevation, sky.sun_rotation = max(0.03, alt), S["sun"]["az"]
    nt.links.new(sky.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 0.9
    l = bpy.data.lights.new("Sun", "SUN")
    l.energy, l.angle = 5.0 * min(1, math.sin(alt) * 2.2), 0.0093
    l.color = (1, 0.93, 0.84) if alt > 0.5 else (1, 0.78, 0.55)
    o = bpy.data.objects.new("Sun", l)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.location = (0, 0, 12)
    LC.objects.link(o)
else:
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.012, 0.02, 0.045, 1), 1.0

# ---------- cameras ----------
CC = coll("Cameras", ROOT)
first = None
for v in S["cams"]:
    cd = bpy.data.cameras.new(v["name"])
    cd.clip_start, cd.clip_end = 0.05, 300
    if "mm" in v:
        cd.sensor_fit, cd.sensor_width, cd.lens = "HORIZONTAL", 36, v["mm"]
    else:
        cd.sensor_fit = "VERTICAL"
        cd.angle_y = math.radians(v["fov"])
    o = bpy.data.objects.new(v["name"], cd)
    x, z, y = v["p"]
    o.location = (x, -y, z)
    if "t" in v:
        t = Vector((v["t"][0], -v["t"][2], v["t"][1])) - o.location
        o.rotation_euler = t.to_track_quat("-Z", "Y").to_euler()
    else:
        o.rotation_euler = (math.pi / 2 - v.get("pitch", 0), 0, -v["yaw"])
    CC.objects.link(o)
    first = first or o
W = S.get("walk")
if W and len(W["p"]) > 1:
    cu = bpy.data.curves.new("Walkthrough path", "CURVE")
    cu.dimensions = "3D"
    s = cu.splines.new("BEZIER")
    s.bezier_points.add(len(W["p"]) - 1)
    for b, (x, y) in zip(s.bezier_points, W["p"]):
        b.co = (x, -y, W["z"])
        b.handle_left_type = b.handle_right_type = "AUTO"
    cu.use_path, cu.path_duration = True, W["frames"]
    po = bpy.data.objects.new("Walkthrough path", cu)
    CC.objects.link(po)
    cd = bpy.data.cameras.new("Walkthrough")
    cd.sensor_width, cd.lens, cd.clip_start = 36, W["mm"], 0.05
    o = bpy.data.objects.new("Walkthrough", cd)
    CC.objects.link(o)
    if W.get("keys"):
        # one key about every ten frames: where the camera stands and where it looks. The curve is only there to see the route.
        n = len(W["keys"]) - 1
        for i, (x, y, yaw) in enumerate(W["keys"]):
            fr = 1 + (W["frames"] - 1) * i / n
            o.location = (x, -y, W["z"])
            o.rotation_euler = (math.pi / 2, 0, -yaw)
            o.keyframe_insert("location", frame=fr)
            o.keyframe_insert("rotation_euler", frame=fr)
    else:
        k = o.constraints.new("FOLLOW_PATH")
        k.target, k.use_curve_follow, k.use_fixed_location = po, True, True
        k.forward_axis, k.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
        # eases in at the start and out at the end; the path itself can be reshaped at any time
        k.offset_factor = 0.0
        k.keyframe_insert("offset_factor", frame=1)
        k.offset_factor = 1.0
        k.keyframe_insert("offset_factor", frame=W["frames"])
    sc.frame_start, sc.frame_end = 1, W["frames"]
    first = first or o
sc.camera = first

# ---------- render settings ----------
sc.render.engine = "CYCLES"
cy = sc.cycles
cy.samples, cy.use_denoising, cy.use_adaptive_sampling = 256, True, True
cy.adaptive_threshold = 0.02
cy.max_bounces, cy.diffuse_bounces, cy.transparent_max_bounces = 10, 6, 12
cy.caustics_reflective = cy.caustics_refractive = False
cy.sample_clamp_indirect = 8
try:
    pf = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            pf.compute_device_type = kind
            pf.get_devices()
        except Exception:
            continue
        got = [q for q in pf.devices if q.type == kind]
        if got:
            for q in pf.devices:
                q.use = q.type == kind
            cy.device = "GPU"
            break
except Exception as e:
    print("Using the processor:", e)
sc.render.fps = 25
sc.render.resolution_x, sc.render.resolution_y = S["size"]
sc.view_settings.exposure = S.get("exposure", 1.0)

# A second layer with everything in plain clay. It is off until you tick it, next to the layer name at the top right.
clay = mat("Clay", "#d9d5cd", 0.75)
vl = sc.view_layers.new("Clay")
vl.material_override = clay
vl.use = False
bpy.context.view_layer.name = "Beauty"

for a in getattr(bpy.context, "screen", None).areas if getattr(bpy.context, "screen", None) else []:
    if a.type == "VIEW_3D":
        for s in a.spaces:
            if s.type == "VIEW_3D":
                s.shading.type = "MATERIAL"
                s.region_3d.view_perspective = "CAMERA" if first else "PERSP"
out = os.path.join(HERE, S["file"] + ".blend")
n = 2
while os.path.exists(out):       # never write over a scene you may have worked on
    out = os.path.join(HERE, S["file"] + " %d.blend" % n)
    n += 1
try:
    bpy.ops.file.pack_all()
except RuntimeError:
    pass
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED", out, "|", len(bpy.data.objects), "objects")
