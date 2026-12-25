"""Shapes that several scene files use: turned, cut flat, bent, or drawn along a path."""
from math import cos, radians, sin

import numpy as np

from covers import O, TAU, X, Y, Z, basis, unit

FRONT = -Y  # flat parts along this axis face the viewer: local x is right, local y is up


def heading(degrees):
    """Unit vector on the ground, turning from the right (0) towards the back (90)."""
    return cos(radians(degrees))*X + sin(radians(degrees))*Y


def ray(angle, up=Z):
    """Unit vector that starts at +X and turns towards up."""
    return cos(radians(angle))*X + sin(radians(angle))*up


def arc(r, a, b, n=48):
    """Points (right, up) on a circle about the origin from a to b degrees."""
    t = np.radians(np.linspace(a, b, n))
    return np.stack([r*np.cos(t), r*np.sin(t)], 1)


def flow(points, samples=90):
    """Smooth path through points (Catmull-Rom)."""
    p = np.asarray(points, float)
    p = np.vstack([2*p[0] - p[1], p, 2*p[-1] - p[-2]])
    path = []
    for x in np.linspace(0, len(p) - 3, samples):
        i = min(int(x), len(p) - 4)
        t = x - i
        a, b, c, d = p[i:i+4]
        path.append(.5*(2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t**3))
    return np.array(path)


def soften(outline, r, count=6):
    """Round every corner of a closed outline."""
    p = np.asarray(outline, float)
    done = []
    for a, b, c in zip(np.roll(p, 1, 0), p, np.roll(p, -1, 0)):
        u, v = (b + unit(q - b)*min(r, .48*np.linalg.norm(q - b)) for q in (a, c))
        done += [(1-t)**2*u + 2*t*(1-t)*b + t*t*v for t in np.linspace(0, 1, count)]
    return np.array(done)


def lathe(s, at, profile, mat, axis=Z, arc=(0, 360), side=1):
    """Turn (radius, height) points, listed upward, around an axis; side=-1 lights the inner face."""
    u, v, w = basis(axis)
    p = np.asarray(profile, float)
    d = unit(np.diff(p, axis=0))
    flat = side*np.stack([d[:, 1], -d[:, 0]], 1)
    t = np.radians(np.linspace(*arc, 97))[None, :, None]
    spoke = u*np.cos(t) + v*np.sin(t)
    for i, n in enumerate(flat):
        # neighbours that bend only a little share a normal, so curves stay smooth and corners stay sharp
        ends = [unit(n + flat[j]) if 0 <= j < len(flat) and n @ flat[j] > .8 else n for j in (i-1, i+1)]
        r, h = p[i:i+2].T[:, :, None, None]
        nr, nh = np.array(ends).T[:, :, None, None]
        s.surface(at + r*spoke + h*w, nr*spoke + nh*w, mat)


def shell(s, at, profile, thick, mat, arc, axis=Z):
    """Cut-open vessel: the outer and inner face plus the two cut edges."""
    p = np.asarray(profile, float)
    t = unit(np.gradient(p, axis=0))
    inner = p - thick*np.stack([t[:, 1], -t[:, 0]], 1)
    lathe(s, at, p, mat, axis, arc)
    lathe(s, at, inner, mat, axis, arc, -1)
    u, v, w = basis(axis)
    for a, sign in zip(np.radians(arc), (-1, 1)):
        edge = np.stack([at + q[:, :1]*(u*cos(a) + v*sin(a)) + q[:, 1:]*w for q in (p, inner)])
        s.surface(edge, np.broadcast_to(sign*(v*cos(a) - u*sin(a)), edge.shape), mat)


def edges(line, closed):
    """Both ends of every piece of a counter-clockwise line with outward normals; only real corners stay sharp."""
    a, b = (line, np.roll(line, -1, 0)) if closed else (line[:-1], line[1:])
    d = unit(b - a)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    back, ahead = np.roll(n, 1, 0), np.roll(n, -1, 0)
    if not closed:
        back[0], ahead[-1] = n[0], n[-1]
    ends = [np.where((n*m).sum(1, keepdims=True) > .87, unit(n + m), n) for m in (back, ahead)]
    return np.stack([a, b], 1).reshape(-1, 2), np.stack(ends, 1).reshape(-1, 2), n, back


def turned(s, p, profile, mat, axis=Z):
    """Lathe part from (radius, height) pairs listed upwards along the outside."""
    u, v, w = basis(axis)
    pairs, lean, *_ = edges(np.asarray(profile, float), False)
    a = np.linspace(0, TAU, 65)[None, :, None]
    spoke = u*np.cos(a) + v*np.sin(a)
    s.surface(p + pairs[:, :1, None]*spoke + pairs[:, 1:, None]*w, lean[:, :1, None]*spoke + lean[:, 1:, None]*w, mat)


