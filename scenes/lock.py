# lock short: geometry + animation in numpy (also used by the chat preview), Blender part in main()
import sys, os, json, math, struct
import numpy as np

FPS, DUR = 24, 52.1
PX = [6.0, 5.2, 4.4, 3.6, 2.8]            # pin 1..5 from the keyway mouth
L = [1.05, 0.80, 1.20, 0.65, 0.95]        # key pin lengths
SHEAR, REST, DRV, TOP = 1.25, -0.20, 0.58, 4.46
GOOD = [SHEAR - l for l in L]
BAD = GOOD[:4] + [GOOD[4] + 0.25]

def load(path):
    d = open(path, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]
    j = json.loads(d[20:20+n]); B = d[28+n:]
    T = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}
    def rd(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]
        return np.frombuffer(B, T[a['componentType']], a['count']*c, v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, c)
    def mat(nd):
        if 'matrix' in nd: return np.array(nd['matrix']).reshape(4, 4).T
        t = nd.get('translation', [0, 0, 0]); x, y, z, w = nd.get('rotation', [0, 0, 0, 1]); s = nd.get('scale', [1, 1, 1])
        R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
        X = np.eye(4); X[:3, :3] = R*s; X[:3, 3] = t; return X
    out = {}
    def walk(i, W):
        nd = j['nodes'][i]; W = W@mat(nd)
        if 'mesh' in nd:
            p = j['meshes'][nd['mesh']]['primitives'][0]
            Q = rd(p['attributes']['POSITION'])@W[:3, :3].T+W[:3, 3]
            # world: x = lock axis, y = depth, z = up (springs on top)
            Q = np.stack([Q[:, 0], Q[:, 2], 5.32-Q[:, 1]], 1)
            out[nd['mesh']] = Q[rd(p['indices']).reshape(-1, 3).astype(np.int64)]
        for c in nd.get('children', []): walk(c, W)
    for r in j['scenes'][0]['nodes']: walk(r, np.eye(4))
    return out

def parts_from(m):
    P = {'house': np.concatenate([m[1], m[2]]), 'plug': np.concatenate([m[9], m[10]]),
         'cam': np.concatenate([m[5], m[7]]), 'camring': m[6], 'bow': m[4].copy()}
    b = P['bow']; y = b[..., 1].copy(); b[..., 1] = -b[..., 2]; b[..., 2] = y     # stand the bow upright
    sp = np.concatenate([m[k] for k in range(11, 17)])
    for name, src in (('kp', m[8]), ('dp', m[0]), ('sp', sp)):
        cx = src[..., 0].mean(1)
        for i, x in enumerate(PX): P[name+str(i)] = src[np.abs(cx-x) < 0.39]
        P[name+'_far'] = src[cx < 0]
    return P

def profile(tips):
    xs = [2.30, 2.55]; hs = [-0.45, -0.05]
    order = list(range(4, -1, -1))
    for n, i in enumerate(order):
        xs += [PX[i]-0.13, PX[i]+0.13]; hs += [tips[i], tips[i]]
        if n < 4: xs.append(PX[i]+0.4); hs.append(min(max(tips[i], tips[order[n+1]])+0.18, 0.75))
    xs += [6.5, 9.2]; hs += [0.62, 0.62]
    return np.array(xs), np.array(hs)

def blade(tips):
    xs, hs = profile(tips); tri = []
    def q(a, b, c, d): tri.extend([[a, b, c], [a, c, d]])
    for k in range(len(xs)-1):
        a, b, u, v = xs[k], xs[k+1], hs[k], hs[k+1]
        for y in (-0.16, 0.16): q((a, y, -0.75), (b, y, -0.75), (b, y, v), (a, y, u))
        q((a, -0.16, u), (b, -0.16, v), (b, 0.16, v), (a, 0.16, u))
        q((a, -0.16, -0.75), (a, 0.16, -0.75), (b, 0.16, -0.75), (b, -0.16, -0.75))
    q((2.3, -0.16, -0.75), (2.3, 0.16, -0.75), (2.3, 0.16, -0.45), (2.3, -0.16, -0.45))
    return np.array(tri, float)

