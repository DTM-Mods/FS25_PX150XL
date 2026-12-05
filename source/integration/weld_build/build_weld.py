"""2.9.1.2: rear bracket joint without z-fighting, arm welded to the post.

Approved user mock-up: previews/bracket_joint_weld_v1.png (Fix 1 + weld).
- mountPost{Left,Right}: approved post, bottom end lowered from y=-0.024 to the floor top y=-0.344.
- mountArm{Left,Right}: approved arm clipped at the post's front face z=-1.15 (nothing left inside the post).
- mountWeld{Left,Right}: new fillet bead (7 mm legs, 6 mm ripples) round the arm/post seam, painted material.
Meshes are written inline into a staged copy of px150xlWindrower.i3d (other shapes stay in the external .shapes);
compile with i3dConverter afterwards (see run_build.sh). Writes nothing in the mod root.
"""
from pathlib import Path
import json
import math
import shutil
import xml.etree.ElementTree as E
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
APPROVED = ROOT / 'source/integration/approved_mount_and_labels.i3d'
STAGE = HERE / 'stage'
BACKUP = HERE / 'before_2_9_1_1'

POST_FACE_Z = -1.15     # post's front face (arm side)
POST_OLD_BOTTOM = 0.0   # every post vertex below this belongs to the bottom end
POST_DROP = 0.32        # -0.024 -> -0.344 (floor top)
LEG = 0.007             # weld leg length
PITCH = 0.006           # ripple pitch
STEP = 0.0015           # ring spacing
PROFILE = 6             # points across the bead
SINK = 0.0004           # bead edges sink this far into the steel (no hairline gap)
ATLAS = (0.0391, 0.4766)


def load_approved():
    root = E.parse(APPROVED).getroot()
    out = {}
    for its in root.iter('IndexedTriangleSet'):
        name = its.get('name').split('.')[0]
        if name.startswith(('mountArm', 'mountPost')):
            vs = list(its.find('Vertices'))
            out[name] = dict(
                p=np.array([list(map(float, v.get('p').split())) for v in vs]),
                n=np.array([list(map(float, v.get('n').split())) for v in vs]),
                t1=np.array([list(map(float, v.get('t1').split())) for v in vs]),
                tri=np.array([list(map(int, t.get('vi').split())) for t in its.find('Triangles')]))
    return out


def new_post(m):
    p, t1 = m['p'].copy(), m['t1'].copy()
    low = p[:, 1] < POST_OLD_BOTTOM
    for i in np.where(low)[0]:
        old = p[i, 1]
        p[i, 1] = old - POST_DROP
        t1[i][np.isclose(t1[i], old, atol=1e-6)] = p[i, 1]
    return dict(p=p, n=m['n'].copy(), t1=t1, tri=m['tri'].copy())


def clip_arm(m):
    """Keep the part of the arm in front of the post face (z >= POST_FACE_Z); return mesh + cut segments."""
    P, N, T = m['p'], m['n'], m['t1']
    verts, tris, cuts = [], [], []

    def add(p, n, t):
        verts.append((p, n / np.linalg.norm(n), t))
        return len(verts) - 1

    def lerp(i, j):
        a = (POST_FACE_Z - P[i, 2]) / (P[j, 2] - P[i, 2])
        p = P[i] + a * (P[j] - P[i]); p[2] = POST_FACE_Z
        return p, N[i] + a * (N[j] - N[i]), T[i] + a * (T[j] - T[i])

    for tri in m['tri']:
        keep = [P[i, 2] >= POST_FACE_Z - 1e-9 for i in tri]
        if all(keep):
            tris.append([add(P[i], N[i], T[i]) for i in tri]); continue
        if not any(keep):
            continue
        poly, on_cut = [], []
        for k in range(3):
            i, j = tri[k], tri[(k + 1) % 3]
            if keep[k]:
                poly.append(add(P[i], N[i], T[i]))
            if keep[k] != keep[(k + 1) % 3]:
                idx = add(*lerp(i, j)); poly.append(idx); on_cut.append(idx)
        for k in range(1, len(poly) - 1):
            tris.append([poly[0], poly[k], poly[k + 1]])
        face_n = np.cross(P[tri[1]] - P[tri[0]], P[tri[2]] - P[tri[0]])
        cuts.append((verts[on_cut[0]][0], verts[on_cut[1]][0], face_n / np.linalg.norm(face_n)))
    # weld identical vertices
    key = {}
    remap = []
    vout = []
    for p, n, t in verts:
        k = tuple(np.round(np.concatenate([p, n, t]), 6))
        if k not in key:
            key[k] = len(vout); vout.append((p, n, t))
        remap.append(key[k])
    tris = [[remap[i] for i in t] for t in tris]
    tris = [t for t in tris if len(set(t)) == 3]
    mesh = dict(p=np.array([v[0] for v in vout]), n=np.array([v[1] for v in vout]),
                t1=np.array([v[2] for v in vout]), tri=np.array(tris))
    return mesh, cuts