def slab(s, p, near, far, h, mat, axis=FRONT, bevel=.02):
    """Flat part between two edge lines with the same number of (right, up) points; p is the middle of its thickness."""
    f = basis(axis)
    near, far = np.asarray(near, float), np.asarray(far, float)
    rim = np.concatenate([near, far[::-1]])
    ahead = np.roll(rim, -1, 0)
    if (rim[:, 0]*ahead[:, 1] - rim[:, 1]*ahead[:, 0]).sum() < 0:
        rim = np.concatenate([far, near[::-1]])
    pairs, lean, n, back = edges(rim, True)
    inset = rim - bevel*(n + back)/(1 + (n*back).sum(1, keepdims=True)).clip(.4)
    soft = np.stack([inset, np.roll(inset, -1, 0)], 1).reshape(-1, 2)

    def place(q, z):
        return p + q @ f[:2] + z*f[2]
    side, lid = lean @ f[:2], np.broadcast_to(f[2], (len(pairs), 3))
    s.surface(np.stack([place(soft, h/2), place(pairs, h/2 - bevel), place(pairs, bevel - h/2), place(soft, -h/2)]),
              np.stack([lid, side, side, -lid]), mat)
    half = len(near)
    for sign in (1, -1):
        face = np.stack([place(inset[:half], sign*h/2), place(inset[half:][::-1], sign*h/2)])
        s.surface(face, np.broadcast_to(sign*f[2], face.shape), mat)


def ears(p):
    """Triangles of a simple counter-clockwise outline, found by clipping ears."""
    left, found = list(range(len(p))), []

    def turn(a, b, q):
        return (b[0] - a[0])*(q[..., 1] - a[1]) - (b[1] - a[1])*(q[..., 0] - a[0])
    while len(left) > 2:
        for k in range(len(left)):
            i, j, m = left[k-1], left[k], left[(k+1) % len(left)]
            a, b, c = p[i], p[j], p[m]
            rest = p[[q for q in left if q not in (i, j, m)]]
            inside = (turn(a, b, rest) > 0) & (turn(b, c, rest) > 0) & (turn(c, a, rest) > 0)
            if turn(a, b, c) >= 0 and not inside.any():
                found.append((i, j, m))
                left.pop(k)
                break
        else:
            raise ValueError('outline crosses itself')
    return found


def plate(s, outline, depth, mat, at=O, axis=FRONT, turn=0, lip=.035):
    """Extrude a closed (x, y) outline along an axis, with softened rims."""
    u, v, w = basis(axis)
    c, d = cos(radians(turn)), sin(radians(turn))
    p = np.asarray(outline, float) @ np.array([[c, d], [-d, c]])
    if (p[:, 0]*np.roll(p[:, 1], -1) - p[:, 1]*np.roll(p[:, 0], -1)).sum() < 0:
        p = p[::-1]
    way = unit(np.roll(p, -1, 0) - p)
    out = np.stack([way[:, 1], -way[:, 0]], 1)
    last, after = np.roll(out, 1, 0), np.roll(out, -1, 0)
    lip = min(lip, depth*.4)
    inset = p - lip*(out + last)/(1 + (out*last).sum(1, keepdims=True)).clip(min=.4)

    def place(q, h):
        return at + q[..., :1]*u + q[..., 1:]*v + h*w

    def pairs(a, b):
        return np.stack([a, b], 1).reshape(-1, 2)

    def shared(other):
        return unit(np.where((out*other).sum(1, keepdims=True) > .8, out + other, out))
    rim, soft = pairs(p, np.roll(p, -1, 0)), pairs(inset, np.roll(inset, -1, 0))
    n = pairs(shared(last), shared(after))
    n = n[:, :1]*u + n[:, 1:]*v
    up = np.broadcast_to(w, n.shape)
    s.surface(np.stack([place(soft, depth/2), place(rim, depth/2 - lip), place(rim, lip - depth/2), place(soft, -depth/2)]),
              np.stack([up, n, n, -up]), mat)
    for i, j, m in ears(p):
        for h in (depth/2, -depth/2):
            face = place(inset[[[i, m], [j, m]]], h)
            s.surface(face, np.broadcast_to(np.sign(h)*w, face.shape), mat)


def skin(s, grid, mat):
    """Soft surface from a grid of points whose rows run down and whose columns run right, as the viewer sees it."""
    s.surface(grid, unit(np.cross(np.gradient(grid, axis=1), -np.gradient(grid, axis=0))), mat)


def dashes(s, path, count, thick, mat):
    """Strokes along a path that grow in length and thickness, to show which way something went."""
    ends = np.cumsum(np.r_[0, np.linspace(.4, 1, count)])
    ends *= len(path)/ends[-1]
    for k, (a, b) in enumerate(zip(ends, ends[1:]), 1):
        stroke, r = path[int(a):int(a + .62*(b - a))], thick*(k/count)**.8
        s.tube(stroke, r, mat, normal=Y)
        for end in (0, -1):
            s.ball(stroke[end], r, mat)