def ease(a, b, t):
    u = min(1, max(0, (t-a)/(b-a))); return u*u*(3-2*u)
def lerp(a, b, u): return np.asarray(a, float)*(1-u)+np.asarray(b, float)*u

def key_state(t):
    """(tips of the key in use or None, how far it is pulled out, plug angle in degrees)"""
    jig = lambda a, b: -5*math.sin((t-a)*22)*ease(a, a+0.1, t)*(1-ease(b-0.3, b, t))
    if t < 4.4: return BAD, lerp(3.2, 0, ease(-0.3, 2.0, t)), jig(2.15, 3.9) if 2.15 < t < 3.9 else 0
    if t < 23.2: return None, 9, 0
    if t < 26.5: return GOOD, 0, 0
    if t < 29.7: return GOOD, lerp(5.2, 0, ease(26.5, 29.4, t)), 0
    if t < 38.0: return BAD, lerp(5.0, 0, ease(29.7, 31.1, t)), jig(36.3, 37.7) if 36.3 < t < 37.7 else 0
    if t < 39.4: return BAD, lerp(0, 5.2, ease(38.0, 39.3, t)), 0
    if t < 48.3: return GOOD, lerp(5.2, 0, ease(39.5, 41.6, t)), -360*ease(44.0, 46.4, t)-70*ease(46.4, 47.6, t)
    s = lerp(5.0, 0, ease(48.6, 50.6, t))
    if t > 51.4: s = lerp(0, 3.2, ease(51.4, DUR, t))
    return BAD, s, jig(50.7, 51.4) if 50.7 < t < 51.4 else 0