def order_loop(cuts):
    """Chain the cut segments into one closed outline; each point carries the arm face normal next to it."""
    keyf = lambda p: tuple(np.round(p, 5))
    adj = {}
    for a, b, fn in cuts:
        if np.linalg.norm(a - b) < 1e-7:
            continue
        adj.setdefault(keyf(a), []).append((keyf(b), b, fn))
        adj.setdefault(keyf(b), []).append((keyf(a), a, fn))
    assert all(len(v) == 2 for v in adj.values()), 'cut outline is not a single closed loop'
    start = next(iter(adj)); pts, fns = [np.array(start)], []
    prev, cur = None, start
    while True:
        nxt = [e for e in adj[cur] if e[0] != prev]
        if prev is None:
            nxt = nxt[:1]
        k, p, fn = nxt[0]
        fns.append(fn)
        if k == start:
            break
        pts.append(p); prev, cur = cur, k
    assert len(pts) == len(adj)
    return np.array(pts), np.array(fns)  # fns[i] = normal of segment pts[i] -> pts[i+1]


def weld(pts, fns):
    Z = np.array([0.0, 0.0, 1.0])
    cen = pts.mean(0)
    seg = np.roll(pts, -1, 0) - pts
    seglen = np.linalg.norm(seg, axis=1)
    total = seglen.sum()
    n_rings = int(round(total / STEP))
    n_rings -= n_rings % 2
    cum = np.concatenate([[0], np.cumsum(seglen)])
    rings_c, rings_N = [], []
    for r in range(n_rings):
        s = r * total / n_rings
        i = min(np.searchsorted(cum, s, side='right') - 1, len(pts) - 1)
        a = (s - cum[i]) / seglen[i]
        rings_c.append(pts[i] + a * seg[i]); rings_N.append(fns[i])
    C, Nf = np.array(rings_c), np.array(rings_N)
    # make the arm face normals point outward, then smooth them over the bevel facets
    flip = np.einsum('ij,ij->i', Nf * [1, 1, 0], C - cen) < 0
    Nf[flip] *= -1
    w = 3
    Ns = sum(np.roll(Nf, k, 0) for k in range(-w, w + 1))
    Ns /= np.linalg.norm(Ns, axis=1)[:, None]
    n_post = Ns * [1, 1, 0]; n_post /= np.linalg.norm(n_post, axis=1)[:, None]
    f = Z - np.einsum('ij,j->i', Ns, Z)[:, None] * Ns; f /= np.linalg.norm(f, axis=1)[:, None]
    V, T1 = [], []
    for r in range(n_rings):
        s = r * total / n_rings
        L = LEG * (0.86 + 0.14 * abs(math.cos(math.pi * s / PITCH)))
        for k in range(PROFILE):
            th = (math.pi / 2) * k / (PROFILE - 1)
            rad = L * (1 - 0.12 * math.sin(2 * th))
            p = C[r] + rad * (math.cos(th) * n_post[r] + math.sin(th) * f[r])
            if k == 0:
                p = p - Z * SINK
            if k == PROFILE - 1:
                p = p - Ns[r] * SINK
            V.append(p); T1.append((s, th * LEG))
    V = np.array(V)
    tris = []
    for r in range(n_rings):
        r2 = (r + 1) % n_rings
        for k in range(PROFILE - 1):
            a, b = r * PROFILE + k, r * PROFILE + k + 1
            c, d = r2 * PROFILE + k, r2 * PROFILE + k + 1
            tris += [[a, c, b], [b, c, d]]
    tris = np.array(tris)
    # outward winding: face normal away from the seam line
    fn = np.cross(V[tris[:, 1]] - V[tris[:, 0]], V[tris[:, 2]] - V[tris[:, 0]])
    ring_of = tris[:, 0] // PROFILE
    if np.mean(np.einsum('ij,ij->i', fn, V[tris[:, 0]] - C[ring_of])) < 0:
        tris = tris[:, [0, 2, 1]]
        fn = -fn
    VN = np.zeros_like(V)
    for k in range(3):
        np.add.at(VN, tris[:, k], fn)
    VN /= np.linalg.norm(VN, axis=1)[:, None]
    return dict(p=V, n=VN, t1=np.array(T1), tri=tris)