def rot(v, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    o = v.copy(); o[..., 1] = v[..., 1]*c-v[..., 2]*s; o[..., 2] = v[..., 1]*s+v[..., 2]*c; return o

def fit(v, z0, z1):
    lo, hi = v[..., 2].min(), v[..., 2].max(); o = v.copy()
    o[..., 2] = z0+(v[..., 2]-lo)/(hi-lo)*(z1-z0); return o

def state(P, t):
    """returns {name: (triangles, material, cut)} for time t"""
    tips, s, ang = key_state(t)
    cut = -2.6 if 4.4 <= t < 5.0 else (lerp(-2.6, 0, ease(5.0, 6.6, t)) if 5.0 <= t < 6.6 else 0.0)
    endview = 7.5 <= t < 10.1 or 45.1 <= t < 48.3
    lockon = not 23.2 <= t < 26.5
    if 7.5 <= t < 10.1: ang = -75*math.sin(math.pi*ease(7.6, 10.0, t))
    if endview: cut = -2.6
    O = {}
    def put(n, v, m, c=False): O[n] = (v, m, c)
    if lockon:
        put('house', P['house'], 'nickel', True); put('plug', rot(P['plug'], ang), 'brassplug', True)
        put('cam', rot(P['cam'], ang), 'steel'); put('camring', rot(P['camring'], ang), 'brass')
        if not endview:
            put('far', np.concatenate([P['kp_far'], P['dp_far']]), 'brass'); put('farsp', P['sp_far'], 'spring')
        tp = [REST]*5
        if tips is not None:
            xs, hs = profile(tips)
            for i in range(5):
                x = PX[i]-float(s)
                if 2.3 <= x <= 9.2: tp[i] = max(REST, float(np.interp(x, xs, hs)))
        for i in range(5):
            u = (t-10.15-i*0.22)/0.35
            if tips is None and 0 < u < 1: tp[i] = REST+0.35*math.sin(math.pi*u)
        if 16.8 <= t < 19.2: tp[2] = REST+0.55*abs(math.sin((t-16.8)*4.2))
        for i in range(5):
            top = tp[i]+L[i]
            put('kp%d' % i, rot(fit(P['kp%d' % i], tp[i], top), ang), 'brass')
            put('dp%d' % i, fit(P['dp%d' % i], top+0.01, top+DRV), 'copper')
            put('sp%d' % i, fit(P['sp%d' % i], top+DRV, TOP), 'spring')
    if tips is not None and s < 8:
        off = np.array([float(s), 0, 0])
        put('blade', rot(blade(tips)+off, ang), 'key'); put('bow', rot(P['bow']+off, ang), 'black')
    if lockon and endview:
        by = 2.5*math.sin(math.radians(-ang if t < 20 else 70*ease(46.4, 47.6, t)))
        def box(x0, x1, y0, y1, z0, z1):
            c = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
            f = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
            return np.array([c[[a, b, d]] for a, b, d, e in f]+[c[[a, d, e]] for a, b, d, e in f])
        put('bolt', np.concatenate([box(-0.8, 0.8, by-3.6, by+3.6, 3.0, 4.2), box(-0.8, 0.8, by-1.1, by-0.6, 2.2, 3.0), box(-0.8, 0.8, by+0.6, by+1.1, 2.2, 3.0)]), 'key')
    return O, cut, endview

# camera shots: start, end, (pos0, target0), (pos1, target1)
SIDE = lambda x, z, d: ((x+d*0.22, -d, z+d*0.16), (x, 0, z))
END = lambda d: ((-d, -d*0.2, 2.6), (0, 0, 0.9))
SHOTS = [
 (0, 4.4, SIDE(5.6, 1.2, 32), SIDE(5.0, 1.4, 27)),
 (4.4, 7.5, ((24, -34, 14), (0.5, 0, 1.6)), ((15, -34, 8), (2.5, 0, 1.6))),
 (7.5, 10.1, END(36), END(31)),
 (10.1, 13.4, SIDE(5.0, 1.8, 23), SIDE(3.8, 1.8, 23)),
 (13.4, 19.2, SIDE(4.4, 1.9, 19), SIDE(4.4, 1.7, 15)),
 (19.2, 23.2, ((4.4, -24, 1.4), (4.4, 0, 1.0)), ((4.4, -21, 1.2), (4.4, 0, 0.9))),
 (23.2, 26.5, SIDE(7.8, 0, 42), SIDE(7.4, 0, 36)),
 (26.5, 29.7, SIDE(5.2, 1.0, 27), SIDE(4.6, 1.2, 24)),
 (29.7, 35.3, SIDE(4.8, 1.3, 27), SIDE(4.4, 1.3, 24)),
 (35.3, 38.0, SIDE(2.9, 1.3, 14), SIDE(2.8, 1.3, 11)),
 (38.0, 44.0, SIDE(5.2, 1.3, 30), SIDE(4.4, 1.3, 23)),
 (44.0, 45.1, ((19, -24, 7), (5.0, 0, 0.8)), ((17, -25, 6), (5.0, 0, 0.8))),
 (45.1, 48.3, END(34), END(29)),
 (48.3, DUR, SIDE(5.0, 1.4, 27), SIDE(5.6, 1.2, 32)),
]
def camera_at(t):
    for a, b, p, q in SHOTS:
        if a <= t < b or b == DUR:
            u = ease(a-0.3, b+0.3, t)
            pos = lerp(p[0], q[0], u)+0.05*np.array([math.sin(t*2.1), 0, math.sin(t*2.7+1)])
            tgt = lerp(p[1], q[1], u)
            drop = np.array([0, 0, 0.055*np.linalg.norm(tgt-pos)])   # lifts the subject above the captions
            return pos-drop, tgt-drop
def project(pt, pos, tgt):
    f = tgt-pos; f = f/np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f)
    d = np.asarray(pt, float)-pos; z = d@f
    return 540+3733*(d@r)/z, 960-3733*(d@u)/z, z

CAPS = [(0,2.2,"GHALAT chaabi andar",1),(2.2,4.4,"par GHOOMTI nahi",1),(4.4,7.5,"ye gol CYLINDER",2),
 (7.5,10.1,"ghoomega, tabhi KUNDI",2),(10.1,13.4,"par PAANCH pinein",1),(13.4,15.1,"har pin: DO tukde",2),
 (15.1,16.8,"neeche CHAABI chhooti",1),(16.8,19.2,"upar SPRING dabati",1),(19.2,23.2,"lambai ALAG ALAG",1),
 (23.2,26.5,"isliye ye DAANT",2),(26.5,29.7,"har daant, TAY unchai",2),(29.7,31.1,"ab GHALAT chaabi",1),
 (31.1,35.3,"4 pinein SAHI",2),(35.3,36.4,"paanchvi thodi UPAR",2),(36.4,38.0,"cylinder ATAK gaya",1),
 (38.0,42.9,"SAHI chaabi, ek line",0),(42.9,44.0,"raasta SAAF",1),(44.0,45.1,"cylinder GHOOMA",1),
 (45.1,46.4,"patti GHOOMI",1),(46.4,48.3,"kundi KHINCH gayi",1),(48.3,50.7,"isiliye ghalat CHAABI",2),
 (50.7,DUR,"ghoomti NAHI",1)]

def labels(t):
    """[(text, world point, colour)] and the shear line colour"""
    r, g, w = (1, .12, .08), (.15, 1, .25), (1, 1, 1)
    if 13.4 <= t < 19.2:
        L_ = [("KEY PIN", (4.4, -0.3, 0.3), w)]
        if t >= 15.1: L_.append(("DRIVER PIN", (4.4, -0.3, 1.55), w))
        if t >= 16.8: L_.append(("SPRING", (4.4, -0.3, 3.4), w))
        return L_, None
    if 19.2 <= t < 23.2: return [(str(i+1), (PX[i], -0.3, -1.0), w) for i in range(5)], None
    if 31.1 <= t < 38.0:
        L_ = [("OK", (PX[i], -0.3, 3.0), g) for i in range(4) if t > 31.6+i*0.7]
        if t > 35.3: L_.append(("X", (PX[4], -0.3, 3.0), r))
        return L_, r if t > 35.3 else w
    if 41.4 <= t < 45.1: return [("SHEAR LINE", (4.4, -1.4, 2.6), g)], g
    if 8.0 <= t < 10.1 or 46.4 <= t < 48.3: return [("KUNDI", (0, 2.6, 4.9), w)], None
    return [], None

def frame_data(P, t):
    O, cut, endview = state(P, t)
    lab, line = labels(t)
    if line is not None:
        x0, x1, z, k = 2.4, 6.6, SHEAR, 0.025
        q = [(x0, -0.27, z-k), (x1, -0.27, z-k), (x1, -0.27, z+k), (x0, -0.27, z+k)]
        O['shear'] = (np.array([[q[0], q[1], q[2]], [q[0], q[2], q[3]]]), 'red' if line[0] > 0.5 and line[1] < 0.5 else ('green' if line[1] > 0.5 and line[0] < 0.5 else 'white'), False)
    return O, cut, endview, lab

COL = dict(nickel=(.62,.60,.56), brassplug=(.72,.50,.20), brass=(.90,.62,.22), copper=(.80,.36,.20), spring=(.55,.57,.62),
    steel=(.30,.31,.34), key=(.75,.76,.80), black=(.025,.025,.03), red=(1,.05,.02), green=(.05,1,.1), white=(1,1,1))