def its_xml(parent, name, shape_id, m):
    its = E.SubElement(parent, 'IndexedTriangleSet', name=name, shapeId=str(shape_id), isOptimized='false')
    vs = E.SubElement(its, 'Vertices', count=str(len(m['p'])), normal='true', tangent='true', uv0='true', uv1='true')
    for p, n, t in zip(m['p'], m['n'], m['t1']):
        E.SubElement(vs, 'v', p=' '.join(f'{x:.6g}' for x in p), n=' '.join(f'{x:.6g}' for x in n),
                     t0=f'{ATLAS[0]} {ATLAS[1]}', t1=' '.join(f'{x:.6g}' for x in t))
    ts = E.SubElement(its, 'Triangles', count=str(len(m['tri'])))
    for t in m['tri']:
        E.SubElement(ts, 't', vi=' '.join(map(str, t)))
    ss = E.SubElement(its, 'Subsets', count='1')
    E.SubElement(ss, 'Subset', firstVertex='0', numVertices=str(len(m['p'])), firstIndex='0',
                 numIndices=str(3 * len(m['tri'])))


def main():
    BACKUP.mkdir(exist_ok=True)
    for name in ('px150xlWindrower.i3d', 'px150xlWindrower.i3d.shapes'):
        if not (BACKUP / name).exists():
            shutil.copy2(ROOT / name, BACKUP / name)
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir()
    shutil.copy2(BACKUP / 'px150xlWindrower.i3d.shapes', STAGE / 'px150xlWindrower.i3d.shapes')

    src = load_approved()
    meshes, report = {}, {}
    for side in ('Left', 'Right'):
        meshes['mountPost' + side] = new_post(src['mountPost' + side])
        arm, cuts = clip_arm(src['mountArm' + side])
        meshes['mountArm' + side] = arm
        pts, fns = order_loop(cuts)
        meshes['mountWeld' + side] = weld(pts, fns)
    for k, m in meshes.items():
        report[k] = dict(vertices=len(m['p']), triangles=len(m['tri']),
                         min=np.round(m['p'].min(0), 4).tolist(), max=np.round(m['p'].max(0), 4).tolist())
    # inline meshes for the Blender check render
    (HERE / 'weld_meshes.json').write_text(json.dumps(
        {k: dict(v=m['p'].tolist(), t=m['tri'].tolist()) for k, m in meshes.items()}))

    tree = E.parse(BACKUP / 'px150xlWindrower.i3d')
    root = tree.getroot()
    shapes = root.find('Shapes')
    assert shapes.get('externalShapesFile') == 'px150xlWindrower.i3d.shapes' and len(shapes) == 0
    mount = next(n for n in root.iter() if n.get('name') == 'px150Mount')
    assert not any(n.get('name', '').startswith('mountWeld') for n in root.iter())
    node_id = max(int(n.get('nodeId', '0')) for n in root.iter()) + 1
    for i, name in enumerate(['mountArmLeft', 'mountArmRight', 'mountPostLeft', 'mountPostRight',
                              'mountWeldLeft', 'mountWeldRight']):
        sid = 9200 + i
        its_xml(shapes, name, sid, meshes[name])
        node = next((n for n in mount if n.get('name') == name), None)
        if node is None:
            node = E.SubElement(mount, 'Shape', name=name, shapeId=str(sid), nodeId=str(node_id),
                                castsShadows='true', receiveShadows='true', clipDistance='75', materialIds='22')
            node_id += 1
        else:
            assert node.get('materialIds') == '22' and node.get('translation') is None
            report[name]['oldShapeId'] = node.get('shapeId')
            node.set('shapeId', str(sid))
    E.indent(tree, space='  ')
    tree.write(STAGE / 'px150xlWindrower.i3d', encoding='utf-8', xml_declaration=True)
    (HERE / 'weld_report.json').write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