def main():
    import bpy, bmesh, urllib.request
    from mathutils import Vector
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
    import common
    s = common.setup(DUR, samples=64)
    P = parts_from(load('assets/lock_cylinder.glb'))
    def get(url, path):
        try:
            rq = urllib.request.Request(url, headers={'User-Agent': '3d-shorts'})
            open(path, 'wb').write(urllib.request.urlopen(rq, timeout=120).read()); return path
        except Exception as e:
            print('WARNING download failed', url, e); return None
    ph = 'https://dl.polyhaven.org/file/ph-assets/'
    hdr = get(ph+'HDRIs/hdr/2k/brown_photostudio_02_2k.hdr', '/tmp/env.hdr')
    nt = s.world.node_tree
    if hdr:
        e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(hdr)
        nt.links.new(e.outputs[0], nt.nodes['Background'].inputs['Color'])
    nt.nodes['Background'].inputs['Strength'].default_value = 0.7
    mats = {}
    def mat(name, metal=1.0, rough=0.32, emit=False):
        if name in mats: return mats[name]
        c = COL.get(name, COL['brass'])
        if emit: m = common.flat_material(name, c)
        else:
            m = common.material(name, c, rough); t = m.node_tree; b = t.nodes['Principled BSDF']
            b.inputs['Metallic'].default_value = metal
            co = t.nodes.new('ShaderNodeTexCoord'); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.5; no.inputs['Detail'].default_value = 12
            t.links.new(co.outputs['Object'], no.inputs['Vector'])
            mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
            mr.inputs['To Min'].default_value = rough*0.6; mr.inputs['To Max'].default_value = rough*1.7
            t.links.new(no.outputs['Fac'], mr.inputs['Value']); t.links.new(mr.outputs[0], b.inputs['Roughness'])
            bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.05
            n2 = t.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 18; t.links.new(co.outputs['Object'], n2.inputs['Vector'])
            t.links.new(n2.outputs['Fac'], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
        mats[name] = m; return m
    capm = common.material('capface', (.85, .70, .42), 0.45); capm.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.0
    def get_mat(n): return mat(n, metal=0.0 if n == 'black' else 1.0, emit=n in ('red', 'green', 'white'))
    def link(o): s.collection.objects.link(o); return o
    # wooden bench and a dark vise jaw holding the lock
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -3.4)); floor = bpy.context.object
    wm = common.material('wood', (.12, .06, .025), 0.5); floor.data.materials.append(wm)
    img = get(ph+'Textures/jpg/2k/wood_table_001/wood_table_001_diff_2k.jpg', '/tmp/wood.jpg')
    if img:
        t = wm.node_tree; tx = t.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(img)
        co = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (7, 7, 7)
        t.links.new(co.outputs['UV'], mp.inputs[0]); t.links.new(mp.outputs[0], tx.inputs[0]); t.links.new(tx.outputs[0], t.nodes['Principled BSDF'].inputs['Base Color'])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-3.5, 0.2, -2.45)); jaw = bpy.context.object
    jaw.scale = (5.5, 3.0, 1.9); jaw.data.materials.append(mat('steel'))
    jaw.modifiers.new('b', 'BEVEL').width = 0.05
    for loc, power, size in [((14, -16, 18), 3200, 8), ((-18, -8, 6), 1000, 10), ((4, 14, 12), 2600, 5), ((6, -20, 2), 500, 12)]:
        d = bpy.data.lights.new('a', 'AREA'); d.energy, d.size = power, size
        o = link(bpy.data.objects.new('a', d)); o.location = loc; common.look_at(o, (2, 0, 1))
    cd = bpy.data.cameras.new('c'); cd.lens = 70; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36
    cam = link(bpy.data.objects.new('c', cd)); s.camera = cam; cd.dof.aperture_fstop = 0.3

    live = []
    def build(t):
        for o in live:
            me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        live.clear()
        O, cut, endview, lab = frame_data(P, t)
        for name, (tri, m, cutme) in O.items():
            if len(tri) == 0: continue
            me = bpy.data.meshes.new(name); v = tri.reshape(-1, 3)
            me.from_pydata(v.tolist(), [], np.arange(len(v)).reshape(-1, 3).tolist())
            me.materials.append(get_mat(m)); me.materials.append(capm)
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
            planes = []
            if cutme and cut > -2.5: planes.append(((0, float(cut), 0), (0, -1, 0)))
            if cutme and endview: planes.append(((-1.3, 0, 0), (-1, 0, 0)))
            for co, no in planes:
                g = bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces), plane_co=co, plane_no=no, clear_outer=True)
                edges = [e for e in g['geom_cut'] if isinstance(e, bmesh.types.BMEdge) and e.is_valid]
                if edges:
                    r = bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True)
                    for f in r['geom']:
                        if isinstance(f, bmesh.types.BMFace): f.material_index = 1
            bm.to_mesh(me); bm.free()
            for p in me.polygons: p.use_smooth = m in ('spring', 'brass', 'copper', 'nickel', 'brassplug')
            if hasattr(me, 'set_sharp_from_angle'): me.set_sharp_from_angle(angle=math.radians(35))
            live.append(link(bpy.data.objects.new(name, me)))
        return lab

    # captions and labels: a separate sharp pass, blended over the 3D frame
    white = common.flat_material('cw', (1, 1, 1)); yellow = common.flat_material('cy', (1, .78, 0)); black = common.flat_material('ck', (0, 0, 0))
    def text(body, px, py, size_px, colour, key=None):
        objs = []
        for m, off, z in ((black, 0.07, -1.001), (colour, 0.015, -1.0)):
            c = bpy.data.curves.new('t', 'FONT'); c.body, c.align_x = body, 'CENTER'; c.size = size_px/3733; c.offset = c.size*off
            c.materials.append(m); c.materials.append(yellow if m is colour else black)
            if key is not None:
                a = len(' '.join(body.split()[:key]))+(1 if key else 0)
                for i in range(a, a+len(body.split()[key])): c.body_format[i].material_index = 1
            o = link(bpy.data.objects.new('t', c)); o.parent = cam
            o.location = ((px-540)/3733, (960-py)/3733, z); objs.append(o)
        bpy.context.view_layer.update()
        w = max(o.dimensions.x for o in objs)*3733
        if w > 820:
            for o in objs: o.scale = (820/w,)*3
        return objs

    def grab(path):
        im = bpy.data.images.load(path); a = np.empty(1080*1920*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(-1, 4)

    args = sys.argv[sys.argv.index('--')+1:]
    frames = range(1, int(DUR*FPS)+1)
    frames = [1, 600, 1150] if args[0] == 'stills' else frames[int(args[1])::int(args[2])]
    os.makedirs('out', exist_ok=True)
    for f in frames:
        t = (f-1)/FPS
        lab = build(t)
        pos, tgt = camera_at(t)
        cam.location = Vector(pos.tolist()); common.look_at(cam, tgt.tolist())
        cd.dof.use_dof = True; cd.dof.focus_distance = float(np.linalg.norm(tgt-pos))
        s.cycles.samples = 64; s.render.film_transparent = False; s.view_settings.view_transform = 'AgX'
        path = os.path.abspath(f'out/{f:04d}.png')
        s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = path
        bpy.ops.render.render(write_still=True)
        base = grab(path)
        words = []
        for a, b, body, key in CAPS:
            if a <= t < b: words += text(body, 540, 1215, 112, white, key)
        for body, pt, col in lab:
            x, y, _ = project(pt, pos, tgt)
            m = common.flat_material('lab', col)
            side = 190 if 13.4 <= t < 19.2 else 0
            words += text(body, min(790, max(150, x+side)), min(1100, max(320, y)), 58, m)
        hidden = [o for o in s.collection.objects if o.type == 'MESH']
        for o in hidden: o.hide_render = True
        cd.dof.use_dof = False; s.cycles.samples = 8; s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'
        s.render.filepath = '/tmp/txt.png'
        bpy.ops.render.render(write_still=True)
        top = grab('/tmp/txt.png')
        al = top[:, 3:4]; base[:, :3] = base[:, :3]*(1-al)+top[:, :3]*al; base[:, 3] = 1
        im = bpy.data.images.new('o', 1080, 1920, alpha=True); im.pixels.foreach_set(base.ravel())
        im.filepath_raw = path; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
        for o in hidden: o.hide_render = False
        for o in words: bpy.data.objects.remove(o)
        print('frame', f, flush=True)
    sys.stdout.flush(); os._exit(0)

if __name__ == '__main__':
    main()
